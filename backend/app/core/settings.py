import os
import sys
import warnings
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel

from app.services.runtime_config_service import (
    RuntimeConfigService,
    validate_training_python,
)


class Settings(BaseModel):
    project_root: Path
    registry_root: Path
    schemas_root: Path
    runtime_root: Path
    training_python: Path


def _resolve_training_python(runtime_root: Path) -> Path:
    config_service = RuntimeConfigService(runtime_root)
    persisted = config_service.load_training_python()
    if persisted is not None:
        try:
            validate_training_python(persisted)
            return persisted
        except Exception:
            warnings.warn(
                f"Persisted training_python is invalid: {persisted}", RuntimeWarning
            )
    env_path = os.environ.get("UI_BRIDGE_TRAINING_PYTHON")
    if env_path is not None:
        env_path_obj = Path(env_path)
        try:
            validate_training_python(env_path_obj)
            return env_path_obj
        except Exception:
            warnings.warn(
                f"UI_BRIDGE_TRAINING_PYTHON is invalid: {env_path}", RuntimeWarning
            )
    return Path(sys.executable)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    backend_root = Path(__file__).resolve().parents[2]
    bridge_root = backend_root.parent
    runtime_root = bridge_root / "runtime"
    training_python = _resolve_training_python(runtime_root)
    return Settings(
        project_root=bridge_root.parent.parent,
        registry_root=bridge_root / "registry",
        schemas_root=bridge_root / "schemas",
        runtime_root=runtime_root,
        training_python=training_python,
    )
