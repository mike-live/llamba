from .chat_model import BaseChatModel
from openai import OpenAI

class OpenAIModel(BaseChatModel):
    def __init__(self, api_key: str, 
            base_url: str,
            model: str, 
            stream: bool = False,
            **kwargs
            ):
        super().__init__()
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.stream = stream
        self.kwargs = kwargs
    
    def check_connection(self):
        try:
            response = self.client.models.list()
            return True if response else False
        except:
            return False

    def query(self, prompt: str):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": prompt},
            ],
            stream=self.stream,
            **self.kwargs,
        )
        answer = response.choices[0].message.content
        if answer:
            return True, answer
        else:
            return False, "Something went wrong..."