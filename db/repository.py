"""数据仓库层 — 封装查询逻辑，与路由解耦"""

from typing import Optional
from sqlalchemy.orm import Session
from db.models import WeatherData


class WeatherRepository:
    """天气数据仓库"""

    def __init__(self, db: Session):
        self.db = db

    def get_current_weather(self, city: str) -> Optional[WeatherData]:
        """获取某城市最新一天的数据作为"当前天气" """
        return (
            self.db.query(WeatherData)
            .filter(WeatherData.city == city)
            .order_by(WeatherData.date.desc())
            .first()
        )

    def get_forecast(self, city: str, days: int = 3) -> list[WeatherData]:
        """获取某城市的天气预报（最近几天的数据）"""
        records = (
            self.db.query(WeatherData)
            .filter(WeatherData.city == city)
            .order_by(WeatherData.date.asc())
            .all()
        )
        return records[:days]

    def get_history(self, city: str, start_date: str, end_date: str) -> list[WeatherData]:
        """获取某城市历史时间段的数据"""
        return (
            self.db.query(WeatherData)
            .filter(
                WeatherData.city == city,
                WeatherData.date >= start_date,
                WeatherData.date <= end_date,
            )
            .order_by(WeatherData.date.asc())
            .all()
        )

    def get_province_cities(self, province: str) -> list[str]:
        """获取某省份的所有城市列表"""
        results = (
            self.db.query(WeatherData.city)
            .filter(WeatherData.province == province)
            .distinct()
            .all()
        )
        return [r[0] for r in results]

    def get_all_provinces(self) -> list[str]:
        """获取所有有数据的省份列表"""
        results = (
            self.db.query(WeatherData.province)
            .distinct()
            .order_by(WeatherData.province)
            .all()
        )
        return [r[0] for r in results if r[0]]

    def get_cities_by_keyword(self, keyword: str) -> list[str]:
        """按关键词搜索城市"""
        results = (
            self.db.query(WeatherData.city)
            .filter(WeatherData.city.like(f"%{keyword}%"))
            .distinct()
            .all()
        )
        return [r[0] for r in results]
