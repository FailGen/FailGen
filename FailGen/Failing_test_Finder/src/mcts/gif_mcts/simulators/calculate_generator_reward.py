import copy
from src.mcts.gif_mcts.simulators.get_model_response import get_model_response
from src.mcts.gif_mcts.simulators.get_model_response_local import get_model_response_local
from mloggers import ConsoleLogger, LogLevel
DEFAULT_LOGGER = ConsoleLogger(LogLevel.INFO)

def calculate_dualmcts_reward(prob_description, complete_function_code, outs, ins, state_node, next_state_node, new_condition, new_length, new_incorrect_output, discriminator_condition, action_type="generator"):
    """
    计算 DualMCTS 的奖励
    
    参数:
    state_node: 当前状态节点
    action_type: 行为类型，默认为 "generator"
    
    返回:
    reward: 奖励值
    selected_output: 选择的输出
    """
    extra_info = {}
    extra_info['bug'] = False
    extra_info['error_information'] = None
    correct_selected_output = 0
    for output, input in zip(outs[:state_node.now_generator_condition_length + new_length], ins[:state_node.now_generator_condition_length + new_length]):
        # 1. 构建提示词
        prompt = form_dualmcts_prompt(prob_description, complete_function_code, output, input, new_condition, state_node, new_incorrect_output, discriminator_condition)
        
        # 2. 提取 system 和 user 内容
        system_content, user_content = extract_tags(prompt)
        
        # 3. 调用大模型获取响应
        completion = get_model_response(system_content, user_content)
        
        # 4. 提取选择的答案
        selected_output = extract_selected_output(completion)
        next_state_node.selected_output = selected_output
        if 'Output1' == selected_output:
            correct_selected_output= correct_selected_output + 1
    return (1 - correct_selected_output / (state_node.now_generator_condition_length + new_length)), extra_info, new_condition

def form_dualmcts_prompt(prob_description, complete_function_code, output, input, new_condition, state_node, new_incorrect_output, discriminator_condition):
    """
    构建 DualMCTS 的提示词
    
    参数:
    state_node: 当前状态节点
    
    返回:
    prompt: 构建好的提示词
    """

    # 构建替换字典
    subs = {
        "Docstring": prob_description,
        "Code": complete_function_code,
        "discriminatpr_conditions": discriminator_condition,
        "generator_conditions": new_condition,
        "input": input,
        "output1": output,
        "output2": new_incorrect_output
    }
    
    # 基础提示词模板
    base_prompt = """
<system>
You are a software verification system tasked with selecting the correct output from multiple candidates using established correctness conditions.

**Objective**: Apply your conditions for assessing correctness to identify which output is correct.

**Performance Metric**: Selection accuracy across all test cases.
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
- Output Option 1: `{output1}`
- Output Option 2: `{output2}`

**Task**: Determine which output is correct by applying your conditions.

**Output Format:**
```answer
Selected Output: Output1 or Output2

Verification Process:
- Condition 1: [How Output1 satisfies/violates it] | [How Output2 satisfies/violates it]
- Condition 2: [How Output1 satisfies/violates it] | [How Output2 satisfies/violates it]
...

Decision Reasoning: [Explain why the selected output is correct and the other is incorrect based on the conditions]

Confidence: [High/Medium/Low] - [Explain your confidence level]
```
Note that Output1 or Output2 can only contain either Output1 or Output2. For example,
- Input: `[[[4, 3, 200000, [[1, 2, 50000, 'r'], [2, 3, 100000, 'g'], [3, 4, 200000, 'b']]]]]`
- Output Option 1: `[150000]`
- Output Option 2: `[150001]`
The result can only be Selected Output: Output1, not [150000].

**CRITICAL CONSTRAINTS**:
- Must evaluate BOTH outputs against ALL conditions
- Selection must be based solely on the provided conditions
- Explain which specific conditions differentiate the outputs
- Show your reasoning process transparently

**Requirements**:
1. Systematically apply each condition to both outputs
2. Identify which conditions each output satisfies/violates
3. Select the output that best satisfies the conditions
4. Provide clear justification for your selection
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


def extract_selected_output(completion):
    """
    从大模型的回复中提取选择的输出
    
    参数:
    completion: 大模型的完整回复
    
    返回:
    selected_output: "Output1" 或 "Output2"
    """
    import re

    # 尝试从 answer 标签中提取
    answer_match = re.search(r'```answer\s*(.*?)```', completion, re.DOTALL)
    if answer_match:
        answer_content = answer_match.group(1)
        # 查找 "Selected Output:" 行
        selected_match = re.search(r'Selected Output:\s*(Output[12])', answer_content, re.IGNORECASE)
        if selected_match:
            return selected_match.group(1)
    
    # 备用方案：直接在整个文本中搜索
    selected_match = re.search(r'Selected Output:\s*(Output[12])', completion, re.IGNORECASE)
    if selected_match:
        return selected_match.group(1)
    
    # 如果都找不到，记录警告并返回默认值
    DEFAULT_LOGGER.warning("Could not extract selected output from completion")
    return "Output2"  # 默认返回 Output1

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