from mloggers import ConsoleLogger, LogLevel
DEFAULT_LOGGER = ConsoleLogger(LogLevel.INFO)

class CodeStateNode_GENERATOR():
    def __init__(self, logger=DEFAULT_LOGGER, allow_generate=True, allow_improve=True):
        assert allow_generate or allow_improve, "At least one of the actions should be allowed"
        self.visit_count = 0
        self.value_sum = 0
        self.parent = None
        self.children = {}
        self.reward = 0     # 全部outputs测试完了，才会赋值
        self.expanded = False
        self.terminal = False
        self.initial_actions = []

        self.node_code = None
        self.ancestors_code = None
        self.total_code = None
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

        # generator_condition
        self.condition_value = 0
        self.total_generator_condition_length = None
        self.add_generator_condition_length = 1
        self.now_generator_condition_length = None
        self.generator_conditions = None
        self.generator_incorrect_output = None
        self.ancestors_generator_conditions = None
        self.ancestors_generator_incorrect_outputs = None
        self.selected_correct_output = False                    # 在calculator_discriminator_reward文件中设置
        self.fixed_selected_correct_output = False
        self.selected_output = None
        self.discriminator_node = None

        # depth 字段，记录从根节点开始的 generate 动作次数
        self.depth = 0

    def value(self):
        if self.visit_count == 0:
            return 0
        return self.value_sum / self.visit_count

    def expand_generator_node(
        self,
        node_code,
        reward,
        condition_value,
        done,
        node_length,
        ancestors_length,
        ancestors_code,
        full_code,
        now_generator_condition_length,
        generator_condition,
        generator_incorrect_output,
        ancestors_generator_conditions,
        action_type,
        total_generator_condition_length,
        extra_info=None,
        node_id=None,
        bug_value=0.99,
        depth=0,
        forced_generate=False
    ):
        self.now_generator_condition_length = now_generator_condition_length
        self.generator_condition = generator_condition
        self.total_generator_condition_length = total_generator_condition_length
        self.ancestors_generator_conditions = ancestors_generator_conditions

        self.expanded = True
        self.node_id = node_id
        self.action_type = action_type
        self.depth = depth

        # self.logger.info("Terminal node: ", done)
        self.node_code = node_code
        self.ancestors_code = ancestors_code
        self.total_code = ancestors_code + '\n' + node_code
        self.full_code = full_code
        
        self.reward = reward
        self.condition_value = condition_value  # 修复：原代码末尾误用了不存在的 self.generator_condition_value
        self.terminal = done
        self.node_length = node_length
        self.ancestors_length = ancestors_length
        self.tot_length = node_length + ancestors_length
        self.extra_info = extra_info
        self.bug = extra_info['bug']

        # 设置 initial_actions
        if action_type == 'root':
            self.initial_actions = ['g1']
        elif (self.condition_value + self.reward) != 1:
            # 当前条件未成功，需要 improve
            self.initial_actions = ['i1']
        elif (self.condition_value + self.reward) == 1:
            # 当前条件成功，继续 generate 下一个
            self.initial_actions = ['g1']

        if forced_generate and 'g1' not in self.initial_actions:
            self.initial_actions.append('g1')

        # 修复：原代码此处误写为 self.generator_condition_value，正确属性名为 self.condition_value
        if not done or (self.condition_value + self.reward) != 1:
            for action in self.initial_actions:
                self.children[action] = CodeStateNode_GENERATOR(
                    logger=self.logger,
                    allow_generate=self.allow_generate,
                    allow_improve=self.allow_improve
                )
                self.children[action].action = action
                self.logger.info("self.children[action].action: ", self.children[action].action)