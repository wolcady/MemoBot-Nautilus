import json
import os
import platform
import resource
import statistics
import time

start = time.perf_counter()
from nautilus_trader.backtest.engine import BacktestEngine
from nautilus_trader.config import BacktestEngineConfig, LoggingConfig
import_seconds = time.perf_counter() - start

samples = []
for _ in range(5):
    start = time.perf_counter()
    engine = BacktestEngine(config=BacktestEngineConfig(logging=LoggingConfig(bypass_logging=True)))
    samples.append(time.perf_counter() - start)
    engine.dispose()

with open("/proc/meminfo") as f:
    mem_kib = int(f.readline().split()[1])
result = {
    "platform": platform.platform(),
    "logical_cpus": os.cpu_count(),
    "runner_memory_mib": mem_kib / 1024,
    "import_seconds": import_seconds,
    "engine_init_seconds": samples,
    "engine_init_median_seconds": statistics.median(samples),
    "process_peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
    "process_cpu_seconds": time.process_time(),
}
print(json.dumps(result, indent=2))
with open("env-benchmark.json", "w") as f:
    json.dump(result, f, indent=2)
