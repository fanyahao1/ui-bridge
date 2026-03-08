from app.core.settings import Settings
from app.services.registry_service import RegistryService


def test_registry_loads_project_instinct_task():
    settings = Settings(
        project_root="/home/fan/dev3/project-instinct",
        registry_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry",
        schemas_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas",
        runtime_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/runtime",
    )
    service = RegistryService(settings)
    tasks = service.list_tasks()
    assert len(tasks) == 1
    assert tasks[0].task.id == 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0'
