# RACE: Road Condition Assessment and Navigation Engine

RACE is a local road-network assessment and condition-aware route-planning engine. It reads a road-segment CSV, calculates a transparent 0-100 condition score for each segment, classifies road condition, estimates travel time, and finds routes that balance distance with assessed road quality.

The Python package is the complete engine. A small C++17 command-line utility provides the same segment-scoring formula as a standalone reference implementation. The project has no runtime third-party dependencies and does not call external services.

> **Operational limitation:** the supplied sample data is synthetic. The scoring weights and speed adjustment are transparent engineering heuristics, not a calibrated pavement-management standard. Validate and calibrate them against local inspection data before using outputs for public-road operations, emergency dispatch, maintenance prioritisation, or safety-critical navigation. RACE does not provide live traffic, GPS tracking, map tiles, turn-by-turn instructions, or road-closure feeds.

## Features

- Road condition score from 0 (critical) to 100 (excellent).
- Weighted assessment of roughness, pothole density, crack severity, and drainage severity.
- Condition categories: Excellent, Good, Fair, Poor, and Critical.
- CSV ingestion with row-specific validation errors and optional coordinate-based distance calculation.
- Directed and bidirectional road segments.
- Dijkstra route planning with a configurable road-condition penalty.
- Estimated travel time using the segment speed limit and a conservative condition adjustment.
- Human-readable and JSON output for scripts and downstream systems.
- C++17 reference scorer and GitHub Actions build/test workflow.

## Requirements

- Python 3.10 or newer.
- CMake 3.20 or newer and a C++17 compiler for the optional C++ utility.
- No Python runtime packages are required.

## Quick start

Run from the repository root:

```bash
python -m race assess --input data/sample_roads.csv
python -m race route --input data/sample_roads.csv --origin A --destination E
```

The same commands work through the compatibility entry point:

```bash
python main.py assess --input data/sample_roads.csv
python main.py route --input data/sample_roads.csv --origin A --destination E --condition-weight 2
```

Print machine-readable JSON:

```bash
python -m race assess --input data/sample_roads.csv --format json
python -m race route --input data/sample_roads.csv --origin A --destination E --format json
```

Install the package to use the `race` command:

```bash
python -m pip install .
race --help
```

## Road data format

Input is a UTF-8 CSV with one row per road segment. Required columns are:

| Column | Meaning | Validation |
|---|---|---|
| `segment_id` | Unique road-segment identifier | Non-empty, unique |
| `start_node` | Segment origin node | Non-empty |
| `end_node` | Segment destination node | Non-empty and different from start |
| `roughness` | Surface roughness severity | 0-10; higher is worse |
| `potholes_per_km` | Observed pothole count per kilometre | 0 or greater |
| `crack_severity` | Crack severity | 0-10; higher is worse |
| `drainage_severity` | Drainage problem severity | 0-10; higher is worse |

Optional columns:

| Column | Meaning | Default / rule |
|---|---|---|
| `distance_km` | Segment length in kilometres | Required unless all four endpoint coordinates are present; must be greater than zero |
| `speed_limit_kph` | Posted or configured speed limit | 50 km/h |
| `one_way` | Whether travel is allowed only from start to end | `false`; accepts `true/false`, `yes/no`, or `1/0` |
| `start_lat`, `start_lon`, `end_lat`, `end_lon` | WGS84 endpoint coordinates | Supply all four or none; valid latitude/longitude ranges |

A sample network is available at `data/sample_roads.csv`. It is synthetic demonstration data, not a representation of any real road.

## Condition scoring

Each input metric is normalised to a 0-1 risk value and capped at 1. The score is:

`100 × (1 - (0.40 × roughness risk + 0.25 × pothole risk + 0.20 × crack risk + 0.15 × drainage risk))`

- Roughness risk = `min(roughness / 10, 1)`.
- Pothole risk = `min(potholes_per_km / 20, 1)`.
- Crack risk = `min(crack_severity / 10, 1)`.
- Drainage risk = `min(drainage_severity / 10, 1)`.

