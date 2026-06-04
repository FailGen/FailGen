"""
🏗️ 系统架构概览
1. 算法核心层
GIF-MCTS算法
├── 两种种动作类型
│   ├── Generate: 生成新的鉴别正确和错误输出条件/错误输出生成条件
│   └── Improve: 优化生成的鉴别正确和错误输出条件/错误输出生成条件
├── 蒙特卡洛树搜索
    ├── 节点: 存储部分Improve: 优化生成的鉴别正确和错误输出条件/错误输出生成条件(state) + 完整Improve: 优化生成的鉴别正确和错误输出条件/错误输出生成条件(rollout) ---> state改成储存每两个consistent output对应的assertion，rollout直接获取state[-1]
    ├── UCT选择: 改进的探索-利用平衡公式
    └── 价值回传: 结合局部和全局统计
2. 执行流程层
APPS基准测试流程
├── 问题分片: 并行处理1000个编程问题
├── GIF-MCTS搜索: 每个问题独立运行
├── 代码评估: 单元测试验证正确性
└── 结果汇总: 计算Pass@k指标
3. 基础设施层
支持系统
├── 模型管理: OpenAI/HuggingFace/Mock模型 ---> 先用deepseek-33b,后续考虑再改成api调用deep-671B -> 已改成deepseek-r1/v3 api
├── 提示工程: discriminator/generator两种动作的提词模板和计算奖励值的提词模板系统 ---> 改成生成的鉴别正确和错误输出条件/错误输出生成条件提词，原来设计的提词不太好 --> 已优化好提词
├── 代码解析: 从LLM响应提取鉴别正确和错误输出条件/错误输出生成条件
└── 数据管理: 树结构保存与恢复
4、dual mcts（即discriminator/generator都有mcts）算法设计
终止条件：
    1、discriminator mcts: budget=100,终止条件为处理到最后的 consistent output且reward=1或者budget用完，node里面存储condition.
    2、generator     mcts: budget=100，终止条件为探索路径有指定个g且reward=1或者budget用完，node里面存储condition和error output.
    3、两颗mcts最后返回的都是当前最优解，不用管处理到第几对。

运行语句
1、单独测试
conda activate codeworldmodels
python src/experiments/run_mcts_apps_all_prob.py --idx 0 --total_tasks 24 --model deepseek-v3（运行24个中的第几个）
python src/experiments/run_mcts_apps_all_prob.py --idx 0 --total_tasks 1 --model deepseek-v3(运行全部)
CUDA_VISIBLE_DEVICES=1 python src/experiments/run_mcts_apps_all_prob.py --idx 0 --total_tasks 24 --model deepseek-v3
2、集中跑数据
步骤1： 创建新的screen会话
screen -S mcts_experiment
步骤2： 在screen中运行命令
python src/experiments/run_mcts_apps_all_prob.py --idx 0 --total_tasks 24 --model deepseek-v3
步骤3： 分离screen会话（保持运行）
按 Ctrl + A，然后按 D
步骤4：
重新连接：
screen -ls
screen -r 4068376.mcts_experiment
screen -S dual_mcts_RQ_train_predata_1-10_subject_1-100_1
screen -S groud_truth_mcts_RQ_train_predata_1-10_subject_1-100_1
screen -S random_negative_mcts_RQ_train_predata_1-10_subject_1-100_1
screen -S without_negative_mcts_RQ_train_predata_1-10_subject_1-100_1

跑全部subject
conda activate codeworldmodels
python src/experiments/run_mcts_apps_all_prob.py --idx 0 --total_tasks 1 --mcts_strategy "Dual_adversarial_mcts"
python src/experiments/run_mcts_apps_all_prob.py --idx 0 --total_tasks 1 --mcts_strategy "With_ground_truth_passing_tests_mcts"
python src/experiments/run_mcts_apps_all_prob.py --idx 0 --total_tasks 1 --mcts_strategy "With_random_negative_samples_mcts"
python src/experiments/run_mcts_apps_all_prob.py --idx 0 --total_tasks 1 --mcts_strategy "Wthout_negative_sample_mcts"

单独执行一个subject需要提前把*-**_code.json删除掉
python src/experiments/run_mcts_apps_all_prob.py --idx 0 --total_tasks 1003 --mcts_strategy "Wthout_negative_sample_mcts"


模型：deepseek-r1-distill-qwen-7b、deepseek-r1、deepseek-v3
"""
import os
import sys
import json
import time
import fire
import signal
import numpy as np

