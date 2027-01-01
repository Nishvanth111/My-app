from datetime import datetime, timezone
from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Any


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class SimulationStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class DataClassification(StrEnum):
    MEASURED = "measured"
    SIMULATED = "simulated"
    ESTIMATED = "estimated"
    AI_GENERATED = "ai_generated"
    UNKNOWN = "unknown"


class Project(StrictModel):
    project_id: str
    name: str
    description: str = ""
    created_at: datetime = Field(default_factory=utc_now)


class Parameter(StrictModel):
    name: str
    value: float | str
    unit: str
    source: str = "unspecified"
    confidence: float | None = Field(default=None, ge=0, le=1)


class Subsystem(StrictModel):
    subsystem_id: str
    project_id: str
    name: str
    description: str = ""
    parameters: list[Parameter] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    coordinate_system: str | None = None


class FileReference(StrictModel):
    file_id: str
    project_id: str
    filename: str
    media_type: str | None = None
    storage_uri: str
    checksum_sha256: str | None = None
    uploaded_at: datetime = Field(default_factory=utc_now)


class Dimension(StrictModel):
    name: str
    value: float = Field(gt=0)
    unit: str


class ModelGenerationRequest(StrictModel):
    project_id: str
    subsystem_id: str
    reference_file_ids: list[str] = Field(default_factory=list)
    reference_description: str | None = None
    dimensions: list[Dimension] = Field(default_factory=list)
    units: str | None = None
    material_descriptions: list[str] = Field(default_factory=list)
    engineering_specifications: dict[str, Any] = Field(default_factory=dict)
    preferred_formats: list[str] = Field(default_factory=lambda: ["glb", "obj", "stl"])

    @field_validator("preferred_formats")
    @classmethod
    def supported_formats(cls, values: list[str]) -> list[str]:
        allowed = {"glb", "gltf", "stl", "obj"}
        invalid = sorted(set(v.lower().lstrip(".") for v in values) - allowed)
        if invalid:
            raise ValueError(f"Unsupported formats: {invalid}")
        return [v.lower().lstrip(".") for v in values]


class EngineeringResult(StrictModel):
    result_id: str
    simulation_id: str
    status: SimulationStatus
    data_classification: DataClassification = DataClassification.UNKNOWN
    values: dict[str, float | str]
    units: dict[str, str] = Field(default_factory=dict)
    assumptions: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)


class TelemetryPoint(StrictModel):
    timestamp: datetime
    subsystem_id: str
    parameter: str
    value: float
    unit: str
    classification: DataClassification = DataClassification.UNKNOWN


class ApiError(StrictModel):
    code: str
    message: str
    request_id: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)
