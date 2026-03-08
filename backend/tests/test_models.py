from app.models.task_manifest import TaskManifest


def test_manifest_model_accepts_minimal_valid_payload():
    manifest = TaskManifest(
        version=1,
        project={"name": "project-instinct", "root_dir": "/tmp/project"},
        task={"id": "Task-v0", "label": "Task"},
        launch={"workdir": "/tmp/project", "command": ["python", "train.py"]},
        runtime={"supports_gpu_select": True},
        editable={"schema_file": "./schema.yaml"},
    )
    assert manifest.task.id == "Task-v0"
