from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel


class Settings(BaseModel):
    project_root: Path
    registry_root: Path
    schemas_root: Path
    runtime_root: Path


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    backend_root = Path(__file__).resolve().parents[2]
    bridge_root = backend_root.parent
    return Settings(
        project_root=bridge_root.parent.parent,
        registry_root=bridge_root / "registry",
        schemas_root=bridge_root / "schemas",
        runtime_root=bridge_root / "runtime",
    )
