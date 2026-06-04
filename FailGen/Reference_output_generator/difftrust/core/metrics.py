import random
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from typing import Callable
from difftrust.core.function import Function
from difftrust.generic import generic_equal
import io
import json
import re
import sys
import os
import threading

def functional_incoherence(origin_candidate_list, funcs: list[Callable], input_generator: Callable, input_list: list, samples: int, timeout_per_call=10):
    """计算函数级不一致性，逐个样本处理"""
    print(f"\n=== 开始计算 functional_incoherence ===")
    print(f"函数数量: {len(funcs)}, 样本数: {samples}, 单次超时: {timeout_per_call}秒")
    
    start_time = time.time()
    
    executor = ThreadPoolExecutor(max_workers=10)
    
    try:
        # 生成输入
        print("1. 生成输入数据...")
        # input_list是提前设置的测试用例，剩下的由mutation转换
        futures = [executor.submit(input_generator) for _ in range(samples - len(input_list))]
        inputs = input_list + [future.result() for future in futures]
        print(f"   成功生成 {len(inputs)}/{samples} 个输入")
        
        if not inputs:
            print("   没有有效输入，返回 0.0")
            return 0.0
        
        # 初始化等价关系矩阵
        print("2. 初始化等价关系矩阵...")
        eq = [[True for _ in range(len(funcs))] for _ in range(len(funcs))]
        consistent_output = []
        all_results = []
        
        # 逐个样本处理
        print("3. 逐个执行和收集结果...")
        for sample_idx, args in enumerate(inputs):
            # 提交当前样本的所有函数
            futures_group = [executor.submit(get_program_output, func, args, origin_candidate_list[0].name) for func in origin_candidate_list]
            print(f"   处理样本 [{sample_idx+1}/{len(inputs)}] 中")
            # 立即收集结果
            results = []
            timeout_count = 0
            error_count = 0
            
            for future in futures_group:
                try:
                    result = future.result(timeout=timeout_per_call)
                    result = convert_to_json_serializable(result)
                    if isinstance(result, Exception):
                        results.append(str(result))
                    else:
                        results.append(result)
                except FuturesTimeoutError:
                    results.append('运行时超时')
                    timeout_count += 1
                except Exception as e:
                    print(f"[ERROR] Future {future} raised {type(e).__name__}: {e}")
                    results.append(f'{str(e)}')
                    error_count += 1
            
            all_results.append(results)
            
            # 更新等价关系
            comparisons = 0
            differences = 0
            
            for i in range(len(funcs)):
                if results[i] is None:
                    continue
                for j in range(i+1, len(funcs)):
                    if results[j] is None:
                        continue
                    comparisons += 1
                    if not generic_equal(results[i], results[j]):
                        eq[i][j] = False
                        eq[j][i] = False
                        differences += 1
            
            # 获取第一个非 None 的结果
            first_valid = next((r for r in results if r is not None), None)

            if differences == 0 and first_valid is not None:
                consistent_output.append((args, first_valid))
            
            # 每1000个样本打印一次进度
            if (sample_idx + 1) % 1000 == 0:
                print(f"   已处理 {sample_idx+1}/{len(inputs)} 个样本 "
                      f"(比较: {comparisons}, 差异: {differences})")
        
        print(f"   所有样本处理完成")
        
        # 分组
        print("4. 分析等价类...")
        visited = [False] * len(funcs)
        groups = []

        for i in range(len(funcs)):
            if not visited[i]:
                group = [i]
                visited[i] = True
                for j in range(i + 1, len(funcs)):
                    if eq[i][j] and not visited[j]:
                        if all(eq[k][j] for k in group):
                            group.append(j)
                            visited[j] = True
                groups.append(group)
        
        print(f"   发现 {len(groups)} 个等价类:")
        for idx, group in enumerate(groups):
            print(f"   - 等价类 {idx+1}: {len(group)} 个函数 (索引: {group})")

        # 计算不一致性
        print("5. 计算不一致性指标...")
        func_dis = 0
        for group in groups:
            p = float(len(group)) / len(funcs)
            contribution = p * (1 - p)
            func_dis += contribution
            print(f"   等价类大小 {len(group)}: p={p:.4f}, 贡献={contribution:.4f}")
        
        total_time = time.time() - start_time
        
        print(f"\n=== 计算完成 ===")
        print(f"有效样本: {len(inputs)}/{samples}")
        print(f"等价类数: {len(groups)}")
        print(f"不一致性: {func_dis:.4f}")
        print(f"总耗时: {total_time:.2f}秒")
        print(f"一致输出: {len(consistent_output)} 个")
        return func_dis, consistent_output, all_results, inputs
        
    finally:
        print("关闭线程池...")
        executor.shutdown(wait=False, cancel_futures=True)
        print("线程池已关闭")

