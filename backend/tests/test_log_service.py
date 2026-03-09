from pathlib import Path
import subprocess

from app.services.log_service import LogService


class FakeTmuxService:
    def __init__(self, exists: bool = True, pane_output: str = "pane-line1\npane-line2\n", should_raise: bool = False):
        self.exists = exists
        self.pane_output = pane_output
        self.should_raise = should_raise

    def session_exists(self, session_name: str) -> bool:
        return self.exists

    def capture_pane(self, session_name: str, lines: int = 200) -> str:
        if self.should_raise:
            raise subprocess.CalledProcessError(returncode=1, cmd=["tmux", "capture-pane"])
        return self.pane_output


def test_log_service_reads_tail_of_stdout_file(tmp_path):
    log_file = tmp_path / 'stdout.log'
    log_file.write_text('line1\nline2\nline3\n')
    service = LogService()
    lines = service.tail(log_file, limit=2)
    assert lines == ['line2', 'line3']


def test_log_service_falls_back_to_tmux_capture_when_file_missing(tmp_path):
    service = LogService(tmux_service=FakeTmuxService())
    lines = service.tail(tmp_path / 'missing.log', limit=2, session_name='ui-test')
    assert lines == ['pane-line1', 'pane-line2']


def test_log_service_returns_empty_when_tmux_session_is_missing(tmp_path):
    service = LogService(tmux_service=FakeTmuxService(exists=False))
    lines = service.tail(tmp_path / 'missing.log', limit=2, session_name='ui-test')
    assert lines == []


def test_log_service_returns_empty_when_tmux_capture_fails(tmp_path):
    service = LogService(tmux_service=FakeTmuxService(should_raise=True))
    lines = service.tail(tmp_path / 'missing.log', limit=2, session_name='ui-test')
    assert lines == []
