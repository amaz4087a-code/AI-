"""趋势洞察 — pandas 确定性统计 + LLM 语义润色

核心原则: pandas 负责所有数学计算，LLM 只负责文字描述，
避免 AI 在数学计算上的幻觉（Hallucination）问题。
"""

import json
import logging
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from ai.client import LLMClient
from ai.prompts import INSIGHT_SYSTEM_PROMPT, build_insight_user_prompt
from ai.token_tracker import track_tokens
from db.repository import WeatherRepository
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def _sanitize(obj):
    """将 numpy 类型转换为 Python 原生类型，确保 JSON 序列化安全"""
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_sanitize(v) for v in obj]
    elif isinstance(obj, (np.integer,)):
        return int(obj)
    elif isinstance(obj, (np.floating,)):
        return float(obj)
    elif isinstance(obj, (np.ndarray,)):
        return _sanitize(obj.tolist())
    return obj


def compute_stats(records: list[dict]) -> dict:
    """pandas 确定性统计计算 — 不依赖 LLM"""
    if not records:
        return {"error": "无数据"}

    df = pd.DataFrame(records)

    # 温度转数值
    df["max_temp_num"] = pd.to_numeric(df["max_temp"], errors="coerce")
    df["min_temp_num"] = pd.to_numeric(df["min_temp"], errors="coerce")

    # 温度统计
    avg_max = df["max_temp_num"].mean()
    avg_min = df["min_temp_num"].mean()
    max_record = df.loc[df["max_temp_num"].idxmax()] if not df["max_temp_num"].isna().all() else None
    min_record = df.loc[df["min_temp_num"].idxmin()] if not df["min_temp_num"].isna().all() else None

    # 温差
    df["temp_range"] = df["max_temp_num"] - df["min_temp_num"]
    avg_range = df["temp_range"].mean()

    # 天气频率
    weather_dist = df["weather"].value_counts().to_dict()

    # 统计最高温变化趋势（简单线性回归斜率判定方向）
    if len(df) > 1 and not df["max_temp_num"].isna().all():
        x = list(range(len(df)))
        y = df["max_temp_num"].fillna(method="ffill").tolist()
        n = len(x)
        slope = (n * sum(x[i] * y[i] for i in range(n)) - sum(x) * sum(y)) / (
            n * sum(xi * xi for xi in x) - sum(x) ** 2
        ) if n > 1 else 0
        trend = "上升" if slope > 0.5 else ("下降" if slope < -0.5 else "平稳")
    else:
        trend = "平稳"

    # 异常检测：温差超过历史平均2倍标准差
    temp_range_std = df["temp_range"].std()
    temp_range_mean = df["temp_range"].mean()
    abnormal_days = []
    for _, row in df.iterrows():
        if pd.notna(row.get("temp_range")) and temp_range_std > 0:
            if abs(row["temp_range"] - temp_range_mean) > 2 * temp_range_std:
                abnormal_days.append({
                    "date": row.get("date", ""),
                    "reason": f"昼夜温差 {row['temp_range']:.1f}°C，显著偏离均值",
                })

    return _sanitize({
        "days_count": len(df),
        "avg_max_temp": round(avg_max, 1) if pd.notna(avg_max) else None,
        "avg_min_temp": round(avg_min, 1) if pd.notna(avg_min) else None,
        "avg_temp_range": round(avg_range, 1) if pd.notna(avg_range) else None,
        "max_temp_record": {
            "value": round(max_record["max_temp_num"], 1) if max_record is not None else None,
            "date": max_record.get("date", "") if max_record is not None else "",
        } if max_record is not None else None,
        "min_temp_record": {
            "value": round(min_record["min_temp_num"], 1) if min_record is not None else None,
            "date": min_record.get("date", "") if min_record is not None else "",
        } if min_record is not None else None,
        "temp_trend": trend,
        "dominant_weather": max(weather_dist, key=weather_dist.get) if weather_dist else "",
        "weather_distribution": weather_dist,
        "abnormal_days": abnormal_days,
    })


def generate_insight_report(
    city: str,
    start_date: str,
    end_date: str,
    db: Session,
) -> dict:
    """生成趋势洞察报告"""
    # 1. 查询数据
    repo = WeatherRepository(db)
    records = repo.get_history(city, start_date, end_date)
    records_dict = [r.to_dict() for r in records]

    if not records_dict:
        return {
            "city": city,
            "period": f"{start_date} ~ {end_date}",
            "report": f"暂无{city}在{start_date}~{end_date}期间的天气数据",
            "stats": {},
        }

    # 2. pandas 统计（确定性计算，不依赖 LLM）
    stats = compute_stats(records_dict)

    # 3. LLM 生成报告文字（语义润色）
    stats_str = json.dumps(stats, ensure_ascii=False, indent=2)
    user_prompt = build_insight_user_prompt(city, start_date, end_date, stats_str)

    prompt_tokens = 0
    completion_tokens = 0

    try:
        llm = LLMClient()
        prompt_tokens = llm.count_tokens(INSIGHT_SYSTEM_PROMPT + user_prompt)
        report = llm.chat(INSIGHT_SYSTEM_PROMPT, user_prompt)
        completion_tokens = llm.count_tokens(report)
        track_tokens("insight", prompt_tokens, completion_tokens, llm.model)
    except Exception as e:
        logger.error(f"洞察 LLM 调用失败: {e}")
        # 降级：直接返回统计数据
        report = (
            f"## 📊 {city}天气统计\n\n"
            f"分析时间段：{start_date} ~ {end_date}\n\n"
            f"- 平均最高温: {stats.get('avg_max_temp', 'N/A')}°C\n"
            f"- 平均最低温: {stats.get('avg_min_temp', 'N/A')}°C\n"
            f"- 最高温记录: {stats.get('max_temp_record', {}).get('value', 'N/A')}°C"
            f"（{stats.get('max_temp_record', {}).get('date', '')}）\n"
            f"- 最低温记录: {stats.get('min_temp_record', {}).get('value', 'N/A')}°C"
            f"（{stats.get('min_temp_record', {}).get('date', '')}）\n"
            f"- 温度变化趋势: {stats.get('temp_trend', 'N/A')}\n"
            f"- 最常见天气: {stats.get('dominant_weather', 'N/A')}\n"
        )
        if stats.get("abnormal_days"):
            report += "\n⚠️ 异常天气提醒:\n"
            for d in stats["abnormal_days"]:
                report += f"- {d['date']}: {d['reason']}\n"

    return {
        "city": city,
        "period": f"{start_date} ~ {end_date}",
        "report": report,
        "stats": stats,
    }
