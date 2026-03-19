from pathlib import Path

from app.core.settings import Settings
from app.services.registry_service import RegistryService


def test_registry_loads_project_instinct_task():
    settings = Settings(
        project_root="/home/fan/dev3/project-instinct",
        registry_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry",
        schemas_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas",
        runtime_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/runtime",
        training_python=Path('/usr/bin/python3'),
    )
    service = RegistryService(settings)
    tasks = service.list_tasks()
    task_ids = {task.task.id for task in tasks}

    assert 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0' in task_ids


def test_registry_auto_indexes_instinctlab_registered_tasks():
    settings = Settings(
        project_root="/home/fan/dev3/project-instinct",
        registry_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry",
        schemas_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas",
        runtime_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/runtime",
        training_python=Path('/usr/bin/python3'),
    )
    service = RegistryService(settings)

    task_ids = {task.task.id for task in service.list_tasks()}

    assert {
        'Instinct-Shadowing-WholeBody-Plane-G1-v0',
        'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'Instinct-Interaction-G1-v0',
        'Instinct-Interaction-G1-Play-v0',
        'Instinct-Parkour-Target-Amp-G1-v0',
        'Instinct-Parkour-Target-Amp-G1-Play-v0',
        'Instinct-Locomotion-Flat-G1-v0',
        'Instinct-Locomotion-Flat-G1-Play-v0',
    }.issubset(task_ids)
