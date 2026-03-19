from datetime import datetime, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api.routes_jobs import get_gpu_service, get_tmux_service
from app.core.settings import Settings, get_settings
from app.main import app
from app.models.job import JobMetadata
from app.services.runtime_config_service import RuntimeConfigService
from app.services.runtime_service import RuntimeService


class FakeTmuxService:
    def __init__(self):
        self.launched: list[tuple[str, Path]] = []
        self.stopped: list[str] = []
        self.killed: list[str] = []
        self.existing_sessions: set[str] = set()

    def launch_session(self, session_name: str, launch_script: Path):
        self.launched.append((session_name, launch_script))
        self.existing_sessions.add(session_name)

    def stop_session(self, session_name: str):
        self.stopped.append(session_name)
        self.existing_sessions.discard(session_name)

    def kill_session(self, session_name: str):
        self.killed.append(session_name)
        self.existing_sessions.discard(session_name)

    def session_exists(self, session_name: str) -> bool:
        return session_name in self.existing_sessions

    def capture_pane(self, session_name: str, lines: int = 200) -> str:
        return ""


class FakeGpuService:
    def list_gpus(self):
        return [
            {
                "index": 0,
                "name": "NVIDIA RTX",
                "memory_used_mb": 1024,
                "memory_total_mb": 24576,
                "utilization_gpu_percent": 12,
            }
        ]


@pytest.fixture(autouse=True)
def clear_dependency_overrides():
    app.dependency_overrides = {}
    yield
    app.dependency_overrides = {}


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        project_root=Path("/home/fan/dev3/project-instinct"),
        registry_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry"
        ),
        schemas_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas"
        ),
        runtime_root=tmp_path,
        training_python=Path("/custom/training/python"),
    )
    tmux = FakeTmuxService()

    app.dependency_overrides[get_tmux_service] = lambda: tmux
    app.dependency_overrides[get_gpu_service] = lambda: FakeGpuService()
    app.dependency_overrides[get_settings] = lambda: settings

    return TestClient(app), settings, tmux


def test_create_job_returns_created_metadata(client):
    test_client, _, tmux = client

    response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {
                "runtime.execution.gpu_id": "0",
                "runtime.execution.seed": 42,
            },
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["task_id"] == "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0"
    assert body["status"] == "running"
    assert tmux.launched


def test_create_job_launch_script_uses_manifest_workdir(client):
    test_client, _, _ = client

    response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )

    assert response.status_code == 201
    body = response.json()
    launch_script = Path(body["runtime_dir"]) / "launch.sh"
    assert "cd /home/fan/dev3/project-instinct/InstinctLab" in launch_script.read_text()


def test_create_job_launch_script_uses_configured_training_python(client):
    test_client, _, _ = client

    response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )

    assert response.status_code == 201
    body = response.json()
    launch_script = Path(body["runtime_dir"]) / "launch.sh"
    launch_contents = launch_script.read_text()
    assert "/custom/training/python" in launch_contents
    assert "exec python " not in launch_contents


def test_create_job_launch_script_uses_persisted_runtime_after_runtime_update(tmp_path):
    runtime_root = tmp_path / "runtime"
    initial_settings = Settings(
        project_root=Path("/home/fan/dev3/project-instinct"),
        registry_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry"
        ),
        schemas_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas"
        ),
        runtime_root=runtime_root,
        training_python=Path("/custom/training/python"),
    )
    updated_training_python = "/home/fan/anaconda3/envs/InstinctLab/bin/python"
    tmux = FakeTmuxService()

    def load_settings_from_runtime_config() -> Settings:
        return Settings(
            project_root=Path("/home/fan/dev3/project-instinct"),
            registry_root=Path(
                "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry"
            ),
            schemas_root=Path(
                "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas"
            ),
            runtime_root=runtime_root,
            training_python=RuntimeConfigService(runtime_root).load_training_python()
            or Path("/custom/training/python"),
        )

    app.dependency_overrides[get_tmux_service] = lambda: tmux
    app.dependency_overrides[get_gpu_service] = lambda: FakeGpuService()
    app.dependency_overrides[get_settings] = lambda: initial_settings
    client = TestClient(app)

    try:
        update_response = client.put(
            "/api/runtime", json={"training_python": updated_training_python}
        )
        app.dependency_overrides[get_settings] = load_settings_from_runtime_config
        create_response = client.post(
            "/api/jobs",
            json={
                "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
                "values": {"runtime.execution.gpu_id": "0"},
            },
        )
    finally:
        app.dependency_overrides = {}

    assert update_response.status_code == 200
    assert create_response.status_code == 201
    body = create_response.json()
    launch_script = Path(body["runtime_dir"]) / "launch.sh"
    launch_contents = launch_script.read_text()
    assert updated_training_python in launch_contents
    assert "exec python " not in launch_contents


