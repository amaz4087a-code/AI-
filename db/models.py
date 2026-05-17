"""SQLAlchemy ORM 模型"""

from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class WeatherData(Base):
    """天气数据表模型"""
    __tablename__ = "weather_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    city = Column(String(50), nullable=False, index=True)
    province = Column(String(50), default="", index=True)
    date = Column(String(20), nullable=False, index=True)
    max_temp = Column(String(10))
    min_temp = Column(String(10))
    weather = Column(String(50))
    wind_dir = Column(String(20))
    wind_level = Column(String(10))
    source_url = Column(String(200))
    create_time = Column(DateTime, server_default=func.now())

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "city": self.city,
            "province": self.province,
            "date": self.date,
            "max_temp": self.max_temp,
            "min_temp": self.min_temp,
            "weather": self.weather,
            "wind_dir": self.wind_dir,
            "wind_level": self.wind_level,
            "source_url": self.source_url,
        }
