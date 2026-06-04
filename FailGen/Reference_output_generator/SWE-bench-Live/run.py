"""
deactivate
conda activate difftrust_py310
python run.py
使用该脚本需要提前在main函数根据实际需要配置参数
跑实验文件
"""
import time
import sys
import os
from tqdm import tqdm

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import difftrust
from instance import Instance, XLSXDataset


def compiling(candidate_list):
    """编译候选函数列表"""
    candidate_list = [
        candidate.force_compile()
        for candidate in candidate_list
    ]
    return candidate_list

def make_json_serializable(obj):
    """递归将对象中的 set 转换为 list，确保可 JSON 序列化"""
    if isinstance(obj, set):
        return list(obj)
    elif isinstance(obj, dict):
        return {k: make_json_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [make_json_serializable(item) for item in obj]
    elif hasattr(obj, '__dict__'):  # 自定义对象转字典
        return make_json_serializable(obj.__dict__)
    else:
        return obj

class MyExperimentRunner:
    """实验运行器"""
    
    def __init__(self, exp_ctxt: difftrust.experiment.ExperimentCtxt, 
                 dataset: XLSXDataset):
        """
        初始化实验运行器
        
        Args:
            exp_ctxt: 实验上下文
            dataset: XLSX数据集
        """
        self.ctxt = exp_ctxt    
        self.dataset = dataset
        self.llm = difftrust.llm.get_llm_by_name(self.ctxt.get_config("llm"))
        self.llm.temperature = self.ctxt.get_config("temperature")
        self.coder = difftrust.coder.Coder(self.llm)
        self.spec_refiner = difftrust.refiner.SpecificationRefiner(self.llm)
        self.nb_candidate = self.ctxt.get_config("nb_candidate")
        self.nb_sample = self.ctxt.get_config("nb_sample")
        self.timeout = self.ctxt.get_config("timeout")

    def seen(self, inst: Instance, typ: str, suffix: str):
        """检查实例是否已经处理过"""
        exp_name = f"experiment-{typ}_{suffix}" if suffix else f"experiment-{typ}"
        logs = self.ctxt.get_logs(exp_name)
        seen = {log["task_id"] for log in logs}
        
        cache_file = f"candidates_{inst.task_id}".replace("/", "_")
        candidate_list = self.ctxt.get_cache(cache_file)
        size_requirement = False
        if candidate_list:
            size_requirement = self.nb_candidate <= len(candidate_list)
        
        return (inst.task_id in seen and size_requirement) or (inst.task_id in seen and suffix)

    def get_log(self, inst: Instance):
        """获取实例的日志"""
        logs = self.ctxt.get_logs("experiment")
        return [log for log in logs if log["task_id"] == inst.task_id][0]

    def get_inst(self, task_id: str):
        """根据task_id获取实例"""
        return [inst for inst in self.dataset.instances if inst.task_id == task_id][0]

    def refined_spec(self, inst: Instance) -> difftrust.specification.ProbabilisticSpecification:
        """获取或创建精炼规范"""
        cache_file = f"refined_spec_{inst.task_id.replace('/', '_')}"
        refined_spec = self.ctxt.get_cache(cache_file)
        if refined_spec is None:
            refined_spec = self.spec_refiner.refine(inst.spec)
            self.ctxt.cache_object(cache_file, refined_spec)
        return refined_spec

    def candidate_list(self, inst: Instance, call_llm_api=True, 
                       slow_mode=False) -> list:
        """获取或生成候选函数列表"""
        cache_file = f"candidates_{inst.task_id.replace('/', '_')}"
        candidate_list = self.ctxt.get_cache(cache_file)
        
        if call_llm_api:
            candidate_list = [] if candidate_list is None else candidate_list
            number_of_samples_needed = max(0, self.nb_candidate - len(candidate_list))
            print(f"需要生成 {number_of_samples_needed} 个候选函数")
            
            if slow_mode:
                for i in range(number_of_samples_needed):
                    candidate_list.extend(
                        self.coder.sample(inst.spec, 1)
                    )
                    print(f"缓存更新中，当前长度 {len(candidate_list)}")
                    self.ctxt.cache_object(cache_file, candidate_list)
                    time.sleep(1)
            else:
                candidate_list.extend(
                    self.coder.sample(inst.spec, number_of_samples_needed)
                )
            
            self.ctxt.cache_object(cache_file, candidate_list)
        
        print(f"返回 {self.nb_candidate}/{len(candidate_list)} 个候选函数")
        return candidate_list[:self.nb_candidate]

    def run_one_instance(self, inst: Instance, typ: str, 
                        call_llm_api: bool, suffix="", slow_mode=False):
        """运行单个实例的实验"""
        print(f"实验类型: {typ}")
        experiment_log_name = f"experiment-{typ}_{suffix}" if suffix else f"experiment-{typ}"
        
        # 选择不一致性和错误计算方法
        if typ == "functional":
            compute_disagreement = difftrust.disagreement.functional_incoherence
            compute_error = difftrust.disagreement.functional_error
        else:
            compute_disagreement = difftrust.disagreement.pointwise_incoherence
            compute_error = difftrust.disagreement.pointwise_error

        print(f"-- {inst.name} (task_id={inst.task_id}) --")

        if self.seen(inst, typ, suffix):
            print(f"已完成")
            return

        t = time.time()
        log = {"name": inst.name, "task_id": inst.task_id}

        # 获取候选函数列表
        try:
            origin_candidate_list = self.candidate_list(inst, call_llm_api, slow_mode=slow_mode)
        except Exception as exception:
            msg = f"查询LLM时发生异常 -- {type(exception).__name__}: {exception}"
            print(msg)
            log["Failed"] = msg
            log = make_json_serializable(log)
            self.ctxt.log(experiment_log_name, log)
            return

        # 编译候选函数 - 保留外层超时，因为编译可能真的卡死
        print("编译中...")
        try:
            candidate_list = difftrust.checking.timeout_call(
                compiling,
                (origin_candidate_list,),
                {},
                self.timeout
            )
        except Exception as exception:
            msg = f"编译LLM生成的代码时发生异常 -- {type(exception).__name__}: {exception}"
            print(msg)
            log["Failed"] = msg
            log = make_json_serializable(log)
            self.ctxt.log(experiment_log_name, log)
            return

        # 计算统计数据
        print("计算统计数据...")

        # ===== 关键修改：直接调用，不使用 timeout_call =====
        functional_incoherence_inputs = []
        try:
            if len(candidate_list) == 1:
                log["Dis"] = 0.0
            else:
                print("开始计算不一致性...")
                # 直接调用，内部有超时机制
                log["Dis"],log["consistent_input_and_output"],log["all_results"],functional_incoherence_inputs = compute_disagreement(
                    origin_candidate_list,  # 存放Function，有存放代码的字符串
                    candidate_list,         # 存放编译过后的Function对象
                    inst.filtered_generator,
                    inst.inputs_corpus, 
                    self.nb_sample,
                    timeout_per_call=10  # 单次调用超时10秒
                )
                log["functional_incoherence_inputs"] = functional_incoherence_inputs
            print(f"不一致性: {log['Dis']}")
        except Exception as e:
            msg = f"计算不一致性时发生异常 ({type(e).__name__}: {e})"
            print(msg)
            import traceback
            traceback.print_exc()  # 打印详细错误
            log["Failed"] = msg
            log = make_json_serializable(log)
            self.ctxt.log(experiment_log_name, log)
            return

        # 计算错误率 - 同样直接调用
        try:
            print("开始计算错误率...")
            log["Err"] = compute_error(
                origin_candidate_list,  # 存放Function，有存放代码的字符串
                candidate_list,         # 存放编译过后的Function对象
                inst.ground_truth, 
                functional_incoherence_inputs, 
                self.nb_sample,
                timeout_per_call=10     # 单次调用超时10秒
            )
            print(f"错误率: {log['Err']}")
        except Exception as e:
            msg = f"计算错误率时发生异常 ({type(e).__name__}: {e})"
            print(msg)
            import traceback
            traceback.print_exc()
            log["Failed"] = msg
            log = make_json_serializable(log)
            self.ctxt.log(experiment_log_name, log)
            return

        log["TotalTime"] = time.time() - t
        print("log:",log)
        log = make_json_serializable(log)
        self.ctxt.log(experiment_log_name, log)
        print(f"实例完成，总用时: {log['TotalTime']:.2f}秒")

    def run(self, typ: str, call_llm_api: bool, suffix: str, slow_mode: bool):
        """运行所有实例的实验"""
        print("查询LLM并计算不一致性...")
        for inst in tqdm(self.dataset.instances):
            self.run_one_instance(inst, typ, call_llm_api, suffix, slow_mode)


def main():
    """主函数"""
    # 配置参数
    llm_name = "deepseek_v3" # 配置Failgen运行参数
    slow_mode = True
    temp = 0.2
    
    print(f"使用模型: {llm_name}")
    print(f"温度: {temp}")
    print(f"慢速模式: {slow_mode}")
    

    """
        deactivate
        conda activate difftrust_py310
        python run_1.py
        使用该脚本需要提前在main函数根据实际需要配置参数
        跑实验文件
    """
    # 定义所有实验路径
    # 配置Failgen运行参数
    experiment_paths = [
        # ".experiments/RQ_train_predata_1-10_subject_1-100_1", # 10个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-10_subject_1-100_2", # 10个测试输入，100个subject，RQ的第2次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-10_subject_1-100_3", # 10个测试输入，100个subject，RQ的第3次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-10_subject_1-100_4", # 10个测试输入，100个subject，RQ的第4次实验（需要四次实验，RQ1要求每个Subject跑四次实验）

        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_1-1000_subject_1-100_1", # 1000个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_1-100_subject_1-100_1",  # 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_101-200_subject_1-100_1",# 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_201-300_subject_1-100_1",# 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_301-400_subject_1-100_1",# 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_401-500_subject_1-100_1",# 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_501-600_subject_1-100_1",# 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_601-700_subject_1-100_1",# 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_701-800_subject_1-100_1",# 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_801-900_subject_1-100_1",# 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
        # ".experiments/RQ_train_predata_1-1000_subject_1-100_1/RQ_train_predata_901-1000_subject_1-100_1",# 100个测试输入，100个subject，RQ的第1次实验（需要四次实验，RQ1要求每个Subject跑四次实验）
    ]
    import sys
    # 从命令行读取实验路径（至少需要一个）
    """
        conda activate difftrust_py310
        python run.py ".experiments/RQ_train_predata_1-10_subject_1-100_1"
    """
    # 
    if len(sys.argv) < 2:
        print("用法: python run.py .experiments/RQ_train_predata_1-10_subject_1-100_1")
        sys.exit(1)
    experiment_paths = sys.argv[1:]   # 所有传入的路径作为一个列表

    # 遍历所有实验路径
    total_experiments = len(experiment_paths)
    for idx, ctxt_file_path in enumerate(experiment_paths, 1):
        print(f"\n{'='*80}")
        print(f"执行实验 {idx}/{total_experiments}: {ctxt_file_path}")
        print(f"{'='*80}\n")
        
        try:
            # 创建实验上下文
            ctxt = difftrust.experiment.ExperimentCtxt(ctxt_file_path)
            ctxt.set_config("llm", llm_name)
            ctxt.set_config("nb_candidate", 10)     # 配置Failgen运行参数
            ctxt.set_config("nb_sample", 10)        # 配置Failgen运行参数
            ctxt.set_config("temperature", temp)    # 配置Failgen运行参数
            ctxt.set_config("timeout", 300000.0)    # 配置Failgen运行参数
            
            # 加载数据集
            # 配置Failgen运行参数
            print("加载数据集...")
            dataset = XLSXDataset("SWE-Bench-Live_Subject_1_100_for_experiment", ".data/SWE-Bench-Live_Subject_1_100_for_experiment.xlsx") #第一个参数用来命名pkl文件
            
            try:
                dataset.load_from_xlsx()
                dataset.save()
            except FileNotFoundError:
                print("XLSX文件未找到，创建模板文件...")
                dataset.create_template_xlsx()
                print("请编辑模板文件后重新运行")
                return
            
            print(f"数据集加载完成，共 {len(dataset.instances)} 个实例")
            
            # 创建并运行实验
            runner = MyExperimentRunner(ctxt, dataset)
            
            # 运行实验
            print("开始运行实验...")
            runner.run(
                typ="functional",
                call_llm_api=True,
                suffix="",
                slow_mode=slow_mode
            )
            
            print(f"✓ 实验 {idx}/{total_experiments} 完成！")
            
        except Exception as e:
            print(f"✗ 实验 {idx}/{total_experiments} 失败: {str(e)}")
            # 根据需要决定是否继续执行后续实验
            continue  # 继续执行
            # raise     # 停止执行
    
    print(f"\n{'='*80}")
    print("所有实验执行完成！")
    print(f"{'='*80}")


if __name__ == "__main__":
    main()