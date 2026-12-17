---
description: "Task list template for feature implementation"
---

# Tasks: MUnit Unit-Testing Skill for Harold

**Input**: Design documents from `/specs/001-munit-support/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Test tasks are included — the spec explicitly requires them (FR-005, US5, constitution VII: quality gates). US5's reference integration tests are a deliverable of the feature, not TDD scaffolding; the installer unit tests follow write-first (fail, then implement).

**Organization**: Tasks are grouped by user story (spec.md US1..US6, priority order) so each story is an independently testable increment.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1..US6)
- Include exact file paths in descriptions
- `../skills/` paths refer to the Harold monorepo directory next to harold-mcp; all other relative paths are inside harold-mcp

## Path Conventions

```text
../skills/munit-testing/     # the agent skill (monorepo; harold-mcp bundles it via make skills)
src/harold_mcp/              # harold-mcp package source (only skill_install.py + main.py change)
tests/unit/, tests/integration/   # harold-mcp test splits (distinct basenames, per AGENTS.md)
Makefile, .gitignore, README.md, CHANGELOG.md, pyproject.toml   # repo-level files
```

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Skill skeleton that every later task writes into

- [X] T001 Create the `munit-testing` skill skeleton: `../skills/munit-testing/SKILL.md` with the Agent-Specs frontmatter from contracts/skill.md (name, description, metadata incl. source and converter note), plus the empty `references/`, `assets/`, `scripts/` directories (data-model.md §8 layout)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The vendored MUnit engine and the non-interactive driver — every user story depends on these

**CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Vendor the upstream snapshot into `../skills/munit-testing/assets/`: copy `mUnit.maude` byte-identical from ariesco/MUnit @ `5fa2fd8` (local clone `/home/juanrh/git/demiourgoi/MUnit`) and the full GPLv3 text as `assets/GPLv3.txt`; verify the copy against the pinned commit (data-model.md §Vendored MUnit Snapshot: upstream URL, author Adrián Riesco, version 2.0, commit `5fa2fd8`, license GPLv3, verbatim status — never hand-edit the vendored file)
- [X] T003 Implement the non-interactive driver `../skills/munit-testing/assets/munit-driver.maude` per contracts/driver-module.md §1: `runTests : String -> String`; re-declare the `MUNIT-SIGNATURE` / `BUBBLES` / `MUNIT-GRAMMAR` pieces from upstream `io.maude`; `metaParse(MUNIT-GRAMMAR, tokenize(input), '@MUnitModule@)` → `procMUnit` → color-marker-filtered report (data-model.md §Driver Module guarantees; §Test Report: counts with `executed = passed + failed`, per-assertion blocks, `'\r '\g '\! '\o` quids filtered); noParse input → error report naming the parse problem; unloaded-module header → report naming that module; no top-level commands, no `loop`, no external objects (GPLv3 derivative — its sidecar is written in T019). Smoke-test in a Maude 3.5.1 session: load it plus `assets/mUnit.maude` and evaluate `runTests` on an inlined `munit` unit (depends on T002)

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 — Run a MUnit test suite through Harold (Priority: P1) MVP

**Goal**: An agent writes a test file, sets up the project via the skill's script, and reads the pass/fail report from `maude_run` (spec US1)

**Independent Test**: Module + test file modeled on the upstream `add_even` example → run the script → call `maude_run` on the generated wrapper → the reported executed/passed/failed counts and per-assertion messages match the suite's expected outcomes

### Implementation for User Story 1

- [X] T004 [P] [US1] Implement the skill's setup script `../skills/munit-testing/scripts/munit_setup.py` per contracts/munit-setup-script.md: stdlib-only Python 3; args `--project/--test/--module/--force`; copy **every file in `assets/`** into `<project>/munit/` (full refresh; sidecars travel — data-model.md §Vendored MUnit Snapshot); generate `run-<test-stem>.maude` per contracts/driver-module.md §2 (sibling-relative `load`s, constants module `<TEST-STEM>-RUN`, test text escaped per research.md §3 — `\` `"` LF/CRLF tab — and **no trailing top-level commands**, data-model.md §Runner Wrapper) and `ci-run-<test-stem>.maude` per §3 (data-model.md §CI Entry: `load` + `select` + `reduce`, no interactive constructs); print the exact `maude_run` call and plain-maude invocation; idempotent re-runs; the exit-code error contract per contracts/munit-setup-script.md §Errors
- [X] T005 [P] [US1] Write the run recipe in `../skills/munit-testing/SKILL.md`: the setup step, the authoring pointer to `references/assertions.md`, the running step with the exact `maude_run` call shape (contracts/driver-module.md §5) and how to read the report (§4) — behavioral contract items 1-3 of contracts/skill.md
- [X] T006 [P] [US1] Write `../skills/munit-testing/references/assertions.md`: all twelve assertion kinds with upstream semantics and minimal examples, paraphrased per research.md §6 (cite data-model.md §Assertion: twelve kinds, failures are reported data; §MUnit Test File: exactly one `munit <module> is <assertions> endu` unit, header names a loaded module)
- [X] T007 [US1] Verify US1 end-to-end (spec US1 independent test; procedure per specs/001-munit-support/quickstart.md §4): scratch project with a mixed passing/failing suite, run `munit_setup.py`, call `maude_run` on the generated wrapper, confirm the report's counts and per-assertion messages with color markers removed (data-model.md §Test Report); fix any gaps found in T003/T004 outputs

**Checkpoint**: User Story 1 fully functional and testable independently — this is the MVP

---

## Phase 4: User Story 2 — The project runs the same tests on CI (Priority: P1)

**Goal**: The skill-set-up project runs its tests with plain `maude` on CI and reports identical outcomes (spec US2)

**Independent Test**: Run the US1 scratch project once through `maude_run` and once with `maude ci-run-<stem>.maude`; the outcomes match; the project contains everything the tests need

### Implementation for User Story 2

- [X] T008 [US2] Write the CI recipe in `../skills/munit-testing/SKILL.md` and `../skills/munit-testing/references/running-tests.md`: the CI step (behavioral contract item 4 of contracts/skill.md), the wrapper and CI-entry file formats (contracts/driver-module.md §2-3), the parity guarantee, and the commit-your-wrapper guidance (data-model.md §Runner Wrapper lifecycle: generated files are project content)
- [X] T009 [US2] Verify CI parity (spec US2 independent test; procedure per specs/001-munit-support/quickstart.md §5): run `maude ci-run-<stem>.maude` with plain Maude on the US1 scratch project; confirm the identical report and that nothing reads stdin; fix gaps found

**Checkpoint**: User Stories 1 and 2 both work independently

---

## Phase 5: User Story 3 — The skill gives correct, usable MUnit knowledge (Priority: P2)

**Goal**: An agent that has never seen Maude testing can, from the skill alone, write and run a correct suite (spec US3)

**Independent Test**: Knowledge-only agent produces a valid test file and runner setup without consulting upstream docs; the suite runs and reports correctly

### Implementation for User Story 3

- [X] T010 [P] [US3] Run the book-to-skill converter (research.md §6) on a source folder with the upstream MUnit README and examples (optionally the WRLA 2018 paper), then curate the output into `../skills/munit-testing/references/`: enrich `assertions.md`, create `examples.md` with worked suites from the upstream MUnit examples and maudec's `tests/*-test.maude` patterns; paraphrase upstream documentation — no wholesale prose copying; cite the WRLA paper, do not reproduce it (research.md §6 licensing note)
- [X] T011 [P] [US3] Add the when-to-write-tests guidance and the boundaries section to `../skills/munit-testing/SKILL.md` (contracts/skill.md §6: Harold's tools are bounded development-time tools; plain-Maude CI runs are the production path; raw test files are run, not diagnosed), and add the monorepo entry `../skills/README.md` documenting origin, converter and date, contents, and usage (FR-008, the maude-manual entry pattern)
- [X] T012 [US3] Validate the skill: run `make validate` in `../skills/` (skills-ref / Agent-Specs frontmatter on `../skills/munit-testing/SKILL.md`) and perform the US3 independent test (knowledge-only agent writes a correct suite)

**Checkpoint**: The skill is a self-sufficient knowledge base

---

## Phase 6: User Story 4 — Broken test inputs fail clearly (Priority: P2)

**Goal**: Every broken-input class produces a clear, attributable, data-shaped outcome (spec US4, FR-010)

**Independent Test**: Garbage test text, a never-loaded module header, and an unknown-operator assertion each produce distinct, correctly-attributed outcomes; missing copies are repairable via the script

### Implementation for User Story 4

- [X] T013 [US4] Verify and fix the broken-input contract end-to-end (spec FR-010, procedure per specs/001-munit-support/quickstart.md §6): (a) garbage test text → driver error report naming the parse problem, step stays `ok`; (b) `munit` header naming an unloaded module → report naming that module; (c) assertion with an operator absent from the module under test → failed test case with a no-parse message while the suite continues (data-model.md §Assertion, §MUnit Test File); (d) divergent unbounded search assertion → the existing whole-call timeout failure, never a hang (SC-006); (e) script error paths per contracts/munit-setup-script.md §Errors (missing/unreadable test file, read-only project dir with nothing partially copied, non-UTF-8 rejection without lossy reading, `--force` flow). Fix gaps in `../skills/munit-testing/assets/munit-driver.maude` and `../skills/munit-testing/scripts/munit_setup.py`
- [X] T014 [US4] Write the troubleshooting section in `../skills/munit-testing/SKILL.md`: the five failure shapes and their repairs (behavioral contract item 5 of contracts/skill.md), including re-running the setup step for missing copies

**Checkpoint**: All failure modes are clear, documented, and data-shaped

---

## Phase 7: User Story 5 — `maude_run`'s MUnit capability stays verified and exemplified (Priority: P2)

**Goal**: harold-mcp's suite carries two reference integration tests that guard the capability and double as the worked example (spec US5, FR-005)

**Independent Test**: `make test` runs the MUnit integration tests green using the skill's own asset files; plain checkouts skip cleanly with explanatory reasons

### Implementation for User Story 5

- [X] T015 [P] [US5] Add the `munit-fixtures` Makefile target and `.gitignore` entry (contracts/harold-mcp-surface.md §3): copy `../skills/munit-testing/assets/*.maude` into `tests/integration/fixtures/munit_project/munit/` (git-ignored, single source of truth; mirrors the script's `<project>/munit/` layout so the committed wrapper uses the same sibling-relative `munit/mUnit.maude` loads as a real user project); skip with a notice when the monorepo skill is absent; make `test` and `test-integration` depend on it. Files: `Makefile`, `.gitignore`
- [X] T016 [P] [US5] Create the committed reference fixtures `tests/integration/fixtures/munit_project/`: a realistic module under test with passing and failing assertions plus one search assertion, the runner wrapper with inlined escaped test content, and the CI entry — original harold content (data-model.md §Reference test fixtures; formats per contracts/driver-module.md §2-3)
- [X] T017 [P] [US5] Write `tests/integration/test_maude_munit_integration.py`: run the committed wrapper through `maude_run` using the `FIXTURES_DIR` absolute-path pattern of `tests/integration/test_maude_run_integration.py`; assert executed/passed/failed counts and per-assertion text (contracts/harold-mcp-surface.md §5, data-model.md §Test Report); `pytest.skip` with a reason naming `make munit-fixtures` when the copied assets are absent
- [X] T018 [P] [US5] Write `tests/integration/test_maude_munit_recipe_integration.py`: run `../skills/munit-testing/scripts/munit_setup.py` on a temporary project (module + test file), then run the **generated** wrapper through `maude_run` and assert the same outcomes (contracts/harold-mcp-surface.md §5); skip with a reason naming the monorepo checkout when the script is absent

**Checkpoint**: The capability is regression-guarded and exemplified in harold-mcp's own suite

---

## Phase 8: User Story 6 — Redistribute with visible MUnit provenance (Priority: P3)

**Goal**: Provenance travels with every copy and harold-mcp bundles and installs the skill (spec US6, FR-007, FR-009)

**Independent Test**: Inspect the skill directory, the built wheel, and a fresh `harold-mcp setup` tree: provenance, license text, and per-file status are verifiable from the files alone (quickstart §2)

### Implementation for User Story 6

- [X] T019 [P] [US6] Write the attribution artifacts in `../skills/munit-testing/assets/`: `NOTICE.md` (per-file provenance table: repo path | upstream source | status verbatim/derivative), `LICENSE-mUnit.maude` (verbatim provenance sidecar: upstream project, author, version 2.0, commit `5fa2fd8`, GPLv3, pointer to `GPLv3.txt` — data-model.md §Vendored MUnit Snapshot), and `LICENSE-munit-driver.maude` (GPLv3 derivative statement listing what was reused from `io.maude` and the modifications, per contracts/driver-module.md §1 License status and research.md §9)
- [X] T020 [P] [US6] Extend `tests/unit/test_skill_install.py` for dynamic discovery (written first; fails against the current single-skill installer): discovered subdirectories of the packaged skills tree, per-skill install/refresh, absent-or-empty-tree error, skip-when-absent preserved (contracts/harold-mcp-surface.md §1, data-model.md §Installed skill set)
- [X] T021 [P] [US6] Update the `skills` target in `Makefile` to copy **every skill directory** under `../skills/` (directories only, not the README/Makefile) into `src/harold_mcp/skills/` per contracts/harold-mcp-surface.md §3 (after T015's Makefile edit — sequential, same file)
- [X] T022 [P] [US6] Update the setup command and user docs: `src/harold_mcp/main.py` setup help ("install the bundled agent skills"), `README.md` setup section (installs the set: maude-manual and munit-testing)
- [X] T023 [US6] Rewrite `src/harold_mcp/skill_install.py` for dynamic discovery per contracts/harold-mcp-surface.md §1: `bundled_skills()` scanning the packaged `harold_mcp/skills/` tree (directories only — no skill name hard-coded in harold-mcp source, keeping FR-006 literal), per-skill full-refresh `install_skill`, absent-or-empty tree → `FileNotFoundError` naming `make skills` (data-model.md §Installed skill set: never a silent zero-skill success); stdlib-only; update the module docstring; make T020's tests pass
- [X] T024 [US6] Verify the distribution path per specs/001-munit-support/quickstart.md §2: `make skills` copies both skills, `harold-mcp setup --directory <tmp>` installs both with assets and attribution sidecars, and the built wheel/sdist carries `munit-testing` (assets included)

**Checkpoint**: Provenance travels; harold-mcp bundles and installs the skill set dynamically

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Gates, end-to-end validation, and the project's standing housekeeping

- [X] T025 Run the full quality gates: `UV_CACHE_DIR=/tmp/uv-cache make check && UV_CACHE_DIR=/tmp/uv-cache make test` (AGENTS.md sandbox note); fix every finding — ruff lint/format (auto-fixable issues fail CI), mypy strict, basedpyright, deptry, and the full sequential suite including the new tests
- [X] T026 Execute the whole quickstart `specs/001-munit-support/quickstart.md` (§1-§8) end-to-end and confirm every scenario's expected outcome
- [X] T027 Housekeeping per AGENTS.md recommendations: `CHANGELOG.md` entry, `README.md` review (setup description, tool list unchanged), minor version bump in `pyproject.toml`, and suggest to the user: knowledge-base refresh (codebase-summary skill), `docs/modules.md` check for `skill_install`'s changed docstring, and a commit of the feature directory

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: T003 depends on T002 (needs the vendored core to load); **BLOCKS all user stories**
- **User Stories**: US1 depends on Phase 2. After US1 completes, **US2, US3, US4, US5 can proceed in parallel** (they touch different files; see file-conflict notes below). US6 follows (its distribution verification needs the finished skill); US6's Makefile tasks are sequential with US5's Makefile task (same file)
- **Polish (Phase 9)**: Depends on all user stories being complete

### User Story Dependencies

- **US1 (P1)**: after Phase 2 — no story dependencies (the driver and script it builds are the run mechanism)
- **US2 (P1)**: after US1 (uses the script-generated wrapper and the US1 scratch project for parity verification)
- **US3 (P2)**: after US1 (enriches SKILL.md and references/ that US1 created)
- **US4 (P2)**: after US1 (verifies the driver's and script's error paths built there)
- **US5 (P2)**: after US1 (its recipe test runs the script; its fixtures load the driver) — independent of US2/US3/US4
- **US6 (P3)**: after US5 (Makefile sequencing) and US3 (distribution ships finished content)

### Within Each User Story

- US6: T020 (tests) written and failing **before** T023 (implementation) makes them pass
- Implementation tasks before their verification task (T007, T009, T013, T024)
- Same-file tasks are never parallel: SKILL.md tasks are sequenced by phase (T005 → T008 → T011 → T014); Makefile tasks are sequenced (T015 → T021)

### Parallel Opportunities

- Phase 3 (US1): T004, T005, T006 (script, SKILL.md, assertions.md — different files)
- Phase 7 (US5): T015 + T016, then T017 + T018 (different files)
- Phase 8 (US6): T019, T020, T021, T022 (assets sidecars, unit tests, Makefile, main.py+README — different files)
- Across stories after US1: US2, US3, US4, US5 in parallel if staffed (mind the SKILL.md sequencing above)

---

## Parallel Example: User Story 1

```bash
# Launch after Phase 2, together (different files):
Task: "Implement the skill's setup script ../skills/munit-testing/scripts/munit_setup.py"
Task: "Write the run recipe in ../skills/munit-testing/SKILL.md"
Task: "Write ../skills/munit-testing/references/assertions.md"

# Then verify sequentially:
Task: "Verify US1 end-to-end (quickstart §4)"
```

## Parallel Example: User Story 5

```bash
# Together (different files):
Task: "Add the munit-fixtures Makefile target and .gitignore entry"
Task: "Create the committed reference fixtures tests/integration/fixtures/munit_project/"

# Then together (different files):
Task: "Write tests/integration/test_maude_munit_integration.py"
Task: "Write tests/integration/test_maude_munit_recipe_integration.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup) and Phase 2 (Foundational) — the engine and driver
2. Complete Phase 3 (US1) — **STOP and VALIDATE**: the quickstart §4 run works end-to-end through `maude_run`
3. This is the MVP: an agent can run MUnit tests through Harold

### Incremental Delivery

1. Setup + Foundational → engine ready
2. US1 → MVP (agent runs tests through Harold)
3. US2 → CI parity holds (the honesty property)
4. US3 → the skill is a self-sufficient knowledge base
5. US4 → failures are clear, documented data
6. US5 → harold-mcp guards the capability with reference tests
7. US6 → provenance travels; harold-mcp bundles and installs the skill
8. Polish → gates green, quickstart end-to-end, housekeeping proposed

### Parallel Team Strategy

1. Complete Setup + Foundational together
2. One developer finishes US1 (the critical path)
3. Then parallelize: US2+US4 (one line), US3 (content), US5 (tests); US6 after
4. Polish together

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] labels map tasks to spec.md user stories for traceability
- Verify each story at its checkpoint before moving on
- Per this repo's AGENTS.md: agents MUST NOT run `git add` or create commits — suggest commits to the user after each task or logical group
- All harold-mcp test commands go through the Makefile/`uv` with `UV_CACHE_DIR=/tmp/uv-cache` in sandboxes; `make test` is the authoritative full run
- After significant changes, propose the standing housekeeping (knowledge-base refresh, CHANGELOG, README review, version bump) — captured as T027
