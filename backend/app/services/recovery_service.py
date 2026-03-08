import json
from pathlib import Path

from app.models.job import JobMetadata
from pydantic import ValidationError


# Default workdir for legacy jobs without workdir field
DEFAULT_WORKDIR = Path("/home/fan/dev3/project-instinct/InstinctLab")


class RecoveryService:
    def __init__(self, runtime_root: Path, tmux_service):
        self.runtime_root = Path(runtime_root)
        self.tmux_service = tmux_service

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
            if job.status in {'running', 'launching', 'stopping'} and not self.tmux_service.session_exists(job.session_name):
                job.status = 'lost'
                job_file.write_text(json.dumps(job.model_dump(mode='json'), indent=2, sort_keys=True))
            jobs.append(job)
        return jobs
