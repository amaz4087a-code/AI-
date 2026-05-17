.PHONY: install dev test lint crawl api frontend docker-up

## 安装后端依赖
install:
	pip install scrapy fastapi uvicorn pydantic pydantic-settings sqlalchemy pymysql pandas matplotlib langchain langchain-openai openai apscheduler python-dotenv httpx

## 安装前端依赖
install-frontend:
	cd frontend && npm install

## 启动 API 开发服务器
api:
	uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

## 启动前端开发服务器
frontend:
	cd frontend && npm run dev

## 运行爬虫
crawl:
	python scripts/run_crawler.py

## 运行测试
test:
	pytest tests/ --cov=. --cov-report=term-missing -v

## 代码检查
lint:
	ruff check .
	mypy . --ignore-missing-imports

## Docker 一键启动
docker-up:
	docker-compose up --build

## Docker 停止
docker-down:
	docker-compose down
