from pathlib import Path
import re

import yaml

from app.core.settings import Settings
from app.models.task_manifest import TaskManifest


class RegistryService:
    _REGISTERED_TASK_ID_PATTERN = re.compile(r'id\s*=\s*["\'](Instinct-[^"\']+-v0)["\']')

    def __init__(self, settings: Settings):
        self.settings = settings

    def list_tasks(self) -> list[TaskManifest]:
        manifest_tasks = self._load_manifest_tasks()
        tasks_by_id = {task.task.id: task for task in manifest_tasks}
        template = manifest_tasks[0] if manifest_tasks else None

        for task_id in sorted(self._discover_instinctlab_task_ids()):
            if task_id in tasks_by_id:
                continue
            tasks_by_id[task_id] = self._build_auto_manifest(task_id, template)

        return [tasks_by_id[task_id] for task_id in sorted(tasks_by_id)]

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

    def _load_manifest_tasks(self) -> list[TaskManifest]:
        tasks: list[TaskManifest] = []
        for manifest_path in sorted(self.settings.registry_root.glob("projects/**/manifests/*.yaml")):
            data = yaml.safe_load(manifest_path.read_text()) or {}
            tasks.append(TaskManifest.model_validate(data))
        return tasks

    def _discover_instinctlab_task_ids(self) -> set[str]:
        tasks_root = self.settings.project_root / "InstinctLab" / "source" / "instinctlab" / "instinctlab" / "tasks"
        if not tasks_root.exists():
            return set()

        task_ids: set[str] = set()
        for init_path in sorted(tasks_root.glob("**/config/**/__init__.py")):
            source = init_path.read_text()
            task_ids.update(self._REGISTERED_TASK_ID_PATTERN.findall(source))
        return task_ids

    def _build_auto_manifest(self, task_id: str, template: TaskManifest | None) -> TaskManifest:
        project_name = template.project.name if template is not None else "project-instinct"
        project_description = template.project.description if template is not None else "Project Instinct Isaac Lab adapter"
        launch_workdir = template.launch.workdir if template is not None else self.settings.project_root / "InstinctLab"
        default_env = template.launch.default_env if template is not None else {}
        supports_gpu_select = template.runtime.supports_gpu_select if template is not None else True
        schema_file = template.editable.schema_file if template is not None else "g1-shadowing-play.schema.yaml"

        return TaskManifest.model_validate(
            {
                "version": 1,
                "project": {
                    "name": project_name,
                    "root_dir": str(self.settings.project_root),
                    "description": project_description,
                },
                "task": {
                    "id": task_id,
                    "label": task_id,
                    "description": "Auto-indexed from InstinctLab task registry.",
                },
                "launch": {
                    "workdir": str(launch_workdir),
                    "command": [
                        "python",
                        "scripts/instinct_rl/train.py",
                        f"--task={task_id}",
                    ],
                    "default_env": dict(default_env),
                },
                "runtime": {
                    "supports_gpu_select": supports_gpu_select,
                },
                "editable": {
                    "schema_file": schema_file,
                },
            }
        )
