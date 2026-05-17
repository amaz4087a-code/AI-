"""智能穿衣助手 API"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from db.mysql import get_db
from ai.dressing import get_dressing_advise

router = APIRouter()


class DressingRequest(BaseModel):
    city: str
    date: str = ""
    sensitivity: str = "正常"  # 怕冷 / 怕热 / 正常
    gender: str = ""
    activity: str = "通勤"


class DressingResponse(BaseModel):
    upper: str = ""
    outer: str = ""
    lower: str = ""
    shoes: str = ""
    accessory: str = ""
    summary: str = ""
    tips: list[str] = []


@router.post("/advise", response_model=DressingResponse)
def dressing_advise(req: DressingRequest, db: Session = Depends(get_db)):
    """获取智能穿衣建议（AI 驱动）"""
    result = get_dressing_advise(
        city=req.city,
        date=req.date,
        sensitivity=req.sensitivity,
        gender=req.gender,
        activity=req.activity,
        db=db,
    )
    return DressingResponse(**result)
