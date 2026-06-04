import openai
from difftrust.config import config
from difftrust.llm.abstract import LLM
from difftrust.llm.chat import Chat, Msg


class DeepSeekModel(LLM):
    def __init__(self, model: str = "deepseek-r1", temperature: float = 0.6):
        super().__init__(model, temperature)
        self.model = model
        self.temperature = temperature
        self.failed_msg = None
        try:
            # 使用阿里云百炼API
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
        
        # 创建流式请求
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            stream=True,
            extra_body={
                "enable_thinking": True,
            }
        )
        
        reasoning_content = ""  # 思考过程
        answer_content = ""     # 最终回复
        
        # 处理流式响应
        for chunk in completion:
            if not chunk.choices:
                # 可以在这里处理 usage 信息（如果需要）
                continue
            
            delta = chunk.choices[0].delta
            
            # 收集思考过程
            if hasattr(delta, 'reasoning_content') and delta.reasoning_content is not None:
                reasoning_content += delta.reasoning_content
            
            # 收集最终回复
            if delta.content:
                answer_content += delta.content
        
        # 返回最终回复作为 Msg
        # 如果需要包含思考过程，可以将其添加到内容中
        return Msg("assistant", answer_content)
    
    def run_with_reasoning(self, chat: Chat) -> tuple[str, str]:
        """
        返回思考过程和最终回复的元组
        用于需要查看模型推理过程的场景
        """
        if self.failed_msg is not None:
            raise Exception(self.failed_msg)
        
        messages = [{"role": msg.writer, "content": msg.content} for msg in chat.chatstream]
        
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            stream=True,
            extra_body={
                "enable_thinking": True,
            }
        )
        
        reasoning_content = ""
        answer_content = ""
        
        for chunk in completion:
            if not chunk.choices:
                continue
            
            delta = chunk.choices[0].delta
            
            if hasattr(delta, 'reasoning_content') and delta.reasoning_content is not None:
                reasoning_content += delta.reasoning_content
            
            if delta.content:
                answer_content += delta.content
        
        return reasoning_content, answer_content


# Example instance
deepseek_r1 = DeepSeekModel("deepseek-r1", temperature=0.6)