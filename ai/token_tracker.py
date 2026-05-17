"""AI Token 消耗追踪与成本核算

记录每次 LLM 调用的 Token 消耗，用于成本监控和看板展示。
DeepSeek 定价参考: 输入 ¥0.001/1K tokens，输出 ¥0.002/1K tokens
"""

import json
import logging
import os
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

# 成本单价（元/1000 tokens）
PRICE_INPUT = 0.001
PRICE_OUTPUT = 0.002

# 日志文件路径
USAGE_LOG_PATH = Path(__file__).resolve().parent.parent / "data" / "ai_usage_logs.jsonl"


def track_tokens(
    feature: str,
    prompt_tokens: int,
    completion_tokens: int,
    model: str = "deepseek-chat",
) -> dict:
    """记录单次 LLM 调用的 Token 消耗"""
    cost = (prompt_tokens / 1000 * PRICE_INPUT) + (completion_tokens / 1000 * PRICE_OUTPUT)

    record = {
        "feature": feature,
        "model": model,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
        "cost_estimated": round(cost, 6),
        "timestamp": datetime.now().isoformat(),
    }

    # 写入日志文件
    try:
        USAGE_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(USAGE_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception as e:
        logger.warning(f"Token 日志写入失败: {e}")

    return record


def get_daily_usage() -> dict:
    """获取当日 Token 消耗汇总"""
    today = datetime.now().strftime("%Y-%m-%d")
    total_prompt = 0
    total_completion = 0
    feature_stats = {}

    try:
        if USAGE_LOG_PATH.exists():
            with open(USAGE_LOG_PATH, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                        if record.get("timestamp", "").startswith(today):
                            total_prompt += record.get("prompt_tokens", 0)
                            total_completion += record.get("completion_tokens", 0)
                            feat = record.get("feature", "unknown")
                            if feat not in feature_stats:
                                feature_stats[feat] = {"prompt_tokens": 0, "completion_tokens": 0}
                            feature_stats[feat]["prompt_tokens"] += record.get("prompt_tokens", 0)
                            feature_stats[feat]["completion_tokens"] += record.get("completion_tokens", 0)
                    except json.JSONDecodeError:
                        continue
    except Exception as e:
        logger.warning(f"读取 Token 日志失败: {e}")

    total = total_prompt + total_completion
    cost = (total_prompt / 1000 * PRICE_INPUT) + (total_completion / 1000 * PRICE_OUTPUT)

    return {
        "date": today,
        "total_tokens": total,
        "prompt_tokens": total_prompt,
        "completion_tokens": total_completion,
        "cost_estimated": round(cost, 4),
        "by_feature": feature_stats,
    }
