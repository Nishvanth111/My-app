from .base import IntelligenceProvider
from .offline import OfflineProvider


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, IntelligenceProvider] = {}
        self.register(OfflineProvider())

    def register(self, provider: IntelligenceProvider) -> None:
        if not provider.name or provider.name in self._providers:
            raise ValueError(f"Provider name is empty or already registered: {provider.name!r}")
        self._providers[provider.name] = provider

    def get(self, name: str) -> IntelligenceProvider:
        try:
            return self._providers[name]
        except KeyError as exc:
            raise ValueError(f"Unknown intelligence provider: {name}") from exc

    def names(self) -> list[str]:
        return sorted(self._providers)
