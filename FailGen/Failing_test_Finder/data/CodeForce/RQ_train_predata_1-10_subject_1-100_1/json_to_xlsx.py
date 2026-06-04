import json
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

# conda activate codeworldmodels
# python json_to_xlsx.py

def json_to_xlsx(json_file, output_file):
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    wb = Workbook()
    sheet = wb.active
    sheet.title = "Test Results"
    
    # 设置表头
    headers = [
        "Task Name",
        "Test Cases Before Filter",
        "Test Cases After Filter",
        "Test Cases Unfilter",
        "Filter Rate",
        "Filter Percentage (%)",
        "Total Test Cases",
        "Correct Output Count",
        "Failing Test Count",
        "Correct Output Rate",
        "Failing Test Rate",
        "Correct Output Percentage (%)",
        "Failing Test Percentage (%)",
        "RQ3_TP",
        "RQ3_FP",
        "RQ3_FN",
        "RQ1_TP",
        "RQ1_FP",
        "RQ1_FN"
    ]
    
    # 写入表头并格式化
    for col, header in enumerate(headers, 1):
        cell = sheet.cell(1, col, header)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # 调整列宽（现在共19列）
    column_widths = [
        25, 20, 20, 22, 15, 18, 18, 20, 18, 18,
        18, 25, 23, 12, 12, 12, 12, 12, 12
    ]
    for col, width in enumerate(column_widths, 1):
        sheet.column_dimensions[get_column_letter(col)].width = width
    
    # 写入数据
    row = 2
    for task_name, task_data in data.items():
        stats = task_data.get("statistics", {})
        
        sheet.cell(row, 1, task_name)
        sheet.cell(row, 2, stats.get("test_cases_before_filter", 0))
        sheet.cell(row, 3, stats.get("test_cases_after_filter", 0))
        sheet.cell(row, 4, stats.get("test_cases_unfilter", 0))
        sheet.cell(row, 5, stats.get("filter_rate", ""))
        sheet.cell(row, 6, stats.get("filter_percentage", 0))
        sheet.cell(row, 7, stats.get("total_test_cases", 0))
        sheet.cell(row, 8, stats.get("correct_output_count", 0))
        sheet.cell(row, 9, stats.get("failing_test_count", 0))
        sheet.cell(row, 10, stats.get("correct_output_rate", ""))
        sheet.cell(row, 11, stats.get("failing_test_rate", ""))
        sheet.cell(row, 12, stats.get("correct_output_percentage", 0))
        sheet.cell(row, 13, stats.get("failing_test_percentage", 0))
        
        # RQ3
        rq3_tp = stats.get("RQ3_TP", stats.get("correct_output_count", 0))
        rq3_fp = stats.get("RQ3_FP", stats.get("total_test_cases", 0) - stats.get("correct_output_count", 0))
        rq3_fn = stats.get("RQ3_FN", stats.get("total_fn_count", 0))
        sheet.cell(row, 14, rq3_tp)
        sheet.cell(row, 15, rq3_fp)
        sheet.cell(row, 16, rq3_fn)

        # RQ1
        rq1_data = stats.get("RQ1", {})
        rq1_tp = rq1_data.get("TP", 0)
        rq1_fp = rq1_data.get("FP", 0)
        rq1_fn = rq1_data.get("FN", 0)
        sheet.cell(row, 17, rq1_tp)
        sheet.cell(row, 18, rq1_fp)
        sheet.cell(row, 19, rq1_fn)
        
        row += 1
    
    # 统计行
    total_row = row
    sheet.cell(total_row, 1, "TOTAL")
    sheet.cell(total_row, 1).font = Font(bold=True)
    
    # 累加各列数值（跳过 before_filter == 0 的任务）
    sum_b = 0
    sum_c = 0
    sum_unfilter = 0
    sum_f = 0
    sum_g = 0
    sum_h = 0
    sum_e = 0
    sum_k = 0
    sum_l = 0

    # RQ3
    sum_rq3_tp = 0
    sum_rq3_fp = 0
    sum_rq3_fn = 0

    # RQ1
    sum_rq1_tp = 0
    sum_rq1_fp = 0
    sum_rq1_fn = 0

    count_valid = 0
    
    for task_name, task_data in data.items():
        stats = task_data.get("statistics", {})
        before_filter = stats.get("test_cases_before_filter", 0)
        
        if before_filter != 0:
            sum_b += before_filter
            sum_c += stats.get("test_cases_after_filter", 0)
            sum_unfilter += stats.get("test_cases_unfilter", 0)
            sum_f += stats.get("total_test_cases", 0)
            sum_g += stats.get("correct_output_count", 0)
            sum_h += stats.get("failing_test_count", 0)
            sum_e += stats.get("filter_percentage", 0)
            sum_k += stats.get("correct_output_percentage", 0)
            sum_l += stats.get("failing_test_percentage", 0)

            # RQ3 汇总
            sum_rq3_tp += stats.get("RQ3_TP", stats.get("correct_output_count", 0))
            sum_rq3_fp += stats.get("RQ3_FP", stats.get("total_test_cases", 0) - stats.get("correct_output_count", 0))
            sum_rq3_fn += stats.get("RQ3_FN", stats.get("total_fn_count", 0))

            # RQ1 汇总
            rq1_data = stats.get("RQ1", {})
            sum_rq1_tp += rq1_data.get("TP", 0)
            sum_rq1_fp += rq1_data.get("FP", 0)
            sum_rq1_fn += rq1_data.get("FN", 0)
            
            count_valid += 1
    
    # 写入统计值
    sheet.cell(total_row, 2, sum_b)
    sheet.cell(total_row, 3, sum_c)
    sheet.cell(total_row, 4, sum_unfilter)
    sheet.cell(total_row, 5, f"{sum_c}/{sum_b}" if sum_b != 0 else "0/0")
    sheet.cell(total_row, 6, round(sum_e / count_valid, 2) if count_valid > 0 else 0)
    sheet.cell(total_row, 7, sum_f)
    sheet.cell(total_row, 8, sum_g)
    sheet.cell(total_row, 9, sum_h)
    sheet.cell(total_row, 10, f"{sum_g}/{sum_f}" if sum_f != 0 else "0/0")
    sheet.cell(total_row, 11, f"{sum_h}/{sum_f}" if sum_f != 0 else "0/0")
    sheet.cell(total_row, 12, round(sum_k / count_valid, 2) if count_valid > 0 else 0)
    sheet.cell(total_row, 13, round(sum_l / count_valid, 2) if count_valid > 0 else 0)

    # RQ3 TOTAL
    sheet.cell(total_row, 14, sum_rq3_tp)
    sheet.cell(total_row, 15, sum_rq3_fp)
    sheet.cell(total_row, 16, sum_rq3_fn)

    # RQ1 TOTAL
    sheet.cell(total_row, 17, sum_rq1_tp)
    sheet.cell(total_row, 18, sum_rq1_fp)
    sheet.cell(total_row, 19, sum_rq1_fn)
    
    # 格式化统计行（现在共19列）
    for col in range(1, 20):
        cell = sheet.cell(total_row, col)
        cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")
    
    wb.save(output_file)
    print(f"Excel file created: {output_file}")

if __name__ == "__main__":
    # 在这里指定输入和输出文件路径

    """
    Dual_adversarial_mcts
    With_ground_truth_passing_tests_mcts
    With_random_negative_samples_mcts
    Wthout_negative_sample_mcts

    deactivate
    conda activate codeworldmodels
    python json_to_xlsx.py
    """

    input_json = "find_condition_failing_test_With_random_negative_samples_mcts.json"
    output_xlsx = "find_condition_failing_test_With_random_negative_samples_mcts.xlsx"
    
    json_to_xlsx(input_json, output_xlsx)