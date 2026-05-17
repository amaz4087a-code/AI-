"""测试共享 fixtures"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from db.models import Base
from db.mysql import get_db
from api.main import app

# 使用 SQLite 内存数据库进行测试（StaticPool 保证所有会话共享同一个内存库）
TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """覆盖 FastAPI 依赖注入，使用内存 SQLite"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """创建测试表结构"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    """提供测试数据库会话"""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client():
    """使用内存数据库的测试客户端"""
    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_weather_data():
    """样本天气数据"""
    return {
        "city": "广州",
        "province": "广东省",
        "date": "2026-05-17",
        "max_temp": "28",
        "min_temp": "22",
        "weather": "多云",
        "wind_dir": "东南",
        "wind_level": "15",
    }
