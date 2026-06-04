import json
import sys
import os
from typing import List, Tuple, Any
# python extract_consistent_input_output.py

def extract_consistent_input_output(source_file_path_list: List[str], target_task_id: str) -> Tuple[List[Any], List[Any]]:
    """
    从源JSON文件列表中提取consistent_input_and_output字段的input和output
    
    Args:
        source_file_path_list: 源JSON文件路径列表
        target_task_id: 指定要分析的任务id
        
    Returns:
        Tuple[List[Any], List[Any]]: (inputs列表, outputs列表)
        
    Raises:
        ValueError: 当参数无效时
        FileNotFoundError: 当文件不存在时
        json.JSONDecodeError: 当JSON格式错误时
    """
    # 参数验证
    if not source_file_path_list:
        raise ValueError("源文件路径列表不能为空")
    
    if not isinstance(source_file_path_list, list):
        raise ValueError("source_file_path_list必须是列表类型")
    
    if not target_task_id or not isinstance(target_task_id, str):
        raise ValueError("target_task_id必须是非空字符串")
    
    outputs = []
    inputs = []
    processed_files = 0
    skipped_files = 0
    
    for source_file_path in source_file_path_list:
        # 检查文件路径是否为字符串
        if not isinstance(source_file_path, str):
            print(f"警告: 跳过无效的文件路径类型: {type(source_file_path)}", file=sys.stderr)
            skipped_files += 1
            continue
        
        # 检查文件是否存在
        if not os.path.exists(source_file_path):
            print(f"警告: 文件不存在，跳过: {source_file_path}", file=sys.stderr)
            skipped_files += 1
            continue
        
        # 检查是否是文件
        if not os.path.isfile(source_file_path):
            print(f"警告: 不是有效文件，跳过: {source_file_path}", file=sys.stderr)
            skipped_files += 1
            continue
        
        try:
            # 读取源文件
            with open(source_file_path, 'r', encoding='utf-8') as f:
                source_data = json.load(f)
            
            # 验证JSON数据格式
            if not isinstance(source_data, list):
                print(f"警告: {source_file_path} 的JSON根元素不是列表，跳过", file=sys.stderr)
                skipped_files += 1
                continue
            
            # 记录当前文件找到的条目数
            found_in_current_file = 0
            
            # 提取所有的input和output
            for idx, item in enumerate(source_data):
                # 检查item是否为字典
                if not isinstance(item, dict):
                    print(f"警告: {source_file_path} 中索引 {idx} 的元素不是字典，跳过", file=sys.stderr)
                    continue
                
                # 检查task_id是否匹配
                if "task_id" not in item:
                    continue
                    
                if item['task_id'] != target_task_id:
                    continue
                
                # 检查是否包含consistent_input_and_output字段
                if "consistent_input_and_output" not in item:
                    print(f"警告: {source_file_path} 中task_id={target_task_id}的条目缺少'consistent_input_and_output'字段", file=sys.stderr)
                    continue
                
                consistent_io = item["consistent_input_and_output"]
                
                # 验证consistent_io是列表
                if not isinstance(consistent_io, list):
                    print(f"警告: {source_file_path} 中task_id={target_task_id}的'consistent_input_and_output'不是列表", file=sys.stderr)
                    continue
                
                for entry_idx, entry in enumerate(consistent_io):
                    # 验证entry格式
                    if not isinstance(entry, list):
                        print(f"警告: {source_file_path} 中条目 {entry_idx} 不是列表格式，跳过", file=sys.stderr)
                        continue
                    
                    if len(entry) < 2:
                        print(f"警告: {source_file_path} 中条目 {entry_idx} 长度不足2，跳过", file=sys.stderr)
                        continue
                    
                    # entry格式: [input, output]
                    input_data = entry[0]
                    output_data = entry[1]
                    
                    # 追加到目标数据
                    inputs.append(input_data)
                    outputs.append(output_data)
                    found_in_current_file += 1
            
            if found_in_current_file > 0:
                print(f"从 {source_file_path} 中提取了 {found_in_current_file} 条记录")
                processed_files += 1
            else:
                print(f"在 {source_file_path} 中未找到task_id={target_task_id}的有效记录")
                
        except json.JSONDecodeError as e:
            print(f"错误: {source_file_path} 不是有效的JSON文件: {e}", file=sys.stderr)
            skipped_files += 1
            continue
        except PermissionError as e:
            print(f"错误: 没有权限读取文件 {source_file_path}: {e}", file=sys.stderr)
            skipped_files += 1
            continue
        except UnicodeDecodeError as e:
            print(f"错误: {source_file_path} 编码错误: {e}", file=sys.stderr)
            skipped_files += 1
            continue
        except Exception as e:
            print(f"错误: 处理文件 {source_file_path} 时发生未知错误: {e}", file=sys.stderr)
            skipped_files += 1
            continue
    
    # 输出统计信息
    print(f"\n{'='*60}")
    print(f"处理完成！")
    print(f"成功处理文件数: {processed_files}")
    print(f"跳过文件数: {skipped_files}")
    print(f"总共提取了 {len(inputs)} 条input记录")
    print(f"总共提取了 {len(outputs)} 条output记录")
    
    # 显示示例数据（如果有）
    if inputs and outputs:
        print(f"\n第一条input示例:")
        # 安全地显示第一个input（处理可能的嵌套列表）
        first_input = inputs[0]
        if isinstance(first_input, list) and len(first_input) > 0:
            print(f"  {first_input[0]}")
        else:
            print(f"  {first_input}")
        
        print(f"\n第一条output示例:")
        print(f"  {outputs[0]}")
    else:
        print("\n警告: 未提取到任何数据！")
        print(f"请检查:")
        print(f"  1. 文件路径是否正确")
        print(f"  2. task_id '{target_task_id}' 是否存在于文件中")
        print(f"  3. JSON数据结构是否符合预期格式")
    
    print(f"{'='*60}\n")
    
    return inputs, outputs


def main():
    """主函数"""
    try:
        # 配置参数
        source_file_path_list = ["experiment-functional.json"]
        target_task_id = "Task_001"
        
        # 执行提取
        inputs, outputs = extract_consistent_input_output(source_file_path_list, target_task_id)
        
        # 可以在这里添加后续处理逻辑
        # 例如保存到新文件、进一步分析等
        
    except ValueError as e:
        print(f"参数错误: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n用户中断执行", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"程序执行出错: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()