from datetime import datetime
from pathlib import Path

from pydantic import BaseModel


class JobMetadata(BaseModel):
    job_id: str
    task_id: str
    status: str
    session_name: str
    runtime_dir: Path
    workdir: Path
    command: list[str]
    env: dict[str, str] = {}
    override_file: Path | None = None
    source_job_id: str | None = None
    created_at: datetime | None = None
    started_at: datetime | None = None
    ended_at: datetime | None = None
    exit_code: int | None = None
