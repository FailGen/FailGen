"""
    输入：传入提示词
    输出：模型返回内容
    根据模型类型自动选择流式解析逻辑
"""
from openai import OpenAI
from typing import Tuple, Union

# 需要特殊处理（推理链 + 回答可能混合）的模型列表
R1_MODELS = (
    "deepseek-r1",
    "deepseek-r1-distill-qwen-7b",
)

def get_model_response(
    system_content: str = "",
    user_content: str = "",
    api_key: str = "sk-eb66a6d71bc94dbebfe7d15139294281",
    model: str = "deepseek-r1-distill-qwen-7b",
    base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1",
    enable_thinking: bool = True,
    show_thinking: bool = False,
    show_response: bool = False,
    return_thinking: bool = False
) -> Union[str, Tuple[str, str]]:
    """
    获取大模型的回复内容

    参数:
    system_content: 系统提示词内容
    user_content: 用户提示词内容
    api_key: API密钥
    model: 模型名称
    base_url: API基础URL
    enable_thinking: 是否启用思考过程（仅对R1系列模型有效）
    show_thinking: 是否实时打印思考过程
    show_response: 是否实时打印回答内容
    return_thinking: 是否返回思考内容

    返回:
    如果return_thinking为True，返回(回答内容, 思考内容)元组
    否则只返回回答内容
    """
    # 1. 提前判断模型类型，避免后续引用错误
    is_r1 = model in R1_MODELS

    # 2. 非 R1 模型不支持 thinking，强制关闭
    if not is_r1:
        enable_thinking = False
    # R1 模型保留用户传入的 enable_thinking 值（默认 True）

    client = OpenAI(api_key=api_key, base_url=base_url)

    messages = []
    if system_content:
        messages.append({"role": "system", "content": system_content})
    if user_content:
        messages.append({"role": "user", "content": user_content})

    reasoning_content = ""
    answer_content = ""
    is_answering = False

    # 发起流式请求
    completion = client.chat.completions.create(
        model=model,
        messages=messages,
        stream=True,
        extra_body={
            "enable_thinking": enable_thinking,
        }
    )

    # if show_thinking and enable_thinking and is_r1:
    #     print("\n" + "=" * 20 + "思考过程" + "=" * 20 + "\n")

    # ========== 根据模型类型分支处理 ==========
    if is_r1:
        # R1 系列：reasoning_content 与 content 可能出现在同一个 chunk 中
        for chunk in completion:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta

            # 收集思考过程
            if hasattr(delta, 'reasoning_content') and delta.reasoning_content is not None:
                reasoning_content += delta.reasoning_content
                # if show_thinking and enable_thinking:
                #     print(delta.reasoning_content, end='', flush=True)

            # 收集回答内容（用独立 if，避免与上面互斥导致丢失）
            if hasattr(delta, 'content') and delta.content is not None:
                if not is_answering and show_response:
                #     print("\n" + "=" * 20 + "完整回复" + "=" * 20 + "\n")
                    is_answering = True
                answer_content += delta.content
                # if show_response:
                #     print(delta.content, end='', flush=True)
    else:
        # 其他模型（如 deepseek-v3）：通常不会同时出现 reasoning 和 content
        for chunk in completion:
            if not chunk.choices:
                if hasattr(chunk, 'usage'):
                    pass  # 可扩展使用量记录
                continue
            delta = chunk.choices[0].delta

            if hasattr(delta, 'reasoning_content') and delta.reasoning_content is not None:
                reasoning_content += delta.reasoning_content
                # if show_thinking and enable_thinking:
                #     print(delta.reasoning_content, end='', flush=True)
            elif hasattr(delta, 'content') and delta.content is not None:
                if not is_answering and show_response:
                #     print("\n" + "=" * 20 + "完整回复" + "=" * 20 + "\n")
                    is_answering = True
                answer_content += delta.content
                # if show_response:
                #     print(delta.content, end='', flush=True)

    # if show_response:
    #     print()  # 结尾换行

    if return_thinking:
        return answer_content, reasoning_content
    else:
        return answer_content


# if __name__ == "__main__":
#     """
#         conda activate codeworldmodels
#         python get_model_response.py
#     """
#     test_prompt = "hello"

#     # 1. deepseek-r1-distill-qwen-7b
#     print("===== deepseek-r1-distill-qwen-7b =====")
#     ans1 = get_model_response(
#         user_content=test_prompt,
#         model="deepseek-r1-distill-qwen-7b",
#         enable_thinking=True,
#         show_response=True
#     )
#     print("最终答案:", ans1)

#     # 2. deepseek-r1
#     print("\n===== deepseek-r1 =====")
#     ans2 = get_model_response(
#         user_content=test_prompt,
#         model="deepseek-r1",
#         enable_thinking=True,
#         show_response=True
#     )
#     print("最终答案:", ans2)

#     # 3. deepseek-v3
#     print("\n===== deepseek-v3 =====")
#     ans3 = get_model_response(
#         user_content=test_prompt,
#         model="deepseek-v3",
#         enable_thinking=False,
#         show_response=True
#     )
#     print("最终答案:", ans3)