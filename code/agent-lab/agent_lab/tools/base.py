from abc import ABC, abstractmethod

from pydantic import BaseModel


class Tool[TArgs: BaseModel](ABC):
    name: str
    description: str
    args_model: type[TArgs]
    timeout: float = 10.0
    requires_approval: bool = False

    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.args_model.model_json_schema(),
            },
        }

    @abstractmethod
    async def run(self, args: TArgs) -> str: ...
