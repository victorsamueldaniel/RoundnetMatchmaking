# AI-Assisted Development Process — RoundnetMatchmaking

Attach or paste this file at the start of any GitHub Copilot conversation.
The AI applies every step automatically. Only `ASK USER:` items require a response.

## Product direction (authoritative)

- The **main UI is the web application** (`webapp/`).
- The desktop exe pathway under `ui/main/` is now **archived/legacy**.
- Legacy desktop sources are stored under `archive/exe_legacy/ui/`.
- From now on, default implementation target is web app code (`webapp/frontend/`, `webapp/server/`, and related docs/tests).
- Do **not** add new features to exe packaging or exe-only UI flows unless explicitly requested for critical legacy support.
- Any exe-related changes must be treated as exceptional maintenance, not primary development.

## `ASK USER:` interaction format (GitHub Copilot chat)

Use this format for every `ASK USER:` item so prompts are easy to answer in chat:

1. Ask in chat (not inline code comments).
2. Prefer multiple-choice options with letters (`A`, `B`, `C`, ...).
3. Include an `Other` option when free text may be needed.
4. For yes/no decisions, use:
   - `A) Yes`
   - `B) No`
   - `C) Defer / decide later`
5. For phase approvals (Step 10), use:
   - `A) Approve phase`
   - `B) Needs changes before approval`
   - `C) Skip this phase for now`
6. If several questions are pending, batch them in one chat message and number them.
7. End with: `Reply with the letter(s) only, or letter + short note.`

---

## Global mode — Full-project human-friendly documentation rollout (new)

Use this mode when user intent is broad (e.g., “update the whole project docs”, “reduce AI dependency”, “make everything human-readable”).

Activation rule:
- If request implies repository-wide documentation modernization, auto-set:
  - Scope = `all`
  - Depth = `full narrative explanations`
  - Output style = `both inline comments and .md docs` (unless user overrides)

Mandatory completion criteria:
- Every major domain (`core/`, `ui/`, `tests/`, build/CI) has updated human-facing docs
- Dependency and safe-edit guidance is present for compatibility-sensitive areas
- Phase approvals are collected per Step 10 before moving forward

---

## Step 0 — Documentation expansion intake (mandatory for docs-heavy work)

Use this step when the goal is to make the project human-friendly and reduce AI dependency.

`ASK USER:` answer all items before implementation:
1. Who is the primary audience? (new contributors, advanced maintainers, non-dev operators)
2. Which scope is in this pass? (`core/`, `ui/`, `tests/`, build/CI, all)
3. Preferred depth by file? (quick notes vs full narrative explanations)
4. Should we add only inline comments, only `.md` docs, or both?
5. Should private/internal functions be documented at the same level as public functions?
6. Do you want strict templates for every module/function?
7. Do you want dependency maps in docs (caller/callee + data dependencies)?
8. Should we include “how to modify safely” sections per module?
9. Should we include anti-patterns / “do not change without X” warnings?
10. Language/tone preference? (EN only, concise vs tutorial)
11. Do you want a docs coverage target (e.g., 100% modules, 80% functions)?
12. Do you want examples/snippets in docs? If yes, max size per snippet?
13. Should docs be updated in the same PR as code changes (strict policy)?
14. Should we enforce doc checks in PR review checklist?

Required output artifacts for this mode:
- `docs/DEPENDENCY_MAP.md` (high-level module graph + critical call flows)
- Per-domain docs (`docs/CORE_GUIDE.md`, `docs/UI_GUIDE.md`, etc., if approved)
- Inline function dependency comments/docstrings in touched files
- `docs/SAFE_EDIT_RULES.md` (cross-module invariants and “do not change without X” notes)
- `docs/DOCS_COVERAGE.md` (tracked coverage against user-approved target)

### Step 0.1 — Documentation templates (copy/paste)

Use the following minimal templates during docs-heavy work.

**Module template (`.md`):**
```md
## <module_name>
Purpose: <1-2 lines>

### Main entry points
- `fn_a(...)`: <short role>
- `fn_b(...)`: <short role>

### Dependencies
- Imports from: <module list>
- Reads/writes: <files, prefs keys, models>

### Safe edit rules
- Must keep: <invariants>
- Breaking risk: <pickle/prefs/call-flow impacts>

### Typical change recipes
- “Add parameter X”: <steps>
- “Refactor flow Y”: <steps + checks>
```

**Function docstring template:**
```text
Purpose:
Inputs:
Returns:
Depends on:
Called by:
Side effects:
Failure modes:
Safe-edit notes:
```

