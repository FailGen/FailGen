import inspect
import random
from typing import Callable
import sys
import os
# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import difftrust
import pathlib
import ast
import cloudpickle
import openpyxl
import io
import threading

class Instance:
    generator_nb_try: int = 100

    def __init__(self, info: dict):
        """
        初始化实例
        info字典应包含以下键:
        - task_id: 任务ID
        - name: 函数名称
        - description: 函数描述
        - signature: 函数签名
        - canonical_solution: 标准解决方案代码
        - test_cases: 测试用例列表，每个测试用例是一个参数元组
        """
        self.task_id = info["task_id"]
        self.name = info["name"]
        self.description = info["description"]
        self.signature = info["signature"]
        self.canonical_solution = info["canonical_solution"]
        self.test_cases = info.get("test_cases", [])
        # 生成相关属性
        self.ground_truth = self.make_ground_truth()
        self.spec = self.make_spec()
        self.inputs_corpus = self.make_inputs_corpus()

    def blind_generator(self):
        """盲生成器：随机选择测试用例并进行变异"""
        if not self.inputs_corpus:
            raise ValueError("输入语料库为空")
        inputs = random.choice(self.inputs_corpus)
        return tuple(
            difftrust.generic.generic_mutator(x, random.choice([1, 10, 30])) 
            for x in inputs
        )

    def filtered_generator(self):
        """过滤生成器：生成能够被ground_truth执行的输入"""
        for i in range(self.generator_nb_try):
            inputs = random.choice(self.inputs_corpus)
            inputs = tuple(
                difftrust.generic.generic_mutator(x, random.choice([1, 10, 30])) 
                for x in inputs
            )
            try:
                self.ground_truth(*inputs)
                return inputs
            except Exception:
                pass
        
        return random.choice(self.inputs_corpus)

    def make_ground_truth(self) -> str:
        return self.canonical_solution

    def make_spec(self):
        """创建函数规范"""
        return difftrust.specification.Specification(
            name=self.name,
            signature=self.signature,
            description=self.description,
            canonical_solution=self.canonical_solution,
            task_id=self.task_id,
            test_cases=self.test_cases
        )

    def make_inputs_corpus(self):
        """从测试用例创建输入语料库"""
        input_corpus = []
        
        for test_case in self.test_cases:
            try:
                # 验证测试用例是否有效
                # 配置Failgen运行参数
                result = get_program_output(self.canonical_solution, test_case, self.name)
                input_corpus.append(test_case)
            except Exception as e:
                print(f"警告: 测试用例 {test_case} 无效: {e}")
            except BaseException as e:      # 捕获所有异常
                print(f"警告: 测试用例 {test_case} 无效: {type(e).__name__}: {e}")
        if not input_corpus:
            print(f"警告: 任务 {self.task_id} 没有有效的测试用例")
        return input_corpus

    def check_validity(self):
        """检查实例的有效性"""
        try:
            # 检查ground truth是否可以在所有测试用例上运行
            for test_case in self.inputs_corpus:
                result = get_program_output(self.canonical_solution, test_case, self.name)
            return True
        except Exception as e:
            print(f"有效性检查失败: {e}")
            return False

    def check_speed(self):
        """检查生成器的速度"""
        def func(*args):
            try:
                self.ground_truth(*args)
            except Exception as e:
                return e
        
        return difftrust.checking.check_speed(
            func, 
            self.blind_generator, 
            10000, 
            10.0
        )

    def check(self):
        """综合检查"""
        return self.check_validity() and self.check_speed()

    def print_hi(self):
        """打印hi（保持兼容性）"""
        print("hi")

