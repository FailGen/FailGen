"""
conda activate codeworldmodels
python extract_to_excel.py experiment-functional.json SWE-bench-Live_TotalTime.xlsx
"""
import json
import sys
import re
import pandas as pd
from openpyxl import load_workbook

def parse_total_time(time_str):
    """将 TotalTime 字符串（如 '2h 30m'）转换为分钟数（浮点数）"""
    if not isinstance(time_str, str):
        time_str = str(time_str)

    hours = 0
    minutes = 0
    # 匹配小时部分：数字+h（允许小数和空格）
    h_match = re.search(r'(\d+\.?\d*)\s*h', time_str, re.IGNORECASE)
    if h_match:
        hours = float(h_match.group(1))
    # 匹配分钟部分：数字+m
    m_match = re.search(r'(\d+\.?\d*)\s*m', time_str, re.IGNORECASE)
    if m_match:
        minutes = float(m_match.group(1))

    total_minutes = hours * 60 + minutes

    # 如果没有匹配到任何单位，尝试将整个字符串作为数字（默认分钟）
    if not h_match and not m_match:
        try:
            total_minutes = float(time_str)
        except ValueError:
            total_minutes = 0.0
    return total_minutes

def read_json_and_export(json_path, excel_path):
    # ---------- 读取 JSON ----------
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"错误：文件 {json_path} 不存在")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"错误：{json_path} 不是有效的 JSON 文件")
        sys.exit(1)

    if isinstance(data, dict):
        data = [data]

    # ---------- 提取任务数据 ----------
    rows = []
    for obj in data:
        task_id = obj.get('task_id', '')
        total_time = obj.get('TotalTime', '')
        rows.append({'task_id': task_id, 'TotalTime': total_time})

    # ---------- 写入 Excel 数据部分 ----------
    df = pd.DataFrame(rows, columns=['task_id', 'TotalTime'])
    df.to_excel(excel_path, index=False, engine='openpyxl')

    # ---------- 计算统计值 ----------
    minutes_list = [parse_total_time(r['TotalTime']) for r in rows]
    max_minutes = max(minutes_list) if minutes_list else 0
    min_minutes = min(minutes_list) if minutes_list else 0
    sum_minutes = sum(minutes_list)

    # ---------- 追加统计信息到 Excel ----------
    wb = load_workbook(excel_path)
    ws = wb.active
    ws.append([])   # 空行
    ws.append(['统计信息', ''])
    ws.append(['TotalTime 最大值（分钟）', round(max_minutes, 2)])
    ws.append(['TotalTime 最小值（分钟）', round(min_minutes, 2)])
    ws.append(['TotalTime 总和（分钟）', round(sum_minutes, 2)])
    wb.save(excel_path)

    # ---------- 控制台输出 ----------
    print(f"成功导出 {len(rows)} 条记录到 {excel_path}")
    print(f"TotalTime 统计（分钟）：最大值 = {max_minutes:.2f}, 最小值 = {min_minutes:.2f}, 总和 = {sum_minutes:.2f}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python extract_to_excel.py <输入json文件> <输出xlsx文件>")
        print("示例: python extract_to_excel.py data.json result.xlsx")
        sys.exit(1)
    read_json_and_export(sys.argv[1], sys.argv[2])