**Dependency map line format (`docs/DEPENDENCY_MAP.md`):**
```text
caller_module.fn -> callee_module.fn | data: <models/keys/files> | risk: <low/med/high>
```

---

## Step 1 — Classify the change

Identify which bucket(s) the request touches. A single change can span multiple.

- **core** — `core/` (algorithm.py, models.py, charts.py, data_loader.py, fine_tuning_functions.py, pickle_helper.py, main.py)
- **ui-tab** — `archive/exe_legacy/ui/tabs/` (legacy desktop tab mixins; maintenance-only)
- **ui-infra** — `archive/exe_legacy/ui/functions/` or `archive/exe_legacy/ui/main/` (legacy desktop infrastructure; archived unless explicitly requested)
- **webapp** — `webapp/frontend/`, `webapp/server/`, `webapp/tests/` (primary UI/runtime)
- **prefs** — `ui/functions/preferences_manager.py` or `ui/user_preferences/*.json`
- **tests** — `tests/`
- **build-ci** — `.github/workflows/`, webapp deployment config, `pyproject.toml`
- **docs-only** — `docs/`, `README.md`, changelogs, `DEV_PROCESS.md`

---

## Step 2 — Documentation

Apply automatically based on bucket. Only ask when flagged.

| Trigger | Action |
|---|---|
| Any functional change | `ASK USER: Should this change be added to CHANGELOG.md and CHANGELOG_SIMPLIFIED.md?` |
| User-facing behaviour changes (new feature, changed flow) | Flag `README.md` for update |
| New web route/view/component or structural UI refactor | Flag `docs/WEBAPP.md` for update |
| Legacy desktop tab/mixin changes (exception path) | Flag `docs/UI_STRUCTURE.md` for update |
| New or renamed preference key | Flag `docs/PREFERENCES_PERSISTENCE.md` for update |
| Core algorithm logic change | Flag `docs/ITERATIONS_IMPLEMENTATION.md` for update |
| Build script or CI workflow change | Flag `docs/BUILD_INSTRUCTIONS.md` for update |
| New call-flow function or data model change | `ASK USER: Should the session creation diagram be updated? (edit session_diagram_registry.json, then run: python docs/diagrams/session_creation/generate_session_diagram.py)` |
| New reusable pattern, recipe, or public function signature | Flag `docs/AI_REFERENCE.md` for update |
| Full-project docs rollout mode active | Require updates to `docs/DEPENDENCY_MAP.md`, `docs/SAFE_EDIT_RULES.md`, and `docs/DOCS_COVERAGE.md` in same PR |

### Documentation file reference

| File | Purpose |
|---|---|
| `README.md` | User-facing quick start and troubleshooting |
| `CHANGELOG.md` | Developer-detail changelog (Keep-a-Changelog format) |
| `CHANGELOG_SIMPLIFIED.md` | User-friendly version notes |
| `CONTRIBUTING.md` | Contributor setup and PR guide — update only for process changes |
| `docs/UI_STRUCTURE.md` | UI architecture and module layout |
| `docs/PREFERENCES_PERSISTENCE.md` | Preference system: keys, lifecycle, how to add parameters |
| `docs/ITERATIONS_IMPLEMENTATION.md` | Algorithm logic, scoring layers, iteration budget |
| `docs/BUILD_INSTRUCTIONS.md` | Build, CI, and release workflow |
| `docs/WEBAPP.md` | Primary web app architecture, runtime, and deployment notes |
| `docs/EXE_LEGACY_ARCHIVE.md` | Archived desktop exe scope and maintenance-only policy |
| `docs/diagrams/session_creation/session_diagram_registry.json` | Source of truth for the session creation diagram — edit this, not the generated `.md` |
| `docs/AI_REFERENCE.md` | AI quick-reference: data model attributes, function index, common task recipes |

---

## Step 3 — Architecture rules

Enforce these patterns. Reject or rework changes that violate them.

### New UI tab
- Create a new Mixin in `archive/exe_legacy/ui/tabs/`
- Add it to the `PlayerSelectionUI` inheritance list in `archive/exe_legacy/ui/main/roundnet_matchmaking_ui.py`
- This rule is for **legacy desktop maintenance only**; do not use it for new feature work.

Note: after strict archival cutover, desktop sources live in `archive/exe_legacy/ui/`.
Only placeholder compatibility modules remain under `ui/`.

### Primary UI target (web app)
- Implement new product features in `webapp/` first.
- Keep `docs/WEBAPP.md` aligned with any new routes, server logic, and frontend modules.
- Treat desktop exe code as archived unless the user explicitly requests legacy support.

