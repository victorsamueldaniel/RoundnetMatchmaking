# Safe Edit Rules

This file centralizes compatibility-sensitive invariants and anti-pattern warnings.

## Cross-module invariants
1. UI-to-core loading boundary
<<<<<<< HEAD
   - Legacy archived UI code should use `archive/exe_legacy/ui/functions/ui_helpers.py` `load_module()` for lazy core loading.
   - Mainline webapp code should call normal `core/` APIs through `webapp/server/`.
=======
   - UI code should use `ui/functions/ui_helpers.py` `load_module()` for core module loading.
>>>>>>> 1410d616634866e485c473603579c3bd20d9eb88
2. Session persistence contract
   - Pickled session classes in `core/models.py` must remain backward compatible.
3. Preference lifecycle contract
   - Preference load/apply/trace/save flow in `ui/functions/preferences_manager.py` must remain coherent.
4. Session diagram source of truth
   - Update `docs/diagrams/session_creation/session_diagram_registry.json` and regenerate artifacts; do not hand-edit generated diagram markdown.

## High-risk zones (do not change without targeted validation)
- `core/models.py` class attributes used in persisted `.pkl` files.
- `core/pickle_helper.py` serialization/deserialization behavior.
<<<<<<< HEAD
- `_on_app_close` and unsaved-preference confirmation flow in archived UI orchestration.
- Setup/config parsing assumptions tied to `xlsx/xlsx_config.json` and archived setup code.
=======
- `_on_app_close` and unsaved-preference confirmation flow in UI main orchestration.
- Setup/config parsing assumptions tied to `xlsx/xlsx_config.json`.
>>>>>>> 1410d616634866e485c473603579c3bd20d9eb88

## Anti-patterns
- Renaming/removing persisted model attributes without migration.
- Renaming preference keys without migration handling in read path.
<<<<<<< HEAD
- Direct legacy UI imports of `core` modules where the archived `load_module()` boundary is required.
=======
- Direct UI import of `core` modules where `load_module()` is required.
>>>>>>> 1410d616634866e485c473603579c3bd20d9eb88
- Manual edits to generated diagram outputs.

## Required checks after risky edits
- Run script tests and pytest suites.
- Perform manual save/reload verification for session pickles.
- Verify startup/close workflows and preference persistence behavior.
