# Core Guide

## core package
Purpose: implement session generation logic, domain models, persistence helpers, and analytical outputs.

### Main entry points
- `core/main.py`: high-level orchestration entry point for core session processing.
- `core/algorithm.py`: generation/scoring iteration logic.
- `core/models.py`: data structures (`SessionOfRounds`, `GamesRound`, `GameOfFour`, `TeamOfTwo`, `Player`).
- `core/pickle_helper.py`: save/load for session persistence.
- `core/data_loader.py`: ingestion/parsing of external data sources.
- `core/happiness_breakdown.py`: per-player and aggregate satisfaction metrics.
- `core/charts.py`: chart creation utilities.

### Dependencies
- Imports from: standard library + local `core/*` modules.
- Consumed by: the webapp server and archived legacy desktop orchestration under `archive/exe_legacy/ui/*`.
- Reads/writes: pickle files (`.pkl`) and data loaded from `xlsx/` workflows.

### Safe edit rules
- Keep model attribute compatibility for persisted sessions.
- Do not rename/remove persisted attributes without migration strategy.
- Preserve expected return contracts used by the webapp and legacy archived tab mixins.
- Validate that algorithm output structure remains accepted by chart and happiness modules.

### Typical change recipes
- “Add parameter X”:
  1. Add field/default in config and data pipeline.
  2. Thread through algorithm and any affected helpers.
  3. Update tests and docs.
- “Refactor flow Y”:
  1. Keep external function signatures stable when possible.
  2. Add compatibility shims where needed.
  3. Run script tests and pytest.