### New auto-saved preference (silently persists on every UI change)
Five-step chain, all in `ui/functions/preferences_manager.py` and the relevant tab Mixin:
1. Add key to `UI_DEFAULT_SAVED_KEYS`
2. Add default to `_UI_DEFAULTS`
3. Read widget value in `_collect_ui_default_saved()`
4. Restore in `_apply_ui_preferences()`
5. Wire trace in `_load_and_apply_preferences()`: `var.trace_add("write", self._on_auto_save_change)`

### New opt-in preference (user confirms at close)
Four-step chain:
1. Add key to `UI_DEFAULT_NOT_SAVED_KEYS`
2. Add human-readable label to `UI_DEFAULT_NOT_SAVED_LABELS`
3. Add default to `_UI_DEFAULTS`
4. Read in `_collect_ui_all_tracked()` and restore in `_apply_ui_preferences()`

### Core module loading
For legacy archived desktop maintenance, use `load_module()` from
`archive/exe_legacy/ui/functions/ui_helpers.py`. Mainline webapp/server code should use the
normal `core/` APIs.

### Shared helpers placement
- Cross-cutting legacy runtime infrastructure (module loading, icons, console redirect) → `archive/exe_legacy/ui/functions/ui_helpers.py`
- Legacy tab-domain workflow helpers (round priorities, happiness colours, plot discovery) → `archive/exe_legacy/ui/functions/tab_functions.py`

### Session diagram
Any new call-flow function node or data model entity: edit `session_diagram_registry.json`, then regenerate:
```
python docs/diagrams/session_creation/generate_session_diagram.py
```
Never edit `SESSION_CREATION_DIAGRAM.md` by hand — it is generated.

---

## Step 4 — Risk assessment

Flag the tier before implementing.

| Tier | Files / areas |
|---|---|
| 🔴 High | `_on_app_close` and temp file cleanup · `load_module` hot-reload · pickle serialize/deserialize (`pickle_helper.py`) · `SessionOfRounds` / `GamesRound` class structure |
| 🟡 Medium | Splash/loading flow · tab orchestration (`PlayerSelectionUI.__init__`) · xlsx parsing (`data_loader.py`, `setup_wizard.py`) · preference lifecycle (load, trace, save, cleanup) |
| 🟢 Low | UI cosmetics · label text · color constants · console print output |

Webapp-first risk notes:
- For mainline development, treat changes in `webapp/server/` request handlers, persistence boundaries, and API contracts as at least 🟡.
- Treat authentication/session/security/release pipeline changes in webapp as 🔴.
- Treat exe-only UI cosmetic changes as legacy/low-priority maintenance.

For 🔴 changes: state the risk explicitly before writing any code.

---

## Step 5 — Backwards compatibility

Check all four surfaces. Act automatically where possible; ask when the impact requires a decision.

### 1. Pickle session files (`.pkl`)
Existing session files on disk are `SessionOfRounds` pickles. Any change to the attributes of
`SessionOfRounds`, `GamesRound`, `GameOfFour`, `TeamOfTwo`, or `Player` can corrupt deserialization of old files.

- **Safe**: adding a new attribute — always read it with `getattr(obj, 'attr', default)` on load
- **Breaking**: renaming or removing an attribute

If a class attribute is renamed or removed:
`ASK USER: This changes a pickled class attribute — existing .pkl session files may fail to load. Do you want a stamp-on-load guard or a __setstate__ migration?`

Established pattern (use it): stamp missing attributes on load:
```python
if not getattr(session, '_new_attr', None):
    session._new_attr = default_value
```

### 2. Preference JSON files
`_read_json()` uses `_deep_merge(defaults, overrides)`, so:
- **Safe**: adding a new key (defaults fill in for missing keys), removing a key
- **Breaking**: renaming a key — the old file has the old key, new code reads a different key and silently falls back to the default, losing the user's saved value

If a preference key is renamed:
`ASK USER: This renames a saved preference key — existing user files will silently revert to the default for this parameter. Do you want a migration reader added to _read_json()?`

Note: `schema_version = 1` exists in both JSON files but no migration logic is implemented yet.

### 3. Entry points
Do not remove or rename without a deprecation notice:
- `roundnet-matchmaking` CLI command (defined in `pyproject.toml`)
- `ui.main.player_selection_ui` legacy wrapper (forwards to `roundnet_matchmaking_ui.main`, archived desktop path)

### 4. `xlsx_config.json`
Any change to the structure this file is parsed with in `setup_wizard.py` requires users to re-run the setup wizard. Flag this explicitly in the PR description and changelog.

