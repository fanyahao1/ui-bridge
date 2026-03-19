import pytest
from fastapi.testclient import TestClient

from app.core.settings import get_settings
from app.main import app


client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_list_tasks_endpoint_exposes_registered_tasks():
    response = client.get('/api/tasks')
    assert response.status_code == 200
    body = response.json()
    task_ids = {task['task']['id'] for task in body['tasks']}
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


def test_task_schema_endpoint_returns_editable_schema():
    response = client.get('/api/tasks/Instinct-Shadowing-WholeBody-Plane-G1-Play-v0/schema')
    assert response.status_code == 200
    body = response.json()
    assert body['sections'][0]['fields'][0]['key'] == 'gpu_id'
