RQ_train_predata_1-10_subject_1-100_test:
"\u8fd0\u884c\u65f6\u9519\u8bef" => 运行时错误，运行时间设置成1秒，会更频繁出现这种问题、
Task_006的consistent_input_and_output有问题 => 代码有问题consistent_output.append((args, results[0]))改成只取非None,取第一个可能会取到none
RQ_train_predata_1-10_subject_1-100_1:
参考程序用的RQ_train_predata_1-10_subject_1-100_test

## ***/logs/experiment-functional.json这种含有参考输出的json文件生成好后，复制到FailGen/Failing_test_Finder/data目录下并改名
比如
FailGen/Reference_output_generator/CodeForces/.experiments/RQ_train_predata_1-10_subject_1-100_1/logs/experiment-functional.json
复制到
FailGen/Failing_test_Finder/data/RQ_train_predata_1-10_subject_1-100_1(test_error)/test/experiment-functional_results/RQ_train_predata_1-10_subject_1-100_1.json
## experiment-functional.json就是RQ_train_predata_1-10_subject_1-100_1.json

验证实验
RQ_train_predata_1-10_subject_1-100_test(error)
PreExperiment_CodeForce_Subject_1-24
正式实验
RQ_train_predata_1-10_subject_1-100_1