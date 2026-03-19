import json
import shlex
from pathlib import Path

from app.models.job import JobMetadata
from app.services.runtime_service import RuntimeService
from pydantic import ValidationError


# Default workdir for legacy jobs without workdir field
DEFAULT_WORKDIR = Path("/home/fan/dev3/project-instinct/InstinctLab")


class RecoveryService:
    def __init__(self, runtime_root: Path, tmux_service, training_python: Path | None = None):
        self.runtime_root = Path(runtime_root)
        self.tmux_service = tmux_service
        self.training_python = Path(training_python) if training_python is not None else None

    def reconcile_jobs(self) -> list[JobMetadata]:
        jobs: list[JobMetadata] = []
        jobs_root = self.runtime_root / 'jobs'
        if not jobs_root.exists():
            return jobs

        for job_file in sorted(jobs_root.glob('*/job.json')):
            try:
                job = JobMetadata.model_validate(json.loads(job_file.read_text()))
            except ValidationError as e:
                # Handle legacy jobs without workdir field
                if e.error_count() == 1 and 'workdir' in str(e):
                    data = json.loads(job_file.read_text())
                    data['workdir'] = str(DEFAULT_WORKDIR)
                    job = JobMetadata.model_validate(data)
                    # Migrate job.json to include workdir
                    job_file.write_text(json.dumps(job.model_dump(mode='json'), indent=2, sort_keys=True))
                else:
                    raise
            self._repair_launch_script(job)
            if job.status in {"running", "launching"} and not self.tmux_service.session_exists(job.session_name):
                job.status = 'lost'
                job_file.write_text(json.dumps(job.model_dump(mode='json'), indent=2, sort_keys=True))
            jobs.append(job)
        return jobs

    def _repair_launch_script(self, job: JobMetadata) -> None:
        launch_file = job.runtime_dir / 'launch.sh'
        if not launch_file.exists():
            return
        expected_cd = f"cd {shlex.quote(str(job.workdir))}"
        launch_script = launch_file.read_text()
        if expected_cd in launch_script:
            return
        runtime_service = RuntimeService(runtime_root=self.runtime_root, training_python=self.training_python)
        stdout_log = job.runtime_dir / 'stdout.log'
        launch_file.write_text(runtime_service._build_launch_script(job.workdir, job.command, job.env, stdout_log))
        launch_file.chmod(launch_file.stat().st_mode | 0o111)
