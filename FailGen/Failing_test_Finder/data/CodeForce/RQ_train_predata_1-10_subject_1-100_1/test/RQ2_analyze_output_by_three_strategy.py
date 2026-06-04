"""
conda activate codeworldmodels
python RQ2_analyze_output_by_three_strategy.py
RQ2：Consistent-only、Majority、Minority
"""
import json
import threading
import concurrent.futures
from pathlib import Path
from typing import Any, Dict, List, Tuple, Union
import os
import sys

# ---------- 类型定义 ----------
HashableRep = Union[None, bool, int, str, Tuple['HashableRep', ...]]

# ---------- 辅助函数 ----------
def get_correct_output(code_string, test_input, function_name):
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



def _hashable_representation(obj: Any, precision: int = 6) -> HashableRep:
    """将对象转换为可哈希的规范化表示，用于分组。对浮点数舍入处理。"""
    if obj is None:
        return None
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, (int, float)):
        if isinstance(obj, int):
            return obj
        scaled = round(obj * (10 ** precision))
        return scaled
    if isinstance(obj, str):
        return obj
    if isinstance(obj, (list, tuple)):
        return tuple(_hashable_representation(item, precision) for item in obj)
    if isinstance(obj, dict):
        items = sorted((k, _hashable_representation(v, precision)) for k, v in obj.items())
        return tuple(items)
    return repr(obj)


def calculate_FN(actual_outputs, selected_outputs, correct_output):
    FN = 0
    N_count = 0
    for actual_output in actual_outputs:
        if len(selected_outputs) != 0:
            if actual_output != selected_outputs[0]["output"]:
                N_count = N_count + 1
        else:
            N_count = N_count + 1

        if actual_output == correct_output:
            if len(selected_outputs) == 0:
                FN = FN + 1
                continue
            if actual_output != selected_outputs[0]["output"]:
                FN = FN + 1
    return FN, N_count


def calculate_FP(actual_outputs, selected_outputs, correct_output):
    FP = 0
    for actual_output in actual_outputs:
        if actual_output != correct_output:
            if len(selected_outputs) == 0:
                continue
            if actual_output == selected_outputs[0]["output"]:
                FP = FP + 1
    return FP


def calculate_TP(actual_outputs, selected_outputs, correct_output):
    TP = 0
    P_count = 0
    for actual_output in actual_outputs:
        if len(selected_outputs) != 0:
            if actual_output == selected_outputs[0]["output"]:
                P_count = P_count +1
        if actual_output == correct_output:
            if len(selected_outputs) == 0:
                continue
            if actual_output == selected_outputs[0]["output"]:
                TP = TP + 1
    return TP, P_count


def calculate_Recall(TP, FN):
    if TP + FN == 0:
        return 0.0
    return TP / (TP + FN)


def calculate_Precision(TP, FP):
    if TP + FP == 0:
        return 0.0
    return TP / (TP + FP)


def calculate_F1(Recall, Precision):
    if Precision + Recall == 0:
        return 0.0
    return 2 * (Precision * Recall) / (Precision + Recall)


