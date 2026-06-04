"""
conda activate codeworldmodels
python get_model_response_local.py
"""
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "0"
from transformers import AutoModelForCausalLM, AutoTokenizer
import re

# ================= 全局加载模型（只加载一次） =================
model_name = "deepseek-ai/DeepSeek-R1-Distill-Qwen-7B"

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    device_map="auto",
    torch_dtype="auto",
    # 显存不足可开启 4-bit 量化: load_in_4bit=True
)

# ================= 简化的调用函数 =================
def get_model_response_local(
    user_content: str,
    system_content: str = "",
    temperature: float = 1,
    max_new_tokens: int = 8192,
) -> str:
    """
    获取本地 DeepSeek-R1-Distill-Qwen-7B 模型的纯净回答（不含思考过程）

    参数:
    user_content: 用户输入内容（必填）
    system_content: 系统提示词（可选）
    temperature: 生成温度，默认 1
    max_new_tokens: 最大生成 token 数，默认 2048

    返回:
    只包含最终答案的字符串（若存在 </think> 或 </reasoning> 标签，
    则只取标签后面的内容，否则返回原始生成文本）
    """
    # 1. 构建消息列表
    messages = []
    if system_content:
        messages.append({"role": "system", "content": system_content})
    messages.append({"role": "user", "content": user_content})

    # 2. 编码并生成
    inputs = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt"
    ).to(model.device)

    outputs = model.generate(
        inputs,
        max_new_tokens=max_new_tokens,
        do_sample=True,
        temperature=temperature,
        top_p=0.95,
        repetition_penalty=1.05,
    )

    # 3. 提取模型真正生成的部分（去掉输入提示）
    prompt_len = inputs.shape[1]
    generated_ids = outputs[0][prompt_len:]
    generated_text = tokenizer.decode(generated_ids, skip_special_tokens=True)

    # 4. 如果存在 </think> 或 </reasoning>，只保留标签后面的内容
    match = re.search(r"</(think|reasoning)>", generated_text)
    if match:
        # 取结束标签之后的部分，并去除首尾空白
        answer = generated_text[match.end():].strip()
    else:
        # 没有找到闭合标签，返回全部生成文本
        answer = generated_text.strip()

    return answer


# if __name__ == "__main__":
#     # 测试调用
#     test_prompt = "请用简单的话解释机器学习"
#     ans = get_model_response_local(user_content=test_prompt)
#     print("最终答案:", ans)