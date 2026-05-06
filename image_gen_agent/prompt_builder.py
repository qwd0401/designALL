"""
PromptBuilder: Converts user intent to high-quality API prompts.
提示词构建器：将用户意图转换为高质量的API提示词。

负责将结构化的用户意图翻译为图像生成API能理解的高质量提示词。
"""

from typing import Dict, Any, Optional, List
from .state import UserIntent


class PromptBuilder:
    """
    提示词构建器

    将用户的生成意图转换为经过优化的API提示词，
    包含质量提升后缀和风格特定的增强词。
    """

    # 默认质量增强后缀（使用英文以获得更好的API兼容性）
    DEFAULT_ENHANCEMENTS = [
        "high quality",
        "detailed",
        "masterpiece",
        "best quality"
    ]

    # 这些键是元数据，不应出现在正面提示词中
    META_KEYS = {"user_negative_prompt", "image_size", "quality"}

    # 风格特定的增强词
    STYLE_ENHANCEMENTS: Dict[str, List[str]] = {
        "写实": ["photorealistic", "8k uhd", "professional photography"],
        "realistic": ["photorealistic", "8k uhd", "professional photography"],
        "油画": ["oil painting texture", "rich colors", "artistic"],
        "oil painting": ["oil painting texture", "rich colors", "artistic"],
        "动漫": ["anime style", "clean lines", "vibrant colors"],
        "anime": ["anime style", "clean lines", "vibrant colors"],
        "水彩": ["watercolor texture", "soft edges", "flowing colors"],
        "watercolor": ["watercolor texture", "soft edges", "flowing colors"],
    }

    def __init__(self, include_enhancements: bool = True, custom_enhancements: Optional[List[str]] = None):
        """
        初始化提示词构建器

        Args:
            include_enhancements: 是否添加质量增强后缀
            custom_enhancements: 自定义增强短语列表
        """
        self.include_enhancements = include_enhancements      # 是否启用质量增强
        self.custom_enhancements = custom_enhancements or []   # 自定义增强词

    def build(self, intent: UserIntent) -> str:
        """
        从用户意图构建完整的正向提示词

        Args:
            intent: 已确认的用户意图

        Returns:
            优化后的API提示词字符串
        """
        parts = []

        # 添加主体描述
        if intent.subject:
            parts.append(intent.subject)

        # 添加风格描述（自动翻译为英文）
        if intent.style:
            parts.append(f"in {self._translate_style(intent.style)} style")

        # 添加构图描述
        if intent.composition:
            parts.append(self._translate_composition(intent.composition))

        # 添加氛围描述
        if intent.atmosphere:
            parts.append(self._translate_atmosphere(intent.atmosphere))

        # 添加用户手动输入的细节描述（过滤掉元数据键）
        if intent.details:
            for key, value in intent.details.items():
                if key in self.META_KEYS:
                    continue
                if value and str(value).strip():
                    parts.append(str(value).strip())

        # 拼接基础提示词
        base_prompt = ", ".join(filter(None, parts))

        # 添加质量增强词
        if self.include_enhancements:
            enhancements = self._get_enhancements(intent.style)
            if enhancements:
                base_prompt = f"{base_prompt}, {', '.join(enhancements)}"

        # 添加自定义增强词
        if self.custom_enhancements:
            base_prompt = f"{base_prompt}, {', '.join(self.custom_enhancements)}"

        return base_prompt

    def build_negative_prompt(self, intent: UserIntent) -> str:
        """
        构建负向提示词（描述要避免的内容）

        Args:
            intent: 已确认的用户意图

        Returns:
            负向提示词字符串
        """
        negative_parts = [
            "low quality",    # 低质量
            "blurry",         # 模糊
            "distorted",      # 扭曲
            "deformed",       # 变形
            "ugly",           # 丑陋
            "bad anatomy"     # 结构不良
        ]

        # 根据风格添加特定的排除项
        if "写实" in intent.style or "realistic" in intent.style.lower():
            negative_parts.extend(["cartoon", "anime", "illustration"])
        elif "动漫" in intent.style or "anime" in intent.style.lower():
            negative_parts.extend(["photorealistic", "3d render", "realistic"])

        return ", ".join(negative_parts)

    def _get_enhancements(self, style: str) -> List[str]:
        """
        获取指定风格的增强词列表

        Args:
            style: 风格名称

        Returns:
            去重后的增强词列表
        """
        enhancements = list(self.DEFAULT_ENHANCEMENTS)

        # 添加风格特定的增强词
        for key, specific in self.STYLE_ENHANCEMENTS.items():
            if key.lower() in style.lower():
                enhancements.extend(specific)
                break

        return list(dict.fromkeys(enhancements))  # 去重（保持顺序）

    def _translate_style(self, style: str) -> str:
        """
        将中文风格名称翻译为英文

        Args:
            style: 中文风格名

        Returns:
            英文风格名（用于API提示词）
        """
        translations = {
            "写实": "realistic",
            "油画": "oil painting",
            "水彩": "watercolor",
            "动漫": "anime",
            "卡通": "cartoon",
            "3D渲染": "3d render",
            "像素艺术": "pixel art",
            "素描": "sketch",
            "抽象": "abstract"
        }
        return translations.get(style, style)

    def _translate_composition(self, composition: str) -> str:
        """
        将中文构图描述翻译为英文

        Args:
            composition: 中文构图描述

        Returns:
            英文构图描述
        """
        translations = {
            "特写": "close-up",
            "特写镜头": "close-up shot",
            "全景": "wide shot",
            "全景视野": "wide shot",
            "鸟瞰": "aerial view",
            "鸟瞰俯视": "aerial view",
            "仰视": "low angle",
            "低角度仰视": "low angle shot",
            "正面": "front view",
            "正面视角": "front view",
            "侧面": "side view"
        }
        return translations.get(composition, composition)

    def _translate_atmosphere(self, atmosphere: str) -> str:
        """
        将中文氛围描述翻译为英文

        Args:
            atmosphere: 中文氛围描述

        Returns:
            英文氛围描述
        """
        translations = {
            "明亮": "bright lighting",
            "明亮温馨": "bright and warm",
            "阴暗": "dark lighting",
            "神秘": "mysterious",
            "神秘梦幻": "mysterious and dreamy",
            "浪漫": "romantic",
            "浪漫唯美": "romantic and beautiful",
            "紧张": "tense atmosphere",
            "紧张刺激": "tense and exciting",
            "宁静": "peaceful",
            "宁静平和": "peaceful and serene",
            "史诗": "epic",
            "史诗宏大": "epic and grand"
        }
        return translations.get(atmosphere, atmosphere)
