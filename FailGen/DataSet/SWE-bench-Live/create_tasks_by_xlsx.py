import os
import sys
import shutil
import pandas as pd
"""
根据xlsx文件创建当前目录下的task目录
conda activate codeworldmodels
python create_tasks_by_xlsx.py
"""
def main(xlsx_path):
    # 检查文件是否存在
    if not os.path.isfile(xlsx_path):
        print(f"错误：文件 '{xlsx_path}' 不存在。")
        return

    # 读取 Excel 文件
    try:
        df = pd.read_excel(xlsx_path, engine='openpyxl')
    except Exception as e:
        print(f"读取 Excel 文件失败：{e}")
        return

    # 确认必需的列是否存在
    required_cols = ['task_id', 'description', 'canonical_solution', 'buggy_solution']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"错误：Excel 中缺少必需的列：{missing_cols}")
        print(f"当前列名：{list(df.columns)}")
        return

    # 遍历每一行
    for idx, row in df.iterrows():
        task_id = str(row['task_id']).strip()
        if not task_id:
            print(f"警告：第 {idx+2} 行 task_id 为空，跳过")
            continue

        description = row['description'] if pd.notna(row['description']) else ''
        canonical_solution = row['canonical_solution'] if pd.notna(row['canonical_solution']) else ''
        buggy_solution = row['buggy_solution'] if pd.notna(row['buggy_solution']) else ''
        # 目标文件夹路径
        folder_path = os.path.join(os.getcwd(), task_id)

        # 如果文件夹已存在，先删除（覆盖）
        if os.path.exists(folder_path):
            print(f"文件夹 '{task_id}' 已存在，正在覆盖...")
            shutil.rmtree(folder_path)

        # 创建新文件夹
        os.makedirs(folder_path)
        print(f"已创建文件夹：{folder_path}")

        # 写入 question.txt
        with open(os.path.join(folder_path, 'question.txt'), 'w', encoding='utf-8') as f:
            f.write(str(description))

        # 写入 correct_solutions.txt
        with open(os.path.join(folder_path, 'correct_solutions.txt'), 'w', encoding='utf-8') as f:
            f.write(str(canonical_solution))

        # 写入 buggy_solutions.txt
        with open(os.path.join(folder_path, 'buggy_solutions.txt'), 'w', encoding='utf-8') as f:
            f.write(str(buggy_solution))

    print(f"处理完成，共处理 {len(df)} 行数据。")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        # 若未提供命令行参数，默认使用当前目录下的 data.xlsx
        file_path = "SWE-Bench-Live_Subject_1_100_with_all_information.xlsx"
        print(f"未指定文件，使用默认文件：{file_path}")

    main(file_path)