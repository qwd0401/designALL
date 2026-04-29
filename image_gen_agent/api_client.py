"""
APIClient: Abstract base class for image generation API clients.
API客户端模块：图像生成API客户端的抽象基类。

定义了生图API客户端的统一接口，所有具体的API实现都应继承自 BaseAPIClient。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any, BinaryIO
from enum import Enum


class APIStatus(Enum):
    """API调用状态枚举"""
    SUCCESS = "success"           # 调用成功
    ERROR = "error"               # 调用失败（通用错误）
    TIMEOUT = "timeout"           # 请求超时
    RATE_LIMITED = "rate_limited" # 触发限流
    INVALID_PROMPT = "invalid_prompt"  # 提示词不合法


@dataclass
class APIResponse:
    """
    API响应数据容器

    统一封装所有API调用的返回结果。
    """
    status: APIStatus                     # 调用状态
    image_url: Optional[str] = None       # 生成图像的URL地址
    image_data: Optional[bytes] = None    # 图像二进制数据（可选下载）
    error_message: Optional[str] = None   # 错误详细信息
    metadata: Dict[str, Any] = None       # 附加元数据（token用量、修订提示词等）

    def __post_init__(self):
        """初始化后处理：确保metadata不为None"""
        if self.metadata is None:
            self.metadata = {}

    @property
    def is_success(self) -> bool:
        """判断API调用是否成功"""
        return self.status == APIStatus.SUCCESS


class BaseAPIClient(ABC):
    """
    图像生成API客户端抽象基类

    所有具体的API客户端实现都应继承此类，并实现 generate() 和 validate_prompt() 方法。
    """

    def __init__(self, api_key: Optional[str] = None, timeout: int = 60, max_retries: int = 3):
        """
        初始化API客户端

        Args:
            api_key: API密钥
            timeout: 请求超时时间（秒）
            max_retries: 失败重试最大次数
        """
        self.api_key = api_key         # API密钥
        self.timeout = timeout         # 请求超时时间
        self.max_retries = max_retries # 最大重试次数

    @abstractmethod
    def generate(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        width: int = 512,
        height: int = 512,
        seed: Optional[int] = None,
        **kwargs
    ) -> APIResponse:
        """
        根据文本提示词生成图像（抽象方法，子类必须实现）

        Args:
            prompt: 正向提示词，描述要生成的内容
            negative_prompt: 负向提示词，描述要避免的内容
            width: 图像宽度（像素）
            height: 图像高度（像素）
            seed: 随机种子，用于保证可复现性
            **kwargs: 额外的API特定参数

        Returns:
            APIResponse: 包含生成结果的统一响应对象
        """
        pass

    @abstractmethod
    def validate_prompt(self, prompt: str) -> tuple[bool, Optional[str]]:
        """
        验证提示词是否合法（抽象方法，子类必须实现）

        Args:
            prompt: 待验证的提示词

        Returns:
            (is_valid, error_message): 是否合法以及错误信息
        """
        pass

    def health_check(self) -> bool:
        """
        检查API服务是否可用

        Returns:
            True 表示服务正常
        """
        # 默认实现始终返回True，子类可覆盖实现具体检测逻辑
        return True


class MockAPIClient(BaseAPIClient):
    """
    模拟API客户端（用于测试）

    模拟API响应，不发起实际的网络请求。
    可通过 fail_rate 参数控制失败概率来测试错误处理逻辑。
    """

    def __init__(self, simulate_delay: float = 0.5, fail_rate: float = 0.0, **kwargs):
        """
        初始化模拟客户端

        Args:
            simulate_delay: 模拟的请求延迟（秒）
            fail_rate: 模拟的失败概率（0-1）
            **kwargs: 传递给 BaseAPIClient 的额外参数
        """
        super().__init__(**kwargs)
        self.simulate_delay = simulate_delay  # 模拟延迟
        self.fail_rate = fail_rate            # 模拟失败率

    def generate(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        width: int = 512,
        height: int = 512,
        seed: Optional[int] = None,
        **kwargs
    ) -> APIResponse:
        """模拟图像生成 - 仅验证提示词并返回模拟成功结果"""
        import time
        import random

        # 验证提示词合法性
        is_valid, error = self.validate_prompt(prompt)
        if not is_valid:
            return APIResponse(
                status=APIStatus.INVALID_PROMPT,
                error_message=error
            )

        # 模拟请求延迟
        if self.simulate_delay > 0:
            time.sleep(self.simulate_delay)

        # 按概率模拟随机失败
        if random.random() < self.fail_rate:
            return APIResponse(
                status=APIStatus.ERROR,
                error_message="Simulated API error"
            )

        # 返回模拟成功结果
        return APIResponse(
            status=APIStatus.SUCCESS,
            image_url=f"https://mock.api/generated/{hash(prompt) % 1000000}.png",
            metadata={
                "prompt": prompt,
                "negative_prompt": negative_prompt,
                "width": width,
                "height": height,
                "seed": seed or random.randint(0, 2**32)
            }
        )

    def validate_prompt(self, prompt: str) -> tuple[bool, Optional[str]]:
        """模拟客户端的基础验证"""
        if not prompt or len(prompt.strip()) < 3:
            return False, "提示词至少需要3个字符"

        if len(prompt) > 1000:
            return False, "提示词过长（最大1000字符）"

        return True, None


class DALLEAPIClientTemplate(BaseAPIClient):
    """
    DALL-E API 客户端实现模板

    可作为参考模板来创建新的API客户端实现。
    """

    def generate(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        width: int = 512,
        height: int = 512,
        seed: Optional[int] = None,
        **kwargs
    ) -> APIResponse:
        """TODO: 实现 DALL-E API 调用"""
        # 实现步骤示例:
        # 1. 验证提示词
        # 2. 发起 HTTP 请求到 OpenAI API
        # 3. 处理响应和错误
        # 4. 返回 APIResponse
        raise NotImplementedError("DALL-E client not yet implemented")

    def validate_prompt(self, prompt: str) -> tuple[bool, Optional[str]]:
        """TODO: 实现 DALL-E 特定的提示词验证"""
        raise NotImplementedError("DALL-E validation not yet implemented")
