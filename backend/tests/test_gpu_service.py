from app.services.gpu_service import GpuService, parse_nvidia_smi_csv


class CompletedProcessStub:
    def __init__(self, stdout: str):
        self.stdout = stdout


def test_parse_nvidia_smi_csv_returns_gpu_rows():
    raw = '0, NVIDIA RTX, 1024, 24576, 12\n'
    gpus = parse_nvidia_smi_csv(raw)
    assert gpus[0].index == 0
    assert gpus[0].memory_used_mb == 1024


def test_gpu_service_returns_empty_list_when_nvidia_smi_missing():
    def runner(*args, **kwargs):
        raise FileNotFoundError

    service = GpuService(runner=runner)

    assert service.list_gpus() == []


def test_gpu_service_queries_and_parses_nvidia_smi_output():
    def runner(*args, **kwargs):
        return CompletedProcessStub('0, NVIDIA RTX, 1024, 24576, 12\n1, NVIDIA RTX 2, 2048, 49152, 34\n')

    service = GpuService(runner=runner)
    gpus = service.list_gpus()

    assert [gpu.index for gpu in gpus] == [0, 1]
    assert gpus[1].memory_total_mb == 49152
    assert gpus[1].utilization_gpu_percent == 34
