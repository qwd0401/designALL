"""
快速脚本：调用 LinkAPI 生成图片并下载到本地。

使用 Chat Completions 端点，模型 gpt-image-2。
运行: python3 image.py
"""
import requests
import re
import os

# API 请求地址
url = "https://api.linkapi.org/v1/chat/completions"

# 构造请求体：以聊天方式传递生图指令
payload = {
    "model": "gpt-image-2",
    "stream": False,
    "messages": [
        {
            "role": "user",
            "content": "画只猫"
        }
    ]
}

# 请求头：认证和内容类型
headers = {
    'Accept': 'application/json',
    'Authorization': 'Bearer sk-Uh5HuT7XvqTiDGQO2414rxStBQWTPlKbKzvjEvkpMr02Pk4m',
    'Content-Type': 'application/json'
}

# 发送POST请求
response = requests.post(url, json=payload, headers=headers)
data = response.json()

# 从响应中提取图片URL（Markdown格式: ![image](url)）
content = data["choices"][0]["message"]["content"]
image_url = re.search(r'!\[.*?\]\((.*?)\)', content).group(1)
print(f"图片地址: {image_url}")

# 下载图片二进制数据并保存为 cat.png
image_data = requests.get(image_url).content
save_path = os.path.join(os.path.dirname(__file__), "cat.png")
with open(save_path, "wb") as f:
    f.write(image_data)
print(f"图片已保存到: {save_path}")