def test_list_jobs_repairs_legacy_launch_script_with_configured_bootstrap(
    client, monkeypatch
):
    test_client, settings, tmux = client
    job_dir = settings.runtime_root / "jobs" / "job-legacy-bootstrap"
    setup_script = Path("/home/fan/isaaclab2.1.0/_isaac_sim/setup_conda_env.sh")
    monkeypatch.setattr(
        RuntimeService,
        "_discover_isaac_sim_setup_script",
        lambda self: setup_script,
        raising=False,
    )
    legacy_job = JobMetadata(
        job_id="job-legacy-bootstrap",
        task_id="Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
        status="running",
        session_name="ui-legacy-bootstrap",
        runtime_dir=job_dir,
        workdir=Path("/home/fan/dev3/project-instinct/InstinctLab"),
        command=["python", "scripts/instinct_rl/train.py", "--task=Task-v0"],
        env={"CUDA_VISIBLE_DEVICES": "0"},
        created_at=datetime.now(timezone.utc),
    )
    job_dir.mkdir(parents=True, exist_ok=True)
    (job_dir / "job.json").write_text(legacy_job.model_dump_json(indent=2))
    (job_dir / "launch.sh").write_text(
        "#!/usr/bin/env bash\nset -euo pipefail\nexec python scripts/instinct_rl/train.py --task=Task-v0\n"
    )
    tmux.existing_sessions.clear()

    response = test_client.get("/api/jobs")

    assert response.status_code == 200
    launch_contents = (job_dir / "launch.sh").read_text()
    assert (
        "source /home/fan/isaaclab2.1.0/_isaac_sim/setup_conda_env.sh"
        in launch_contents
    )
    assert (
        "exec /custom/training/python scripts/instinct_rl/train.py --task=Task-v0"
        in launch_contents
    )


def test_get_job_returns_job_detail(client):
    test_client, _, _ = client
    create_response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )
    job_id = create_response.json()["job_id"]

    response = test_client.get(f"/api/jobs/{job_id}")

    assert response.status_code == 200
    assert response.json()["job_id"] == job_id


def test_stop_job_updates_job_status(client):
    test_client, settings, tmux = client
    create_response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )
    job_id = create_response.json()["job_id"]

    response = test_client.post(f"/api/jobs/{job_id}/stop")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "stopped"
    assert body["ended_at"] is not None
    assert tmux.stopped

    saved_job = JobMetadata.model_validate_json(
        (settings.runtime_root / "jobs" / job_id / "job.json").read_text()
    )
    assert saved_job.status == "stopped"
    assert saved_job.ended_at is not None


def test_stop_job_marks_missing_session_as_stopped(client):
    test_client, settings, tmux = client
    create_response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )
    job_id = create_response.json()["job_id"]
    tmux.existing_sessions.clear()

    response = test_client.post(f"/api/jobs/{job_id}/stop")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "stopped"
    assert body["ended_at"] is not None
    assert tmux.stopped == []
    saved_job = JobMetadata.model_validate_json(
        (settings.runtime_root / "jobs" / job_id / "job.json").read_text()
    )
    assert saved_job.status == "stopped"
    assert saved_job.ended_at is not None


