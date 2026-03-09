from pathlib import Path
import subprocess


class LogService:
    def __init__(self, tmux_service=None):
        self.tmux_service = tmux_service

    def tail(self, log_file: Path, limit: int = 200, session_name: str | None = None) -> list[str]:
        if log_file.exists():
            lines = log_file.read_text().splitlines()
            return lines[-limit:]
        if self.tmux_service is not None and session_name is not None:
            if not self.tmux_service.session_exists(session_name):
                return []
            try:
                return self.tmux_service.capture_pane(session_name, lines=limit).splitlines()[-limit:]
            except subprocess.CalledProcessError:
                return []
        return []
