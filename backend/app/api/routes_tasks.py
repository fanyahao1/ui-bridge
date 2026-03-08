from fastapi import APIRouter, HTTPException

from app.core.settings import get_settings
from app.services.registry_service import RegistryService
from app.services.schema_service import SchemaService

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("")
def list_tasks() -> dict[str, list[dict]]:
    settings = get_settings()
    registry = RegistryService(settings)
    return {"tasks": [task.model_dump(mode="json") for task in registry.list_tasks()]}


@router.get("/{task_id}")
def get_task(task_id: str) -> dict:
    settings = get_settings()
    registry = RegistryService(settings)
    try:
        task = registry.get_task(task_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found") from error
    return task.model_dump(mode="json")


@router.get("/{task_id}/schema")
def get_task_schema(task_id: str) -> dict:
    settings = get_settings()
    registry = RegistryService(settings)
    schema_service = SchemaService(settings)
    try:
        task = registry.get_task(task_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found") from error
    schema = schema_service.load_from_path(registry.resolve_schema_path(task))
    return schema.model_dump(mode="json")
