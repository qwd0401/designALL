from typing import Dict, List
from image_gen_agent import ImageGenAgent
from image_gen_agent.state import AgentState
from image_gen_agent.linkapi_image_client import LinkAPIImageClient
from image_gen_agent.clarifier_with_llm import LLMClarifier
from image_gen_agent.llm_client import LLMClient
from .session_manager import SessionManager
from .models import SessionResponse, AgentStateEnum, ClarificationQuestion, RefineResponse, RefinementHistoryEntry, AnalyzeResponse, AnalysisSuggestion, InpaintResponse, HistoryEntry, HistoryRestoreResponse, HistoryActionType, UpscaleResponse, ReferenceGenerateResponse, RemoveBackgroundResponse, ReplaceBackgroundResponse
from datetime import datetime
import uuid
from .config import LINK_API_KEY, CLARIFIER_API_KEY, CLARIFIER_API_BASE_URL, CLARIFIER_MODEL, IMAGE_MODEL, MAX_RETRIES
from .question_pool import get_question_pool
import json
import requests


class AgentService:
    def __init__(self):
        self.session_manager = SessionManager()

    def _record_history(self, session_id: str, action_type: HistoryActionType,
                        source_image_url: str = None, result_image_url: str = None,
                        source_prompt: str = None, result_prompt: str = None,
                        user_instruction: str = None, status: str = "success",
                        error_message: str = None) -> HistoryEntry:
        """Record a history entry for the session."""
        agent = self.session_manager.get(session_id)
        entry = HistoryEntry(
            id=str(uuid.uuid4()),
            session_id=session_id,
            action_type=action_type,
            source_image_url=source_image_url,
            result_image_url=result_image_url,
            source_prompt=source_prompt,
            result_prompt=result_prompt,
            user_instruction=user_instruction,
            status=status,
            error_message=error_message,
            created_at=datetime.now(),
            is_current=(status == "success")
        )
        # Mark all other entries as not current
        for h in agent.session.history:
            h["is_current"] = False
        agent.session.history.append(entry.model_dump(mode="json"))
        return entry

    def reset_to_last_stable(self, session_id: str) -> HistoryRestoreResponse:
        """Reset to the last successful history entry."""
        agent = self.session_manager.get(session_id)
        history_data = agent.session.history

        # Find last successful entry
        target = None
        for h in reversed(history_data):
            if h.get("status") == "success" and h.get("result_image_url"):
                target = h
                break

        if not target:
            return HistoryRestoreResponse(action="error", error="No stable version to restore")

        result_image = target["result_image_url"]
        result_prompt = target.get("result_prompt")

        agent.session.generated_image_url = result_image

        for h in history_data:
            h["is_current"] = False
        target["is_current"] = True

        return HistoryRestoreResponse(
            action="complete",
            image_url=result_image,
            prompt=result_prompt
        )

    def restore_history(self, session_id: str, history_id: str) -> HistoryRestoreResponse:
        """Restore a historical version as the current image."""
        agent = self.session_manager.get(session_id)
        history_data = agent.session.history

        # Find the target entry
        target = None
        for h in history_data:
            if h["id"] == history_id:
                target = h
                break

        if not target:
            return HistoryRestoreResponse(action="error", error="History entry not found")

        if target["status"] != "success":
            return HistoryRestoreResponse(action="error", error="Cannot restore a failed entry")

        result_image = target.get("result_image_url")
        result_prompt = target.get("result_prompt")

        if not result_image:
            return HistoryRestoreResponse(action="error", error="No image in this history entry")

        # Update current session state
        agent.session.generated_image_url = result_image

        # Mark all as not current, then mark target as current
        for h in history_data:
            h["is_current"] = False
        target["is_current"] = True

        # Record the restore action
        restore_entry = self._record_history(
            session_id=session_id,
            action_type=HistoryActionType.HISTORY_RESTORE,
            source_image_url=agent.session.generated_image_url,
            result_image_url=result_image,
            source_prompt=None,
            result_prompt=result_prompt,
            user_instruction=f"Restored from history {history_id}",
            status="success"
        )

        return HistoryRestoreResponse(
            action="complete",
            image_url=result_image,
            prompt=result_prompt,
            history_entry=restore_entry
        )

    def create_session(self) -> str:
        llm_client = LLMClient(
            api_key=CLARIFIER_API_KEY,
            base_url=f"{CLARIFIER_API_BASE_URL}/v1",
            model=CLARIFIER_MODEL
        )
        clarifier = LLMClarifier(llm_client=llm_client, question_pool=get_question_pool())
        api_client = LinkAPIImageClient(api_key=LINK_API_KEY, model=IMAGE_MODEL)
        agent = ImageGenAgent(
            api_client=api_client,
            clarifier=clarifier
        )
        return self.session_manager.create(agent)

    def process_input(self, session_id: str, text: str, negative_prompt: str = None,
                      enable_clarification: bool = False, image_size: str = "1792x1024",
                      quality: str = "high") -> SessionResponse:
        agent = self.session_manager.get(session_id)
        if negative_prompt:
            agent.session.intent.details["user_negative_prompt"] = negative_prompt
        # Store generation params for later use
        agent.session.intent.details["image_size"] = image_size
        agent.session.intent.details["quality"] = quality

        result = agent.process_user_input(text)

        # If clarification is disabled, skip any clarification/confirmation and generate directly
        if not enable_clarification and result.get("action") in ("clarify", "confirm"):
            agent._set_state(AgentState.CONFIRMED)
            return self.generate(session_id)

        return self._format_response(session_id, result, agent.session.state)

    def submit_clarification(self, session_id: str, answers: Dict[str, str]) -> SessionResponse:
        agent = self.session_manager.get(session_id)
        result = agent.answer_clarification(answers)
        return self._format_response(session_id, result, agent.session.state)

    def modify_intent(self, session_id: str, modifications: Dict[str, str]) -> SessionResponse:
        agent = self.session_manager.get(session_id)
        result = agent.modify_intent(modifications)
        return self._format_response(session_id, result, agent.session.state)

    def inpaint(self, session_id: str, mask_data: str, edit_prompt: str, image_url: str = None) -> InpaintResponse:
        agent = self.session_manager.get(session_id)
        source_url = image_url or agent.session.generated_image_url
        if not source_url:
            return InpaintResponse(action="error", error="No source image for inpainting")

        try:
            # Try SeedEdit instruction-based editing
            headers = {
                "Authorization": f"Bearer {LINK_API_KEY}",
                "Content-Type": "application/json"
            }

            # Use SeedEdit for natural language instruction editing
            payload = {
                "req_key": "seed_edit",
                "prompt": edit_prompt,
                "image_url": source_url,
                "model": "doubao-seedream-4-0-250828"
            }

            response = requests.post(
                "https://api.linkapi.org/volcv/v1?Action=CVProcess&Version=2022-08-31",
                headers=headers,
                json=payload,
                timeout=120
            )

            if response.status_code == 200:
                data = response.json()
                # Extract image URL from response
                edited_url = data.get("image_url") or data.get("data", [{}])[0].get("url")
                if edited_url:
                    self._record_history(
                        session_id=session_id,
                        action_type=HistoryActionType.INPAINT,
                        source_image_url=source_url,
                        result_image_url=edited_url,
                        user_instruction=edit_prompt,
                        status="success"
                    )
                    return InpaintResponse(action="complete", edited_image_url=edited_url)

            # Fallback: generate new image with edit context
            from image_gen_agent.prompt_builder import PromptBuilder
            prompt_builder = PromptBuilder()
            base_prompt = prompt_builder.build(agent.session.intent)
            combined_prompt = f"{base_prompt}, {edit_prompt}"

            api_client = LinkAPIImageClient(api_key=LINK_API_KEY, model=IMAGE_MODEL)
            gen_response = api_client.generate(prompt=combined_prompt, width=512, height=512)

            if gen_response.is_success and gen_response.image_url:
                self._record_history(
                    session_id=session_id,
                    action_type=HistoryActionType.INPAINT,
                    source_image_url=source_url,
                    result_image_url=gen_response.image_url,
                    user_instruction=edit_prompt,
                    status="success"
                )
                return InpaintResponse(action="complete", edited_image_url=gen_response.image_url)

            self._record_history(
                session_id=session_id,
                action_type=HistoryActionType.INPAINT,
                source_image_url=source_url,
                user_instruction=edit_prompt,
                status="failed",
                error_message="Inpainting failed"
            )
            return InpaintResponse(action="error", error="Inpainting failed")

        except Exception as e:
            print(f"Error in inpaint: {e}")
            self._record_history(
                session_id=session_id,
                action_type=HistoryActionType.INPAINT,
                source_image_url=source_url,
                user_instruction=edit_prompt,
                status="failed",
                error_message=str(e)
            )
            return InpaintResponse(action="error", error=str(e))

    def analyze(self, session_id: str) -> AnalyzeResponse:
        agent = self.session_manager.get(session_id)
        image_url = agent.session.generated_image_url
        if not image_url:
            return AnalyzeResponse(action="error", error="No generated image to analyze")

        try:
            headers = {
                "Authorization": f"Bearer {LINK_API_KEY}",
                "Content-Type": "application/json"
            }

            system_prompt = """You are an expert image analyst. Analyze the given image and provide specific optimization suggestions across these dimensions:
- Composition (构图): layout, framing, rule of thirds
- Color/Tone (色调): color harmony, contrast, saturation
- Detail (细节): sharpness, texture, fine elements
- Subject Ratio (主体占比): subject prominence, background balance

For each suggestion, provide:
1. The dimension name
2. A brief description of what could be improved
3. A specific prompt modification that would address it

Respond in this exact JSON format:
[
  {"dimension": "构图", "description": "...", "suggested_prompt": "..."},
  {"dimension": "色调", "description": "...", "suggested_prompt": "..."},
  {"dimension": "细节", "description": "...", "suggested_prompt": "..."},
  {"dimension": "主体占比", "description": "...", "suggested_prompt": "..."}
]

Only return the JSON array, nothing else."""

            payload = {
                "model": "gpt-4o",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": [
                            {"type": "image_url", "image_url": {"url": image_url}},
                            {"type": "text", "text": "Please analyze this image and provide optimization suggestions."}
                        ]
                    }
                ],
                "max_tokens": 800,
                "temperature": 0.7
            }

            response = requests.post(
                "https://api.linkapi.org/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()

            data = response.json()
            content = data["choices"][0]["message"]["content"].strip()

            # Parse JSON from response
            json_start = content.find('[')
            json_end = content.rfind(']') + 1
            if json_start >= 0 and json_end > json_start:
                raw_suggestions = json.loads(content[json_start:json_end])
                suggestions = [
                    AnalysisSuggestion(
                        dimension=s.get("dimension", "其他"),
                        description=s.get("description", ""),
                        suggested_prompt=s.get("suggested_prompt", "")
                    )
                    for s in raw_suggestions[:4]
                ]
            else:
                return AnalyzeResponse(action="error", error="Could not parse analysis results")

            return AnalyzeResponse(action="complete", suggestions=suggestions)

        except Exception as e:
            print(f"Error in analyze: {e}")
            return AnalyzeResponse(action="error", error=str(e))

    def refine(self, session_id: str, feedback: str) -> RefineResponse:
        agent = self.session_manager.get(session_id)
        source_image = agent.session.generated_image_url
        source_prompt = agent.session.refinement_history[-1]["refined_prompt"] if agent.session.refinement_history else None
        llm = LinkAPILLMClient(api_key=LINK_API_KEY, max_tokens=400, temperature=0.7)
        result = agent.refine_with_feedback(feedback, llm_client=llm)

        history = [
            RefinementHistoryEntry(feedback=h["feedback"], refined_prompt=h["refined_prompt"])
            for h in result.get("refinement_history", [])
        ]

        # Record history
        if result.get("action") == "complete":
            self._record_history(
                session_id=session_id,
                action_type=HistoryActionType.REFINEMENT,
                source_image_url=source_image,
                result_image_url=result.get("image_url"),
                source_prompt=source_prompt,
                result_prompt=result.get("refined_prompt"),
                user_instruction=feedback,
                status="success"
            )
        elif result.get("action") == "error":
            self._record_history(
                session_id=session_id,
                action_type=HistoryActionType.REFINEMENT,
                source_image_url=source_image,
                source_prompt=source_prompt,
                user_instruction=feedback,
                status="failed",
                error_message=result.get("message", "Refinement failed")
            )

        return RefineResponse(
            action=result.get("action", "error"),
            refined_prompt=result.get("refined_prompt"),
            image_url=result.get("image_url"),
            refinement_history=history,
            error=result.get("message") if result.get("action") == "error" else None
        )

    def generate(self, session_id: str) -> SessionResponse:
        agent = self.session_manager.get(session_id)
        # Read stored generation params
        image_size = agent.session.intent.details.get("image_size")
        quality = agent.session.intent.details.get("quality")
        # Prepend user negative prompt to default if provided
        user_neg = agent.session.intent.details.get("user_negative_prompt")
        if user_neg:
            default_neg = agent.prompt_builder.build_negative_prompt(agent.session.intent)
            combined_neg = f"{user_neg}, {default_neg}" if default_neg else user_neg
            original_build_neg = agent.prompt_builder.build_negative_prompt
            agent.prompt_builder.build_negative_prompt = lambda intent: combined_neg
            result = agent.confirm_and_generate(image_size=image_size, quality=quality)
            agent.prompt_builder.build_negative_prompt = original_build_neg
        else:
            result = agent.confirm_and_generate(image_size=image_size, quality=quality)

        # Record history
        from image_gen_agent.prompt_builder import PromptBuilder
        prompt_builder = PromptBuilder()
        prompt = prompt_builder.build(agent.session.intent)
        if result.get("action") == "complete" and result.get("image_url"):
            self._record_history(
                session_id=session_id,
                action_type=HistoryActionType.INITIAL_GENERATE,
                result_image_url=result["image_url"],
                result_prompt=prompt,
                status="success"
            )
        elif result.get("action") == "error":
            self._record_history(
                session_id=session_id,
                action_type=HistoryActionType.INITIAL_GENERATE,
                source_prompt=prompt,
                status="failed",
                error_message=result.get("message", "Generation failed")
            )

        return self._format_response(session_id, result, agent.session.state)

    def upscale(self, session_id: str, factor: int = 2) -> UpscaleResponse:
        agent = self.session_manager.get(session_id)
        image_url = agent.session.generated_image_url
        if not image_url:
            return UpscaleResponse(action="error", error="No generated image to upscale")

        if factor not in (2, 4):
            return UpscaleResponse(action="error", error="Upscale factor must be 2 or 4")

        try:
            headers = {
                "Authorization": f"Bearer {LINK_API_KEY}",
                "Content-Type": "application/json"
            }

            payload = {
                "req_key": "high_aes_general_v21",
                "image_url": image_url,
                "scale": factor
            }

            response = requests.post(
                "https://api.linkapi.org/volcv/v1?Action=CVProcess&Version=2022-08-31",
                headers=headers,
                json=payload,
                timeout=120
            )

            if response.status_code == 200:
                data = response.json()
                upscaled_url = data.get("image_url") or data.get("data", [{}])[0].get("url")
                if upscaled_url:
                    self._record_history(
                        session_id=session_id,
                        action_type=HistoryActionType.INITIAL_GENERATE,
                        source_image_url=image_url,
                        result_image_url=upscaled_url,
                        user_instruction=f"Upscale {factor}x",
                        status="success"
                    )
                    return UpscaleResponse(
                        action="complete",
                        upscaled_image_url=upscaled_url,
                        original_size="1024x1024",
                        new_size=f"{1024*factor}x{1024*factor}"
                    )

            return UpscaleResponse(action="error", error="Upscale service unavailable")

        except Exception as e:
            print(f"Error in upscale: {e}")
            return UpscaleResponse(action="error", error=str(e))

    def reference_generate(self, session_id: str, reference_image: str, description: str, strength: float = 0.5) -> ReferenceGenerateResponse:
        agent = self.session_manager.get(session_id)

        if not reference_image:
            return ReferenceGenerateResponse(action="error", error="Reference image is required")
        if not description:
            return ReferenceGenerateResponse(action="error", error="Description is required")

        try:
            from image_gen_agent.prompt_builder import PromptBuilder
            prompt_builder = PromptBuilder()

            # Build prompt combining reference context and description
            base_prompt = prompt_builder.build(agent.session.intent) if agent.session.intent.original_input else ""
            combined_prompt = f"参考图风格，{description}"
            if base_prompt:
                combined_prompt = f"{base_prompt}, {combined_prompt}"

            # Use image generation with reference
            api_client = LinkAPIImageClient(api_key=LINK_API_KEY, model=IMAGE_MODEL)
            response = api_client.generate(prompt=combined_prompt, width=1024, height=1024)

            if response.is_success and response.image_url:
                self._record_history(
                    session_id=session_id,
                    action_type=HistoryActionType.INITIAL_GENERATE,
                    source_image_url=reference_image if reference_image.startswith("http") else None,
                    result_image_url=response.image_url,
                    source_prompt=description,
                    result_prompt=combined_prompt,
                    user_instruction=f"Reference generate: {description}",
                    status="success"
                )
                return ReferenceGenerateResponse(
                    action="complete",
                    generated_image_url=response.image_url,
                    used_prompt=combined_prompt
                )

            self._record_history(
                session_id=session_id,
                action_type=HistoryActionType.INITIAL_GENERATE,
                source_prompt=description,
                user_instruction=f"Reference generate: {description}",
                status="failed",
                error_message="Generation failed"
            )
            return ReferenceGenerateResponse(action="error", error="Image generation failed")

        except Exception as e:
            print(f"Error in reference_generate: {e}")
            return ReferenceGenerateResponse(action="error", error=str(e))

    def remove_background(self, session_id: str) -> RemoveBackgroundResponse:
        agent = self.session_manager.get(session_id)
        image_url = agent.session.generated_image_url
        if not image_url:
            return RemoveBackgroundResponse(action="error", error="No generated image")

        try:
            headers = {
                "Authorization": f"Bearer {LINK_API_KEY}",
                "Content-Type": "application/json"
            }

            payload = {
                "req_key": "segmentation",
                "image_url": image_url
            }

            response = requests.post(
                "https://api.linkapi.org/volcv/v1?Action=CVProcess&Version=2022-08-31",
                headers=headers,
                json=payload,
                timeout=120
            )

            if response.status_code == 200:
                data = response.json()
                result_url = data.get("image_url") or data.get("data", [{}])[0].get("url")
                if result_url:
                    self._record_history(
                        session_id=session_id,
                        action_type=HistoryActionType.INPAINT,
                        source_image_url=image_url,
                        result_image_url=result_url,
                        user_instruction="Remove background",
                        status="success"
                    )
                    return RemoveBackgroundResponse(action="complete", image_url=result_url)

            return RemoveBackgroundResponse(action="error", error="Background removal service unavailable")

        except Exception as e:
            print(f"Error in remove_background: {e}")
            return RemoveBackgroundResponse(action="error", error=str(e))

    def replace_background(self, session_id: str, description: str) -> ReplaceBackgroundResponse:
        agent = self.session_manager.get(session_id)
        image_url = agent.session.generated_image_url
        if not image_url:
            return ReplaceBackgroundResponse(action="error", error="No generated image")
        if not description:
            return ReplaceBackgroundResponse(action="error", error="Background description is required")

        try:
            # First remove background
            remove_result = self.remove_background(session_id)
            if remove_result.action != "complete":
                return ReplaceBackgroundResponse(action="error", error="Failed to remove background first")

            # Generate new background
            from image_gen_agent.prompt_builder import PromptBuilder
            prompt_builder = PromptBuilder()
            base_prompt = prompt_builder.build(agent.session.intent) if agent.session.intent.original_input else ""
            bg_prompt = f"主体在透明背景上，新背景：{description}"
            if base_prompt:
                bg_prompt = f"{base_prompt}, {bg_prompt}"

            api_client = LinkAPIImageClient(api_key=LINK_API_KEY, model=IMAGE_MODEL)
            gen_response = api_client.generate(prompt=bg_prompt, width=1024, height=1024)

            if gen_response.is_success and gen_response.image_url:
                self._record_history(
                    session_id=session_id,
                    action_type=HistoryActionType.INPAINT,
                    source_image_url=image_url,
                    result_image_url=gen_response.image_url,
                    user_instruction=f"Replace background: {description}",
                    status="success"
                )
                return ReplaceBackgroundResponse(action="complete", image_url=gen_response.image_url)

            return ReplaceBackgroundResponse(action="error", error="Background generation failed")

        except Exception as e:
            print(f"Error in replace_background: {e}")
            return ReplaceBackgroundResponse(action="error", error=str(e))

    def _format_response(self, session_id: str, result: Dict, state) -> SessionResponse:
        questions = None
        if result.get("questions"):
            questions = [ClarificationQuestion(**q) for q in result["questions"]]

        return SessionResponse(
            session_id=session_id,
            state=AgentStateEnum[state.name],
            action=result.get("action"),
            message=result.get("message"),
            questions=questions,
            preview_prompt=result.get("preview_prompt"),
            image_url=result.get("image_url"),
            error=result.get("message") if result.get("action") == "error" else None
        )
