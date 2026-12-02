# Changelog
All notable changes to this project are documented in this file.

## [2.2.2] - 2026-12-02
### Added
- New archive structure for legacy desktop code under `archive/exe_legacy/ui/`, including archived copies of desktop `main`, `tabs`, and desktop-only `functions` modules.
- Human-oriented dependency, safe-edit, coverage, core, UI, and EXE archive documentation.
- Balanced-round sit-out ties now prioritize players closest to the roster median level after happiness.

### Changed
- Product direction is now explicitly webapp-first: primary app/runtime is `webapp/`.
- Active desktop paths under `ui/main/`, `ui/tabs/`, and desktop-only helper modules now use archive/placeholder behavior to prevent new feature work on the archived exe pathway.
- Development process docs updated to reflect strict archive cutover and legacy maintenance boundaries.

### Removed
- Desktop exe path from mainline feature-development scope (kept for explicit legacy maintenance only).

## [2.2.1] - 2026-11-19
### Added
- Adjusted happiness compensation for players marked unavailable in a round. The round's mean happiness gain for players who actually played is applied as compensation only to unavailable players, producing separate raw and adjusted happiness histories and statistics.
- Explicit noisy-placement bonuses for level rounds: promoted players receive `+3`, ambiguous/straight-through placements receive `+1`, and demoted players receive `0`.
- Level-round sorting support for `round_level_up_to`, which rounds player levels up to a configured step before adding seeded noise.
- Selection metadata for level-round pairings (`meets_level_tolerance`, `meets_gender_preference`, `pass_num`, `gender_enforced`, and `selected`) for clearer diagnostics and tests.

### Changed
- Raw happiness remains the engine's per-event score, while adjusted happiness is now used consistently for session scoring, least-happy selection, charts, editor display, and web analysis.
- Desktop and web happiness charts now show adjusted happiness labels and cumulative adjusted happiness progression.
- Level-round pairing selection now handles gender constraints and level-gap tolerance in ordered passes.
- The web session loader now derives and restores the generation availability matrix from session JSON, including `not_available` rows.
- Legacy sessions are recalculated lazily before adjusted-happiness reporting or plotting.

### Fixed
- `level_gap_tol` is enforced as a hard cap for balanced and feasible level-round games.
- Level rounds with a mixed-gender constraint now relax gender preference first, while preserving the level-gap cap.
- Level rounds with no pairing under the configured gap now remain schedulable and select the closest possible team gap instead of dropping the game.
- Female-bucket preallocation and level sorting are more stable for mixed-gender level rounds.
- Level-round happiness breakdowns and pending-swap previews now use the actual per-player noisy-placement bonus instead of the old median-level approximation.
- Session statistics refresh now updates both raw and adjusted happiness values after swaps, reordering, preferred-pair updates, and reloads.

### Tests
- Added regression coverage for unavailable-player compensation, adjusted-happiness plotting, legacy-session recalculation, level-gap caps, gender relaxation, closest-gap fallback, mixed-gender preallocation, and level-bonus mapping.

## [2.1.1] - 2026-11-11
### Added
- Compact `editor_and_games_history` persistence in JSON sessions, storing ordered apply operations (`player_swaps` and `round_reorder`) so score-history chips survive save/load on both desktop and web.
- Central gameplay-parameter module `core/gameplay_config.py` as the single source of truth for spectrum names, defaults, mapping, and spectrum trigger computation (`compute_spectrum_game` / `choose_best_spectrum`).

### Changed
- Editor/Games history now behaves as one timeline: restoring Apply `N` preserves forward history and preloads exactly operation `N+1` as pending.
- Reapply after rewind now rewrites the branch (replace next apply + drop future applies) instead of creating a divergent extra apply.
- Spectrum constants and tuning are now imported from `core/gameplay_config.py` in core engine, UI player editing, data loading aliases/defaults, happiness breakdown, and web analysis.

### Fixed
- Round-reorder restore now correctly inverts permutations when navigating backward in history.
- Mixed operation order is now deterministic and replay-safe (`player swap -> round reorder` is distinct from `round reorder -> player swap`).
- Loading JSON sessions without `editor_and_games_history` remains compatible (session loads normally without editor/games history state).

## [2.1.0] - 2026-11-02
### Added
- Partial participation workflow across desktop and web: per-round player availability editing (IN/OUT) with undo, plus separate `not_available` vs `benched out` tracking in generated rounds.
- Generation-time support for computing roster spread `R` from the full app roster (including non-selected players), then persisting it in session params for reproducible reloads.
- Extra regression coverage for availability/round-order consistency, partial-availability generation, and roster-spread behavior.

