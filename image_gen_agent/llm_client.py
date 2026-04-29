"""
LLM Client for intent clarification using OpenAI-compatible API.
LLM客户端模块：使用 OpenAI 兼容 API 进行意图澄清。

提供与大语言模型交互的统一接口，用于智能分析用户意图、生成文件名等任务。
"""

import requests
import json
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class LLMMessage:
    """
    LLM消息格式

    封装一次对话中的单条消息。
    """
    role: str       # 角色: "system", "user", "assistant"
    content: str    # 消息内容


@dataclass
class LLMResponse:
    """
    LLM响应容器

    包装LLM的完整返回结果。
    """
    content: str                       # 响应文本内容
    raw_response: Dict[str, Any]       # 原始完整响应
    usage: Optional[Dict[str, int]] = None  # token用量统计


class LLMClient:
    """
    OpenAI兼容的LLM客户端

    用于调用大语言模型进行意图澄清等任务。
    支持任意 OpenAI 兼容的 API 端点。
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.linkapi.org/v1",
        model: str = "gemini-3.1-flash-lite-preview-thinking-minimal",
        timeout: int = 60,
        max_tokens: int = 1000,
        temperature: float = 0.7
    ):
        """
        初始化LLM客户端

        Args:
            api_key: API密钥
            base_url: API基础URL地址
            model: 模型名称
            timeout: 请求超时时间（秒）
            max_tokens: 响应最大token数
            temperature: 采样温度（0-2，越高越随机）
        """
        self.api_key = api_key           # API密钥
        self.base_url = base_url.rstrip("/")  # API基础URL（去除末尾斜杠）
        self.model = model               # 模型名称
        self.timeout = timeout           # 请求超时
        self.max_tokens = max_tokens     # 最大输出token
        self.temperature = temperature   # 采样温度

    def chat(self, messages: List[LLMMessage]) -> LLMResponse:
        """
        发送聊天补全请求

        Args:
            messages: 消息列表

        Returns:
            LLMResponse: LLM响应对象
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # 构造请求体
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "max_tokens": self.max_tokens,
            "temperature": self.temperature
        }

        # 发送POST请求到 chat/completions 端点
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=self.timeout
        )
        response.raise_for_status()

        data = response.json()
        content = data["choices"][0]["message"]["content"]

        return LLMResponse(
            content=content,
            raw_response=data,
            usage=data.get("usage")
        )

    def generate_filename(self, prompt: str, max_words: int = 5) -> str:
        """
        用LLM将提示词总结为简短文件名

        Args:
            prompt: 图像生成提示词
            max_words: 文件名最大单词数

        Returns:
            简短安全的文件名（不含扩展名）
        """
        system_prompt = f"你是一个文件命名助手。根据图像描述生成{max_words}个英文单词的文件名，小写，下划线连接，不含扩展名。仅返回文件名，不要任何解释。"
        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=prompt)
        ]
        try:
            old_max = self.max_tokens
            self.max_tokens = 50
            response = self.chat(messages)
            self.max_tokens = old_max
            name = response.content.strip().strip('"').strip("'").strip('`')
            name = re.sub(r'[^\w]', '_', name).strip('_')
            name = re.sub(r'_+', '_', name)
            return name[:60] or "generated_image"
        except Exception:
            return "generated_image"

    def clarify_intent(self, user_input: str, current_intent: Optional[Dict] = None) -> Dict[str, Any]:
        """
        使用LLM分析用户意图并建议澄清问题

        Args:
            user_input: 用户的文本描述
            current_intent: 当前已提取的意图信息（如有）

        Returns:
            包含分析结果和建议问题的字典
        """
        system_prompt = """你是一个专业的图像生成提示词助手。你的任务是分析用户的图像生成需求，判断是否需要更多信息来生成高质量的图像。

你需要检查以下维度：
1. 主体 (Subject): 描述的主体是否清晰？
2. 风格 (Style): 是否指定了画面风格（写实、油画、动漫、水彩等）？
3. 氛围 (Atmosphere): 是否指定了氛围（明亮、神秘、浪漫、史诗等）？
4. 构图 (Composition): 是否指定了构图方式（特写、全景、鸟瞰等）？
5. 细节 (Details): 是否有足够的细节描述（颜色、光线、环境等）？

请用JSON格式回复：
{
    "needs_clarification": true/false,
    "confidence": 0-1,
    "missing_dimensions": ["style", "atmosphere", ...],
    "suggested_questions": [
        {
            "dimension": "style",
            "question": "您希望采用什么画面风格？",
            "options": ["写实风格", "油画风格", "动漫风格"]
        }
    ],
    "enhanced_description": "如果信息完整，这是优化后的描述"
}"""

        context = f"用户输入: {user_input}"
        if current_intent:
            context += f"\n已提取的意图: {current_intent}"

        messages = [
            LLMMessage(role="system", content=system_prompt),
            LLMMessage(role="user", content=context)
        ]

        try:
            response = self.chat(messages)
            import json
            result = json.loads(response.content)
            return result
        except Exception as e:
            # LLM调用失败时回退到简单规则判断
            return {
                "needs_clarification": len(user_input) < 20,
                "confidence": 0.5,
                "error": str(e),
                "suggested_questions": []
            }


class LinkAPILLMClient(LLMClient):
    """
    预配置的 LinkAPI LLM 客户端

    自动配置好 LinkAPI (https://api.linkapi.org) 的端点和默认模型。

    Example:
        client = LinkAPILLMClient(api_key="your-key")
    """

    def __init__(self, api_key: str, model: str = "gemini-3.1-flash-lite-preview-thinking-minimal", **kwargs):
        """
        初始化 LinkAPI 客户端

        Args:
            api_key: LinkAPI 密钥（从 https://api.linkapi.org 获取）
            model: 模型名称（默认: gemini-3.1-flash-lite-preview-thinking-minimal）
            **kwargs: 传递给 LLMClient 的额外参数
        """
        super().__init__(
            api_key=api_key,
            base_url="https://api.linkapi.org/v1",
            model=model,
            **kwargs
        )
