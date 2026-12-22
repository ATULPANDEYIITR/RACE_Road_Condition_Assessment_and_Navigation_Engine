# Changelog

All notable changes to RACE are documented here.

## [1.0.0] - 2026-12-22

### Added

- Dependency-free Python road-condition scoring and condition classification.
- CSV road-network ingestion with validation and optional coordinate-derived distance.
- Directed and bidirectional graph support with Dijkstra condition-aware routing.
- CLI commands for segment assessment and route planning with text and JSON output.
- C++17 standalone segment scorer using the same scoring formula.
- Synthetic sample road network, Python tests, CTest smoke test, and GitHub Actions CI covering Python 3.10-3.14 with immutable Node 24-compatible action pins.
- Documentation for scoring assumptions, data schema, installation, architecture, deployment, and limitations.
