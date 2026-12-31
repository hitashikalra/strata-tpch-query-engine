# Strata — TPC-H Query Engine

Strata is a compact C++20 analytical query-engine project. It loads TPC-H pipe-delimited data into column-oriented arrays and executes three query-specific analytical workloads: Q1 aggregation, Q6 filtered revenue aggregation, and Q14 promotional revenue analysis.

## Implemented features

- TPC-H `.tbl` input reader for the `lineitem` and `part` tables.
- Structure-of-arrays (SoA) storage for the lineitem columns used by the implemented queries.
- Q1: filter by ship date, group by return flag and line status, and compute TPC-H aggregates.
- Q6: date, discount, and quantity filtering with a parallel partitioned scan and per-thread partial aggregation.
- Q14: build a part-key lookup table, join qualifying lineitems to parts, and compute promotional revenue percentage.
- CMake build, CTest smoke tests, TPC-H data preparation helper, and repeatable timing harness.
- Optional DuckDB reference-result validation.
- GitHub Actions build and test workflow.

## Scope and limitations

Strata is currently a **query-specific analytical engine**, not a general SQL database. It does not parse SQL, build a general query plan, support transactions, or implement the full TPC-H suite. Scan loops are scalar C++ loops over column arrays; SIMD/vector intrinsics and a general vectorized operator pipeline are not implemented. Q6 uses CPU threads; Q1 and Q14 currently run single-threaded. The Q14 lookup is an in-memory hash table keyed by part key.

This is an understandable systems project that can be extended toward a general operator pipeline. It makes no performance comparison claims until measured against a reference engine on a recorded machine and dataset.

## Build

Requirements: CMake 3.20+ and a C++20 compiler.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

## Generate TPC-H data

Install/build the official TPC-H `dbgen` utility separately, then run:

```bash
python tools/prepare_data.py --scale 0.01 --output data
```

Strata expects `data/lineitem.tbl` for Q1/Q6 and `data/part.tbl` additionally for Q14. Generated data files are ignored by Git and are not included in this repository.

## Run queries

```bash
./build/strata --query Q1 --data-dir data
./build/strata --query Q6 --data-dir data --threads 4
./build/strata --query Q14 --data-dir data
```

The CLI writes a pipe-separated result header and result rows to standard output. Errors are written to standard error with a non-zero exit status.

## Benchmark harness

```bash
python tools/benchmark.py --binary build/strata --data-dir data --query Q6 --threads 4 --repetitions 5 --output results/q6.json
```

The harness records each wall-clock duration, median/min/max, platform, command, and query output. Timing includes process startup and data loading; it is not a kernel-only measurement. Use the same data scale, compiler, build flags, machine, and thread count when comparing runs. No benchmark results are published in this repository yet.

## Reference validation against DuckDB

Install the optional dependency and compare the three implemented query results against DuckDB:

```bash
python -m pip install -r requirements-optional.txt
python tools/compare_duckdb.py --binary build/strata --data-dir data --threads 4
```

The validator checks Q1 grouped rows and Q6/Q14 numeric results within a configurable floating-point tolerance. This validates result equivalence for the supplied data; it is not a performance comparison.

## Tests

CTest runs CLI smoke tests and synthetic fixtures that check Q1 aggregates, Q6 revenue, and Q14 promotional revenue percentage. These fixtures validate a small set of known cases; use the DuckDB validator above for reference-result checks on generated TPC-H data.

## License

MIT.