| Score | Category |
|---:|---|
| 85-100 | Excellent |
| 70-84.99 | Good |
| 50-69.99 | Fair |
| 30-49.99 | Poor |
| 0-29.99 | Critical |

These weights and thresholds are configurable in source code rather than external configuration, so changes remain reviewable and testable. They are starting assumptions and should be calibrated with representative inspection data before operational use.

## Route planning

The graph uses named nodes and road segments as edges. Bidirectional segments can be traversed in either direction; `one_way=true` permits travel only from `start_node` to `end_node`.

For each segment, the route cost is:

`distance_km × (1 + condition_weight × (1 - condition_score / 100))`

Dijkstra's algorithm selects the lowest total cost. `condition_weight` is restricted to 0-10 and defaults to 2:

- `0` selects the shortest-distance route.
- Higher values increasingly favour segments with better assessed condition.
- A missing or directionally inaccessible route returns a clear error instead of a partial route.

Estimated segment speed is `speed_limit_kph × (0.5 + 0.5 × condition_score / 100)`. The route estimate is the sum of segment estimates. It is a planning estimate, not a live ETA.

## C++17 scoring utility

The C++ command-line utility accepts the four condition metrics in the same order and uses the same weights and severity caps:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure

./build/race-score 3 2 2 1
./build/race-score --help
```

Running `race-score` with no arguments scores the built-in demonstration values. Invalid inputs return exit code 2.

## Tests and CI

Run all Python tests:

```bash
python -m unittest discover -s tests -v
```

Run the C++ build and smoke test using the commands above. GitHub Actions runs Python lint/tests and the C++ build on pushes and pull requests targeting `main`, and can also be started manually from the Actions tab.

## Architecture

```text
race/
  models.py     Validated road-segment and route data models; scoring and distance
  io.py         UTF-8 CSV loading and row-level validation
  network.py    Road graph, assessment reports, and Dijkstra route planning
  cli.py        assess and route command-line interface
  __main__.py   python -m race entry point
main.py         Source-checkout compatibility entry point
main.cpp        C++17 segment scoring utility
CMakeLists.txt  CMake build and CTest smoke test
data/           Synthetic example road network
tests/          Python unit, integration, and CLI tests
```

## Configuration

RACE does not require environment variables, API keys, credentials, a database, or a hosted service. `.env.example` is included to make that explicit. Pass the CSV path and route options as command-line arguments. The condition weights, categories, and route formula are documented above and defined in the `race` package.

## Deployment

RACE is a local, offline CLI/package. Install it in the target environment with `python -m pip install .`, provide a validated road CSV, and invoke `race assess` or `race route`. For the C++ scorer, build the executable with CMake. There is no hosted deployment target or paid-service dependency in the repository; no cloud resources are created by this project.

For operational roll-out, use a controlled release process, validate input provenance and coordinate reference systems, calibrate scoring thresholds, and compare route outputs with surveyed roads and established routing data before production use.

## Troubleshooting

- **`No module named race`:** run the command from the repository root or install the package with `python -m pip install .`.
- **Missing CSV columns:** include all required headers exactly as shown in the data-format section.
- **CSV row validation error:** the message identifies the row and invalid field; check numeric ranges, node names, and optional coordinate completeness.
- **No route found:** verify that the origin and destination exist and that one-way links permit travel in the required direction.
- **No route due to unknown node:** node identifiers are case-sensitive and must match the CSV exactly.
- **CMake cannot find a compiler:** install a C++17-compatible compiler and CMake 3.20 or later, then configure the build again.
- **Unexpected route:** inspect segment condition inputs and adjust `--condition-weight`; weight 0 is shortest-distance routing.

## Scope and data responsibility

RACE processes the road condition values supplied by the operator. It does not independently inspect road surfaces or verify whether observations are current, accurate, or authorised for use. Keep source, collection date, survey method, and quality-control records with the dataset used for operational decisions. Do not treat a synthetic/demo network as real infrastructure data.