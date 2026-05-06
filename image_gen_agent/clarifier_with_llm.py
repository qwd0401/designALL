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
    集成问题池：优先使用池中已有问题，减少LLM调用。
    """

    def __init__(self, llm_client: LLMClient, use_llm: bool = True, question_pool=None, **kwargs):
        super().__init__(use_llm=use_llm, **kwargs)
        self.llm_client = llm_client
        self.question_pool = question_pool

    def analyze(self, user_input: str) -> Tuple[bool, List[ClarificationQuestion], UserIntent]:
        intent = self._extract_intent(user_input)

        try:
            llm_result = self._llm_analyze(user_input, intent)

            if llm_result:
                intent = self._merge_intent(intent, llm_result.get("intent", {}))

                if llm_result.get("needs_clarification", False):
                    llm_questions = llm_result.get("suggested_questions", [])
                    questions = self._resolve_questions_with_pool(llm_questions)
                    return True, questions, intent

        except Exception as e:
            print(f"[LLM Clarifier] Warning: LLM analysis failed ({e}), using rule-based fallback")

        return super().analyze(user_input)

    def _resolve_questions_with_pool(
        self, llm_questions: List[Dict[str, Any]]
    ) -> List[ClarificationQuestion]:
        """Resolve questions using pool first, falling back to LLM."""
        resolved = []
        dimensions_from_pool = set()

        if self.question_pool:
            for q in llm_questions:
                dimension = q.get("dimension", "general")
                pool_entries = self.question_pool.get_by_dimension(dimension)

                if pool_entries:
                    # Use the most popular pool entry
                    best = max(pool_entries, key=lambda e: e.hit_count + e.usage_count)
                    resolved.append(ClarificationQuestion(
                        dimension=best.dimension,
                        question=best.question,
                        options=best.options or q.get("options"),
                        source="pool"
                    ))
                    self.question_pool.record_hit(best.id)
                    dimensions_from_pool.add(dimension)

        # Add LLM questions for dimensions not covered by pool
        for q in llm_questions:
            dimension = q.get("dimension", "general")
            if dimension not in dimensions_from_pool:
                resolved.append(ClarificationQuestion(
                    dimension=dimension,
                    question=q.get("question", "请提供更多信息"),
                    options=q.get("options"),
                    source="llm"
                ))
                # Auto-save new LLM question to pool
                if self.question_pool:
                    from .question_pool import PoolEntry
                    self.question_pool.add_entry(PoolEntry(
                        question=q.get("question", ""),
                        dimension=dimension,
                        options=q.get("options", []),
                    ))

        return resolved

    def _llm_analyze(self, user_input: str, current_intent: UserIntent) -> Optional[Dict[str, Any]]:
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

        content = response.content.strip()

        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        result = json.loads(content)
        return result

    def _merge_intent(self, base: UserIntent, llm_intent: Dict[str, Any]) -> UserIntent:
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
        questions = []
        for q in llm_questions:
            questions.append(ClarificationQuestion(
                dimension=q.get("dimension", "general"),
                question=q.get("question", "请提供更多信息"),
                options=q.get("options"),
                source="llm"
            ))
        return questions


def create_linkapi_clarifier(api_key: str, model: str = "gemini-3.1-flash-lite-preview-thinking-minimal", question_pool=None) -> LLMClarifier:
    from .llm_client import LinkAPILLMClient

    llm_client = LinkAPILLMClient(
        api_key=api_key,
        model=model
    )

    return LLMClarifier(llm_client=llm_client, question_pool=question_pool)