def process_item(item: Dict, correct_code_cache: Dict) -> Union[Dict, None]:
    # 跳过条件
    if "all_results" not in item or "functional_incoherence_inputs" not in item:
        return None
    if "majority_voting_input_and_output" in item:
        return None

    all_results = item["all_results"]
    functional_inputs = item["functional_incoherence_inputs"]
    if len(all_results) != len(functional_inputs):
        print(f"警告: item 中 all_results 和 functional_incoherence_inputs 长度不一致，跳过")
        return None

    task_id = item["task_id"]
    if task_id not in correct_code_cache:
        try:
            with open(f'./{task_id}/correct_solutions.txt', 'r', encoding='utf-8') as f:
                correct_code_cache[task_id] = f.read()
        except FileNotFoundError:
            print(f"错误: 找不到正确代码文件 ./{task_id}/correct_solutions.txt")
            return None
    correct_complete_function_code = correct_code_cache[task_id]

    majority_results = []
    minority_results = []
    consistent_results = []
    correct_outputs = []

    # ===== 初始化 TP, FP, FN 以及新增的 P_count, N_count =====
    TP_major = TP_minor = TP_consistent = 0
    FP_major = FP_minor = FP_consistent = 0
    FN_major = FN_minor = FN_consistent = 0
    P_count_major = P_count_minor = P_count_consistent = 0
    N_count_major = N_count_minor = N_count_consistent = 0

    for results_list, inputs_list in zip(all_results, functional_inputs):
        if not results_list:
            majority_results.append([])
            minority_results.append([])
            consistent_results.append([])
            continue

        # 哈希分组（保持不变）
        groups: Dict[HashableRep, Tuple[List[int], Any]] = {}
        for idx, out in enumerate(results_list):
            h = _hashable_representation(out)
            if h not in groups:
                groups[h] = ([idx], out)
            else:
                groups[h][0].append(idx)

        consistent_pairs = []
        majority_pairs = []
        minority_pairs = []

        if (len(groups) == 1 and None not in groups) or (len(groups) == 2 and None in groups):
            if None in groups:
                valid_groups = {k: v for k, v in groups.items() if k is not None}
                indices, out_val = next(iter(valid_groups.values()))
            else:
                indices, out_val = next(iter(groups.values()))
            consistent_pairs = [{"input": inputs_list, "output": results_list[i]} for i in indices]
            majority_pairs = consistent_pairs
            minority_pairs = consistent_pairs
        else:
            items_list = list(groups.items())
            items_list.sort(key=lambda x: len(x[1][0]))
            min_indices, min_out = items_list[0][1]
            max_indices, max_out = items_list[-1][1]
            majority_pairs = [{"input": inputs_list, "output": results_list[i]} for i in max_indices]
            minority_pairs = [{"input": inputs_list, "output": results_list[i]} for i in min_indices]

        majority_results.append(majority_pairs)
        minority_results.append(minority_pairs)
        consistent_results.append(consistent_pairs)

        correct_output = get_correct_output(correct_complete_function_code, inputs_list, item['name'])
        correct_outputs.append(correct_output)

        # ===== 修正：解包函数返回值，并累加 P_count / N_count =====
        # Majority
        tp_m, p_m = calculate_TP(results_list, majority_pairs, correct_output)
        TP_major += tp_m
        P_count_major += p_m
        FP_major += calculate_FP(results_list, majority_pairs, correct_output)
        fn_m, n_m = calculate_FN(results_list, majority_pairs, correct_output)
        FN_major += fn_m
        N_count_major += n_m

        # Minority
        tp_min, p_min = calculate_TP(results_list, minority_pairs, correct_output)
        TP_minor += tp_min
        P_count_minor += p_min
        FP_minor += calculate_FP(results_list, minority_pairs, correct_output)
        fn_min, n_min = calculate_FN(results_list, minority_pairs, correct_output)
        FN_minor += fn_min
        N_count_minor += n_min

        # Consistent
        tp_con, p_con = calculate_TP(results_list, consistent_pairs, correct_output)
        TP_consistent += tp_con
        P_count_consistent += p_con
        FP_consistent += calculate_FP(results_list, consistent_pairs, correct_output)
        fn_con, n_con = calculate_FN(results_list, consistent_pairs, correct_output)
        FN_consistent += fn_con
        N_count_consistent += n_con

    # 返回字典中加入新字段
    return {
        "majority_voting_input_and_output": majority_results,
        "minority_voting_input_and_output": minority_results,
        "consistent_only_input_and_output": consistent_results,
        "correct_outputs": correct_outputs,
        "TP_major": TP_major,
        "TP_minor": TP_minor,
        "TP_consistent": TP_consistent,
        "FP_major": FP_major,
        "FP_minor": FP_minor,
        "FP_consistent": FP_consistent,
        "FN_major": FN_major,
        "FN_minor": FN_minor,
        "FN_consistent": FN_consistent,
        # 新增字段
        "P_count_major": P_count_major,
        "N_count_major": N_count_major,
        "P_count_minor": P_count_minor,
        "N_count_minor": N_count_minor,
        "P_count_consistent": P_count_consistent,
        "N_count_consistent": N_count_consistent,
    }


# ---------- 多线程主函数 ----------
def analyze_output_by_three_strategy_multithread(input_dir: str, output_dir: str, max_workers: int = 8):
    """
    使用多线程处理所有 JSON 文件中的 item。
    每个 JSON 文件内部的 item 并发处理，处理完后统一写回。
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 正确代码缓存（跨文件共享，只读，线程安全）
    correct_code_cache = {}

    for json_file in input_path.glob("*.json"):
        print(f"处理文件: {json_file.name}")
        with open(json_file, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                print(f"跳过文件 {json_file}，JSON 解析错误: {e}")
                continue

        # 收集需要处理的 item 及其索引
        items_to_process = []
        for idx, item in enumerate(data):
            if ("all_results" in item and
                "functional_incoherence_inputs" in item and
                "majority_voting_input_and_output" not in item):
                items_to_process.append((idx, item))

        if not items_to_process:
            print(f"  文件 {json_file.name} 中没有需要处理的 item，跳过")
            continue

        # 使用线程池并行处理
        results_by_idx = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_idx = {
                executor.submit(process_item, item, correct_code_cache): idx
                for idx, item in items_to_process
            }
            for future in concurrent.futures.as_completed(future_to_idx):
                idx = future_to_idx[future]
                try:
                    result = future.result()
                    if result is not None:
                        results_by_idx[idx] = result
                except Exception as e:
                    print(f"处理 item 索引 {idx} 时出错: {e}")

        # 将结果写回原数据
        for idx, fields in results_by_idx.items():
            data[idx].update(fields)

        # 写回 JSON 文件
        output_file = output_path / json_file.name
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  已完成 {len(results_by_idx)} 个 item，输出至 {output_file}")


# ---------- 入口 ----------
if __name__ == "__main__":
    # 可根据需要调整路径和线程数
    input_dir = "experiment-functional_results"
    output_dir = "RQ2_analyze_output_by_three_strategy"
    analyze_output_by_three_strategy_multithread(input_dir, output_dir, max_workers=8)