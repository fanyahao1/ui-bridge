import json
from pathlib import Path

from app.models.job import JobMetadata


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
            job = JobMetadata.model_validate(json.loads(job_file.read_text()))
            if job.status in {'running', 'launching', 'stopping'} and not self.tmux_service.session_exists(job.session_name):
                job.status = 'lost'
                job_file.write_text(json.dumps(job.model_dump(mode='json'), indent=2, sort_keys=True))
            jobs.append(job)
        return jobs
