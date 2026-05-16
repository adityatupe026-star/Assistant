from ollama import Client

import config


class OllamaClient:
    def __init__(self):
        self.client = Client(host=config.OLLAMA_HOST)
        self.default_model = config.DEFAULT_MODEL

    def chat(
        self,
        messages,
        model=None,
        temperature=config.TEMPERATURE,
    ):
        try:
            response = self.client.chat(
                model=model or self.default_model,
                messages=messages,
                options={"temperature": temperature},
            )

            return response["message"]["content"]
        except Exception as exc:
            raise RuntimeError(f"Ollama Error: {exc}") from exc

    def stream_chat(
        self,
        messages,
        model=None,
        temperature=config.TEMPERATURE,
    ):
        try:
            stream = self.client.chat(
                model=model or self.default_model,
                messages=messages,
                stream=True,
                options={"temperature": temperature},
            )

            for chunk in stream:
                content = chunk["message"]["content"]

                if content:
                    yield content
        except Exception as exc:
            raise RuntimeError(f"Ollama Stream Error: {exc}") from exc

    def health_check(self):
        try:
            self.client.ps()
            return True
        except Exception:
            return False
