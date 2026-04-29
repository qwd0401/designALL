from typing import Dict, Optional
from uuid import uuid4
from datetime import datetime
from image_gen_agent import ImageGenAgent


class SessionManager:
    def __init__(self):
        self._sessions: Dict[str, dict] = {}

    def create(self, agent: ImageGenAgent) -> str:
        session_id = str(uuid4())
        self._sessions[session_id] = {
            "agent": agent,
            "created_at": datetime.utcnow()
        }
        return session_id

    def get(self, session_id: str) -> ImageGenAgent:
        if session_id not in self._sessions:
            raise ValueError(f"Session {session_id} not found")
        return self._sessions[session_id]["agent"]

    def get_session_id(self, agent: ImageGenAgent) -> str:
        for sid, data in self._sessions.items():
            if data["agent"] is agent:
                return sid
        raise ValueError("Agent not found in any session")

    def delete(self, session_id: str):
        self._sessions.pop(session_id, None)
