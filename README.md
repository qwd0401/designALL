# AI 文生图生成器 (AI Image Generator)

一个基于 Vue 3 + FastAPI 的智能文生图应用，通过 AI Agent 自动分析用户意图并生成高质量图片。

## ✨ 特性

- 🤖 **智能意图澄清** - AI 自动分析模糊输入，通过多轮问答精准理解用户需求
- 🎨 **高质量提示词** - 自动中译英 + 风格增强词优化，提升生成质量
- 🐳 **一键部署** - Docker Compose 支持，快速上线生产环境

## 🚀 快速开始

### 前置要求

- Node.js 18+
- Python 3.10+
- Docker & Docker Compose (可选，用于部署)

### 本地开发

```bash
# 1. 克隆项目
git clone https://github.com/qwd0401/designALL
cd designALL

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 填入 LINK_API_KEY

# 3. 启动后端
cd backend
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload --port 8001

# 4. 启动前端 (新终端)
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173 开始使用。

### Docker 部署

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

服务地址：
- 前端：http://localhost
- 后端 API：http://localhost:8001
- API 文档：http://localhost:8001/docs

## 📁 项目结构

```
9901/
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── components/       # UI 组件 (atoms/molecules/organisms)
│   │   ├── composables/      # Vue 组合式 API
│   │   ├── services/         # API 客户端
│   │   ├── tokens/           # 设计令牌 (Indigo 主题)
│   │   └── styles/           # 全局样式
│   └── vite.config.ts
│
├── backend/                   # FastAPI 后端
│   ├── main.py              # FastAPI 应用入口
│   ├── agent_service.py     # Agent 服务封装
│   ├── session_manager.py   # 会话管理
│   ├── models.py            # Pydantic 数据模型
│   └── config.py            # 配置管理
│
├── image_gen_agent/           # 核心 AI 模块
│   ├── agent.py             # Agent 状态机
│   ├── clarifier_with_llm.py # LLM 意图澄清
│   ├── linkapi_image_client.py # 图片生成客户端
│   └── prompt_builder.py    # 提示词构建
│
├── docker-compose.yml        # 容器编排
├── Dockerfile               # Docker 构建文件
└── nginx.conf               # Nginx 配置
```

## ⚙️ 配置

所有配置通过环境变量管理：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `LINK_API_KEY` | - | LinkAPI 密钥 (必填) |
| `CLARIFIER_MODEL` | `gemini-3.1-flash-lite-preview-thinking-minimal` | 意图澄清模型 |
| `IMAGE_MODEL` | `gpt-image-2` | 图片生成模型 |
| `LINK_API_BASE_URL` | `https://api.linkapi.org` | API 基础地址 |
| `MAX_RETRIES` | `3` | 最大重试次数 |

## 🔧 使用流程

```
输入描述 → AI 澄清问题 → 确认回答 → 生成图片 → 下载/分享
```

1. **输入描述** - 描述你想生成的图片
2. **意图澄清** - 回答 AI 提出的问题（如风格、氛围等）
3. **确认生成** - 确认后触发图片生成
4. **获取结果** - 查看、下载或重新生成

## 🛠️ 扩展开发

### 添加新的图片 API

```python
from image_gen_agent.api_client import BaseAPIClient, APIResponse

class MyImageClient(BaseAPIClient):
    def generate(self, prompt, **kwargs):
        # 实现 API 调用
        return APIResponse(status=..., image_url=..., metadata=...)

    def validate_prompt(self, prompt):
        return len(prompt) >= 3, None
```

### 自定义回调

```python
agent.on_state_change = lambda old, new: print(f"状态: {old} → {new}")
agent.on_image_generated = lambda url: print(f"生成成功: {url}")
```

## 📄 许可证

MIT License

## 👤 作者

Created with ❤️ by qwd
