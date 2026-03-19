from pathlib import Path
import subprocess
import sys

import pytest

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


def test_runtime_service_uses_configured_training_python(tmp_path):
    service = RuntimeService(
        runtime_root=tmp_path,
        training_python=Path('/home/fan/anaconda3/envs/InstinctLab/bin/python'),
    )
    job = service.prepare_job(
        task_id='Task-v0',
        workdir=Path('/tmp/project'),
        command=['python', 'train.py', '--task=Task-v0'],
        env={},
        override_payload={},
    )
    launch_script = (tmp_path / 'jobs' / job.job_id / 'launch.sh').read_text()
    assert '/home/fan/anaconda3/envs/InstinctLab/bin/python' in launch_script
    assert 'exec python ' not in launch_script


def test_runtime_service_keeps_launch_generation_working_when_training_python_is_missing(tmp_path):
    service = RuntimeService(
        runtime_root=tmp_path,
        training_python=Path('/custom/training/python'),
    )

    try:
        job = service.prepare_job(
            task_id='Task-v0',
            workdir=Path('/tmp/project'),
            command=['python', 'train.py', '--task=Task-v0'],
            env={},
            override_payload={},
        )
    except FileNotFoundError as exc:
        pytest.fail(f'prepare_job should ignore missing training python during bootstrap discovery: {exc}')

    launch_script = (tmp_path / 'jobs' / job.job_id / 'launch.sh').read_text()
    assert 'exec /custom/training/python train.py --task=Task-v0' in launch_script


def test_runtime_service_sources_isaac_sim_setup_script_when_available(tmp_path, monkeypatch):
    setup_script = Path('/home/fan/isaaclab2.1.0/_isaac_sim/setup_conda_env.sh')
    monkeypatch.setattr(
        RuntimeService,
        '_discover_isaac_sim_setup_script',
        lambda self: setup_script,
        raising=False,
    )
    service = RuntimeService(
        runtime_root=tmp_path,
        training_python=Path('/home/fan/anaconda3/envs/InstinctLab/bin/python'),
    )
    job = service.prepare_job(
        task_id='Task-v0',
        workdir=Path('/tmp/project'),
        command=['python', 'train.py', '--task=Task-v0'],
        env={'CUDA_VISIBLE_DEVICES': '0'},
        override_payload={},
    )
    launch_script = (tmp_path / 'jobs' / job.job_id / 'launch.sh').read_text()
    assert 'source /home/fan/isaaclab2.1.0/_isaac_sim/setup_conda_env.sh' in launch_script
    assert launch_script.index('source /home/fan/isaaclab2.1.0/_isaac_sim/setup_conda_env.sh') < launch_script.index('exec ')


def test_runtime_service_temporarily_disables_nounset_when_sourcing_isaac_sim_setup_script(tmp_path, monkeypatch):
    setup_script = tmp_path / 'setup_conda_env.sh'
    setup_script.write_text(
        '#!/usr/bin/env bash\n'
        'SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"\n'
        'if [ -n "$ZSH_VERSION" ]; then\n'
        '    SCRIPT_DIR="$( cd "$( dirname "$0" )" && pwd )"\n'
        'fi\n'
    )
    monkeypatch.setattr(
        RuntimeService,
        '_discover_isaac_sim_setup_script',
        lambda self: setup_script,
        raising=False,
    )
    service = RuntimeService(runtime_root=tmp_path, training_python=Path(sys.executable))
    job = service.prepare_job(
        task_id='Task-v0',
        workdir=tmp_path,
        command=['python', '-c', 'print("ok")'],
        env={},
        override_payload={},
    )
    launch_script = tmp_path / 'jobs' / job.job_id / 'launch.sh'
    stdout_log = tmp_path / 'jobs' / job.job_id / 'stdout.log'

    completed = subprocess.run(
        ['bash', str(launch_script)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 0
    assert stdout_log.read_text().strip() == 'ok'
