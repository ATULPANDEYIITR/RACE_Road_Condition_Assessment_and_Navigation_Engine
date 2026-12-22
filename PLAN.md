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
- [x] Complete README, changelog, progress log, environment example, and ignore rules.
- [ ] Publish changes to the default branch and verify the resulting commit and CI run.
- [ ] Perform a fresh checkout/install/test using the public GitHub repository; the current execution environment cannot resolve github.com for Git transport.
- [ ] Create the requested `backup-before-agent` tag; the connected GitHub action set does not expose tag-object/ref creation. A `backup-before-agent` backup branch has been created at the initial commit instead.

## Prioritised milestones

1. **Foundation:** define data validation, scoring, and CSV contracts.
2. **Core engine:** build graph traversal and condition-aware shortest path selection.
3. **Operator interface:** implement the CLI and sample data.
4. **Quality:** add Python and C++ tests, build configuration, and CI.
5. **Operations:** document assumptions, data limits, installation, execution, and troubleshooting.
6. **Release verification:** publish, inspect CI, and tag only when the available Git operations permit it.

## Decisions

- Python is the primary full engine because the initial project already contains a Python entry point and it enables dependency-free CSV, graph, and CLI functionality.
- The existing C++17 target is retained as a small independent scoring utility with a matching formula, rather than duplicating the full graph engine.
- No web API, map provider, database, traffic feed, or cloud service is added because the initial repository has no such integration and the project can deliver its core purpose offline.
- The condition model is an explicit heuristic. It is not represented as a validated pavement standard and must be calibrated using local inspection data before operational use.
- Direct GitHub API commits will be used because local Git transport cannot resolve github.com in this execution environment. No force push or branch-protection bypass will be attempted.
