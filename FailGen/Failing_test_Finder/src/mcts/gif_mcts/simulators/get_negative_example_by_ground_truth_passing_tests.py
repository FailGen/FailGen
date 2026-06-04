"""
python get_negative_example_by_ground_truth_passing_tests.py
"""

from concurrent.futures import ThreadPoolExecutor
import json
import re
import io
import sys
import random
import os
import pandas as pd
import threading
from typing import Callable
from src.mcts.gif_mcts.simulators.get_model_response import get_model_response
from src.mcts.gif_mcts.simulators.get_model_response_local import get_model_response_local

def get_negative_example_by_ground_truth_passing_tests(prob_path, now_output, now_input):
    """
        1、首先根据prob_path得到task_name进而读取xlsx文件中表头"task_id"是task_name对应的各种信息（name、description、signature、canonical_solution、test_cases这些表头对应的信息）
        2、调用大模型根据subject的各种信息生成参考程序
        3、分别运行参考程序和正确程序结合now_input得到新的参考输出和正确输出
        4、重复第三步骤、直到新得到的参考输出不等于now_output和正确输出
    """
    # 第一步
    """
        "src/mcts/gif_mcts/simulators/CodeForces_Subject_1_100_for_experiment.xlsx"
        "src/mcts/gif_mcts/simulators/CodeForces_Subject_1_24_for_experiment.xlsx"
    """
    # 配置Failgen运行参数
    xlsx_file_path = "src/mcts/gif_mcts/simulators/CodeForces_Subject_1_100_for_experiment.xlsx"
    task_name = os.path.basename(prob_path)
    task_id, name, description, signature, canonical_solution, test_cases = get_subject_information(task_name, xlsx_file_path)
    correct_output = get_program_output(canonical_solution, now_input, name)
    # print("correct_output:", correct_output)
    # 配置Failgen运行参数
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        # print(f"Attempt {attempt}/{max_attempts}")
        # 第二步：调用大模型生成代码
        completion = get_model_response(form_prompt(task_id, name, description, signature, canonical_solution, test_cases))
        
        # 第三步：提取代码块
        new_reference_program = extract_codes(completion, name, canonical_solution)
        if new_reference_program is None:
            # print("Failed to extract valid code block, retrying...")
            continue
        
        # 第四步：执行程序并获取输出
        new_reference_output = get_program_output(new_reference_program, now_input, name)
        # print("new_reference_output:", new_reference_output)
        
        # 第五步：判断是否符合反例条件（与正确输出不同，且与当前错误输出不同）
        if new_reference_output != correct_output and new_reference_output != now_output:
            return new_reference_output

    # 多次尝试后仍未找到符合条件的反例
    print("Exceeded maximum attempts without finding a valid negative example.")
    return "Exceeded maximum attempts without finding a valid negative example."

def get_subject_information(task_name, xlsx_file_path):
    """
    从指定的 Excel 文件中读取与 task_name 匹配的题目信息。
    
    参数:
        task_name (str): 题目对应的 task_id（通常为文件夹名）
        xlsx_file_path (str): Excel 文件路径
    
    返回:
        tuple: (task_id, name, description, signature, canonical_solution, test_cases)
    """
    # 读取 Excel 文件
    df = pd.read_excel(xlsx_file_path)
    
    # 确保 task_id 列存在（可根据实际列名调整）
    if 'task_id' not in df.columns:
        raise KeyError("Excel 文件中未找到 'task_id' 列，请检查列名。")
    
    # 将 task_id 列统一转换为字符串以便匹配（避免数值/字符串不一致）
    df['task_id'] = df['task_id'].astype(str)
    task_name = str(task_name)
    
    # 查找匹配行
    row = df[df['task_id'] == task_name]
    if row.empty:
        raise ValueError(f"未在 Excel 中找到 task_id 为 '{task_name}' 的题目信息。")
    
    # 提取第一条匹配记录
    record = row.iloc[0]
    
    # 提取所需字段（可根据实际列名微调）
    task_id = record['task_id']
    name = record.get('name', '')
    description = record.get('description', '')
    signature = record.get('signature', '')
    canonical_solution = record.get('canonical_solution', '')
    test_cases = record.get('test_cases', '')
    
    return task_id, name, description, signature, canonical_solution, test_cases

def form_prompt(task_id, name, description, signature, canonical_solution, test_cases):
    question = ""
    if "input(" in canonical_solution or "print(" in canonical_solution or "sys.stdin" in canonical_solution:
        question = (
            f"Can you write a complete, runnable Python program based on the following specification?\n\n"
            f"However, this program has some defects; it is not completely correct, and some test cases fail."
            f"task_id:\n{task_id}\n\n"
            f"name:\n{name}\n\n"
            f"description:\n{description}\n\n"
            f"signature:\n{signature}\n\n"
            f"canonical_solution:\n{canonical_solution}\n\n"
            f"test_cases:\n{test_cases}\n\n"
            f"Requirements:\n"
            f"1. The program MUST read all input from standard input (using `input()`).\n"
            f"2. The program MUST write the final answer to standard output (using `print()`).\n"
            f"3. The logic must strictly adhere to the provided specification.\n\n"
            f"Please output the full code in a single code block like this:\n\n"
            f"```python\n"
            f"# Imports (if any)\n"
            f"# ...\n"
            f"# Main logic that reads from input() / sys.stdin and calls print()\n"
            f"# ...\n"
            f"```\n\n"
            f"Make sure the program is self-contained and ready to run on a command line.\n"
        )
    else:
        question = (
            f"Can you write a function with the following specification:\n\n"
            f"However, this program has some defects; it is not completely correct, and some test cases fail."
            f"task_id:\n{task_id}\n\n"
            f"name:\n{name}\n\n"
            f"description:\n{description}\n\n"
            f"signature:\n{signature}\n\n"
            f"canonical_solution:\n{canonical_solution}\n\n"
            f"test_cases:\n{test_cases}\n\n"
            f"Please write the full code in one go like this :\n\n"
            f"```python\n"
            f"# imports ...\n"
            f"# Auxiliary functions and classes ...\n"
            f"def {name}{signature}:\n"
            f"    # {name} code ...\n"
            f"# End of python code\n"
            f"```\n\n"
            f"Please ensure the function adheres strictly to the provided specifications.Do not add extra code other than functions\n"
        )
    return question

