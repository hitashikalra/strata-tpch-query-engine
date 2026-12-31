#!/usr/bin/env python3
"""Generate a small TPC-H dataset using DuckDB's TPC-H extension.

DuckDB exports the standard TPC-H columns; the final pipe is appended to match
the conventional dbgen .tbl representation consumed by Strata and its validator.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import duckdb


def export_tbl(connection: duckdb.DuckDBPyConnection, query: str, destination: Path) -> None:
    raw_path = destination.with_suffix(destination.suffix + ".raw")
    escaped = raw_path.resolve().as_posix().replace("'", "''")
    connection.execute(
        f"COPY ({query}) TO '{escaped}' (FORMAT CSV, DELIMITER '|', HEADER false, QUOTE '')"
    )
    with raw_path.open("r", encoding="utf-8", newline="") as source, destination.open(
        "w", encoding="utf-8", newline=""
    ) as target:
        for line in source:
            target.write(line.rstrip("\\r\\n") + "|\\n")
    raw_path.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=float, default=0.01)
    parser.add_argument("--output", type=Path, default=Path("data"))
    args = parser.parse_args()
    if args.scale <= 0:
        parser.error("--scale must be positive")
    args.output.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(":memory:")
    con.execute("INSTALL tpch")
    con.execute("LOAD tpch")
    con.execute(f"CALL dbgen(sf={args.scale})")
    export_tbl(con, "SELECT * FROM lineitem", args.output / "lineitem.tbl")
    export_tbl(con, "SELECT * FROM part", args.output / "part.tbl")
    con.close()
    print(f"Generated TPC-H lineitem and part tables at {args.output.resolve()} (SF={args.scale})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
