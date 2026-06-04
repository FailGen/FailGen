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

from src.mcts.gif_mcts.simulators.calculate_generator_reward import calculate_dualmcts_reward
from src.mcts.gif_mcts.simulators.get_model_response import get_model_response
from src.mcts.gif_mcts.simulators.get_model_response_local import get_model_response_local
from src.mcts.gif_mcts.simulators.extract_consistent_input_output import extract_consistent_input_output
from src.mcts.gif_mcts.simulators.extract_all_results import extract_all_results
from src.mcts.gif_mcts.simulators.extract_inputs import extract_inputs
from src.mcts.gif_mcts.simulators.extract_condition import extract_condition
from src.apps.test_one_solution import check_correctness_with_errors
import src.apps.testing_util as test_util

# 配置Failgen运行参数
# LLM 调用最大重试次数
MAX_LLM_RETRIES = 3


class SimulatorLLM_GENERATOR:
    def __init__(self, LLM, parser, prob_path, generate_prompt_path, improve_prompt_path, discriminator_condition, max_gen_depth, logger=DEFAULT_LOGGER):
        """
        :param discriminator_condition: 当前 Discriminator 用于判断的条件（字符串）
        """
        self.LLM = LLM
        self.parser = parser
        self.prob_path = prob_path
        self.g_prompt_path = generate_prompt_path
        self.i_prompt_path = improve_prompt_path
        self.discriminator_condition = discriminator_condition
        self.max_gen_depth = max_gen_depth
        self.logger = logger

        # 读取提示模板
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

        # 读取问题描述和函数实现
        with open(os.path.join(prob_path, 'question.txt'), "r") as f:
            self.prob_description = "".join(f.readlines())
        with open(os.path.join(prob_path, 'buggy_solutions.txt'), "r") as f:
            self.complete_function_code = "".join(f.readlines())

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

    def form_condition_prompt(self, state_node, next_state_node, action_type):
        """根据动作类型构建提示词"""
        if action_type == 'generate':
            return self._form_generate_prompt(state_node)
        elif action_type == 'improve':
            return self._form_improve_prompt(state_node)

    def _form_generate_prompt(self, state_node):
        """构建 generate 动作的提示词（使用 generator_generate.md）"""
        subs = {
            "Docstring": self.prob_description,
            "Code": self.complete_function_code,
            "old_generator_conditions": state_node.generator_conditions,
            "discriminator_conditions": self.discriminator_condition,
            "old_generator_input-output_pairs": list(zip(
                self.ins[:state_node.now_generator_condition_length],
                self.outs[:state_node.now_generator_condition_length]
            )),
            "new_input": self.ins[state_node.now_generator_condition_length],
            "new_correct_output": self.outs[state_node.now_generator_condition_length]
        }
        prompt = copy.deepcopy(self.g_base_prompt)
        for key, val in subs.items():
            prompt = prompt.replace(f"{{{key}}}", str(val))
        return prompt

    def _form_improve_prompt(self, state_node):
        """构建 improve 动作的提示词（使用 generator_improve.md）"""
        subs = {
            "Docstring": self.prob_description,
            "Code": self.complete_function_code,
            "generator_conditions": state_node.generator_conditions,
            "discriminator_conditions": self.discriminator_condition,
            "generator_input-output_pairs": list(zip(
                self.ins[:state_node.now_generator_condition_length],
                self.outs[:state_node.now_generator_condition_length]
            )),
            "input": self.ins[state_node.now_generator_condition_length - 1],
            "correct_output": self.outs[state_node.now_generator_condition_length - 1],
            "incorrect_output": state_node.generator_incorrect_output,
            "selected_output": state_node.selected_output
        }
        prompt = copy.deepcopy(self.i_base_prompt)
        for key, val in subs.items():
            prompt = prompt.replace(f"{{{key}}}", str(val))
        return prompt

    def step(self, state_node, next_state_node, action_type, highest_value, best_code_rollout, best_condition, search_path):
        """
        执行一步动作，返回扩展所需的信息。
        """
        self.logger.info(f"Generator step: node {state_node.node_id} -> {next_state_node.node_id}, action {action_type}")
        prompt = self.form_condition_prompt(state_node, next_state_node, action_type)
        self.logger.info(f"Prompt:\n{prompt}")

        extra_info = {}
        new_condition = 'gen_new_condition'
        new_incorrect_output = 'gen_new_incorrect_output'
        completion = 'gen_completion'
        system_content, user_content = self.extract_tags(prompt)

        # 修复：原代码使用无限 while 循环，现在加入最大重试次数限制，防止死循环
        for attempt in range(MAX_LLM_RETRIES):
            completion = get_model_response(system_content, user_content)
            print("gen_completion:",completion)
            if action_type == 'generate':
                parsed = extract_condition(completion, 'prompt3')
                new_condition = parsed.get('New Conditions for Generating Error Output', '')
                new_incorrect_output = parsed.get('New Incorrect Output', '')
            else:  # improve
                parsed = extract_condition(completion, 'prompt4')
                new_condition = parsed.get('Refined Conditions for Generating Error Output', '')
                new_incorrect_output = parsed.get('Improved Incorrect Output', '')

            if len(new_condition)>0:
                break
            self.logger.warning(f"LLM 返回空结果，正在重试（{attempt + 1}/{MAX_LLM_RETRIES}）...")
        else:
            new_condition = completion #多次提取失败直接把整个回复当成condition
            new_incorrect_output = 'new_incorrect_output'
            self.logger.warning(f"LLM 连续 {MAX_LLM_RETRIES} 次返回空结果（new_condition 或 new_incorrect_output 为空），已中止。")
        print("gen_completion:",completion)
        print("new_condition:",new_condition)
        print('new_incorrect_output:',new_incorrect_output)
        first_new_l_lines, ancestors_code, full_program, new_length, ancestors_len, critique, new_condition, new_incorrect_output = \
            self.parser.parse_generator_condition(
                completion, state_node, state_node.total_code, state_node.node_length,
                action_type, self.in_outs_len
            )
        self.logger.info(f"New condition: {new_condition}")
        self.logger.info(f"New incorrect output: {new_incorrect_output}")
        if critique is not None:
            self.logger.info("Critique: \n", critique)

        state_node.extra_info['critique'] = critique

        prediction_success_rate, extra_info, best_condition = calculate_dualmcts_reward(
            self.prob_description,
            self.complete_function_code,
            [item for item in self.outs],
            [item for item in self.ins],
            state_node, next_state_node,
            new_condition, new_length, new_incorrect_output,self.discriminator_condition
        )
        self.logger.info("prediction_success_rate:", prediction_success_rate)

        if (state_node.now_generator_condition_length + new_length) >= len(self.outs):
            done = True
            reward = prediction_success_rate
            value = 0
        else:
            done = False
            reward = 0
            value = prediction_success_rate

        return first_new_l_lines, ancestors_code, full_program, new_length, ancestors_len, reward, done, value, extra_info, new_condition, new_incorrect_output

    def extract_tags(self, prompt_string):
        """从字符串中提取 <system> 和 <user> 标签的内容"""
        import re
        system_match = re.search(r'<system>(.*?)</system>', prompt_string, re.DOTALL)
        system_content = system_match.group(1).strip() if system_match else ""
        user_match = re.search(r'<user>(.*?)</user>', prompt_string, re.DOTALL)
        user_content = user_match.group(1).strip() if user_match else ""
        return system_content, user_content