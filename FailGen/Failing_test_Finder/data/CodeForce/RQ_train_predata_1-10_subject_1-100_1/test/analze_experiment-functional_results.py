#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
读取指定目录下的所有JSON文件，提取数据并写入Excel文件
"""

import json
import os
from pathlib import Path
import openpyxl
from openpyxl import Workbook

def analze_experiment_functional_results(directory_path, output_excel_path):
    """
    读取目录下所有JSON文件，提取指定字段并写入Excel
    
    Args:
        directory_path: JSON文件所在目录
        output_excel_path: 输出的Excel文件路径
    """
    # 创建工作簿
    wb = Workbook()
    ws = wb.active
    ws.title = "JSON数据"
    
    # 写入表头
    headers = ["文件名", "name", "task_id", "Dis", "Err"]
    ws.append(headers)
    
    # 获取目录下所有JSON文件
    directory = Path(directory_path)
    json_files = list(directory.glob("*.json"))
    
    if not json_files:
        print(f"警告: 在 {directory_path} 目录下没有找到JSON文件")
    
    # 遍历所有JSON文件
    for json_file in json_files:
        print(f"正在处理: {json_file.name}")
        
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 如果JSON是数组，遍历每个对象
            if isinstance(data, list):
                for item in data:
                    row = [
                        json_file.name,  # 添加文件名
                        item.get("name", ""),
                        item.get("task_id", ""),
                        item.get("Dis", ""),
                        item.get("Err", "")
                    ]
                    ws.append(row)
            # 如果JSON是单个对象
            elif isinstance(data, dict):
                row = [
                    json_file.name,  # 添加文件名
                    data.get("name", ""),
                    data.get("task_id", ""),
                    data.get("Dis", ""),
                    data.get("Err", "")
                ]
                ws.append(row)
                
        except json.JSONDecodeError as e:
            print(f"错误: 文件 {json_file.name} 不是有效的JSON格式 - {e}")
        except Exception as e:
            print(f"错误: 处理文件 {json_file.name} 时出错 - {e}")
    
    # 保存Excel文件
    wb.save(output_excel_path)
    print(f"\n成功！数据已保存到: {output_excel_path}")
    print(f"总共处理了 {len(json_files)} 个JSON文件")
    print(f"总共写入了 {ws.max_row - 1} 行数据")


if __name__ == "__main__":
    # 配置参数
    json_directory = "./experiment-functional_results"  # JSON文件所在目录，请修改为你的目录路径
    output_file = "./analze_experiment-functional_results.xlsx"     # 输出的Excel文件路径
    
    # 检查目录是否存在
    if not os.path.exists(json_directory):
        print(f"错误: 目录 {json_directory} 不存在")
        print("请修改脚本中的 json_directory 变量为正确的目录路径")
    else:
        analze_experiment_functional_results(json_directory, output_file)