def test_kill_job_updates_job_status(client):
    test_client, settings, tmux = client
    create_response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )
    job_id = create_response.json()["job_id"]

    response = test_client.delete(f"/api/jobs/{job_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "killed"
    assert body["ended_at"] is not None
    assert tmux.killed

    saved_job = JobMetadata.model_validate_json(
        (settings.runtime_root / "jobs" / job_id / "job.json").read_text()
    )
    assert saved_job.status == "killed"
    assert saved_job.ended_at is not None


def test_kill_job_marks_missing_session_as_killed(client):
    test_client, settings, tmux = client
    create_response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )
    job_id = create_response.json()["job_id"]
    tmux.existing_sessions.clear()

    response = test_client.delete(f"/api/jobs/{job_id}")

    assert response.status_code == 200
    assert response.json()["status"] == "killed"
    assert response.json()["ended_at"] is not None
    assert tmux.killed == []
    saved_job = JobMetadata.model_validate_json(
        (settings.runtime_root / "jobs" / job_id / "job.json").read_text()
    )
    assert saved_job.status == "killed"
    assert saved_job.ended_at is not None


def test_stop_job_rejects_when_already_terminal(client):
    test_client, settings, tmux = client
    create_response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )
    job_id = create_response.json()["job_id"]

    first_response = test_client.post(f"/api/jobs/{job_id}/stop")
    assert first_response.status_code == 200

    job_path = settings.runtime_root / "jobs" / job_id / "job.json"
    saved_before = JobMetadata.model_validate_json(job_path.read_text())

    second_response = test_client.post(f"/api/jobs/{job_id}/stop")
    assert second_response.status_code == 409
    assert "already terminated" in second_response.json()["detail"]

    saved_after = JobMetadata.model_validate_json(job_path.read_text())
    assert saved_after.status == saved_before.status == "stopped"
    assert saved_after.ended_at == saved_before.ended_at
    assert len(tmux.stopped) == 1


def test_kill_job_rejects_when_already_terminal(client):
    test_client, settings, tmux = client
    create_response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )
    job_id = create_response.json()["job_id"]

    first_response = test_client.delete(f"/api/jobs/{job_id}")
    assert first_response.status_code == 200
    assert first_response.json()["status"] == "killed"

    job_path = settings.runtime_root / "jobs" / job_id / "job.json"
    assert job_path.exists()

    second_response = test_client.delete(f"/api/jobs/{job_id}")
    assert second_response.status_code == 200
    assert second_response.json()["deleted"] == job_id

    assert not job_path.exists()
    assert len(tmux.killed) == 1


def test_stop_then_kill_rejected_for_terminal_job(client):
    test_client, settings, tmux = client
    create_response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )
    job_id = create_response.json()["job_id"]

    stop_response = test_client.post(f"/api/jobs/{job_id}/stop")
    assert stop_response.status_code == 200
    assert stop_response.json()["status"] == "stopped"

    job_path = settings.runtime_root / "jobs" / job_id / "job.json"
    assert job_path.exists()

    kill_response = test_client.delete(f"/api/jobs/{job_id}")
    assert kill_response.status_code == 200
    assert kill_response.json()["deleted"] == job_id

    assert not job_path.exists()
    assert len(tmux.stopped) == 1
    assert tmux.killed == []


def test_get_job_logs_reads_stdout_file_when_tmux_session_is_missing(client):
    test_client, settings, tmux = client
    create_response = test_client.post(
        "/api/jobs",
        json={
            "task_id": "Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
            "values": {"runtime.execution.gpu_id": "0"},
        },
    )
    job_id = create_response.json()["job_id"]
    job_dir = settings.runtime_root / "jobs" / job_id
    (job_dir / "stdout.log").write_text("line1\nline2\n")
    tmux.existing_sessions.clear()

    response = test_client.get(f"/api/jobs/{job_id}/logs")

    assert response.status_code == 200
    assert response.json()["lines"] == ["line1", "line2"]


def test_list_gpus_returns_service_results(client):
    test_client, _, _ = client

    response = test_client.get("/api/gpus")

    assert response.status_code == 200
    assert response.json()["gpus"][0]["index"] == 0
