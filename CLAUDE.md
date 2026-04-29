# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Text-to-Image Generation Agent** with a Vue 3 frontend and FastAPI backend. The agent uses LinkAPI (gemini-3.1-flash-lite-preview-thinking-minimal) to analyze and clarify user intent, then generates images using GPT-Image-2.

## Common Commands

### Backend (FastAPI)
```bash
# Start API server (development)
cd backend && PYTHONPATH=/Users/apple/Desktop/9901 python3 -m uvicorn backend.main:app --reload --port 8001

# Install dependencies
cd backend && pip install -r requirements.txt

# API docs at http://localhost:8001/docs
```

### Frontend (Vue 3 + Vite)
```bash
cd frontend
npm install        # Install dependencies
npm run dev        # Start dev server (default: http://localhost:5173)
npm run build      # Production build
npm run typecheck  # Run TypeScript checks
```

### Python (Backend CLI)
```bash
# Quick image generation
python3 image.py

# Demo with auto-confirm
python3 quickstart_linkapi.py

# Mock mode (no API calls)
python3 demo_quick.py
```

### Deployment
```bash
# Docker Compose (production)
docker-compose up -d
docker-compose logs -f
docker-compose down

# Single container (simplified)
docker-compose --profile single up -d

# Local deployment script
./deploy.sh
./start-local.sh
```

## Architecture

### Project Structure
```
├── backend/                    # FastAPI REST API server
│   ├── main.py                # FastAPI app, CORS, endpoints
│   ├── agent_service.py       # ImageGenAgent wrapper
│   ├── session_manager.py     # Session lifecycle
│   └── models.py              # Pydantic request/response models
├── frontend/                   # Vue 3 SPA
│   ├── src/
│   │   ├── components/        # Vue components (atoms, molecules, organisms)
│   │   ├── composables/       # Vue composition API hooks
│   │   ├── services/api.ts     # REST API client
│   │   └── tokens/tokens.css  # Design tokens (Indigo)
│   └── vite.config.ts
└── image_gen_agent/           # Python core module
    ├── agent.py               # ImageGenAgent state machine
    ├── clarifier_with_llm.py  # LLM-based intent clarification
    └── linkapi_image_client.py # Image generation client
```

### State Machine (Python Backend)
```
INIT → CLARIFYING → CONFIRMED → GENERATING → DONE
```

### Frontend Flow
1. User enters text description
2. Backend returns clarification questions (if needed)
3. User answers questions
4. User confirms → Backend generates image
5. Frontend displays result

### API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/sessions` | Create new session |
| POST | `/api/sessions/{id}/input` | Process user input |
| POST | `/api/sessions/{id}/clarify` | Submit clarification answers |
| POST | `/api/sessions/{id}/generate` | Trigger image generation |
| DELETE | `/api/sessions/{id}` | Delete session |

## Configuration

- **Clarification LLM**: LinkAPI gemini-3.1-flash-lite-preview-thinking-minimal
- **Image Generation**: GPT-Image-2 via LinkAPI
- **Design Tokens**: Indigo (#6366F1) - modern style

## Deployment

### Files
- `Dockerfile` - Multi-stage build for frontend, backend, and combined image
- `docker-compose.yml` - Orchestration with nginx, backend services
- `nginx.conf` - Reverse proxy + static file serving
- `deploy.sh` - Build and prepare deployment package
- `start-local.sh` - Local development startup

### Services
- **Frontend**: Nginx serving Vue 3 build on port 80
- **Backend**: FastAPI on port 8001
- **API Documentation**: http://localhost:8001/docs

## Important Notes

1. **API Key**: Hardcoded for demo. In production, use environment variables.
2. **Session State**: Backend maintains session state per `session_id`.
3. **Clarification Questions**: Some may have `options` (dropdown), others are text input.
4. **Timeouts**: LinkAPI requests may timeout (120s). External service dependency.
