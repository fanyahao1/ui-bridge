from pathlib import Path

from pydantic import BaseModel


class ProjectInfo(BaseModel):
    name: str
    root_dir: Path
    description: str | None = None
