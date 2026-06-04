from concurrent.futures import ThreadPoolExecutor

from difftrust.llm.abstract import LLM
from difftrust.llm.chat import Chat
from difftrust.core.function import Function
from difftrust.core.specification import Specification, ProbabilisticSpecification


class Coder:
    def __init__(self, llm: LLM):
        self.llm = llm

    def get_buggy_solutions(self, spec):
        file_path = f"./SWE-bench-Live_Subjects/{spec.task_id}/buggy_solutions.txt"
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    def code(self, spec: Specification):
        chat = Chat(self.llm, "You are world class python programmer")
        
        # 用来正式生成参考程序和参考输出
        buggy_solutions = self.get_buggy_solutions(spec)
        if "input(" in spec.canonical_solution or "print(" in spec.canonical_solution or "sys.stdin" in spec.canonical_solution:
            # 不按函数处理，代码格式是控制台输入输出
            question = (
                f"Can you write a complete, runnable Python program based on the following specification?\n\n"
                f"Specification:\ntask_id:\n{spec.task_id}\nname:\n{spec.name}\ndescription:\n{spec.description}\nsignature:\n{spec.signature}\ntest_cases:\n{spec.test_cases}\nsolution(may have defects):\n{buggy_solutions}\n\n"
                f"Requirements:\n"
                f"1. The program MUST read all input from standard input (using `input()`).\n"
                f"2. The program MUST write the final answer to standard output (using `print()`).\n"
                f"3. The logic must strictly adhere to the provided specification.\n\n"
                f"Please output the full code in a single code block like this:\n\n"
                f"```python\n"
                f"# Imports (if any)\n"
                f"# ...\n"
                f"# Main logic that reads from input() / sys.stdin and calls print()\n"
                f"# ...\n"
                f"```\n\n"
                f"Make sure the program is self-contained and ready to run on a command line.\n"
            )
        else:
            # 代码格式是特定函数形式，参数控制输入输出
            question = (
                f"Can you write a function with the following specification:\n\n"
                f"Specification:\ntask_id:\n{spec.task_id}\nname:\n{spec.name}\ndescription:\n{spec.description}\nsignature:\n{spec.signature}\ntest_cases:\n{spec.test_cases}\nsolution(may have defects):\n{buggy_solutions}\n\n"
                f"Please write the full code in one go like this :\n\n"
                f"```python\n"
                f"# imports ...\n"
                f"# Auxiliary functions and classes ...\n"
                f"def {spec.name}{spec.signature}:\n"
                f"    # {spec.name} code ...\n"
                f"# End of python code\n"
                f"```\n\n"
                f"Please ensure the function adheres strictly to the provided specifications.\n"
            )
        # 用来生成buggy_solutions(提供correct_solutions让大模型生成的代码更靠谱一点)
        # if "input(" in spec.canonical_solution or "print(" in spec.canonical_solution or "sys.stdin" in spec.canonical_solution:
        #     # 不按函数处理，代码格式是控制台输入输出
        #     question = (
        #         f"Can you write a complete, runnable Python program based on the following specification?\n\n"
        #         f"Specification:\n{spec}\n\n"
        #         f"Requirements:\n"
        #         f"1. The program MUST read all input from standard input (using `input()`).\n"
        #         f"2. The program MUST write the final answer to standard output (using `print()`).\n"
        #         f"3. The logic must strictly adhere to the provided specification.\n\n"
        #         f"Please output the full code in a single code block like this:\n\n"
        #         f"```python\n"
        #         f"# Imports (if any)\n"
        #         f"# ...\n"
        #         f"# Main logic that reads from input() / sys.stdin and calls print()\n"
        #         f"# ...\n"
        #         f"```\n\n"
        #         f"Make sure the program is self-contained and ready to run on a command line.\n"
        #     )
        # else:
        #     # 代码格式是特定函数形式，参数控制输入输出
        #     question = (
        #         f"Can you write a function with the following specification:\n\n"
        #         f"{spec}\n\n"
        #         f"Please write the full code in one go like this :\n\n"
        #         f"```python\n"
        #         f"# imports ...\n"
        #         f"# Auxiliary functions and classes ...\n"
        #         f"def {spec.name}{spec.signature}:\n"
        #         f"    # {spec.name} code ...\n"
        #         f"# End of python code\n"
        #         f"```\n\n"
        #         f"Please ensure the function adheres strictly to the provided specifications.\n"
        #     )
        codes = chat.ask(question).extract_codes()
        for code in codes:
            if f"def {spec.name}" in code:
                return Function(spec, code, spec.name)
        return Function(spec, codes[0], spec.name)

    def sample(self, spec: Specification | ProbabilisticSpecification, samples: int):
        if isinstance(spec, Specification):
            specs = [spec for _ in range(samples)]
        elif isinstance(spec, ProbabilisticSpecification):
            specs = [spec.sample() for _ in range(samples)]
        else:
            assert 0

        with ThreadPoolExecutor() as executor:
            futures = [executor.submit(self.code, specification) for specification in specs]
            return [future.result() for future in futures]

