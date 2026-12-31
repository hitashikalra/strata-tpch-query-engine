#!/usr/bin/env python3
"""Generate TPC-H .tbl data using an installed dbgen executable."""
from __future__ import annotations
import argparse
import shutil
import subprocess
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=float, default=0.01, help="TPC-H scale factor")
    parser.add_argument("--output", type=Path, default=Path("data"))
    parser.add_argument("--dbgen", default="dbgen", help="path/name of dbgen executable")
    args = parser.parse_args()
    if args.scale <= 0:
        parser.error("--scale must be positive")
    executable = shutil.which(args.dbgen)
    if executable is None:
        parser.error("dbgen was not found; build/install the official TPC-H dbgen utility first")
    args.output.mkdir(parents=True, exist_ok=True)
    subprocess.run([executable, "-f", "-s", str(args.scale)], cwd=args.output, check=True)
    expected = ["lineitem.tbl", "part.tbl"]
    missing = [name for name in expected if not (args.output / name).exists()]
    if missing:
        parser.error("dbgen did not produce expected files: " + ", ".join(missing))
    print(f"Generated TPC-H data at {args.output.resolve()} (scale factor {args.scale})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
