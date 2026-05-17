# ===== 多阶段构建 =====

# ---- 阶段1: 构建前端 ----
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ---- 阶段2: Python 后端 ----
FROM python:3.12-slim
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc default-libmysqlclient-dev && \
    rm -rf /var/lib/apt/lists/*

# 安装 Python 依赖
COPY pyproject.toml .
RUN pip install --no-cache-dir "scrapy>=2.13" "fastapi>=0.115" "uvicorn[standard]>=0.32" \
    "pydantic>=2.0" "pydantic-settings>=2.0" "sqlalchemy>=2.0" "pymysql>=1.0" \
    "pandas>=2.0" "matplotlib>=3.8" "langchain>=0.3" "langchain-openai>=0.2" \
    "openai>=1.0" "apscheduler>=3.10" "python-dotenv>=1.0" "httpx>=0.27"

# 复制后端代码
COPY config/ config/
COPY crawler/ crawler/
COPY db/ db/
COPY ai/ ai/
COPY api/ api/
COPY analysis/ analysis/
COPY scripts/ scripts/
COPY scheduler/ scheduler/
COPY scrapy.cfg .

# 复制构建好的前端
COPY --from=frontend-builder /app/frontend/dist /app/frontend/dist

# 环境变量
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# 暴露端口
EXPOSE 8000

# 启动 API 服务
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
