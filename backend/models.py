from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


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
    enable_clarification: bool = False
    image_size: Optional[str] = "1792x1024"
    quality: Optional[str] = "high"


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


class RefineRequest(BaseModel):
    feedback: str


class RefinementHistoryEntry(BaseModel):
    feedback: str
    refined_prompt: str


class RefineResponse(BaseModel):
    action: str
    refined_prompt: Optional[str] = None
    image_url: Optional[str] = None
    refinement_history: List[RefinementHistoryEntry] = []
    error: Optional[str] = None


class AnalysisSuggestion(BaseModel):
    dimension: str
    description: str
    suggested_prompt: str


class AnalyzeResponse(BaseModel):
    action: str
    suggestions: List[AnalysisSuggestion] = []
    error: Optional[str] = None


class InpaintRequest(BaseModel):
    mask_data: str  # base64 encoded mask image
    edit_prompt: str
    image_url: Optional[str] = None


class InpaintResponse(BaseModel):
    action: str
    edited_image_url: Optional[str] = None
    error: Optional[str] = None


class HistoryActionType(str, Enum):
    INITIAL_GENERATE = "initial_generate"
    REFINEMENT = "refinement"
    INPAINT = "inpaint"
    ANALYSIS_SUGGESTION = "analysis_suggestion"
    STYLE_TRANSFER = "style_transfer"
    VARIANT_SELECT = "variant_select"
    HISTORY_RESTORE = "history_restore"


class HistoryEntry(BaseModel):
    id: str
    session_id: str
    action_type: HistoryActionType
    source_image_url: Optional[str] = None
    result_image_url: Optional[str] = None
    source_prompt: Optional[str] = None
    result_prompt: Optional[str] = None
    user_instruction: Optional[str] = None
    status: str = "success"  # success, failed, cancelled
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    is_current: bool = False


class HistoryListResponse(BaseModel):
    history: List[HistoryEntry]


class HistoryRestoreResponse(BaseModel):
    action: str
    image_url: Optional[str] = None
    prompt: Optional[str] = None
    history_entry: Optional[HistoryEntry] = None
    error: Optional[str] = None


class CapabilityStatus(str, Enum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    UNKNOWN = "unknown"


class CapabilityInfo(BaseModel):
    status: CapabilityStatus
    message: str = ""


class CapabilitiesResponse(BaseModel):
    image_generation: CapabilityInfo
    image_editing: CapabilityInfo
    image_analysis: CapabilityInfo


class UpscaleRequest(BaseModel):
    upscale_factor: int = 2  # 2 or 4


class UpscaleResponse(BaseModel):
    action: str
    upscaled_image_url: Optional[str] = None
    original_size: Optional[str] = None
    new_size: Optional[str] = None
    error: Optional[str] = None


class ReferenceGenerateRequest(BaseModel):
    reference_image: str  # base64 or URL
    description: str
    reference_strength: float = 0.5  # 0.0-1.0


class ReferenceGenerateResponse(BaseModel):
    action: str
    generated_image_url: Optional[str] = None
    used_prompt: Optional[str] = None
    error: Optional[str] = None


class RemoveBackgroundResponse(BaseModel):
    action: str
    image_url: Optional[str] = None
    error: Optional[str] = None


class ReplaceBackgroundRequest(BaseModel):
    background_description: str


class ReplaceBackgroundResponse(BaseModel):
    action: str
    image_url: Optional[str] = None
    error: Optional[str] = None
