import os
os.environ["CUDA_VISIBLE_DEVICES"] = "0"
import time
import copy
from get_model_response import get_model_response
from get_model_response_local import get_model_response_local
from mloggers import ConsoleLogger, LogLevel

DEFAULT_LOGGER = ConsoleLogger(LogLevel.INFO)


def filter_test_case_by_condition(
    test_cases,
    discriminator_condition,
    generator_condition,
    generator_incorrect_output,
    prob_description,
    complete_function_code,
):
    """
    根据条件过滤测试用例：
    - 若 token 过长等致命错误，直接跳过该用例；
    - 对于临时性错误最多重试 100 次，每次间隔 10 分钟；
    - 重试耗尽后跳过该用例。
    """
    print("根据condition过滤输出：")
    filtered_test_cases = []
    unfiltered_test_cases = []
    all_statements = ""

    for test_case in test_cases:
        # 1. 构建提示词
        prompt = form_dualmcts_prompt(
            prob_description,
            complete_function_code,
            test_case[1],
            test_case[0],
            generator_condition,
            generator_incorrect_output,
            discriminator_condition,
        )
        print("prompt:\n", prompt)

        # 2. 提取 system 和 user 内容
        system_content, user_content = extract_tags(prompt)

        # 3. 调用大模型获取响应（最多重试 100 次）
        max_retries = 100
        completion = 'completion'
        skip_case = False

        for attempt in range(1, max_retries + 1):
            try:
                completion = get_model_response_local(system_content, user_content)
                break  # 调用成功，跳出重试循环
            except Exception as e:
                error_msg = str(e).lower()

                # 判断是否为 token 过长 / 输入超长等不可重试的错误
                if any(
                    keyword in error_msg
                    for keyword in [
                        "token too long",
                        "maximum context length",
                        "context length exceeded",
                        "too many tokens",
                        "token limit",
                        "max tokens",
                        "context window",
                        "input length",       # 覆盖 "Range of input length should be ..."
                        "input too long",
                    ]
                ):
                    DEFAULT_LOGGER.error(f"Token太长或输入超长错误，跳过当前测试用例: {e}")
                    skip_case = True
                    break  # 跳出重试循环，不再重试

                # 其他临时性错误：记录日志并等待重试
                DEFAULT_LOGGER.error(
                    f"调用大模型失败 (第 {attempt}/{max_retries} 次): {e}，将在 10 分钟后重试..."
                )
                if attempt < max_retries:
                    time.sleep(300)  # 等待 10 分钟
                else:
                    DEFAULT_LOGGER.error(
                        f"达到最大重试次数 {max_retries}，跳过当前测试用例。"
                    )
                    break  # 最后一次重试也失败，跳出循环

        # # 如果标记为跳过，或 completion 仍为 None，则跳过该用例
        # if skip_case or completion is None:
        #     continue

        print("completion:\n", completion)

        # 4. 提取选择的答案
        selected_output = extract_judge_result(completion)
        if "True" == selected_output:
            filtered_test_cases.append(test_case)
        else:
            unfiltered_test_cases.append(test_case)

    return filtered_test_cases, unfiltered_test_cases

def form_dualmcts_prompt(prob_description, complete_function_code, output, input, generator_condition, new_incorrect_output, discriminator_condition):
    """
    构建 DualMCTS 的提示词
    
    返回:
    prompt: 构建好的提示词
    """

    # 构建替换字典
    subs = {
        "Docstring": prob_description,
        "Code": complete_function_code,
        "discriminatpr_conditions": discriminator_condition,
        "generator_conditions": generator_condition,
        "input": input,
        "output": output
    }
    
    # 基础提示词模板
    base_prompt = """
<system>
You are a software verification system tasked with determining whether a given output is correct based on established correctness conditions.

**Objective**: Apply the provided conditions to assess if the output is correct. Your final answer must be strictly one line starting with "judge result: " followed by either "True" or "False".
</system>

<user>
**Function Docstring:**
{Docstring}

**Function Implementation:**
```python
{Code}
```

**Conditions for Assessing Output Correctness:**
```python
{discriminatpr_conditions}
```

**Conditions Used to Generate Error Outputs (for context):**
```python
{generator_conditions}
```

**Test Case:**
- Input: `{input}`
- Output: `{output}`

**Task**: Evaluate the output against all conditions for assessing output correctness. Based solely on these conditions, decide whether the output is correct.

**Output Format (strictly enforced):**
You must output exactly one line: `judge result: True` if the output is correct, or `judge result: False` if it is incorrect. Do not include any additional text, explanation, or punctuation.

**CRITICAL CONSTRAINTS**:
- Evaluate the output against every listed condition.
- Base your decision exclusively on the provided conditions.
- Adhere to the output format: only the single line with the specified prefix.
</user>
"""
    
    # 替换占位符
    prompt = copy.deepcopy(base_prompt)
    for key, value in subs.items():
        if f"{{{key}}}" in prompt:
            prompt = prompt.replace(f"{{{key}}}", str(value))
        else:
            DEFAULT_LOGGER.warning(f"Key {key} not found in prompt template.")
    
    return prompt


def extract_judge_result(completion):
    import re

    # 尝试从 answer 标签中提取
    answer_match = re.search(r'```answer\s*(.*?)```', completion, re.DOTALL)
    if answer_match:
        answer_content = answer_match.group(1)
        # 查找 "judge result:" 行，匹配 True 或 False
        judge_match = re.search(r'judge result:\s*(True|False)', answer_content, re.IGNORECASE)
        if judge_match:
            return judge_match.group(1)  # 返回 "True" 或 "False"

    # 备用方案：直接在整个文本中搜索
    judge_match = re.search(r'judge result:\s*(True|False)', completion, re.IGNORECASE)
    if judge_match:
        return judge_match.group(1)

    # 如果都找不到，记录警告并返回默认值
    DEFAULT_LOGGER.warning("Could not extract judge result from completion")
    return "False"  # 默认返回 False

def extract_tags(prompt_string):
    """
    从字符串中提取 <system> 和 <user> 标签的内容
    
    参数:
    prompt_string: 包含标签的完整字符串
    
    返回:
    tuple: (system_content, user_content)
    """
    import re
    
    # 提取 <system> 标签内容
    system_match = re.search(r'<system>(.*?)</system>', prompt_string, re.DOTALL)
    system_content = system_match.group(1).strip() if system_match else ""
    
    # 提取 <user> 标签内容
    user_match = re.search(r'<user>(.*?)</user>', prompt_string, re.DOTALL)
    user_content = user_match.group(1).strip() if user_match else ""
    
    return system_content, user_content