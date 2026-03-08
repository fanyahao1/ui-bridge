from pathlib import Path

from app.services.tmux_service import TmuxService


def test_tmux_service_builds_launch_command_for_session(tmp_path):
    service = TmuxService()
    command = service.build_new_session_command('ui-test-session', tmp_path / 'launch.sh')
    assert command[:3] == ['tmux', 'new-session', '-d']
    assert 'ui-test-session' in command
