"""
功能说明:
    1. 用符合consistent_output约束的output对应的测试用例来为待分析程序生成failing test(触发缺陷断言)
    2. 测试用例的形式: [[[测试输入],[期望输出]], [[],[]], [[],[]]]
    3. 测试输入: [函数参数列表(为list类型)],期望输出: []

使用方法:
    deactivate
    screen -S find_failing_test_by_condition
    conda activate codeworldmodels
    python find_failing_test_by_condition.py
output是否正确
程序是否正确
"""

import os
os.environ["CUDA_VISIBLE_DEVICES"] = "0"
import sys
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
import re
import io
import random
import pandas as pd
import threading
from typing import Callable
from extract_all_results import extract_all_results
from extract_inputs import extract_inputs
from extract_consistent_input_output import extract_consistent_input_output
from filter_test_case_by_condition import filter_test_case_by_condition


def get_source_file_path_list(task_path):
    """
    根据任务路径获取对应的实验结果文件路径列表
    
    参数:
        task_path: 任务路径
    返回:
        source_file_path_list: 源文件路径列表
    """
    task_name = os.path.basename(task_path)
    base_dir = os.path.dirname(task_path) + '/experiment-functional_results'
    
    # 定义任务范围到文件前缀的映射
    task_mapping = {
        ("Task_001", "Task_005"): "subject_1-5",
        ("Task_006", "Task_010"): "subject_6-10",
        ("Task_011", "Task_015"): "subject_11-15",
        ("Task_016", "Task_020"): "subject_16-20",
        ("Task_021", "Task_024"): "subject_21-24",
    }
    
    # 查找对应的文件前缀
    file_prefix = None
    for (start, end), prefix in task_mapping.items():
        if start <= task_name <= end:
            file_prefix = prefix
            break
    
    if file_prefix is None:
        return []
    
    # 生成文件路径列表
    source_file_path_list = [
        os.path.join(base_dir, f"{file_prefix}_{i}.json")
        for i in range(1, 11)
    ]
    
    return source_file_path_list


