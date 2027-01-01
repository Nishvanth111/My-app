from abc import ABC, abstractmethod
from typing import Any


class IntelligenceProvider(ABC):
    \"\"\"Provider-neutral interface. Implementations must keep credentials server-side.\"\"\"

    name: str

    @abstractmethod
    async def generate_structured(
        self, *, task: str, payload: dict[str, Any], response_schema: dict[str, Any]
    ) -> dict[str, Any]:
        raise NotImplementedError
