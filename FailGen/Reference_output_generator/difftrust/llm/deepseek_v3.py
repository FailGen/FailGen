import openai
from difftrust.config import config
from difftrust.llm.abstract import LLM
from difftrust.llm.chat import Chat, Msg


class DeepSeekModel(LLM):
    def __init__(self, model: str = "deepseek-v3", temperature: float = 0.6):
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
        
        # 创建流式请求，关闭思维链
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            stream=True,
            extra_body={
                "enable_thinking": False,  # 关闭思维链
            }
        )
        
        answer_content = ""
        
        # 处理流式响应
        for chunk in completion:
            if not chunk.choices:
                continue
            
            delta = chunk.choices[0].delta
            
            # 收集最终回复
            if delta.content:
                answer_content += delta.content
        
        # 返回最终回复作为 Msg
        return Msg("assistant", answer_content)


# Example instance
deepseek_v3 = DeepSeekModel("deepseek-v3", temperature=0.6)