import json
from datetime import datetime, timezone
from pathlib import Path

from app.models.job import JobMetadata
from app.services.recovery_service import RecoveryService
from app.services.runtime_service import RuntimeService


class FakeTmuxService:
    def __init__(self, existing_sessions: set[str]):
        self.existing_sessions = existing_sessions

    def session_exists(self, session_name: str) -> bool:
        return session_name in self.existing_sessions



def write_job(job_dir: Path, job: JobMetadata) -> None:
    job_dir.mkdir(parents=True, exist_ok=True)
    (job_dir / 'job.json').write_text(json.dumps(job.model_dump(mode='json'), indent=2, sort_keys=True))



def test_recovery_service_marks_running_job_without_session_as_lost(tmp_path):
    runtime_root = tmp_path
    job = JobMetadata(
        job_id='job-1',
        task_id='Task-v0',
        status='running',
        session_name='ui-missing',
        runtime_dir=runtime_root / 'jobs' / 'job-1',
        workdir=Path('/home/fan/dev3/project-instinct/InstinctLab'),
        command=['python', 'train.py'],
        created_at=datetime.now(timezone.utc),
    )
    write_job(job.runtime_dir, job)

    service = RecoveryService(runtime_root=runtime_root, tmux_service=FakeTmuxService(existing_sessions=set()))
    jobs = service.reconcile_jobs()

    assert jobs[0].status == 'lost'



def test_recovery_service_keeps_running_job_when_session_exists(tmp_path):
    runtime_root = tmp_path
    job = JobMetadata(
        job_id='job-2',
        task_id='Task-v0',
        status='running',
        session_name='ui-alive',
        runtime_dir=runtime_root / 'jobs' / 'job-2',
        workdir=Path('/home/fan/dev3/project-instinct/InstinctLab'),
        command=['python', 'train.py'],
        created_at=datetime.now(timezone.utc),
    )
    write_job(job.runtime_dir, job)

    service = RecoveryService(runtime_root=runtime_root, tmux_service=FakeTmuxService(existing_sessions={'ui-alive'}))
    jobs = service.reconcile_jobs()

    assert jobs[0].status == 'running'



def test_recovery_service_does_not_touch_terminal_jobs(tmp_path):
    runtime_root = tmp_path

    terminal_statuses = ['stopped', 'killed', 'lost']
    jobs: list[JobMetadata] = []
    for idx, status in enumerate(terminal_statuses, start=1):
        job = JobMetadata(
            job_id=f'job-terminal-{idx}',
            task_id='Task-v0',
            status=status,
            session_name=f'ui-terminal-{idx}',
            runtime_dir=runtime_root / 'jobs' / f'job-terminal-{idx}',
            workdir=Path('/home/fan/dev3/project-instinct/InstinctLab'),
            command=['python', 'train.py'],
            created_at=datetime.now(timezone.utc),
            ended_at=datetime.now(timezone.utc),
        )
        write_job(job.runtime_dir, job)
        jobs.append(job)

    service = RecoveryService(runtime_root=runtime_root, tmux_service=FakeTmuxService(existing_sessions=set()))
    reconciled = {job.job_id: job for job in service.reconcile_jobs()}

    for original in jobs:
        updated = reconciled[original.job_id]
        assert updated.status == original.status
        assert updated.ended_at == original.ended_at





def test_recovery_service_repairs_legacy_launch_script_with_discovered_isaac_sim_setup(tmp_path, monkeypatch):
    runtime_root = tmp_path
    job_dir = runtime_root / 'jobs' / 'job-legacy-bootstrap'
    setup_script = Path('/home/fan/isaaclab2.1.0/_isaac_sim/setup_conda_env.sh')
    training_python = Path('/home/fan/anaconda3/envs/InstinctLab/bin/python')
    monkeypatch.setattr(
        RuntimeService,
        '_discover_isaac_sim_setup_script',
        lambda self: setup_script,
        raising=False,
    )
    job = JobMetadata(
        job_id='job-legacy-bootstrap',
        task_id='Task-v0',
        status='lost',
        session_name='ui-legacy-bootstrap',
        runtime_dir=job_dir,
        workdir=Path('/home/fan/dev3/project-instinct/InstinctLab'),
        command=['python', 'scripts/instinct_rl/train.py', '--task=Task-v0'],
        env={'CUDA_VISIBLE_DEVICES': '0'},
        created_at=datetime.now(timezone.utc),
    )
    write_job(job_dir, job)
    (job_dir / 'launch.sh').write_text('#!/usr/bin/env bash\nset -euo pipefail\nexec python scripts/instinct_rl/train.py --task=Task-v0\n')

    service = RecoveryService(
        runtime_root=runtime_root,
        tmux_service=FakeTmuxService(existing_sessions=set()),
        training_python=training_python,
    )
    service.reconcile_jobs()

    launch_script = (job_dir / 'launch.sh').read_text()
    assert 'source /home/fan/isaaclab2.1.0/_isaac_sim/setup_conda_env.sh' in launch_script
    assert launch_script.index('source /home/fan/isaaclab2.1.0/_isaac_sim/setup_conda_env.sh') < launch_script.index('exec ')
    assert 'exec /home/fan/anaconda3/envs/InstinctLab/bin/python scripts/instinct_rl/train.py --task=Task-v0' in launch_script
