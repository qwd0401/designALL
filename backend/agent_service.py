from typing import Dict
from image_gen_agent import ImageGenAgent
from image_gen_agent.linkapi_image_client import LinkAPIImageClient
from image_gen_agent.clarifier_with_llm import create_linkapi_clarifier
from .session_manager import SessionManager
from .models import SessionResponse, AgentStateEnum, ClarificationQuestion
from .config import LINK_API_KEY, CLARIFIER_MODEL, IMAGE_MODEL, MAX_RETRIES


class AgentService:
    def __init__(self):
        self.session_manager = SessionManager()

    def create_session(self) -> str:
        clarifier = create_linkapi_clarifier(api_key=LINK_API_KEY, model=CLARIFIER_MODEL)
        api_client = LinkAPIImageClient(api_key=LINK_API_KEY, model=IMAGE_MODEL)
        agent = ImageGenAgent(
            api_client=api_client,
            clarifier=clarifier
        )
        return self.session_manager.create(agent)

    def process_input(self, session_id: str, text: str, negative_prompt: str = None) -> SessionResponse:
        agent = self.session_manager.get(session_id)
        if negative_prompt:
            agent.session.intent.details["user_negative_prompt"] = negative_prompt
        result = agent.process_user_input(text)
        return self._format_response(session_id, result, agent.session.state)

    def submit_clarification(self, session_id: str, answers: Dict[str, str]) -> SessionResponse:
        agent = self.session_manager.get(session_id)
        result = agent.answer_clarification(answers)
        return self._format_response(session_id, result, agent.session.state)

    def modify_intent(self, session_id: str, modifications: Dict[str, str]) -> SessionResponse:
        agent = self.session_manager.get(session_id)
        result = agent.modify_intent(modifications)
        return self._format_response(session_id, result, agent.session.state)

    def generate(self, session_id: str) -> SessionResponse:
        agent = self.session_manager.get(session_id)
        # Prepend user negative prompt to default if provided
        user_neg = agent.session.intent.details.get("user_negative_prompt")
        if user_neg:
            default_neg = agent.prompt_builder.build_negative_prompt(agent.session.intent)
            combined_neg = f"{user_neg}, {default_neg}" if default_neg else user_neg
            # Monkey-patch the prompt_builder to return combined negative prompt
            original_build_neg = agent.prompt_builder.build_negative_prompt
            agent.prompt_builder.build_negative_prompt = lambda intent: combined_neg
            result = agent.confirm_and_generate()
            agent.prompt_builder.build_negative_prompt = original_build_neg
        else:
            result = agent.confirm_and_generate()
        return self._format_response(session_id, result, agent.session.state)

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
