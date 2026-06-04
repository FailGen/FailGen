import os
import json

def load_problems(test_loc, start, end):
    with open(test_loc, "r") as f:
        problems = json.load(f)
    problems = sorted(problems) # Pin some ordering
    print("problems:",problems)
    if start > len(problems) or start < 0:
        print(f"start index {start} > number of problems {len(problems)}")
        return
    if end is None or end > len(problems):
        end = len(problems)
    return problems[start:end]

def get_problems_id_for_difficulty(files, dataset_path, difficulty='competition'):
    paths_for_difficulty = []
    for file in files:
        with open(os.path.join(dataset_path, file, 'metadata.json')) as f:
            metadata = json.load(f)
            if metadata['difficulty'] != difficulty:
                continue
            else:
                paths_for_difficulty.append(file)
    return paths_for_difficulty

def generate_prompt(test_case_path, prompt_path):
    _input = '<user>'
    with open(prompt_path, "r") as f:
        data = f.readlines()
        _input += "".join(data)

    with open(test_case_path, "r") as f:
        data = json.load(f)
    if not data.get("fn_name"):
        _input += "\nPlease read the inputs from the standard input (stdin) and print the outputs to the standard output (stdout).\n"
    else:
        _input += "\nUse Call-Based format.\n" # never used
    
    _input += "\nOutput your code solution with the following format:\n```python\n[your code]\n```</user>"
    return _input

def generate_CoT_prompt(test_case_path, prompt_path):
    _input = '<user>'
    with open(prompt_path, "r") as f:
        data = f.readlines()
        _input += "".join(data)

    with open(test_case_path, "r") as f:
        data = json.load(f)
    if not data.get("fn_name"):
        _input += "\nPlease read the inputs from the standard input (stdin) and print the outputs to the standard output (stdout).\n"
    else:
        _input += "\nUse Call-Based format.\n" # never used
    
    _input += "\nOutput your code solution with the following format:\n```python\n[your code]\n```</user>"
    _input += "<assistant>\nLet's think step by step.\n</assistant>"
    return _input

def generate_Plan_and_Solve_prompt(test_case_path, prompt_path):
    _input = '<user>'
    with open(prompt_path, "r") as f:
        data = f.readlines()
        _input += "".join(data)

    with open(test_case_path, "r") as f:
        data = json.load(f)
    if not data.get("fn_name"):
        _input += "\nPlease read the inputs from the standard input (stdin) and print the outputs to the standard output (stdout).\n"
    else:
        _input += "\nUse Call-Based format.\n" # never used
    
    _input += "\nOutput your code solution with the following format:\n```python\n[your code]\n```</user>"
    _input += "<assistant>\nLet's first understand the problem and devise a plan to solve the problem. Then, let's carry out the plan to solve the problem step by step.\n</assistant>"
    return _input

def backup_solutions(solutions, start, index, save_dir, logger):
    # Save solutions to file start-end_codes.json for parallel generation across jobs
    logger.info(f"Saving backup of partial solutions as {start}-{index+start}_codes.json")

    codes_loc = os.path.join(save_dir, f"{start}-{index+start}_codes.json")
    with open(codes_loc, "w") as f:
        json.dump(solutions, f)

    # Also remove previous backup
    if index > 0:
        logger.info(f"Removing old backup of partial solutions at {start}-{index+start-1}_codes.json")
        prev_codes_loc = os.path.join(save_dir, f"{start}-{index+start-1}_codes.json")
        if os.path.exists(prev_codes_loc):
            os.remove(prev_codes_loc)

def load_problems_and_solutions(test_loc, save_dir, start, end, logger):
    """
    加载 [start, end) 范围的问题，并恢复已保存的解和部分解。
    返回值：(剩余问题列表, 已解决字典)
    """
    # 1. 加载全部问题并切片
    problems = load_problems(test_loc, start, end)
    logger.info(f"Total problems in range [{start},{end}): {len(problems)}")

    # 2. 尝试加载本批次的历史完整解文件 (*_codes.json)
    solutions = {}
    files_in_dir = os.listdir(save_dir) if os.path.exists(save_dir) else []
    # 找到匹配 start-...-end_codes.json 的文件
    codes_filename = None
    for fname in files_in_dir:
        if fname.startswith(f"{start}-") and fname.endswith("_codes.json"):
            codes_filename = fname
            break
    if codes_filename:
        codes_path = os.path.join(save_dir, codes_filename)
        logger.info(f"Loading existing solutions from {codes_path}")
        with open(codes_path, "r") as f:
            solutions = json.load(f)
    else:
        logger.info("No pre-existing batch solutions file found.")

    # 3. 确定当前批次已完整解决的数量（即 solutions 中 key 为数字的个数）
    # 注意：solutions 的 key 可能是字符串形式的整数
    solved_count = len(solutions)  # 假设 solutions 的 key 均为批次内的任务编号

    # 4. 检查是否还有未完成的部分解（本批次内）
    # 部分解存放在 save_dir/{task_id}/ 目录下
    while True:
        next_task_id = start + solved_count
        partial_dir = os.path.join(save_dir, str(next_task_id))
        if not os.path.exists(partial_dir):
            break

        # 确认该部分解属于当前批次
        if not (start <= next_task_id < end):
            logger.warning(f"Ignoring partial solution dir for out-of-range task {next_task_id}")
            break

        # 尝试加载部分解
        partial_solution = None
        sol_file = os.path.join(partial_dir, "discriminator_best_code_rollout.py")
        if os.path.exists(sol_file):
            with open(sol_file, "r") as f:
                partial_solution = f.read()
            logger.info(f"Loaded partial solution for task {next_task_id}")
        else:
            logger.warning(f"Partial solution dir exists but no code file for task {next_task_id}")

        # 记录到 solutions 中（如果还没有）
        if partial_solution and str(next_task_id) not in solutions:
            solutions[str(next_task_id)] = [partial_solution]
            solved_count += 1
        else:
            # 若已有记录，则递增 solved_count，防止死循环（但理论上不应出现）
            solved_count += 1

    # 5. 根据已解决数量截断问题列表
    remaining_problems = problems[solved_count:] if solved_count < len(problems) else []
    logger.info(f"Already solved in this batch: {solved_count}, remaining: {len(remaining_problems)}")
    return remaining_problems, solutions