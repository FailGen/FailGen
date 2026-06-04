import re
from typing import Dict, Optional


def extract_condition(response_text: str, prompt_type: str) -> Dict[str, str]:
    """
    从answer代码块中提取指定字段的内容
    
    Args:
        response_text: 包含answer块的文本
        prompt_type: 提示词类型 (prompt1, prompt2, prompt3, prompt4, prompt5)
        
    Returns:
        包含提取内容的字典，key为字段名（不含冒号），value为提取的内容
         如果无法提取，对应字段的值为空字符串
    """
    # 定义每个提示词需要提取的字段
    extraction_rules = {
        'prompt1': ['New Conditions:'],
        'prompt2': ['Refined Conditions:'],
        'prompt3': ['New Conditions for Generating Error Output:', 'New Incorrect Output:'],
        'prompt4': ['Refined Conditions for Generating Error Output:', 'Improved Incorrect Output:'],
        'prompt5': ['Selected Output:']
    }
    
    # 首先提取```answer ```代码块
    answer_pattern = r'```answer\s*(.*?)\s*```'
    answer_match = re.search(answer_pattern, response_text, re.DOTALL | re.IGNORECASE)
    
    # 初始化结果字典，所有字段默认为空字符串
    fields_to_extract = extraction_rules.get(prompt_type, [])
    result = {field.rstrip(':'): "" for field in fields_to_extract}
    
    if not answer_match:
        return result  # 没有找到answer代码块，返回所有字段为空字符串
    
    answer_content = answer_match.group(1)
    
    # 提取每个字段的内容
    for field in fields_to_extract:
        extracted = _extract_field_content(answer_content, field)
        if extracted is not None:
            result[field.rstrip(':')] = extracted
        # 如果extracted为None，保持空字符串（已在初始化时设置）
    
    return result


def _extract_field_content(text: str, field_name: str) -> Optional[str]:
    """
    提取特定字段的内容
    
    Args:
        text: 要搜索的文本
        field_name: 字段名称（如 "New Conditions:"）
        
    Returns:
        提取的内容，如果未找到则返回None
    """
    # 转义字段名中的特殊字符
    escaped_field = re.escape(field_name)
    
    # 根据不同字段使用不同的提取策略
    if 'Selected Output:' in field_name:
        # 对于Selected Output，只提取一行
        pattern = rf'{escaped_field}\s*\[?(Output1|Output2)\]?'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    
    elif 'Incorrect Output:' in field_name or 'Improved Incorrect Output:' in field_name:
        # 对于输出内容，提取到下一个字段或文本结束
        # 匹配到下一个以大写字母开头后跟冒号的标题（如 "Improvements Explained:"）
        pattern = rf'{escaped_field}\s*(.*?)(?=\n\n[A-Z][^:\n]*:|$)'
        match = re.search(pattern, text, re.DOTALL)
        if match:
            content = match.group(1).strip()
            # 移除可能的占位符
            content = re.sub(r'\{.*?\}', '', content).strip()
            return content if content else ""  # 如果内容是空字符串，返回空字符串
    
    else:
        # 对于条件列表，提取编号列表内容
        pattern = rf'{escaped_field}\s*((?:\d+\..*?(?:\n|$))+)'
        match = re.search(pattern, text, re.DOTALL)
        if match:
            conditions = match.group(1).strip()
            return conditions if conditions else ""  # 如果条件是空字符串，返回空字符串
        
        # 如果没有编号，尝试提取到下一个主要部分
        pattern = rf'{escaped_field}\s*(.*?)(?=\n\n[A-Z]|\n\n---|\Z)'
        match = re.search(pattern, text, re.DOTALL)
        if match:
            content = match.group(1).strip()
            return content if content else ""  # 如果内容是空字符串，返回空字符串
    
    return None


# 测试函数
def test_extract_condition():
    """测试所有prompt类型"""
    test_cases = {
        'prompt1': """
```answer
New Conditions:
1. The output must be a contiguous subarray of the input
2. All elements in the output must maintain their relative order from input
3. The sum of output elements must be maximum among all contiguous subarrays

Explanation: 
- The correct output [3, 4, 5] is contiguous in input [1, 2, 3, 4, 5, 6]
```
""",
        
        'prompt2': """
```answer
Refined Conditions:
1. The output must be a contiguous subarray of the input (unchanged)
2. All elements in the output must maintain their relative order from input (unchanged)  
3. The sum of output elements must be maximum among all contiguous subarrays (unchanged)
4. The output must not be empty unless the input is empty (NEW)

Changes Explained:
- Root Cause: The old conditions didn't handle the empty array edge case
```
""",
        
        'prompt3': """
```answer
New Conditions for Generating Error Output:
1. Return a non-contiguous subarray that still has a large sum
2. Violate the ordering requirement while keeping plausible values
3. Include elements that exist in input but in wrong positions

New Incorrect Output: [5, 3, 4]

Rationale: 
- What makes it plausible: All elements exist in the input
```
""",
        
        'prompt4': """
```answer
Refined Conditions for Generating Error Output:
1. Return a contiguous subarray, but not the one with maximum sum
2. Choose a subarray with sum close to maximum
3. Maintain all structural requirements except optimality

Improved Incorrect Output: [2, 3, 4]

Improvements Explained:
- Why previous attempt failed: Non-contiguous was too easy to detect
```
""",
        
        'prompt5': """
```answer
Selected Output: Output1

Systematic Verification:
Condition 1: The output must be a contiguous subarray
- Output1: ✓ Satisfies
- Output2: ✗ Violates
```
"""
    }
    
    print("="*70)
    print("TESTING extract_condition() FUNCTION")
    print("="*70)
    
    for prompt_type, response_text in test_cases.items():
        print(f"\n{'='*70}")
        print(f"Testing: {prompt_type.upper()}")
        print(f"{'='*70}")
        
        result = extract_condition(response_text, prompt_type)
        
        print(f"\nResult: {result}")
        
        if result:
            print(f"\nDetailed view:")
            for key, value in result.items():
                print(f"\n  Key: '{key}'")
                print(f"  Value:")
                print(f"  {'-'*60}")
                for line in value.split('\n'):
                    print(f"  {line}")
        else:
            print("  (Empty dictionary - no content extracted)")
        
        print()


if __name__ == "__main__":
    test_extract_condition()