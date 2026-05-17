"""趋势洞察 API — pandas 统计 + LLM 润色"""

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from db.mysql import get_db
from ai.insight import generate_insight_report

router = APIRouter()


class InsightRequest(BaseModel):
    city: str
    period: str = "week"  # week / month / custom
    start_date: str = ""
    end_date: str = ""
    focus: str = "all"


class InsightResponse(BaseModel):
    city: str = ""
    period: str = ""
    report: str = ""
    stats: dict = {}


@router.get("/stats")
def insight_stats(
    city: str = Query(..., description="城市名"),
    period: str = Query("week", description="时间段: week/month"),
    db: Session = Depends(get_db),
):
    """获取天气统计数据（无 LLM，直接返回 pandas 统计结果）"""
    from datetime import datetime, timedelta
    today = datetime.now()
    if period == "month":
        start_date = (today - timedelta(days=30)).strftime("%Y-%m-%d")
    else:
        start_date = (today - timedelta(days=7)).strftime("%Y-%m-%d")
    end_date = today.strftime("%Y-%m-%d")

    from ai.insight import compute_stats
    from db.repository import WeatherRepository

    repo = WeatherRepository(db)
    records = repo.get_history(city, start_date, end_date)
    records_dict = [r.to_dict() for r in records]

    if not records_dict:
        return {"city": city, "stats": {}, "records": [], "message": "暂无数据"}

    stats = compute_stats(records_dict)
    return {"city": city, "stats": stats, "records": records_dict}


@router.post("/report", response_model=InsightResponse)
def insight_report(req: InsightRequest, db: Session = Depends(get_db)):
    """趋势洞察报告"""
    today = datetime.now()
    if req.start_date and req.end_date:
        start_date, end_date = req.start_date, req.end_date
    elif req.period == "month":
        start_date = (today - timedelta(days=30)).strftime("%Y-%m-%d")
        end_date = today.strftime("%Y-%m-%d")
    else:
        start_date = (today - timedelta(days=7)).strftime("%Y-%m-%d")
        end_date = today.strftime("%Y-%m-%d")

    result = generate_insight_report(
        city=req.city,
        start_date=start_date,
        end_date=end_date,
        db=db,
    )
    return InsightResponse(**result)
