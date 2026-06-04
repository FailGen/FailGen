import os
import re
import sys
import json
import time
import signal
import cProfile
import numpy as np
from tqdm import tqdm

os.environ["TOKENIZERS_PARALLELISM"] = "false"

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
print(PROJECT_ROOT)
sys.path.append(PROJECT_ROOT)

from src.code_helpers import load_py_files
from src.code_helpers import save_tree

from src.mcts import GIF_MCTS_DISCRIMINATOR

from src.mcts.gif_mcts import Parser, SimulatorLLMApps_DISCRIMINATOR
from src.mcts.mcts_visualization import print_tree
from src.apps.helpers import load_problems_and_solutions, backup_solutions  

from mloggers import ConsoleLogger, FileLogger, MultiLogger, LogLevel
DEFAULT_LOGGER = ConsoleLogger(LogLevel.DEBUG)
logger = DEFAULT_LOGGER

def create_directory(_dir):
    if not os.path.exists(_dir):
        os.makedirs(_dir, exist_ok=True)

def initialize_logging(run_dir, log_file=False, log_level="INFO"):
    if log_file:
        log_path = os.path.join(run_dir, "log.json")
        loggers = [ConsoleLogger(LogLevel[log_level]), FileLogger(log_path, LogLevel[log_level])]
        logger = MultiLogger(loggers)
    else:
        logger = DEFAULT_LOGGER
        
    import warnings
    warnings.filterwarnings("default")
    warnings.showwarning = lambda *args, **kwargs: logger.warning(str(args[0]))
    
    return logger
# 配置Failgen运行参数
def initialize_simulator_llm(LLM, parser, prob_path, mcts_strategy, logger=None):
    PROMPTS_PATH = os.path.join(PROJECT_ROOT,"data","prompts","CodeForce_output_conditions")
    generate_prompt_path = os.path.join(PROMPTS_PATH,"discriminator_generate.md")
    improve_prompt_path = os.path.join(PROMPTS_PATH,"discriminator_improve.md")
    simulator_llm = SimulatorLLMApps_DISCRIMINATOR(LLM, parser, prob_path, generate_prompt_path, improve_prompt_path, mcts_strategy, logger=logger)
    return simulator_llm

def save_results(run_dir, prob_id, best_code_rollout, highest_value, extra_info, best_conditions, highest_value_info, solution_tree, expanded_next_state_node, highest_condition_length):
    """
    Save results of the GIF-MCTS for code generation to file.
    """
    tree_out_dir = os.path.join(run_dir, str(prob_id), "tree")
    create_directory(tree_out_dir)
    root = extra_info['root']

    best_incorrect_output = str(expanded_next_state_node.generator_node.generator_incorrect_output)
    if best_incorrect_output.startswith('`') and best_incorrect_output.endswith('`'):
        best_incorrect_output = best_incorrect_output[1:-1]
    else:
        best_incorrect_output = best_incorrect_output
    
    mcts_state = {
        'discriminator_best_code_rollout': best_code_rollout,       #最佳代码段（历史项目原因舍弃）
        'discriminator_highest_value': highest_value,               #深度优先价值最高节点
        'discriminator_extra_info': extra_info,                     #额外节点
        'discriminator_best_conditions': best_conditions,           #最佳一致输出特性条件
        'discriminator_highest_value_info': highest_value_info,     #最后执行路径中generate操作数量占总输出的数量
        'generator_best_incorrect_output': best_incorrect_output,   #generator产生的最佳负面输出
        'discriminator_solution_tree': solution_tree,               #mcts执行树
        'discriminator_highest_condition_length': str(highest_condition_length)
    }
    save_tree(tree_out_dir, root, prefix='', save_python_files=False, mcts_state=mcts_state)
    
def get_default_mcts_params():
    """
    Get default GIF-MCTS params if no params are received in input.
    """
    mcts_params = dict(
        node_length=1,
        ucb_c=0.1,
        discount=1.0,
        max_actions=int(1000/5),
        eps=1,
        v_g_new_init=0.5,
        g_counts_init=2,
        v_f_new_init=0.5,
        f_counts_init=2,
        v_i_new_init=0.55,
        i_counts_init=2, 
    )
    return mcts_params

def dump_profile():
    PROFILE_PATH = os.path.join(PROJECT_ROOT, 'profiles')
    profiler.disable()
    job_id = os.environ.get("SLURM_JOB_ID", None)
    job_id += "_" + os.environ.get("SLURM_ARRAY_TASK_ID", None) if "SLURM_ARRAY_TASK_ID" in os.environ else ""
    print(f"Dumping profile to {os.path.join(os.getcwd(), 'profiles', 'profile')}_{job_id if job_id is not None else 'local'}")
    if not os.path.exists(PROFILE_PATH):
            os.makedirs(PROFILE_PATH)
    profiler.dump_stats(f"{PROFILE_PATH}/profile_{job_id if job_id is not None else 'local'}")

