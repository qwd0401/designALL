#!/usr/bin/env python3
"""Quickstart example using LinkAPI for both clarification and image generation.
LinkAPI 快速启动示例：使用 LinkAPI 进行意图澄清和图像生成。

配置说明:
- 澄清LLM: LinkAPI (gemini-3.1-flash-lite-preview-thinking-minimal)
- 图像生成: gpt-image-2

运行方式:
  python3 quickstart_linkapi.py              # 演示模式（自动模拟回答）
  python3 quickstart_linkapi.py --interactive  # 交互模式（手动输入）
"""

import os
import re
from image_gen_agent import ImageGenAgent, LinkAPIImageClient, LinkAPILLMClient
from image_gen_agent.clarifier_with_llm import create_linkapi_clarifier


def _save_image(result, llm_client=None):
    """保存生成的图片到本地文件（用LLM生成文件名）"""
    import requests
    image_url = result["image_url"]
    image_data = result.get("image_data")
    if not image_data:
        try:
            image_data = requests.get(image_url, timeout=30).content
        except Exception as e:
            print(f"  ⚠ 下载图片失败: {e}")
            return

    prompt = result.get("prompt", "")

    if llm_client and prompt:
        try:
            safe_name = llm_client.generate_filename(prompt)
        except Exception:
            safe_name = None
    else:
        safe_name = None

    if not safe_name:
        safe_name = re.sub(r'[^\w]', '_', prompt[:20]).strip("_") or "generated"

    save_path = os.path.join(os.path.dirname(__file__), f"{safe_name}.png")
    with open(save_path, "wb") as f:
        f.write(image_data)
    print(f"  💾 图片已保存到: {save_path}")


def main():
    """演示模式：自动模拟澄清回答，一键生成图像"""
    # ===== 配置 =====
    # 可通过环境变量设置API密钥: export LINKAPI_KEY="your-key"
    API_KEY = os.environ.get("LINKAPI_KEY", "sk-Uh5HuT7XvqTiDGQO2414rxStBQWTPlKbKzvjEvkpMr02Pk4m")

    LLM_MODEL = "gemini-3.1-flash-lite-preview-thinking-minimal"  # 澄清用的LLM模型
    IMAGE_MODEL = "gpt-image-2"  # 生图用的模型
    # =================

    print("=" * 60)
    print("  文生图 Agent - LinkAPI 快速启动")
    print("=" * 60)
    print(f"\n配置:")
    print(f"  澄清模型: LinkAPI / {LLM_MODEL}")
    print(f"  生图模型: {IMAGE_MODEL}")
    print(f"  API Key: {API_KEY[:20]}...")

    # Step 1: 初始化各组件
    print("\n[1/3] 初始化澄清组件...")
    clarifier = create_linkapi_clarifier(
        api_key=API_KEY,
        model=LLM_MODEL
    )

    print("[2/3] 初始化图像生成组件...")
    image_client = LinkAPIImageClient(
        api_key=API_KEY,
        model=IMAGE_MODEL,
        timeout=120,
        download_image=True
    )

    print("[3/3] 创建 Agent...")
    agent = ImageGenAgent(
        api_client=image_client,
        clarifier=clarifier,
        verbose=True
    )

    # Step 2: 处理用户输入
    print("\n" + "-" * 60)
    print("开始图像生成流程")
    print("-" * 60)

    # 示例：故意使用模糊输入以触发LLM澄清流程
    user_input = "一只橘猫在窗台上"  # 模糊输入 - 会触发LLM澄清
    # user_input = "一只写实风格的橘猫特写，阳光透过窗户照在猫身上，温暖舒适的氛围，高清摄影质感"

    print(f"\n用户输入: \"{user_input}\"")
    print("\nAgent 正在使用 LLM 分析意图...")

    response = agent.process_user_input(user_input)

    # 处理澄清流程（如果需要）
    if response["action"] == "clarify":
        print("\n🤔 LLM 认为需要澄清，生成以下问题:")

        answers = {}
        for i, q in enumerate(response["questions"], 1):
            print(f"\n  Q{i}. [{q['dimension']}] {q['question']}")
            if q["options"]:
                print(f"      选项: {', '.join(q['options'])}")

            # 模拟用户回答（演示用）
            simulated_answers = {
                "style": "写实照片风格",
                "atmosphere": "温暖午后阳光",
                "composition": "特写镜头",
                "details": "橘色的毛发，眯着眼睛，慵懒的姿态"
            }

            answer = simulated_answers.get(q['dimension'], "高清细节")
            print(f"      → 模拟回答: {answer}")
            answers[q["dimension"]] = answer

        # 提交澄清回答
        print("\n正在提交澄清回答...")
        response = agent.answer_clarification(answers)

    # 确认并生成
    if response["action"] == "confirm":
        print("\n" + "=" * 60)
        print("确认信息")
        print("=" * 60)
        print(response["message"])
        print("\n" + "-" * 60)
        print("最终提示词 (Prompt):")
        print("-" * 60)
        print(response["preview_prompt"])

        # 等待用户确认
        confirm = input("\n确认生成? (y/n): ").strip().lower()

        if confirm == "y":
            print("\n🎨 正在调用 GPT-Image-2 生成图像...")
            print("   (这可能需要 10-30 秒)")

            result = agent.confirm_and_generate()

            if result["action"] == "complete":
                print("\n" + "=" * 60)
                print("✅ 生成成功!")
                print("=" * 60)
                print(f"\n图像URL: {result['image_url']}")

                _save_image(result, clarifier.llm_client)

                if result.get('metadata'):
                    print("\n元数据:")
                    for key, value in result['metadata'].items():
                        if key in ['prompt', 'revised_prompt']:
                            print(f"  {key}: {value[:100]}...")
                        else:
                            print(f"  {key}: {value}")
            else:
                print(f"\n❌ 生成失败: {result['message']}")
                if result.get('status'):
                    print(f"   状态: {result['status']}")
        else:
            print("已取消生成")


