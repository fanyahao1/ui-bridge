import json
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.settings import Settings, get_settings
from app.models.job import JobMetadata
from app.services.gpu_service import GpuService
from app.services.log_service import LogService
from app.services.override_service import OverrideService
from app.services.recovery_service import RecoveryService
from app.services.registry_service import RegistryService
from app.services.runtime_service import RuntimeService
from app.services.schema_service import SchemaService
from app.services.tmux_service import TmuxService

router = APIRouter(prefix="/api", tags=["jobs"])


class CreateJobRequest(BaseModel):
    task_id: str
    values: dict[str, object]


def get_tmux_service() -> TmuxService:
    return TmuxService()


def get_gpu_service() -> GpuService:
    return GpuService()


def get_log_service(
    tmux_service: TmuxService = Depends(get_tmux_service),
) -> LogService:
    return LogService(tmux_service=tmux_service)


def get_recovery_service(
    settings: Settings = Depends(get_settings),
    tmux_service: TmuxService = Depends(get_tmux_service),
) -> RecoveryService:
    return RecoveryService(
        runtime_root=settings.runtime_root,
        tmux_service=tmux_service,
        training_python=settings.training_python,
    )


def _job_file(runtime_root: Path, job_id: str) -> Path:
    return runtime_root / "jobs" / job_id / "job.json"


def _save_job(job: JobMetadata) -> JobMetadata:
    job_file = job.runtime_dir / "job.json"
    job_file.write_text(
        json.dumps(job.model_dump(mode="json"), indent=2, sort_keys=True)
    )
    return job


def _load_job(runtime_root: Path, job_id: str) -> JobMetadata:
    job_file = _job_file(runtime_root, job_id)
    if not job_file.exists():
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    return JobMetadata.model_validate(json.loads(job_file.read_text()))


def _list_jobs(runtime_root: Path) -> list[JobMetadata]:
    jobs_root = runtime_root / "jobs"
    if not jobs_root.exists():
        return []
    jobs: list[JobMetadata] = []
    for job_file in sorted(jobs_root.glob("*/job.json")):
        jobs.append(JobMetadata.model_validate(json.loads(job_file.read_text())))
    return jobs


_TERMINAL_STATUSES = {"stopped", "killed", "lost"}


@router.get("/gpus")
def list_gpus(
    gpu_service: GpuService = Depends(get_gpu_service),
) -> dict[str, list[dict]]:
    return {
        "gpus": [
            gpu.model_dump(mode="json") if hasattr(gpu, "model_dump") else gpu
            for gpu in gpu_service.list_gpus()
        ]
    }


@router.post("/jobs", status_code=201)
def create_job(
    payload: CreateJobRequest,
    settings: Settings = Depends(get_settings),
    tmux_service: TmuxService = Depends(get_tmux_service),
) -> dict:
    registry = RegistryService(settings)
    schema_service = SchemaService(settings)
    override_service = OverrideService()
    runtime_service = RuntimeService(settings.runtime_root, settings.training_python)

    try:
        task = registry.get_task(payload.task_id)
    except KeyError as error:
        raise HTTPException(
            status_code=404, detail=f"Task {payload.task_id} not found"
        ) from error

    schema = schema_service.load_from_path(registry.resolve_schema_path(task))
    overrides = override_service.build(task, schema, payload.values)
    command = [*task.launch.command, *overrides.cli_args]
    env = {**task.launch.default_env, **overrides.env}
    job = runtime_service.prepare_job(
        task_id=payload.task_id,
        workdir=task.launch.workdir,
        command=command,
        env=env,
        override_payload=overrides.temp_file_payload,
    )
    tmux_service.launch_session(job.session_name, job.runtime_dir / "launch.sh")
    job.status = "running"
    job.started_at = datetime.now(timezone.utc)
    return _save_job(job).model_dump(mode="json")


@router.get("/jobs")
def list_jobs(
    settings: Settings = Depends(get_settings),
    recovery_service: RecoveryService = Depends(get_recovery_service),
) -> dict[str, list[dict]]:
    recovery_service.reconcile_jobs()
    return {
        "jobs": [
            job.model_dump(mode="json") for job in _list_jobs(settings.runtime_root)
        ]
    }


@router.get("/jobs/{job_id}")
def get_job(job_id: str, settings: Settings = Depends(get_settings)) -> dict:
    return _load_job(settings.runtime_root, job_id).model_dump(mode="json")


@router.get("/jobs/{job_id}/logs")
def get_job_logs(
    job_id: str,
    settings: Settings = Depends(get_settings),
    log_service: LogService = Depends(get_log_service),
) -> dict[str, list[str]]:
    job = _load_job(settings.runtime_root, job_id)
    return {
        "lines": log_service.tail(
            job.runtime_dir / "stdout.log", session_name=job.session_name
        )
    }


@router.post("/jobs/{job_id}/stop")
def stop_job(
    job_id: str,
    settings: Settings = Depends(get_settings),
    tmux_service: TmuxService = Depends(get_tmux_service),
) -> dict:
    job = _load_job(settings.runtime_root, job_id)
    if job.status in _TERMINAL_STATUSES:
        raise HTTPException(status_code=409, detail=f"Job {job_id} already terminated")
    if tmux_service.session_exists(job.session_name):
        tmux_service.stop_session(job.session_name)
    job.status = "stopped"
    job.ended_at = job.ended_at or datetime.now(timezone.utc)
    return _save_job(job).model_dump(mode="json")


@router.delete("/jobs/{job_id}")
def delete_job(
    job_id: str,
    settings: Settings = Depends(get_settings),
    tmux_service: TmuxService = Depends(get_tmux_service),
) -> dict:
    job = _load_job(settings.runtime_root, job_id)
    if job.status not in _TERMINAL_STATUSES:
        if tmux_service.session_exists(job.session_name):
            tmux_service.kill_session(job.session_name)
        job.status = "killed"
        job.ended_at = job.ended_at or datetime.now(timezone.utc)
        _save_job(job)
        return job.model_dump(mode="json")
    import shutil

    if job.runtime_dir.exists():
        shutil.rmtree(job.runtime_dir)
    return {"deleted": job_id}


@router.post("/jobs/{job_id}/clone", status_code=201)
def clone_job(job_id: str, settings: Settings = Depends(get_settings)) -> dict:
    runtime_service = RuntimeService(settings.runtime_root, settings.training_python)
    source_job = _load_job(settings.runtime_root, job_id)
    cloned_job = runtime_service.clone_job(source_job)
    cloned_job.source_job_id = source_job.job_id
    return _save_job(cloned_job).model_dump(mode="json")
