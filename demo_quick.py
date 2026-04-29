#!/usr/bin/env python3
"""
Quick demo - Mock mode (instant, no API calls)
Shows the complete workflow instantly.
"""

import sys
sys.path.insert(0, "/Users/apple/Desktop/9901")

from image_gen_agent import ImageGenAgent
from image_gen_agent.api_client import MockAPIClient
from image_gen_agent.clarifier import Clarifier

print("=" * 70)
print("  文生图 Agent - Mock 模式演示")
print("  (即时展示完整流程，不消耗 API 额度)")
print("=" * 70)

# Create agent with mock components
print("\n[初始化] 创建 Agent (Mock 模式)...")
agent = ImageGenAgent(
    api_client=MockAPIClient(simulate_delay=0.3),
    clarifier=Clarifier(),
    verbose=True
)
print("✓ Agent 创建成功\n")

# User input
user_input = "一只橘猫在窗台上"
print("-" * 70)
print(f"用户输入: \"{user_input}\"")
print("-" * 70 + "\n")

# Step 1: Analyze intent
print("[步骤 1/5] Agent 分析用户意图...")
response = agent.process_user_input(user_input)

# Step 2: Clarification (if needed)
if response["action"] == "clarify":
    print(f"✓ 检测到需要澄清，生成 {len(response['questions'])} 个问题\n")

    answers = {
        "style": "写实照片风格",
        "atmosphere": "温暖午后阳光",
        "composition": "特写镜头",
        "details": "橘色毛发，眯眼慵懒姿态"
    }

    for i, q in enumerate(response["questions"], 1):
        print(f"  问题 {i} [{q['dimension']}]: {q['question']}")
        answer = answers.get(q['dimension'], "高清细节")
        print(f"    → 回答: {answer}")

    print("\n[步骤 2/5] 提交澄清回答...")
    response = agent.answer_clarification(answers)
    print("✓ 意图已明确\n")

# Step 3: Confirm
if response["action"] == "confirm":
    print("[步骤 3/5] 确认生成意图:")
    print("-" * 70)
    print(response["message"])
    print("-" * 70)

    print("\n[步骤 4/5] 生成最终提示词:")
    print("-" * 70)
    print(response["preview_prompt"])
    print("-" * 70)

    # Step 4: Generate
    print("\n[步骤 5/5] 调用 GPT-Image-2 生成图像...")
    print("   (Mock 模式 - 模拟 0.3 秒延迟)\n")

    result = agent.confirm_and_generate()

    if result["action"] == "complete":
        print("=" * 70)
        print("✅ 图像生成成功!")
        print("=" * 70)
        print(f"\n图像 URL: {result['image_url']}")
        print(f"\n生成的提示词:\n{result.get('prompt', response['preview_prompt'])[:100]}...")
    else:
        print(f"\n❌ 生成失败: {result['message']}")

print("\n" + "=" * 70)
print("  演示完成!")
print("=" * 70)
print("\n提示: 运行 python3 quickstart_linkapi.py 进行真实 API 调用")
