from abc import ABC, abstractmethod
from typing import Optional


class AIClient(ABC):
    @abstractmethod
    def summarize(self, text: str, *, language: Optional[str] = None) -> str:
        raise NotImplementedError


