#!/usr/bin/env python3
"""
独立测试生图功能 - 使用 gpt-best.apifox.cn 端点。

测试多种图像生成模型和API端点可用性。
运行: python3 test_image_gen.py
"""

import requests
import time
import os
import json

# API 配置
API_KEY = os.environ.get("LINKAPI_KEY", "sk-Uh5HuT7XvqTiDGQO2414rxStBQWTPlKbKzvjEvkpMr02Pk4m")
BASE_URL = "https://gpt-best.apifox.cn"
PROMPT = "一只橘猫在窗台上晒太阳，写实风格"

def test_endpoint(name, url, model, payload_extra=None, timeout=60):
    """
    测试单个API端点

    Args:
        name: 测试名称（用于日志显示）
        url: 完整的API端点URL
        model: 要测试的模型名称
        payload_extra: 额外的请求参数
        timeout: 超时时间（秒）

    Returns:
        bool: 测试是否成功
    """
    print(f"\n{'='*60}")
    print(f"[测试] {name}")
    print(f"  URL: {url}")
    print(f"  Model: {model}")
    print(f"  Timeout: {timeout}s")
    print('='*60)

    # 构造请求头和请求体
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "prompt": PROMPT,
        "n": 1,
        "size": "1024x1024",
        "response_format": "url"
    }
    if payload_extra:
        payload.update(payload_extra)

    start = time.time()
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
        elapsed = time.time() - start

        print(f"  状态码: {resp.status_code}")
        print(f"  耗时: {elapsed:.1f}s")

        if resp.status_code == 200:
            data = resp.json()
            print(f"  响应: {json.dumps(data, indent=2, ensure_ascii=False)[:800]}")
            if "data" in data and len(data["data"]) > 0:
                url_val = data["data"][0].get("url", "")
                print(f"  ✅ 成功! 图片URL: {url_val}")
                return True
        else:
            print(f"  响应内容: {resp.text[:500]}")
            return False

    except requests.exceptions.Timeout:
        elapsed = time.time() - start
        print(f"  ❌ 超时 ({elapsed:.1f}s)")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"  ❌ 连接错误: {e}")
        return False
    except Exception as e:
        print(f"  ❌ 异常: {type(e).__name__}: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("  生图功能独立测试 (gpt-best.apifox.cn)")
    print("=" * 60)
    print(f"  API Key: {API_KEY[:20]}...")
    print(f"  Prompt: {PROMPT}")

    # 测试1: gpt-best images 端点 + gpt-image-1 模型
    test_endpoint(
        "gpt-best images (gpt-image-1)",
        f"{BASE_URL}/v1/images/generations",
        "gpt-image-1",
    )

    # 测试2: gpt-best images 端点 + dall-e-3 模型
    test_endpoint(
        "gpt-best images (dall-e-3)",
        f"{BASE_URL}/v1/images/generations",
        "dall-e-3",
    )

    # 测试3: gpt-best images 端点 + gpt-image-2 模型
    test_endpoint(
        "gpt-best images (gpt-image-2)",
        f"{BASE_URL}/v1/images/generations",
        "gpt-image-2",
    )

    # 测试4: gpt-best images 端点 + gpt-4o-image 模型
    test_endpoint(
        "gpt-best images (gpt-4o-image)",
        f"{BASE_URL}/v1/images/generations",
        "gpt-4o-image",
    )

    # 测试5: Chat API 连通性检查
    print(f"\n{'='*60}")
    print("[测试] Chat API 连通性")
    print('='*60)
    try:
        resp = requests.post(
            f"{BASE_URL}/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-5.5",
                "messages": [{"role": "user", "content": "hi"}],
                "max_tokens": 5
            },
            timeout=15
        )
        print(f"  状态码: {resp.status_code}")
        if resp.status_code == 200:
            print("  ✅ API Key 有效，chat API 可用")
            print(f"  响应: {resp.text[:300]}")
        else:
            print(f"  {resp.text[:300]}")
    except Exception as e:
        print(f"  ❌ {e}")

    # 测试6: 列出可用模型
    print(f"\n{'='*60}")
    print("[测试] 列出可用模型")
    print('='*60)
    try:
        resp = requests.get(
            f"{BASE_URL}/v1/models",
            headers={"Authorization": f"Bearer {API_KEY}"},
            timeout=15
        )
        print(f"  状态码: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            models = [m.get("id", "") for m in data.get("data", [])]
            image_models = [m for m in models if "image" in m.lower() or "dall" in m.lower()]
            print(f"  总模型数: {len(models)}")
            print(f"  生图相关模型: {image_models[:20]}")
        else:
            print(f"  {resp.text[:300]}")
    except Exception as e:
        print(f"  ❌ {e}")

    print("\n" + "=" * 60)
    print("  测试完成")
    print("=" * 60)
