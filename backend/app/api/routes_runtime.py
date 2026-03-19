from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.settings import Settings, get_settings
from app.services.runtime_config_service import (
    RuntimeConfigService,
    TrainingPythonValidationError,
)

router = APIRouter(prefix="/api", tags=["runtime"])


class UpdateRuntimeConfigRequest(BaseModel):
    training_python: str


@router.get("/runtime")
def get_runtime(settings: Settings = Depends(get_settings)) -> dict[str, str]:
    return {"training_python": str(settings.training_python)}


@router.put("/runtime")
def update_runtime(
    payload: UpdateRuntimeConfigRequest, settings: Settings = Depends(get_settings)
) -> dict[str, str]:
    try:
        settings.training_python = RuntimeConfigService(
            settings.runtime_root
        ).save_training_python(Path(payload.training_python))
    except TrainingPythonValidationError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    return {"training_python": str(settings.training_python)}
