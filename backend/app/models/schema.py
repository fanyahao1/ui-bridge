from pydantic import BaseModel


class OverrideDescriptor(BaseModel):
    mode: str
    target: str


class SchemaField(BaseModel):
    key: str
    type: str
    default: object | None = None
    override: OverrideDescriptor | None = None


class SchemaSection(BaseModel):
    id: str
    label: str
    fields: list[SchemaField] = []


class EditableSchema(BaseModel):
    version: int = 1
    sections: list[SchemaSection] = []
