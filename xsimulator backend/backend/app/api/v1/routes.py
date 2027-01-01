from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, WebSocket, WebSocketDisconnect
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.calculations.engine import run_calculation
from app.core.config import settings
from app.database.session import get_db
from app.integration.validator import validate_subsystem_integration
from app.models import FileRecord, IntegrationRecord, Project, SimulationRun, Subsystem, TelemetryRecord
from app.schemas.contracts import (
    CalculationRequest,
    CalculationResponse,
    FileOut,
    IntegrationOut,
    IntegrationValidateRequest,
    ProjectCreate,
    ProjectOut,
    ProjectUpdate,
    SimulationControl,
    SimulationCreate,
    SimulationOut,
    SubsystemCreate,
    SubsystemOut,
    SubsystemUpdate,
    TelemetryMessage,
)
from app.services.storage import (
    CAD_CONVERSION_REQUIRED,
    LocalFilesystemStorage,
    compute_sha256,
    sanitize_filename,
    validate_file_upload,
)
from app.simulations.runner import execute_simulation, transition_simulation_status, utc_now
from app.telemetry.hub import telemetry_hub

router = APIRouter()
storage = LocalFilesystemStorage(settings.storage_local_root)


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict:
    db.execute(select(1))
    return {"status": "ok", "environment": settings.app_env, "storage_backend": settings.storage_backend}


@router.post("/projects", response_model=ProjectOut, status_code=201)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)) -> Project:
    proj = Project(**payload.model_dump())
    db.add(proj)
    db.commit()
    db.refresh(proj)
    return proj


@router.get("/projects", response_model=list[ProjectOut])
def list_projects(db: Session = Depends(get_db)) -> list[Project]:
    return list(db.scalars(select(Project).order_by(Project.created_at.desc())))


