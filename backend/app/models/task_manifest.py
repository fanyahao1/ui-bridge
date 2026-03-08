from pathlib import Path

from pydantic import BaseModel

from app.models.project import ProjectInfo


class TaskInfo(BaseModel):
    id: str
    label: str
    description: str | None = None


class LaunchConfig(BaseModel):
    workdir: Path
    command: list[str]
    default_env: dict[str, str] = {}


class RuntimeConfig(BaseModel):
    supports_gpu_select: bool = False


class EditableConfig(BaseModel):
    schema_file: str


class TaskManifest(BaseModel):
    version: int
    project: ProjectInfo
    task: TaskInfo
    launch: LaunchConfig
    runtime: RuntimeConfig
    editable: EditableConfig
