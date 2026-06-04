import os
import sys
import numpy as np

from mloggers import ConsoleLogger, LogLevel
DEFAULT_LOGGER = ConsoleLogger(LogLevel.DEBUG)

from . import *
from treelib import Node, Tree

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(PROJECT_ROOT)

from src.mcts.mcts_visualization import print_tree
from src.code_helpers import save_tree, create_directory

def get_print_tree(extra_info, simulator_llm=None, return_tree=False, print_non_expanded=False, return_string=True):
    def create_children_nodes(tree, parent_node, parent_name):
        for c in parent_node.children.keys():
            child_name = parent_name+str(c)
            child_node = parent_node.children[c]
            full_child_name = child_name
            if hasattr(child_node, 'node_id') and child_node.node_id is not None:
                full_child_name = f'{child_node.node_id:02d}. {child_name}'
            if child_node.expanded:
                if hasattr(child_node, 'full_code_value'):
                    saved_success_rate = child_node.full_code_value
                    if saved_success_rate is not None:
                        saved_success_rate = f'{saved_success_rate:.2f}'
                    success_rate = f' -- {saved_success_rate}'
                    if simulator_llm is not None:
                        _, prediction_success_rate, _ = simulator_llm.check_sampled_code(child_node.full_code)
                        assert saved_success_rate == prediction_success_rate
                elif simulator_llm is not None:
                    _, prediction_success_rate, _ = simulator_llm.check_sampled_code(child_node.full_code)
                    success_rate = f' -- {prediction_success_rate:.2f}'
                else:
                    success_rate = ''
                terminal = ' - terminal' if child_node.terminal else ''
                bug = ' - bug' if child_node.bug else ''
                success_rate = f' -- {child_node.reward + child_node.condition_value}'
                tree.create_node(f'{full_child_name}({child_node.visit_count},{child_node.value():.2f}{success_rate}){bug}{terminal}', child_name, parent_name)
                tree = create_children_nodes(tree, child_node, child_name)
            elif print_non_expanded:
                tree.create_node(f'{full_child_name}(unexpanded)', child_name, parent_name)
        return tree

    tree = Tree()
    root = extra_info['root']
    tree.create_node(f'0. ({root.visit_count},{root.value():.2f})', '')
    tree = create_children_nodes(tree, root, '')
    
    # 生成树的字符串表示
    tree_string = tree.show(stdout=False)
    if return_tree:
        return tree
    elif return_string:
        return tree_string
    else:
        print(tree_string)

def save_results(save_path, best_code_rollout, highest_value, extra_info, best_condition, best_incorrect_output, highest_value_info, solution_tree, highest_condition_length):
    """
    Save results of the GIF-MCTS for code generation to file.
    """
    tree_out_dir = os.path.join(save_path, "tree")
    create_directory(tree_out_dir)
    
    best_incorrect_output = str(best_incorrect_output)
    if best_incorrect_output.startswith('`') and best_incorrect_output.endswith('`'):
        best_incorrect_output = best_incorrect_output[1:-1]
    else:
        best_incorrect_output = best_incorrect_output

    with open(os.path.join(save_path, 'generator_best_code_rollout.py'), 'w') as f:
        f.write(best_code_rollout)
    with open(os.path.join(save_path, 'generator_best_condition.py'), 'w') as f:
        f.write(best_condition)
    with open(os.path.join(save_path, 'generator_best_incorrect_output.py'), 'w') as f:
        f.write(best_incorrect_output)
    with open(os.path.join(save_path, 'generator_highest_value_info.txt'), 'w') as f:
        f.write(highest_value_info)
    with open(os.path.join(save_path, 'generator_solution_tree.txt'), 'w') as f:
        f.write(solution_tree)
    with open(os.path.join(save_path, 'generator_highest_condition_length.txt'), 'w') as f:
        f.write(str(highest_condition_length))
        
    root = extra_info['root']
    mcts_state = {
        'generator_best_code_rollout': best_code_rollout,           #最佳代码段（历史项目原因舍弃）
        'generator_highest_value': highest_value,                   #深度优先价值最高节点
        'generator_extra_info': extra_info,                         #额外节点
        'generator_best_condition': best_condition,                 #最佳一致输出特性条件
        'generator_best_incorrect_output': best_incorrect_output,   # generator产生的最佳负面输出
        'generator_highest_value_info': highest_value_info,         #最后执行路径中generate操作数量占总输出的数量
        'highest_condition_length': highest_condition_length        #能处理到最深最优参考输出
    }

    save_tree(tree_out_dir, root, prefix='', save_python_files=False, mcts_state=mcts_state)