### Changed
- Session generation fairness now follows display-order behavior with availability-aware bench balancing.
- Web Session-generation participation matrix UX was redesigned (dynamic row insertion/removal, persisted matrix rows, preserved IN/OUT values on re-add).
- When availability reduces playable headcount in a round, game count is auto-reduced to the feasible maximum.

### Fixed
- Availability mismatches after generation/reordering between Session and Editor views.
- Cases where generation produced pathological all-benched rounds when at least one game was feasible.
- Availability reset/loss in web Session tab after running generation or switching tabs.

## [2.0.0] - 2026-09-20
### Added
- Web app (`webapp/`): a FastAPI server on top of `core/` and a React + TypeScript client that runs on phones and computers, with feature parity for player import and edits, round preferences, preferred pairs, advanced parameters, streamed generation, games editor, round reordering, Excel/PNG/JSON/text downloads, chart tabs, contact info, and anonymised bug reports. Deployable on Railway through `Dockerfile` and `railway.json`. See `docs/WEBAPP.md`.
- JSON session documents through `core/session_codec.py`, rebuilt with a full chronological happiness recompute as a safe alternative to pickle files for the web app.
- `core/happiness_breakdown.py`: a per-term explanation of each player's happiness gain, tested against the engine and exposed in the web app.
- Detailed spectrum/spec introspection: engine-side breakdown data now exposes which spectrum profile was chosen for a player, which spectrum conditions were triggered in a game, and how much that spectrum choice contributed to the round score.
- Web packaging and CI support: `pyproject.toml` now exposes a `web` extra, CI builds the web client, and the web API test suite runs in GitHub Actions.

### Changed
- Roundnet Matchmaking is now documented and packaged as a dual-surface project: the original desktop Tkinter app plus a stateless web app backed by the same core matchmaking engine.
- Web sessions use JSON documents instead of pickle files. This keeps session files portable across devices and avoids the code-execution risk of accepting uploaded pickles on a public server.
- Browser storage is now a first-class persistence surface for the web app: players, settings, advanced parameters, and recent sessions stay in local storage until reset or export.
- Spectrum/spec behavior was redefined to use explicit trigger bands instead of looser, harder-to-explain outcomes. In practice this makes the profiles easier to reason about: `Equilibrist` targets genuinely even games, `Hunter` and `Prey` trigger on clearly uneven matchups, `Challenger` now sits in the middle band between balanced and strongly one-sided games, `Classist` remains tied to close teammate level, and `Chill` is driven by the total chill level of the team.
- The setup and documentation text now describe the spectrum profiles in user-facing language rather than leaving them as unexplained internal labels.
- Release and deployment documentation now covers both GitHub Release desktop artifacts and Railway deployment for the web app.

### Fixed
- Balanced rounds: `generate_all_game_combinations` samples each combination independently. The depth-first search stopped after `num_iter` leaves that all shared the same first games. On 16 synthetic sessions (13 to 27 players, 10 seeds, both versions scored with the same happiness rules) the chosen session score improved in all 16 cases (+8.1 on average) and the least happy player gained 3.5 happiness on average.
- Level rounds: the level noise is drawn per player from one generator per round; the same seeded draw was applied to every player, so it had no effect.
- Benched players get empty teammate and opponent history entries, so `recalculate_happiness(round_idx)` reads the right round.
- `force_preferred_pairs_in_session` recomputes the rounds after the swapped one, and its score threshold works with negative scores.
- Level rounds use the configured `weight_same_teammate`.
- A round where no valid combination exists now benches every player; they used to be neither in a game nor on the bench, with a stale gain and shifted histories.
- Forcing preferred pairs ranks candidates on the swapped round only and recomputes the later rounds once a swap is applied, which keeps it fast on large sessions.
- Excel export: teams in on-screen order, statistics computed from the players, read-only file named after the exported file, dates evaluated at call time.
- Session games image no longer crashes on names without an ASCII capital letter.
- Happiness by gender box plot colors for `Male` and `Female`.
- Spectrum/spec scoring is now inspectable term by term, which makes it much easier to verify why a given player was treated as `Prey`, `Hunter`, `Equilibrist`, `Challenger`, `Chill`, or `Classist` in a round.
- Round reordering, web session viewing, and JSON reloads all recompute happiness chronologically from the actual round structure, keeping histories and exported statistics consistent.