@router.get("/projects/{project_id}", response_model=ProjectOut)
def get_project(project_id: str, db: Session = Depends(get_db)) -> Project:
    proj = db.get(Project, project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    return proj


@router.put("/projects/{project_id}", response_model=ProjectOut)
def update_project(project_id: str, payload: ProjectUpdate, db: Session = Depends(get_db)) -> Project:
    proj = db.get(Project, project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(proj, k, v)
    db.commit()
    db.refresh(proj)
    return proj


@router.delete("/projects/{project_id}", status_code=204)
def delete_project(project_id: str, db: Session = Depends(get_db)) -> None:
    proj = db.get(Project, project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(proj)
    db.commit()


@router.post("/subsystems", response_model=SubsystemOut, status_code=201)
def create_subsystem(payload: SubsystemCreate, db: Session = Depends(get_db)) -> Subsystem:
    if not db.get(Project, payload.project_id):
        raise HTTPException(status_code=404, detail="Project not found")
    sub = Subsystem(**payload.model_dump())
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub


@router.get("/subsystems", response_model=list[SubsystemOut])
def list_subsystems(project_id: str | None = None, db: Session = Depends(get_db)) -> list[Subsystem]:
    stmt = select(Subsystem)
    if project_id:
        stmt = stmt.where(Subsystem.project_id == project_id)
    return list(db.scalars(stmt))


@router.get("/subsystems/{subsystem_id}", response_model=SubsystemOut)
def get_subsystem(subsystem_id: str, db: Session = Depends(get_db)) -> Subsystem:
    sub = db.get(Subsystem, subsystem_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Subsystem not found")
    return sub


@router.put("/subsystems/{subsystem_id}", response_model=SubsystemOut)
def update_subsystem(subsystem_id: str, payload: SubsystemUpdate, db: Session = Depends(get_db)) -> Subsystem:
    sub = db.get(Subsystem, subsystem_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Subsystem not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(sub, k, v)
    db.commit()
    db.refresh(sub)
    return sub


@router.delete("/subsystems/{subsystem_id}", status_code=204)
def delete_subsystem(subsystem_id: str, db: Session = Depends(get_db)) -> None:
    sub = db.get(Subsystem, subsystem_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Subsystem not found")
    db.delete(sub)
    db.commit()


@router.post("/files/upload", response_model=FileOut, status_code=201)
async def upload_file(
    project_id: str = Form(...),
    subsystem_id: str | None = Form(default=None),
    upload: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> FileRecord:
    if not db.get(Project, project_id):
        raise HTTPException(status_code=404, detail="Project not found")
    if subsystem_id and not db.get(Subsystem, subsystem_id):
        raise HTTPException(status_code=404, detail="Subsystem not found")

    content = await upload.read()
    safe_name = sanitize_filename(upload.filename or "file.bin")
    try:
        ext = validate_file_upload(safe_name, len(content), settings.max_upload_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    digest = compute_sha256(content)
    existing = list(db.scalars(select(FileRecord).where(FileRecord.project_id == project_id, FileRecord.safe_name == safe_name)))
    version = len(existing) + 1
    parent_id = existing[-1].id if existing else None
    key = f"{project_id}/v{version}_{digest[:12]}_{safe_name}"
    location = storage.save(key, content)

    record = FileRecord(
        project_id=project_id,
        subsystem_id=subsystem_id,
        file_name=upload.filename or safe_name,
        safe_name=safe_name,
        file_type=ext,
        storage_location=key if settings.storage_backend != "local" else location,
        file_size=len(content),
        sha256=digest,
        version=version,
        parent_file_id=parent_id,
        metadata_json={"requires_external_cad_conversion": ext in CAD_CONVERSION_REQUIRED},
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/files/{file_id}", response_model=FileOut)
def get_file_metadata(file_id: str, db: Session = Depends(get_db)) -> FileRecord:
    rec = db.get(FileRecord, file_id)
    if not rec:
        raise HTTPException(status_code=404, detail="File not found")
    return rec


@router.get("/files/{file_id}/download")
def download_file(file_id: str, db: Session = Depends(get_db)) -> Response:
    rec = db.get(FileRecord, file_id)
    if not rec:
        raise HTTPException(status_code=404, detail="File not found")
    key = f"{rec.project_id}/v{rec.version}_{rec.sha256[:12]}_{rec.safe_name}"
    data = storage.read(key)
    return Response(content=data, media_type="application/octet-stream", headers={"Content-Disposition": f'attachment; filename="{rec.safe_name}"'})


@router.post("/calculations", response_model=CalculationResponse)
def execute_calc(payload: CalculationRequest) -> dict:
    try:
        return run_calculation(payload.domain, payload.operation, payload.inputs, payload.units, payload.assumptions)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/simulations", response_model=SimulationOut, status_code=201)
def create_simulation(payload: SimulationCreate, db: Session = Depends(get_db)) -> SimulationRun:
    if not db.get(Subsystem, payload.subsystem_id):
        raise HTTPException(status_code=404, detail="Subsystem not found")

    run = SimulationRun(
        subsystem_id=payload.subsystem_id,
        simulation_type=payload.simulation_type,
        model_tier=payload.model_tier,
        configuration=payload.configuration,
        status="running",
        progress=0.0,
        started_at=utc_now(),
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    try:
        result = execute_simulation(payload.simulation_type, payload.model_tier, payload.configuration)
        run.result_data = result
        run.status = "completed"
        run.progress = 1.0
        run.ended_at = utc_now()
    except ValueError as exc:
        run.status = "failed"
        run.error_info = {"message": str(exc)}
        run.ended_at = utc_now()

    db.commit()
    db.refresh(run)
    return run


@router.get("/simulations/{simulation_id}", response_model=SimulationOut)
def get_simulation(simulation_id: str, db: Session = Depends(get_db)) -> SimulationRun:
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise HTTPException(status_code=404, detail="Simulation not found")
    return run


@router.post("/simulations/{simulation_id}/control", response_model=SimulationOut)
def control_simulation(simulation_id: str, payload: SimulationControl, db: Session = Depends(get_db)) -> SimulationRun:
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise HTTPException(status_code=404, detail="Simulation not found")
    try:
        run.status = transition_simulation_status(run.status, payload.action)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if run.status == "stopped":
        run.ended_at = utc_now()
    db.commit()
    db.refresh(run)
    return run


@router.get("/simulations/{simulation_id}/results")
def get_simulation_results(simulation_id: str, db: Session = Depends(get_db)) -> dict:
    run = db.get(SimulationRun, simulation_id)
    if not run:
        raise HTTPException(status_code=404, detail="Simulation not found")
    return {
        "simulation_id": run.id,
        "status": run.status,
        "model_tier": run.model_tier,
        "results": run.result_data,
        "error_info": run.error_info,
    }


@router.post("/integrations/validate", response_model=IntegrationOut, status_code=201)
def validate_integration(payload: IntegrationValidateRequest, db: Session = Depends(get_db)) -> IntegrationRecord:
    if not db.get(Project, payload.project_id):
        raise HTTPException(status_code=404, detail="Project not found")
    subs = [s for sid in payload.related_subsystem_ids if (s := db.get(Subsystem, sid)) is not None]
    status, warnings = validate_subsystem_integration(subs, payload.interface_info)
    rec = IntegrationRecord(
        project_id=payload.project_id,
        related_subsystem_ids=payload.related_subsystem_ids,
        interface_info=payload.interface_info,
        validation_status=status,
        warnings=warnings,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec


@router.get("/telemetry/status")
def telemetry_status(db: Session = Depends(get_db)) -> dict:
    total_records = db.query(TelemetryRecord).count()
    return {**telemetry_hub.status(), "persisted_records": total_records}


@router.websocket("/ws/telemetry")
async def telemetry_ws(websocket: WebSocket, db: Session = Depends(get_db)) -> None:
    await telemetry_hub.connect(websocket)
    try:
        while True:
            raw = await websocket.receive_json()
            msg = TelemetryMessage.model_validate(raw)
            gap = telemetry_hub.record_source(msg.source_id, msg.timestamp)
            if db.get(Subsystem, msg.subsystem_id):
                rec = TelemetryRecord(
                    source_id=msg.source_id,
                    subsystem_id=msg.subsystem_id,
                    data_type=msg.data_type,
                    value=msg.value,
                    unit=msg.unit,
                    origin=msg.origin,
                    gap_detected=gap,
                    timestamp=msg.timestamp,
                )
                db.add(rec)
                db.commit()
            await telemetry_hub.broadcast({**msg.model_dump(mode="json"), "gap_detected": gap})
    except WebSocketDisconnect:
        telemetry_hub.disconnect(websocket)