# 配置Failgen运行参数
class GIF_MCTS_GENERATOR():
    def __init__(self,
                 mcts_params,
                 simulator,
                 node_length,
                 ucb_c,
                 discount,
                 max_actions,
                 eps,
                 v_g_new_init,
                 g_counts_init,
                 v_i_new_init,
                 i_counts_init,
                 max_generate_depth,
                 max_fix_chain_length=3,
                 logger=DEFAULT_LOGGER,
                 save_path="results/SWE-bench-Live/RQ_train_predata_1-10_subject_1-100_1_generator_test",
                 allow_generate=True,
                 allow_improve=True,
                ):
        """
        Monte Carlo Tree Search assuming determinstic dynamics with a Surrogate simulator of the
        coding process with an LLM.
        
        simulator: object
            Instance of [class to be defined]
        ucb_c:
            Constantused in the UCB1 formula for trees
            UCB(s,a) = Q(s,a) + ucb_c*sqrt(log N(s,a)/(\sum_b N(s,b)))
        discount:
            discoung factor gamma of the MDP.
        max_actions: int
            Number of actions to be taken at most from the the leaf node to the end of a rollout.
          v_new: float in (-1,1)
            What is default value for unexplored actions in the p-UCT formula. Higher is more optimistic and 
            increases exploration, but decreases the influence of the prior in the first few decisions.
            Suggested values: 0, 0.5 or 1.
        """
        self.mcts_params = mcts_params
        self.simulator = simulator
        self.Vg_predictor = ValuePredictor(c=g_counts_init)
        self.Vi_predictor = ValuePredictor(c=i_counts_init)
        self.node_length = node_length # 新增代码行行数
        self.n_nodes = 0    # now_nodes
        self.ucb_c = ucb_c
        self.discount = discount
        self.max_actions = max_actions
        self.eps = eps
        self.max_fix_chain_length = max_fix_chain_length
        self.max_generate_depth = max_generate_depth
        # Generate an array of evenly spaced values for the bug value
        # The index represents the number of fixes left, so these go from 0 (no fixes left) to 0.99 (max_fix_chain_length fixes left)
        self.bug_values = np.linspace(0.0, 0.99, max_fix_chain_length+1) if max_fix_chain_length > 0 else [0.0]
        
        # Init prior values for generate and fix actions
        self.v_g_sum = v_g_new_init*g_counts_init
        self.g_count = g_counts_init
        self.v_g_stats = []
        
        self.v_i_sum = v_i_new_init*i_counts_init
        self.i_count = i_counts_init
        self.v_i_stats = []
        
        self.max_value = 1.0
        
        self.allow_generate = allow_generate # Used to disable the generate action for ablation
        self.allow_improve = allow_improve # Used to disable the improve action for ablation

        self.logger = logger
        # self.logger.info("Allow generate: ", self.allow_generate)
        # self.logger.info("Allow improve: ", self.allow_improve)
        self.save_path = save_path.replace("discriminator", "generator")
        create_directory(self.save_path)
        self.max_gen_depth = 0          # 搜索路径中generate的次数
        self.max_gen_depth_count = 0    # max_gen_depth连续出现的次数

        # 初始化根节点
        self.root = CodeStateNode_GENERATOR(logger=self.logger, allow_generate=self.allow_generate, allow_improve=self.allow_improve)
        self.root.initial_actions = ['g1'] # explicitly mask out the feedback action 'f1' at the root node (nothing to refine)
        self.n_nodes = 0
        self.root.expand_generator_node(
            node_code = '',
            reward = 0,
            condition_value = 0,
            done = 0, 
            node_length = self.node_length, # this is wrong, but let's go with it for the time being
            ancestors_length = 0,
            ancestors_code = '',
            full_code = '',
            extra_info={'bug':False, 'fixes_left':self.max_fix_chain_length, 'error_information': None},
            node_id=self.n_nodes,
            action_type='root',
            total_generator_condition_length=self.simulator.in_outs_len,
            now_generator_condition_length=0,
            generator_condition='',
            generator_incorrect_output='',
            ancestors_generator_conditions='',
            depth=0
        )
        self.n_nodes += 1
        self.root.visit_count += 1
                
        self.logger.debug('v_g_sum', self.v_g_sum)
        self.logger.debug('g_count', self.g_count)
        self.logger.debug('v_i_sum', self.v_i_sum)
        self.logger.debug('i_count', self.i_count)
            
        self.highest_value = 0
        self.value_list = []
        self.best_code_rollout = ''
        self.best_node = None
        self.best_condition = ''
        self.best_incorrect_output = ''
        self.highest_condition_length = -1
        self.max_tree_depth = 0  
    def run(self, num_simulations, verbose=True):
        """
        Runs num_simulations searches starting from the root node corresponding to the internal
        state of the simulator given during initialization.
        Returns the root node and an extra_info dictionary.
        
        num_simulations: int
            Number of simulations to run

        """
        root = self.root      
        solution_tree = get_print_tree({'root': self.root}, print_non_expanded=False)
        for n in range(num_simulations):
            ### Start of a simulation/search ###
            self.logger.info("Generator Simulation %d started."%(n+1))
            state_node = root
            search_path = [state_node]
            current_tree_depth = 0
            expanded_next_state_node = state_node
            ### Selection phase until leaf node is reached ###
            new_transition = False # leaf node iff state_node is terminal or reached through new transition
            while not new_transition:
                current_tree_depth += 1
                # Select
                action, action_type, next_state_node, new_transition, current_gen_depth = self.select(state_node, search_path)
                if new_transition:
                    self.logger.info('n =', n, 'selected new action', action, 'at depth', current_tree_depth)
                else:
                    self.logger.info('n =', n, 'selected a =', action, 'at depth', current_tree_depth)
                if current_gen_depth > self.max_generate_depth:
                    break
                # print("Current tree depth: ", current_tree_depth)
                # print("Action selected: ", action)
                # print("New transition: ", new_transition)
                # print("Child node terminal: ", next_state_node.terminal)
                
                if next_state_node.terminal or new_transition:
                    # Exit from the search when a terminal node or a new node is encountered
                    break
                else:
                    search_path.append(next_state_node) 
                    state_node = next_state_node
            # 如果当前 generate 深度超出限制，则跳过
            if current_gen_depth > self.max_generate_depth:
                self.logger.info("当前 generate 深度超出限制，跳过")
                continue
            ### Expansion and value prediction of the leaf node ###
            self.logger.info("Expansion and value simulation phase started")
            
            # Expand and simulate value
            expanded_next_state_node, value, value_plus_reward, code_rollout, new_condition, new_incorrect_output = self.expand_and_simulate_value(next_state_node, state_node, action_type, self.highest_value, self.best_code_rollout, self.best_condition, search_path)
            search_path.append(expanded_next_state_node) 
            self.value_list.append(value_plus_reward)
            
            # Update value predictor
            self.update_value_predictor(value_plus_reward, state_node, action_type)

            # Dynamically update the global value statistics
            if action_type == 'generate':
                self.v_g_sum += value_plus_reward
                self.g_count += 1
                self.logger.debug('v_g_sum', self.v_g_sum)
                self.logger.debug('g_count', self.g_count)
                self.logger.debug('self.Vg_predictor.n', self.Vg_predictor.n)
                self.logger.debug('self.Vg_predictor.lr', self.Vg_predictor.lr)
            elif action_type == 'fix':
                self.v_f_sum += value_plus_reward
                self.f_count += 1
                self.logger.debug('v_f_sum', self.v_f_sum)
                self.logger.debug('f_count', self.f_count)
                self.logger.debug('self.Vf_predictor.n', self.Vf_predictor.n)
                self.logger.debug('self.Vf_predictor.lr', self.Vf_predictor.lr)
            else:
                self.v_i_sum += value_plus_reward
                self.i_count += 1
                self.logger.debug('v_i_sum', self.v_i_sum)
                self.logger.debug('i_count', self.i_count)
                self.logger.debug('self.Vi_predictor.n', self.Vi_predictor.n)
                self.logger.debug('self.Vi_predictor.lr', self.Vi_predictor.lr)

            # 优先选择价值高层数深的节点
            if (value_plus_reward >= self.highest_value and expanded_next_state_node.now_generator_condition_length >= self.highest_condition_length) or self.best_condition == '':
                self.highest_value = value_plus_reward
                self.best_node = expanded_next_state_node
                self.best_condition = new_condition
                self.best_incorrect_output = new_incorrect_output
                self.highest_condition_length = expanded_next_state_node.now_generator_condition_length

            # 最高价值和对应的测试输出长度如果达到阈值
            if self.highest_value == self.max_value and self.highest_condition_length >= self.max_generate_depth:
                self.logger.info("Correct solution found!")
                self.logger.info('Value: ', value)
                self.max_tree_depth = max(self.max_tree_depth, current_tree_depth)
                extra_info = {
                    "max_tree_depth": self.max_tree_depth,
                    "value_list": self.value_list,
                    "root":self.root,
                    "v_g_stats":self.v_g_stats,
                    "v_i_stats":self.v_i_stats
                }
                ### Backpropagation of the leaf node value along the seach_path ###
                self.logger.info("Backpropagation phase started")
                
                if expanded_next_state_node.bug:
                    self.logger.info("Not backpropagating value because of bug")
                    self.backprop(search_path, value, visit_only=True)
                else:
                    self.backprop(search_path, value)
                
                self.check_for_bugs(state_node, expanded_next_state_node)
                if self.save_path is not None:
                    self.logger.info("Saving tree to file")
                    save_results(self.save_path, self.best_code_rollout, self.highest_value, extra_info, self.best_condition, self.best_incorrect_output, str(expanded_next_state_node.now_generator_condition_length) + "/" + str(self.simulator.in_outs_len), get_print_tree({'root': self.root}, print_non_expanded=False), self.highest_condition_length)

                return self.highest_value, extra_info, self.best_node, self.best_condition, self.best_incorrect_output, str(expanded_next_state_node.now_generator_condition_length) + "/" + str(self.simulator.in_outs_len), get_print_tree({'root': self.root}, print_non_expanded=False)
                
            ### Backpropagation of the leaf node value along the seach_path ###
            self.logger.info("Backpropagation phase started")
            
            if expanded_next_state_node.bug:
                self.logger.info("Not backpropagating value because of bug")
                self.backprop(search_path, value, visit_only=True)
            else:
                self.backprop(search_path, value)
            
            self.check_for_bugs(state_node, expanded_next_state_node)
            # Tried this, but the visit statistics did not get normalized correctly (node value ended up > 1)
            
            self.max_tree_depth = max(self.max_tree_depth, current_tree_depth)
            print_tree({'root': self.root}, logger=self.logger, print_non_expanded=False)
            solution_tree = get_print_tree({'root': self.root}, print_non_expanded=False)
            # print("Simulation %d done."%(n+1))
            # Backup to file
            if self.save_path is not None:
                extra_info = {
                    "max_tree_depth": self.max_tree_depth,
                    "value_list": self.value_list,
                    "root":self.root,
                    "v_g_stats":self.v_g_stats,
                    "v_i_stats":self.v_i_stats
                }
                self.logger.info("Saving tree to file")
                save_results(self.save_path, self.best_code_rollout, self.highest_value, extra_info, self.best_condition, self.best_incorrect_output, str(expanded_next_state_node.now_generator_condition_length) + "/" + str(self.simulator.in_outs_len), solution_tree, self.highest_condition_length)

        extra_info = {
            "max_tree_depth": self.max_tree_depth,
            "value_list": self.value_list,
            "root":self.root,
            "v_g_stats":self.v_g_stats,
            "v_i_stats":self.v_i_stats
        }
        
        return self.highest_value, extra_info, self.best_node, self.best_condition, self.best_incorrect_output, str(expanded_next_state_node.now_generator_condition_length) + "/" + str(self.simulator.in_outs_len), solution_tree
    
    def check_for_bugs(self, parent, child):
        """
        Given a parent and a child node, check whether the parent is bugged. 
        
        If the parent is bugged and the child didn't solve the bug, set the 
        parent's value to 0 and make it a terminal node.
        
        If the child solved the bug, set the bug=False and the parent value equal to
        the child value.
        
        We assume that the child is expanded.
        """
        assert child.expanded == True, "Child node should be expanded!"
        
        if parent.bug:
            self.logger.info("Original parent value", parent.value())
            # if child.value()==0.0 or child.bug: # Child could potentially have solved the bug but still have value 0
            if child.bug and child.extra_info['fixes_left'] == 0:
                self.logger.warn(f'Child {child.node_id} did not solve bug with the available fixes, do not expand parent {parent.node_id} further')
                self.logger.debug(f'Parent action type: {parent.action_type}')
                # Traverse the tree upwards and set all parents to terminal until we reach a parent that wasn't a "fix" action
                while parent is not None and parent.action_type[0] == 'f':
                    self.logger.debug(f'Parent {parent.node_id} is a fix action, setting to terminal')
                    parent.value_sum = 0
                    parent.terminal = True
                    parent = parent.parent
                    self.logger.debug(f'Parent action type: {parent.action_type}')
                self.logger.debug(f'Parent {parent.node_id} is not a fix action, setting to terminal and ending propagation')
                parent.value_sum = 0
                parent.terminal = True
                
            elif child.bug:
                self.logger.info(f'Child {child.node_id} did not solve bug, but has fixes left, setting parent {parent.node_id} to child value {child.value()}')
                self.logger.debug(f'Parent action type: {parent.action_type}')
                # Traverse the tree upwards and set all parents value sum to the bug value until we reach a parent that wasn't a "fix" action
                while parent is not None and parent.action_type[0] == 'f':
                    self.logger.debug(f'Parent {parent.node_id} is a fix action, setting to bug value {self.bug_values[child.extra_info["fixes_left"]]}')
                    parent.value_sum = self.bug_values[child.extra_info['fixes_left']]*parent.visit_count
                    parent.bug = False
                    parent = parent.parent
                    self.logger.debug(f'Parent action type: {parent.action_type}')
                    
                self.logger.debug(f'Parent {parent.node_id} is not a fix action, setting to bug value {self.bug_values[child.extra_info["fixes_left"]]} and ending propagation')
                parent.value_sum = self.bug_values[child.extra_info['fixes_left']]*parent.visit_count
                parent.bug = False
                
            elif not child.bug:
                parent.bug = False
                parent.value_sum = child.value()*parent.visit_count
                self.logger.info(f'Child {child.node_id} solved bug of parent {parent.node_id} (new value: {child.value()})')
                while parent is not None and parent.action_type[0] == 'f':
                    self.logger.debug(f'Parent {parent.node_id} is a fix action, setting to child value {child.value()}')
                    parent.value_sum = child.value()*parent.visit_count
                    parent = parent.parent
                    self.logger.debug(f'Parent action type: {parent.action_type}')
                self.logger.debug(f'Parent {parent.node_id} is not a fix action, setting to child value {child.value()} and ending propagation')
                parent.value_sum = child.value()*parent.visit_count
        else:
            self.logger.info("Parent.bug", parent.bug)
            self.logger.info("Child value", child.value())
            self.logger.info("Child fixes left", child.extra_info['fixes_left'])
            self.logger.info("Final parent value", parent.value())
                
    def ucb_score(self, parent, child):
        """
        The score for a node is based on its value, plus an exploration bonus.
        """
        exploration_term = self.ucb_c*np.sqrt(np.log(parent.visit_count)/(child.visit_count+self.eps))
        self.logger.debug('exploration_term', exploration_term)

        if child.visit_count > 0:
            # Mean value Q
            value_term = child.value()
            self.logger.debug(f'Value of {parent.node_id} -> {child.action} = {value_term:.4f} + {exploration_term:.4f} = {value_term + exploration_term:.4f}')
        else:
            # Logic for new actions
            if 'g' in child.action:
                action_type = 'generate'
            elif 'f' in child.action:
                action_type = 'fix'
            else:
                action_type = 'improve'
            
            # Count the number of actions of the same type present in the parent
            n_same_type = sum([1 for a in parent.children.keys() if action_type[0] in a]) - 1
            self.logger.debug('n_same_type', n_same_type)
            exploration_term = self.ucb_c*np.sqrt(np.log(parent.visit_count)/(n_same_type+self.eps))
            self.logger.debug('new exploration_term', exploration_term)
            
            v_L = self.get_local_value(parent, action_type) # can be v_g_L or v_f_L
            v_G = self.get_global_value(action_type) # can be v_g_G or v_f_G
            self.logger.debug('child.action',child.action)
            self.logger.debug('v_L: ', v_L)
            self.logger.debug('v_G: ', v_G)
            if action_type == 'generate':
                value_term = self.Vg_predictor.forward(v_G, v_L).item()
            elif action_type == 'fix':
                value_term = self.Vf_predictor.forward(v_G, v_L).item()
            else:
                value_term = self.Vi_predictor.forward(v_G, v_L).item()
                
            self.logger.debug('value_term: ', value_term)
            value_term = min(max(value_term, 0.0),1.0)
            self.logger.debug('value_term (in [0,1]): ', value_term)
            vl = f'{v_L:.4f}' if v_L is not None else 'None'
            vg = f'{v_G:.4f}' if v_G is not None else 'None'
            self.logger.info(f'Value of {parent.node_id} -> {child.action} = {value_term:.4f} + {exploration_term:.4f} = {value_term + exploration_term:.4f}, v_L: {vl}, v_G: {vg}')
            
        return value_term + exploration_term, value_term, exploration_term
    
    def update_value_predictor(self, value_plus_reward, state_node, action_type):
        v_L = self.get_local_value(state_node, action_type) # can be v_g_L or v_f_L
        v_G = self.get_global_value(action_type) # can be v_g_G or v_f_G
            
        if action_type == 'generate':
            v_pred, loss = self.Vg_predictor.update(v_G, v_L, value_plus_reward)
            self.v_g_stats.append((v_G, v_L, v_pred, value_plus_reward, loss))
        elif action_type == 'fix':
            v_pred, loss = self.Vf_predictor.update(v_G, v_L, value_plus_reward)
            self.v_f_stats.append((v_G, v_L, v_pred, value_plus_reward, loss))
        else:
            v_pred, loss = self.Vi_predictor.update(v_G, v_L, value_plus_reward)
            self.v_i_stats.append((v_G, v_L, v_pred, value_plus_reward, loss))
        
    def get_local_value(self, state_node, action_type):
        if action_type == 'generate':
            prefix = 'g'
        elif action_type == 'fix':
            prefix = 'f'
        else:
            prefix = 'i'
            
        # Compute v_L as the average value of visited 'generate/fix' child nodes
        v_L = 0
        n_L = 0
        # Loop over children
        for a in state_node.children.keys():
            # Filter for 'generate' children which have been visited (and thus expanded)
            if prefix in a and state_node.children[a].expanded:
                v_L += state_node.children[a].value() # accumulate value
                n_L += 1
                
        if n_L == 0:
            v_L = None # no entries
        else:
            v_L = v_L/n_L # average of generate/fix children's value

        return v_L

    def get_global_value(self, action_type):
        if action_type == 'generate':
            return self.v_g_sum/self.g_count
        elif action_type == 'fix':
            return self.v_f_sum/self.f_count
        else:
            return self.v_i_sum/self.i_count
    
    def select(self, state_node, search_path):
        """
        Select which action to take in the input node through the p-UCT formula.
        
        If the new state is already present in the list of children corresponding to 
        the transitions sampled in the past, then just select that node.
        
        Return:
         - action: selected action (str)
         - next_state_node: selected next state node (CodeStateNode instance)
         - new_transition: whether the next_state_node is new or has already been visited (bool)
        """
        ### Usual part to select which action to take ###
        actions = []
        ucb_values = []
        value_terms = []
        exploration_terms = []
        self.logger.info("state_node.children.items(): ", state_node.children.items())
        for action, child in state_node.children.items():
            U, V, E = self.ucb_score(state_node, child)
            
            actions.append(action)
            ucb_values.append(U)
            value_terms.append(V)
            exploration_terms.append(E)
        
        actions = np.array(actions, dtype=object)
        value_terms = np.array(value_terms)
        exploration_terms = np.array(exploration_terms)
        ucb_values = np.array(ucb_values)
        
        # Select best action (split ties by random sampling among best actions)
        max_U = ucb_values.max()
        mask = (ucb_values==max_U)
        best_actions = actions[mask]
        action = np.random.choice(best_actions)
        
        if 'g' in action:
            action_type = 'generate'
        elif 'f' in action:
            action_type = 'fix'
        else:
            action_type = 'improve'
        
        # Select corresponding next state node
        next_state_node = state_node.children[action]

        # For debugging, print everything if verbose
        # self.logger.info("actions: ", actions)
        # self.logger.info("value_terms: ", value_terms)
        # self.logger.info("exploration_terms: ", exploration_terms)
        # self.logger.info("ucb_values: ", ucb_values)
        # self.logger.info("max_U: ", max_U)
        # self.logger.info("mask: ", mask)
        self.logger.info("best_actions: ", best_actions)
        self.logger.info("Action selected: ", action)
        self.logger.info("Action type: ", action_type)

        current_gen_depth = sum(1 for n in search_path if n.action_type == 'generate')
        if action_type == 'generate':
            current_gen_depth = current_gen_depth + 1

        # Check if the next_state_node is a new node or has already been visited
        if next_state_node.visit_count != 0:
            new_transition = False # already visited
        else:
            new_transition = True # new node
            # 如果当前 generate 深度超出限制，则提前跳出，不拓展节点
            if current_gen_depth > self.max_generate_depth:
                return action, action_type, next_state_node, new_transition, current_gen_depth
            if not state_node.bug: # don't add extra actions to bugged nodes, only one single fix
                # If the action was a generate action, add a generate action, else, add a fix action
                # TODO don't add fix actions to force chain? Should be enforced by the not state_node.bug condition I think
                if action[0] == 'g' and not self.allow_generate:
                    # Avoid adding new generates at the root node
                    self.logger.info("Generate action not allowed, skipping")
                else:
                    new_action = f'{action[0]}{int(action[1:])+1}' # remove the 'g' or 'f' or 'i' in front, then cast to int and add 1
                    self.logger.info("New action added at the parent: ", new_action)
                    state_node.children[new_action] = CodeStateNode_GENERATOR(logger=self.logger, allow_generate=self.allow_generate, allow_improve=self.allow_improve)
                    state_node.children[new_action].action = new_action

        return action, action_type, next_state_node, new_transition, current_gen_depth
    
    def expand_and_simulate_value(self, next_state_node, state_node, action_type, highest_value, best_code_rollout, best_condition, search_path):
        
        first_new_l_lines, ancestors_code, full_program, new_length, ancestors_len, reward, done, value, extra_info, new_condition, new_incorrect_output = self.simulator.step(state_node, next_state_node, action_type, highest_value, best_code_rollout, best_condition, search_path)

        # 当处理一对输入输出对调用次数过多，停滞不前很久没有新的generate操作时，强制全部节点进入下一个输入输出对。
        if action_type == "generate":
            max_gen_depth = sum(1 for node in search_path if node.action_type == 'generate') + 1
        else:
            max_gen_depth = sum(1 for node in search_path if node.action_type == 'generate')
        if max_gen_depth < self.max_gen_depth:
            self.max_gen_depth_count =  self.max_gen_depth_count + 3
        elif max_gen_depth == self.max_gen_depth:
            self.max_gen_depth_count =  self.max_gen_depth_count + 1
        elif max_gen_depth > self.max_gen_depth:
            self.max_gen_depth = max_gen_depth
            self.max_gen_depth_count = 1

        if self.max_gen_depth_count >= 10:
            allow_forced_generate = True
        else:
            allow_forced_generate = False

        # Expand the new_state_node
        self.logger.info("new_length: ", new_length)
        self.logger.info("reward: ", reward)
        self.logger.info("done: ", done)
        self.logger.info("value: ", value)
        
        # If child didn't fix the bug of the parent AND the action was a fix action, decrease the number of fixes left
        if extra_info['bug'] and action_type == 'fix':
            extra_info['fixes_left'] = state_node.extra_info['fixes_left'] - 1
        else:
            extra_info['fixes_left'] = self.max_fix_chain_length

        assert extra_info['fixes_left'] >= 0, "Fixes left should be >= 0"
        self.logger.debug('Fixes left:', extra_info['fixes_left'])
        
        if extra_info['bug']:
            self.logger.info("Bug found, fixes left: ", extra_info['fixes_left'], "bug value: ", self.bug_values[extra_info['fixes_left']])
        self.logger.info('ancestors_code：', ancestors_code)
        next_state_node.expand_generator_node(
            first_new_l_lines, 
            reward, 
            value,
            done, 
            new_length, 
            ancestors_len,
            ancestors_code,
            full_program,
            state_node.now_generator_condition_length + new_length,
            new_condition,
            new_incorrect_output,
            ancestors_generator_conditions=state_node.generator_condition,
            action_type=action_type,
            total_generator_condition_length=self.simulator.in_outs_len,
            extra_info=extra_info,
            node_id=self.n_nodes,
            bug_value=self.bug_values[extra_info['fixes_left']],
            forced_generate = allow_forced_generate
        )
        self.n_nodes += 1
        next_state_node.parent = state_node
        
        code_rollout = full_program
        next_state_node.full_code_value = value + reward
        self.logger.info('value + reward =', value + reward, 'bug:', extra_info['bug'])
        return next_state_node, value, value+reward, code_rollout, new_condition, new_incorrect_output
    
    def backprop(self, search_path, value, visit_only=False):
        """
        Update the value sum and visit count of all state nodes along the search path. 
        """
        # How the chain of values and Q-values works
        # Q_{T-2} = r_{T-2} + \gamma V_{T-1} -> V_{T-1} = Q_{T-1} -> Q_{T-1} = r_{T-1} + \gamma V_T -> v_T
        for node in reversed(search_path):
            node.value_sum += node.value() if visit_only else value
            node.visit_count += 1
            value = node.reward + self.discount * value # actually a Q-value