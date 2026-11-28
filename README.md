# Travel Planner · 旅行规划智能体

> 一个基于多智能体架构与真实地图 POI 数据的 AI 旅行规划应用。用户通过偏好问卷 + 行程参数，一键生成每日行程、住宿、交通与预算方案，并用地图、时间表、时间线多视图呈现，支持反馈式重规划。

## ✨ 功能特性

- **偏好问卷**：5 道题采集旅行风格、节奏、美食、活动、住宿偏好，映射为结构化画像
- **智能行程生成**：真实地图 POI 优先、LLM 兜底、内置数据保底的三级降级策略
- **每日行程算法**：自适应网格聚类让"同天活动集中在同一区域"，真实驾驶时长驱动时间轴排程
- **住宿 / 交通 / 预算**：按偏好打分推荐酒店，生成往返交通方案，自动汇总并校验预算
- **多视图呈现**：行程概览、课表式时间表、Leaflet 地图（高德中文瓦片）、单日时间线
- **反馈重规划**：对行程不满意可一键反馈并重新生成

## 🏗️ 系统架构

```
前端 (React + Vite) ──/api──▶ FastAPI 后端
                                 │
                    ┌────────────┼────────────────┐
                    │            │                │
             PlannerOrchestrator  角色 Agent 抽象层   服务层
             (编排器)            (BaseAgent + 5)    (LLM/Amap/Weather)
                    │
        ┌───────────┴───────────┐
        │                       │
  高德真实 POI 数据          LLM / 内置 mock
  (ItineraryPlanner 规则算法)   (降级兜底)
```

- **PlannerOrchestrator**（`backend/services/planner_agent.py`）：规划管线的编排器，负责三级降级与结果落库
- **角色 Agent 抽象层**（`backend/agents/`）：`BaseAgent` 统一定义 `name/role/system_prompt/think()`，派生出行程、预算、酒店、美食、交通 5 个角色
- **服务层**（`backend/services/`）：LLM（OpenAI 兼容接口）、高德地图 POI/路线、天气等

## 🛠️ 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python · FastAPI · Uvicorn · SQLAlchemy 2.0 · Pydantic v2 · httpx · sse-starlette |
| 前端 | React 18 · Vite 6 · Tailwind CSS · React Router 6 · Zustand 5 · Leaflet / react-leaflet · framer-motion |
| 数据 | SQLite（可换任意 SQLAlchemy 支持的数据库） |
| 外部 API | 高德地图 Web API · OpenWeatherMap · OpenAI 兼容 LLM 接口 |

## 📁 目录结构

```
travel_planner/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 环境变量配置 (pydantic-settings)
│   ├── database.py          # SQLAlchemy 引擎与 Session
│   ├── agents/              # 角色化 Agent 抽象层
│   ├── services/            # LLM / Amap / 行程编排 / 天气等服务
│   ├── routers/             # 偏好 / 行程 / 规划 / 地图 / 天气 路由
│   ├── models/              # ORM 模型 (Trip / DayPlan / ActivityItem …)
│   ├── schemas/             # Pydantic 请求/响应模型
│   └── utils/               # 日期与地理计算工具
├── frontend/
│   └── src/                 # React 应用（pages/components/stores/hooks）
├── data/
│   └── seed_questions.json  # 偏好问卷种子数据
├── requirements.txt
├── .env.example
└── README.md
```

## 🚀 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- （可选）高德地图 / OpenWeatherMap / LLM 的 API Key —— 都不填也能以 mock 数据跑通全流程

### 1. 启动后端

```bash
cd travel_planner
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt

# 复制环境变量模板，按需填入你的 Key（不填也能跑，走 mock 数据）
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env

uvicorn backend.main:app --reload
```

后端运行在 `http://127.0.0.1:8000`，接口文档见 `http://127.0.0.1:8000/docs`。

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 `http://localhost:5173`，开发服务器已配置将 `/api` 代理到后端 `http://127.0.0.1:8000`。

### 环境变量说明

| 变量 | 说明 | 必填 |
|---|---|---|
| `LLM_API_KEY` / `LLM_API_BASE` / `LLM_MODEL` | OpenAI 兼容接口（可指向 DeepSeek 等） | 否（未填走 mock） |
| `AMAP_API_KEY` | 高德地图 Web 服务 Key | 否（未填走 mock） |
| `WEATHER_API_KEY` / `WEATHER_API_TYPE` | OpenWeatherMap（`openweathermap`）或和风天气（`qweather`） | 否 |
| `DATABASE_URL` | SQLAlchemy 连接串，默认 SQLite | 否 |

## 🗺️ 数据来源与降级策略

规划管线按以下优先级选择数据源（见 `backend/services/planner_agent.py`）：

1. **高德真实 POI**：配置 `AMAP_API_KEY` 后，搜索真实景点/美食/酒店，用聚类 + 真实驾驶时长生成行程
2. **LLM 生成**：配置 LLM Key 后，由 LLM 直接生成完整行程 JSON
3. **内置 mock 数据**：无任何 Key 时，使用内置的十余个国内热门城市数据模板，保证全流程可演示

## 🧪 测试

`test_final.py` 与 `test_roundtrip.py` 为端到端冒烟测试，需先启动后端：

```bash
pip install requests   # 测试脚本依赖 requests，未包含在运行时依赖中
python test_final.py
```

## 📄 License

[MIT](./LICENSE)
