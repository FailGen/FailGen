# difftrust/llm/test_model.py
"""
分别测试三个 DeepSeek 模型（独立导入）

用法：
    conda activate difftrust_py310
    cd /data/toli/miniconda3/SWE-bench/FailGen/FailGen/Reference_output_generator
    python -m difftrust.llm.test_model
"""
import sys
import os

# 保证项目根目录在路径中
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from difftrust.llm.deepseek_r1 import DeepSeekModel as DeepSeekR1Model
from difftrust.llm.deepseek_v3 import DeepSeekModel as DeepSeekV3Model
from difftrust.llm.deepseek_7b import DeepSeekModel as DeepSeek7BModel
from difftrust.llm.chat import Chat, Msg

TEST_PROMPT = "hello"

def test_model(model_instance, model_name: str, with_reasoning: bool = False):
    print(f"\n{'='*60}")
    print(f"测试模型: {model_name}")
    print(f"{'='*60}")

    chat = Chat(llm=model_instance, sys_instructions="You are a helpful assistant.")
    
    try:
        reply = chat.ask(TEST_PROMPT)   # 自动追加用户消息并运行
        print(f"✅ 回答: {reply.content}")
        
        if with_reasoning and hasattr(model_instance, 'run_with_reasoning'):
            reasoning, _ = model_instance.run_with_reasoning(chat)
            print(f"🧠 思考过程(前200字符): {reasoning[:200]}")
    except Exception as e:
        print(f"❌ 模型调用失败: {e}")

def main():
    models = [
        (DeepSeekR1Model("deepseek-r1", temperature=0.6), "deepseek-r1", True),
        (DeepSeekV3Model("deepseek-v3", temperature=0.6), "deepseek-v3", False),
        (DeepSeek7BModel("deepseek-r1-distill-qwen-7b", temperature=0.6), "deepseek-r1-distill-qwen-7b", True),
    ]
    for model, name, reasoning in models:
        test_model(model, name, with_reasoning=reasoning)

if __name__ == "__main__":
    main()