def find_failing_test(correct_code_string, analyze_code_string, test_cases, function_name):
    """
    自动测试Python代码并检测failing test
    
    参数:
        correct_code_string: 正确的代码字符串
        analyze_code_string: 需要分析的代码字符串
        test_cases: 测试用例列表,格式为 [[[测试输入], [预期输出]], ...]
        function_name: 要测试的函数名称
        
    返回:
        failing_test: 失败的测试用例列表
        correct_output_count: 正确输出与预期输出一致的数量
        failing_test_count: 触发failing test的数量
        exceptions: 执行发生异常的测试用例列表, 每个元素为 {"index":, "input":, "error":}
        RQ1_TP: RQ1 TP数量
        RQ1_FP: RQ1 FP数量
        RQ1_FN: RQ1 FN数量
    """
    print(f"正在测试函数: {function_name}")
    print(f"总测试用例数: {len(test_cases)}\n")

    correct_output_count = 0
    failing_test_count = 0
    failing_test = []
    exceptions = []
    RQ1_TP = 0
    RQ1_FP = 0
    RQ1_FN = 0

    total_cases = len(test_cases)
    TOTAL_RQ1_PARTS = 4

    # total_cases不足4时，只能分成total_cases个非空部分，剩余空部分自动记FN
    actual_parts = min(total_cases, TOTAL_RQ1_PARTS)

    # 没有测试用例时，4个部分都视为FN
    if total_cases == 0:
        RQ1_FN = TOTAL_RQ1_PARTS
        print(f"\n统计信息:")
        print(f"  正确输出与预期输出一致: 0/0")
        print(f"  触发failing test: 0/0")
        print(f"  执行异常数: 0")
        print(f"  RQ1_TP: 0")
        print(f"  RQ1_FP: 0")
        print(f"  RQ1_FN: 4")
        return failing_test, correct_output_count, failing_test_count, exceptions, RQ1_TP, RQ1_FP, RQ1_FN

    # 当前实验段编号（0-based）
    experiment_count = 0

    # 当前实验段状态
    has_diff = False      # 当前段内是否出现 expected_output != actual_output
    rq1_recorded = False  # 当前段内是否已经记过 TP 或 FP

    def get_current_experiment(i, total_cases):
        """
        根据测试用例序号 i(从1开始) 计算所属实验段编号（0-based）
        规则：
            - total_cases >= 4: 按比例分到4段
            - total_cases < 4: 每个case单独占一段
        """
        if total_cases >= TOTAL_RQ1_PARTS:
            return (i - 1) * TOTAL_RQ1_PARTS // total_cases
        else:
            return i - 1

    for i, test_case in enumerate(test_cases, 1):
        test_input = test_case[0]
        expected_output = test_case[1] if len(test_case) > 1 else None

        if i % 100 == 0:
            print(f"测试用例 {i}:")
            print(f"  输入: {test_input}")
            print(f"  预期输出: {expected_output}")

        try:
            correct_output = get_program_output(correct_code_string, test_input, function_name)
            actual_output = get_program_output(analyze_code_string, test_input, function_name)

            print(f"测试用例 {i}:")
            print(f"  输入: {test_input}")
            print(f"  正确输出: {correct_output}")
            print(f"  实际输出: {actual_output}")
            print(f"  预期输出: {expected_output}")

            # 统计全部failing test
            if correct_output == expected_output:
                correct_output_count += 1
                print(f"  ✓ 正确输出与预期输出一致")
                if expected_output is not None and expected_output != actual_output:
                    failing_test_count += 1
                    failing_test.append(test_case)
                    print(f"  ✗ Failing test(实际输出与预期输出不一致)")
                else:
                    print(f"  ✓ 通过")
            else:
                print(f"  ✗ 正确输出与预期输出不一致")

            # ==================== RQ1统计逻辑开始 ====================
            current_experiment = get_current_experiment(i, total_cases)

            # 如果进入了新实验段，先结算前面的实验段
            while experiment_count < current_experiment:
                if not has_diff:
                    RQ1_FN += 1
                    print(f"  [RQ1] 实验段 {experiment_count + 1} 无 expected_output != actual_output，RQ1_FN+1")
                experiment_count += 1
                has_diff = False
                rq1_recorded = False

            # 当前实验段内，只记录一次 TP 或 FP
            if expected_output is not None and expected_output != actual_output:
                has_diff = True
                if not rq1_recorded:
                    if expected_output == correct_output:
                        RQ1_TP += 1
                        print(f"  [RQ1] 实验段 {experiment_count + 1} 首次命中 TP，RQ1_TP+1")
                    else:
                        RQ1_FP += 1
                        print(f"  [RQ1] 实验段 {experiment_count + 1} 首次命中 FP，RQ1_FP+1")
                    rq1_recorded = True
            # ==================== RQ1统计逻辑结束 ====================

            print()

        except Exception as e:
            print(f"测试用例 {i}:")
            print(f"  输入: {test_input}")
            print(f"  ✗ 执行错误: {str(e)}\n")

            exceptions.append({
                "index": i,
                "input": test_input,
                "error": str(e)
            })

            # 异常情况下仍然推进实验段边界
            current_experiment = get_current_experiment(i, total_cases)
            while experiment_count < current_experiment:
                if not has_diff:
                    RQ1_FN += 1
                    print(f"  [RQ1] 实验段 {experiment_count + 1} 无 expected_output != actual_output，RQ1_FN+1")
                experiment_count += 1
                has_diff = False
                rq1_recorded = False

    # 先结算所有非空实验段
    while experiment_count < actual_parts:
        if not has_diff:
            RQ1_FN += 1
            print(f"  [RQ1] 实验段 {experiment_count + 1} 无 expected_output != actual_output，RQ1_FN+1")
        experiment_count += 1
        has_diff = False
        rq1_recorded = False

    # 再把不足4段的空实验段自动补成FN
    while experiment_count < TOTAL_RQ1_PARTS:
        RQ1_FN += 1
        print(f"  [RQ1] 实验段 {experiment_count + 1} 为空，自动RQ1_FN+1")
        experiment_count += 1

    print(f"\n统计信息:")
    print(f"  正确输出与预期输出一致: {correct_output_count}/{len(test_cases)}")
    print(f"  触发failing test: {failing_test_count}/{len(test_cases)}")
    print(f"  执行异常数: {len(exceptions)}")
    print(f"  RQ1_TP: {RQ1_TP}")
    print(f"  RQ1_FP: {RQ1_FP}")
    print(f"  RQ1_FN: {RQ1_FN}")

    return failing_test, correct_output_count, failing_test_count, exceptions, RQ1_TP, RQ1_FP, RQ1_FN
    

