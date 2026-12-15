# Contract: the `munit-testing` skill

**Feature**: `specs/001-munit-support/spec.md` | **Related**: [driver-module.md](driver-module.md), [munit-setup-script.md](munit-setup-script.md)

The skill's externally observable shape and behavior, as consumed by coding agents and validated
by the monorepo tooling.

## SKILL.md frontmatter (Agent Skills specification)

```yaml
name: munit-testing
description: >-
  Unit testing for Maude with MUnit: the `munit <module> is <assertions> endu` test-file syntax,
  the twelve assertion kinds, and the recipe to run test files non-interactively through Harold's
  `maude_run` (or plain `maude` on CI) using copied library files and a generated runner wrapper.
  Use when writing, running, or debugging unit tests for Maude modules.
metadata:
  author: "demiourgoi (content); Adrián Riesco (MUnit, see assets attribution)"
  source: "ariesco/MUnit @ 5fa2fd8 (v2.0); book-to-skill conversion 2026-12-15, curated"
```

- The frontmatter MUST pass the monorepo's `make validate` (skills-ref validator, Agent Skills
  specification).
- `description` states what the skill covers and when to load it; it does not duplicate the tool
  descriptions of harold-mcp.

## Layout contract

```text
skills/munit-testing/
├── SKILL.md           # recipe-first: how to test a module with Harold, end to end
├── references/
│   ├── assertions.md   # the twelve kinds: syntax, semantics, examples, failure messages
│   ├── running-tests.md# wrapper + CI-entry formats; the exact maude_run call; reading the report
│   └── examples.md     # worked suites (upstream MUnit examples + maudec test patterns)
├── assets/             # copied into user projects; carries attribution (see NOTICE.md)
└── scripts/
    └── munit_setup.py  # the operational tool (see munit-setup-script.md)
```

## Behavioral contract (what an agent can rely on)

1. **Setup step**: the skill instructs the agent to run `scripts/munit_setup.py` to copy the MUnit
   library files into the project and generate the runner wrapper + CI entry; the copy is explicit
   and visible in the project tree (no hidden availability anywhere).
2. **Authoring step**: the skill teaches the test-file syntax and all twelve assertion kinds with
   MUnit's upstream semantics; an agent following only the skill can write a correct suite.
3. **Running step**: the skill gives the exact `maude_run` invocation for the generated wrapper
   and how to read the report (the reduce step's result string).
4. **CI step**: the skill gives the plain-`maude` invocation for the same project, and states the
   parity guarantee (identical files, identical outcomes).
5. **Troubleshooting**: the skill covers the distinct failure shapes — invalid unit text (the
   tool's parse-error outcome), a `munit` header naming an unloaded module (the report names it),
   unparseable assertions (failed test cases with no-parse messages), missing copied files
   (re-run the setup step), and divergent searches (the existing timeout failure).
6. **Boundaries the skill states explicitly**: Harold's tools are development-time and bounded;
   plain-`maude` CI runs are the production path; raw test files are run, not diagnosed
   (`maude_program_diagnostics` on a munit file reports a parse error by design).

## Provenance contract

- `assets/NOTICE.md` holds the per-file provenance table; sidecar `LICENSE-*` files hold the
  upstream license text and the derivative statement (see [data-model.md §10](../data-model.md)).
- The monorepo `skills/README.md` entry documents origin, converter, contents, and usage.
- Skill prose paraphrases upstream documentation; the assets are the only upstream code shipped.
