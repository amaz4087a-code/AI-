"""FastAPI 应用入口"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config.settings import settings
from api.routes import weather, dressing, qa, insight, usage

app = FastAPI(
    title="Weather Intelligence API",
    description="AI 智能天气服务平台 — 全国 34 省 350+ 城市天气数据查询与 AI 推理",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — 允许前端开发服务器访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(weather.router, prefix="/api/v1/weather", tags=["天气数据"])
app.include_router(dressing.router, prefix="/api/v1/dressing", tags=["智能穿衣"])
app.include_router(qa.router, prefix="/api/v1/qa", tags=["天气问答"])
app.include_router(insight.router, prefix="/api/v1/insight", tags=["趋势洞察"])
app.include_router(usage.router, prefix="/api/v1/usage", tags=["Token 用量"])


@app.get("/api/v1/health")
def health_check():
    return {"status": "ok", "project": settings.PROJECT_NAME}
