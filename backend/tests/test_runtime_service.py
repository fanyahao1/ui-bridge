import sys
from pathlib import Path

from app.services.runtime_service import RuntimeService


def test_runtime_service_writes_launch_artifacts(tmp_path):
    service = RuntimeService(runtime_root=tmp_path)
    job = service.prepare_job(
        task_id='Task-v0',
        workdir=Path('/tmp/project'),
        command=['python', 'train.py', '--task=Task-v0'],
        env={'CUDA_VISIBLE_DEVICES': '0'},
        override_payload={'runtime': {'seed': 42}},
    )
    job_dir = tmp_path / 'jobs' / job.job_id
    assert (job_dir / 'job.json').exists()
    assert (job_dir / 'launch.sh').exists()
    assert (job_dir / 'command.txt').exists()
    assert 'cd /tmp/project' in (job_dir / 'launch.sh').read_text()


def test_runtime_service_uses_absolute_python_path(tmp_path):
    """Verify launch script uses absolute python path, not bare 'python' command."""
    service = RuntimeService(runtime_root=tmp_path)
    job = service.prepare_job(
        task_id='Task-v0',
        workdir=Path('/tmp/project'),
        command=['python', 'train.py', '--task=Task-v0'],
        env={},
        override_payload={},
    )
    launch_script = (tmp_path / 'jobs' / job.job_id / 'launch.sh').read_text()
    # Should use sys.executable, not bare 'python'
    assert sys.executable in launch_script
    assert 'exec python ' not in launch_script
