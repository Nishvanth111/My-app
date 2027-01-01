from pydantic_settings import BaseSettings, SettingsConfigDict


class IntelligenceSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")

    INTELLIGENCE_PROVIDER: str = "offline"
    INTELLIGENCE_TIMEOUT_SECONDS: float = 30.0
    INTELLIGENCE_MAX_RETRIES: int = 1

    def validate_runtime(self) -> "IntelligenceSettings":
        if self.INTELLIGENCE_TIMEOUT_SECONDS <= 0:
            raise ValueError("INTELLIGENCE_TIMEOUT_SECONDS must be positive")
        if self.INTELLIGENCE_MAX_RETRIES < 0:
            raise ValueError("INTELLIGENCE_MAX_RETRIES cannot be negative")
        return self
