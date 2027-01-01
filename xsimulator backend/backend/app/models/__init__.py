from datetime import datetime, timezone
from typing import Any
from uuid import uuid4
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _uuid() -> str:
    return str(uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="1.0.0", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now, nullable=False)

    subsystems: Mapped[list["Subsystem"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    files: Mapped[list["FileRecord"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    integrations: Mapped[list["IntegrationRecord"]] = relationship(back_populates="project", cascade="all, delete-orphan")


class Subsystem(Base):
    __tablename__ = "subsystems"
    __table_args__ = (UniqueConstraint("project_id", "name", "version", name="uq_subsystem_proj_name_ver"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=_uuid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    owner: Mapped[str] = mapped_column(String(120), default="unassigned")
    status: Mapped[str] = mapped_column(String(32), default="draft", nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="0.1.0", nullable=False)
    parameters: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    dependencies: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    interface_info: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    project: Mapped["Project"] = relationship(back_populates="subsystems")
    files: Mapped[list["FileRecord"]] = relationship(back_populates="subsystem")
    models: Mapped[list["CadModel"]] = relationship(back_populates="subsystem", cascade="all, delete-orphan")
    simulations: Mapped[list["SimulationRun"]] = relationship(back_populates="subsystem", cascade="all, delete-orphan")
    telemetry: Mapped[list["TelemetryRecord"]] = relationship(back_populates="subsystem", cascade="all, delete-orphan")


class FileRecord(Base):
    __tablename__ = "files"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=_uuid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), index=True, nullable=False)
    subsystem_id: Mapped[str | None] = mapped_column(ForeignKey("subsystems.id", ondelete="SET NULL"), index=True, nullable=True)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    safe_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(32), nullable=False)
    storage_location: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    parent_file_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    project: Mapped["Project"] = relationship(back_populates="files")
    subsystem: Mapped["Subsystem | None"] = relationship(back_populates="files")


class CadModel(Base):
    __tablename__ = "models"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=_uuid)
    subsystem_id: Mapped[str] = mapped_column(ForeignKey("subsystems.id", ondelete="CASCADE"), index=True, nullable=False)
    file_id: Mapped[str] = mapped_column(ForeignKey("files.id", ondelete="RESTRICT"), nullable=False)
    format: Mapped[str] = mapped_column(String(16), nullable=False)
    version: Mapped[str] = mapped_column(String(32), default="1.0", nullable=False)
    generation_origin: Mapped[str] = mapped_column(String(64), default="uploaded", nullable=False)
    validation_status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    requires_external_conversion: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    subsystem: Mapped["Subsystem"] = relationship(back_populates="models")


class SimulationRun(Base):
    __tablename__ = "simulations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=_uuid)
    subsystem_id: Mapped[str] = mapped_column(ForeignKey("subsystems.id", ondelete="CASCADE"), index=True, nullable=False)
    simulation_type: Mapped[str] = mapped_column(String(64), nullable=False)
    model_tier: Mapped[str] = mapped_column(String(32), default="simplified_engineering", nullable=False)
    configuration: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="queued", nullable=False)
    progress: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    result_data: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    error_info: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    subsystem: Mapped["Subsystem"] = relationship(back_populates="simulations")


class TelemetryRecord(Base):
    __tablename__ = "telemetry"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=_uuid)
    source_id: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    subsystem_id: Mapped[str] = mapped_column(ForeignKey("subsystems.id", ondelete="CASCADE"), index=True, nullable=False)
    data_type: Mapped[str] = mapped_column(String(64), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    origin: Mapped[str] = mapped_column(String(32), nullable=False)
    gap_detected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    ingested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    subsystem: Mapped["Subsystem"] = relationship(back_populates="telemetry")


class IntegrationRecord(Base):
    __tablename__ = "integrations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=_uuid)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), index=True, nullable=False)
    related_subsystem_ids: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    interface_info: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    validation_status: Mapped[str] = mapped_column(String(32), default="incomplete", nullable=False)
    warnings: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)

    project: Mapped["Project"] = relationship(back_populates="integrations")
