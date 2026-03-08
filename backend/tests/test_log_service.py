from app.services.log_service import LogService


class FakeTmuxService:
    def capture_pane(self, session_name: str, lines: int = 200) -> str:
        return "pane-line1\npane-line2\n"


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
