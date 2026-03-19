from pathlib import Path

from app.core.settings import Settings
from app.services.registry_service import RegistryService
from app.services.schema_service import SchemaService


def test_project_instinct_manifest_points_to_train_script():
    settings = Settings(
        project_root="/home/fan/dev3/project-instinct",
        registry_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry",
        schemas_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas",
        runtime_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/runtime",
        training_python=Path('/usr/bin/python3'),
    )
    service = RegistryService(settings)

    task = service.get_task('Instinct-Shadowing-WholeBody-Plane-G1-Play-v0')

    assert 'scripts/instinct_rl/train.py' in ' '.join(task.launch.command)


def test_project_instinct_schema_exposes_only_safe_v1_runtime_fields():
    settings = Settings(
        project_root="/home/fan/dev3/project-instinct",
        registry_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry",
        schemas_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas",
        runtime_root="/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/runtime",
        training_python=Path('/usr/bin/python3'),
    )
    registry = RegistryService(settings)
    schema_service = SchemaService(settings)

    task = registry.get_task('Instinct-Shadowing-WholeBody-Plane-G1-Play-v0')
    schema = schema_service.load_from_path(registry.resolve_schema_path(task))

    field_keys = [field.key for section in schema.sections for field in section.fields]

    assert field_keys == [
        'gpu_id',
        'headless',
        'seed',
        'num_envs',
        'max_iterations',
        'logroot',
        'run_name',
    ]
