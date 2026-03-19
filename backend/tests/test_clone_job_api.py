from datetime import datetime, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api.routes_jobs import get_gpu_service, get_tmux_service
from app.core.settings import Settings, get_settings
from app.main import app
from app.models.job import JobMetadata


class FakeTmuxService:
    def __init__(self):
        self.existing_sessions: set[str] = set()

    def launch_session(self, session_name: str, launch_script: Path):
        self.existing_sessions.add(session_name)

    def stop_session(self, session_name: str):
        self.existing_sessions.discard(session_name)

    def kill_session(self, session_name: str):
        self.existing_sessions.discard(session_name)

    def session_exists(self, session_name: str) -> bool:
        return session_name in self.existing_sessions

    def capture_pane(self, session_name: str, lines: int = 200) -> str:
        return ""


class FakeGpuService:
    def list_gpus(self):
        return []


@pytest.fixture(autouse=True)
def clear_dependency_overrides():
    app.dependency_overrides = {}
    yield
    app.dependency_overrides = {}


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        project_root=Path("/home/fan/dev3/project-instinct"),
        registry_root=Path("/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry"),
        schemas_root=Path("/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas"),
        runtime_root=tmp_path,
        training_python=Path('/custom/training/python'),
    )
    job = JobMetadata(
        job_id="job-123",
        task_id="Instinct-Shadowing-WholeBody-Plane-G1-Play-v0",
        status="running",
        session_name="ui-source",
        runtime_dir=tmp_path / "jobs" / "job-123",
        workdir=Path("/home/fan/dev3/project-instinct/InstinctLab"),
        command=["python", "train.py", "--task=Instinct-Shadowing-WholeBody-Plane-G1-Play-v0", "--seed=42"],
        env={"CUDA_VISIBLE_DEVICES": "0"},
        created_at=datetime.now(timezone.utc),
    )
    job.runtime_dir.mkdir(parents=True, exist_ok=True)
    (job.runtime_dir / "job.json").write_text(job.model_dump_json(indent=2))

    app.dependency_overrides[get_tmux_service] = lambda: FakeTmuxService()
    app.dependency_overrides[get_gpu_service] = lambda: FakeGpuService()
    app.dependency_overrides[get_settings] = lambda: settings
    return TestClient(app)



def test_clone_job_creates_new_draft_from_previous_snapshot(client):
    clone_response = client.post('/api/jobs/job-123/clone')
    assert clone_response.status_code == 201
    body = clone_response.json()
    assert body['source_job_id'] == 'job-123'
    assert body['job_id'] != 'job-123'
    assert body['status'] == 'draft'
