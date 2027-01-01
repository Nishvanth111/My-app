import pytest
from intelligence.providers.registry import ProviderRegistry


def test_offline_provider_is_registered():
    registry = ProviderRegistry()
    assert registry.get("offline").name == "offline"


def test_unknown_provider_fails_explicitly():
    registry = ProviderRegistry()
    with pytest.raises(ValueError):
        registry.get("not-configured")
