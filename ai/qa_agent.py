"""天气问答 — Text-to-SQL 结构化 RAG

流程：自然语言 → LLM 意图提取 → 动态 SQL → 查询结果 → LLM 润色回答
"""

import json
import logging
from datetime import datetime
from ai.client import LLMClient
from ai.prompts import (
    QA_INTENT_SYSTEM_PROMPT,
    build_qa_intent_user_prompt,
    QA_ANSWER_SYSTEM_PROMPT,
    build_qa_answer_user_prompt,
)
from ai.token_tracker import track_tokens
from db.repository import WeatherRepository
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def extract_intent(question: str, llm: LLMClient) -> dict:
    """提取用户问题的结构化意图"""
    today_str = datetime.now().strftime("%Y-%m-%d")
    system_prompt = QA_INTENT_SYSTEM_PROMPT.format(today=today_str)
    user_prompt = build_qa_intent_user_prompt(question)

    result = llm.chat(system_prompt, user_prompt, json_mode=True)

    try:
        intent = json.loads(result)
        return intent
    except json.JSONDecodeError:
        logger.warning(f"意图解析失败: {result[:100]}")
        return {"city": None, "date": None, "date_range": None, "intent": "general"}


def query_weather(intent: dict, repo: WeatherRepository) -> list[dict]:
    """根据意图查询天气数据"""
    city = intent.get("city")
    if not city:
        return []

    date = intent.get("date")
    date_range = intent.get("date_range")
    query_type = intent.get("intent", "general")

    records = []

    if date:
        # 查特定日期
        results = repo.get_history(city, date, date)
        records = [r.to_dict() for r in results]
    elif date_range:
        # 日期范围查询
        results = repo.get_history(city, date_range.split("~")[0].strip(), date_range.split("~")[1].strip())
        records = [r.to_dict() for r in results]
    else:
        # 默认查最近预报
        results = repo.get_forecast(city, 3)
        records = [r.to_dict() for r in results]

    return records


def ask_weather_question(question: str, db: Session, stream: bool = False) -> dict:
    """处理天气问答"""
    llm = LLMClient()
    prompt_tokens = 0
    completion_tokens = 0

    # 1. 意图提取
    intent = extract_intent(question, llm)
    prompt_tokens += llm.count_tokens(question)

    city = intent.get("city", "")
    date = intent.get("date", "")
    date_range = intent.get("date_range", "")

    # 2. 查询数据
    weather_records = []
    if db:
        repo = WeatherRepository(db)
        weather_records = query_weather(intent, repo)

    # 3. 构造回答
    weather_str = json.dumps(weather_records, ensure_ascii=False, indent=2) if weather_records else "暂无数据"
    user_prompt_data = build_qa_answer_user_prompt(question, weather_str)

    prompt_tokens += llm.count_tokens(QA_ANSWER_SYSTEM_PROMPT + user_prompt_data)

    try:
        answer = llm.chat(QA_ANSWER_SYSTEM_PROMPT, user_prompt_data)
        completion_tokens = llm.count_tokens(answer)

        track_tokens("qa", prompt_tokens, completion_tokens, llm.model)

        return {
            "answer": answer,
            "city": city,
            "date": date,
            "data_source": "MySQL 数据库",
        }
    except Exception as e:
        logger.error(f"问答 LLM 调用失败: {e}")
        # 降级回答：直接返回数据
        fallback = f"查询到{city}的天气数据: " if city else ""
        if weather_records:
            for r in weather_records[:3]:
                fallback += f"{r.get('date', '')} {r.get('weather', '')} {r.get('max_temp', '')}/{r.get('min_temp', '')}°C; "
        else:
            fallback += "暂无数据"
        return {
            "answer": fallback,
            "city": city,
            "date": date,
            "data_source": "数据直出（AI 降级）",
        }


def ask_weather_question_stream(question: str, db: Session):
    """流式天气问答 — 意图提取 → 查数据 → SSE 逐 token 输出"""
    llm = LLMClient()
    prompt_tokens = 0

    # 1. 意图提取
    intent = extract_intent(question, llm)
    prompt_tokens += llm.count_tokens(question)

    city = intent.get("city", "")
    date = intent.get("date", "")
    date_range = intent.get("date_range", "")

    # 2. 查询数据
    weather_records = []
    if db:
        repo = WeatherRepository(db)
        weather_records = query_weather(intent, repo)

    # 先发送元信息
    yield f"data: {json.dumps({'type': 'meta', 'city': city, 'date': date, 'data_source': 'MySQL 数据库'})}\n\n"

    # 3. 流式生成回答
    weather_str = json.dumps(weather_records, ensure_ascii=False, indent=2) if weather_records else "暂无数据"
    user_prompt_data = build_qa_answer_user_prompt(question, weather_str)
    prompt_tokens += llm.count_tokens(QA_ANSWER_SYSTEM_PROMPT + user_prompt_data)

    completion_tokens = 0
    try:
        full_answer = ""
        for token in llm.chat_stream(QA_ANSWER_SYSTEM_PROMPT, user_prompt_data):
            full_answer += token
            completion_tokens += 1
            yield f"data: {json.dumps({'type': 'token', 'text': token})}\n\n"

        track_tokens("qa", prompt_tokens, completion_tokens, llm.model)
    except Exception as e:
        logger.error(f"流式问答 LLM 调用失败: {e}")
        fallback = "抱歉，AI 回答生成失败。"
        if weather_records:
            fallback += f"\n查询到{city}的天气数据: "
            for r in weather_records[:3]:
                fallback += f"{r.get('date', '')} {r.get('weather', '')} {r.get('max_temp', '')}/{r.get('min_temp', '')}°C; "
        yield f"data: {json.dumps({'type': 'token', 'text': fallback})}\n\n"

    yield f"event: done\ndata: {json.dumps({'type': 'done'})}\n\n"