class XLSXDataset:
    """从XLSX文件加载数据集的类"""
    
    def __init__(self, name: str, xlsx_path: str = None):
        """
        初始化数据集
        
        Args:
            name: 数据集名称
            xlsx_path: XLSX文件路径（可选）
        """
        self.name = name
        self.instances = []
        self.data_path = pathlib.Path(__file__).parent / ".data"
        self.data_path.mkdir(exist_ok=True)
        
        if xlsx_path:
            self.xlsx_path = pathlib.Path(xlsx_path)
        else:
            self.xlsx_path = self.data_path / f"{name}.xlsx"

    def load_from_xlsx(self):
        """
        从XLSX文件加载实例
        
        XLSX文件格式说明:
        列A: task_id (任务ID，如 "Task_001")
        列B: name (函数名称，如 "add_numbers")
        列C: description (函数描述)
        列D: signature (函数签名，如 "(a: int, b: int) -> int")
        列E: canonical_solution (标准解决方案的Python代码)
        列F: test_cases (测试用例，JSON格式的列表，如 "[[1,2], [3,4]]")
        
        第一行为表头，从第二行开始是数据
        """
        if not self.xlsx_path.exists():
            raise FileNotFoundError(f"XLSX文件不存在: {self.xlsx_path}")
        
        print(f"从 {self.xlsx_path} 加载数据...")
        
        wb = openpyxl.load_workbook(self.xlsx_path)
        ws = wb.active
        
        self.instances = []
        
        # 跳过表头，从第二行开始读取
        for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if not row[0]:  # 如果task_id为空，跳过
                continue
            
            try:
                task_id = str(row[0]).strip()
                name = str(row[1]).strip()
                description = str(row[2]).strip()
                signature = str(row[3]).strip()
                canonical_solution = str(row[4]).strip()
                test_cases_str = str(row[5]).strip() if row[5] else "[]"
                # 解析测试用例
                try:
                    test_cases = ast.literal_eval(test_cases_str)
                    if not isinstance(test_cases, list):
                        test_cases = []
                except:
                    print(f"警告: 第{row_idx}行的测试用例格式错误，使用空列表")
                    test_cases = []
                
                info = {
                    "task_id": task_id,
                    "name": name,
                    "description": description,
                    "signature": signature,
                    "canonical_solution": canonical_solution,
                    "test_cases": test_cases
                }
                
                instance = Instance(info)
                
                # 检查实例是否有效
                if instance.check_validity():
                    self.instances.append(instance)
                    print(f"✓ 成功加载: {task_id} - {name}")
                else:
                    print(f"✗ 跳过无效实例: {task_id} - {name}")
                    
            except Exception as e:
                print(f"✗ 第{row_idx}行加载失败: {e}")
                continue
        
        wb.close()
        print(f"总共加载了 {len(self.instances)} 个有效实例")
        
        return self.instances

    def save(self):
        """将实例保存为pickle文件"""
        pkl_path = self.data_path / f"{self.name}.pkl"
        with open(pkl_path, "wb") as f:
            cloudpickle.dump(self.instances, f)
        print(f"数据集已保存到: {pkl_path}")

    def load(self):
        """从pickle文件加载实例"""
        pkl_path = self.data_path / f"{self.name}.pkl"
        if not pkl_path.exists():
            raise FileNotFoundError(f"Pickle文件不存在: {pkl_path}")
        
        with open(pkl_path, "rb") as f:
            self.instances = cloudpickle.load(f)
        print(f"从 {pkl_path} 加载了 {len(self.instances)} 个实例")

    def create_template_xlsx(self, output_path: str = None):
        """
        创建一个模板XLSX文件，展示正确的格式
        
        Args:
            output_path: 输出文件路径（可选）
        """
        if output_path is None:
            output_path = self.data_path / "program_auto_created.xlsx"
        else:
            output_path = pathlib.Path(output_path)
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Tasks"
        
        # 写入表头
        headers = ["task_id", "name", "description", "signature", 
                   "canonical_solution", "test_cases"]
        ws.append(headers)
        
        # 添加示例数据
        example_rows = [
            [
                "Task_001",
                "rgb_walking",
                "",
                "",
                "",
                ""
            ],
        ]
        
        for row in example_rows:
            ws.append(row)
        
        # 调整列宽
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 40
        ws.column_dimensions['D'].width = 30
        ws.column_dimensions['E'].width = 50
        ws.column_dimensions['F'].width = 40
        
        wb.save(output_path)
        print(f"模板文件已创建: {output_path}")

def get_program_output(code_string, test_input, function_name):
    # 判断代码是否为控制台交互式
    if "input(" in code_string or "print(" in code_string or "sys.stdin" in code_string:
        # 将输入转换为字符串（假设 test_input[0] 可被 str() 转换）
        stdin_data = str(test_input[0]) if test_input else ""
        return run_python_code_with_input(code_string, stdin_data)
    else:
        return create_code_namesapce(code_string, test_input, function_name)

# 自动化运行控制台输入输出的程序
import subprocess
import tempfile

def run_python_code_with_input(code_str: str, stdin_str: str, timeout: int = 10) -> str:
    """
    使用子进程安全执行代码字符串，提供标准输入并捕获标准输出。
    
    参数:
        code_str: 要执行的 Python 代码
        stdin_str: 提供给标准输入的字符串
        timeout: 执行超时时间（秒）
    
    返回:
        程序的标准输出字符串；若出错或超时返回 '运行时错误'
    """
    tmp_path = None
    try:
        # 将代码写入临时文件（避免 shell 注入问题）
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.py', delete=False, encoding='utf-8'
        ) as f:
            f.write(code_str)
            tmp_path = f.name

        # 使用 subprocess 运行，完全隔离文件描述符
        result = subprocess.run(
            [sys.executable, tmp_path],
            input=stdin_str,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        # 即使有 stderr 输出，也返回 stdout（与原有行为一致）
        return result.stdout

    except subprocess.TimeoutExpired:
        return '运行时错误'
    except Exception as e:
        return f'{str(e)}'
    finally:
        # 清理临时文件
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except Exception as e:
                return f'{str(e)}'

def create_code_namesapce(code_string, test_input, function_name):
    code_namespace = {}

    # 执行代码
    try:
        exec(code_string, code_namespace)
    except Exception as e:
        print(f"代码执行错误: {str(e)}")
        return f'{str(e)}'

    # 获取函数
    if function_name not in code_namespace:
        print(f"错误: 正确代码中未找到函数 {function_name}")
        return '正确代码中未找到函数'

    code_function = code_namespace[function_name]
    code_output = execute_function(code_function, test_input)
    return code_output

def execute_function(code_function, test_input, timeout=10):
    """
    执行函数并返回结果，超时则返回错误信息
    
    参数:
        code_function: 要执行的函数
        test_input: 测试输入
        timeout: 超时时间(秒)，默认10秒 ->默认程序陷入死循环
        
    返回:
        函数执行结果或'运行时错误'
    """
    result = [None]
    exception = [None]
    
    def target():
        try:
            if isinstance(test_input, list) and len(test_input) == 1:
                result[0] = code_function(test_input[0])
            elif isinstance(test_input, list):
                result[0] = code_function(*test_input)
            else:
                result[0] = code_function(test_input)
        except Exception as e:
            exception[0] = e
    
    thread = threading.Thread(target=target)
    thread.daemon = True
    thread.start()
    thread.join(timeout)
    
    if thread.is_alive():
        # 超时
        return '运行时错误'
    elif exception[0] is not None:
        # 函数执行出错
        return f'{str(exception[0])}'
    else:
        return result[0]