import cProfile

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
print(PROJECT_ROOT)
sys.path.append(PROJECT_ROOT)

from src.apps.generate_solutions_gif_mcts_discriminator import generate_solutions_discriminator
# 配置Failgen运行参数
def main(
    idx,                                                        # 对总任务进行命令行分批次处理，即第几个批次
    total_tasks,                                                # 每个批次从可以分析的subject取出的一定任务数量，即有几个批次
    mcts_strategy,                                              # 四种策略（Dual_adversarial_mcts、With_ground_truth_passing_tests_mcts、With_random_negative_samples_mcts、Wthout_negative_sample_mcts）
    model="deepseek-r1-distill-qwen-7b",                        # 模型名词，deepseek-r1、deepseek-v3(实际没什么用，具体模型需要到get_model_response里面改)
    start_idx=0,                                                # 可以分析的subject开始编号
    end_idx=100,                                                # 可以分析的subject结束编号
    hf_cache=None,                                              # HuggingFace模型缓存路径
    budget=15,                                                  # 调用大模型的次数，用完程序就终止
    code_block_length=1,                                        # 每次只用一个参考输出，可以改成每次用掉两个consistent output
    total_code_length=10000,                                    # 生成程序总行数超过1000停止generate，可以改成用完consistent output或者clause数量超过1000
    eps=1,                      
    ucb_c=0.1,
    discount=1.0,           
    v_g_new_init=0.5,
    g_counts_init=2,
    v_f_new_init=0.5,
    f_counts_init=2,
    v_i_new_init=0.55,
    i_counts_init=2,
    fixes=3,
    log_file=False,
    log_level="INFO",
# Dual_adversarial_mcts
# With_ground_truth_passing_tests_mcts
# With_random_negative_samples_mcts
# Wthout_negative_sample_mcts
    test_loc="data/SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1/train_mcts_condition.json", # data/PreExperiment_CodeForce_Subject_1-24/train_mcts_condition.json.json、data/RQ_train_predata_1-10_subject_1-100_1/train_mcts_condition.json
    save_dir="results/SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1_discriminator_test", # 鉴别器的结果保存路径
    **kwargs):
    # Divide range of problems in total_tasks equal splits
    range_size = (end_idx - start_idx) // total_tasks

    # Select the i-th split and define (start,end) accordingly
    start = start_idx + idx * range_size
    end = start + range_size if idx < total_tasks - 1 else end_idx

    # Form mcts params
    mcts_params = dict(
        node_length=code_block_length, # 这里的意思变成了每次处理几个输出
        ucb_c=ucb_c,
        discount=discount,
        max_actions=int(total_code_length/code_block_length),
        eps=eps,
        v_g_new_init=v_g_new_init,
        g_counts_init=g_counts_init,
        v_f_new_init=v_f_new_init,
        f_counts_init=f_counts_init,
        v_i_new_init=v_i_new_init,
        i_counts_init=i_counts_init,
        max_fix_chain_length=fixes
    )

    log_params = {
        'log_file': log_file,
        'log_level': log_level,
    }

    # Call generate_solutions script
    generate_solutions_discriminator(
        model,
        hf_cache,
        budget,
        start,
        end,
        test_loc,
        save_dir,
        mcts_strategy,
        mcts_params,
        log_params,
        **kwargs
    )

if __name__ == "__main__":
    fire.Fire(main)