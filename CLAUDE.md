# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI image generation agent with Vue 3 frontend and FastAPI backend. Uses LinkAPI (gemini-3.1-flash-lite-preview-thinking-minimal) to analyze/clarify user intent, then generates images via GPT-Image-2. Supports iterative refinement, inpainting, AI analysis, style transfer, and a unified history system.

## Common Commands

### Backend (FastAPI)
```bash
cd /Users/apple/Desktop/9901
PYTHONPATH=. python3 -m uvicorn backend.main:app --reload --port 8001
cd backend && pip install -r requirements.txt
```

### Frontend (Vue 3 + Vite)
```bash
cd /Users/apple/Desktop/9901/frontend
npm install
npm run dev        # http://localhost:5180
npm run build
npm run typecheck
npm test           # vitest run
npm run test:watch # vitest watch mode
npm run test:e2e   # playwright e2e tests
```

### Ralph (Autonomous Execution)
```bash
cd /Users/apple/Desktop/9901
cat prd.json       # Check current story status
```
Ralph reads `prd.json` and implements user stories autonomously. Each story has status `pending` / `in_progress` / `done`.

## Architecture

### Layers
```
backend/              FastAPI REST API (Python)
  main.py             All endpoints, CORS config, rate limiter middleware
  agent_service.py    ImageGenAgent wrapper, history recording
  session_manager.py  Session lifecycle
  models.py           Pydantic request/response models
  config.py           API keys, model names (env vars)
  rate_limiter.py     Sliding window rate limiter per IP
  question_pool.py    Clarification question templates
  templates.json      Prompt templates

image_gen_agent/      Core agent module (Python)
  agent.py            State machine: INIT→CLARIFYING→CONFIRMED→GENERATING→DONE
  state.py            SessionState dataclass, UserIntent, AgentState enum
  clarifier_with_llm.py  LLM-based intent clarification
  linkapi_image_client.py  Image generation via GPT-Image-2
  llm_client.py       Generic LLM API client
  prompt_builder.py   Prompt construction utilities
  api_client.py       LinkAPI HTTP client
  config.py           Agent-level config

frontend/             Vue 3 SPA (TypeScript)
  src/
    components/
      atoms/          Button, Card, Badge, Input, TextArea, Loading, TransitionWrapper, OfflineIndicator, LazyImage
      molecules/      ImageDisplay, ClarificationForm, RefinementChat, InpaintEditor, ImageAnalysis, HistoryPanel, VariantGallery, BatchView, ImageCompare, ImageEditor, PromptAutocomplete, TemplatesGallery, KeyboardShortcutsHelp, ConfirmationView, ErrorView, GeneratingView, TextInputForm, HistoryView
      organisms/      ImageGeneratorView (main orchestrator)
    composables/      useAgent (main state), useCapabilities, useKeyboardShortcuts, useLazyImage, useRateLimit, useServiceWorker, useSessionPersistence
    services/         api.ts, history.ts, settings.ts, analytics.ts
    types/index.ts    TypeScript interfaces
    tokens/tokens.css Design tokens (Indigo accent #6366F1, OKLCH color space)
```

### Key API Endpoints
| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/sessions` | Create session |
| POST | `/api/sessions/{id}/input` | Process user text |
| POST | `/api/sessions/{id}/clarify` | Submit clarification answers |
| POST | `/api/sessions/{id}/generate` | Generate image |
| POST | `/api/sessions/{id}/refine` | Iterative refinement via chat |
| POST | `/api/sessions/{id}/inpaint` | Mask-based editing |
| POST | `/api/sessions/{id}/analyze` | AI image analysis + suggestions |
| POST | `/api/sessions/{id}/variants` | Generate style variants |
| POST | `/api/sessions/{id}/generate-batch` | Batch generation |
| POST | `/api/sessions/{id}/remix` | Style remixing |
| POST | `/api/sessions/{id}/style-transfer` | Apply style to prompt |
| GET | `/api/sessions/{id}/history` | Unified history timeline |
| POST | `/api/sessions/{id}/history/{hid}/restore` | Restore to history point |
| POST | `/api/sessions/{id}/upscale` | Upscale image (2x/4x) |
| POST | `/api/sessions/{id}/reference-generate` | Reference-guided generation |
| POST | `/api/sessions/{id}/remove-background` | Remove image background |
| POST | `/api/sessions/{id}/replace-background` | Replace image background |
| GET | `/api/capabilities` | Check external service availability |
| POST | `/api/enhance-prompt` | LLM prompt enhancement |
| GET | `/api/styles` | Available style presets |
| GET | `/api/templates` | Template gallery |
| GET | `/api/prompts/suggestions` | Prompt suggestions |
| GET | `/api/question-pool` | Get question pool entries |
| POST | `/api/question-pool` | Add question pool entry |
| POST | `/api/question-pool/hit` | Record pool question hit |
| GET | `/api/question-pool/random` | Get random pool suggestions |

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

### Frontend Composables
- **useAgent**: Main state machine — session creation, input processing, generation, refinement, inpainting, analysis, history
- **useCapabilities**: Checks backend service availability, disables UI features when services down
- **useKeyboardShortcuts**: Global keyboard shortcuts
- **useRateLimit**: Client-side rate limiting
- **useSessionPersistence**: LocalStorage session recovery
- **useServiceWorker**: Offline support

## Configuration

- **Clarification LLM**: gemini-3.1-flash-lite-preview-thinking-minimal via LinkAPI
- **Image Generation**: GPT-Image-2 via LinkAPI
- **Image Editing**: SeedEdit via LinkAPI
- **Image Analysis**: GPT-4o multimodal via LinkAPI
- **API Key**: `LINK_API_KEY` env var (backend/config.py)
- **Rate Limiting**: Sliding window per IP, configurable per endpoint in rate_limiter.py

## External Dependencies

- Python: fastapi, uvicorn, httpx, pydantic, websockets, requests
- Frontend: Vue 3, Vite, TypeScript, Vitest, Playwright
- All external AI services accessed via LinkAPI proxy (https://api.linkapi.org)
