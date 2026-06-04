import os
import glob
import pandas as pd
from openpyxl import Workbook
# analyze_highest_value.py
def read_highest_value_files():
    """
    读取所有子目录中的highest_value.txt文件
    """
    base_dir = "default_exp_test_gifmtcsappps_deepseek_v3"
    results = []
    
    # 检查基础目录是否存在
    if not os.path.exists(base_dir):
        print(f"错误：目录 '{base_dir}' 不存在！")
        return None
    
    # 遍历0到23的子目录
    for i in range(24):
        sub_dir = os.path.join(base_dir, str(i))
        file_path = os.path.join(sub_dir, "highest_value.txt")
        
        # 检查子目录和文件是否存在
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r') as f:
                    content = f.read().strip()
                    results.append({
                        '子目录名': str(i),
                        'highest_value': content
                    })
                print(f"成功读取: {file_path}")
            except Exception as e:
                print(f"读取文件 {file_path} 时出错: {e}")
                results.append({
                    '子目录名': str(i),
                    'highest_value': f"读取错误: {str(e)}"
                })
        else:
            print(f"警告: 文件不存在 - {file_path}")
            results.append({
                '子目录名': str(i),
                'highest_value': "文件不存在"
            })
    
    return results

def save_to_excel(data, output_file="highest_value_results.xlsx"):
    """
    将数据保存到Excel文件
    """
    if not data:
        print("没有数据可保存！")
        return False
    
    try:
        # 使用pandas创建DataFrame并保存到Excel
        df = pd.DataFrame(data)
        
        # 设置列顺序
        df = df[['子目录名', 'highest_value']]
        
        # 保存到Excel
        df.to_excel(output_file, index=False)
        
        print(f"\n成功保存到文件: {output_file}")
        print(f"共处理 {len(data)} 条记录")
        
        # 打印数据预览
        print("\n数据预览:")
        print(df.head())
        
        return True
        
    except Exception as e:
        print(f"保存到Excel时出错: {e}")
        return False

def main():
    print("开始读取highest_value.txt文件...")
    print("=" * 50)
    
    # 读取所有文件
    data = read_highest_value_files()
    
    if data:
        # 保存到Excel
        output_file = "highest_value_results_v3.xlsx"
        if save_to_excel(data, output_file):
            print(f"\n完成！结果已保存到: {os.path.abspath(output_file)}")
        else:
            print("\n保存结果失败！")
    else:
        print("没有读取到任何数据！")

if __name__ == "__main__":
    main()