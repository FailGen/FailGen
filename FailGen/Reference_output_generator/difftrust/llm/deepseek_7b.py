# difftrust/llm/deepseek_7b.py
import openai
from difftrust.config import config
from difftrust.llm.abstract import LLM
from difftrust.llm.chat import Chat, Msg

class DeepSeekModel(LLM):
    def __init__(self, model: str = "deepseek-r1-distill-qwen-7b", temperature: float = 0.6):
        super().__init__(model, temperature)
        self.model = model
        self.temperature = temperature
        self.failed_msg = None
        try:
            self.client = openai.OpenAI(
                api_key=config()["llm"]["deepseek_api_key"],
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
            )
        except Exception as exception:
            self.failed_msg = f"Something went wrong when charging {model}: {exception}"

    def run(self, chat: Chat) -> Msg:
        if self.failed_msg is not None:
            raise Exception(self.failed_msg)
        
        messages = [{"role": msg.writer, "content": msg.content} for msg in chat.chatstream]
        
        # 蒸馏模型也开启思维链（API 支持）
        extra_body = {"enable_thinking": True}
        
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            stream=True,
            extra_body=extra_body
        )
        
        reasoning_content = ""
        answer_content = ""
        
        for chunk in completion:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            
            # 关键修复：两个独立 if，应对同一 chunk 中同时含有 reasoning 和 content
            if hasattr(delta, 'reasoning_content') and delta.reasoning_content is not None:
                reasoning_content += delta.reasoning_content
            if hasattr(delta, 'content') and delta.content is not None:
                answer_content += delta.content
        
        # 可选保存思考过程供调试
        self._last_reasoning = reasoning_content
        return Msg("assistant", answer_content)
    
    def run_with_reasoning(self, chat: Chat) -> tuple[str, str]:
        """返回 (思考过程, 最终回答)"""
        if self.failed_msg is not None:
            raise Exception(self.failed_msg)
        
        messages = [{"role": msg.writer, "content": msg.content} for msg in chat.chatstream]
        extra_body = {"enable_thinking": True}
        
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            stream=True,
            extra_body=extra_body
        )
        
        reasoning_content = ""
        answer_content = ""
        
        for chunk in completion:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            
            if hasattr(delta, 'reasoning_content') and delta.reasoning_content is not None:
                reasoning_content += delta.reasoning_content
            if hasattr(delta, 'content') and delta.content is not None:
                answer_content += delta.content
        
        return reasoning_content, answer_content

# 实例
deepseek_7b = DeepSeekModel("deepseek-r1-distill-qwen-7b", temperature=0.6)