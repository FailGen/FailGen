from mloggers import ConsoleLogger, LogLevel
DEFAULT_LOGGER = ConsoleLogger(LogLevel.INFO)

class CodeStateNode_DISCRIMINATOR():
    def __init__(self, logger=DEFAULT_LOGGER, allow_generate=True, allow_improve=True):
        assert allow_generate or allow_improve, "At least one of the actions should be allowed"
        self.visit_count = 0
        self.value_sum = 0
        self.parent = None
        self.children = {}
        self.reward = 0                         # 全部outputs测试完了，才会赋值
        self.expanded = False                    # 有没有被拓展
        self.terminal = False                   
        # self.initial_actions = ['g1', 'f1'] # generate and fix
        self.initial_actions = []

        # self.initial_actions.append('g1') if allow_generate else None
        # self.initial_actions.append('i1') if allow_improve else None

        self.node_code = None
        self.ancestors_code = None
        self.total_code = None # it's not a full program, but just the program so far
        self.full_code = None
        self.full_code_value = None
        self.node_id = None
        
        self.node_length = None
        self.ancestors_length = None
        self.tot_length = None
        self.bug = False

        self.logger = logger
        self.allow_generate = allow_generate
        self.allow_improve = allow_improve

        # discriminator_condition
        self.condition_value = 0                            # 每次测试一个output，就立刻会赋值
        self.total_discriminator_condition_length = 0       # 要分析的consistent_output的总数量
        self.add_discriminator_condition_length = 1         # 每次要分析的consistent_output数量
        self.now_discriminator_condition_length = 0         # 当前分析到的consistent_output数量
        self.discriminator_condition = None                 # 当前分析出来的condition语句
        self.ancestors_discriminator_conditions = None      # 祖先累积出来的condition语句
        self.selected_incorrect_output = False              # 曾经是否选过错误输出
        self.fixed_selected_incorrect_output = False        # 是否修复了导致选择错误输出的discriminator_condition
        self.selected_output = None                         # 选择的是哪个输出 在calculator_discriminator_reward文件中设置
        self.generator_node = None                          # 要处理的incorrect output对应的generator节点
        # self.can_be_expanded = False                      # 当首次遇到奖励值不为1时，设置为true，表示可以进行下一步拓展


    def value(self):
        if self.visit_count == 0:
            return 0
        return self.value_sum / self.visit_count 
    
    # 拓展鉴别器节点
    def expand_discriminator_node(
        self, 
        node_code, 
        reward,
        condition_value,
        done, 
        node_length, 
        ancestors_length,
        ancestors_code,
        full_code,
        now_discriminator_condition_length,
        discriminator_condition,
        ancestors_discriminator_conditions,
        action_type,
        total_discriminator_condition_length,
        extra_info=None,
        node_id=None,
        bug_value=0.99,
        forced_generate=False
    ):
        self.now_discriminator_condition_length = now_discriminator_condition_length
        self.discriminator_condition = discriminator_condition
        self.total_discriminator_condition_length = total_discriminator_condition_length
        self.ancestors_discriminator_conditions = ancestors_discriminator_conditions
        self.expanded = True
        self.node_id = node_id
        self.action_type = action_type
        
        # self.logger.info("Terminal node: ", done)
        self.node_code = node_code
        self.ancestors_code = ancestors_code
        self.total_code = ancestors_code+'\n'+node_code
        self.full_code = full_code
        
        self.reward = reward
        self.condition_value = condition_value
        self.terminal = done
        self.node_length = node_length
        self.ancestors_length = ancestors_length
        self.tot_length = node_length + ancestors_length
        self.extra_info = extra_info
        self.bug = extra_info['bug']
        
        """
            1、如果新生成的condition的reward是0，则initial_actions只有ipmprove
            2、如果新生成的condition的reward是1并且self.selected_incorrect_output = True && self.fixed_selected_incorrect_output = True，则只有generate
        """
        # 方案1
        if action_type == 'root':
            self.initial_actions = ['g1']
        elif (self.condition_value + self.reward) != 1:
            self.initial_actions = ['i1']
        elif (self.condition_value + self.reward) == 1:
            # self.initial_actions = ['g1', 'i1']           # 正常应该同时拓展generate和improve子节点
            self.initial_actions = ['g1']                   # 为了加快搜索速度，剔除improve操作

        # 多次处理同一对输入输出时，需要强制进入下一对输入输出对
        if forced_generate and 'g1' not in self.initial_actions:
            self.initial_actions.append('g1')
            
        # 方案2（在方案1的基础上进行优化）
        # if action_type == 'root':
        #     self.initial_actions = ['g1']
        # elif (self.condition_value + self.reward) != 1:
        #     self.selected_incorrect_output = True
        #     self.initial_actions = ['i1']
        # elif self.parent != None and self.parent.selected_incorrect_output == True and (self.condition_value + self.reward) == 1:
        #     self.fixed_selected_incorrect_output = True
        #     # self.initial_actions = ['g1', 'i1']           # 正常应该同时拓展generate和improve子节点
        #     self.initial_actions = ['g1']                   # 为了加快搜索速度，剔除improve操作

        if not done or (self.condition_value + self.reward) != 1: # 处理完全部in-out-pairs后，如果得分不为1，则需要继续寻找最优解。
            for action in self.initial_actions:
                self.children[action] = CodeStateNode_DISCRIMINATOR(logger=self.logger, allow_generate=self.allow_generate, allow_improve=self.allow_improve)
                self.children[action].action = action
                self.logger.info("self.children[action].action: ", self.children[action].action)