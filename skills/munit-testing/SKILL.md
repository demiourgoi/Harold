---
name: munit-testing
description: "Unit testing for Maude with MUnit: the `munit <module> is <assertions> endu` test-file syntax, the twelve assertion kinds, and the recipe to run test files non-interactively through Harold's `maude_run` (or plain `maude` on CI) using copied library files and a generated runner wrapper. Use when writing, running, or debugging unit tests for Maude modules."
metadata:
  author: "demiourgoi (content); Adrián Riesco (MUnit, see assets attribution)"
  source: "ariesco/MUnit @ 5fa2fd8 (v2.0): README and example suites, curated 2026-12-17"
---

# MUnit testing for Maude

Harold's `maude_run` tool can run [MUnit](https://github.com/ariesco/MUnit) test suites. The library
is **not** preloaded by the tool: this skill tells you how to copy it into the project and how to
run the suite non-interactively, so the very same files run on CI with plain `maude`.

<!-- argument-hint: [module under test, assertion kind, or failure shape] -->

## The recipe

### 1. Copy the library into the project

```sh
python3 <this-skill>/scripts/munit_setup.py --project . --test foo_test.maude --module foo.maude
```

This copies the MUnit engine, the non-interactive driver and their attribution sidecars into
`./munit/`, and generates `run-foo-test.maude` (the runner wrapper) and `ci-run-foo-test.maude`
(the CI entry). It prints the exact `maude_run` call to use next. Re-run it after editing the test
file (the test text is inlined): without `--force` it refuses to overwrite the generated files.

`--module` is optional: it is inferred from the test file name (`foo_test.maude` → `foo.maude`) when
that file exists. It is the file the wrapper loads first, so it must define the module under test.

### 2. Write the test file

One unit per file, in the module under test's own syntax:

```maude
munit FOO is
  assertEqual(3, add(1, 2))
  assertTrue(even(8))
  assertTrueMsg(even(8), "eight is even")
  assertDifferent(1, 2)
  assertFalse(even(7))
endu
```

All twelve assertion kinds, their exact semantics, examples and failure messages:
[`references/assertions.md`](references/assertions.md). Worked suites:
[`references/examples.md`](references/examples.md).

### 3. Run it through `maude_run`

```json
{
  "path": "<project>/run-foo-test.maude",
  "module": "FOO-TEST-RUN",
  "steps": [{ "command": "reduce", "term": "runTests(fooTest)" }]
}
```

The step comes back `ok` with the report as its result — counts, then one block per assertion:

```text
6 test cases were executed.

1 failures.

assertEqual(3, add(1, 2)) passed.

assertTrue(even(8)) passed.

assertTrue(even(7)) failed.
Term reduced to false
```

Assertion failures are **data**: the suite always runs to completion and the report lists every
outcome, so iterate on the test file and re-run. Only whole-call problems (missing wrapper, load
failure, undefined module, timeout) raise `MaudeRunError`.

### 4. Run the same tests on CI

```sh
maude ci-run-foo-test.maude
```

Same project files, same report — no Harold, no prompts, no stdin. Commit `munit/`, the wrapper and
the CI entry: they are project content, and that is what makes the project CI-portable.

Formats, the parity guarantee, name derivation and regeneration details:
[`references/running-tests.md`](references/running-tests.md).

## When to write tests

Write assertions when a property could silently regress:

- **Equations and their direction** — the canonical example: a function that must map specific
  inputs to specific outputs (`assertEqual(add(1, 2), 3)`). Cheaper than re-reading the module.
- **Sort discipline** — when you rely on subsorting or on a term staying at the kind level
  (`assertSort`, `assertLeqSort`, `assertNoSort`). Sort regressions are invisible until a strange
  reduction appears much later.
- **Rules and reachability** — when the module is a state system and you care which states are
  reachable (`assertReachableBnd`, `hasSolution`, `noSolution`). Bound the searches.
- **A bug you just fixed** — pin it with an assertion before moving on.

Skip tests when the property is already enforced by the type/sort structure, and keep suites small:
one file per module or behavioural area, one assertion per property, a message on the assertions
whose intent is not obvious from the terms.

## Troubleshooting

| Symptom | Cause and repair |
| --- | --- |
| `Error: the test content is not a single MUnit unit.` in the report | The test file is not one `munit <module> is ... endu` unit (a typo in the header, a missing `endu`, a stray `;`). Fix the file and regenerate the wrapper. |
| `Error: the module X cannot be tested.` | The header names a module the wrapper never loaded (or one that is a theory). Add the `load` line — `--module <file>` and regenerate — or fix the header. |
| `No parse for <text>` inside a failure block | The assertion's arguments do not parse in the module under test (typo, operator from another module, missing import). The rest of the suite still ran. |
| Load warnings about `mUnit.maude`/`munit-driver.maude` not found | The `munit/` copy is missing or was deleted: re-run `munit_setup.py`. |
| The run times out | An unbounded search (`assertReachable`) diverges. Bound it: `assertReachableBnd` or `hasSolution`/`noSolution` with a number instead of `unbounded`. |
| `Advisory: redefining module X` while loading your module | The module name collides with one the prelude already defines (e.g. `COUNTER`). Rename it; the advisory is harmless but the prelude's version is gone for the rest of the session. |
| `maude_program_diagnostics` reports parse errors on a test file | Expected: a `munit` file is not standard Maude. Test files are **run**, not diagnosed. |

## Boundaries

- Harold's tools are development-time and bounded: each `maude_run` call is a fresh interpreter
  with Maude's IO disabled, so the suite cannot read files or spawn processes inside a call — that
  is why the test text is inlined into the wrapper.
- Plain-Maude CI runs are the production path; Harold is the fast inner loop.
- The tool stays library-agnostic: MUnit support lives entirely in this skill and in the files it
  copies into your project.

## Contents

- `references/assertions.md` — the twelve assertion kinds: syntax, semantics, examples, messages.
- `references/running-tests.md` — wrapper and CI-entry formats, the exact `maude_run` call, parity.
- `references/examples.md` — worked suites.
- `assets/` — the vendored MUnit library, the driver, and the attribution sidecars.
- `scripts/munit_setup.py` — copies the assets into your project and generates the runner files.
