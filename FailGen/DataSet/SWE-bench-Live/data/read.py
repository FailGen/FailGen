import pandas as pd

# 读取Parquet文件
df = pd.read_parquet('full-00001-of-00002.parquet')

# 获取总行数
total_rows = len(df)

# 直接保存整个DataFrame为CSV文件
df.to_csv('full-00001-of-00002.csv', index=False)

# 打印确认信息
print(f"成功提取{total_rows}行数据并保存到'full-00001-of-00002.csv'")
print(f"原始文件总行数: {total_rows}")