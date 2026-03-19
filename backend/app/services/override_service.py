from dataclasses import dataclass

from app.models.schema import EditableSchema
from app.models.task_manifest import TaskManifest


@dataclass
class OverrideBuildResult:
    env: dict[str, str]
    cli_args: list[str]
    temp_file_payload: dict


class OverrideService:
    def build(
        self, manifest: TaskManifest, schema: EditableSchema, values: dict[str, object]
    ) -> OverrideBuildResult:
        env: dict[str, str] = {}
        cli_args: list[str] = []
        temp_file_payload: dict = {}
        allowed_keys: set[str] = set()

        for section in schema.sections:
            for field in section.fields:
                full_key = f"{section.id}.{field.key}"
                allowed_keys.add(full_key)
                if full_key not in values or field.override is None:
                    continue
                value = values[full_key]
                if field.override.mode == "env_var":
                    env[field.override.target] = str(value)
                elif field.override.mode == "cli_arg":
                    resolved_value = self._resolve_bool(value)
                    if isinstance(resolved_value, bool):
                        if resolved_value:
                            cli_args.append(field.override.target)
                    else:
                        cli_args.append(f"{field.override.target}={value}")
                elif field.override.mode == "temp_file":
                    self._assign_nested(temp_file_payload, field.override.target, value)

        unknown_keys = set(values) - allowed_keys
        if unknown_keys:
            raise ValueError(f"Unknown override fields: {sorted(unknown_keys)}")

        return OverrideBuildResult(
            env=env, cli_args=cli_args, temp_file_payload=temp_file_payload
        )

    def _resolve_bool(self, value: object) -> object:
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            if value == "":
                return False
            if value.lower() == "true":
                return True
            if value.lower() == "false":
                return False
        return value

    def _assign_nested(self, payload: dict, target: str, value: object) -> None:
        parts = target.split(".")
        current = payload
        for part in parts[:-1]:
            current = current.setdefault(part, {})
        current[parts[-1]] = value