def interactive_mode():
    """全交互模式：手动回答澄清问题，实时生成图像"""
    print("\n" + "=" * 60)
    print("  交互式文生图 Agent (LinkAPI)")
    print("=" * 60)

    API_KEY = os.environ.get("LINKAPI_KEY", "sk-Uh5HuT7XvqTiDGQO2414rxStBQWTPlKbKzvjEvkpMr02Pk4m")

    print("\n初始化中...")
    clarifier = create_linkapi_clarifier(api_key=API_KEY, model="gemini-3.1-flash-lite-preview-thinking-minimal")
    image_client = LinkAPIImageClient(api_key=API_KEY, model="gpt-image-2", download_image=True)
    agent = ImageGenAgent(api_client=image_client, clarifier=clarifier, verbose=False)

    print("就绪! 请输入图像描述 (输入 'quit' 退出):")

    while True:
        user_input = input("\n> ").strip()

        if user_input.lower() in ("quit", "exit", "q"):
            print("再见!")
            break

        if not user_input:
            continue

        # 处理用户输入
        response = agent.process_user_input(user_input)

        # 表单式澄清：一次性展示所有问题，统一收集回答
        if response["action"] == "clarify":
            questions = response["questions"]
            print(f"\n{'='*60}")
            print(f"  需要补充 {len(questions)} 项信息，请填写以下表单")
            print(f"{'='*60}")

            for i, q in enumerate(questions, 1):
                dim_name = {"style": "风格", "atmosphere": "氛围", "composition": "构图", "details": "细节"}.get(q["dimension"], q["dimension"])
                print(f"\n  [{i}] [{dim_name}] {q['question']}")
                if q["options"]:
                    print(f"      可选: {', '.join(q['options'])}")

            print(f"\n{'='*60}")
            print("请逐行填写回答 (格式: 编号=内容, 空行提交)")
            print(f"{'='*60}")

            raw_answers = {}
            while True:
                line = input(f"  回答: ").strip()
                if not line:
                    break
                if "=" in line:
                    idx, val = line.split("=", 1)
                    idx = idx.strip()
                    val = val.strip()
                    if idx.isdigit() and 1 <= int(idx) <= len(questions):
                        q_idx = int(idx) - 1
                        dim = questions[q_idx]["dimension"]
                        raw_answers[dim] = val
                        print(f"    ✓ [{idx}] 已记录")
                    else:
                        print(f"    ✗ 编号无效，请输入 1-{len(questions)}")
                else:
                    print(f"    ✗ 格式错误，请使用 编号=内容 格式")

            if raw_answers:
                response = agent.answer_clarification(raw_answers)
            else:
                print("未填写任何回答，跳过澄清")
                agent.reset()
                continue

        # 确认流程：展示提示词并等待确认
        if response["action"] == "confirm":
            print(f"\n{response['message']}")
            print(f"\n提示词: {response['preview_prompt']}")

            confirm = input("\n确认生成? (y/n/modify): ").strip().lower()

            if confirm == "y":
                print("\n生成中...")
                result = agent.confirm_and_generate()

                if result["action"] == "complete":
                    print(f"✅ 成功! {result['image_url']}")
                    _save_image(result, clarifier.llm_client)
                else:
                    print(f"❌ 失败: {result['message']}")

            elif confirm == "modify":
                print("输入修改 (key=value, 空行结束):")
                modifications = {}
                while True:
                    mod = input("  ").strip()
                    if not mod:
                        break
                    if "=" in mod:
                        k, v = mod.split("=", 1)
                        modifications[k.strip()] = v.strip()

                if modifications:
                    response = agent.modify_intent(modifications)
                    print(f"\n{response['message']}")

                    confirm2 = input("确认生成? (y/n): ").strip().lower()
                    if confirm2 == "y":
                        result = agent.confirm_and_generate()
                        if result["action"] == "complete":
                            print(f"✅ 成功! {result['image_url']}")
                            _save_image(result, clarifier.llm_client)

        # 重置会话，准备下一轮
        agent.reset()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_mode()
    else:
        main()
