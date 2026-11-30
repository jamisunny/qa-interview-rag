"""Step 6 — LLM client (EPAM AI DIAL or OpenAI): simple request → response."""
from __future__ import annotations

from typing import Iterator

from src import config
from src.openai_client import get_client


class LLMClient:
    def __init__(self, model: str = config.CHAT_MODEL, temperature: float = 0.2):
        self.client = get_client(config.CHAT_PROVIDER)
        self.model = model
        self.temperature = temperature

    def chat(self, messages: list[dict]) -> str:
        response = self.client.chat.completions.create(
            model=self.model, messages=messages, temperature=self.temperature
        )
        return response.choices[0].message.content or ""

    def stream(self, messages: list[dict]) -> Iterator[str]:
        """Yield the answer piece by piece (used by the Streamlit UI)."""
        response = self.client.chat.completions.create(
            model=self.model, messages=messages, temperature=self.temperature, stream=True
        )
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def ask(self, question: str) -> str:
        return self.chat([{"role": "user", "content": question}])


if __name__ == "__main__":
    # Quick manual check: python -m src.llm
    print(LLMClient().ask("Say hello and tell me which model you are in one sentence."))
