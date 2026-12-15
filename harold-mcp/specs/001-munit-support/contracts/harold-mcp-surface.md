# Contract: harold-mcp surface changes

**Feature**: `specs/001-munit-support/spec.md` | **Related**: [skill.md](skill.md)

The complete set of harold-mcp-facing interfaces this feature touches. Everything else in
harold-mcp is untouched (spec FR-006).

## 1. `skill_install.py` — dynamic discovery of the bundled skills

```python
def bundled_skills() -> tuple[str, ...]: ...          # discovered subdirectories of the packaged skills tree
def skill_source(skill_name: str) -> Path: ...        # packaged source dir for one skill
def install_skill(destination_base: Path, skill_name: str, *, source: Path | None = None) -> Path: ...
```

- **Contract change**: from one hard-coded skill (`SKILL_NAME = "maude-manual"`) to **dynamic
  discovery**: the bundled set is whatever the packaged `harold_mcp/skills/` tree contains
  (directories only) — no skill name is hard-coded anywhere in harold-mcp source, keeping FR-006's
  "no library-specific code" literal (reviewer decision at the checklist first pass).
- **Per-skill semantics unchanged**: full-refresh install (existing directory removed first),
  siblings untouched, destination `<base>/<skill_name>`.
- **Absent or empty packaged tree**: `FileNotFoundError` naming `make skills` — the setup command
  must never succeed as a silent zero-skill install (spec Edge Cases).
- **Constraint**: stays stdlib-only (constitution V/VII).

## 2. `setup` CLI command

- **Behavior**: installs every bundled skill; reports each installed path.
- **Help text**: "install the bundled agent skills (maude-manual, munit-testing)".
- **No flag/argument changes** (`--directory`, `-g/--global` keep their meaning).

## 3. `Makefile`

| Target | Change |
| --- | --- |
| `skills` | copies **every skill directory** under `../skills/` (directories only, not the README/Makefile) into `src/harold_mcp/skills/` — a new monorepo skill ships with zero Makefile changes (same git-ignored, hatchling-`artifacts`-shipped pattern) |
| `munit-fixtures` (new) | copies `../skills/munit-testing/assets/*.maude` into `tests/integration/fixtures/munit_project/munit/` (git-ignored; mirrors the script's `<project>/munit/` layout so the committed wrapper's sibling-relative loads match a real user project); **skips with a notice** when the monorepo skill is absent (plain checkout) |
| `test`, `test-integration` | depend on `munit-fixtures` |

## 4. Packaging

- `pyproject.toml` hatchling `artifacts` already covers `src/harold_mcp/skills` — no change
  needed beyond the second directory arriving via `make skills`.

## 5. Reference integration tests

| Test | What it proves | Skip condition |
| --- | --- | --- |
| `test_maude_munit_integration.py` | the committed reference example (module + wrapper with inlined test content) runs through `maude_run`; the reduce result reports the expected executed/passed/failed counts and per-assertion text (spec FR-005, SC-001) | `tests/integration/fixtures/munit_project/munit/` missing (plain checkout) — skip reason names `make munit-fixtures` |
| `test_maude_munit_recipe_integration.py` | the skill's `munit_setup.py` generates a working wrapper + CI entry from a fresh module + test file in a temp project, and the generated wrapper runs through `maude_run` with the expected outcomes (spec US1, the recipe an agent follows) | `../skills/munit-testing/scripts/munit_setup.py` missing — skip reason names the monorepo checkout |

Both use the `FIXTURES_DIR`-style absolute paths of the existing integration tests; assertions
target report content, not counts alone.

## 6. Attribution distribution (repository level)

- The vendored files and their sidecars live inside the skill tree; the wheel/sdist carry them
  through the bundled skill copy (FR-007). harold-mcp's repository adds no `THIRD-PARTY-NOTICES`
  file of its own: the skill's `assets/` notices travel with every distribution path (monorepo →
  wheel → installed tree → user project).

## 7. Documentation surfaces (housekeeping, post-implementation)

- `README.md`: the `setup` command description (installs both bundled skills); the skill mention.
- `CHANGELOG.md` entry + minor version bump in `pyproject.toml`.
- Knowledge base refresh (`.agents/summary/`) after the change lands; `docs/modules.md` only if
  `skill_install`'s documented API changes shape.
