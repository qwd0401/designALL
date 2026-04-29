# 部署指南

## 项目结构

```
.
├── backend/              # FastAPI 后端（连接真实 AI 生图 API）
├── frontend/             # Vue 3 前端
├── image_gen_agent/      # AI 图像生成核心模块
├── Dockerfile            # Docker 多阶段构建
├── docker-compose.yml    # Docker Compose 一键部署
├── nginx.conf            # Nginx 配置（Docker Compose 模式）
├── nginx.combined.conf   # Nginx 配置（单容器模式）
└── start-local.sh        # 本地开发启动脚本
```

## 部署方式

### 方式一：Docker Compose 部署（推荐）

```bash
cd /Users/apple/Desktop/9901
docker-compose up -d
```

访问:
- 前端: http://localhost
- API: http://localhost:8001
- API 文档: http://localhost:8001/docs

### 方式二：本地开发

```bash
chmod +x start-local.sh
./start-local.sh
```

访问:
- 前端: http://localhost:5173
- API: http://localhost:8001

### 方式三：手动启动

**后端：**

```bash
cd /Users/apple/Desktop/9901
PYTHONPATH=/Users/apple/Desktop/9901 python3 -m uvicorn backend.main:app --reload --port 8001
```

**前端：**

```bash
cd frontend
npm install
npm run dev
```

## 环境变量

在 `.env` 中配置：

```
API_HOST=0.0.0.0
API_PORT=8001
FRONTEND_PORT=80
```

API Key 在 `backend/agent_service.py` 中配置。
