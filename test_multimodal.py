"""
US-019: API Multimodal Support Investigation

Test whether LinkAPI supports multimodal messages (image + text) for image editing.
Tests two approaches:
1. Chat completions with multimodal content (image_url in message)
2. Images/edits endpoint (OpenAI-compatible)

Usage:
    LINK_API_KEY=your_key python3 test_multimodal.py
"""

import os
import requests
import base64
import json
import sys

API_KEY = os.getenv("LINK_API_KEY", "")
BASE_URL = "https://api.linkapi.org"

def test_multimodal_chat():
    """Test 1: Send multimodal message via chat completions"""
    print("=" * 60)
    print("TEST 1: Multimodal Chat Completions")
    print("=" * 60)

    # Use a small test image URL
    test_image_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/280px-PNG_transparency_demonstration_1.png"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "gpt-4o",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Describe this image in detail."},
                    {"type": "image_url", "image_url": {"url": test_image_url}}
                ]
            }
        ],
        "max_tokens": 200
    }

    try:
        resp = requests.post(
            f"{BASE_URL}/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            print(f"Response: {content[:200]}...")
            print("RESULT: Multimodal chat completions SUPPORTED")
            return True
        else:
            print(f"Error: {resp.text[:300]}")
            print("RESULT: Multimodal chat completions NOT SUPPORTED or model unavailable")
            return False
    except Exception as e:
        print(f"Exception: {e}")
        return False


def test_image_edit_endpoint():
    """Test 2: Try OpenAI-compatible /v1/images/edits endpoint"""
    print("\n" + "=" * 60)
    print("TEST 2: Images/Edits Endpoint")
    print("=" * 60)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
    }

    # Create a small test image (1x1 red pixel PNG)
    import struct
    import zlib
    def make_tiny_png():
        # Minimal valid PNG
        sig = b'\x89PNG\r\n\x1a\n'
        ihdr_data = struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0)
        ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data)
        ihdr = struct.pack('>I', 13) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc & 0xFFFFFFFF)
        raw = b'\x00\xff\x00\x00'  # filter byte + RGB
        compressed = zlib.compress(raw)
        idat_crc = zlib.crc32(b'IDAT' + compressed)
        idat = struct.pack('>I', len(compressed)) + b'IDAT' + compressed + struct.pack('>I', idat_crc & 0xFFFFFFFF)
        iend_crc = zlib.crc32(b'IEND')
        iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc & 0xFFFFFFFF)
        return sig + ihdr + idat + iend

    image_data = make_tiny_png()

    files = {
        "image": ("test.png", image_data, "image/png"),
    }
    data = {
        "prompt": "Make this image blue",
        "model": "gpt-image-2",
        "n": 1,
        "size": "1024x1024"
    }

    try:
        resp = requests.post(
            f"{BASE_URL}/v1/images/edits",
            headers=headers,
            files=files,
            data=data,
            timeout=60
        )
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            result = resp.json()
            print(f"Response: {json.dumps(result, indent=2)[:300]}")
            print("RESULT: Images/edits endpoint SUPPORTED")
            return True
        else:
            print(f"Error: {resp.text[:300]}")
            print("RESULT: Images/edits endpoint NOT AVAILABLE")
            return False
    except Exception as e:
        print(f"Exception: {e}")
        return False


def test_gpt4o_image_gen():
    """Test 3: Use GPT-4o with image generation via chat completions"""
    print("\n" + "=" * 60)
    print("TEST 3: GPT-4o Image Generation via Chat")
    print("=" * 60)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "gpt-4o",
        "messages": [
            {
                "role": "user",
                "content": "Generate a simple image of a red circle on a white background. Return the image."
            }
        ],
        "max_tokens": 1000
    }

    try:
        resp = requests.post(
            f"{BASE_URL}/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            print(f"Response type: {type(content)}")
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict):
                        print(f"  Content type: {item.get('type', 'unknown')}")
            else:
                print(f"Response: {str(content)[:300]}")
            # Check if response contains image
            has_image = False
            if isinstance(content, list):
                has_image = any(item.get("type") == "image_url" for item in content if isinstance(item, dict))
            elif isinstance(content, str):
                has_image = "![" in content or "image" in content.lower()
            print(f"Contains image: {has_image}")
            print("RESULT: GPT-4o image generation via chat tested")
            return has_image
        else:
            print(f"Error: {resp.text[:300]}")
            return False
    except Exception as e:
        print(f"Exception: {e}")
        return False


def main():
    if not API_KEY:
        print("ERROR: Set LINK_API_KEY environment variable")
        print("Usage: LINK_API_KEY=your_key python3 test_multimodal.py")
        sys.exit(1)

    print("US-019: API Multimodal Support Investigation")
    print(f"API Base: {BASE_URL}")
    print(f"API Key: {API_KEY[:8]}...{API_KEY[-4:]}")
    print()

    results = {
        "multimodal_chat": test_multimodal_chat(),
        "images_edits": test_image_edit_endpoint(),
        "gpt4o_image_gen": test_gpt4o_image_gen(),
    }

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    for test, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {test}: {status}")

    if any(results.values()):
        print("\nGO DECISION: Multimodal API is available for image editing features")
    else:
        print("\nNO-GO DECISION: Multimodal API not available, use text-based style transfer (US-021)")


if __name__ == "__main__":
    main()
