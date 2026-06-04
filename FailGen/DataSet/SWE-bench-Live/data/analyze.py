import pandas as pd
from datetime import datetime
import os

def process_csv_to_excel(input_csv, output_excel=None, encoding='utf-8'):
    # 若未指定输出路径，自动生成
    if output_excel is None:
        base = os.path.splitext(input_csv)[0]
        output_excel = base + '.xlsx'

    # ---------- 定义验证函数 ----------
    def validate_repo(repo):
        if pd.isna(repo):
            return False
        repo_str = str(repo).strip()
        if repo_str == '':
            return False
        if '/' not in repo_str:
            return False
        lower_repo = repo_str.lower()
        if 'http' in lower_repo or 'https' in lower_repo:
            return False
        return True

    def validate_pull_number(pull):
        try:
            if pd.isna(pull):
                return False
            num = float(pull)
            if not num.is_integer():
                return False
            num = int(num)
            return 0 < num < 9999999999
        except (ValueError, TypeError):
            return False

    def validate_created_at(date_str):
        if pd.isna(date_str):
            return False
        date_str = str(date_str).strip()
        # 定义多种可能的格式
        formats = [
            '%Y/%m/%d %H:%M:%S',
            '%Y-%m-%d %H:%M:%S',
            '%m/%d/%Y %H:%M:%S',      # 美国格式
            '%Y/%m/%d %H:%M',
            '%Y-%m-%d %H:%M',
            '%Y%m%d %H:%M:%S',
        ]
        for fmt in formats:
            try:
                datetime.strptime(date_str, fmt)
                return True
            except ValueError:
                continue
        # 调试：打印无法解析的样本（可取消注释）
        # print(f"无法解析的日期: {date_str}")
        return False

    # ---------- 读取 CSV ----------
    try:
        df = pd.read_csv(input_csv, encoding=encoding)
    except FileNotFoundError:
        raise FileNotFoundError(f"文件不存在：{input_csv}")
    except Exception as e:
        raise Exception(f"读取 CSV 文件失败：{e}")

    # 检查必需列
    required_cols = ['repo', 'pull_number', 'created_at']
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"CSV 文件中缺少以下列：{missing}")

    # ---------- 应用验证 ----------
    df['repo_valid'] = df['repo'].apply(validate_repo)
    df['pull_valid'] = df['pull_number'].apply(validate_pull_number)
    df['created_valid'] = df['created_at'].apply(validate_created_at)

    # 统计各类符合条件的行数
    valid_repo_count = df['repo_valid'].sum()
    valid_pull_count = df['pull_valid'].sum()
    valid_created_count = df['created_valid'].sum()
    valid_all_count = (df['repo_valid'] & df['pull_valid'] & df['created_valid']).sum()

    # 筛选完全符合的行
    filtered_df = df[df['repo_valid'] & df['pull_valid'] & df['created_valid']].copy()
    filtered_df = filtered_df[required_cols]

    # 去重后的 repo 数量
    unique_repo_count = filtered_df['repo'].nunique()

    # 打印统计信息
    print(f"符合 repo 条件的行数: {valid_repo_count}")
    print(f"符合 pull_number 条件的行数: {valid_pull_count}")
    print(f"符合 created_at 条件的行数: {valid_created_count}")
    print(f"同时满足所有条件的行数: {valid_all_count}")
    print(f"去重后的 repo 数量: {unique_repo_count}")

    # ---------- 写入 Excel 并追加统计 ----------
    try:
        with pd.ExcelWriter(output_excel, engine='openpyxl') as writer:
            filtered_df.to_excel(writer, index=False, sheet_name='Sheet1')
            workbook = writer.book
            worksheet = writer.sheets['Sheet1']

            # 计算数据结束的行号
            start_row = len(filtered_df) + 2  # 数据最后一行之后，留一行空行（可选）

            # 统计信息列表
            stats = [
                ("符合 repo 条件的行数", valid_repo_count),
                ("符合 pull_number 条件的行数", valid_pull_count),
                ("符合 created_at 条件的行数", valid_created_count),
                ("同时满足所有条件的行数", valid_all_count),
                ("去重后的 repo 数量", unique_repo_count)
            ]

            # 逐行写入
            for i, (label, value) in enumerate(stats):
                worksheet.cell(row=start_row + i, column=1, value=label)
                worksheet.cell(row=start_row + i, column=2, value=value)

        print(f"已生成 Excel 文件：{output_excel}")

    except Exception as e:
        raise Exception(f"写入 Excel 文件失败：{e}")

    # 返回统计字典
    return {
        'valid_repo_count': valid_repo_count,
        'valid_pull_count': valid_pull_count,
        'valid_created_count': valid_created_count,
        'valid_all_count': valid_all_count,
        'unique_repo_count': unique_repo_count
    }

# ------------------- 使用示例 -------------------
if __name__ == '__main__':
    stats = process_csv_to_excel('full-00000-of-00002.csv')
    print("统计结果：", stats)
    stats = process_csv_to_excel('full-00001-of-00002.csv')
    print("统计结果：", stats)