"""
Clarifier: Analyzes user input and generates clarification questions.
澄清器模块：分析用户输入并生成澄清问题。

当用户输入不够具体时，自动识别缺失的信息维度并生成引导性问题。
"""

import re
from typing import List, Tuple, Optional
from .state import UserIntent, ClarificationQuestion


class Clarifier:
    """
    意图澄清器

    分析用户输入，判断是否需要补充信息。使用基于规则的关键词匹配方式，
    可扩展为使用LLM进行更智能的分析。
    """

    # 风格关键词库 - 用于匹配用户输入中是否已包含风格描述
    STYLE_KEYWORDS = [
        "油画", "水彩", "素描", "卡通", "动漫", "写实", "抽象",
        "oil painting", "watercolor", "sketch", "cartoon", "anime",
        "realistic", "abstract", "photorealistic", "3d render",
        "digital art", "illustration", "concept art", "pixel art"
    ]

    # 氛围关键词库 - 用于匹配用户输入中是否已包含氛围描述
    ATMOSPHERE_KEYWORDS = [
        "明亮", "阴暗", "神秘", "浪漫", "紧张", "宁静", "欢快",
        "bright", "dark", "mysterious", "romantic", "tense", "peaceful",
        "cheerful", "gloomy", "epic", "dreamy", "cinematic", "fantasy"
    ]

    # 构图关键词库 - 用于匹配用户输入中是否已包含构图描述
    COMPOSITION_KEYWORDS = [
        "特写", "全景", "鸟瞰", "仰视", "正面", "侧面",
        "close-up", "wide shot", "aerial view", "low angle", "portrait",
        "landscape", "symmetrical", "rule of thirds", "centered"
    ]

    def __init__(self, llm_client=None, use_llm: bool = False):
        """
        初始化澄清器

        Args:
            llm_client: LLM客户端，用于智能澄清（可选）
            use_llm: 是否启用LLM进行澄清
        """
        self.llm_client = llm_client
        self.use_llm = use_llm and llm_client is not None

    def analyze(self, user_input: str) -> Tuple[bool, List[ClarificationQuestion], UserIntent]:
        """
        分析用户输入，判断是否需要澄清

        Args:
            user_input: 用户的文本描述

        Returns:
            (needs_clarification, questions, extracted_intent):
                - needs_clarification: 是否需要澄清
                - questions: 需要向用户提问的澄清问题列表
                - extracted_intent: 从输入中提取的意图信息
        """
        intent = self._extract_intent(user_input)
        questions = []

        # 检查缺失的信息维度，生成对应的澄清问题
        if not intent.style:
            questions.append(self._create_style_question())

        if not intent.atmosphere:
            questions.append(self._create_atmosphere_question())

        if not intent.composition:
            questions.append(self._create_composition_question())

        # 如果输入过短，追问更多细节
        if len(user_input) < 10:
            questions.append(ClarificationQuestion(
                dimension="details",
                question="您能描述更多细节吗？比如场景中的具体元素、颜色偏好等。",
                options=None
            ))

        needs_clarification = len(questions) > 0
        return needs_clarification, questions, intent

    def _extract_intent(self, user_input: str) -> UserIntent:
        """
        从用户输入中提取意图信息

        通过关键词匹配识别风格、氛围、构图等维度。

        Args:
            user_input: 用户输入文本

        Returns:
            提取的 UserIntent 对象
        """
        intent = UserIntent(original_input=user_input)

        # 检测风格关键词
        for keyword in self.STYLE_KEYWORDS:
            if keyword.lower() in user_input.lower():
                intent.style = keyword
                break

        # 检测氛围关键词
        for keyword in self.ATMOSPHERE_KEYWORDS:
            if keyword.lower() in user_input.lower():
                intent.atmosphere = keyword
                break

        # 检测构图关键词
        for keyword in self.COMPOSITION_KEYWORDS:
            if keyword.lower() in user_input.lower():
                intent.composition = keyword
                break

        # 提取主体（简单启发式：移除已匹配的风格/氛围/构图词后剩余的文本）
        subject = user_input
        for keywords in [self.STYLE_KEYWORDS, self.ATMOSPHERE_KEYWORDS, self.COMPOSITION_KEYWORDS]:
            for kw in keywords:
                subject = re.sub(rf'\b{re.escape(kw)}\b', '', subject, flags=re.IGNORECASE)
        intent.subject = subject.strip().strip(',').strip()

        return intent

    def _create_style_question(self) -> ClarificationQuestion:
        """生成风格维度的澄清问题"""
        return ClarificationQuestion(
            dimension="style",
            question="您希望采用什么画面风格？",
            options=["写实风格", "油画风格", "水彩风格", "动漫风格", "3D渲染", "像素艺术"]
        )

    def _create_atmosphere_question(self) -> ClarificationQuestion:
        """生成氛围维度的澄清问题"""
        return ClarificationQuestion(
            dimension="atmosphere",
            question="您希望营造什么样的氛围？",
            options=["明亮温馨", "神秘梦幻", "史诗宏大", "宁静平和", "紧张刺激", "浪漫唯美"]
        )

    def _create_composition_question(self) -> ClarificationQuestion:
        """生成构图维度的澄清问题"""
        return ClarificationQuestion(
            dimension="composition",
            question="您希望采用什么构图方式？",
            options=["特写镜头", "全景视野", "正面视角", "鸟瞰俯视", "低角度仰视"]
        )

    def update_intent_from_answer(self, intent: UserIntent, question: ClarificationQuestion, answer: str) -> UserIntent:
        """
        根据用户对澄清问题的回答更新意图

        Args:
            intent: 当前的用户意图
            question: 被回答的澄清问题
            answer: 用户的回答内容

        Returns:
            更新后的意图对象
        """
        if question.dimension == "style":
            intent.style = answer
        elif question.dimension == "atmosphere":
            intent.atmosphere = answer
        elif question.dimension == "composition":
            intent.composition = answer
        elif question.dimension == "details":
            intent.details["additional"] = answer

        return intent
