import json
import os
import pandas as pd
from pathlib import Path

"""
conda activate codeworldmodels
python RQ2_calculate_precision.py
RQ2：Consistent-only、Majority、Minority
"""

def load_json_files(directory):
    """读取目录下所有JSON文件，返回字典 {文件名: 数据列表}"""
    data_dict = {}
    for file_path in Path(directory).glob("*.json"):
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                data_dict[file_path.stem] = data
            else:
                print(f"警告: {file_path} 不是列表格式，跳过")
    return data_dict

def build_summary_dataframe(data_dict, tp_key, fp_key, fn_key, p_key, n_key):
    """
    汇总所有文件的 TP、FP、FN、P_count、N_count，返回包含七列的 DataFrame：
    task_id, name, TP, FP, FN, P_count, N_count。
    按 task_id 排序，追加总计行与精确率行。
    """
    task_data = {}  # key: task_id, value: 包含各统计量的字典
    for data_list in data_dict.values():
        for item in data_list:
            tid = item.get('task_id')
            if not tid:
                continue
            name = item.get('name', '')
            tp = float(item.get(tp_key, 0) or 0)
            fp = float(item.get(fp_key, 0) or 0)
            fn = float(item.get(fn_key, 0) or 0)
            p_count = float(item.get(p_key, 0) or 0)
            n_count = float(item.get(n_key, 0) or 0)

            if tid not in task_data:
                task_data[tid] = {
                    'name': name,
                    'TP': 0, 'FP': 0, 'FN': 0,
                    'P_count': 0, 'N_count': 0
                }
            task_data[tid]['TP'] += tp
            task_data[tid]['FP'] += fp
            task_data[tid]['FN'] += fn
            task_data[tid]['P_count'] += p_count
            task_data[tid]['N_count'] += n_count

    # 按 task_id 数字排序
    sorted_ids = sorted(task_data.keys(), key=lambda x: int(x.split('_')[1]))

    # 构建 DataFrame
    df = pd.DataFrame({
        'task_id': sorted_ids,
        'name': [task_data[tid]['name'] for tid in sorted_ids],
        'TP': [task_data[tid]['TP'] for tid in sorted_ids],
        'FP': [task_data[tid]['FP'] for tid in sorted_ids],
        'FN': [task_data[tid]['FN'] for tid in sorted_ids],
        'P_count': [task_data[tid]['P_count'] for tid in sorted_ids],
        'N_count': [task_data[tid]['N_count'] for tid in sorted_ids]
    })

    # 总计行
    total_tp = df['TP'].sum()
    total_fp = df['FP'].sum()
    total_fn = df['FN'].sum()
    total_p = df['P_count'].sum()
    total_n = df['N_count'].sum()
    total_row = pd.DataFrame(
        [['Total', '', total_tp, total_fp, total_fn, total_p, total_n]],
        columns=['task_id', 'name', 'TP', 'FP', 'FN', 'P_count', 'N_count']
    )
    df = pd.concat([df, total_row], ignore_index=True)

    # 精确率行（仅计算总体的 Precision = TP / (TP + FP)）
    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    precision_row = pd.DataFrame(
        [['Precision', '', precision, '', '', '', '']],
        columns=['task_id', 'name', 'TP', 'FP', 'FN', 'P_count', 'N_count']
    )
    df = pd.concat([df, precision_row], ignore_index=True)

    return df

def main():
    json_dir = "./RQ2_analyze_output_by_three_strategy"
    output_dir = "./RQ2_analyze_output_by_three_strategy"
    os.makedirs(output_dir, exist_ok=True)

    data_dict = load_json_files(json_dir)
    if not data_dict:
        print("未找到任何 JSON 文件，请检查路径。")
        return

    print(f"找到 {len(data_dict)} 个 JSON 文件")

    # 生成 minor 策略汇总表
    df_minor = build_summary_dataframe(
        data_dict,
        'TP_minor', 'FP_minor', 'FN_minor',
        'P_count_minor', 'N_count_minor'
    )
    df_minor.to_excel(os.path.join(output_dir, "RQ2_minor.xlsx"), index=False)
    print("已生成 RQ2_minor.xlsx（含 task_id, name, TP, FP, FN, P_count, N_count）")

    # 生成 major 策略汇总表
    df_major = build_summary_dataframe(
        data_dict,
        'TP_major', 'FP_major', 'FN_major',
        'P_count_major', 'N_count_major'
    )
    df_major.to_excel(os.path.join(output_dir, "RQ2_major.xlsx"), index=False)
    print("已生成 RQ2_major.xlsx（含 task_id, name, TP, FP, FN, P_count, N_count）")

    # 生成 consistent 策略汇总表
    df_consistent = build_summary_dataframe(
        data_dict,
        'TP_consistent', 'FP_consistent', 'FN_consistent',
        'P_count_consistent', 'N_count_consistent'
    )
    df_consistent.to_excel(os.path.join(output_dir, "RQ2_consistent.xlsx"), index=False)
    print("已生成 RQ2_consistent.xlsx（含 task_id, name, TP, FP, FN, P_count, N_count）")

if __name__ == "__main__":
    main()