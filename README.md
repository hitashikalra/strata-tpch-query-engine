# Strata — TPC-H Query Engine

Strata is an experimental C++ query-engine project for learning and measuring the core systems techniques used in analytical databases.

The implementation is being built in small, testable milestones. The current repository is a command-line and build-system scaffold; it does not yet execute TPC-H queries and makes no performance claims.

## Goals

- Build a compact columnar data representation.
- Implement scan, filter, projection, aggregation, and join operators.
- Add query execution over selected TPC-H workloads.
- Explore vectorized processing and parallel execution.
- Compare results and performance against a documented reference engine.

## Development milestones

1. [x] C++ project scaffold, CLI, and CMake build configuration.
2. [ ] TPC-H data preparation and schema documentation.
3. [ ] Columnar storage and typed column access.
4. [ ] Scan and filter operators.
5. [ ] Aggregation operators and Q1/Q6.
6. [ ] Hash join and Q14.
7. [ ] Parallel execution.
8. [ ] Correctness checks and reproducible benchmarks.

## Current implementation

The `strata` executable currently supports:

- `--help` / `-h`: print usage.
- `--version`: print the project version.

Query execution, TPC-H loading, and benchmark code are not implemented yet.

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

## Continuous integration

GitHub Actions configures and builds the CMake project, then runs the CTest suite on pushes and pull requests.

## Correctness and performance

Query results will be checked against a reference implementation before performance comparisons are reported. Benchmark reports will include the dataset scale, hardware, compiler, build flags, and measurement procedure. No benchmark results are claimed at this stage.

## License

MIT. See [LICENSE](LICENSE).
