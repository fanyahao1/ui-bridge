from app.models.schema import EditableSchema, SchemaField, SchemaSection
from app.models.task_manifest import TaskManifest
from app.services.override_service import OverrideService


def test_override_service_builds_env_and_cli_args():
    manifest = TaskManifest(
        version=1,
        project={"name": "project-instinct", "root_dir": "/tmp/project"},
        task={"id": "Task-v0", "label": "Task"},
        launch={"workdir": "/tmp/project", "command": ["python", "train.py"]},
        runtime={"supports_gpu_select": True},
        editable={"schema_file": "./schema.yaml"},
    )
    schema = EditableSchema(
        sections=[
            SchemaSection(
                id="runtime.execution",
                label="Runtime",
                fields=[
                    SchemaField(
                        key="gpu_id",
                        type="string",
                        override={"mode": "env_var", "target": "CUDA_VISIBLE_DEVICES"},
                    ),
                    SchemaField(
                        key="seed",
                        type="int",
                        override={"mode": "cli_arg", "target": "--seed"},
                    ),
                    SchemaField(
                        key="num_envs",
                        type="int",
                        override={"mode": "cli_arg", "target": "--num_envs"},
                    ),
                    SchemaField(
                        key="runtime_note",
                        type="string",
                        override={"mode": "temp_file", "target": "runtime.note"},
                    ),
                ],
            )
        ]
    )
    service = OverrideService()
    result = service.build(
        manifest=manifest,
        schema=schema,
        values={
            "runtime.execution.gpu_id": "1",
            "runtime.execution.seed": 42,
            "runtime.execution.num_envs": 2048,
            "runtime.execution.runtime_note": "hello",
        },
    )
    assert result.env["CUDA_VISIBLE_DEVICES"] == "1"
    assert "--seed=42" in result.cli_args
    assert "--num_envs=2048" in result.cli_args
    assert result.temp_file_payload == {"runtime": {"note": "hello"}}


def test_override_service_bool_flag_true_string_adds_flag_only():
    manifest = TaskManifest(
        version=1,
        project={"name": "project-instinct", "root_dir": "/tmp/project"},
        task={"id": "Task-v0", "label": "Task"},
        launch={"workdir": "/tmp/project", "command": ["python", "train.py"]},
        runtime={"supports_gpu_select": True},
        editable={"schema_file": "./schema.yaml"},
    )
    schema = EditableSchema(
        sections=[
            SchemaSection(
                id="runtime.execution",
                label="Runtime",
                fields=[
                    SchemaField(
                        key="headless",
                        type="bool",
                        override={"mode": "cli_arg", "target": "--headless"},
                    ),
                ],
            )
        ]
    )
    service = OverrideService()
    result = service.build(
        manifest=manifest,
        schema=schema,
        values={"runtime.execution.headless": "true"},
    )
    assert "--headless" in result.cli_args
    assert result.cli_args == ["--headless"]


def test_override_service_bool_flag_false_string_adds_nothing():
    manifest = TaskManifest(
        version=1,
        project={"name": "project-instinct", "root_dir": "/tmp/project"},
        task={"id": "Task-v0", "label": "Task"},
        launch={"workdir": "/tmp/project", "command": ["python", "train.py"]},
        runtime={"supports_gpu_select": True},
        editable={"schema_file": "./schema.yaml"},
    )
    schema = EditableSchema(
        sections=[
            SchemaSection(
                id="runtime.execution",
                label="Runtime",
                fields=[
                    SchemaField(
                        key="headless",
                        type="bool",
                        override={"mode": "cli_arg", "target": "--headless"},
                    ),
                ],
            )
        ]
    )
    service = OverrideService()
    result = service.build(
        manifest=manifest,
        schema=schema,
        values={"runtime.execution.headless": "false"},
    )
    assert "--headless" not in result.cli_args
    assert result.cli_args == []


def test_override_service_bool_native_true_adds_flag_only():
    manifest = TaskManifest(
        version=1,
        project={"name": "project-instinct", "root_dir": "/tmp/project"},
        task={"id": "Task-v0", "label": "Task"},
        launch={"workdir": "/tmp/project", "command": ["python", "train.py"]},
        runtime={"supports_gpu_select": True},
        editable={"schema_file": "./schema.yaml"},
    )
    schema = EditableSchema(
        sections=[
            SchemaSection(
                id="runtime.execution",
                label="Runtime",
                fields=[
                    SchemaField(
                        key="headless",
                        type="bool",
                        override={"mode": "cli_arg", "target": "--headless"},
                    ),
                ],
            )
        ]
    )
    service = OverrideService()
    result = service.build(
        manifest=manifest,
        schema=schema,
        values={"runtime.execution.headless": True},
    )
    assert "--headless" in result.cli_args
    assert result.cli_args == ["--headless"]


def test_override_service_bool_flag_empty_string_adds_nothing():
    manifest = TaskManifest(
        version=1,
        project={"name": "project-instinct", "root_dir": "/tmp/project"},
        task={"id": "Task-v0", "label": "Task"},
        launch={"workdir": "/tmp/project", "command": ["python", "train.py"]},
        runtime={"supports_gpu_select": True},
        editable={"schema_file": "./schema.yaml"},
    )
    schema = EditableSchema(
        sections=[
            SchemaSection(
                id="runtime.execution",
                label="Runtime",
                fields=[
                    SchemaField(
                        key="headless",
                        type="bool",
                        override={"mode": "cli_arg", "target": "--headless"},
                    ),
                ],
            )
        ]
    )
    service = OverrideService()
    result = service.build(
        manifest=manifest,
        schema=schema,
        values={"runtime.execution.headless": ""},
    )
    assert "--headless" not in result.cli_args
    assert result.cli_args == []
