import warnings
from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient

from app.core import settings as settings_module
from app.core.settings import Settings, get_settings
from app.main import app
from app.services.runtime_config_service import RuntimeConfigService


def _fake_backend_settings_file(tmp_path: Path) -> Path:
    return (
        tmp_path
        / "project-instinct"
        / "Project_instinct"
        / "ui_bridge"
        / "backend"
        / "app"
        / "core"
        / "settings.py"
    )


def test_health_endpoint_exists():
    client = TestClient(app)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_runtime_endpoint_returns_training_python(tmp_path):
    app.dependency_overrides[get_settings] = lambda: Settings(
        project_root=Path("/home/fan/dev3/project-instinct"),
        registry_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry"
        ),
        schemas_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas"
        ),
        runtime_root=tmp_path,
        training_python=Path("/custom/python"),
    )
    client = TestClient(app)

    try:
        response = client.get("/api/runtime")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {"training_python": "/custom/python"}


def test_runtime_endpoint_updates_training_python(tmp_path):
    settings = Settings(
        project_root=Path("/home/fan/dev3/project-instinct"),
        registry_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry"
        ),
        schemas_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas"
        ),
        runtime_root=tmp_path,
        training_python=Path("/custom/python"),
    )
    app.dependency_overrides[get_settings] = lambda: settings
    client = TestClient(app)
    updated_training_python = "/home/fan/anaconda3/envs/InstinctLab/bin/python"

    try:
        update_response = client.put(
            "/api/runtime", json={"training_python": updated_training_python}
        )
        get_response = client.get("/api/runtime")
    finally:
        app.dependency_overrides.clear()

    assert update_response.status_code == 200
    assert update_response.json() == {"training_python": updated_training_python}
    assert get_response.status_code == 200
    assert get_response.json() == {"training_python": updated_training_python}


def test_runtime_endpoint_rejects_invalid_training_python(tmp_path):
    settings = Settings(
        project_root=Path("/home/fan/dev3/project-instinct"),
        registry_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry"
        ),
        schemas_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas"
        ),
        runtime_root=tmp_path,
        training_python=Path("/custom/python"),
    )
    app.dependency_overrides[get_settings] = lambda: settings
    client = TestClient(app)

    try:
        response = client.put(
            "/api/runtime", json={"training_python": "/nonexistent/python"}
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 400
    assert "does not exist" in response.json()["detail"]


def test_runtime_endpoint_persists_training_python_for_fresh_settings_load(
    monkeypatch, tmp_path
):
    fake_settings_file = _fake_backend_settings_file(tmp_path)
    runtime_root = fake_settings_file.parents[3] / "runtime"
    settings = Settings(
        project_root=Path("/home/fan/dev3/project-instinct"),
        registry_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/registry"
        ),
        schemas_root=Path(
            "/home/fan/dev3/project-instinct/Project_instinct/ui_bridge/schemas"
        ),
        runtime_root=runtime_root,
        training_python=Path("/custom/python"),
    )
    updated_training_python = Path("/home/fan/anaconda3/envs/InstinctLab/bin/python")
    app.dependency_overrides[get_settings] = lambda: settings
    client = TestClient(app)

    monkeypatch.setattr(settings_module, "__file__", str(fake_settings_file))
    monkeypatch.setenv("UI_BRIDGE_TRAINING_PYTHON", "/env/python")
    settings_module.get_settings.cache_clear()

    try:
        update_response = client.put(
            "/api/runtime", json={"training_python": str(updated_training_python)}
        )
        persisted_training_python = RuntimeConfigService(
            runtime_root
        ).load_training_python()
        app.dependency_overrides.clear()
        fresh_settings = settings_module.get_settings()
    finally:
        app.dependency_overrides.clear()
        settings_module.get_settings.cache_clear()

    assert update_response.status_code == 200
    assert persisted_training_python == updated_training_python
    assert fresh_settings.training_python == updated_training_python


def test_get_settings_prefers_persisted_runtime_config_over_environment(
    monkeypatch, tmp_path
):
    fake_settings_file = _fake_backend_settings_file(tmp_path)
    runtime_root = fake_settings_file.parents[3] / "runtime"
    valid_persisted = Path(sys.executable)
    RuntimeConfigService(runtime_root).save_training_python(valid_persisted)

    monkeypatch.setattr(settings_module, "__file__", str(fake_settings_file))
    monkeypatch.setenv("UI_BRIDGE_TRAINING_PYTHON", "/env/python")
    settings_module.get_settings.cache_clear()

    try:
        settings = settings_module.get_settings()
    finally:
        settings_module.get_settings.cache_clear()

    assert settings.training_python == valid_persisted


@pytest.mark.parametrize(
    ("env_value", "expected_training_python"),
    [
        ("/env/python", Path(sys.executable)),
        (None, Path(sys.executable)),
    ],
)
def test_get_settings_uses_environment_or_system_python_when_runtime_config_missing(
    monkeypatch,
    tmp_path,
    env_value,
    expected_training_python,
):
    fake_settings_file = _fake_backend_settings_file(tmp_path)

    monkeypatch.setattr(settings_module, "__file__", str(fake_settings_file))
    if env_value is None:
        monkeypatch.delenv("UI_BRIDGE_TRAINING_PYTHON", raising=False)
    else:
        monkeypatch.setenv("UI_BRIDGE_TRAINING_PYTHON", env_value)
    settings_module.get_settings.cache_clear()

    try:
        settings = settings_module.get_settings()
    finally:
        settings_module.get_settings.cache_clear()

    assert settings.training_python == expected_training_python
