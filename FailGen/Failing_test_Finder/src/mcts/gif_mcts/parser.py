import os
import sys

from mloggers import ConsoleLogger, LogLevel
DEFAULT_LOGGER = ConsoleLogger(LogLevel.INFO)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(PROJECT_ROOT)

import src.code_helpers as code_helpers
from src.mcts.gif_mcts.simulators.extract_condition import extract_condition

class Parser():
    def __init__(self, logger=DEFAULT_LOGGER):
        self.logger = logger
    
    def get_critique(self, prompt):
        start_tag = '## Error explanation'
        end_tag = '## Correct code'
        start_idx = prompt.find(start_tag)
        end_idx = prompt.find(end_tag)
        return prompt[start_idx + len(start_tag):end_idx].strip()
    
    def get_new_code(self, prompt):
        start_tag = '## Correct code'
        start_idx = prompt.find(start_tag)
        return prompt[start_idx + len(start_tag):].strip()

    def parse_discriminator_condition(self, completion, state_node, ancestors_code, target_length, action_type, total_condition_length):
        ancestors_len = len(ancestors_code.split("\n")) 
        first_new_l_lines = ''
        ancestors_code = ''
        full_program = ''
        new_length = 0
        critique = ''
        new_condition = 'dis_intial_new_condition'
        # self.logger.info("Completion:\n", completion)
        # 提取出condition语句
        if action_type == 'generate':
            new_condition = extract_condition(completion, 'prompt1')['New Conditions']
        elif action_type == 'improve':
            new_condition = extract_condition(completion, 'prompt2')['Refined Conditions']
        if len(new_condition) <= 0:
            new_condition = completion#多次提取失败直接把整个回复当成condition
        # self.logger.info("new_condition:\n", new_condition)
        # 更新当前分析到的consistent_output数量
        new_length = state_node.add_discriminator_condition_length

        if action_type == 'improve' or action_type == 'fix':
            new_length = 0
        
        return first_new_l_lines, ancestors_code, full_program, new_length, ancestors_len, critique, new_condition   

    def parse_generator_condition(self, completion, state_node, ancestors_code, target_length, action_type, total_condition_length):
        ancestors_len = len(ancestors_code.split("\n")) 
        first_new_l_lines = ''
        ancestors_code = ''
        full_program = ''
        new_length = 0
        critique = ''
        new_condition = 'gen_intial_new_condition'
        new_incorrect_output = 'gen_new_incorrect_output'
        # self.logger.info("Completion:\n", completion)
        # 提取出condition语句
        extract_content = ''
        if action_type == 'generate':
            extract_content = extract_condition(completion, 'prompt3')
            new_condition, new_incorrect_output = extract_content['New Conditions for Generating Error Output'], extract_content['New Incorrect Output']
        elif action_type == 'improve':
            extract_content = extract_condition(completion, 'prompt4')
            new_condition, new_incorrect_output = extract_content['Refined Conditions for Generating Error Output'], extract_content['Improved Incorrect Output']
        if len(new_condition) <= 0:
            new_condition = completion#多次提取失败直接把整个回复当成condition
            new_incorrect_output = 'gen_new_incorrect_output'
        # self.logger.info("new_condition:\n", new_condition)
        # 更新当前分析到的consistent_output数量
        new_length = state_node.add_generator_condition_length

        if action_type == 'improve' or action_type == 'fix':
            new_length = 0
        
        return first_new_l_lines, ancestors_code, full_program, new_length, ancestors_len, critique, new_condition, new_incorrect_output