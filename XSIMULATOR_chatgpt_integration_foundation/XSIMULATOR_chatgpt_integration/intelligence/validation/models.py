from pydantic import ValidationError
from shared.models import ModelGenerationRequest, EngineeringResult


def validate_model_request(data: dict) -> ModelGenerationRequest:
    return ModelGenerationRequest.model_validate(data)


def validate_engineering_result(data: dict) -> EngineeringResult:
    return EngineeringResult.model_validate(data)
