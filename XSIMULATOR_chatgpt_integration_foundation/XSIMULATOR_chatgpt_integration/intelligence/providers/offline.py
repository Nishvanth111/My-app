from typing import Any
from .base import IntelligenceProvider


class OfflineProvider(IntelligenceProvider):
    \"\"\"Deterministic no-network provider; never pretends to perform generative AI.\"\"\"

    name = "offline"

    async def generate_structured(
        self, *, task: str, payload: dict[str, Any], response_schema: dict[str, Any]
    ) -> dict[str, Any]:
        return {
            "provider": self.name,
            "task": task,
            "status": "not_performed",
            "message": (
                "No AI provider is configured. Use deterministic validation and "
                "interpretation services, or configure an optional provider."
            ),
            "input_received": True,
        }
