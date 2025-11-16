from abc import abstractmethod

class BaseAssistant:
    def __init__(self):
        pass

    @abstractmethod
    async def review(self, context: str) -> str:
        pass