### Removed
- `extra_parameters` keys `generate_all_game_combinations.max_combos.depth_0` and `depth_n` (no longer used).
- The `temp_boost` loop in `SessionOfRounds.create_rounds`, which had no effect.

### Important Notes
- `1.7.1` is treated as the previous published release for this changelog pass, even though the repository history only contained `1.7.0` plus unreleased entries.
- Pickle sessions remain supported in the desktop app, but the web app intentionally accepts JSON sessions only.

## [1.7.0] - ...
- Add AI Quick Reference documentation, bug replay script, model tests, and bug reporter

- Created AI Quick Reference documentation in docs/AI_REFERENCE.md for quick lookup of data model attributes, function locations, and common task recipes.

- Added a bug replay script in scripts/replay_bug.py to facilitate the reproduction of bug reports by setting up the environment and launching the app.

- Introduced tests for model helpers in tests/test_models_extras.py, covering compute_session_score, reorder_rounds, GameOfFour, and TeamOfTwo.

- Implemented a bug reporter in ui/functions/bug_reporter.py to collect and package bug reports, including logs, preferences, and session data.
## [1.6.0] - 2026-05-14
### Added
- **Load Existing Session** button (📂) in the Session Generation tab. Opens a file dialog starting in `sessions/`, lets the user pick any `.pkl` snapshot (original or versioned), and opens the same Games Editor / Session Games / Plots tabs that appear after generating a session.
- **Versioned pickle snapshots**: each time Apply Changes is clicked in the Games Editor, a new numbered snapshot is saved alongside the original (e.g. `session_of_rounds_DD_MM_YYYY_v1.pkl`, `_v2.pkl`, …). The original file is never overwritten.
- **Score chip restore**: every entry in the Games Editor score history strip (except the current one) is now a clickable button. Clicking a chip loads the corresponding versioned snapshot and rebuilds the editor at that state, truncating future entries.
- `_restore_session_version(pkl_path)` method on `GamesEditorTabMixin` — loads a pkl, stamps missing objective metadata, preserves truncated score history across the editor rebuild.
- `_load_existing_session()` method on `SessionGenerationTabMixin` — handles the full load flow: file dialog, deserialization, metadata stamping, PNG/plots regeneration, and tab display.

### Changed
- **Active session folder tracking**: `_active_session_folder` attribute (initialised to `None` in `__init__`) is now set explicitly after each successful save, replacing the fragile `max(folders_with_plots, key=os.path.getmtime)` scan in both the Games Editor apply-changes block and the session-generation fallback path.
- `core/pickle_helper.load_session()`: replaced `import main` (script-context legacy) with `import core.main as _main` so the function works correctly inside the UI runtime.
- Score history entries are now `(score: float, pkl_path: str | None)` tuples instead of bare floats. `_render_score_history` handles both formats for backward compatibility.
- Current score chip is visually distinguished (SUNKEN relief, 3 px border, ► prefix) to make the active state clear at a glance.
- swapped save all and confirm choices buttons on app quit
- **Extra parameters live-read**: `run_session` (and any future generation triggers) now reads `extra_parameters_temp.json` fresh at each call via `load_extra_preferences_temp()`, so edits made to that file mid-session are picked up on the next generation without restarting the app.
- **Extra parameters archive on close**: on app exit, if `extra_parameters_temp.json` differs from `extra_parameters.json`, a styled save dialog appears offering to archive the temp file as `extra_parameters_temp_DD_MM_YYYY.json` in `ui/user_preferences/` for later reuse.
## [1.5.0]
### Changed
#### new sorter in level games
In games by level, there is now a helper function `_level_sorter` that sorts players by rounded level first and unhappiness second, with optional Gaussian noise to add variety across rounds. This helps players near a level boundary sometimes move into a different group.
Example:
Example players: A (lvl 3.9, happiness 10), B (lvl 3.4, happiness 9).
If the noise gives B a level of 3.6, then both players round to 4, so the keys become:
`_level_sorter(A) = (4, -10)`
`_level_sorter(B) = (4, -9)`

So B is placed ahead of A in that case. If B instead stays below 3.5, then A sorts ahead because its rounded level is higher.

#### User preferences
The application now remembers user-configured parameters across sessions using a small set of JSON files stored under `ui/user_preferences/`. On launch, saved values are restored into all UI controls automatically, with no user action required.

