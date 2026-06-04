json_to_xlsx.py                             将json文件转换              

test.json                                   用来指定codeworldmodels生成assertion要分析的subject
test_find_failing_test.json                 用来指定寻找failing test要分析的subject

用assertion过滤出correct_output（探索实验，成功率太低，已舍弃）
find_assertion_failing_test_v3_results-1-100.json     assertion用deepseek-v3生成，参考程序用deepseek-r1生成
find_assertion_failing_test_v3_results-1-1000.json    assertion用deepseek-v3生成，参考程序用deepseek-r1生成
参考程序在Reference_output_generator这个阶段生成

用condition过滤出correct_output
find_condition_failing_test_v3_results-1-100.json     condition用deepseek-v3生成，参考程序用deepseek-r1生成
find_condition_failing_test_v3_results-1-1000.json    condition用deepseek-v3生成，参考程序用deepseek-r1生成
参考程序在Reference_output_generator这个阶段生成
当前生成的condition是根据高质量小数据集生成的，没有用全部数据。

当前的buggy solutions并不能完全确保这个solutions就是buggy,当前选出这些当前的buggy solutions是通过把代码提交到codeforce平台上，没全部通过测试用例（accept）就算buggy,超时超空间wrong都算
当前的correct solutions并不能完全确保这个solutions就是correct,当前选出这些当前的correct solutions是通过把代码提交到codeforce平台上，没出现wrong answer就算correct,超时超空间都不管
如果一个subject出现failing test成功率太低的情况，可以考虑人工引入bug
有几个subject是实时交互类的程序，可能会影响实验数据。