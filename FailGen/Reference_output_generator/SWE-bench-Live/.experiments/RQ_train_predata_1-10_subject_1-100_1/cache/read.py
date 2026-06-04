#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提取二进制文件中的可读文本内容
只保留可打印字符和有意义的字符串
"""

import sys
import string

def extract_readable_content(input_file, output_file, min_length=4):
    """
    从二进制文件中提取可读文本
    
    Args:
        input_file: 输入文件路径
        output_file: 输出txt文件路径
        min_length: 最小字符串长度（默认4）
    """
    
    try:
        # 读取二进制文件
        with open(input_file, 'rb') as f:
            data = f.read()
        
        print(f"文件大小: {len(data)} 字节")
        print(f"正在提取可读文本...\n")
        
        # 方法1: 提取ASCII可打印字符串
        print("=" * 80)
        print("提取方法1: ASCII可打印字符串")
        print("=" * 80)
        
        ascii_strings = []
        current_string = ""
        current_offset = 0
        
        for i, byte in enumerate(data):
            if 32 <= byte <= 126:  # ASCII可打印字符
                if not current_string:
                    current_offset = i
                current_string += chr(byte)
            else:
                if len(current_string) >= min_length:
                    ascii_strings.append((current_offset, current_string))
                current_string = ""
        
        # 添加最后一个字符串
        if len(current_string) >= min_length:
            ascii_strings.append((current_offset, current_string))
        
        print(f"找到 {len(ascii_strings)} 个ASCII字符串\n")
        
        # 方法2: 尝试提取UTF-8字符串
        print("=" * 80)
        print("提取方法2: UTF-8字符串")
        print("=" * 80)
        
        utf8_strings = []
        i = 0
        while i < len(data):
            # 尝试从当前位置解码UTF-8
            start = i
            decoded = ""
            valid = True
            
            while i < len(data):
                byte = data[i]
                
                # 单字节ASCII
                if byte < 128:
                    if 32 <= byte <= 126:
                        decoded += chr(byte)
                        i += 1
                    else:
                        break
                # 多字节UTF-8
                elif byte >= 0xC0:
                    # 2字节
                    if byte < 0xE0 and i + 1 < len(data):
                        try:
                            char = data[i:i+2].decode('utf-8')
                            decoded += char
                            i += 2
                        except:
                            valid = False
                            break
                    # 3字节
                    elif byte < 0xF0 and i + 2 < len(data):
                        try:
                            char = data[i:i+3].decode('utf-8')
                            decoded += char
                            i += 3
                        except:
                            valid = False
                            break
                    # 4字节
                    elif i + 3 < len(data):
                        try:
                            char = data[i:i+4].decode('utf-8')
                            decoded += char
                            i += 4
                        except:
                            valid = False
                            break
                    else:
                        break
                else:
                    break
            
            if valid and len(decoded) >= min_length:
                utf8_strings.append((start, decoded))
            
            if i == start:  # 没有前进，手动前进1字节
                i += 1
        
        print(f"找到 {len(utf8_strings)} 个UTF-8字符串\n")
        
        # 合并结果（去重）
        all_strings = {}
        for offset, s in ascii_strings:
            all_strings[offset] = s
        for offset, s in utf8_strings:
            if offset not in all_strings or len(s) > len(all_strings[offset]):
                all_strings[offset] = s
        
        # 按偏移排序
        sorted_strings = sorted(all_strings.items())
        
        print("=" * 80)
        print(f"总计提取: {len(sorted_strings)} 个可读字符串")
        print("=" * 80)
        print()
        
        # 写入文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("二进制文件可读内容提取结果\n")
            f.write("=" * 80 + "\n")
            f.write(f"源文件: {input_file}\n")
            f.write(f"文件大小: {len(data)} 字节\n")
            f.write(f"提取的字符串数量: {len(sorted_strings)}\n")
            f.write(f"最小字符串长度: {min_length}\n")
            f.write("=" * 80 + "\n\n")
            
            # 选项1: 只输出字符串内容（无偏移信息）
            f.write("【提取的文本内容】\n\n")
            for offset, text in sorted_strings:
                f.write(f"{text}\n")
            
            f.write("\n" + "=" * 80 + "\n\n")
            
            # 选项2: 输出详细信息（包含偏移）
            f.write("【详细信息（含偏移地址）】\n\n")
            for offset, text in sorted_strings:
                f.write(f"偏移 0x{offset:06x} ({offset:8d}): {text}\n")
            
            f.write("\n" + "=" * 80 + "\n\n")
            
            # 选项3: 统计信息
            f.write("【统计信息】\n\n")
            
            # 按长度分组
            length_groups = {}
            for offset, text in sorted_strings:
                length = len(text)
                if length not in length_groups:
                    length_groups[length] = []
                length_groups[length].append(text)
            
            f.write("字符串长度分布:\n")
            for length in sorted(length_groups.keys()):
                f.write(f"  长度 {length:3d}: {len(length_groups[length])} 个字符串\n")
            
            # 最长的字符串
            if sorted_strings:
                longest = max(sorted_strings, key=lambda x: len(x[1]))
                f.write(f"\n最长字符串 (长度 {len(longest[1])}):\n")
                f.write(f"  偏移: 0x{longest[0]:06x}\n")
                f.write(f"  内容: {longest[1][:200]}")
                if len(longest[1]) > 200:
                    f.write("...\n")
                else:
                    f.write("\n")
            
            # 包含特定关键词的字符串
            keywords = ['main', 'func', 'error', 'string', 'data', 'code', 'file', 'task']
            f.write(f"\n包含关键词的字符串:\n")
            for keyword in keywords:
                matching = [(o, s) for o, s in sorted_strings if keyword.lower() in s.lower()]
                if matching:
                    f.write(f"\n  关键词 '{keyword}' ({len(matching)} 个):\n")
                    for offset, text in matching[:10]:  # 最多显示10个
                        f.write(f"    {text}\n")
                    if len(matching) > 10:
                        f.write(f"    ... 还有 {len(matching) - 10} 个\n")
        
        print(f"✓ 提取完成!")
        print(f"✓ 结果已保存到: {output_file}")
        print(f"\n内容预览（前10个字符串）:")
        print("-" * 80)
        for offset, text in sorted_strings[:10]:
            print(f"0x{offset:06x}: {text[:60]}")
            if len(text) > 60:
                print(f"          {'...'}")
        if len(sorted_strings) > 10:
            print(f"... 还有 {len(sorted_strings) - 10} 个字符串")
        print("-" * 80)
        
        return True
        
    except FileNotFoundError:
        print(f"错误: 文件 '{input_file}' 不存在")
        return False
    except Exception as e:
        print(f"错误: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    
    min_length = 4  # 最小字符串长度
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        # 单文件模式
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else f"{input_file}_analysis_result.txt"
        if len(sys.argv) > 3:
            try:
                min_length = int(sys.argv[3])
            except:
                print("警告: 无效的最小长度参数，使用默认值4")
        
        print(f"输入文件: {input_file}")
        print(f"输出文件: {output_file}")
        print(f"最小字符串长度: {min_length}")
        print()
        
        success = extract_readable_content(input_file, output_file, min_length)
        
        if not success:
            print(f"\n✗ 提取失败")
            sys.exit(1)
    else:
        # 批量处理模式：处理 candidates_Task_001 到 candidates_Task_024
        print("=" * 80)
        print("批量处理模式: 处理 candidates_Task_001 到 candidates_Task_024")
        print("=" * 80)
        print(f"最小字符串长度: {min_length}")
        print()
        
        total_files = 100
        success_count = 0
        failed_files = []
        
        for i in range(1, total_files + 1):
            input_file = f"candidates_Task_{i:03d}"
            output_file = f"{input_file}_analysis_result.txt"
            
            print(f"\n[{i}/{total_files}] 处理文件: {input_file}")
            print("-" * 80)
            
            success = extract_readable_content(input_file, output_file, min_length)
            
            if success:
                success_count += 1
                print(f"✓ 成功")
            else:
                failed_files.append(input_file)
                print(f"✗ 失败")
        
        # 输出总结
        print("\n" + "=" * 80)
        print("批量处理完成!")
        print("=" * 80)
        print(f"总文件数: {total_files}")
        print(f"成功: {success_count}")
        print(f"失败: {len(failed_files)}")
        
        if failed_files:
            print(f"\n失败的文件:")
            for f in failed_files:
                print(f"  - {f}")
        
        print("\n所有结果文件:")
        for i in range(1, total_files + 1):
            output_file = f"candidates_Task_{i:03d}_analysis_result.txt"
            print(f"  - {output_file}")

if __name__ == "__main__":
    main()