Parameters are split into two categories. **Auto-saved** parameters (number of rounds, games per round, level gap tolerance, lambda weight, percentile, spectrum toggle, and per-round type/gender preferences) are written to disk silently on every change via tkinter variable traces. **Opt-in** parameters (selected players, female level shift, and preferred pairs) are only persisted if the user explicitly chooses to save them at close time. When the app is closed and any of these opt-in parameters were modified during the session, a styled dialog appears listing each changed parameter individually with a Save / Discard toggle (defaulting to Discard), so the user can decide per-parameter.

A separate file (`extra_parameters.json`) holds generation algorithm knobs that are not exposed in the UI (seed range, iteration count, teammate-repeat penalty, never-met bonus). These are read once at startup and can be tuned by editing the file directly. See `docs/PREFERENCES_PERSISTENCE.md` for the full parameter reference and instructions for adding new parameters.

### Bug fixes
- Fixed round type/gender preferences resetting to defaults when clicking `+` or `−` on the number of rounds. The controls now preserve current selections for existing rounds and, for newly added rounds, fall back to the last values stored in the runtime temp file instead of hardcoded defaults.

## [1.4.0] - 2026-05-08
### Added
- Added a contact page tab.
- The Games Editor now detects over-benched players live during pending swaps and marks every matching Not Playing button across rounds with a black background, white text, and a middle SAD! label.
This behavior is implemented through a centralized, token-based button text/style system so the middle-line UI text can be changed later without rewriting swap or refresh logic.
- possibility to have 3 and 4 in prefered pair selection window.
### Changed
- Names of tabs scripts
- Changed placement of show level on PNG button. It is now in session games tab and allow dynamic changes
- major change to prefered pair: now it checks for best swap amongst all possible rounds and pairs swapped, instead of greedy searching for each round and each pair. There is a happiness computed (default [...14,12,10,8,8], and cutting starting at the end,depending on amount of games wanted: e.g. 3 games wanted, happiness is [10,8,8])
### Removed
### Bug fixes
- Changed quantile problem (it is now <=33%, >33%-<=66%, >66%)

## [1.3.0] - 2026-05-05
### Added
- Mac OS Intel and ARM executable, Unix executable
### Changed
- separated `player_selection_ui.py` in several .py files. One main called `roundnet_matchmaking_ui`, one for each tab (`games_editor_tab.py`, `plots_tab.py`, `session_games_tab.py`, `session_generation_tab.py`, `setup_wizard.py`),two for functions (`tab_functions.py` and `ui_helpers.py`)
### Removed
All `pyperclip` dependencies.
#### bug fix
- Changed alphabetical ordering, so accented letters come before the next one (Like "Aliénor" would come before "Alissa") in players frame
- Spinbox of player level in player edit dialog used to be caped at 4, it is now caped at 10'000
- removed display bug on session png when level is selected
## [1.2.0] - 2026-04-25
### Added
- Interactive round reordering in the Session Games tab: rounds are displayed as clickable tiles; click two rounds to swap their order, then apply the change.
- `create_session_games_round_images()` in `core/charts.py` generates one PIL Image per round with consistent portrait sizing (2.16:1 aspect ratio) for use as UI tiles.
- Percentile slider ("bottom x% size", range 0–50, default 33) in the generation panel to control which bottom-x% of players are prioritised by the objective function.
- `compute_session_score()` utility in `core/models.py` — computes a scalar session score from `Player` objects and objective metadata without coupling to UI slider state.
- Objective metadata stamped on generated session objects (`_objective_function_name`, `_objective_lambda_weight`, `_objective_percentile`) so the Games Editor score history always reflects actual generation parameters.
- Happiness delta preview in the Games Editor: player buttons are colour-coded green/red to show the happiness impact of each pending swap before it is applied.

### Changed
- Session games PNG now uses a dynamic figure width derived from a 2.16:1 portrait aspect ratio instead of a fixed 7.5-inch width.
- Lambda-weight slider label updates dynamically when the percentile slider value changes.
- `SessionOfRounds.reorder_rounds()` now fully resets and rebuilds all player happiness histories from the new display order, making round reordering idempotent.
- Not-playing (benched) players have their teammate and opponent histories cleared for each round they sit out, preventing stale data from affecting subsequent recalculations.
- Player buttons in the Games Editor use a cleaner two-line format (`Name\n\nLvl X`) with no parentheses.

### Tests
- Disabled `tests/tests_fine_tuning.py` in `tests/run_script_tests.py`.

## [1.1.0] - 2026-04-21
### Added
- Initial repository hygiene baseline for GitHub distribution.
- Root documentation and contribution guidance.
