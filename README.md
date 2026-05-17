# ☁️ AI 智能天气服务平台

> 全栈 AI 项目 — 覆盖全国 34 省 350+ 城市，Scrapy + FastAPI + React + LLM 的 Lambda 架构实践

## 🏗 架构

```
前端层: React + TypeScript + Ant Design + ECharts
   ↓ (HTTP + SSE)
API层: FastAPI RESTful + SSE 流式 + Pydantic 校验
   ↓
推理层: 智能穿衣助手 | 天气问答(Text-to-SQL) | 趋势洞察
   ↓
服务层: APScheduler 定时任务 | Token 成本监控
   ↓
存储层: MySQL (历史数仓) + CSV (备份)
   ↓
采集层: Scrapy (wttr.in 主源 + 高德备用) → Pipeline
```

### 核心设计：Lambda 双轨架构

| 离线批处理 (Scrapy) | 在线实时 (FastAPI) |
|---|---|
| 定时全量采集 → MySQL 历史数仓 | 实时查询 + LLM 推理 |
| 多源自动降级 (wttr.in → 高德) | SSE 流式输出 |
| 数据质量监控 + 异常过滤 | Redis 缓存加速 |

## ✨ 功能

### 1. 🏠 天气总览
- 城市搜索 + 热门城市快捷选择
- 当日天气 + 3 天预报卡片
- ECharts 温度趋势图

### 2. 👔 智能穿衣助手 (AI)
- 城市 + 体质 + 活动类型选择
- **Pydantic 约束 LLM 结构化输出**（上衣/外套/下装/鞋/配饰）
- 避免 AI 幻觉：天气数据从 MySQL 查，LLM 只做语义润色

### 3. 💬 天气问答 (AI - Text-to-SQL)
- 自然语言提问："广州明天适合跑步吗？"
- **结构化数据 RAG**（区别于传统向量 RAG）
- 流程：意图提取 → 动态 SQL → 数据查询 → LLM 润色回复

### 4. 📊 趋势洞察 (AI - pandas + LLM)
- **pandas 做确定性计算，LLM 只做语义总结**
- 统计维度：均值、极值、趋势、异常检测 (3-sigma)
- AI 生成 Markdown 趋势报告

### 5. 📈 数据分析
- ECharts 交互式图表（温度趋势、天气分布饼图）
- 可排序数据表格

### 6. 💰 AI Token 成本监控
- 每次 LLM 调用记录 Token 消耗 + 金额折算
- 按功能维度统计（穿衣/问答/洞察）
- 商业级成本意识

## 🛠 技术栈

| 层 | 技术 |
|---|---|
| 前端 | React 18 + TypeScript + Vite + Ant Design 5 + ECharts |
| 后端 | Python 3.12 + FastAPI + SQLAlchemy + Pydantic |
| 爬虫 | Scrapy 2.15 + 多源降级（wttr.in / 高德） |
| AI | LangChain + DeepSeek API (OpenAI 兼容) |
| 数据库 | MySQL 8.x + pymysql |
| DevOps | Docker + docker-compose + GitHub Actions |

## 🚀 快速开始

### 前置条件
- Python 3.12+
- Node.js 20+
- MySQL 8.0+

### 1. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env，填入 MySQL 连接信息和 LLM API Key
```

### 2. 启动后端
```bash
# 安装依赖
pip install scrapy fastapi uvicorn pydantic pydantic-settings sqlalchemy pymysql pandas matplotlib langchain langchain-openai openai apscheduler python-dotenv httpx

# 启动 API
uvicorn api.main:app --reload --port 8000
```

访问 Swagger 文档: http://localhost:8000/docs

### 3. 启动前端
```bash
cd frontend
npm install
npm run dev
```

访问: http://localhost:5173

### 4. 运行爬虫（采集数据）
```bash
python scripts/run_crawler.py
```

### 5. Docker 一键部署
```bash
docker-compose up --build
```

## 🔌 API 端点

| 方法 | 路径 | 功能 |
|---|---|---|
| GET | `/api/v1/weather/current?city=广州` | 当前天气 |
| GET | `/api/v1/weather/forecast?city=广州` | 天气预报 |
| POST | `/api/v1/dressing/advise` | 智能穿衣 AI |
| POST | `/api/v1/qa/ask` | 天气问答 AI |
| POST | `/api/v1/insight/report` | 趋势洞察 AI |
| GET | `/api/v1/usage/today` | Token 消耗统计 |

## 📂 项目结构

```
weather_intelligence/
├── crawler/        # Scrapy 爬虫（全国 34 省 350+ 城市）
│   ├── spiders/
│   │   ├── weather.py    # 主爬虫 (wttr.in)
│   │   └── fallback.py   # 备用爬虫（降级用）
│   ├── pipelines.py      # MySQL + CSV 双写
│   └── middlewares.py    # 随机 UA 15+
├── api/            # FastAPI 服务
│   └── routes/     # 路由（weather/dressing/qa/insight）
├── ai/             # AI 推理层
│   ├── dressing.py      # 智能穿衣助手
│   ├── qa_agent.py      # 天气问答 (Text-to-SQL)
│   ├── insight.py       # 趋势洞察 (pandas + LLM)
│   ├── token_tracker.py # Token 成本计量
│   └── prompts.py       # 提示词管理
├── db/             # 数据库层
│   ├── models.py        # SQLAlchemy ORM
│   └── repository.py    # Repository 模式
├── frontend/       # React + TypeScript 前端
│   └── src/
│       ├── pages/       # 5 个页面
│       ├── components/  # 通用组件
│       ├── hooks/       # 自定义 Hooks
│       └── api/         # 后端 API 对接
└── config/         # 配置管理
    └── settings.py      # pydantic-settings
```

## 📊 数据覆盖

- **34** 省/直辖市/自治区/特别行政区
- **379** 城市
- **每日更新** 3 天预报数据

## 📜 简历亮点

本项目的设计体现了以下工程能力：

1. **AI 工程化**：LLM 结构化输出 + Text-to-SQL RAG + pandas+LLM 分层（防幻觉）
2. **架构设计**：Lambda 双轨 + Repository 模式 + 多源降级熔断
3. **全栈开发**：React + FastAPI + Scrapy + MySQL + Docker
4. **商业思维**：AI Token 成本计量与监控
5. **DevOps**：Docker 容器化 + CI/CD + 代码规范
