#!/usr/bin/env python3
"""Validate Strata Q1/Q6/Q14 results against DuckDB on TPC-H .tbl files."""
from __future__ import annotations

import argparse
import math
import subprocess
from pathlib import Path

LINEITEM_COLUMNS = {
    "l_orderkey": "BIGINT", "l_partkey": "BIGINT", "l_suppkey": "BIGINT",
    "l_linenumber": "INTEGER", "l_quantity": "DOUBLE", "l_extendedprice": "DOUBLE",
    "l_discount": "DOUBLE", "l_tax": "DOUBLE", "l_returnflag": "VARCHAR",
    "l_linestatus": "VARCHAR", "l_shipdate": "DATE", "l_commitdate": "DATE",
    "l_receiptdate": "DATE", "l_shipinstruct": "VARCHAR", "l_shipmode": "VARCHAR",
    "l_comment": "VARCHAR", "_trailing": "VARCHAR",
}
PART_COLUMNS = {
    "p_partkey": "BIGINT", "p_name": "VARCHAR", "p_mfgr": "VARCHAR",
    "p_brand": "VARCHAR", "p_type": "VARCHAR", "p_size": "INTEGER",
    "p_container": "VARCHAR", "p_retailprice": "DOUBLE", "p_comment": "VARCHAR",
    "_trailing": "VARCHAR",
}
Q1 = """SELECT l_returnflag, l_linestatus, SUM(l_quantity), SUM(l_extendedprice),
SUM(l_extendedprice*(1-l_discount)), SUM(l_extendedprice*(1-l_discount)*(1+l_tax)),
AVG(l_quantity), AVG(l_extendedprice), AVG(l_discount), COUNT(*)
FROM lineitem WHERE l_shipdate <= DATE '1998-09-02'
GROUP BY l_returnflag, l_linestatus ORDER BY l_returnflag, l_linestatus"""
Q6 = """SELECT SUM(l_extendedprice*l_discount) FROM lineitem
WHERE l_shipdate >= DATE '1994-01-01' AND l_shipdate < DATE '1995-01-01'
AND l_discount BETWEEN 0.05 AND 0.07 AND l_quantity < 24"""
Q14 = """SELECT 100.0*SUM(CASE WHEN p_type LIKE 'PROMO%' THEN
l_extendedprice*(1-l_discount) ELSE 0 END)/SUM(l_extendedprice*(1-l_discount))
FROM lineitem JOIN part ON lineitem.l_partkey = part.p_partkey
WHERE l_shipdate >= DATE '1995-09-01' AND l_shipdate < DATE '1995-10-01'"""


def close(a: float, b: float, tolerance: float) -> bool:
    return math.isclose(a, b, rel_tol=tolerance, abs_tol=tolerance)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=Path("build/strata"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--tolerance", type=float, default=1e-8)
    args = parser.parse_args()
    try:
        import duckdb
    except ImportError:
        parser.error("DuckDB is required for reference validation: pip install duckdb")

    lineitem = str((args.data_dir / "lineitem.tbl").resolve()).replace("'", "''")
    part = str((args.data_dir / "part.tbl").resolve()).replace("'", "''")
    con = duckdb.connect(database=":memory:")
    con.execute(f"CREATE TABLE lineitem AS SELECT * FROM read_csv('{lineitem}', delim='|', header=false, columns={LINEITEM_COLUMNS!r})")
    con.execute(f"CREATE TABLE part AS SELECT * FROM read_csv('{part}', delim='|', header=false, columns={PART_COLUMNS!r})")

    failures = []
    for query_name, sql in (("Q1", Q1), ("Q6", Q6), ("Q14", Q14)):
        command = [str(args.binary), "--query", query_name, "--data-dir", str(args.data_dir),
                   "--threads", str(args.threads)]
        output = subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip().splitlines()
        reference = con.execute(sql).fetchall()
        print(f"{query_name} Strata output: {output}")
        print(f"{query_name} DuckDB reference: {reference}")
        before = len(failures)
        if query_name == "Q1":
            actual_rows = [line.split("|") for line in output[1:]]
            if len(actual_rows) != len(reference):
                failures.append(f"Q1 row count differs: Strata={len(actual_rows)}, DuckDB={len(reference)}")
            else:
                for actual, expected in zip(actual_rows, reference):
                    if actual[:2] != [expected[0], expected[1]] or any(
                        not close(float(a), float(e), args.tolerance)
                        for a, e in zip(actual[2:], expected[2:])
                    ):
                        failures.append(f"Q1 row mismatch: Strata={actual}, DuckDB={expected}")
        else:
            actual_value = float(output[1])
            expected_value = float(reference[0][0] or 0.0)
            if not close(actual_value, expected_value, args.tolerance):
                failures.append(f"{query_name} mismatch: Strata={actual_value}, DuckDB={expected_value}")
        print(f"{query_name}: {'PASS' if len(failures) == before else 'FAIL'}")

    con.close()
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print("All supported query results match DuckDB within tolerance.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
