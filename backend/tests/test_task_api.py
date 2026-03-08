from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_list_tasks_endpoint_exposes_registered_tasks():
    response = client.get('/api/tasks')
    assert response.status_code == 200
    body = response.json()
    assert body['tasks'][0]['task']['id'] == 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0'


def test_task_schema_endpoint_returns_editable_schema():
    response = client.get('/api/tasks/Instinct-Shadowing-WholeBody-Plane-G1-Play-v0/schema')
    assert response.status_code == 200
    body = response.json()
    assert body['sections'][0]['fields'][0]['key'] == 'gpu_id'
