# Implementation Plan: MUnit Unit-Testing Skill for Harold

**Branch**: `001-munit-support` | **Date**: 2026-12-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-munit-support/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Add MUnit unit-testing support for coding agents as a new agent skill, `../skills/munit-testing`
(Harold monorepo): knowledge content for MUnit's test syntax and assertion kinds, the vendored
MUnit library as assets, and a Python script that copies the library into the user's project and
generates a non-interactive runner wrapper. Tests run through the **unchanged** `maude_run` tool
(`reduce runTests(<content>)` on the wrapper; the driver module — a documented GPLv3 derivative of
MUnit's `io.maude` — parses the munit unit and drives MUnit's hermetic core, returning a readable
report string as the step result). The same project files run on CI with plain Maude, so nothing is
hidden and dev behavior equals CI behavior. harold-mcp bundles the skill alongside `maude-manual`
(`make skills` → wheel/sdist → `harold-mcp setup` installs the set) and grows two reference
integration tests whose MUnit files are Makefile-copied, git-ignored mirrors of the skill's assets.
Full decisions with rationale and rejected alternatives: [research.md](research.md).

## Technical Context

**Language/Version**: Maude 3.5.1 (vendored library files + driver module, interpreted via the pinned `maude==1.6.0` SWIG bindings); Python 3.14 (harold-mcp installer changes; the skill's script is stdlib Python 3)

**Primary Dependencies**: upstream MUnit v2.0 (ariesco/MUnit @ `5fa2fd8`, GPLv3 — vendored); book-to-skill converter (MIT, used offline to draft the knowledge content); existing harold-mcp stack (FastMCP, pydantic, cyclopts) — unchanged

**Storage**: files only — skill tree in the monorepo, bundled copy in `src/harold_mcp/skills/` (git-ignored, shipped via hatchling `artifacts`), runner wrappers generated into the user's project

**Testing**: pytest — new unit tests (installer set behavior) + two integration tests (reference example; recipe verification via the skill's script), per the split in [research.md §8](research.md#8-reference-integration-test)

**Target Platform**: Linux/macOS dev environments running MCP clients (opencode, Zed, Cline) and CI runners with a plain `maude` binary

**Project Type**: MCP server package + agent skill (the feature adds no MCP tool surface)

**Performance Goals**: a reference MUnit suite completes within the existing `HAROLD_INTERPRETER_TIMEOUT_SECS` budget (one interpreter spawn, ~prelude-init cost, as every integration test already pays); skill script runs in <1 s

**Constraints**: no behavior change in `maude_run`/`maude_program_diagnostics`; non-interactive only (no prompts, no stdin, no stdout scraping — spec FR-004); Maude file/dir/process access stays disabled inside worker calls (test text inlined, not read); installer and skill script stdlib-only; upstream `mUnit.maude` kept byte-identical for diffability

**Scale/Scope**: one skill (SKILL.md + references + assets + one script); two harold-mcp code touchpoints (`skill_install.py`, `Makefile`) plus tests; no worker/server/tool changes

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | How the design complies |
| --- | --- | --- |
| I. Knowledge-base-first | PASS | Knowledge base, `.agents/summary/`, and relevant PDD cycles (`no_new_module_quirk`, `maude_eval_search_path`, `port-maude_eval.py`) consulted during specify/clarify/plan; knowledge-base refresh is part of the housekeeping list. |
| II. Server never imports Maude | PASS | No changes to `server/`, `maude/`, `heuristic/`, or `diagnostics/`; the driver module is Maude-level data shipped in the skill. |
| III. Hermetic calls | PASS | No persistent interpreter state; the wrapper is ordinary user-project files loaded per call, like any other input. |
| IV. Safety by default | PASS | Tool read-only profiles and annotations untouched; Maude IO stays disabled in the child (the driver needs no file access). The skill's script is agent-side tooling, not an MCP tool — it writes only the MUnit assets and wrapper it is explicitly asked to create. |
| V. Layered seams, generated artifacts | PASS | Seams untouched. The bundled skill tree stays generated-by-`make skills` and git-ignored; the vendored MUnit files are third-party content with sidecars (not hand-maintained generated code); verbatim upstream copies are kept byte-identical. |
| VI. Failures are bounded, attributed data | PASS | Test failures are data inside the report string; whole-call failures (parse error, timeout) map to the existing vocabulary. No new error categories. |
| VII. Verified quality gates | PASS | New unit + integration tests; `make check`/`make test`/`make release` must pass; docs and knowledge base refreshed at the end. |
| Tech constraints | PASS | Python 3.14 stdlib-only script and installer; uv/Makefile workflow; hatchling artifacts pattern reused. |

**Gate verdict**: PASS — no violations, no complexity tracking entries required.

## Project Structure

### Documentation (this feature)

```text
specs/001-munit-support/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
# Harold monorepo (../) — the skill
skills/
├── README.md                        # + entry for munit-testing (origin, contents, usage)
├── Makefile                         # `make validate` already covers every */SKILL.md
└── munit-testing/
    ├── SKILL.md                     # frontmatter + recipe + troubleshooting (contracts/skill.md)
    ├── references/
    │   ├── assertions.md            # the twelve assertion kinds, semantics + examples
    │   ├── running-tests.md         # wrapper/CI file formats, maude_run call shape
    │   └── examples.md              # worked suites from upstream MUnit examples + maudec tests
    ├── assets/
    │   ├── mUnit.maude              # verbatim upstream snapshot (GPLv3, byte-identical)
    │   ├── munit-driver.maude       # non-interactive driver (GPLv3 derivative of io.maude)
    │   ├── NOTICE.md                # per-file provenance table (verbatim | derivative)
    │   ├── LICENSE-mUnit.maude      # sidecar: upstream provenance
    │   ├── LICENSE-munit-driver.maude # sidecar: derivative statement + modifications
    │   └── GPLv3.txt                # full upstream license text
    └── scripts/
        └── munit_setup.py           # stdlib Python 3: copy assets, generate wrapper + CI entry

# harold-mcp — bundling, installation, reference tests
Makefile                              # skills: copy every skill dir from ../skills/; munit-fixtures: copy MUnit
                                      # assets into tests/integration/fixtures/munit_project/munit/ (git-ignored);
                                      # test/test-integration depend on munit-fixtures
.gitignore                            # + tests/integration/fixtures/munit_project/munit/
src/harold_mcp/
├── skill_install.py                  # discover and install every bundled skill dynamically
└── skills/                           # git-ignored, make skills output (maude-manual + munit-testing)
tests/
├── unit/test_skill_install.py        # discovery + per-skill install/refresh + absent-tree error
└── integration/
    ├── fixtures/
    │   └── munit_project/            # reference fixture project: committed module under
    │       ├── munit/                #   test + runner wrapper (inlined content) + CI
    │       │                         #   entry; munit/ = git-ignored Makefile copies of
    │       │                         #   the skill assets (script-mirroring layout)
    ├── test_maude_munit_integration.py        # reference example through maude_run
    └── test_maude_munit_recipe_integration.py # recipe verification via the skill script
README.md                             # setup command: installs the set of bundled skills
CHANGELOG.md / pyproject.toml         # housekeeping (entry + minor version bump)
```

**Structure Decision**: The feature deliberately lives outside harold-mcp's package source: the
skill is monorepo content bundled like `maude-manual`; harold-mcp's only code change is the
installer set generalization. The reference tests mirror the skill's assets through a git-ignored
Makefile copy rather than committed duplicates (maintainer decision, clarify session Q1).
