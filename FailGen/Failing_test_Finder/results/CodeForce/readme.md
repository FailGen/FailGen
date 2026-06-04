dual mcts:
4和17没有discriminator_best_condition =》 直接把整个completion作为condition
Code completion failed with error The read operation timed out =>重试即可，短时间调用太频繁了
With_ground_truth_passing_tests_mcts没有incorrect output    =》生成的程序及其输出不满足条件
With_random_negative_samples_mcts没有incorrect output       =》程序运行突变的输入超时或者报错

discriminator_best_code_rollout.py为空是正常的，固定返回""
Wthout_negative_sample_mcts_discriminator/0/generator_best_incorrect_output.py为空是正常的，固定返回""