def functional_error(origin_candidate_list, funcs: list[Callable], ground_truth: str, input_list: list, samples: int, timeout_per_call=10):
    """计算函数级错误率，逐个样本处理"""
    print(f"\n=== 开始计算 functional_error ===")
    print(f"函数数量: {len(funcs)}, 样本数: {samples}, 单次超时: {timeout_per_call}秒")
    
    start_time = time.time()
    
    executor = ThreadPoolExecutor(max_workers=10)
    
    try:
        # 生成输入
        print("1. 生成输入数据...")
        inputs = input_list
        print(f"   成功生成 {len(inputs)}/{samples} 个输入")
        
        if not inputs:
            print("   没有有效输入，返回 0.0")
            return 0.0

        # 初始化等价标记
        print("2. 初始化等价标记数组...")
        eq = [True for _ in range(len(funcs))]
        print(f"   跟踪 {len(funcs)} 个函数与 ground_truth 的等价性")
        
        # 逐个样本处理
        print("3. 逐个执行和比较...")
        processed_samples = 0
        gt_timeout_count = 0
        
        for sample_idx, args in enumerate(inputs):
            # # 提交当前样本的所有任务（ground_truth + funcs）
            futures_group = [executor.submit(get_program_output, ground_truth, args, origin_candidate_list[0].name)] + \
                        [executor.submit(get_program_output, func, args, origin_candidate_list[0].name) for func in origin_candidate_list]

            print(f"   处理样本 [{sample_idx+1}/{len(inputs)}] 中")
            # 获取 ground_truth 结果
            try:
                base_result = futures_group[0].result(timeout=timeout_per_call)
            except FuturesTimeoutError:
                gt_timeout_count += 1
                if (sample_idx + 1) % 1000 == 0 or sample_idx < 1000:
                    print(f"   样本 [{sample_idx+1}/{len(inputs)}] ground_truth 超时，跳过")
                continue
            except Exception as e:
                if (sample_idx + 1) % 1000 == 0 or sample_idx < 1000:
                    print(f"   样本 [{sample_idx+1}/{len(inputs)}] ground_truth 异常: {type(e).__name__}")
                continue
            
            # 比较每个函数的结果
            error_count = 0
            timeout_count = 0
            exception_count = 0
            
            for i in range(len(funcs)):
                try:
                    result = futures_group[i+1].result(timeout=timeout_per_call)
                    if not generic_equal(base_result, result):
                        eq[i] = False
                        error_count += 1
                except FuturesTimeoutError:
                    eq[i] = False
                    timeout_count += 1
                except Exception:
                    eq[i] = False
                    exception_count += 1
            
            processed_samples += 1
            
            # 每100个样本或前10个样本打印进度
            if (sample_idx + 1) % 1000 == 0 or sample_idx < 1000:
                print(f"   样本 [{sample_idx+1}/{len(inputs)}] 完成: "
                      f"{error_count} 错误, {timeout_count} 超时, {exception_count} 异常")
        
        print(f"   所有样本处理完成")
        
        # 统计最终结果
        print("4. 统计最终结果...")
        error_funcs = sum(1 if not equal else 0 for equal in eq)
        correct_funcs = len(funcs) - error_funcs
        
        print(f"   正确函数: {correct_funcs}/{len(funcs)}")
        print(f"   错误函数: {error_funcs}/{len(funcs)}")
        for i, is_correct in enumerate(eq):
            status = "✓ 正确" if is_correct else "✗ 错误"
            print(f"   - 函数 {i}: {status}")
        
        result = float(error_funcs) / len(funcs)
        total_time = time.time() - start_time
        
        print(f"\n=== 计算完成 ===")
        print(f"处理样本: {processed_samples}/{len(inputs)}")
        print(f"ground_truth超时: {gt_timeout_count}")
        print(f"错误函数数: {error_funcs}/{len(funcs)}")
        print(f"错误率: {result:.4f}")
        print(f"总耗时: {total_time:.2f}秒")
        
        return result
        
    finally:
        print("关闭线程池...")
        executor.shutdown(wait=False, cancel_futures=True)
        print("线程池已关闭")

