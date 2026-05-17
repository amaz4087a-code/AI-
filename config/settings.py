"""全局配置管理 — pydantic-settings 从 .env 加载"""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # 项目
    PROJECT_NAME: str = "Weather Intelligence"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # MySQL
    MYSQL_HOST: str = Field(default="localhost", alias="MYSQL_HOST")
    MYSQL_PORT: int = Field(default=3306, alias="MYSQL_PORT")
    MYSQL_USER: str = Field(default="root", alias="MYSQL_USER")
    MYSQL_PASSWORD: str = Field(default="", alias="MYSQL_PASSWORD")
    MYSQL_DB: str = Field(default="weather_db", alias="MYSQL_DB")
    MYSQL_CHARSET: str = "utf8mb4"

    # LLM API（兼容 OpenAI SDK，支持 DeepSeek / 通义千问等）
    LLM_API_KEY: str = Field(default="", alias="LLM_API_KEY")
    LLM_BASE_URL: str = Field(default="https://api.deepseek.com", alias="LLM_BASE_URL")
    LLM_MODEL: str = Field(default="deepseek-chat", alias="LLM_MODEL")
    LLM_TIMEOUT: int = 30
    LLM_MAX_TOKENS: int = 2048
    LLM_TEMPERATURE: float = 0.3

    # AI 功能开关
    AI_DRESSING_ENABLED: bool = True
    AI_QA_ENABLED: bool = True
    AI_INSIGHT_ENABLED: bool = True

    # Redis（可选，用于缓存/Token计数）
    REDIS_URL: str = ""

    # Scrapy 爬虫
    DOWNLOAD_DELAY: float = 1.0
    CONCURRENT_REQUESTS: int = 3

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


settings = Settings()
