Task_0xx/:
question.txt: 问题描述+input格式说明+output格式说明+input和output的例子
buggy_solutions.txt: 实际可能有缺陷的代码（即待分析代码程序，有些subject的buggy_solutions沿用了预实验的buggy_solutions，因为这一步是要找有缺陷的代码程序，不一定非要从当前实验生成的那10个程序里面找）
correct_solutions.txt: 正确参考代码

analze_experiment-functional_results.py：分析不一致性和错误率的关系（探索可行性实验，不重要可舍弃）
copy_tasks.py: 给Task_001复制多个副本（不重要可舍弃）

RQ2实验：
RQ2_analyze_output_by_three_strategy.py（用三种策略过滤出correct_outout）
generic_equal.py（判断输出是否相等）
./data/CodeForce/test/experiment-functional_results/mutaion_consistent_output.py（对正确输出随机突变）