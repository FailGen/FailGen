"""
conda activate codeworldmodels
python calc_all_results_tokens.py experiment-functional.json SWE-bench-Live_token_analysis.xlsx
"""
import json
import sys
import pandas as pd
from openpyxl import load_workbook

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

    # ---------- 提取三个字段并分别计算 token ----------
    rows = []
    for obj in data:
        task_id = obj.get('task_id', '')
        # 确保所有字段为字符串
        all_results = obj.get('all_results', '')
        func_inco = obj.get('functional_incoherence_inputs', '')
        consis_io = obj.get('consistent_input_and_output', '')

        if not isinstance(all_results, str):
            all_results = str(all_results)
        if not isinstance(func_inco, str):
            func_inco = str(func_inco)
        if not isinstance(consis_io, str):
            consis_io = str(consis_io)

        rows.append({
            'task_id': task_id,
            'all_results_tokens': count_tokens(all_results),
            'functional_incoherence_inputs_tokens': count_tokens(func_inco),
            'consistent_input_and_output_tokens': count_tokens(consis_io)
        })

    # ---------- 写入 Excel ----------
    df = pd.DataFrame(rows)
    df.rename(columns={
        'task_id': 'Task',
        'all_results_tokens': 'all_results Token',
        'functional_incoherence_inputs_tokens': 'functional_incoherence_inputs Token',
        'consistent_input_and_output_tokens': 'consistent_input_and_output Token'
    }, inplace=True)
    df.to_excel(excel_path, index=False, engine='openpyxl')

    # ---------- 计算每个字段的统计值 ----------
    all_tokens = [r['all_results_tokens'] for r in rows]
    func_tokens = [r['functional_incoherence_inputs_tokens'] for r in rows]
    cons_tokens = [r['consistent_input_and_output_tokens'] for r in rows]

    stats = {
        'all_results': (max(all_tokens) if all_tokens else 0,
                        min(all_tokens) if all_tokens else 0,
                        sum(all_tokens)),
        'functional_incoherence_inputs': (max(func_tokens) if func_tokens else 0,
                                          min(func_tokens) if func_tokens else 0,
                                          sum(func_tokens)),
        'consistent_input_and_output': (max(cons_tokens) if cons_tokens else 0,
                                        min(cons_tokens) if cons_tokens else 0,
                                        sum(cons_tokens))
    }

    # ---------- 追加统计信息到 Excel ----------
    wb = load_workbook(excel_path)
    ws = wb.active
    ws.append([])
    ws.append(['统计信息', '', '', ''])
    for field, (mx, mn, sm) in stats.items():
        ws.append([f'{field} 最大值', mx, '', ''])
        ws.append([f'{field} 最小值', mn, '', ''])
        ws.append([f'{field} 总和', sm, '', ''])
        ws.append([])  # 空行分隔
    wb.save(excel_path)

    # ---------- 控制台输出 ----------
    print(f"成功导出 {len(rows)} 条记录到 {excel_path}")
    for field, (mx, mn, sm) in stats.items():
        print(f"{field} Token 统计：最大值 = {mx}, 最小值 = {mn}, 总和 = {sm}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python calc_all_results_tokens.py <输入json文件> <输出xlsx文件>")
        print("示例: python calc_all_results_tokens.py data.json output.xlsx")
        sys.exit(1)
    read_json_and_export(sys.argv[1], sys.argv[2])