import config
from client import OllamaClient


class AIService:
    def __init__(self):
        self.client = OllamaClient()
        self.messages = [
            {
                "role": "system",
                "content": config.SYSTEM,
            }
        ]

    def ask(self, query):
        self.messages.append(
            {
                "role": "user",
                "content": query,
            }
        )

        full_response = ""

        for chunk in self.client.stream_chat(messages=self.messages):
            full_response += chunk
            yield chunk

        self.messages.append(
            {
                "role": "assistant",
                "content": full_response,
            }
        )
