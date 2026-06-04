import os
import sys
import copy
import json
import random
import autopep8
import numpy as np

from mloggers import ConsoleLogger, LogLevel
DEFAULT_LOGGER = ConsoleLogger(LogLevel.INFO)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(PROJECT_ROOT)

from src.mcts.gif_mcts.simulators.calculate_discriminator_reward import calculate_dualmcts_reward
from src.mcts.gif_mcts.simulators.get_model_response import get_model_response
from src.mcts.gif_mcts.simulators.get_model_response_local import get_model_response_local
from src.mcts.gif_mcts.simulators.extract_consistent_input_output import extract_consistent_input_output
from src.mcts.gif_mcts.simulators.extract_all_results import extract_all_results
from src.mcts.gif_mcts.simulators.extract_inputs import extract_inputs
from src.mcts.gif_mcts.simulators.extract_condition import extract_condition
from src.mcts.gif_mcts.generator_state_node import CodeStateNode_GENERATOR
from src.apps.test_one_solution import check_correctness_with_errors
import src.apps.testing_util as test_util
from src.mcts.gif_mcts.simulators.get_negative_example_by_ground_truth_passing_tests import get_negative_example_by_ground_truth_passing_tests
from src.mcts.gif_mcts.simulators.mutation_consistent_output import mutate_output

# 配置Failgen运行参数
# LLM 调用最大重试次数
MAX_LLM_RETRIES = 3


