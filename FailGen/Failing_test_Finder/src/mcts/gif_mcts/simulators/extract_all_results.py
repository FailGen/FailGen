import json
import sys
import os
from typing import List, Any
# python extract_all_results.py

def extract_all_results(source_file_path_list: List[str], target_task_id: str) -> List[Any]:
    """
    从源JSON文件列表中提取all_results字段中全部的result
    
    Args:
        source_file_path_list: 源JSON文件路径列表
        target_task_id: 指定要分析的任务id
        
    Returns:
        List[Any]: 提取的所有results列表
        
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
    
    all_results = []
    processed_files = 0
    skipped_files = 0
    total_items_found = 0
    task_name = ""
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
            results_count_in_file = 0
            
            # 提取所有的results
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
                else:
                    task_name = item['name']
                # 检查是否包含all_results字段
                if "all_results" not in item:
                    print(f"警告: 文件 #{file_index} - task_id={target_task_id}的条目缺少'all_results'字段", file=sys.stderr)
                    continue
                
                item_all_results = item["all_results"]
                
                # 验证all_results是列表
                if not isinstance(item_all_results, list):
                    print(f"警告: 文件 #{file_index} - task_id={target_task_id}的'all_results'不是列表类型", file=sys.stderr)
                    continue
                
                # 检查是否为空列表
                if len(item_all_results) == 0:
                    print(f"提示: 文件 #{file_index} - task_id={target_task_id}的'all_results'为空列表")
                    found_in_current_file += 1
                    continue
                
                # 添加到总结果中
                all_results.extend(item_all_results)
                found_in_current_file += 1
                results_count_in_file += len(item_all_results)
                total_items_found += 1
            
            if found_in_current_file > 0:
                print(f"从文件 #{file_index} ({source_file_path}) 中找到 {found_in_current_file} 个匹配项，提取了 {results_count_in_file} 条结果")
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
    print(f"总共提取了 {len(all_results)} 条all_results记录")
    
    # 显示示例数据（如果有）
    if all_results:
        print(f"\n第一条结果示例:")
        first_result = all_results[0]
        
        # 安全地显示第一个result
        if isinstance(first_result, list):
            if len(first_result) > 0:
                print(f"  类型: 列表 (长度: {len(first_result)})")
                print(f"  第一个元素: {first_result[0]}")
            else:
                print(f"  空列表")
        elif isinstance(first_result, dict):
            print(f"  类型: 字典 (键数: {len(first_result)})")
            print(f"  内容: {first_result}")
        else:
            print(f"  类型: {type(first_result).__name__}")
            print(f"  内容: {first_result}")
        
        # 如果结果数量较多，显示最后一条
        if len(all_results) > 1:
            print(f"\n最后一条结果示例:")
            last_result = all_results[-1]
            if isinstance(last_result, list):
                if len(last_result) > 0:
                    print(f"  类型: 列表 (长度: {len(last_result)})")
                    print(f"  第一个元素: {last_result[0]}")
                else:
                    print(f"  空列表")
            elif isinstance(last_result, dict):
                print(f"  类型: 字典 (键数: {len(last_result)})")
                print(f"  内容: {last_result}")
            else:
                print(f"  类型: {type(last_result).__name__}")
                print(f"  内容: {last_result}")
    else:
        print("\n警告: 未提取到任何数据！")
        print(f"请检查:")
        print(f"  1. 文件路径是否正确")
        print(f"  2. task_id '{target_task_id}' 是否存在于文件中")
        print(f"  3. JSON数据结构是否符合预期格式")
        print(f"  4. 'all_results'字段是否存在且非空")
    
    print(f"{'='*60}\n")
    
    return all_results, task_name

def main():
    """主函数"""
    try:
        # 配置参数
        source_file_path_list = ["experiment-functional.json"]
        target_task_id = "Task_001"
        
        # 执行提取
        results = extract_all_results(source_file_path_list, target_task_id)
        
        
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