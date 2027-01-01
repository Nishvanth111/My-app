from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    status: str = "active"
    version: str = "1.0.0"


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: str | None = None
    version: str | None = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: str
    status: str
    version: str
    created_at: datetime
    updated_at: datetime


class SubsystemCreate(BaseModel):
    project_id: str
    name: str = Field(min_length=1, max_length=120)
    category: str
    description: str = ""
    owner: str = "unassigned"
    status: str = "draft"
    version: str = "0.1.0"
    parameters: dict[str, Any] = Field(default_factory=dict)
    dependencies: list[str] = Field(default_factory=list)
    interface_info: dict[str, Any] = Field(default_factory=dict)


class SubsystemUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    description: str | None = None
    owner: str | None = None
    status: str | None = None
    version: str | None = None
    parameters: dict[str, Any] | None = None
    dependencies: list[str] | None = None
    interface_info: dict[str, Any] | None = None


class SubsystemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    name: str
    category: str
    description: str
    owner: str
    status: str
    version: str
    parameters: dict[str, Any]
    dependencies: list[str]
    interface_info: dict[str, Any]


class FileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    subsystem_id: str | None
    file_name: str
    safe_name: str
    file_type: str
    storage_location: str
    file_size: int
    sha256: str
    version: int
    parent_file_id: str | None
    metadata_json: dict[str, Any]
    uploaded_at: datetime


class CalculationRequest(BaseModel):
    domain: Literal["math", "mechanics", "thermal", "orbital", "electrical"]
    operation: str
    inputs: dict[str, Any]
    units: dict[str, str] = Field(default_factory=dict)
    assumptions: list[str] = Field(default_factory=list)


class CalculationResponse(BaseModel):
    domain: str
    operation: str
    inputs: dict[str, Any]
    input_units: dict[str, str]
    assumptions: list[str]
    method: str
    outputs: dict[str, Any]
    output_units: dict[str, str]
    validation: dict[str, Any]


class SimulationCreate(BaseModel):
    subsystem_id: str
    simulation_type: Literal["thermal_balance", "orbital_two_body"]
    model_tier: Literal["demonstration", "simplified_engineering", "validated_engineering"] = "simplified_engineering"
    configuration: dict[str, Any] = Field(default_factory=dict)


class SimulationControl(BaseModel):
    action: Literal["pause", "resume", "stop"]


class SimulationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    subsystem_id: str
    simulation_type: str
    model_tier: str
    configuration: dict[str, Any]
    status: str
    progress: float
    started_at: datetime | None
    ended_at: datetime | None
    result_data: dict[str, Any] | None
    error_info: dict[str, Any] | None


class TelemetryMessage(BaseModel):
    source_id: str = Field(min_length=1, max_length=120)
    subsystem_id: str = Field(min_length=1, max_length=64)
    timestamp: datetime
    data_type: str = Field(min_length=1, max_length=64)
    value: float
    unit: str = Field(min_length=1, max_length=32)
    origin: Literal["real", "simulated", "estimated", "ai_generated"]


class IntegrationValidateRequest(BaseModel):
    project_id: str
    related_subsystem_ids: list[str] = Field(min_length=2)
    interface_info: dict[str, Any] = Field(default_factory=dict)


class IntegrationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    related_subsystem_ids: list[str]
    interface_info: dict[str, Any]
    validation_status: str
    warnings: list[str]
