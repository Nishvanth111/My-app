from enum import StrEnum
from uuid import uuid4
from pydantic import BaseModel, Field
from shared.models import ModelGenerationRequest


class ModelJobStatus(StrEnum):
    RECEIVED = "received"
    VALIDATING = "validating"
    NEEDS_INFORMATION = "needs_information"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REJECTED = "rejected"


class ModelGenerationJob(BaseModel):
    job_id: str = Field(default_factory=lambda: str(uuid4()))
    status: ModelJobStatus = ModelJobStatus.RECEIVED
    request: ModelGenerationRequest
    missing_information: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    model_uri: str | None = None
    format: str | None = None
    geometry_class: str = "preliminary"
    validation_evidence: list[str] = Field(default_factory=list)


def assess_model_request(request: ModelGenerationRequest) -> ModelGenerationJob:
    missing: list[str] = []
    if not request.dimensions:
        missing.append("At least one dimension is required for a dimensioned model.")
    if not request.units:
        missing.append("Units must be specified.")
    if not request.reference_description and not request.reference_file_ids:
        missing.append("Provide a reference description or reference file.")
    warnings = [
        "A single image cannot establish hidden geometry or exact scale.",
        "Generated mesh geometry is not automatically parametric CAD.",
        "Mechanical accuracy requires independent validation.",
    ]
    return ModelGenerationJob(
        request=request,
        status=ModelJobStatus.NEEDS_INFORMATION if missing else ModelJobStatus.QUEUED,
        missing_information=missing,
        warnings=warnings,
    )


def attach_generation_result(
    job: ModelGenerationJob, *, model_uri: str, model_format: str,
    validation_evidence: list[str] | None = None
) -> ModelGenerationJob:
    allowed = {"glb", "gltf", "stl", "obj"}
    normalized = model_format.lower().lstrip(".")
    if normalized not in allowed:
        raise ValueError(f"Unsupported model format: {model_format}")
    if not model_uri.strip():
        raise ValueError("model_uri cannot be empty")
    return job.model_copy(update={
        "status": ModelJobStatus.COMPLETED,
        "model_uri": model_uri,
        "format": normalized,
        "geometry_class": "preliminary",
        "validation_evidence": validation_evidence or [],
    })
