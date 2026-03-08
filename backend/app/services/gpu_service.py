import subprocess
from collections.abc import Callable
from pydantic import BaseModel


class GpuInfo(BaseModel):
    index: int
    name: str
    memory_used_mb: int
    memory_total_mb: int
    utilization_gpu_percent: int


def parse_nvidia_smi_csv(raw: str) -> list[GpuInfo]:
    rows: list[GpuInfo] = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split(',')]
        rows.append(
            GpuInfo(
                index=int(parts[0]),
                name=parts[1],
                memory_used_mb=int(parts[2]),
                memory_total_mb=int(parts[3]),
                utilization_gpu_percent=int(parts[4]),
            )
        )
    return rows


class GpuService:
    def __init__(self, runner: Callable[..., subprocess.CompletedProcess] = subprocess.run):
        self.runner = runner

    def list_gpus(self) -> list[GpuInfo]:
        try:
            result = self.runner(
                [
                    "nvidia-smi",
                    "--query-gpu=index,name,memory.used,memory.total,utilization.gpu",
                    "--format=csv,noheader,nounits",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError:
            return []
        return parse_nvidia_smi_csv(result.stdout)
