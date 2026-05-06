import os
import json
from pathlib import Path

# Load .env before importing config
_env_file = Path(__file__).resolve().parent.parent / ".env"
if _env_file.exists():
    for line in _env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip())

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import ProcessInputRequest, ClarifyRequest, ModifyRequest, SessionResponse, VariantsResponse, VariantImage, BatchGenerateResponse, RemixResponse, RemixStyleOption, StyleTransferRequest, StyleTransferResponse, RefineRequest, RefineResponse, AnalyzeResponse, InpaintRequest, InpaintResponse, HistoryEntry, HistoryListResponse, HistoryRestoreResponse, HistoryActionType, CapabilitiesResponse, CapabilityInfo, CapabilityStatus, UpscaleRequest, UpscaleResponse, ReferenceGenerateRequest, ReferenceGenerateResponse, RemoveBackgroundResponse, ReplaceBackgroundRequest, ReplaceBackgroundResponse
from .agent_service import AgentService
from .question_pool import get_question_pool, PoolEntry
from .config import LINK_API_KEY
from .rate_limiter import RateLimitMiddleware
from pydantic import BaseModel
from typing import Dict, List
from image_gen_agent.llm_client import LinkAPILLMClient, LLMMessage

app = FastAPI(title="AI Image Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RateLimitMiddleware)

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
        result = agent_service.process_input(
            session_id, request.text, request.negative_prompt,
            enable_clarification=request.enable_clarification,
            image_size=request.image_size, quality=request.quality
        )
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


@app.post("/api/sessions/{session_id}/variants", response_model=VariantsResponse)
async def generate_variants(session_id: str):
    """Generate 3 variant images based on the current session's prompt."""
    try:
        # Get the agent and current prompt
        agent = agent_service.session_manager.get(session_id)

        # Build the base prompt
        from image_gen_agent.prompt_builder import PromptBuilder
        prompt_builder = PromptBuilder()
        base_prompt = prompt_builder.build(agent.session.intent)

        # Generate 3 variants with modified prompts
        variant_prompts = [
            f"{base_prompt}, similar but with different composition and angle",
            f"{base_prompt}, similar but with different lighting and mood",
            f"{base_prompt}, similar but with different perspective and details"
        ]

        import asyncio

        async def generate_single_variant(prompt: str, index: int):
            try:
                # Create a temporary agent for parallel generation
                from image_gen_agent.linkapi_image_client import LinkAPIImageClient
                from image_gen_agent.config import LINK_API_KEY, IMAGE_MODEL

                api_client = LinkAPIImageClient(api_key=LINK_API_KEY, model=IMAGE_MODEL)

                # Generate the image
                response = api_client.generate(prompt=prompt)

                if response.is_success and response.image_url:
                    return {
                        "id": f"variant-{index + 1}",
                        "image_url": response.image_url,
                        "prompt": prompt
                    }
                return None
            except Exception as e:
                print(f"Error generating variant {index}: {e}")
                return None

        # Generate all variants in parallel
        tasks = [generate_single_variant(prompt, i) for i, prompt in enumerate(variant_prompts)]
        results = await asyncio.gather(*tasks)

        # Filter out failed generations
        variants = [v for v in results if v is not None]

        if len(variants) == 0:
            raise HTTPException(status_code=500, detail="Failed to generate any variants")

        return VariantsResponse(variants=variants)

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/generate-batch", response_model=BatchGenerateResponse)
async def generate_batch_images(session_id: str, count: int = 4):
    """Generate multiple images in parallel based on the current session's prompt."""
    try:
        if count < 1 or count > 4:
            raise HTTPException(status_code=400, detail="Count must be between 1 and 4")

        # Get the agent and current prompt
        agent = agent_service.session_manager.get(session_id)

        # Build the base prompt
        from image_gen_agent.prompt_builder import PromptBuilder
        prompt_builder = PromptBuilder()
        base_prompt = prompt_builder.build(agent.session.intent)

        # Create slightly varied prompts for each image to ensure variety
        varied_prompts = [
            f"{base_prompt} (variation {i+1})"
            for i in range(count)
        ]

        import asyncio

        async def generate_single_image(prompt: str, index: int):
            try:
                # Create a temporary agent for parallel generation
                from image_gen_agent.linkapi_image_client import LinkAPIImageClient
                from image_gen_agent.config import LINK_API_KEY, IMAGE_MODEL

                api_client = LinkAPIImageClient(api_key=LINK_API_KEY, model=IMAGE_MODEL)

                # Generate the image
                response = api_client.generate(prompt=prompt)

                if response.is_success and response.image_url:
                    return response.image_url
                return None
            except Exception as e:
                print(f"Error generating image {index}: {e}")
                return None

        # Generate all images in parallel
        tasks = [generate_single_image(prompt, i) for i, prompt in enumerate(varied_prompts)]
        results = await asyncio.gather(*tasks)

        # Filter out failed generations
        image_urls = [url for url in results if url is not None]

        if len(image_urls) == 0:
            raise HTTPException(status_code=500, detail="Failed to generate any images")

        return BatchGenerateResponse(
            image_urls=image_urls,
            prompt=base_prompt,
            count=len(image_urls)
        )

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/remix", response_model=RemixResponse)
async def remix_prompt(session_id: str):
    """Generate style variation prompts from the current session's intent."""
    try:
        agent = agent_service.session_manager.get(session_id)

        from image_gen_agent.prompt_builder import PromptBuilder
        prompt_builder = PromptBuilder()
        base_prompt = prompt_builder.build(agent.session.intent)

        llm = LinkAPILLMClient(api_key=LINK_API_KEY, max_tokens=600, temperature=0.9)

        system_prompt = """You are a creative image prompt stylist. Given a base image prompt, generate 4 distinct style variations.
Each variation should keep the core subject but apply a different artistic style, mood, or aesthetic.

Respond in this exact JSON format:
[
  {"style": "Style Name", "prompt": "the styled prompt here"},
  {"style": "Style Name", "prompt": "the styled prompt here"},
  {"style": "Style Name", "prompt": "the styled prompt here"},
  {"style": "Style Name", "prompt": "the styled prompt here"}
]

Style categories to draw from: cinematic, anime, watercolor, cyberpunk, minimalist, vintage, fantasy, noir, pop art, impressionist, surreal, pixel art, art deco, gothic, pastel, steampunk.
Only return the JSON array, nothing else."""

        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=f"Base prompt: {base_prompt}")
        ]

        response = llm.chat(messages)
        content = response.content.strip()

        # Parse JSON from response
        import json
        # Try to extract JSON from the response
        json_start = content.find('[')
        json_end = content.rfind(']') + 1
        if json_start >= 0 and json_end > json_start:
            options_raw = json.loads(content[json_start:json_end])
            options = [RemixStyleOption(style=o["style"], prompt=o["prompt"]) for o in options_raw[:4]]
        else:
            raise ValueError("Could not parse LLM response as JSON")

        return RemixResponse(original_prompt=base_prompt, options=options)

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Error in remix: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/style-transfer", response_model=StyleTransferResponse)
async def style_transfer(session_id: str, request: StyleTransferRequest):
    """Apply a target style to the current session's prompt using LLM."""
    try:
        agent = agent_service.session_manager.get(session_id)

        from image_gen_agent.prompt_builder import PromptBuilder
        prompt_builder = PromptBuilder()
        base_prompt = prompt_builder.build(agent.session.intent)

        llm = LinkAPILLMClient(api_key=LINK_API_KEY, max_tokens=400, temperature=0.7)

        system_prompt = f"""You are an expert at adapting image prompts to different artistic styles.
Given a base prompt and a target style, rewrite the prompt to match that style while preserving the core subject.

Target style: {request.style}

Rules:
- Keep the main subject and composition intact
- Adapt descriptive language to match the target style
- Add style-specific details (techniques, color palettes, textures)
- Output ONLY the rewritten prompt, nothing else"""

        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=f"Rewrite this prompt in {request.style} style: {base_prompt}")
        ]

        response = llm.chat(messages)
        styled_prompt = response.content.strip()

        return StyleTransferResponse(
            original_prompt=base_prompt,
            styled_prompt=styled_prompt,
            style=request.style
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Error in style transfer: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/inpaint", response_model=InpaintResponse)
async def inpaint_image(session_id: str, request: InpaintRequest):
    """Inpaint/edit a region of the generated image using AI."""
    try:
        result = agent_service.inpaint(session_id, request.mask_data, request.edit_prompt, request.image_url)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Error in inpaint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/analyze", response_model=AnalyzeResponse)
async def analyze_image(session_id: str):
    """Analyze generated image with AI and return optimization suggestions."""
    try:
        result = agent_service.analyze(session_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Error in analyze: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/upscale", response_model=UpscaleResponse)
async def upscale_image(session_id: str, request: UpscaleRequest):
    """Upscale a generated image to higher resolution."""
    try:
        result = agent_service.upscale(session_id, request.upscale_factor)
        if result.action == "error":
            raise HTTPException(status_code=400, detail=result.error)
        return result
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Error in upscale: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/reference-generate", response_model=ReferenceGenerateResponse)
async def reference_generate(session_id: str, request: ReferenceGenerateRequest):
    """Generate a new image guided by a reference image."""
    try:
        result = agent_service.reference_generate(
            session_id, request.reference_image, request.description, request.reference_strength
        )
        if result.action == "error":
            raise HTTPException(status_code=400, detail=result.error)
        return result
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Error in reference-generate: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/remove-background", response_model=RemoveBackgroundResponse)
async def remove_background(session_id: str):
    """Remove background from generated image."""
    try:
        result = agent_service.remove_background(session_id)
        if result.action == "error":
            raise HTTPException(status_code=400, detail=result.error)
        return result
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Error in remove-background: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/replace-background", response_model=ReplaceBackgroundResponse)
async def replace_background(session_id: str, request: ReplaceBackgroundRequest):
    """Replace background with AI-generated new background."""
    try:
        result = agent_service.replace_background(session_id, request.background_description)
        if result.action == "error":
            raise HTTPException(status_code=400, detail=result.error)
        return result
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Error in replace-background: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/refine", response_model=RefineResponse)
async def refine_image(session_id: str, request: RefineRequest):
    """Iteratively refine a generated image based on user feedback."""
    try:
        result = agent_service.refine(session_id, request.feedback)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"Error in refine: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/styles")
async def get_styles():
    """Return predefined style options for style transfer."""
    return {
        "styles": [
            {"id": "cinematic", "name": "电影风格", "description": "电影级光影和构图"},
            {"id": "anime", "name": "动漫风格", "description": "日系动漫画风"},
            {"id": "watercolor", "name": "水彩画", "description": "水彩画质感和笔触"},
            {"id": "cyberpunk", "name": "赛博朋克", "description": "霓虹灯和未来科技感"},
            {"id": "oil-painting", "name": "油画", "description": "经典油画笔触和色彩"},
            {"id": "minimalist", "name": "极简主义", "description": "简洁干净的设计风格"},
            {"id": "vintage", "name": "复古风格", "description": "怀旧复古色调"},
            {"id": "fantasy", "name": "奇幻风格", "description": "魔幻奇幻世界"},
            {"id": "pixel-art", "name": "像素艺术", "description": "复古像素游戏风格"},
            {"id": "impressionist", "name": "印象派", "description": "莫奈式印象派画风"},
            {"id": "pop-art", "name": "波普艺术", "description": "安迪沃霍尔式波普风格"},
            {"id": "noir", "name": "黑色风格", "description": "黑白电影 noir 风格"},
        ]
    }


@app.get("/api/capabilities", response_model=CapabilitiesResponse)
async def get_capabilities():
    """Check availability of external AI capabilities."""
    from .config import LINK_API_KEY

    # Image generation: check if API key is configured
    if LINK_API_KEY:
        gen_status = CapabilityStatus.AVAILABLE
        gen_msg = "图片生成服务可用"
    else:
        gen_status = CapabilityStatus.UNAVAILABLE
        gen_msg = "图片生成 API Key 未配置"

    # Image editing (SeedEdit): check if API key is configured
    if LINK_API_KEY:
        edit_status = CapabilityStatus.AVAILABLE
        edit_msg = "图片编辑服务可用"
    else:
        edit_status = CapabilityStatus.UNAVAILABLE
        edit_msg = "图片编辑 API Key 未配置"

    # Image analysis (multimodal): check if API key is configured
    if LINK_API_KEY:
        analysis_status = CapabilityStatus.AVAILABLE
        analysis_msg = "图片分析服务可用"
    else:
        analysis_status = CapabilityStatus.UNAVAILABLE
        analysis_msg = "图片分析 API Key 未配置"

    return CapabilitiesResponse(
        image_generation=CapabilityInfo(status=gen_status, message=gen_msg),
        image_editing=CapabilityInfo(status=edit_status, message=edit_msg),
        image_analysis=CapabilityInfo(status=analysis_status, message=analysis_msg)
    )


@app.get("/api/sessions/{session_id}/history", response_model=HistoryListResponse)
async def get_history(session_id: str):
    """Get the unified history for a session."""
    try:
        agent = agent_service.session_manager.get(session_id)
        history_data = agent.session.history
        entries = [HistoryEntry(**h) for h in history_data]
        return HistoryListResponse(history=entries)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/history/{history_id}/restore", response_model=HistoryRestoreResponse)
async def restore_history(session_id: str, history_id: str):
    """Restore a historical version as the current image."""
    try:
        result = agent_service.restore_history(session_id, history_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sessions/{session_id}/reset-stable", response_model=HistoryRestoreResponse)
async def reset_to_last_stable(session_id: str):
    """Reset to the last stable (successful) image version."""
    try:
        result = agent_service.reset_to_last_stable(session_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/sessions/{session_id}")
async def delete_session(session_id: str):
    agent_service.session_manager.delete(session_id)
    return {"status": "success"}


class EnhancePromptRequest(BaseModel):
    prompt: str


class EnhancePromptResponse(BaseModel):
    original: str
    enhanced: str
    suggestions: List[str]


@app.post("/api/enhance-prompt", response_model=EnhancePromptResponse)
async def enhance_prompt(request: EnhancePromptRequest):
    """Enhance a user prompt with AI suggestions for better image generation."""
    try:
        from image_gen_agent.llm_client import LinkAPILLMClient, LLMMessage

        llm = LinkAPILLMClient(api_key=LINK_API_KEY, max_tokens=500, temperature=0.7)

        system_prompt = """You are an expert at writing image generation prompts.
Your task is to enhance user prompts to create better, more detailed images.

Guidelines:
- Add relevant details about style, lighting, composition, and quality
- Be specific about artistic techniques or mediums
- Include mood and atmosphere descriptors
- Keep the core subject intact
- Use professional photography/art terminology

Respond in this format:
ENHANCED: [your enhanced prompt here]
SUGGESTIONS:
- [alternative style 1]
- [alternative style 2]
- [alternative style 3]"""

        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=f"Enhance this prompt: {request.prompt}")
        ]

        response = llm.chat(messages)
        content = response.content

        # Parse the response
        enhanced = request.prompt  # fallback
        suggestions = []

        if "ENHANCED:" in content:
            parts = content.split("ENHANCED:")[1].split("SUGGESTIONS:")
            enhanced = parts[0].strip()
            if len(parts) > 1:
                suggestion_text = parts[1].strip()
                suggestions = [s.strip("- ") for s in suggestion_text.split("\n") if s.strip().startswith("-")][:3]

        return EnhancePromptResponse(
            original=request.prompt,
            enhanced=enhanced,
            suggestions=suggestions if suggestions else [
                "Photorealistic style with professional lighting",
                "Digital art with vibrant colors",
                "Oil painting with classical composition"
            ]
        )

    except Exception as e:
        print(f"Error enhancing prompt: {e}")
        # Return original with basic suggestions on error
        return EnhancePromptResponse(
            original=request.prompt,
            enhanced=request.prompt,
            suggestions=[
                "Add more details about lighting and atmosphere",
                "Specify an art style or medium",
                "Include quality descriptors like 'high detail' or 'masterpiece'"
            ]
        )

@app.get("/api/prompts/suggestions")
async def get_prompt_suggestions():
    default_prompts = ["一只橘猫在窗台上晒太阳，印象派风格","未来城市的夜景，赛博朋克风格","一片樱花树林，新海诚动漫风格","一只可爱的柯基犬，穿着宇航服在月球上"]

    # Try pool first
    pool = get_question_pool()
    pool_entries = pool.get_random(count=4)
    if pool_entries:
        return {"prompts": [e.question for e in pool_entries]}

    # Try LLM
    llm = LinkAPILLMClient(api_key=LINK_API_KEY, max_tokens=200, temperature=1.2)
    system = "你是一个创意提示词助手。生成4个有趣的中文图像生成提示词，每行一个，用换行分隔。只返回提示词不要编号或任何解释。"
    messages = [LLMMessage(role="system", content=system), LLMMessage(role="user", content="给我4个创意图像生成提示词")]
    try:
        resp = llm.chat(messages)
        lines = [l.strip() for l in resp.content.replace("\r", "").split("\n") if l.strip()]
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


class QuestionPoolListResponse(BaseModel):
    entries: List[PoolEntry]


@app.get("/api/question-pool", response_model=QuestionPoolListResponse)
async def get_question_pool_entries(dimension: str = None):
    """Get question pool entries, optionally filtered by dimension."""
    pool = get_question_pool()
    if dimension:
        entries = pool.get_by_dimension(dimension)
    else:
        entries = pool.get_all()
    return QuestionPoolListResponse(entries=entries)


@app.post("/api/question-pool", response_model=PoolEntry)
async def add_question_pool_entry(entry: PoolEntry):
    """Add a new entry to the question pool."""
    pool = get_question_pool()
    return pool.add_entry(entry)


class QuestionPoolHitRequest(BaseModel):
    entry_id: str


@app.post("/api/question-pool/hit")
async def record_question_pool_hit(request: QuestionPoolHitRequest):
    """Record a hit on a question pool entry."""
    pool = get_question_pool()
    success = pool.record_hit(request.entry_id)
    if not success:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"status": "success"}


@app.get("/api/question-pool/random", response_model=QuestionPoolListResponse)
async def get_random_question_pool_entries(count: int = 5, dimension: str = None):
    """Get random question pool entries, weighted by usage."""
    pool = get_question_pool()
    entries = pool.get_random(count=count, dimension=dimension)
    return QuestionPoolListResponse(entries=entries)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
