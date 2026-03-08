from pathlib import Path

import yaml

from app.core.settings import Settings
from app.models.task_manifest import TaskManifest


class RegistryService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def list_tasks(self) -> list[TaskManifest]:
        tasks: list[TaskManifest] = []
        for manifest_path in sorted(self.settings.registry_root.glob("projects/**/manifests/*.yaml")):
            data = yaml.safe_load(manifest_path.read_text()) or {}
            tasks.append(TaskManifest.model_validate(data))
        return tasks

    def get_task(self, task_id: str) -> TaskManifest:
        for task in self.list_tasks():
            if task.task.id == task_id:
                return task
        raise KeyError(task_id)

    def resolve_schema_path(self, manifest: TaskManifest) -> Path:
        schema_ref = Path(manifest.editable.schema_file)
        if schema_ref.is_absolute():
            return schema_ref
        project_schema = self.settings.schemas_root / manifest.project.name / schema_ref.name
        if project_schema.exists():
            return project_schema
        return self.settings.registry_root / schema_ref