def extract_python_code_blocks(text):
    code_blocks = []
    start_tag = "```python"
    end_tag = "```"
    start = 0

    while True:
        start_idx = text.find(start_tag, start)
        if start_idx == -1:
            break
        start_idx += len(start_tag)
        end_idx = text.find(end_tag, start_idx)
        if end_idx == -1:
            break
        code = text[start_idx:end_idx].strip()
        code_blocks.append(code)
        start = end_idx + len(end_tag)

    return code_blocks

def extract_codes(content, name, canonical_solution):
    # print("content",content)
    code_blocks = extract_python_code_blocks(content)
    if not code_blocks:
        return None

    # 判断是否为控制台交互式程序
    if "input(" in canonical_solution or "print(" in canonical_solution or "sys.stdin" in canonical_solution:
        return code_blocks[0]          # 控制台程序通常只有一个代码块
    else:
        # 函数场景：查找包含目标函数名的代码块
        for code in code_blocks:
            if f"def {name}" in code:
                return code
        return None

def get_program_output(code_string, test_input, function_name):
    # 判断代码是否为控制台交互式
    if "input(" in code_string or "print(" in code_string or "sys.stdin" in code_string:
        # 将输入转换为字符串（假设 test_input[0] 可被 str() 转换）
        stdin_data = str(test_input[0]) if test_input else ""
        return run_python_code_with_input(code_string, stdin_data)
    else:
        return create_code_namesapce(code_string, test_input, function_name)

# 自动化运行控制台输入输出的程序
import subprocess
import tempfile

def run_python_code_with_input(code_str: str, stdin_str: str, timeout: int = 10) -> str:
    """
    使用子进程安全执行代码字符串，提供标准输入并捕获标准输出。
    
    参数:
        code_str: 要执行的 Python 代码
        stdin_str: 提供给标准输入的字符串
        timeout: 执行超时时间（秒）
    
    返回:
        程序的标准输出字符串；若出错或超时返回 '运行时错误'
    """
    tmp_path = None
    try:
        # 将代码写入临时文件（避免 shell 注入问题）
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.py', delete=False, encoding='utf-8'
        ) as f:
            f.write(code_str)
            tmp_path = f.name

        # 使用 subprocess 运行，完全隔离文件描述符
        result = subprocess.run(
            [sys.executable, tmp_path],
            input=stdin_str,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        # 即使有 stderr 输出，也返回 stdout（与原有行为一致）
        return result.stdout

    except subprocess.TimeoutExpired:
        return '运行时错误'
    except Exception as e:
        return f'{str(e)}'
    finally:
        # 清理临时文件
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except Exception as e:
                return f'{str(e)}'

def create_code_namesapce(code_string, test_input, function_name):
    code_namespace = {}

    # 执行代码
    try:
        exec(code_string, code_namespace)
    except Exception as e:
        print(f"代码执行错误: {str(e)}")
        return f'{str(e)}'

    # 获取函数
    if function_name not in code_namespace:
        print(f"错误: 正确代码中未找到函数 {function_name}")
        return '正确代码中未找到函数'

    code_function = code_namespace[function_name]
    code_output = execute_function(code_function, test_input)
    return code_output

def execute_function(code_function, test_input, timeout=10):
    # print("code_function:",code_function)
    # print("test_input:",test_input)
    """
    执行函数并返回结果，超时则返回错误信息
    
    参数:
        code_function: 要执行的函数
        test_input: 测试输入
        timeout: 超时时间(秒)，默认10秒 ->默认程序陷入死循环
        
    返回:
        函数执行结果或'运行时错误'
    """
    result = [None]
    exception = [None]
    
    def target():
        try:
            if isinstance(test_input, list) and len(test_input) == 1:
                result[0] = code_function(test_input[0])
            elif isinstance(test_input, list):
                result[0] = code_function(*test_input)
            else:
                result[0] = code_function(test_input)
        except Exception as e:
            exception[0] = e
    
    thread = threading.Thread(target=target)
    thread.daemon = True
    thread.start()
    thread.join(timeout)
    
    if thread.is_alive():
        # 超时
        return '运行时错误'
    elif exception[0] is not None:
        # 函数执行出错
        return f'{str(exception[0])}'
    else:
        return result[0]

# input = ["""2
# 1 1 3
# 3 1 7"""]
# output = ["""3
# 1 2 0.500000000000 0.500000000000
# 2 3 1.500000000000 0.500000000000
# 3 4 1.000000000000 1.000000000000
# 6
# 1 2 0.866025403784 0.500000000000
# 2 3 1.863700507247 0.431850253623
# 3 4 1.434175150161 0.784074873188
# 4 5 2.431850253623 0.715925126812
# 5 6 2.002324896538 1.068149746377
# 6 7 3.000000000000 1.000000000000
# """]
# get_negative_example_by_ground_truth_passing_tests("./CodeForce/test/Task_010", output, input)
            