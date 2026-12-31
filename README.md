# Strata — TPC-H Query Engine

Strata is an experimental C++ query-engine project for learning and measuring the core systems techniques used in analytical databases.

The implementation will be built in small, testable milestones. The initial repository is only a project scaffold; it does not yet execute TPC-H queries and makes no performance claims.

## Goals

- Build a compact columnar data representation.
- Implement scan, filter, projection, aggregation, and join operators.
- Add query execution over selected TPC-H workloads.
- Explore vectorized processing and parallel execution.
- Compare results and performance against a documented reference engine.

## Planned milestones

1. C++ project scaffold and build configuration.
2. TPC-H data preparation and schema documentation.
3. Columnar storage and typed column access.
4. Scan and filter operators.
5. Aggregation operators and Q1/Q6.
6. Hash join and Q14.
7. Parallel execution.
8. Correctness checks and reproducible benchmarks.

## Current status

**Milestone 1: project scaffold.** The current executable supports only `--help` and `--version`. Query execution is not implemented yet.

## Build

Requirements: CMake 3.20+ and a C++20 compiler.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

Run:

```bash
./build/strata --help
./build/strata --version
```

## Correctness and performance

Query results will be checked against a reference implementation before performance comparisons are reported. Benchmark reports will include the dataset scale, hardware, compiler, build flags, and measurement procedure. No benchmark results are claimed at this stage.

## License

MIT. See [LICENSE](LICENSE).
