class IntelligenceError(Exception):
    code = "INTELLIGENCE_ERROR"

    def __init__(self, message: str, *, retryable: bool = False):
        super().__init__(message)
        self.message = message
        self.retryable = retryable


class ProviderUnavailableError(IntelligenceError):
    code = "PROVIDER_UNAVAILABLE"


class ProviderTimeoutError(IntelligenceError):
    code = "PROVIDER_TIMEOUT"


class InvalidProviderResponseError(IntelligenceError):
    code = "INVALID_PROVIDER_RESPONSE"


class ValidationFailure(IntelligenceError):
    code = "VALIDATION_FAILURE"
