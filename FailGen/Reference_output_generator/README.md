# 1、环境配置详细参考下面的链接
https://github.com/mpi-softsec/DiffTrust
# 2、使用方法
设置api_key
./difftrust/config.json
./difftrust/llm/__init__.py
./difftrust/llm/deepseek_r1.py
./difftrust/llm/deepseek_v3.py
# 3、设置数据集
./CodeForces/.data/**.xlsx
# 4、分析结果
# 4.1、正式实验前的验证实验结果
./CodeForces/.experiments/PreExperiment_CodeForce_Subject_1-24
".experiments/PreExperiment_CodeForce_Subject_1/train_predata_1-10_subject_1-24" #subject1-24生成10个测试输入的分析结果(小范围高质量样本分析，快速出结果)
".experiments/PreExperiment_CodeForce_Subject_1/train_predata_1-1000_subject_1-24"  # subject1-24生成1000个测试输入的分析结果(全部样本)
# 4.2、正式实验结果
./CodeForces/.experiments/RQ2_train_predata_1-1000_subject_1-100_1~4    #1000个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验） =>舍弃
./CodeForces/.experiments/RQ2_train_predata_1-10_subject_1-100_1    #10个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验） =>采取，优化到只跑RQ2_train_predata_1-10_subject_1-100_1，2-4不跑
# 5、设置训练参数（正式实验的用的10秒）
timeout_per_call建议设置成1（但是会造成参考输出出现更多运行时超时、None），设置成10可能会导致运行时间过长(实测效果和性价比最好，目前采取的这个)
run_1.py~run_4.py：
ctxt.set_config("llm", llm_name)        # 大模型名字
ctxt.set_config("nb_candidate", 10)     # 参考程序生成份数
ctxt.set_config("nb_sample", 100)       # 测试输入生成份数，1000要分成10个100跑数据(10个效果最好，这是人工收集的高质量测试输入)
ctxt.set_config("temperature", temp)    # 大模型随机性温度
ctxt.set_config("timeout", 3000.0)      # 运行最久时间，超过跳过处理下一个
functional                              # dis要全部测试输出两比较，err也要全部输出与正确输出比较
pointwise                               # 随机挑选几个输出进行dis和err分析（舍弃）
# 6、运行脚本（每个文件需要具体改动的地方用了”配置Failgen运行参数“标记，每个数据集需要改动一次数据集路径，一套参数设置策略需要需改一次多个文件的调用上线，每个数据集运行四次（train_predata_1-1000_subject_1-100_1~4）需要四次改动保存目录名） => 第一次全面检查完毕，代码无明显bug，下次直接运行run.py获取结果。
conda activate difftrust_py310
python run.py                           # 运行脚本将结果储存在json文件中，同时多线程运行容易OOM或者运行时间太慢.
./CodeForces/.experiments/**/**/cache                              # 大模型生成的nb_candidate个参考程序
./CodeForces/.experiments/**/**/logs/experiment-functional.json    # 生成的测试输入和一致性的分析结果
# 7、收集结果（之前进行验证实验需要的流程）
最后运行organize_json_files.py，在train_predata_1-1000_subject_1-24中收集全部结果.
还有运行miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator/CodeForces/.experiments/PreExperiment_CodeForce_Subject_1-24/train_predata_1-10_subject_1-24/cache/read.py解析大模型生成的代码，
为每个subject找buggy commit.
这部分的代码的目的就是为了获得参考程序、测试输入和最后用于下一部分的参考输出.

分析一致性时，只忽略None（5个None，5个一致输出也算一直输出），运行时超时算一种特殊结果