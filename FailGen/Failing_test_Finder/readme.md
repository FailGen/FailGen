# 环境配置详细参考下面的链接
https://github.com/nicoladainese96/code-world-models
# 使用方法
设置api_key
./openai/openai_key
./openai/openai_log
# 设置数据集
./data/PreExperiment_CodeForce_Subject_1-24/train_mcts_condition.json
# 设置提词
./data/prompt/**
# 分析结果
./results/apps/**
# 设置关键训练参数
设置模型需要在各个get_model_response.py里修改deepseek-r1-distill-qwen-7b/deepseek-v3/deepseek-r1
./src/experiments/run_mcts_apps_all_prob.py 
    budget=100,                 # 调用大模型的次数，用完程序就终止
    test_loc="data/PreExperiment_CodeForce_Subject_1-24/train_mcts_condition.json",
    save_dir="results/apps/RQ_train_predata_1-1000_subject_1-100_1_discriminator", # 鉴别器的结果保存
./src/mcts/gif_mcts/simulators/simulator_apps_discriminator.py
    solution_tree = self.generator_mcts.run(num_simulations=100) # 调用大模型的次数，用完程序就终止
./src/apps/generate_solutions_gif_mcts_discriminator.py
    save_dir="results/apps/RQ_train_predata_1-1000_subject_1-100_1_discriminator", # 鉴别器的结果保存
当前mcts每次只处理一个参考输出（当前处理的是每个subject生成10个对应的高质量测试输入，每次处理10个还是比较合理的），后续测试输入和参考输出增加，可以提升mcts每次处理的参考输出次数，需要修改的地方挺多的，需要结合多处代码修改。
# 设置生成condition要用的consistent_output数据集
self.ins, self.outs = self.load_consistent_input_output(self.prob_path)
# 运行脚本
1、获取filter_condition
./src/experiments/run_mcts_apps_all_prob.py   # 文件开头有整个程序处理流程说明和运行指导
2、获取faiing_test_case
./data/find_failing_test_by_condition.py      
source_file_path_list用来设置要分析的数据
3、分析过滤出来的output中的correct_output率（RQ2实验）
./data/CodeForce/test/analyze_output_by_three_strategy.py

Code completion failed with error list index out of range(一般是这个subjects没有一致参考输出)
# 需要修改文件路径或者参数的文件（每个文件需要具体改动的地方用了”配置Failgen运行参数“标记，每个数据集需要改动一次数据集路径，一套调用上线策略需要需改一次多个文件的调用上线，运行四种mcts策略需要四次改动discriminator和generator这两个保存目录名）
mcts(miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src)
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/experiments/run_mcts_apps_all_prob.py(设置好code_block_length，每次处理多少参考输出)
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/apps/generate_solutions_gif_mcts_discriminator.py
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/mcts/gif_mcts/simulators/get_negative_example_by_ground_truth_passing_tests.py(文件路径和调用大模型次数)
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/mcts/gif_mcts/simulators/simulator_apps_discriminator.py(重点修改generator的调用次数)
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/mcts/gif_mcts/simulators/simulator_apps_generator.py
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/mcts/gif_mcts/gif_mcts_discriminator.py
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/mcts/gif_mcts/gif_mcts_generator.py
find_failing_test
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/find_failing_test_by_condition.py
RQ2(执行这几个文件就行)
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/RQ_train_predata_1-10_subject_1-100_1/test/RQ2_analyze_output_by_three_strategy.py
    miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/RQ_train_predata_1-10_subject_1-100_1/test/RQ2_calculate_precision.py


