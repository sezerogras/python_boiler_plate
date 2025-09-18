from typing import Optional

from app.core.config import settings
from app.services.ai.base import AIClient

try:
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover - opsiyonel
    OpenAI = None  # type: ignore


class OpenAIClient(AIClient):
    def __init__(self, model: str = "gpt-4o-mini"):
        if OpenAI is None:
            raise RuntimeError("openai paketi kurulu değil. `pip install openai` yapın.")
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = model

    def summarize(self, text: str, *, language: Optional[str] = None) -> str:
        system = (
            "You are a concise summarization assistant. Return a short, faithful summary."
        )
        if language:
            system += f" Respond in {language}."

        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": text},
            ],
            temperature=0.2,
            max_tokens=200,
        )
        return resp.choices[0].message.content or ""


