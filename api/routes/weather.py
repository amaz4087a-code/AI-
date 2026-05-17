"""天气数据查询 API"""

from datetime import datetime, timedelta

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.mysql import get_db
from db.repository import WeatherRepository

router = APIRouter()


@router.get("/current")
def get_current_weather(city: str = Query(..., description="城市名"), db: Session = Depends(get_db)):
    """查询当前天气（最新一条数据）"""
    repo = WeatherRepository(db)
    data = repo.get_current_weather(city)
    if not data:
        return {"city": city, "data": None, "message": "暂无数据"}
    return {"city": city, "data": data.to_dict()}


@router.get("/forecast")
def get_forecast(
    city: str = Query(..., description="城市名"),
    days: int = Query(3, description="预报天数"),
    db: Session = Depends(get_db),
):
    """查询天气预报"""
    repo = WeatherRepository(db)
    records = repo.get_forecast(city, days)
    return {"city": city, "days": days, "data": [r.to_dict() for r in records]}


@router.get("/history")
def get_history(
    city: str = Query(..., description="城市名"),
    start: str = Query(..., description="开始日期 (YYYY-MM-DD)"),
    end: str = Query(..., description="结束日期 (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    """查询历史天气数据"""
    repo = WeatherRepository(db)
    records = repo.get_history(city, start, end)
    return {"city": city, "start": start, "end": end, "count": len(records), "data": [r.to_dict() for r in records]}


@router.get("/cities")
def search_cities(keyword: str = Query("", description="城市关键词"), db: Session = Depends(get_db)):
    """搜索城市"""
    repo = WeatherRepository(db)
    if keyword:
        cities = repo.get_cities_by_keyword(keyword)
    else:
        # 返回所有城市（去重）
        from db.models import WeatherData
        results = db.query(WeatherData.city).distinct().order_by(WeatherData.city).all()
        cities = [r[0] for r in results]
    return {"cities": cities}


@router.get("/provinces")
def get_provinces(db: Session = Depends(get_db)):
    """获取所有有数据的省份列表"""
    repo = WeatherRepository(db)
    provinces = repo.get_all_provinces()
    return {"provinces": provinces}


@router.get("/live")
def get_live_weather(city: str = Query(..., description="城市名")):
    """从 wttr.in 实时获取天气数据（不依赖 MySQL）"""
    try:
        resp = httpx.get(
            f"https://wttr.in/{city}?format=j1&lang=zh",
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"获取实时天气失败: {e}")

    current = data.get("current_condition", [{}])[0]
    weather_days = data.get("weather", [])[:3]

    current_data = {
        "city": city,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "max_temp": current.get("temp_C", ""),
        "min_temp": current.get("temp_C", ""),
        "weather": current.get("weatherDesc", [{}])[0].get("value", ""),
        "wind_dir": current.get("winddir16Point", ""),
        "wind_level": current.get("windspeedKmph", ""),
    }

    forecast_data = []
    for i, day in enumerate(weather_days):
        forecast_data.append({
            "city": city,
            "date": (datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d"),
            "max_temp": day.get("maxtempC", ""),
            "min_temp": day.get("mintempC", ""),
            "weather": day.get("hourly", [{}])[0].get("weatherDesc", [{}])[0].get("value", ""),
            "wind_dir": day.get("winddir16Point", ""),
            "wind_level": day.get("windspeedKmph", ""),
        })

    return {"city": city, "current": current_data, "forecast": forecast_data}
