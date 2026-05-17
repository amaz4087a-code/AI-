"""AI Token 用量查询 API"""

from fastapi import APIRouter
from ai.token_tracker import get_daily_usage

router = APIRouter()


@router.get("/today")
def today_usage():
    """今日 AI Token 消耗统计"""
    return get_daily_usage()