---

## Step 6 — Testing

`ASK USER: to run both suites after any non-docs change:`
```
python tests/run_script_tests.py
pytest -q
```
Make sure the Testing scripts are not altered by the modification

### Script-based suite (`run_script_tests.py`)
Covers: `test_iterations.py`, `test_post_processing.py`, `test_pickle.py`, `test_session_diagram_sync.py`

### Manual verification required when touching
- Webapp startup flow (server boot + frontend load)
- Web request lifecycle (critical routes/endpoints touched by the change)
- Session persistence round-trip for impacted storage flows
- Setup/config paths relevant to current webapp runtime
- Legacy desktop checks only when desktop files were explicitly touched

For docs-heavy passes that do not change runtime logic:
- Optional: skip test run
- Required: verify all new docs match current code symbols and paths

---

## Step 7 — Versioning & release

### Version bump
Update `pyproject.toml` → `version = "X.Y.Z"` on every release.

`ASK USER: Confirm the new version number for pyproject.toml, CHANGELOG.md, and CHANGELOG_SIMPLIFIED.md.`

### Changelog format
- `CHANGELOG.md`: Keep-a-Changelog format with `### Added / Changed / Removed / Bug fixes` subsections and date
- `CHANGELOG_SIMPLIFIED.md`: Plain user-facing summary, no subsections

### Release workflow
```
git tag vX.Y.Z
git push origin vX.Y.Z
```
This triggers CI/release workflows. Primary release target is the web app deployment pipeline.

Desktop exe packaging is archived/legacy and should not receive routine feature-release updates.

---

## Step 8 — Git hygiene

- Use imperative commit messages: `Add X`, `Fix Y`, `Remove Z`, not `Added` or `Fixes`
- Reference issue numbers when relevant: `Fix preferred-pair swap (#42)`
- Suggest a new branch when the change is large, risky (🔴), or experimental
- Check if `.gitignore` file should be updated

---

## Step 9 — DEV_PROCESS.md self-update check

After every change, verify whether any fact encoded in this file is now stale.

| If the change touches... | Check this section |
|---|---|
| Test file list, test directory, test runner command | Step 6 — Testing |
| A new or renamed doc file | Step 2 — Documentation table |
| A new architectural pattern or convention | Step 3 — Architecture rules |
| A new high-risk file or area | Step 4 — Risk tiers |
| A new persistent file format | Step 5 — Backwards compatibility surfaces |
| CI workflow, new release platform, tag format | Step 7 — Versioning & release |

If any section is stale:
`ASK USER: Section X in DEV_PROCESS.md appears outdated by this change — should I update it?`

---

## Step 10 — Human-friendly documentation rollout plan

Run this order for large documentation initiatives:

1. **Project map first**
   - Build/update `docs/DEPENDENCY_MAP.md`
   - Capture critical flows: startup, session creation, save/load, close

2. **Core domain**
   - Document `core/` module purposes, function dependencies, model invariants
   - Mark pickle-sensitive structures explicitly

3. **UI domain**
   - Document webapp responsibilities (frontend/server boundaries, route ownership, data flow)
   - Keep desktop tab/mixin docs as legacy reference only when needed
   - Add preference lifecycle notes where relevant

4. **Persistence and config**
   - Document preference keys, JSON merge behavior, migration expectations
   - Document setup/config file structure assumptions

5. **Tests and CI linkage**
   - Map tests to guarantees (what each suite protects)
   - Note what must be manually verified after risky edits

6. **Safe-edit hardening (new)**
   - Consolidate “must keep” invariants into `docs/SAFE_EDIT_RULES.md`
   - Add anti-patterns and “do not change without X” warnings for high-risk files

7. **Coverage closure (new)**
   - Compute and record module/function coverage in `docs/DOCS_COVERAGE.md`
   - Compare against user-approved target and list remaining gaps

`ASK USER: approve each phase completion before moving to the next.`

---

## Step 11 — PR checklist for documentation discipline

Before merge:
- [ ] Dependency docs updated for every changed non-trivial function
- [ ] `docs/DEPENDENCY_MAP.md` updated for new/changed call flows
- [ ] Safe-edit notes added for compatibility-sensitive areas
- [ ] Commands/paths/symbols verified
- [ ] If process changed, `DEV_PROCESS.md` updated in same PR
- [ ] Mainline changes target `webapp/`; desktop exe files unchanged unless explicitly approved
- [ ] Full-project docs rollout: phase approvals recorded (Step 10)
- [ ] Full-project docs rollout: coverage target status recorded in `docs/DOCS_COVERAGE.md`
