"""
LLM-based Clarifier for more intelligent intent clarification.
基于LLM的智能澄清器模块。

使用大语言模型（通过 LinkAPI）来分析用户意图并生成智能的澄清问题，
相比纯规则方式更加灵活和准确。
"""

import json
from typing import List, Tuple, Dict, Any, Optional

from .state import UserIntent, ClarificationQuestion
from .clarifier import Clarifier
from .llm_client import LLMClient, LLMMessage


class LLMClarifier(Clarifier):
    """
    基于LLM的智能意图澄清器

    继承自规则型 Clarifier，使用LLM进行更深入的意图分析。
    当LLM分析失败时会自动回退到父类的规则型分析。
    """

    def __init__(self, llm_client: LLMClient, use_llm: bool = True, **kwargs):
        """
        初始化LLM澄清器

        Args:
            llm_client: LLM客户端实例
            use_llm: 是否使用LLM（设为False可强制使用规则回退）
            **kwargs: 传递给父类 Clarifier 的额外参数
        """
        super().__init__(use_llm=use_llm, **kwargs)
        self.llm_client = llm_client

    def analyze(self, user_input: str) -> Tuple[bool, List[ClarificationQuestion], UserIntent]:
        """
        使用LLM分析用户输入，智能判断是否需要澄清

        Args:
            user_input: 用户的文本描述

        Returns:
            (needs_clarification, questions, extracted_intent):
                - needs_clarification: 是否需要澄清
                - questions: 澄清问题列表
                - extracted_intent: 提取的意图
        """
        # 先做规则型分析作为基准
        intent = self._extract_intent(user_input)

        # 尝试LLM分析
        try:
            llm_result = self._llm_analyze(user_input, intent)

            if llm_result:
                # 将LLM结果与规则提取结果合并
                intent = self._merge_intent(intent, llm_result.get("intent", {}))

                # 根据LLM分析结果判断是否需要澄清
                if llm_result.get("needs_clarification", False):
                    questions = self._llm_questions_to_clarification(
                        llm_result.get("suggested_questions", [])
                    )
                    return True, questions, intent

        except Exception as e:
            # LLM失败时回退到规则型分析
            print(f"[LLM Clarifier] Warning: LLM analysis failed ({e}), using rule-based fallback")

        # 回退到父类的规则型逻辑
        return super().analyze(user_input)

    def _llm_analyze(self, user_input: str, current_intent: UserIntent) -> Optional[Dict[str, Any]]:
        """
        调用LLM分析用户意图

        Args:
            user_input: 用户输入文本
            current_intent: 当前已提取的意图

        Returns:
            LLM分析结果字典，失败时返回None
        """
        system_prompt = """你是一个专业的图像生成意图分析助手。你的任务是分析用户的图像生成需求，判断是否需要澄清，并提取关键信息。

请分析以下维度：
1. 主体 (subject): 主要描绘对象是什么？
2. 风格 (style): 画面风格（写实、油画、动漫、水彩等）
3. 氛围 (atmosphere): 整体氛围（明亮、神秘、浪漫、史诗等）
4. 构图 (composition): 视角和构图方式
5. 细节 (details): 颜色、光线、背景等细节

你必须用JSON格式回复，格式如下：
{
    "needs_clarification": true/false,
    "confidence": 0.0-1.0,
    "intent": {
        "subject": "主体描述",
        "style": "风格",
        "atmosphere": "氛围",
        "composition": "构图",
        "details": {"key": "value"}
    },
    "missing_dimensions": ["style", "atmosphere"],
    "suggested_questions": [
        {
            "dimension": "style",
            "question": "您希望采用什么画面风格？",
            "options": ["写实风格", "油画风格", "动漫风格"]
        }
    ]
}

注意：
- 如果用户输入非常模糊（如只有一个词），needs_clarification 应为 true
- confidence 表示你对理解用户意图的置信度（0-1）
- 尽可能从用户输入中提取信息，不要编造"""

        user_content = f"用户输入: {user_input}\n\n请分析这个图像生成需求，返回JSON格式的分析结果。"

        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=user_content)
        ]

        response = self.llm_client.chat(messages)

        # 解析LLM返回的JSON
        content = response.content.strip()

        # 处理可能的代码块格式
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        result = json.loads(content)
        return result

    def _merge_intent(self, base: UserIntent, llm_intent: Dict[str, Any]) -> UserIntent:
        """
        将LLM提取的意图与基础意图合并

        LLM结果优先覆盖对应字段。

        Args:
            base: 规则提取的基础意图
            llm_intent: LLM分析出的意图信息

        Returns:
            合并后的 UserIntent 对象
        """
        if llm_intent.get("subject"):
            base.subject = llm_intent["subject"]
        if llm_intent.get("style"):
            base.style = llm_intent["style"]
        if llm_intent.get("atmosphere"):
            base.atmosphere = llm_intent["atmosphere"]
        if llm_intent.get("composition"):
            base.composition = llm_intent["composition"]
        if llm_intent.get("details"):
            base.details.update(llm_intent["details"])

        return base

    def _llm_questions_to_clarification(
        self,
        llm_questions: List[Dict[str, Any]]
    ) -> List[ClarificationQuestion]:
        """
        将LLM生成的问题转换为标准 ClarificationQuestion 对象

        Args:
            llm_questions: LLM生成的原始问题列表

        Returns:
            标准化的澄清问题列表
        """
        questions = []
        for q in llm_questions:
            questions.append(ClarificationQuestion(
                dimension=q.get("dimension", "general"),
                question=q.get("question", "请提供更多信息"),
                options=q.get("options")
            ))
        return questions


def create_linkapi_clarifier(api_key: str, model: str = "gemini-3.1-flash-lite-preview-thinking-minimal") -> LLMClarifier:
    """
    工厂函数：创建基于 LinkAPI 的 LLM 澄清器

    Args:
        api_key: LinkAPI 密钥
        model: 模型名称（默认: gemini-3.1-flash-lite-preview-thinking-minimal）

    Returns:
        配置好的 LLMClarifier 实例

    Example:
        clarifier = create_linkapi_clarifier(
            api_key="your-api-key",
            model="gemini-3.1-flash-lite-preview-thinking-minimal"
        )
    """
    from .llm_client import LinkAPILLMClient

    # 创建LinkAPI专用的LLM客户端
    llm_client = LinkAPILLMClient(
        api_key=api_key,
        model=model
    )

    return LLMClarifier(llm_client=llm_client)
