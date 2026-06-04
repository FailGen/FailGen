import os
import re
import sys
import pandas as pd
from openpyxl import load_workbook

"""
conda activate codeworldmodels
python extract_tree_values.py
"""

def extract_first_number_from_line(line: str):
    """
    从类似 "0. (16,0.53)" 的行中提取括号内第一个数字（16），返回 int 或 float，
    如果解析失败返回 None。
    """
    match = re.search(r'\(([^,]+),', line)
    if match:
        num_str = match.group(1).strip()
        try:
            # 尝试转换为整数或浮点数
            if '.' in num_str:
                return float(num_str)
            else:
                return int(num_str)
        except ValueError:
            return None
    return None

def collect_values(base_dir="."):
    results = []
    for i in range(0, 100):  # 0 到 99
        folder_name = f"{i}"
        folder_path = os.path.join(base_dir, folder_name)

        # 文件夹不存在则 value = 0
        if not os.path.isdir(folder_path):
            print(f"[跳过] 文件夹不存在: {folder_name}，值计为 0")
            results.append({"task": folder_name, "value": 0})
            continue

        file_path = os.path.join(folder_path, "discriminator_solution_tree.txt")
        value = 0

        if os.path.isfile(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                first_line = f.readline().strip()
                if first_line:
                    extracted = extract_first_number_from_line(first_line)
                    if extracted is not None:
                        value = extracted
                        print(f"{folder_name} → 值: {value}")
                    else:
                        print(f"[警告] 无法从第一行提取数字: {file_path}，值计为 0")
                else:
                    print(f"[警告] 文件为空: {file_path}，值计为 0")
        else:
            print(f"[警告] 文件缺失: {file_path}，值计为 0")

        results.append({"task": folder_name, "value": value})

    return results

def export_to_excel(results, excel_path):
    df = pd.DataFrame(results)
    df_out = df[["task", "value"]]
    df_out.rename(columns={"task": "Task", "value": "提取值"}, inplace=True)
    df_out.to_excel(excel_path, index=False, engine="openpyxl")

    # 计算统计值
    vals = [r["value"] for r in results]
    max_val = max(vals) if vals else 0
    min_val = min(vals) if vals else 0
    sum_val = sum(vals)

    # 追加统计信息
    wb = load_workbook(excel_path)
    ws = wb.active
    ws.append([])
    ws.append(["统计信息", ""])
    ws.append(["最大值", max_val])
    ws.append(["最小值", min_val])
    ws.append(["总和", sum_val])
    wb.save(excel_path)

    print(f"\n数值统计：最大值 = {max_val}, 最小值 = {min_val}, 总和 = {sum_val}")
    print(f"结果已导出至: {excel_path}")

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data = collect_values(script_dir)
    if not data:
        print("未找到任何文件夹，请检查目录结构。")
        sys.exit(1)
    export_to_excel(data, os.path.join(script_dir, "SWE-bench-Live_With_ground_truth_passing_tests_mcts_dis_condition_tree_values.xlsx"))