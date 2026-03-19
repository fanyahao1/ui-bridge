from pathlib import Path

import pytest

from app.services.runtime_config_service import (
    RuntimeConfigService,
    TrainingPythonValidationError,
    validate_training_python,
)


RUNTIME_CONFIG_PATH = Path("/home/fan/anaconda3/envs/InstinctLab/bin/python")


def test_validate_training_python_accepts_valid_executable(tmp_path):
    python_path = tmp_path / "python"
    python_path.write_text("#!/bin/bash\necho test")
    python_path.chmod(0o755)

    result = validate_training_python(python_path)
    assert result == python_path


def test_validate_training_python_rejects_nonexistent_path(tmp_path):
    nonexistent = tmp_path / "nonexistent"

    with pytest.raises(TrainingPythonValidationError) as exc_info:
        validate_training_python(nonexistent)
    assert "does not exist" in str(exc_info.value)


def test_validate_training_python_rejects_directory(tmp_path):
    subdir = tmp_path / "subdir"
    subdir.mkdir()

    with pytest.raises(TrainingPythonValidationError) as exc_info:
        validate_training_python(subdir)
    assert "not a file" in str(exc_info.value)


def test_validate_training_python_rejects_non_executable(tmp_path):
    not_exec = tmp_path / "not_exec"
    not_exec.write_text("#!/bin/bash\necho test")
    not_exec.chmod(0o644)

    with pytest.raises(TrainingPythonValidationError) as exc_info:
        validate_training_python(not_exec)
    assert "not executable" in str(exc_info.value)


def test_runtime_config_service_reads_back_saved_training_python(tmp_path):
    writer = RuntimeConfigService(tmp_path)

    writer.save_training_python(RUNTIME_CONFIG_PATH)

    reloaded = RuntimeConfigService(tmp_path)
    assert reloaded.load_training_python() == RUNTIME_CONFIG_PATH


def test_runtime_config_service_returns_none_when_config_file_missing(tmp_path):
    service = RuntimeConfigService(tmp_path)

    assert service.load_training_python() is None


def test_runtime_config_service_returns_none_for_empty_config_file(tmp_path):
    config_file = tmp_path / "runtime-config.json"
    config_file.write_text("")

    service = RuntimeConfigService(tmp_path)
    assert service.load_training_python() is None


def test_runtime_config_service_save_rejects_invalid_path(tmp_path):
    service = RuntimeConfigService(tmp_path)
    invalid_path = tmp_path / "nonexistent" / "python"

    with pytest.raises(TrainingPythonValidationError) as exc_info:
        service.save_training_python(invalid_path)
    assert "does not exist" in str(exc_info.value)
    assert not (tmp_path / "runtime-config.json").exists()
