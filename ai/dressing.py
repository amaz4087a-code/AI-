"""智能穿衣助手 — 根据天气数据 + LLM 生成结构化穿衣建议"""

import json
import logging
from ai.client import LLMClient
from ai.prompts import DRESSING_SYSTEM_PROMPT, build_dressing_user_prompt
from ai.token_tracker import track_tokens
from db.repository import WeatherRepository
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def get_dressing_advise(
    city: str,
    date: str,
    sensitivity: str = "正常",
    gender: str = "",
    activity: str = "通勤",
    db: Session = None,
) -> dict:
    """获取智能穿衣建议"""

    # 1. 查询天气数据
    weather_data = None
    if db:
        repo = WeatherRepository(db)
        if date:
            # 按日期查
            records = repo.get_history(city, date, date)
            if records:
                weather_data = records[0].to_dict()
        else:
            # 查最新预报
            records = repo.get_forecast(city, 1)
            if records:
                weather_data = records[0].to_dict()

    if not weather_data:
        return {
            "upper": "",
            "outer": "",
            "lower": "",
            "shoes": "",
            "accessory": "",
            "summary": f"暂无{city}的天气数据，无法提供穿衣建议",
            "tips": ["请等待爬虫采集数据后再试"],
        }

    # 2. 构造 Prompt
    user_prompt = build_dressing_user_prompt(
        city=city,
        date=weather_data.get("date", date),
        max_temp=weather_data.get("max_temp", ""),
        min_temp=weather_data.get("min_temp", ""),
        weather=weather_data.get("weather", ""),
        wind_dir=weather_data.get("wind_dir", ""),
        wind_level=weather_data.get("wind_level", ""),
        sensitivity=sensitivity,
        gender=gender,
        activity=activity,
    )

    # 3. 调用 LLM
    try:
        llm = LLMClient()
        prompt_tokens = llm.count_tokens(DRESSING_SYSTEM_PROMPT + user_prompt)
        result = llm.chat(DRESSING_SYSTEM_PROMPT, user_prompt, json_mode=True)
        completion_tokens = llm.count_tokens(result)

        # 记录 Token 消耗
        track_tokens("dressing", prompt_tokens, completion_tokens, llm.model)

        # 4. 解析 JSON
        try:
            advice = json.loads(result)
            # 确保所有字段都存在
            defaults = {
                "upper": "", "outer": "", "lower": "",
                "shoes": "", "accessory": "", "summary": "",
                "tips": [],
            }
            defaults.update(advice)
            return defaults
        except json.JSONDecodeError:
            logger.warning(f"LLM 返回非 JSON 格式: {result[:100]}...")
            return {
                "upper": "", "outer": "", "lower": "",
                "shoes": "", "accessory": "",
                "summary": result[:200],
                "tips": [],
            }
    except Exception as e:
        logger.error(f"穿衣助手 LLM 调用失败: {e}")
        return {
            "upper": "", "outer": "", "lower": "",
            "shoes": "", "accessory": "",
            "summary": f"根据数据，{city}今日天气: {weather_data.get('weather', '')}，"
                       f"最高温 {weather_data.get('max_temp', '')}°C",
            "tips": ["AI 服务暂时不可用，以上为基于数据的简单建议"],
        }
