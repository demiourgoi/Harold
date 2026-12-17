# Quickstart: validating the MUnit skill end to end

**Feature**: `specs/001-munit-support/spec.md` | **Date**: 2026-12-15

Runnable validation scenarios that prove the feature works. Prerequisites: the Harold monorepo
checkout (so `../skills/munit-testing` exists), uv, and a Maude 3.5.1-capable environment (the
pinned `maude` bindings provide it). Use `UV_CACHE_DIR=/tmp/uv-cache` in sandboxed shells.

## 1. The skill itself is well-formed

```sh
cd ../skills && make validate
```

Expected: the skills-ref validator passes for `munit-testing/SKILL.md` (frontmatter per the Agent
Skills specification — [contracts/skill.md](contracts/skill.md)).

## 2. Bundling and installation deliver both skills

```sh
cd ../harold-mcp
make skills                                       # copies maude-manual + munit-testing into src/harold_mcp/skills/
UV_CACHE_DIR=/tmp/uv-cache uv run harold-mcp setup --directory /tmp/skills-check
ls /tmp/skills-check
```

Expected: both `maude-manual/` and `munit-testing/` present; `munit-testing/assets/` contains
`mUnit.maude`, `munit-driver.maude`, the `NOTICE.md` provenance table, the sidecar license files,
and the full GPLv3 text ([data-model.md §9-10](data-model.md)).

## 3. The reference example runs through `maude_run` (the capability proof)

```sh
make munit-fixtures                                # copies the skill's MUnit assets into tests/integration/fixtures/munit_project/munit/
UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest tests/integration/test_maude_munit_integration.py -v
```

Expected: the test loads the committed wrapper fixture (module under test + inlined test content
with passing and failing assertions), runs `reduce runTests(...)`, and asserts the report's
executed/passed/failed counts and the per-assertion messages (report format:
[contracts/driver-module.md §4](contracts/driver-module.md)). This fixture is the canonical
worked example.

## 4. The recipe an agent follows actually works (end-to-end generation)

```sh
UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest tests/integration/test_maude_munit_recipe_integration.py -v
```

Expected: the test invokes the skill's `scripts/munit_setup.py` on a temporary project (module +
test file), then runs the **generated** wrapper through `maude_run` with the same outcome
assertions — proving copy → wrapper generation → run works without any hand-written glue
([contracts/munit-setup-script.md](contracts/munit-setup-script.md)).

## 5. CI parity by hand (the honesty property)

Using the temp project from scenario 4 (or the reference fixture):

```sh
maude ci-run-foo-tests.maude
```

Expected: plain Maude (no Harold) prints the same report the agent read through `maude_run` —
identical files, identical outcomes (spec SC-002). No prompt loop, no stdin interaction.

## 6. The broken-input contract

Repeat scenario 4 with (a) garbage instead of a `munit` unit, (b) a `munit` header naming a module
the project never defines, (c) an assertion using an operator absent from the module under test.

Expected: (a) an error report naming the parse problem, (b) a report naming the missing module,
(c) a failed test case with a no-parse message — all reported data; the suite's other assertions
still run; no tool errors (spec FR-010, [contracts/driver-module.md §1](contracts/driver-module.md)).

## 7. The full quality gates

```sh
UV_CACHE_DIR=/tmp/uv-cache make check && UV_CACHE_DIR=/tmp/uv-cache make test
```

Expected: lockfile sync, ruff, mypy, basedpyright, deptry green; the full sequential suite green
including both new integration tests and the extended installer unit tests; no behavior change in
any pre-existing test (spec SC-003).

## 8. Skill content sanity (manual)

Load the skill in a coding agent (or read `SKILL.md` + `references/`): an agent following only
the skill must be able to write a correct test file, generate the runner, issue the `maude_run`
call, read the report, and wire CI — without consulting upstream docs (spec US3, SC-001).
