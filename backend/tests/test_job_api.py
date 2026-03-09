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
        registry_root=Path("/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry"),
        schemas_root=Path("/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas"),
        runtime_root=tmp_path,
    )
    tmux = FakeTmuxService()

    app.dependency_overrides[get_tmux_service] = lambda: tmux
    app.dependency_overrides[get_gpu_service] = lambda: FakeGpuService()
    app.dependency_overrides[get_settings] = lambda: settings

    return TestClient(app), settings, tmux


def test_create_job_returns_created_metadata(client):
    test_client, _, tmux = client

    response = test_client.post('/api/jobs', json={
        'task_id': 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'values': {
            'runtime.execution.gpu_id': '0',
            'runtime.execution.seed': 42,
        },
    })

    assert response.status_code == 201
    body = response.json()
    assert body['task_id'] == 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0'
    assert body['status'] == 'running'
    assert tmux.launched


def test_create_job_launch_script_uses_manifest_workdir(client):
    test_client, _, _ = client

    response = test_client.post('/api/jobs', json={
        'task_id': 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'values': {'runtime.execution.gpu_id': '0'},
    })

    assert response.status_code == 201
    body = response.json()
    launch_script = Path(body['runtime_dir']) / 'launch.sh'
    assert "cd /home/fan/dev3/project-instinct/InstinctLab" in launch_script.read_text()


def test_list_jobs_returns_created_jobs(client):
    test_client, _, _ = client
    create_response = test_client.post('/api/jobs', json={
        'task_id': 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'values': {'runtime.execution.gpu_id': '0'},
    })
    job_id = create_response.json()['job_id']

    response = test_client.get('/api/jobs')

    assert response.status_code == 200
    assert response.json()['jobs'][0]['job_id'] == job_id



def test_get_job_returns_job_detail(client):
    test_client, _, _ = client
    create_response = test_client.post('/api/jobs', json={
        'task_id': 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'values': {'runtime.execution.gpu_id': '0'},
    })
    job_id = create_response.json()['job_id']

    response = test_client.get(f'/api/jobs/{job_id}')

    assert response.status_code == 200
    assert response.json()['job_id'] == job_id



def test_stop_job_updates_job_status(client):
    test_client, _, tmux = client
    create_response = test_client.post('/api/jobs', json={
        'task_id': 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'values': {'runtime.execution.gpu_id': '0'},
    })
    job_id = create_response.json()['job_id']

    response = test_client.post(f'/api/jobs/{job_id}/stop')

    assert response.status_code == 200
    assert response.json()['status'] == 'stopping'
    assert tmux.stopped



def test_stop_job_marks_missing_session_as_stopped(client):
    test_client, settings, tmux = client
    create_response = test_client.post('/api/jobs', json={
        'task_id': 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'values': {'runtime.execution.gpu_id': '0'},
    })
    job_id = create_response.json()['job_id']
    tmux.existing_sessions.clear()

    response = test_client.post(f'/api/jobs/{job_id}/stop')

    assert response.status_code == 200
    assert response.json()['status'] == 'stopped'
    assert tmux.stopped == []
    saved_job = JobMetadata.model_validate_json((settings.runtime_root / 'jobs' / job_id / 'job.json').read_text())
    assert saved_job.status == 'stopped'



def test_kill_job_updates_job_status(client):
    test_client, _, tmux = client
    create_response = test_client.post('/api/jobs', json={
        'task_id': 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'values': {'runtime.execution.gpu_id': '0'},
    })
    job_id = create_response.json()['job_id']

    response = test_client.delete(f'/api/jobs/{job_id}')

    assert response.status_code == 200
    assert response.json()['status'] == 'killed'
    assert tmux.killed



def test_kill_job_marks_missing_session_as_killed(client):
    test_client, settings, tmux = client
    create_response = test_client.post('/api/jobs', json={
        'task_id': 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'values': {'runtime.execution.gpu_id': '0'},
    })
    job_id = create_response.json()['job_id']
    tmux.existing_sessions.clear()

    response = test_client.delete(f'/api/jobs/{job_id}')

    assert response.status_code == 200
    assert response.json()['status'] == 'killed'
    assert response.json()['ended_at'] is not None
    assert tmux.killed == []
    saved_job = JobMetadata.model_validate_json((settings.runtime_root / 'jobs' / job_id / 'job.json').read_text())
    assert saved_job.status == 'killed'
    assert saved_job.ended_at is not None



def test_get_job_logs_reads_stdout_file_when_tmux_session_is_missing(client):
    test_client, settings, tmux = client
    create_response = test_client.post('/api/jobs', json={
        'task_id': 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
        'values': {'runtime.execution.gpu_id': '0'},
    })
    job_id = create_response.json()['job_id']
    job_dir = settings.runtime_root / 'jobs' / job_id
    (job_dir / 'stdout.log').write_text('line1\nline2\n')
    tmux.existing_sessions.clear()

    response = test_client.get(f'/api/jobs/{job_id}/logs')

    assert response.status_code == 200
    assert response.json()['lines'] == ['line1', 'line2']



def test_list_gpus_returns_service_results(client):
    test_client, _, _ = client

    response = test_client.get('/api/gpus')

    assert response.status_code == 200
    assert response.json()['gpus'][0]['index'] == 0
