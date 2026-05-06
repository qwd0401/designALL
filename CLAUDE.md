# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI image generation agent with Vue 3 frontend and FastAPI backend. Uses LinkAPI (gemini-3.1-flash-lite-preview-thinking-minimal) to analyze/clarify user intent, then generates images via GPT-Image-2. Supports iterative refinement, inpainting, AI analysis, style transfer, and a unified history system.

## Common Commands

### Backend (FastAPI)
```bash
PYTHONPATH=. python3 -m uvicorn backend.main:app --reload --port 8001
cd backend && pip install -r requirements.txt
pytest backend/test_phase4.py          # run backend tests
pytest backend/test_phase4.py -k "TestRefineEndpoint"  # single test class
```

### Frontend (Vue 3 + Vite)
```bash
cd frontend
npm install
npm run dev           # http://localhost:5180 (vite.config.ts)
npm run build
npm run typecheck
npm test              # vitest run
npm run test:watch    # vitest watch mode
npm run test:coverage # vitest with coverage
npm run test:e2e      # playwright e2e tests
npx vitest run src/composables/__tests__/useAgent.test.ts  # single test file
```

Vitest config: globals enabled, jsdom environment, v8 coverage. Test files matched by `src/**/*.{test,spec}.{js,ts}`.

### Docker
```bash
docker-compose up -d        # Frontend :80, Backend :8001, API docs :8001/docs
docker-compose logs -f
docker-compose down
```

### Ralph (Autonomous Execution)
```bash
cat prd.json    # Check current story status (pending/in_progress/done)
```

## Architecture

### Backend
```
backend/
  main.py             All API endpoints, CORS config, rate limiter middleware
  agent_service.py    ImageGenAgent wrapper, history recording
  session_manager.py  Session lifecycle
  models.py           Pydantic request/response models
  config.py           API keys, model names (env vars)
  rate_limiter.py     Sliding window rate limiter per IP
  question_pool.py    Clarification question templates
  templates.json      Prompt templates

image_gen_agent/      Core agent module
  agent.py            State machine: INIT→CLARIFYING→CONFIRMED→GENERATING→DONE
  state.py            SessionState dataclass, UserIntent, AgentState enum
  clarifier_with_llm.py  LLM-based intent clarification
  linkapi_image_client.py  Image generation via GPT-Image-2
  llm_client.py       Generic LLM API client
  prompt_builder.py   Prompt construction utilities
  api_client.py       LinkAPI HTTP client (extend BaseAPIClient for new image APIs)
  config.py           Agent-level config (same env vars as backend/config.py)
```

### Agent State Machine
```
INIT → CLARIFYING → CONFIRMED → GENERATING → DONE
                                              ↓
                                            ERROR
```
- **INIT**: Waiting for user input
- **CLARIFYING**: LLM asking clarifying questions about intent
- **CONFIRMED**: Intent clear, awaiting generation confirmation
- **GENERATING**: Calling image generation API
- **DONE**: Image generated successfully
- **ERROR**: Generation failed (includes retry logic)

### Frontend
```
frontend/src/
  components/         Atomic design: atoms/ → molecules/ → organisms/
                      ImageGeneratorView is the main orchestrator
  composables/        useAgent (main state machine), useCapabilities, useKeyboardShortcuts,
                      useLazyImage, useRateLimit, useServiceWorker, useSessionPersistence
  services/           api.ts (all API calls), history.ts, settings.ts, analytics.ts
  types/index.ts      TypeScript interfaces
  tokens/tokens.css   Design tokens (Indigo accent #6366F1, OKLCH color space)
```

**API base URL** (services/api.ts): In dev mode, calls go to `http://localhost:8001` directly. In production, relative URLs (`/api/...`) are used, relying on nginx reverse proxy. The `fetchWithRetry()` wrapper handles retries with exponential backoff on 5xx/429/network errors.

### Test Patterns

**Frontend (Vitest):**
- `vi.mock()` at module level for API/history/settings dependencies
- `vi.clearAllMocks()` / `vi.resetModules()` in `beforeEach`
- `vi.mocked(api.method).mockResolvedValue(...)` for API call simulation
- Manual `localStorage` mock via `Object.defineProperty(window, 'localStorage', ...)`
- Dynamic `await import(...)` after `vi.resetModules()` for fresh module state

**Backend (pytest):**
- `fastapi.testclient.TestClient` for HTTP-level testing
- `os.environ.setdefault('LINK_API_KEY', 'test-key')` before importing app
- `@patch.object(AgentService, 'method')` for service-layer mocking
- `@pytest.fixture(autouse=True)` to clear rate limiter state between tests
- Tests create sessions first, then hit feature endpoints

## Configuration

| Env Var | Default | Purpose |
|---------|---------|---------|
| `LINK_API_KEY` | `""` | LinkAPI key (required) |
| `CLARIFIER_MODEL` | `gemini-3.1-flash-lite-preview-thinking-minimal` | LLM for intent clarification |
| `IMAGE_MODEL` | `gpt-image-2` | Image generation model |
| `LINK_API_BASE_URL` | `https://api.linkapi.org` | LinkAPI base URL |
| `MAX_RETRIES` | `3` | Max retry attempts |
| `API_HOST` | `0.0.0.0` | Backend bind host |
| `API_PORT` | `8001` | Backend bind port |

All external AI services (clarification, image generation, image editing via SeedEdit, image analysis via GPT-4o multimodal) are accessed through the LinkAPI proxy.

## Deployment

Three-stage Dockerfile: frontend-builder (node:20-alpine) → backend (python:3.11-slim) → combined (nginx + uvicorn on ports 80+8001). `docker-compose.yml` uses the combined target with volume mounts for hot-reload. Nginx proxies `/api/` to the backend and serves the SPA with immutable caching on static assets.