class SimulatorLLM_DISCRIMINATOR():
    def __init__(self, LLM, parser, prob_path, generate_prompt_path, improve_prompt_path, mcts_strategy, logger=DEFAULT_LOGGER):
        self.LLM = LLM
        self.parser = parser
        self.prob_path = prob_path
        self.g_prompt_path = generate_prompt_path
        self.i_prompt_path = improve_prompt_path
        self.logger = logger
        self.save_path = ''
        with open(generate_prompt_path, "r") as f:
            self.g_base_prompt = f.read()

        with open(improve_prompt_path, "r") as f:
            self.i_base_prompt = f.read()

        # 配置Failgen运行参数
        # 高质量小数据集
        source_file_path = os.path.join(os.path.dirname(prob_path) + '/experiment-functional_results', f"RQ_train_predata_1-10_subject_1-100_1.json")
        self.ins, self.outs = extract_consistent_input_output([source_file_path], os.path.basename(prob_path))
        self.in_outs_len = len(self.ins)

        # 全部数据集
        # self.ins, self.outs = self.load_consistent_input_output(self.prob_path)
        # self.in_outs_len = len(self.ins)

        with open(os.path.join(self.prob_path, 'question.txt'), "r") as f:
            self.prob_description = "".join(f.readlines())

        with open(os.path.join(self.prob_path, 'buggy_solutions.txt'), "r") as f:
            self.complete_function_code = "".join(f.readlines())

        # 修复：在 __init__ 中显式初始化，与 generator_sim 保持一致，
        # 原代码只初始化了 generator_sim 而遗漏了 generator_mcts
        self.generator_sim = None
        self.generator_mcts = None
        self.mcts_strategy = mcts_strategy # 四种策略（Dual_adversarial_mcts、With_ground_truth_passing_tests_mcts、With_random_negative_samples_mcts、Wthout_negative_sample_mcts）

    def get_generator_node_by_Dual_adversarial_mcts(self, discriminator_state_node, search_path, prob_description,
                           complete_function_code, in_outs_len, best_condition):
        idx = discriminator_state_node.now_discriminator_condition_length
        current_input = self.ins[idx]
        current_correct_output = self.outs[idx]
        self.logger.info("discriminator_search_path: \n", search_path)

        if self.generator_mcts is None:
            from src.mcts.gif_mcts.simulators.simulator_apps_generator import SimulatorLLM_GENERATOR
            from src.mcts.gif_mcts.gif_mcts_generator import GIF_MCTS_GENERATOR

            base_dir = os.path.dirname(self.g_prompt_path)
            gen_g_prompt = os.path.join(base_dir, 'generator_generate.md')
            gen_i_prompt = os.path.join(base_dir, 'generator_improve.md')

            # 计算搜索路径中generate操作类型数量，需要额外加1，因为子节点的action_type还没有赋值，调用这个函数的子节点类型一定是generate
            max_gen_depth = sum(1 for node in search_path if node.action_type == 'generate') + 1

            self.generator_sim = SimulatorLLM_GENERATOR(
                LLM=self.LLM,
                parser=self.parser,
                prob_path=self.prob_path,
                generate_prompt_path=gen_g_prompt,
                improve_prompt_path=gen_i_prompt,
                discriminator_condition=best_condition,
                max_gen_depth=max_gen_depth,
                logger=self.logger
            )

            gen_params = {
                'node_length': 1,
                'ucb_c': 0.1,
                'discount': 1.0,
                'max_actions': 5,
                'eps': 1,
                'v_g_new_init': 0.5,
                'g_counts_init': 2,
                'v_i_new_init': 0.5,
                'i_counts_init': 2,
                'logger': self.logger
            }

            self.generator_mcts = GIF_MCTS_GENERATOR(
                mcts_params=gen_params,
                simulator=self.generator_sim,
                save_path=self.save_path,
                max_generate_depth=max_gen_depth,
                **gen_params
            )
        else:
            # 更新仿真器中的动态信息
            self.generator_sim.discriminator_condition = best_condition
            self.generator_sim.current_input = current_input
            self.generator_sim.current_output = current_correct_output
            self.generator_mcts.max_generate_depth = sum(1 for node in search_path if node.action_type == 'generate') + 1
        # 配置Failgen运行参数
        highest_value, extra_info, best_node, best_conditions, best_incorrect_output, result_formula , solution_tree = self.generator_mcts.run(num_simulations=15)

        generator_node = CodeStateNode_GENERATOR()
        generator_node.generator_incorrect_output = best_incorrect_output
        generator_node.generator_conditions = best_conditions
        generator_node.ancestors_generator_conditions = best_node.ancestors_generator_conditions
        generator_node.discriminator_node = discriminator_state_node
        return generator_node
    def get_generator_node_by_With_ground_truth_passing_tests_mcts(self, discriminator_state_node, search_path, prob_description,
                           complete_function_code, in_outs_len, best_condition):
        generator_node = CodeStateNode_GENERATOR()
        generator_node.generator_incorrect_output = get_negative_example_by_ground_truth_passing_tests(self.prob_path, self.outs[discriminator_state_node.now_discriminator_condition_length], self.ins[discriminator_state_node.now_discriminator_condition_length])
        generator_node.generator_conditions = ""
        generator_node.ancestors_generator_conditions = ""
        generator_node.discriminator_node = '"'
        return generator_node
    def get_generator_node_by_With_random_negative_samples_mcts(self, discriminator_state_node, search_path, prob_description,
                           complete_function_code, in_outs_len, best_condition):
        generator_node = CodeStateNode_GENERATOR()
        generator_node.generator_incorrect_output = mutate_output(self.outs[discriminator_state_node.now_discriminator_condition_length])
        generator_node.generator_conditions = ""
        generator_node.ancestors_generator_conditions = ""
        generator_node.discriminator_node = ""
        return generator_node
    def get_generator_node_by_Wthout_negative_sample_mcts(self, discriminator_state_node, search_path, prob_description,
                           complete_function_code, in_outs_len, best_condition):
        generator_node = CodeStateNode_GENERATOR()
        generator_node.generator_incorrect_output = ""
        generator_node.generator_conditions = ""
        generator_node.ancestors_generator_conditions = ""
        generator_node.discriminator_node = ""
        return generator_node
    def get_source_file_path_list(self, prob_path):
        source_file_path_list = []
        if os.path.basename(prob_path) in ["Task_001", "Task_002", "Task_003", "Task_004", "Task_005"]:
            source_file_path_list = [
                os.path.join(os.path.dirname(prob_path) + '/experiment-functional_results', f"subject_1-5_{i}.json")
                for i in range(1, 11)
            ]
        elif os.path.basename(prob_path) in ["Task_006", "Task_007", "Task_008", "Task_009", "Task_010"]:
            source_file_path_list = [
                os.path.join(os.path.dirname(prob_path) + '/experiment-functional_results', f"subject_6-10_{i}.json")
                for i in range(1, 11)
            ]
        elif os.path.basename(prob_path) in ["Task_011", "Task_012", "Task_013", "Task_014", "Task_015"]:
            source_file_path_list = [
                os.path.join(os.path.dirname(prob_path) + '/experiment-functional_results', f"subject_11-15_{i}.json")
                for i in range(1, 11)
            ]
        elif os.path.basename(prob_path) in ["Task_016", "Task_017", "Task_018", "Task_019", "Task_020"]:
            source_file_path_list = [
                os.path.join(os.path.dirname(prob_path) + '/experiment-functional_results', f"subject_16-20_{i}.json")
                for i in range(1, 11)
            ]
        elif os.path.basename(prob_path) in ["Task_021", "Task_022", "Task_023", "Task_024"]:
            source_file_path_list = [
                os.path.join(os.path.dirname(prob_path) + '/experiment-functional_results', f"subject_21-24_{i}.json")
                for i in range(1, 11)
            ]
        return source_file_path_list

    def load_consistent_input_output(self, prob_path):
        source_file_path_list = self.get_source_file_path_list(prob_path)
        return extract_consistent_input_output(source_file_path_list, os.path.basename(prob_path))

    def form_condition_prompt(self, state_node, next_state_node, action_type, search_path, best_condition):
        if action_type == 'generate':
            return self.form_generate_condition_prompt(state_node, next_state_node, search_path, best_condition)
        elif action_type == 'improve':
            return self.form_1_step_improve_condition_prompt(state_node, next_state_node)

    def form_generate_condition_prompt(self, state_node, next_state_node, search_path, best_condition):
        next_state_node.generator_node = None
        """
            With_ground_truth_passing_tests_mcts
            With_random_negative_samples_mcts
            Wthout_negative_sample_mcts
            这三个都是在Dual_adversarial_mcts基础上，对get_generator_node函数进行修改
        """
        if self.mcts_strategy == "Dual_adversarial_mcts":
            next_state_node.generator_node = self.get_generator_node_by_Dual_adversarial_mcts(
                state_node, search_path, self.prob_description,
                self.complete_function_code, self.in_outs_len, best_condition
            )
        elif self.mcts_strategy == "With_ground_truth_passing_tests_mcts":
            next_state_node.generator_node = self.get_generator_node_by_With_ground_truth_passing_tests_mcts(
                state_node, search_path, self.prob_description,
                self.complete_function_code, self.in_outs_len, best_condition
            )
        elif self.mcts_strategy == "With_random_negative_samples_mcts":
            next_state_node.generator_node = self.get_generator_node_by_With_random_negative_samples_mcts(
                state_node, search_path, self.prob_description,
                self.complete_function_code, self.in_outs_len, best_condition
            )
        elif self.mcts_strategy == "Wthout_negative_sample_mcts":
            next_state_node.generator_node = self.get_generator_node_by_Wthout_negative_sample_mcts(
                state_node, search_path, self.prob_description,
                self.complete_function_code, self.in_outs_len, best_condition
            )

        next_state_node.generator_node.discriminator_node = next_state_node
        subs = {
            "Docstring": self.prob_description,
            "Code": self.complete_function_code,
            "old_discriminator_conditions": state_node.discriminator_condition,
            "old_generator_conditions": state_node.generator_node.ancestors_generator_conditions,
            "old_discriminator_input-output_pairs": list(zip(
                self.ins[:state_node.now_discriminator_condition_length],
                self.outs[:state_node.now_discriminator_condition_length]
            )),
            "new_input": self.ins[state_node.now_discriminator_condition_length],
            "new_correct_output": self.outs[state_node.now_discriminator_condition_length],
            "new_incorrect_output": next_state_node.generator_node.generator_incorrect_output,
            "new_generator_conditions": next_state_node.generator_node.generator_conditions
        }
        prompt = copy.deepcopy(self.g_base_prompt)
        if subs is not None:
            for key, value in subs.items():
                if key not in self.g_base_prompt:
                    self.logger.warning(f"Key {key} not found in prompt file.")
                else:
                    prompt = prompt.replace(f"{{{key}}}", str(value))
        return prompt

    def form_1_step_improve_condition_prompt(self, state_node, next_state_node):
        next_state_node.generator_node = state_node.generator_node
        next_state_node.generator_node.discriminator_node = next_state_node
        subs = {
            "Docstring": self.prob_description,
            "Code": self.complete_function_code,
            "discriminator_conditions": state_node.discriminator_condition,
            "generator_conditions": state_node.generator_node.generator_conditions,
            "discriminator_input-output_pairs": list(zip(
                self.ins[:state_node.now_discriminator_condition_length],
                self.outs[:state_node.now_discriminator_condition_length]
            )),
            "input": self.ins[state_node.now_discriminator_condition_length - 1],
            "correct_output": self.outs[state_node.now_discriminator_condition_length - 1],
            "incorrect_output": state_node.generator_node.generator_incorrect_output,
            "selected_output": state_node.selected_output
        }
        prompt = copy.deepcopy(self.i_base_prompt)
        if subs is not None:
            for key, value in subs.items():
                if key not in prompt:
                    raise ValueError(f"Key {key} not found in prompt file.")
                prompt = prompt.replace(f"{{{key}}}", str(value))
        return prompt

    def step(self, state_node, next_state_node, action_type, highest_value, best_code_rollout, best_condition, search_path):
        self.logger.info(f"Discriminator step: node {state_node.node_id} -> {next_state_node.node_id}, action {action_type}")
        prompt = self.form_condition_prompt(state_node, next_state_node, action_type, search_path, best_condition)
        self.logger.info("Prompt: \n", prompt)

        extra_info = {}
        new_condition = 'dis_new_condition'
        completion = 'dis_completion'
        system_content, user_content = self.extract_tags(prompt)

        # 修复：原代码使用无限 while 循环，现在加入最大重试次数限制，防止死循环
        for attempt in range(MAX_LLM_RETRIES):
            completion = get_model_response(system_content, user_content)
            print("dis_completion:",completion)
            if action_type == 'generate':
                new_condition = extract_condition(completion, 'prompt1').get('New Conditions', [])
            elif action_type == 'improve':
                new_condition = extract_condition(completion, 'prompt2').get('Refined Conditions', [])

            if len(new_condition) > 0:
                break
            self.logger.warning(f"LLM 返回空 condition，正在重试（{attempt + 1}/{MAX_LLM_RETRIES}）...")
        else:
            new_condition = completion #多次提取失败直接把整个回复当成condition
            self.logger.warning(f"LLM 连续 {MAX_LLM_RETRIES} 次返回空结果（new_condition 或 new_incorrect_output 为空），已中止。")
        print("dis_completion:",completion)
        print("new_condition:",new_condition)

        first_new_l_lines, ancestors_code, full_program, new_length, ancestors_len, critique, new_condition = \
            self.parser.parse_discriminator_condition(
                completion, state_node, state_node.total_code, state_node.node_length,
                action_type, len(self.outs)
            )
        if critique is not None:
            self.logger.info("Critique: \n", critique)

        state_node.extra_info['critique'] = critique

        prediction_success_rate, extra_info, best_condition = calculate_dualmcts_reward(
            self.prob_description,
            self.complete_function_code,
            [item for item in self.outs],
            [item for item in self.ins],
            state_node, next_state_node,
            new_condition, new_length
        )
        self.logger.info("prediction_success_rate:", prediction_success_rate)

        if (state_node.now_discriminator_condition_length + new_length) >= len(self.outs):
            done = True
            reward = prediction_success_rate
            value = 0
        else:
            done = False
            reward = 0
            value = prediction_success_rate

        return first_new_l_lines, ancestors_code, full_program, new_length, ancestors_len, reward, done, value, extra_info, best_condition
    
    def extract_tags(self, prompt_string):
        """从字符串中提取 <system> 和 <user> 标签的内容"""
        import re
        system_match = re.search(r'<system>(.*?)</system>', prompt_string, re.DOTALL)
        system_content = system_match.group(1).strip() if system_match else ""
        user_match = re.search(r'<user>(.*?)</user>', prompt_string, re.DOTALL)
        user_content = user_match.group(1).strip() if user_match else ""
        return system_content, user_content