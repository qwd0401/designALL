"""
Main Agent class for image generation.
主代理模块：图像生成的核心调度器。

协调整个工作流：意图澄清 → 确认 → 生成。
"""

from typing import Optional, Dict, Any, Callable, List
import time

from .state import AgentState, SessionState, UserIntent, ClarificationQuestion
from .clarifier import Clarifier
from .prompt_builder import PromptBuilder
from .api_client import BaseAPIClient, MockAPIClient, APIResponse


class ImageGenAgent:
    """
    文生图智能代理

    工作流程：
    1. 用户输入 → 澄清器分析意图
    2. 如果意图模糊 → 向用户提出澄清问题
    3. 用户确认/修改意图 → 构建最终提示词
    4. 调用API生成图像 → 返回结果

    状态流转: INIT → CLARIFYING → CONFIRMED → GENERATING → DONE
    """

    def __init__(
        self,
        api_client: Optional[BaseAPIClient] = None,
        clarifier: Optional[Clarifier] = None,
        prompt_builder: Optional[PromptBuilder] = None,
        verbose: bool = True
    ):
        """
        初始化代理

        Args:
            api_client: 图像生成API客户端（默认使用模拟客户端 MockAPIClient）
            clarifier: 意图澄清器（默认使用规则型 Clarifier）
            prompt_builder: 提示词构建器（默认使用 PromptBuilder）
            verbose: 是否打印状态信息
        """
        self.session = SessionState()                              # 会话状态
        self.api_client = api_client or MockAPIClient()            # API客户端
        self.clarifier = clarifier or Clarifier()                  # 澄清器
        self.prompt_builder = prompt_builder or PromptBuilder()    # 提示词构建器
        self.verbose = verbose                                     # 是否详细输出

        # 可选的生命周期回调函数
        self.on_state_change: Optional[Callable[[AgentState, AgentState], None]] = None  # 状态变更回调
        self.on_image_generated: Optional[Callable[[str], None]] = None                 # 图像生成成功回调
        self.on_error: Optional[Callable[[str], None]] = None                           # 错误回调

    def _log(self, message: str):
        """打印详细状态信息"""
        if self.verbose:
            print(f"[Agent] {message}")

    def _set_state(self, new_state: AgentState):
        """
        切换代理状态（带可选回调）

        Args:
            new_state: 新状态
        """
        old_state = self.session.state
        if old_state != new_state:
            self.session.state = new_state
            self._log(f"State: {old_state.name} → {new_state.name}")
            if self.on_state_change:
                self.on_state_change(old_state, new_state)

    def process_user_input(self, user_input: str) -> Dict[str, Any]:
        """
        处理用户输入，判断下一步行动

        这是代理的主入口方法。

        Args:
            user_input: 用户的文本描述

        Returns:
            Dict包含行动类型和相关数据:
                - action: "clarify" (需要澄清) | "confirm" (意图明确)
                - questions: 澄清问题列表（action为clarify时）
                - message: 确认信息（action为confirm时）
                - preview_prompt: 预览提示词（action为confirm时）
        """
        self._log(f"Processing input: '{user_input}'")

        # 保存用户原始输入
        self.session.intent.original_input = user_input
        self.session.intent.subject = user_input

        # 分析用户意图
        needs_clarification, questions, intent = self.clarifier.analyze(user_input)

        # 更新会话中的意图信息
        self.session.intent = intent

        if needs_clarification:
            # 需要澄清：进入澄清状态，返回问题列表
            self._set_state(AgentState.CLARIFYING)
            self.session.pending_questions = questions

            return {
                "action": "clarify",
                "questions": [
                    {"dimension": q.dimension, "question": q.question, "options": q.options, "source": q.source}
                    for q in questions
                ]
            }
        else:
            # 意图明确：进入确认状态，返回确认信息
            preview_prompt = self.prompt_builder.build(intent)
            self._set_state(AgentState.CONFIRMED)

            return {
                "action": "confirm",
                "message": self._format_confirmation(intent),
                "preview_prompt": preview_prompt
            }

    def answer_clarification(self, answers: Dict[str, str]) -> Dict[str, Any]:
        """
        处理用户的澄清回答

        Args:
            answers: 维度名到回答内容的映射字典

        Returns:
            Dict包含确认信息和预览提示词
        """
        self._log(f"Processing clarification answers: {answers}")

        # 用回答更新意图信息
        known_fields = {"subject", "style", "atmosphere", "composition"}
        for dimension, answer in answers.items():
            if dimension in known_fields and hasattr(self.session.intent, dimension):
                setattr(self.session.intent, dimension, answer)
            else:
                self.session.intent.details[dimension] = answer

        # 保存回答记录
        self.session.answers.update(answers)

        # 进入确认状态
        self._set_state(AgentState.CONFIRMED)

        preview_prompt = self.prompt_builder.build(self.session.intent)

        return {
            "action": "confirm",
            "message": self._format_confirmation(self.session.intent),
            "preview_prompt": preview_prompt
        }

    def modify_intent(self, modifications: Dict[str, str]) -> Dict[str, Any]:
        """
        修改已确认的意图（在生成前）

        Args:
            modifications: 要修改的字段和值

        Returns:
            更新后的确认信息
        """
        self._log(f"Modifying intent: {modifications}")

        for key, value in modifications.items():
            if hasattr(self.session.intent, key):
                setattr(self.session.intent, key, value)
            else:
                self.session.intent.details[key] = value

        preview_prompt = self.prompt_builder.build(self.session.intent)

        return {
            "action": "confirm",
            "message": self._format_confirmation(self.session.intent),
            "preview_prompt": preview_prompt
        }

    def confirm_and_generate(self, image_size: str = None, quality: str = None) -> Dict[str, Any]:
        """
        确认意图并触发生图

        这是最终执行生图的方法。在此之前需要先完成澄清和确认流程。

        Returns:
            Dict包含生成结果:
                - action: "complete" (成功) | "error" (失败)
                - image_url: 图像URL（成功时）
                - prompt: 使用的最终提示词
                - metadata: API返回的元数据
        """
        self._log("Starting image generation...")

        # 进入生成状态
        self._set_state(AgentState.GENERATING)

        try:
            # 构建正反向提示词
            prompt = self.prompt_builder.build(self.session.intent)
            negative_prompt = self.prompt_builder.build_negative_prompt(self.session.intent)

            # Use stored params if not explicitly provided
            size = image_size or self.session.intent.details.get("image_size", "1792x1024")
            gen_quality = quality or self.session.intent.details.get("quality", "high")

            self._log(f"Positive prompt: {prompt}")
            self._log(f"Negative prompt: {negative_prompt}")
            self._log(f"Size: {size}, Quality: {gen_quality}")

            # 调用API生成图像
            response = self.api_client.generate(
                prompt=prompt,
                negative_prompt=negative_prompt,
                size=size,
                quality=gen_quality,
            )

            if response.is_success:
                # 生成成功
                self._set_state(AgentState.DONE)
                self.session.generated_image_url = response.image_url

                if self.on_image_generated:
                    self.on_image_generated(response.image_url)

                result = {
                    "action": "complete",
                    "image_url": response.image_url,
                    "prompt": prompt,
                    "metadata": response.metadata
                }

                if response.image_data:
                    result["image_data"] = response.image_data

                return result
            else:
                # 生成失败
                self._set_state(AgentState.ERROR)
                self.session.error_message = response.error_message

                if self.on_error:
                    self.on_error(response.error_message)

                return {
                    "action": "error",
                    "message": response.error_message,
                    "status": response.status.value
                }

        except Exception as e:
            # 捕获未预期的异常
            self._set_state(AgentState.ERROR)
            error_msg = str(e)
            self.session.error_message = error_msg

            if self.on_error:
                self.on_error(error_msg)

            return {
                "action": "error",
                "message": f"Exception: {error_msg}"
            }

    def refine_with_feedback(self, feedback: str, llm_client=None) -> Dict[str, Any]:
        """
        迭代式优化：根据用户反馈修改提示词并重新生成图片

        Args:
            feedback: 用户的修改意见文本
            llm_client: LLM 客户端（用于理解上下文并修改提示词）

        Returns:
            Dict 包含 refined_prompt, image_url, refinement_history
        """
        self._log(f"Processing refinement feedback: '{feedback}'")

        # 获取当前提示词
        current_prompt = self.prompt_builder.build(self.session.intent)

        # 构建优化历史上下文
        history_context = ""
        if self.session.refinement_history:
            history_context = "\n\nPrevious modifications:\n"
            for i, entry in enumerate(self.session.refinement_history, 1):
                history_context += f"{i}. Feedback: {entry['feedback']} → Refined: {entry['refined_prompt']}\n"

        # 使用 LLM 理解反馈并修改提示词
        if llm_client:
            try:
                from .llm_client import LLMMessage
                system_prompt = """You are an expert at refining image generation prompts based on user feedback.
Given the current prompt, the user's feedback, and the modification history, produce a refined prompt that incorporates the feedback while preserving the core subject.

Rules:
- Keep the main subject intact unless the feedback explicitly changes it
- Incorporate the user's specific modifications
- Maintain style and quality descriptors from the original prompt
- Output ONLY the refined prompt, nothing else"""

                user_message = f"Current prompt: {current_prompt}{history_context}\n\nUser feedback: {feedback}\n\nRefined prompt:"

                messages = [
                    LLMMessage(role="system", content=system_prompt),
                    LLMMessage(role="user", content=user_message)
                ]

                response = llm_client.chat(messages)
                refined_prompt = response.content.strip()
            except Exception as e:
                self._log(f"LLM refinement failed, using fallback: {e}")
                refined_prompt = f"{current_prompt}, {feedback}"
        else:
            # Fallback: simple append
            refined_prompt = f"{current_prompt}, {feedback}"

        # 更新意图的 details 以记录优化
        self.session.intent.details["last_refined_prompt"] = refined_prompt

        # 记录到优化历史
        self.session.refinement_history.append({
            "feedback": feedback,
            "refined_prompt": refined_prompt
        })

        # 重新生成图片
        self._set_state(AgentState.GENERATING)

        try:
            negative_prompt = self.prompt_builder.build_negative_prompt(self.session.intent)
            response = self.api_client.generate(
                prompt=refined_prompt,
                negative_prompt=negative_prompt,
                width=512,
                height=512
            )

            if response.is_success:
                self._set_state(AgentState.DONE)
                self.session.generated_image_url = response.image_url

                if self.on_image_generated:
                    self.on_image_generated(response.image_url)

                return {
                    "action": "complete",
                    "refined_prompt": refined_prompt,
                    "image_url": response.image_url,
                    "refinement_history": self.session.refinement_history
                }
            else:
                self._set_state(AgentState.ERROR)
                self.session.error_message = response.error_message
                return {
                    "action": "error",
                    "message": response.error_message
                }
        except Exception as e:
            self._set_state(AgentState.ERROR)
            error_msg = str(e)
            self.session.error_message = error_msg
            return {
                "action": "error",
                "message": f"Exception: {error_msg}"
            }

    def reset(self):
        """重置代理会话到初始状态"""
        self._log("Resetting session")
        self.session.reset()
        self._set_state(AgentState.INIT)

    def _format_confirmation(self, intent: UserIntent) -> str:
        """
        格式化意图确认信息（供用户查看）

        Args:
            intent: 当前的用户意图

        Returns:
            格式化的确认信息字符串
        """
        lines = [
            "请确认您的图像生成意图:",
            "",
            f"  主体: {intent.subject or '未指定'}",
        ]

        if intent.style:
            lines.append(f"  风格: {intent.style}")

        if intent.atmosphere:
            lines.append(f"  氛围: {intent.atmosphere}")

        if intent.composition:
            lines.append(f"  构图: {intent.composition}")

        if intent.details:
            for key, value in intent.details.items():
                lines.append(f"  补充: {value}")

        lines.append("")
        lines.append("是否确认生成？(y/n/modify)")

        return "\n".join(lines)

    def run_interactive(self):
        """运行交互式命令行会话（表单式澄清）"""
        print("\n" + "=" * 50)
        print("  交互式文生图 Agent")
        print("=" * 50)
        print("\n请输入您的图像描述 (输入 'quit' 退出):")

        while True:
            user_input = input("\n> ").strip()

            if user_input.lower() in ("quit", "exit", "q"):
                print("再见!")
                break

            if not user_input:
                print("请输入描述内容")
                continue

            # 处理用户输入
            response = self.process_user_input(user_input)

            if response["action"] == "clarify":
                # 表单式澄清：一次性展示所有问题，统一收集回答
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
                    response = self.answer_clarification(raw_answers)
                else:
                    print("未填写任何回答，跳过澄清")
                    continue

            # 展示确认信息
            if response["action"] == "confirm":
                print(f"\n{response['message']}")
                print(f"\n[预览提示词] {response['preview_prompt']}")

                confirm = input("\n确认生成? (y/n/modify): ").strip().lower()

                if confirm == "y":
                    # 确认生成
                    print("\n正在生成图像...")
                    result = self.confirm_and_generate()

                    if result["action"] == "complete":
                        print(f"\n✅ 生成成功!")
                        print(f"   图像URL: {result['image_url']}")
                    else:
                        print(f"\n❌ 生成失败: {result['message']}")

                elif confirm == "modify":
                    # 修改意图参数
                    print("\n请输入要修改的内容 (例如: style=油画风格):")
                    modifications = {}
                    while True:
                        mod_input = input("  修改 (留空结束): ").strip()
                        if not mod_input:
                            break
                        if "=" in mod_input:
                            key, value = mod_input.split("=", 1)
                            modifications[key.strip()] = value.strip()
                            print(f"    已记录: {key.strip()} = {value.strip()}")
                        else:
                            print("    格式错误，请使用 key=value 格式")

                    if modifications:
                        response = self.modify_intent(modifications)
                        print(f"\n{response['message']}")
                        print(f"\n[预览提示词] {response['preview_prompt']}")

                        confirm2 = input("\n确认生成? (y/n): ").strip().lower()
                        if confirm2 == "y":
                            print("\n正在生成图像...")
                            result = self.confirm_and_generate()

                            if result["action"] == "complete":
                                print(f"\n✅ 生成成功!")
                                print(f"   图像URL: {result['image_url']}")

                else:
                    print("已取消生成")

            # 重置会话，准备下一轮
            self.reset()


if __name__ == "__main__":
    # 独立运行演示：使用模拟客户端启动交互式模式
    agent = ImageGenAgent()
    agent.run_interactive()
