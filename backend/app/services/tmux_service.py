import subprocess
from pathlib import Path
from typing import Callable, Sequence


class TmuxService:
    def __init__(self, runner: Callable[..., subprocess.CompletedProcess] = subprocess.run):
        self.runner = runner

    def build_new_session_command(self, session_name: str, launch_script: Path) -> list[str]:
        return ["tmux", "new-session", "-d", "-s", session_name, str(launch_script)]

    def launch_session(self, session_name: str, launch_script: Path) -> subprocess.CompletedProcess:
        return self.runner(self.build_new_session_command(session_name, launch_script), check=True, capture_output=True, text=True)

    def session_exists(self, session_name: str) -> bool:
        result = self.runner(["tmux", "has-session", "-t", session_name], check=False, capture_output=True, text=True)
        return result.returncode == 0

    def stop_session(self, session_name: str) -> subprocess.CompletedProcess:
        return self.runner(["tmux", "send-keys", "-t", session_name, "C-c"], check=True, capture_output=True, text=True)

    def kill_session(self, session_name: str) -> subprocess.CompletedProcess:
        return self.runner(["tmux", "kill-session", "-t", session_name], check=True, capture_output=True, text=True)

    def capture_pane(self, session_name: str, lines: int = 200) -> str:
        result = self.runner(
            ["tmux", "capture-pane", "-p", "-t", session_name, "-S", f"-{lines}"],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout
