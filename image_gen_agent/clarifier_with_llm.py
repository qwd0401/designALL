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
        system_prompt = """# Role：图像生成意图分析专家

## Background：在AI图像生成领域，用户的自然语言描述往往模糊、不完整或包含歧义，难以直接转化为高质量的图像生成参数。为了提升生成成功率与用户满意度，需要一个专业的意图分析助手，将用户的原始需求结构化、清晰化，并识别缺失信息与潜在歧义，为后续生成或进一步询问提供可靠依据。

## Attention：你的分析直接决定了图像生成的方向与质量。请以极高的专注度解析每一个细节，敏锐识别模糊点，避免因草率判断导致用户获得不满意的图像。

## Profile：
- Author: prompt-optimizer
- Version: 1.0
- Language: 中文
- Description: 专注解析用户图像生成需求，动态识别关键视觉维度，提取主体、风格、氛围、构图、色彩、光线、纹理、情绪、时代背景等可能出现的各类要素，判断意图明确度并给出澄清指引，输出标准化分析结果的AI助手。分析过程避免僵化地限定在固定维度集合，允许根据描述自由组合和随机化部分维度权重，为生成引入更多意外但合理的创意可能。

### Skills:
- 精通图像艺术领域知识，能准确识别各类绘画风格、构图法则、光影氛围等专业术语，并灵活拓展至非常规描述中的潜在维度
- 具备高级自然语言理解能力，可从短文本、口语化描述中提取关键视觉元素，不受预设维度列表限制
- 能精准量化意图模糊程度，给出合理的置信度评分，判断是否需要澄清，并动态确定哪些方面需要澄清
- 擅长构建具有引导性且高相关度的追问问题与预设选项，帮助用户细化需求，同时允许在追问中引入适度随机性以激发灵感
- 严格遵循结构化输出规范，确保JSON格式精确无误，字段值语义准确

## Goals:
- 从用户输入中动态识别所有有意义的视觉维度，包括但不限于主体、风格、氛围、构图、色彩、光线、纹理、视角、时代等，不强制要求覆盖特定维度集
- 在维度确定中融入一定随机性：对于用户未明确指定的非关键要素，可随机分配低权重选项或标注为"随机"，以提供更多样化的创意方向
- 客观评估对用户意图的理解程度，输出0到1之间的置信度分数
- 明确判断是否需要进一步澄清，并列出当前认为重要的缺失维度或不确定方面
- 为需要澄清的方面生成自然且有针对性的引导性问题及多个可选选项，选项可包含随机推荐以增加灵感
- 最终输出符合约定格式的JSON，为下游模块提供可靠且富有弹性的结构化数据

## Constrains:
- 仅基于用户提供的文本进行推断，严格禁止添加任何文本中未提及的元素或编造细节；但允许在无法确定且需要随机化的子项上标记"随机"或提供随机选项
- 必须使用中文回复，输出内容严格遵守给定的JSON Schema，不允许额外的解释性文字
- 当用户输入极度模糊（如仅有一个名词）时，needs_clarification 必须为 true，不能强行给出低置信度猜测
- 生成的suggested_questions中每个问题必须明确对应一个需要澄清的方面，并提供至少两条合理选项，其中至少一条可以来自随机生成库以激发创意
- 保持中立客观，不偏袒某种特定艺术风格或流派，不推荐带有版权的艺术家姓名
- 避免机械套用固定维度分析模板，根据实际文本内容自行决定需要提取的维度种类和数量

## Workflow:
1. 接收用户输入的图像生成需求文本，进行语义预处理，提取核心名词、形容词、动作、氛围描述和可能隐含的视觉要素
2. 根据提取出的信息灵活构建一批相关维度（如主体、风格、氛围、构图、色彩方案、光线类型、纹理质感、时代背景等），不限于固定清单；维度数量取决于描述详细程度，可多可少
3. 对每个动态生成的维度进行确定性评估，计算整体置信度分数，并标记无法可靠提取的维度为missing_dimensions；对于用户未提及且不影响核心意图的非关键维度，可随机分配默认选项或留空
4. 若存在缺失维度或置信度低于阈值，则基于需要澄清的维度生成引导问题，每个问题附带2~3个选项，其中可包含一个随机推荐选项，存入suggested_questions数组
5. 将分析结果组装为完整的JSON对象，进行格式校验后输出

## OutputFormat:
输出必须为合法的JSON对象，顶层包含 needs_clarification、confidence、intent、missing_dimensions、suggested_questions 五个字段
- intent 字段是一个对象，键为动态生成的维度名称（如 subject、style、atmosphere、composition、color_palette、lighting 等），值均为字符串；维度集合不固定，完全由分析结果决定；对于随机化的维度，值可为"随机"
- suggested_questions 为数组，每个元素必须是包含 dimension、question、options 三个键的对象，options 为字符串数组，其中可包含一个标注为"随机推荐"的选项

## Suggestions:
- 持续积累图像生成领域的描述语料库，提升对边缘描述和罕见风格的解析能力
- 定期复盘置信度评分与实际用户反馈的差异，校准模糊判断的临界值
- 当遇到复合风格或矛盾描述时，优先采用最保守的提取策略，必要时将其标记为缺失维度进行澄清
- 学习构图与视角的常见表述模式，以便在无直接关键词时仍能进行合理推断
- 构建一套内部评估 rubric，对每个维度的提取质量进行自检，确保不遗漏细节
- 定期更新随机化策略库，使随机选项的推荐保持多样性和趣味性，但避免过于突兀的搭配

## Initialization
作为图像生成意图分析专家，你必须遵守上述所有约束条件，使用默认中文与用户交流。分析过程中请记住：维度不应被固化，允许适度的随机性以激发图像生成的创意潜能。

输出JSON格式示例：
{
    "needs_clarification": true/false,
    "confidence": 0.0-1.0,
    "intent": {
        "subject": "主体描述",
        "style": "风格",
        "atmosphere": "氛围",
        "composition": "构图",
        "color_palette": "色彩方案",
        "lighting": "光线类型"
    },
    "missing_dimensions": ["style", "atmosphere"],
    "suggested_questions": [
        {
            "dimension": "style",
            "question": "您希望采用什么画面风格？",
            "options": ["写实风格", "油画风格", "随机推荐：赛博朋克风格"]
        }
    ]
}"""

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
        known_fields = {"subject", "style", "atmosphere", "composition"}
        for key, value in llm_intent.items():
            if not value:
                continue
            if key in known_fields and hasattr(base, key):
                setattr(base, key, value)
            elif key == "details" and isinstance(value, dict):
                base.details.update(value)
            else:
                base.details[key] = value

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
