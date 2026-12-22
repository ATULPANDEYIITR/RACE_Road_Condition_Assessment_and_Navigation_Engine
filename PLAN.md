# RACE delivery plan

## Definition of done

- [x] Inspect the initial repository and confirm its intended road-condition and navigation scope.
- [x] Preserve the existing Python and C++17 entry points while giving each a useful role.
- [x] Implement validated road-segment models and a documented condition scoring formula.
- [x] Load CSV road networks with row-specific errors and coordinate distance support.
- [x] Implement directed and bidirectional graph edges and condition-aware route planning.
- [x] Provide text and JSON command-line output with predictable error exit codes.
- [x] Add representative synthetic sample data and document that it is not real road-data.
- [x] Add unit, integration, and CLI tests for validation, scoring, routing, and input handling.
- [x] Add a C++17 build and CTest smoke test.
- [x] Add GitHub Actions checks for Python tests and the C++ build.
- [x] Test the declared Python 3.10+ compatibility range on Python 3.10, 3.11, 3.12, 3.13 and 3.14.
- [x] Pin GitHub Actions to verified immutable action commits and current Node 24-compatible major releases.
- [x] Complete README, changelog, progress log, environment example, and ignore rules.
- [x] Publish changes to the default branch and verify the resulting commit and CI run. Latest implementation/documentation commit: `971302e985433d2f5612da51ffad5fe07d65e5ea`; CI run 51084625587 passed.
- [x] Verify a fresh CI checkout, package installation, Python lint/tests, C++ build, and CTest. A separate local clone could not be performed because local Git transport could not resolve github.com; the GitHub Actions runner successfully performed a clean checkout of the pushed commit.
- [ ] Create the requested `backup-before-agent` tag. The connected GitHub action set does not expose tag-object/ref creation. A `backup-before-agent` backup branch was created at the initial commit instead.

## Prioritised milestones

1. **Foundation:** define data validation, scoring, and CSV contracts. Complete.
2. **Core engine:** build graph traversal and condition-aware shortest path selection. Complete.
3. **Operator interface:** implement the CLI and sample data. Complete.
4. **Quality:** add Python and C++ tests, build configuration, and CI. Complete, including a five-version Python compatibility matrix.
5. **Operations:** document assumptions, data limits, installation, execution, and troubleshooting. Complete.
6. **Release verification:** publish and verify CI. Complete, including the expanded compatibility matrix. Tag/release creation remains unavailable through the connected GitHub operations.

## Decisions

- Python is the primary full engine because the initial project already contains a Python entry point and it enables dependency-free CSV, graph, and CLI functionality.
- The existing C++17 target is retained as a small independent scoring utility with a matching formula, rather than duplicating the full graph engine.
- No web API, map provider, database, traffic feed, or cloud service is added because the initial repository has no such integration and the project can deliver its core purpose offline.
- The condition model is an explicit heuristic. It is not represented as a validated pavement standard and must be calibrated using local inspection data before operational use.
- Direct GitHub API commits were used because local Git transport could not resolve github.com in this execution environment. All branch updates were fast-forward updates with expected-head checks. No force push or branch-protection bypass was attempted.
- GitHub Actions are pinned to verified immutable commit SHAs. The Python workflow tests every minor version declared by the package support floor through the currently released 3.14 series.
