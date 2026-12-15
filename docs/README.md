# Documentation Index

## Core Documents
- `WEBAPP.md`: web app architecture, API, session JSON format, deployment notes, and parity with the desktop app.
- `EXE_LEGACY_ARCHIVE.md`: legacy desktop archive scope and maintenance policy.
- `CORE_GUIDE.md`, `UI_GUIDE.md`, `DEPENDENCY_MAP.md`, and `SAFE_EDIT_RULES.md`: architecture and safe-change guidance.
- `DOCS_COVERAGE.md`: documentation coverage status and remaining gaps.
- `BUILD_INSTRUCTIONS.md`: historical desktop executable packaging notes and the 2.2.2 release workflow.
- `ITERATIONS_IMPLEMENTATION.md`: iteration-specific implementation notes.
- `MIXING_EFFICIENCY_REPORT.md`: 1000-session simulation analysis of player-mixing quality and bench distribution.
- `diagrams/session_creation/SESSION_CREATION_DIAGRAM.md`: generated function/data model summary for session creation.

## Analysis Utilities
- `tests/analyze_mixing_efficiency.py`: runs batch simulations and exports mixing metrics to `xlsx/mixing_efficiency_out.xlsx`.
- `tests/mixing_simulation.py` and `tests/mixing_metrics.py`: shared simulation and metric utilities used by the analysis script.
- `scripts/extract_mixing_report_stats.py`: helper to read and summarize key stats from `xlsx/mixing_efficiency_out.xlsx`.

## Diagram Maintenance
- Source registry: `diagrams/session_creation/session_diagram_registry.json`
- Generator script: `diagrams/session_creation/generate_session_diagram.py`
- Regenerate docs: `python docs/diagrams/session_creation/generate_session_diagram.py`
- Check for drift: `python docs/diagrams/session_creation/generate_session_diagram.py --check`

## Recommended Next Additions
- `ARCHITECTURE.md`: system architecture and data flow.
- `API.md`: public interfaces and extension points.
