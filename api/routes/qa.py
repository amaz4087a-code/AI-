"""天气问答 API — Text-to-SQL 结构化 RAG + SSE 流式"""

import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from db.mysql import get_db
from ai.qa_agent import ask_weather_question, ask_weather_question_stream

router = APIRouter()


class QARequest(BaseModel):
    question: str
    stream: bool = False


class QAResponse(BaseModel):
    answer: str
    city: str = ""
    date: str = ""
    data_source: str = ""


@router.post("/ask")
def ask_weather(req: QARequest, db: Session = Depends(get_db)):
    """天气问答 — 自然语言提问，AI 查数据后回答"""
    if req.stream:
        return StreamingResponse(
            ask_weather_question_stream(question=req.question, db=db),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )
    result = ask_weather_question(question=req.question, db=db)
    return QAResponse(**result)