def get_fn_count(correct_code_string, analyze_code_string, test_cases, function_name):
    """
    计算实际输出与正确输出一致的测试用例数量 (fn_count)

    参数:
        correct_code_string: 正确的代码字符串
        analyze_code_string: 需要分析的代码字符串
        test_cases: 测试用例列表,格式为 [[[测试输入], ...], ...]
        function_name: 要测试的函数名称

    返回:
        fn_count: actual_output == correct_output 的用例数量
    """
    fn_count = 0

    for test_case in test_cases:
        test_input = test_case[0]
        try:
            correct_output = get_program_output(correct_code_string, test_input, function_name)
            actual_output = get_program_output(analyze_code_string, test_input, function_name)
            if correct_output == actual_output:
                fn_count += 1
        except Exception:
            continue

    return fn_count


def get_program_output(code, test_input, name):
    # 判断代码是否为控制台交互式
    if "input(" in code or "print(" in code or "sys.stdin" in code:
        stdin_data = str(test_input[0]) if test_input else ""
        return run_python_code_with_input(code, stdin_data)
    else:
        return create_code_namesapce(code, test_input, name)


def run_python_code_with_input(code_str: str, stdin_str: str, timeout: int = 10) -> str:
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.py', delete=False, encoding='utf-8'
        ) as f:
            f.write(code_str)
            tmp_path = f.name

        result = subprocess.run(
            [sys.executable, tmp_path],
            input=stdin_str,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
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
    try:
        exec(code_string, code_namespace)
    except Exception as e:
        print(f"代码执行错误: {str(e)}")
        return f'{str(e)}'

    if function_name not in code_namespace:
        print(f"错误: 正确代码中未找到函数 {function_name}")
        return '正确代码中未找到函数'

    code_function = code_namespace[function_name]
    code_output = execute_function(code_function, test_input)
    return code_output


def execute_function(code_function, test_input, timeout=10):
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
        return '运行时错误'
    elif exception[0] is not None:
        return f'{str(exception[0])}'
    else:
        return result[0]


def get_condition_content(task_path):
    task_name = os.path.basename(task_path)
    task_num = int(task_name.split('_')[-1])
    task_id = str(task_num - 1)

    discriminator_condition_file_path = f"../results/SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1_Dual_adversarial_mcts_discriminator/{task_id}/discriminator_best_condition.py"
    generator_condition_file_path = f"../results/SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1_Dual_adversarial_mcts_generator/{task_id}/generator_best_condition.py"
    generator_incorrect_output_file_path = f"../results/SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1_Dual_adversarial_mcts_generator/{task_id}/generator_best_incorrect_output.py"
    prob_description_file_path = f"../data/SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1/test/{task_name}/question.txt"
    complete_function_file_path = f"../data/SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1/test/{task_name}/buggy_solutions.txt"
    
    discriminator_condition = "discriminator_condition"
    generator_condition = "generator_condition"
    generator_incorrect_output = "generator_incorrect_output"
    prob_description = "prob_description"
    complete_function = "complete_function"
    
    if os.path.exists(discriminator_condition_file_path):
        try:
            with open(discriminator_condition_file_path, 'r', encoding='utf-8') as f:
                discriminator_condition = f.read()
        except Exception as e:
            print(f"  警告:读取discriminator_condition文件失败 - {discriminator_condition_file_path}: {str(e)}")
    
        try:
            with open(prob_description_file_path, 'r', encoding='utf-8') as f:
                prob_description = f.read()
        except Exception as e:
            print(f"  警告:读取prob_description文件失败 - {prob_description_file_path}: {str(e)}")
    
        try:
            with open(complete_function_file_path, 'r', encoding='utf-8') as f:
                complete_function = f.read()
        except Exception as e:
            print(f"  警告:读取complete_function文件失败 - {complete_function_file_path}: {str(e)}")
    else:
        print(f"  提示: 过滤文件{discriminator_condition_file_path}不存在")
        
    if os.path.exists(generator_condition_file_path) or os.path.exists(generator_incorrect_output_file_path):
        try:
            with open(generator_incorrect_output_file_path, 'r', encoding='utf-8') as f:
                generator_incorrect_output = f.read()
        except Exception as e:
            print(f"  警告:读取generator_incorrect_output文件失败 - {generator_incorrect_output_file_path}: {str(e)}")
            discriminator_generator_incorrect_output_file_path = f"../results/RQ_train_predata_1-10_subject_1-100_1/RQ_train_predata_1-10_subject_1-100_1_Dual_adversarial_mcts_discriminator/{task_id}/generator_best_incorrect_output.py"
            try:
                with open(discriminator_generator_incorrect_output_file_path, 'r', encoding='utf-8') as f:
                    generator_incorrect_output = f.read()
            except Exception as e:
                print(f"  警告:读取generator_incorrect_output文件失败 - {discriminator_generator_incorrect_output_file_path}: {str(e)}")

        try:
            with open(generator_condition_file_path, 'r', encoding='utf-8') as f:
                generator_condition = f.read()
        except Exception as e:
            print(f"  警告:读取generator_condition文件失败 - {generator_condition_file_path}: {str(e)}")
    else:
        print(f"  提示: 过滤文件{generator_condition_file_path}不存在")

    return discriminator_condition, generator_condition, generator_incorrect_output, prob_description, complete_function


def process_single_task(task_path):
    print(f"处理任务: {task_path}")
    
    if not os.path.exists(task_path):
        print(f"  警告:目录不存在!")
        return None, None
    
    solutions_file = os.path.join(task_path, 'buggy_solutions.txt')
    if not os.path.exists(solutions_file):
        print(f"  警告:solutions.txt 文件不存在!")
        return None, None
    
    with open(solutions_file, "r") as f:
        complete_function_code = f.read()
    
    correct_solutions_file = os.path.join(task_path, 'correct_solutions.txt')
    if not os.path.exists(correct_solutions_file):
        print(f"  警告:correct_solutions.txt 文件不存在!")
        return None, None
    
    with open(correct_solutions_file, "r") as f:
        correct_complete_function_code = f.read()

    source_file_path_list = [os.path.dirname(task_path) + '/experiment-functional_results/RQ_train_predata_1-10_subject_1-100_1.json']
    if not source_file_path_list:
        print(f"  警告:未找到对应的实验结果文件!")
        return None, None
    
    failing_tests = []
    all_exceptions = []
    total_correct_output_count = 0
    total_failing_test_count = 0
    total_test_cases = 0
    total_test_cases_before_filter = 0
    total_test_cases_after_filter = 0
    total_test_cases_unfilter = 0
    total_fn_count = 0

    # 新增RQ1累计统计
    total_RQ1_TP = 0
    total_RQ1_FP = 0
    total_RQ1_FN = 0

    task_name = ""

    for source_file_path in source_file_path_list:
        if not os.path.exists(source_file_path):
            print(f"  警告:文件不存在 - {source_file_path}")
            continue
        
        test_cases = []
        inputs = extract_inputs([source_file_path], os.path.basename(task_path))
        outputs, task_name = extract_all_results([source_file_path], os.path.basename(task_path))

        for i in range(len(outputs)):
            for j in range(len(outputs[i])):
                test_cases.append([inputs[i], outputs[i][j]])
        
        if test_cases:
            print("第一个测试用例:", test_cases[0])
            print("最后一个测试用例:", test_cases[-1])
        
        discriminator_condition, generator_condition, generator_incorrect_output, prob_description, complete_function = get_condition_content(task_path)
        print(f"discriminator_condition, generator_condition:\n{discriminator_condition}, {generator_condition}")
        
        before_filter_count = len(test_cases)
        total_test_cases_before_filter += before_filter_count
        print(f"Before filter test_cases: {before_filter_count}")
        
        filtered_test_cases, unfiltered_test_cases = filter_test_case_by_condition(
            test_cases,
            discriminator_condition,
            generator_condition,
            generator_incorrect_output,
            prob_description,
            complete_function
        )
        
        after_filter_count = len(filtered_test_cases)
        total_test_cases_after_filter += after_filter_count
        total_test_cases_unfilter += len(unfiltered_test_cases)
        print(f"After filter test_cases: {after_filter_count}")
        
        if len(filtered_test_cases) != 0:
            batch_failing_tests, correct_count, failing_count, exceptions, rq1_tp, rq1_fp, rq1_fn = find_failing_test(
                correct_complete_function_code,
                complete_function_code,
                filtered_test_cases,
                task_name
            )
            
            failing_tests.extend(batch_failing_tests)
            total_correct_output_count += correct_count
            total_failing_test_count += failing_count
            total_test_cases += len(filtered_test_cases)
            all_exceptions.extend(exceptions)

            total_RQ1_TP += rq1_tp
            total_RQ1_FP += rq1_fp
            total_RQ1_FN += rq1_fn

        total_fn_count += get_fn_count(
            correct_complete_function_code,
            complete_function_code,
            unfiltered_test_cases,
            task_name
        )

    print(f"\n任务总结:")
    print(f"  failing_tests数量: {len(failing_tests)}")
    print(f"  过滤前测试用例数: {total_test_cases_before_filter}")
    print(f"  过滤后测试用例数: {total_test_cases_after_filter}")
    print(f"  过滤率: {total_test_cases_after_filter}/{total_test_cases_before_filter}")
    print(f"  实际运行测试用例数: {total_test_cases}")
    print(f"  正确输出与预期输出一致: {total_correct_output_count}")
    print(f"  触发failing test: {total_failing_test_count}")
    print(f"  FN数量: {total_fn_count}")
    print(f"  异常数量: {len(all_exceptions)}")
    print(f"  RQ1_TP: {total_RQ1_TP}")
    print(f"  RQ1_FP: {total_RQ1_FP}")
    print(f"  RQ1_FN: {total_RQ1_FN}\n")
    
    result_dict = {
        "task_name": task_name,
        "failing_tests": failing_tests,
        "statistics": {
            "test_cases_before_filter": total_test_cases_before_filter,
            "test_cases_after_filter": total_test_cases_after_filter,
            "test_cases_unfilter": total_test_cases_unfilter,
            "filter_rate": f"{total_test_cases_after_filter}/{total_test_cases_before_filter}",
            "filter_percentage": round(total_test_cases_after_filter / total_test_cases_before_filter * 100, 2) if total_test_cases_before_filter > 0 else 0,
            "total_test_cases": total_test_cases,
            "total_fn_count": total_fn_count,
            "correct_output_count": total_correct_output_count,
            "failing_test_count": total_failing_test_count,
            "correct_output_rate": f"{total_correct_output_count}/{total_test_cases}" if total_test_cases > 0 else "0/0",
            "failing_test_rate": f"{total_failing_test_count}/{total_test_cases}" if total_test_cases > 0 else "0/0",
            "correct_output_percentage": round(total_correct_output_count / total_test_cases * 100, 2) if total_test_cases > 0 else 0,
            "failing_test_percentage": round(total_failing_test_count / total_test_cases * 100, 2) if total_test_cases > 0 else 0,
            "RQ1": {
                "TP": total_RQ1_TP,
                "FP": total_RQ1_FP,
                "FN": total_RQ1_FN
            },
            "exceptions": {
                "count": len(all_exceptions),
                "details": all_exceptions
            }
        }
    }
    
    return task_name, result_dict


def main():
    tasks_list_file = './SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1/train_find_failing_test.json'
    if not os.path.exists(tasks_list_file):
        print(f"错误:任务列表文件不存在 - {tasks_list_file}")
        return
    
    with open(tasks_list_file, 'r') as f:
        tasks_list = json.load(f)

    """
    deactivate
    conda activate codeworldmodels
    python find_failing_test_by_condition.py
    """
    output_file = './SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1/find_condition_failing_test_Dual_adversarial_mcts.json'
    
    if os.path.exists(output_file):
        with open(output_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        print(f"从 {output_file} 读取到 {len(results)} 个已处理任务")
    else:
        results = {}
        print(f"输出文件不存在,将创建新文件: {output_file}")
    
    print(f"共有 {len(tasks_list)} 个任务需要处理\n")
    print("=" * 80)
    
    skipped_count = 0
    processed_count = 0
    print("tasks_list", tasks_list)

    for idx, task_path in enumerate(tasks_list, 1):
        task_name_check = os.path.basename(task_path)
        
        if task_name_check in results:
            print(f"[{idx}/{len(tasks_list)}] 跳过已处理任务: {task_path}")
            skipped_count += 1
            print("=" * 80)
            continue
        
        print(f"[{idx}/{len(tasks_list)}] 处理新任务: {task_path}")
        task_name, result_dict = process_single_task(task_path)
        
        if task_name and result_dict:
            results[task_name_check] = result_dict
            processed_count += 1
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"✓ 已保存任务 {task_name} 的结果到 {output_file}")
        
        print("=" * 80)
    
    print(f"\n处理完成!")
    print(f"结果已保存到: {output_file}")
    print(f"总任务数: {len(tasks_list)}")
    print(f"跳过任务数: {skipped_count}")
    print(f"新处理任务数: {processed_count}")
    print(f"累计完成任务数: {len(results)}")
    
    print(f"\n总体统计:")
    total_tasks = len(results)
    total_failing_tests = sum(len(r["failing_tests"]) for r in results.values())
    total_before_filter = sum(r["statistics"]["test_cases_before_filter"] for r in results.values())
    total_after_filter = sum(r["statistics"]["test_cases_after_filter"] for r in results.values())
    total_test_cases_all = sum(r["statistics"]["total_test_cases"] for r in results.values())
    total_correct_all = sum(r["statistics"]["correct_output_count"] for r in results.values())
    total_failing_all = sum(r["statistics"]["failing_test_count"] for r in results.values())
    total_exceptions = sum(r["statistics"]["exceptions"]["count"] for r in results.values() if "exceptions" in r["statistics"])

    total_rq1_tp = sum(r["statistics"]["RQ1"]["TP"] for r in results.values() if "RQ1" in r["statistics"])
    total_rq1_fp = sum(r["statistics"]["RQ1"]["FP"] for r in results.values() if "RQ1" in r["statistics"])
    total_rq1_fn = sum(r["statistics"]["RQ1"]["FN"] for r in results.values() if "RQ1" in r["statistics"])
    
    print(f"  处理任务数: {total_tasks}")
    print(f"  过滤前总测试用例数: {total_before_filter}")
    print(f"  过滤后总测试用例数: {total_after_filter}")
    print(f"  总体过滤率: {total_after_filter}/{total_before_filter} ({round(total_after_filter/total_before_filter*100, 2) if total_before_filter > 0 else 0}%)")
    print(f"  实际运行总测试用例数: {total_test_cases_all}")
    print(f"  总failing tests数: {total_failing_tests}")
    print(f"  总正确输出数: {total_correct_all}")
    print(f"  总failing test触发数: {total_failing_all}")
    print(f"  总异常数: {total_exceptions}")
    print(f"  总RQ1_TP: {total_rq1_tp}")
    print(f"  总RQ1_FP: {total_rq1_fp}")
    print(f"  总RQ1_FN: {total_rq1_fn}")
    print(f"  正确输出率: {total_correct_all}/{total_test_cases_all} ({round(total_correct_all/total_test_cases_all*100, 2) if total_test_cases_all > 0 else 0}%)")
    print(f"  Failing test触发率: {total_failing_all}/{total_test_cases_all} ({round(total_failing_all/total_test_cases_all*100, 2) if total_test_cases_all > 0 else 0}%)")


if __name__ == "__main__":
    main()