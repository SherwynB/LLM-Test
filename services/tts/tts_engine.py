from abc import ABC, abstractmethod


class TTSEngine(ABC):

    @abstractmethod
    def generate(
        self,
        text: str,
        language: str = "en"
    ) -> bytes:
        pass