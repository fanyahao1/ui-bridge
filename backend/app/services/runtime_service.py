import json
import os
import shlex
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.models.job import JobMetadata


class RuntimeService:
    def __init__(self, runtime_root: Path):
        self.runtime_root = Path(runtime_root)

    def prepare_job(
        self,
        task_id: str,
        workdir: Path,
        command: list[str],
        env: dict[str, str],
        override_payload: dict,
    ) -> JobMetadata:
        job_id = f"job-{uuid.uuid4().hex[:12]}"
        session_name = f"ui-{task_id.lower().replace('_', '-').replace(':', '-').replace('/', '-')}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
        job_dir = self.runtime_root / "jobs" / job_id
        job_dir.mkdir(parents=True, exist_ok=False)

        override_file = job_dir / "overrides.json"
        override_file.write_text(json.dumps(override_payload, indent=2, sort_keys=True))

        command_file = job_dir / "command.txt"
        command_file.write_text(" ".join(shlex.quote(part) for part in command))

        launch_file = job_dir / "launch.sh"
        launch_file.write_text(self._build_launch_script(workdir, command, env, job_dir / "stdout.log"))
        launch_file.chmod(launch_file.stat().st_mode | 0o111)

        job = JobMetadata(
            job_id=job_id,
            task_id=task_id,
            status="draft",
            session_name=session_name,
            runtime_dir=job_dir,
            workdir=Path(workdir),
            command=command,
            env=env,
            override_file=override_file,
            created_at=datetime.now(timezone.utc),
        )
        (job_dir / "job.json").write_text(json.dumps(job.model_dump(mode="json"), indent=2, sort_keys=True))
        return job

    def clone_job(self, source_job: JobMetadata) -> JobMetadata:
        override_payload: dict = {}
        if source_job.override_file and source_job.override_file.exists():
            override_payload = json.loads(source_job.override_file.read_text())
        return self.prepare_job(
            task_id=source_job.task_id,
            workdir=source_job.workdir,
            command=source_job.command,
            env=source_job.env,
            override_payload=override_payload,
        )

    def _build_launch_script(self, workdir: Path, command: list[str], env: dict[str, str], stdout_log: Path) -> str:
        exports = "\n".join(f"export {key}={shlex.quote(value)}" for key, value in env.items())
        # Replace 'python' with absolute path to ensure it works in tmux
        resolved_command = [sys.executable if part == "python" else part for part in command]
        command_str = " ".join(shlex.quote(part) for part in resolved_command)
        export_block = f"{exports}\n" if exports else ""
        return (
            f"#!/usr/bin/env bash\n"
            f"set -euo pipefail\n"
            f"cd {shlex.quote(str(workdir))}\n"
            f"{export_block}"
            f"exec {command_str} >> {shlex.quote(str(stdout_log))} 2>&1\n"
        )
