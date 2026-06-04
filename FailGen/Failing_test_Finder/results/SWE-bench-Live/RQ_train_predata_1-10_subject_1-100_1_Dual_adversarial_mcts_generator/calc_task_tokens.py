import os
import sys
import pandas as pd
from openpyxl import load_workbook

"""
conda activate codeworldmodels
python calc_task_tokens.py
"""

# ---------- token 换算 ----------
def count_tokens(text: str) -> int:
    """
    精确 token 计数（使用 tiktoken）或回退到估算。
    """
    try:
        import tiktoken
        enc = tiktoken.get_encoding("cl100k_base")  # GPT-3.5/4 使用的编码
        return len(enc.encode(text))
    except ImportError:
        # 估算：1 token ≈ 4 字符（英文）；中文下偏差较大
        return len(text) // 4

# ---------- 遍历文件夹 ----------
def collect_task_tokens(base_dir="."):
    results = []
    for i in range(0, 100):  # 0 到 99
        folder_name = f"{i}"
        folder_path = os.path.join(base_dir, folder_name)

        # 文件夹不存在：token 计为 0，仍然记录
        if not os.path.isdir(folder_path):
            print(f"[跳过] 文件夹不存在: {folder_name}，Token 计为 0")
            results.append({
                "task": folder_name,
                "total_chars": 0,
                "token_count": 0
            })
            continue

        file_path = os.path.join(folder_path, "generator_best_condition.py")
        total_chars = 0
        total_tokens = 0

        if os.path.isfile(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
            total_chars = len(text)
            total_tokens = count_tokens(text)
            print(f"{folder_name} → 字符: {total_chars}, Token: {total_tokens}")
        else:
            print(f"[警告] 文件缺失: {file_path}，Token 计为 0")

        results.append({
            "task": folder_name,
            "total_chars": total_chars,
            "token_count": total_tokens
        })

    return results

def export_to_excel(results, excel_path):
    # 写入数据
    df = pd.DataFrame(results)
    df_out = df[["task", "token_count"]]
    df_out.rename(columns={"task": "Task", "token_count": "Token 耗费"}, inplace=True)
    df_out.to_excel(excel_path, index=False, engine="openpyxl")

    # 计算统计值
    token_vals = [r["token_count"] for r in results]
    max_token = max(token_vals) if token_vals else 0
    min_token = min(token_vals) if token_vals else 0
    sum_token = sum(token_vals)

    # 追加统计信息
    wb = load_workbook(excel_path)
    ws = wb.active
    ws.append([])
    ws.append(["统计信息", ""])
    ws.append(["Token 耗费 最大值", max_token])
    ws.append(["Token 耗费 最小值", min_token])
    ws.append(["Token 耗费 总和", sum_token])
    wb.save(excel_path)

    print(f"\nToken 耗费统计：最大值 = {max_token}, 最小值 = {min_token}, 总和 = {sum_token}")
    print(f"结果已导出至: {excel_path}")

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data = collect_task_tokens(script_dir)
    if not data:
        print("未找到任何文件夹，请检查目录结构。")
        sys.exit(1)
    export_to_excel(data, os.path.join(script_dir, "SWE-bench-Live_Dual_adversarial_mcts_gen_condition_tokens.xlsx"))