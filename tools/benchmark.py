#!/usr/bin/env python3
"""Run Strata query timing repetitions and write a machine-readable report."""
from __future__ import annotations
import argparse
import json
import platform
import statistics
import subprocess
import time
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary", type=Path, default=Path("build/strata"))
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--query", choices=["Q1", "Q6", "Q14"], required=True)
    p.add_argument("--threads", type=int, default=1)
    p.add_argument("--repetitions", type=int, default=5)
    p.add_argument("--output", type=Path, default=Path("results/benchmark.json"))
    a = p.parse_args()
    if a.repetitions < 1 or a.threads < 1:
        p.error("repetitions and threads must be positive")
    command = [str(a.binary), "--query", a.query, "--data-dir", str(a.data_dir),
               "--threads", str(a.threads)]
    durations, outputs = [], []
    for _ in range(a.repetitions):
        start = time.perf_counter()
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        durations.append(time.perf_counter() - start)
        outputs.append(result.stdout.strip())
    if len(set(outputs)) != 1:
        raise SystemExit("query output differed between repetitions")
    report = {
        "query": a.query, "threads": a.threads, "repetitions": a.repetitions,
        "durations_seconds": durations, "median_seconds": statistics.median(durations),
        "min_seconds": min(durations), "max_seconds": max(durations),
        "platform": platform.platform(), "python": platform.python_version(),
        "command": command, "result": outputs[0],
        "note": "Includes process startup and input loading; not a kernel-only timing.",
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
