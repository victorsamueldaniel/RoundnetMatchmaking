# Documentation Coverage

## Target
Pending explicit target confirmation from maintainers.

Suggested baseline target:
- Modules documented: 100%
- Functions documented (public + critical internal): 80%

## Current status (initial pass)
- Added:
  - `docs/DEPENDENCY_MAP.md`
  - `docs/CORE_GUIDE.md`
  - `docs/UI_GUIDE.md`
  - `docs/SAFE_EDIT_RULES.md`
  - `docs/DOCS_COVERAGE.md`

## Coverage tracking table
| Domain | Module coverage | Function coverage | Notes |
|---|---:|---:|---|
| `core/` | In progress | In progress | Add per-module function-level docstrings for critical flows |
| `ui/` | In progress | In progress | Add tab-level dependency notes and preference lifecycle details |
| `tests/` | Not started | Not started | Map tests to behavioral guarantees |
| Build/CI | Not started | Not started | Link release/tag workflow and artifact expectations |

## Remaining gaps
1. Extend per-module docs for all core and UI modules.
2. Add test-to-guarantee mapping documentation.
3. Add build/CI domain guide (if required by process scope).
4. Measure function-level coverage with a consistent counting rule.

## Notes
- Keep this file updated in the same change set as major docs additions.
- Record final coverage percentages when target scope is approved.
