"""
LinkAPI 图像生成客户端 - 使用 Chat Completions 端点进行生图。

通过 /v1/chat/completions 端点调用 gpt-image-2 模型，
API 返回 Markdown 格式的图片链接，客户端自动解析并提取URL。
"""

import requests
import re
import time
from typing import Optional

from .api_client import BaseAPIClient, APIResponse, APIStatus


class LinkAPIImageClient(BaseAPIClient):
    """
    LinkAPI 图像生成客户端（Chat Completions 方式）

    使用 LinkAPI 的 /v1/chat/completions 端点，模型为 gpt-image-2。
    响应中的图片以 Markdown 格式返回，客户端自动提取URL。

    Example:
        client = LinkAPIImageClient(api_key="your-key")
        response = client.generate("一只可爱的猫")
        print(response.image_url)
    """

    # LinkAPI 基础地址
    API_BASE_URL = "https://api.linkapi.org"
    # 默认生图模型
    DEFAULT_MODEL = "gpt-image-2"
    # 默认输出尺寸
    DEFAULT_SIZE = "1792x1024"

    # 支持的尺寸选项
    VALID_SIZES = {
        "1024x1024",
        "1024x1792",
        "1792x1024",
    }

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
        size: str = DEFAULT_SIZE,
        timeout: int = 120,
        max_retries: int = 3,
        download_image: bool = False,
    ):
        """
        初始化 LinkAPI 图像生成客户端

        Args:
            api_key: LinkAPI 密钥
            model: 模型名称（默认 gpt-image-2）
            size: 图像尺寸（默认 1024x1024）
            timeout: 请求超时时间（秒），生图请求建议设长一些
            max_retries: 最大重试次数
            download_image: 是否自动下载图片到 image_data 字段
        """
        super().__init__(api_key=api_key, timeout=timeout, max_retries=max_retries)
        self.model = model                # 模型名称
        self.size = size                  # 输出尺寸
        self.download_image = download_image  # 是否下载图片

    def generate(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        width: int = 1024,
        height: int = 1024,
        seed: Optional[int] = None,
        **kwargs
    ) -> APIResponse:
        """
        生成图像

        Args:
            prompt: 正向提示词，描述要生成的内容
            negative_prompt: 负向提示词（合并到提示词中）
            width: 图像宽度（暂未使用，预留接口）
            height: 图像高度（暂未使用，预留接口）
            seed: 随机种子（暂未使用，预留接口）
            **kwargs: 额外参数
                - size: 覆盖默认尺寸

        Returns:
            APIResponse: 包含生成结果的响应对象
        """
        # 验证提示词
        is_valid, error = self.validate_prompt(prompt)
        if not is_valid:
            return APIResponse(
                status=APIStatus.INVALID_PROMPT,
                error_message=error
            )

        # 合并负向提示词
        full_prompt = prompt
        if negative_prompt:
            full_prompt = f"{prompt} (avoid: {negative_prompt})"

        # 确定尺寸
        size = kwargs.get("size", self.size)
        if size not in self.VALID_SIZES:
            size = self.DEFAULT_SIZE

        # 确定质量
        quality = kwargs.get("quality", "high")

        # 构造请求头
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        # 构造 Chat Completions 请求体
        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {
                    "role": "user",
                    "content": full_prompt
                }
            ],
            "size": size,
            "quality": quality,
        }

        url = f"{self.API_BASE_URL}/v1/chat/completions"

        # 带重试机制的API调用
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=self.timeout
                )

                # 处理速率限制（429），指数退避后重试
                if response.status_code == 429:
                    wait = 2 ** attempt
                    time.sleep(wait)
                    continue

                response.raise_for_status()
                data = response.json()

                # 从响应中提取图片URL（Markdown格式）
                content = data["choices"][0]["message"]["content"]
                image_url = self._extract_image_url(content)

                if not image_url:
                    return APIResponse(
                        status=APIStatus.ERROR,
                        error_message="未能从响应中提取图片URL"
                    )

                # 可选：自动下载图片二进制数据
                image_data = None
                if self.download_image:
                    try:
                        image_data = requests.get(image_url, timeout=self.timeout).content
                    except Exception:
                        pass

                return APIResponse(
                    status=APIStatus.SUCCESS,
                    image_url=image_url,
                    image_data=image_data,
                    metadata={
                        "model": data.get("model"),
                        "usage": data.get("usage"),         # token用量
                        "raw_content": content,             # 原始响应内容
                        "size": size,
                    }
                )

            except requests.exceptions.Timeout:
                if attempt == self.max_retries - 1:
                    return APIResponse(
                        status=APIStatus.TIMEOUT,
                        error_message="请求超时"
                    )
            except requests.exceptions.RequestException as e:
                if attempt == self.max_retries - 1:
                    return APIResponse(
                        status=APIStatus.ERROR,
                        error_message=f"请求失败: {str(e)}"
                    )

        return APIResponse(
            status=APIStatus.ERROR,
            error_message="超过最大重试次数"
        )

    def validate_prompt(self, prompt: str):
        """
        验证提示词合法性

        Args:
            prompt: 待验证的提示词

        Returns:
            (is_valid, error_message): 是否合法及错误信息
        """
        if not prompt or len(prompt.strip()) < 2:
            return False, "提示词至少需要2个字符"

        if len(prompt) > 4000:
            return False, "提示词超过4000字符限制"

        return True, None

    @staticmethod
    def _extract_image_url(content: str) -> Optional[str]:
        """
        从 Markdown 格式内容中提取图片URL

        匹配格式: ![alt](https://...) 

        Args:
            content: 包含 Markdown 图片链接的文本

        Returns:
            提取出的图片URL，未找到返回None
        """
        match = re.search(r'!\[.*?\]\((https?://[^\s)]+)\)', content)
        if match:
            return match.group(1)
        return None
