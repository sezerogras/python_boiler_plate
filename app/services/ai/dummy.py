from typing import Optional

from app.services.ai.base import AIClient


class DummyAIClient(AIClient):
    def summarize(self, text: str, *, language: Optional[str] = None) -> str:
        prefix = "Özet: " if language in {"tr", "tr-TR"} else "Summary: "
        short = (text[:197] + "...") if len(text) > 200 else text
        return f"{prefix}{short}"