def _safe_call(func, *args):
    try:
        return func(*args)
    except Exception as error:
        return f'{str(error)}'

def convert_to_json_serializable(obj):
    if isinstance(obj, set):
        return list(obj)
    elif isinstance(obj, dict):
        return {key: convert_to_json_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [convert_to_json_serializable(item) for item in obj]
    else:
        return obj

def get_program_output(function, test_input, function_name = ""):
    # 判断代码是否为控制台交互式
    if isinstance(function, str):
        if "input(" in function or "print(" in function or "sys.stdin" in function:
            # 将输入转换为字符串（假设 test_input[0] 可被 str() 转换）
            stdin_data = str(test_input[0]) if test_input else ""
            return run_python_code_with_input(function, stdin_data)
        else:
            return create_code_namesapce(function, test_input, function_name)
    else:# Funtion对象
        if "input(" in function.code or "print(" in function.code or "sys.stdin" in function.code:
            # 将输入转换为字符串（假设 test_input[0] 可被 str() 转换）
            stdin_data = str(test_input[0]) if test_input else ""
            return run_python_code_with_input(function.code, stdin_data)
        else:
            return create_code_namesapce(function.code, test_input, function.name)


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
        
# pointwise_incoherence和 pointwise_error用于探索实验，正式实验用不到
def pointwise_incoherence(funcs: list[Callable], input_generator: Callable, samples: int, timeout_per_call=10):
    """计算点wise不一致性，添加超时限制和详细日志"""
    print(f"\n=== 开始计算 pointwise_incoherence ===")
    print(f"函数数量: {len(funcs)}, 样本数: {samples}, 单次超时: {timeout_per_call}秒")
    
    start_time = time.time()
    
    # 关键修改：使用 wait=False，不等待未完成的线程
    executor = ThreadPoolExecutor(max_workers=10)
    
    try:
        # 生成输入
        print("1. 生成输入数据...")
        futures = [executor.submit(input_generator) for _ in range(samples)]
        inputs = []
        for i, future in enumerate(futures):
            try:
                result = future.result(timeout=10)
                inputs.append(result)
            except (FuturesTimeoutError, Exception) as e:
                print(f"   输入 {i} 生成失败: {type(e).__name__}")
                continue
        
        print(f"   成功生成 {len(inputs)}/{samples} 个输入")
        
        if not inputs:
            print("   没有有效输入，返回 0.0")
            return 0.0

        # 执行函数对比
        print("2. 提交函数执行任务...")
        futures_list = [
            [executor.submit(_safe_call, func, *args) for func in random.sample(funcs, 2)]
            for args in inputs
        ]
        print(f"   已提交 {len(futures_list)} 组比较任务")

        print("3. 收集结果...")
        dis = 0
        valid_samples = 0
        
        for i, future_pair in enumerate(futures_list):
            pair_start = time.time()
            try:
                result1 = future_pair[0].result(timeout=timeout_per_call)
                result2 = future_pair[1].result(timeout=timeout_per_call)
                
                if not generic_equal(result1, result2):
                    dis += 1
                    print(f"   [{i+1}/{len(futures_list)}] 不一致 (耗时: {time.time()-pair_start:.2f}秒)")
                else:
                    print(f"   [{i+1}/{len(futures_list)}] 一致 (耗时: {time.time()-pair_start:.2f}秒)")
                
                valid_samples += 1
                
            except FuturesTimeoutError:
                print(f"   [{i+1}/{len(futures_list)}] 超时 (>{timeout_per_call}秒)")
                continue
            except Exception as e:
                print(f"   [{i+1}/{len(futures_list)}] 异常: {type(e).__name__}: {e}")
                continue
        
        result = float(dis) / valid_samples if valid_samples > 0 else 0.0
        total_time = time.time() - start_time
        
        print(f"\n=== 计算完成 ===")
        print(f"有效样本: {valid_samples}/{len(inputs)}")
        print(f"不一致数: {dis}")
        print(f"不一致率: {result:.4f}")
        print(f"总耗时: {total_time:.2f}秒")
        print("准备返回结果...")
        
        return result, []
        
    finally:
        # 关键：立即关闭，不等待未完成的任务
        print("关闭线程池（不等待未完成任务）...")
        executor.shutdown(wait=False, cancel_futures=True)
        print("线程池已关闭")


def pointwise_error(funcs: list[Callable], ground_truth: Callable, input_generator: Callable, samples: int, timeout_per_call=10):
    """计算点wise错误率，添加超时限制和详细日志"""
    print(f"\n=== 开始计算 pointwise_error ===")
    print(f"函数数量: {len(funcs)}, 样本数: {samples}, 单次超时: {timeout_per_call}秒")
    
    start_time = time.time()
    
    executor = ThreadPoolExecutor(max_workers=10)
    
    try:
        # 生成输入
        print("1. 生成输入数据...")
        futures = [executor.submit(input_generator) for _ in range(samples)]
        inputs = []
        for i, future in enumerate(futures):
            try:
                result = future.result(timeout=10)
                inputs.append(result)
            except (FuturesTimeoutError, Exception) as e:
                print(f"   输入 {i} 生成失败: {type(e).__name__}")
                continue
        
        print(f"   成功生成 {len(inputs)}/{samples} 个输入")
        
        if not inputs:
            print("   没有有效输入，返回 0.0")
            return 0.0

        # 执行函数对比
        print("2. 提交函数执行任务...")
        futures_list = [
            [
                executor.submit(_safe_call, random.choice(funcs), *args),
                executor.submit(_safe_call, ground_truth, *args)
            ] for args in inputs
        ]
        print(f"   已提交 {len(futures_list)} 组比较任务")

        print("3. 收集结果...")
        err = 0
        valid_samples = 0
        
        for i, future_pair in enumerate(futures_list):
            pair_start = time.time()
            try:
                result1 = future_pair[0].result(timeout=timeout_per_call)
                result2 = future_pair[1].result(timeout=timeout_per_call)
                
                if not generic_equal(result1, result2):
                    err += 1
                    print(f"   [{i+1}/{len(futures_list)}] 错误 (耗时: {time.time()-pair_start:.2f}秒)")
                else:
                    print(f"   [{i+1}/{len(futures_list)}] 正确 (耗时: {time.time()-pair_start:.2f}秒)")
                
                valid_samples += 1
                
            except FuturesTimeoutError:
                print(f"   [{i+1}/{len(futures_list)}] 超时 (>{timeout_per_call}秒)")
                continue
            except Exception as e:
                print(f"   [{i+1}/{len(futures_list)}] 异常: {type(e).__name__}: {e}")
                continue
        
        result = float(err) / valid_samples if valid_samples > 0 else 0.0
        total_time = time.time() - start_time
        
        print(f"\n=== 计算完成 ===")
        print(f"有效样本: {valid_samples}/{len(inputs)}")
        print(f"错误数: {err}")
        print(f"错误率: {result:.4f}")
        print(f"总耗时: {total_time:.2f}秒")
        print("准备返回结果...")
        
        return result
        
    finally:
        print("关闭线程池（不等待未完成任务）...")
        executor.shutdown(wait=False, cancel_futures=True)
        print("线程池已关闭")