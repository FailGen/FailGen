import json
import sys
import os
from typing import List, Any
# python extract_inputs.py

def extract_inputs(source_file_path_list: List[str], target_task_id: str) -> List[Any]:
    """
    从源JSON文件列表中提取functional_incoherence_inputs字段的所有输入
    
    Args:
        source_file_path_list: 源JSON文件路径列表
        target_task_id: 指定要分析的任务id
        
    Returns:
        List[Any]: 提取的所有inputs列表
        
    Raises:
        ValueError: 当参数无效时
    """
    # 参数验证
    if not source_file_path_list:
        raise ValueError("源文件路径列表不能为空")
    
    if not isinstance(source_file_path_list, list):
        raise ValueError("source_file_path_list必须是列表类型")
    
    if not target_task_id or not isinstance(target_task_id, str):
        raise ValueError("target_task_id必须是非空字符串")
    
    inputs = []
    processed_files = 0
    skipped_files = 0
    total_items_found = 0
    
    for file_index, source_file_path in enumerate(source_file_path_list, 1):
        # 检查文件路径是否为字符串
        if not isinstance(source_file_path, str):
            print(f"警告: 文件 #{file_index} - 跳过无效的文件路径类型: {type(source_file_path)}", file=sys.stderr)
            skipped_files += 1
            continue
        
        # 检查文件是否存在
        if not os.path.exists(source_file_path):
            print(f"警告: 文件 #{file_index} - 文件不存在，跳过: {source_file_path}", file=sys.stderr)
            skipped_files += 1
            continue
        
        # 检查是否是文件
        if not os.path.isfile(source_file_path):
            print(f"警告: 文件 #{file_index} - 不是有效文件，跳过: {source_file_path}", file=sys.stderr)
            skipped_files += 1
            continue
        
        try:
            # 读取源文件
            with open(source_file_path, 'r', encoding='utf-8') as f:
                source_data = json.load(f)
            
            # 验证JSON数据格式
            if not isinstance(source_data, list):
                print(f"警告: 文件 #{file_index} - {source_file_path} 的JSON根元素不是列表，跳过", file=sys.stderr)
                skipped_files += 1
                continue
            
            # 记录当前文件找到的条目数
            found_in_current_file = 0
            inputs_count_in_file = 0
            
            # 提取所有的inputs
            for item_index, item in enumerate(source_data):
                # 检查item是否为字典
                if not isinstance(item, dict):
                    print(f"警告: 文件 #{file_index} - 索引 {item_index} 的元素不是字典，跳过", file=sys.stderr)
                    continue
                
                # 检查task_id是否存在
                if "task_id" not in item:
                    continue
                
                # 检查task_id是否匹配
                if item['task_id'] != target_task_id:
                    continue
                
                # 检查是否包含functional_incoherence_inputs字段
                if "functional_incoherence_inputs" not in item:
                    print(f"警告: 文件 #{file_index} - task_id={target_task_id}的条目缺少'functional_incoherence_inputs'字段", file=sys.stderr)
                    continue
                
                item_inputs = item["functional_incoherence_inputs"]
                
                # 验证functional_incoherence_inputs是列表
                if not isinstance(item_inputs, list):
                    print(f"警告: 文件 #{file_index} - task_id={target_task_id}的'functional_incoherence_inputs'不是列表类型 (类型: {type(item_inputs).__name__})", file=sys.stderr)
                    continue
                
                # 检查是否为空列表
                if len(item_inputs) == 0:
                    print(f"提示: 文件 #{file_index} - task_id={target_task_id}的'functional_incoherence_inputs'为空列表")
                    found_in_current_file += 1
                    continue
                
                # 添加到总结果中
                inputs.extend(item_inputs)
                found_in_current_file += 1
                inputs_count_in_file += len(item_inputs)
                total_items_found += 1
            
            if found_in_current_file > 0:
                print(f"从文件 #{file_index} ({source_file_path}) 中找到 {found_in_current_file} 个匹配项，提取了 {inputs_count_in_file} 条输入")
                processed_files += 1
            else:
                print(f"在文件 #{file_index} ({source_file_path}) 中未找到task_id={target_task_id}的有效记录")
                
        except json.JSONDecodeError as e:
            print(f"错误: 文件 #{file_index} - {source_file_path} 不是有效的JSON文件: {e}", file=sys.stderr)
            skipped_files += 1
            continue
        except PermissionError as e:
            print(f"错误: 文件 #{file_index} - 没有权限读取文件 {source_file_path}: {e}", file=sys.stderr)
            skipped_files += 1
            continue
        except UnicodeDecodeError as e:
            print(f"错误: 文件 #{file_index} - {source_file_path} 编码错误: {e}", file=sys.stderr)
            skipped_files += 1
            continue
        except Exception as e:
            print(f"错误: 文件 #{file_index} - 处理文件 {source_file_path} 时发生未知错误: {e}", file=sys.stderr)
            skipped_files += 1
            continue
    
    # 输出统计信息
    print(f"\n{'='*60}")
    print(f"处理完成！")
    print(f"成功处理文件数: {processed_files}/{len(source_file_path_list)}")
    print(f"跳过文件数: {skipped_files}")
    print(f"找到匹配的条目数: {total_items_found}")
    print(f"总共提取了 {len(inputs)} 条input记录")
    
    # 显示示例数据（如果有）
    if inputs:
        print(f"\n第一条输入示例:")
        first_input = inputs[0]
        
        # 安全地显示第一个input
        if isinstance(first_input, list):
            if len(first_input) > 0:
                print(f"  类型: 列表 (长度: {len(first_input)})")
                print(f"  第一个元素: {first_input[0]}")
            else:
                print(f"  空列表")
        elif isinstance(first_input, dict):
            print(f"  类型: 字典 (键数: {len(first_input)})")
            print(f"  内容: {first_input}")
        else:
            print(f"  类型: {type(first_input).__name__}")
            print(f"  内容: {first_input}")
        
        # 如果输入数量较多，显示最后一条
        if len(inputs) > 1:
            print(f"\n最后一条输入示例:")
            last_input = inputs[-1]
            if isinstance(last_input, list):
                if len(last_input) > 0:
                    print(f"  类型: 列表 (长度: {len(last_input)})")
                    print(f"  第一个元素: {last_input[0]}")
                else:
                    print(f"  空列表")
            elif isinstance(last_input, dict):
                print(f"  类型: 字典 (键数: {len(last_input)})")
                print(f"  内容: {last_input}")
            else:
                print(f"  类型: {type(last_input).__name__}")
                print(f"  内容: {last_input}")
        
        # 数据类型统计
        print(f"\n数据类型统计:")
        type_counts = {}
        for inp in inputs:
            type_name = type(inp).__name__
            type_counts[type_name] = type_counts.get(type_name, 0) + 1
        
        for type_name, count in sorted(type_counts.items()):
            percentage = (count / len(inputs)) * 100
            print(f"  {type_name}: {count} ({percentage:.1f}%)")
            
    else:
        print("\n警告: 未提取到任何数据！")
        print(f"请检查:")
        print(f"  1. 文件路径是否正确")
        print(f"  2. task_id '{target_task_id}' 是否存在于文件中")
        print(f"  3. JSON数据结构是否符合预期格式")
        print(f"  4. 'functional_incoherence_inputs'字段是否存在且非空")
    
    print(f"{'='*60}\n")
    
    return inputs

def main():
    """主函数"""
    try:
        # 配置参数
        source_file_path_list = ["experiment-functional.json"]
        target_task_id = "Task_001"
        
        # 执行提取
        inputs = extract_inputs(source_file_path_list, target_task_id)
         
    except ValueError as e:
        print(f"参数错误: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n用户中断执行", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"程序执行出错: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()