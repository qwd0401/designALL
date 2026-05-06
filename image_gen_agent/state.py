"""
State management for the image generation agent.
图像生成代理的状态管理模块。

定义代理工作流中的状态枚举和会话数据模型。
"""

from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


class AgentState(Enum):
    """
    代理工作流状态枚举

    状态流转: INIT → CLARIFYING → CONFIRMED → GENERATING → DONE
    """
    INIT = auto()        # 初始状态，等待用户输入
    CLARIFYING = auto()  # 澄清状态，正在向用户询问补充信息
    CONFIRMED = auto()   # 已确认，意图明确等待确认生成
    GENERATING = auto()  # 生成中，正在调用API生成图像
    DONE = auto()        # 完成，图像已成功生成
    ERROR = auto()       # 错误，生成过程中出现异常


@dataclass
class UserIntent:
    """
    用户图像生成意图数据模型

    存储用户对图像生成的各项需求描述。
    """
    original_input: str = ""   # 用户原始输入文本
    subject: str = ""          # 主体 - 主要描绘对象
    style: str = ""            # 风格 - 画面艺术风格（写实、油画、动漫等）
    atmosphere: str = ""       # 氛围 - 整体情绪和氛围（明亮、神秘、浪漫等）
    composition: str = ""      # 构图 - 视角和构图方式（特写、全景、鸟瞰等）
    details: Dict[str, Any] = field(default_factory=dict)  # 细节 - 额外的补充描述

    def to_dict(self) -> Dict[str, Any]:
        """将意图转换为字典格式"""
        return {
            "original_input": self.original_input,
            "subject": self.subject,
            "style": self.style,
            "atmosphere": self.atmosphere,
            "composition": self.composition,
            "details": self.details
        }


@dataclass
class ClarificationQuestion:
    """
    澄清问题数据模型

    当用户输入不够明确时，代理会生成澄清问题向用户询问。
    """
    dimension: str                        # 维度名称，如 "style", "subject", "atmosphere"
    question: str                         # 问题的具体文字
    options: Optional[List[str]] = None   # 可选的答案选项列表
    source: Optional[str] = None          # 来源标记: "pool" 或 "llm"


@dataclass
class SessionState:
    """
    会话状态数据模型

    跟踪一次完整图像生成会话的所有状态信息。
    """
    state: AgentState = AgentState.INIT                          # 当前代理状态
    intent: UserIntent = field(default_factory=UserIntent)       # 用户生成意图
    pending_questions: List[ClarificationQuestion] = field(default_factory=list)  # 待回答的澄清问题
    answers: Dict[str, str] = field(default_factory=dict)        # 用户已回答的内容
    generated_image_url: Optional[str] = None                    # 生成图像的URL
    error_message: Optional[str] = None                          # 错误信息
    refinement_history: List[Dict[str, str]] = field(default_factory=list)  # 迭代优化历史
    history: List[Dict[str, Any]] = field(default_factory=list)  # 统一历史记录

    def reset(self):
        """重置会话到初始状态"""
        self.state = AgentState.INIT
        self.intent = UserIntent()
        self.pending_questions = []
        self.answers = {}
        self.generated_image_url = None
        self.error_message = None
        self.refinement_history = []
        self.history = []
