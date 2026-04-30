from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import ProcessInputRequest, ClarifyRequest, ModifyRequest, SessionResponse
from .agent_service import AgentService
from .config import LINK_API_KEY
from pydantic import BaseModel
from typing import Dict, List
from image_gen_agent.llm_client import LinkAPILLMClient, LLMMessage
import json
import os

app = FastAPI(title="AI Image Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent_service = AgentService()


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/api/sessions", response_model=SessionResponse)
async def create_session():
    session_id = agent_service.create_session()
    return SessionResponse(
        session_id=session_id,
        state="INIT"
    )


@app.post("/api/sessions/{session_id}/input", response_model=SessionResponse)
async def process_input(session_id: str, request: ProcessInputRequest):
    try:
        result = agent_service.process_input(session_id, request.text)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/clarify", response_model=SessionResponse)
async def submit_clarification(session_id: str, request: ClarifyRequest):
    try:
        result = agent_service.submit_clarification(session_id, request.answers)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/modify", response_model=SessionResponse)
async def modify_intent(session_id: str, request: ModifyRequest):
    try:
        result = agent_service.modify_intent(session_id, request.modifications)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/generate", response_model=SessionResponse)
async def generate_image(session_id: str):
    try:
        result = agent_service.generate(session_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/sessions/{session_id}")
async def delete_session(session_id: str):
    agent_service.session_manager.delete(session_id)
    return {"status": "success"}

@app.get("/api/prompts/suggestions")
async def get_prompt_suggestions():
    llm = LinkAPILLMClient(api_key=LINK_API_KEY, max_tokens=200, temperature=1.2)
    system = "你是一个创意提示词助手。生成4个有趣的中文图像生成提示词，每行一个，用换行分隔。只返回提示词不要编号或任何解释。"
    messages = [LLMMessage(role="system", content=system), LLMMessage(role="user", content="给我4个创意图像生成提示词")]
    default_prompts = ["一只橘猫在窗台上晒太阳，印象派风格","未来城市的夜景，赛博朋克风格","一片樱花树林，新海诚动漫风格","一只可爱的柯基犬，穿着宇航服在月球上"]
    try:
        resp = llm.chat(messages)
        lines = [l.strip() for l in resp.content.replace("\r", "").split("\n") if l.strip()]
        # 去除编号前缀如 "1. " "1、" "- "
        import re
        clean = []
        for l in lines:
            l = re.sub(r'^[\d]+[\.\、\)\s\-]+', '', l).strip()
            if len(l) > 5: clean.append(l)
        return {"prompts": clean[:4] if clean else default_prompts}
    except Exception:
        return {"prompts": default_prompts}

class Template(BaseModel):
    id: str
    title: str
    description: str
    icon: str
    prompt: str
    category: str


class TemplatesResponse(BaseModel):
    templates: List[Template]


def load_templates() -> List[Template]:
    templates_path = os.path.join(os.path.dirname(__file__), 'templates.json')
    with open(templates_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return [Template(**item) for item in data]


@app.get("/api/templates", response_model=TemplatesResponse)
async def get_templates():
    try:
        templates = load_templates()
        return TemplatesResponse(templates=templates)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load templates: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
