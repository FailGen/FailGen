import ast
import json
import openpyxl
"""
conda activate difftrust_py310
python check_correct_code_and_test_case.py
"""
# ================== 以下是原代码（修复了一处笔误） ==================
import tempfile
import subprocess
import sys
import os
import threading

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
        return f'{str(e)}'          # 修复了原代码多余的 's'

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

# ================== 补全部分 ==================
def main():
    # 读取 xlsx 文件
    wb = openpyxl.load_workbook('./SWE-Bench-Live_Subject_1_100_for_experiment.xlsx')
    ws = wb.active
    # 读取标题行（假设第1行是标题）
    headers = [cell.value for cell in ws[1]]
    # 获取列索引
    col_task_id = headers.index('task_id')
    col_name = headers.index('name')
    # col_description = headers.index('description')   # 本任务未使用
    # col_signature = headers.index('signature')       # 本任务未使用
    col_canonical_solution = headers.index('canonical_solution')
    col_test_cases = headers.index('test_cases')

    result_list = []

    # 从第2行开始遍历
    for row in ws.iter_rows(min_row=2, values_only=True):
        task_id = row[col_task_id]
        name = row[col_name]
        canonical_solution = row[col_canonical_solution]
        test_cases_str = row[col_test_cases]

        # 将 test_cases 字符串转换为列表
        try:
            test_cases = ast.literal_eval(test_cases_str)
        except Exception as e:
            print(f"task_id {task_id}: test_cases 解析失败 - {e}")
            continue

        correct_output = []
        # 遍历所有测试用例，取其输入部分
        for case in test_cases:
            # 调用原函数获取输出
            output = get_program_output(canonical_solution, case, name)
            correct_output.append(output)

        # 保存该任务的信息
        result_list.append({
            "task_id": task_id,
            "name": name,
            "test_cases": test_cases,
            "correct_output": correct_output
        })

    # 写入 JSON 文件
    with open('SWE-Bench-Live_Subject_1_100_for_experiment_correct_output.json', 'w', encoding='utf-8') as f:
        json.dump(result_list, f, indent=2, ensure_ascii=False)

    print(f"处理完成，共生成 {len(result_list)} 条记录。")


if __name__ == '__main__':
    main()