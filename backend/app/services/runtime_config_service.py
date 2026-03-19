import json
from pathlib import Path


class TrainingPythonValidationError(ValueError):
    """Raised when training_python path is invalid."""

    pass


def validate_training_python(training_python: Path) -> Path:
    """
    Validate that training_python is a valid executable Python interpreter.

    Raises TrainingPythonValidationError if:
    - Path does not exist
    - Path is not a file
    - Path is not executable
    """
    if not training_python.exists():
        raise TrainingPythonValidationError(
            f"training_python path does not exist: {training_python}"
        )
    if not training_python.is_file():
        raise TrainingPythonValidationError(
            f"training_python path is not a file: {training_python}"
        )
    if not training_python.stat().st_mode & 0o111:
        raise TrainingPythonValidationError(
            f"training_python path is not executable: {training_python}"
        )
    return training_python


class RuntimeConfigService:
    def __init__(self, runtime_root: Path):
        self.runtime_root = Path(runtime_root)
        self.config_path = self.runtime_root / "runtime-config.json"

    def load_training_python(self) -> Path | None:
        if not self.config_path.exists():
            return None

        raw = self.config_path.read_text().strip()
        if not raw:
            return None

        data = json.loads(raw)
        training_python = data.get("training_python")
        if not training_python:
            return None
        return Path(training_python)

    def save_training_python(self, training_python: Path) -> Path:
        validate_training_python(training_python)
        self.runtime_root.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(
            json.dumps(
                {"training_python": str(training_python)}, indent=2, sort_keys=True
            )
        )
        return Path(training_python)
