## FailGen使用方法
    1、先运行Reference_output_generator获取参考程序和一致输出: ./Reference_output_generator/README.md
    2、再运行Failing_test_Finder获取fliter condition和failing testcase: ./Failing_test_Finder/README.md

待做
RQ1:
整个流程运行4遍(先跑一遍)
构建测试集，用于评估生成参考程序的质量（10次都不通过取通过率最高的参考程序）
RQ2:
RQ1每次运行完一次，统计一次RQ2中的3个指标
RQ3:
RQ1每次运行完一次，统计一次RQ3中的7个指标
数据收集：
100个Codeforces subject
100个SWE subject、指定infilling function来生成参考程序, 可能需要人工配合设计测试输入，

各个阶段使用大模型情况：
RQ_train_predata_1-10_subject_1-100_1（舍弃）
    生成参考程序和参考输出：100个subject用的deepseek-v3
    四个mcts：前20个subject用的都是deepseek-v3
    寻找四个mcts实验对应的failing test：前20个用的全是deepseek-v3

## 运行脚本
## 预处理（收集构建数据集并验证）
miniconda3/SWE-bench/FailGen/FailGen/DataSet/CodeForces/check_correct_code_and_test_case.py
## 第一阶段（收集参考输出和参考程序，人工验证参考程序看提词和cache，验证参考输出直接看结果）
miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator/CodeForces/run.py
## 第二阶段（收集四种mcts的过滤条件，人工验证直接看结果）
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/experiments/run_mcts_apps_all_prob.py
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/mcts/gif_mcts/gif_mcts_generator.py
## 第三阶段（收集RQ1、RQ2、RQ3的最终结果，人工验证直接看结果）
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/find_failing_test_by_condition.py(用第二阶段的过滤条件过滤参考输出)
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/RQ_train_predata_1-10_subject_1-100_1/test/RQ2_analyze_output_by_three_strategy.py（RQ2）

## 待做
1、find_failing_test_by_condition种需要新增RQ1的那几个指标，每2.5个输入作为RQ1的一次实验。=>完成
2、优化第一阶段的提词。 =》 完成
3、检验原始数据的correct code和 test_case的正确性，每个subject只要检查一个test case即可，检查好后把这个xlsx文件全部用到的地方都更新一下，更新好后重新处理第一阶段同样出错的subject（把json文件里失败的subject删除重新运行即可） =》完成
4、读论文 =》
5、第一阶段生成参考程序时加入预构建测试集来筛选过滤低质量参考程序（token消耗太多并且满足条件的参考程序太少，性价比不高，暂时不做）=》暂时不做
6、第二阶段的其他三个对比试验新增保存incorrect_output数据 =》已完成
7、项目中有多处同一份数据和运行参数复制粘贴用在不同的地方，造成麻烦，待完善 =》 暂时保持原状，改起来也麻烦，主要是xlsx数据集文件，100个Task_1-100子文件夹，第一阶段的结果文件，自动化运行代码的代码部分
8、r1、v3、7b的调用方式不同，7b出现问题 => 已解决
9、准备SWE-bench-Live数据集、不太好做，测试输入不好得到，正确输出也需要运行项目后得到，根本无法自动化运行项目得到，只能人工提前准备好第一阶段的数据。第一阶段最多生成参考程序，测试输入人工提前准备好，然后，人工运行项目得到每个参考程序对应的项目运行的对应输出，正确程序运行得到正确输出，参考程序运行得到参考输出。 => 人工收集测试输入，让大模型为待分析程序进一步补全一些依赖函数，进一步生成不依赖项目其他函数的代码版本和几行测试函数代码。
## 待优化
1、buggy_solutions和correct_solutions都不能保证完全正确和错误，有些subject的正确python代码很难收集到，有些correct_solutions可能只通过前几个测试用例后超时，OOM这些问题，只要不出现Wrong即可。buggy_solutions只要不通过全部测试用例就算buggy_solutions。
2、第一阶段有些subject运行测试用例不成功，需要人工去优化原始数据（测试输入和subject的基本信息） =》如果一致输出太少，计算一致输出的时候只考虑有效输出，异常或者超时直接不考虑（当前考虑），7b模型能力太差，不能生成好的参考程序，导致很少的一致输出，综合考虑v3性价比最高
3、第一阶段有些subject会出现超时的情况，造成数据质量不高，测试输入只有10条，数据量不大。
4、第二阶段设置的调用上线和mcts的搜索策略不能完全覆盖处理利用全部第一阶段收集到的全部输出。
5、第二阶段random_negative_output和truth_ground_negative_output没有用成熟的工具，就是自己写的一些简单脚本处理的。
6、第一阶段sample和测试输入数量不能设置的太大，不然容易OOM
7、生成的参考程序没有用预构建的正确输入输出对过滤，成功率太低，成本太高
8、测试输入用的人工收集加突变，暂时没有用到大模型，节约成本
9、用condition过滤输出的时候，是过滤全部输出（包括一致输出和不一致输出），当前RQ3的整体效果要比RQ2要差（在过滤的时候跳过一致输出，并默认选中一致输出，即可实现RQ3的整体效果要比RQ2要好）
## 备注
1、自动化运行代码和设置延时的地方有：
预处理：
miniconda3/SWE-bench/FailGen/FailGen/DataSet/CodeForces/check_correct_code_and_test_case.py
第一阶段：
miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator/difftrust/core/metrics.py（自动化运行和其他文件不一样，其他文件都是传入代码字符串，这里的参考程序文件需要从Function对象里读取，正确代码还是字符串）
miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator/CodeForces/instance.py
miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator/CodeForces/run.py（只有延时）
第二阶段：
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/mcts/gif_mcts/simulators/get_negative_example_by_ground_truth_passing_tests.py
第三阶段：
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/find_failing_test_by_condition.py
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/Test_CodeForce(error)/RQ_train_predata_1-10_subject_1-100_test3(error)/test/RQ2_analyze_output_by_three_strategy.py
2、xlsx数据集文件
miniconda3/SWE-bench/FailGen/FailGen/DataSet/CodeForces/CodeForces_Subject_1_100_for_experiment.xlsx
miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator/CodeForces/.data/CodeForces_Subject_1_100_for_experiment.xlsx
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/mcts/gif_mcts/simulators/CodeForces_Subject_1_100_for_experiment.xlsx
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/CodeForce/RQ_train_predata_1-10_subject_1-100/test/CodeForces_Subject_1_100_for_experiment.xlsx
3、100个Task_1-100子文件夹
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/CodeForce/RQ_train_predata_1-10_subject_1-100/test/Task_001~Task_100
miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator/CodeForces/CodeForce_Subjects
4、第一阶段的结果文件
miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator/CodeForces/.experiments/RQ_train_predata_1-10_subject_1-100_1/logs/experiment-functional.json
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/CodeForce/RQ_train_predata_1-10_subject_1-100/test/experiment-functional_results/RQ_train_predata_1-10_subject_1-100_1.json
5、调用大模型文件，设置模型
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/data/get_model_response.py
miniconda3/SWE-bench/FailGen/FailGen/Failing_test_Finder/src/mcts/gif_mcts/simulators/get_model_response.py
miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator/difftrust/llm/deepseek_7b.py
5、数据预处理
buggy_solutions是先通过第一阶段生成参考程序收集（这个步骤只要收集到buggy_solutions就行，后面的步骤不用继续了，需要重新进行一次第一阶段的实验，如果继续实验，一致输出里会要求buggy_soulutions也要符合一致输出，无法进行RQ1）