# Handle sigterm to dump profile if job is killed by slurm
def signal_handler(sig, frame):
    dump_profile()
    job_id = os.environ.get("SLURM_JOB_ID", None)
    job_id += "_" + os.environ.get("SLURM_ARRAY_TASK_ID", None) if "SLURM_ARRAY_TASK_ID" in os.environ else ""
    print(f"Detecting signal {sig}. Dumping profile to {os.path.join(PROJECT_ROOT, 'profiles', 'profile')}_{job_id if job_id is not None else 'local'}")
    sys.stdout.flush()
    if sig == signal.SIGTERM or sig == signal.SIGINT:
        sys.exit(1)

def generate_solutions_discriminator(
    model,
    hf_cache,
    budget,
    start,
    end,
    test_loc,
    save_dir, # 鉴别器的结果保存路径
    mcts_strategy,
    mcts_params={},
    log_params={"log_file":True,"log_level":"INFO"},
    **kwargs
):
    """
    Processes a part of the APPS dataset and generates LLM solutions to the assigned problems.
    The problems are then wrote to file as '{start}-{end}_codes.json'.
    """
    global profiler
    profiler = cProfile.Profile()
    profiler.enable()
    
    # Create dir where to save generated solutions
    create_directory(save_dir) 
    
    # Init logger used in GIF-MCTS
    logger = initialize_logging(save_dir, **log_params)
    logger.info(f"Project root: {PROJECT_ROOT}")
    logger.info(f"Results will be saved in {save_dir}")
    
    # Get and finalize params for mcts
    if mcts_params is None:
        mcts_params = get_default_mcts_params()
    mcts_params['logger'] = logger
    
    # Init LLM 
    # LLM = initialize_model(model, PROJECT_ROOT, hf_cache, logger, **kwargs)
    LLM = None
    # Init parser (handles parsing of LLM output into well-formatted code)
    parser = Parser()
    
    # Return missing problems and solutions so far
    problems, solutions = load_problems_and_solutions(test_loc, save_dir, start, end, logger=logger)
    offset = len(solutions)
    logger.info(f"Problems to solve: {len(problems)}")
    logger.info(f"Problems paths: {problems}")
    logger.info(f"Problems solved so far: {len(solutions)}")

    start_time = time.time()
    for idx, prob_path in enumerate(tqdm(problems)):
        index = idx + offset
        logger.info(f"Problem {index+start}: {prob_path}")
        
        prob_start_t = time.time()
        # Prepare problem-dependent simulator_llm for gif-mcts
        simulator_llm = initialize_simulator_llm(LLM, parser, prob_path, mcts_strategy, logger=logger)
        
        # Init MCTS_LLM instance to run code generation
        mcts_llm = GIF_MCTS_DISCRIMINATOR(mcts_params, simulator_llm, save_path=os.path.join(save_dir, f"{index+start}"), **mcts_params)
        
        try:
            # Run GIF-MCTS
            best_code_rollout, highest_value, extra_info, best_conditions, highest_value_info, solution_tree, expanded_next_state_node, highest_condition_length = mcts_llm.run(num_simulations=budget)
            if best_code_rollout is None:
                # This happens if all codes during generation score 0.0 or are bugged
                best_code_rollout = "return"
            assert isinstance(best_code_rollout, str), "Bad return from mcts_llm.run. Best code rollout should be a string!"
            if best_conditions is None:
                # This happens if all codes during generation score 0.0 or are bugged
                best_conditions = "best_conditions"
            # Print resulting tree structure
            logger.info("Highest value:", highest_value)

            # Save all results to file -> run_dir/prob_id/tree
            save_results(save_dir, index+start, best_code_rollout, highest_value, extra_info, best_conditions, highest_value_info, solution_tree, expanded_next_state_node, highest_condition_length)
        except Exception as e:
            logger.info(f"Code completion failed with error {e}")
            best_code_rollout = "return"
            best_conditions = "best_conditions"
            with open(os.path.join(os.path.join(save_dir, f"{index+start}"), 'error.txt'), 'w') as f:
                f.write(f"Code completion failed with error {e}")
        solutions[index+start] = [best_conditions]
        backup_solutions(solutions, start, index, save_dir, logger)

        prob_tot_t = time.time() - prob_start_t
        logger.info(f"Problem {index} took {int(prob_tot_t // 60)} minutes and {int(prob_tot_t % 60)} seconds")
        
    total_time = time.time() - start_time
    logger.info(f"Total time: {int(total_time // 60)} minutes and {int(total_time % 60)} seconds")
        
    # Save solutions to file start-end_codes.json for parallel generation across jobs
    codes_loc = os.path.join(save_dir, f"{start}-{end}_codes.json")
    with open(codes_loc, "w") as f:
        json.dump(solutions, f)
        
    do_profile = os.environ.get("PROFILE", False)
    if do_profile:
        dump_profile()