from pathlib import Path

import yaml

from app.core.settings import Settings
from app.models.schema import EditableSchema


class SchemaService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def load_from_path(self, schema_path: Path) -> EditableSchema:
        data = yaml.safe_load(schema_path.read_text()) or {}
        return EditableSchema.model_validate(data)
