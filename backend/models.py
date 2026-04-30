from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum


class AgentStateEnum(str, Enum):
    INIT = "INIT"
    CLARIFYING = "CLARIFYING"
    CONFIRMED = "CONFIRMED"
    GENERATING = "GENERATING"
    DONE = "DONE"
    ERROR = "ERROR"


class ClarificationQuestion(BaseModel):
    dimension: str
    question: str
    options: Optional[List[str]] = None


class SessionResponse(BaseModel):
    session_id: str
    state: AgentStateEnum
    action: Optional[str] = None
    message: Optional[str] = None
    questions: Optional[List[ClarificationQuestion]] = None
    preview_prompt: Optional[str] = None
    image_url: Optional[str] = None
    error: Optional[str] = None


class ProcessInputRequest(BaseModel):
    text: str
    negative_prompt: Optional[str] = None


class ClarifyRequest(BaseModel):
    answers: Dict[str, str]


class ModifyRequest(BaseModel):
    modifications: Dict[str, str]


class VariantImage(BaseModel):
    id: str
    image_url: str
    prompt: str


class VariantsResponse(BaseModel):
    variants: List[VariantImage]


class BatchGenerateResponse(BaseModel):
    image_urls: List[str]
    prompt: str
    count: int


class RemixStyleOption(BaseModel):
    style: str
    prompt: str


class RemixResponse(BaseModel):
    original_prompt: str
    options: List[RemixStyleOption]


class StyleTransferRequest(BaseModel):
    style: str


class StyleTransferResponse(BaseModel):
    original_prompt: str
    styled_prompt: str
    style: str
