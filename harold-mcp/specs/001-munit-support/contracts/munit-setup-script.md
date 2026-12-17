# Contract: the `munit_setup.py` skill script

**Feature**: `specs/001-munit-support/spec.md` | **Related**: [driver-module.md](driver-module.md)

The skill's operational tool: stdlib-only Python 3 (the agent-skill convention — no third-party
imports), run by the agent inside the user's project.

## Usage

```sh
python3 <skill-dir>/scripts/munit_setup.py --project <dir> --test <test-file> [--module <file>] [--force]
```

| Argument | Required | Meaning |
| --- | --- | --- |
| `--project DIR` | yes | the user's project directory (default: current directory if omitted) |
| `--test FILE` | yes | the MUnit test file (its content is inlined into the generated wrapper) |
| `--module FILE` | no | the module under test; default: infer from the project layout / prompt the agent |
| `--force` | no | overwrite existing generated files without asking (idempotent re-runs) |

## Behavior

1. **Copy assets**: copy **every file in `assets/`** (the vendored `mUnit.maude`, the driver
   module, and the attribution sidecars — `NOTICE.md`, the `LICENSE-*` files, `GPLv3.txt`) into
   `<project>/munit/` (a dedicated subdirectory; sibling-relative `load`s in the wrapper point
   there). Existing copies are refreshed (full refresh semantics: stale files from older assets
   do not survive).
2. **Generate the runner wrapper** `<project>/run-<test-stem>.maude` from the contract in
   [driver-module.md §2](driver-module.md): sibling-relative `load`s, constants module named
   `<TEST-STEM>-RUN`, test text escaped per [research.md §3](../research.md) (`\`, `"`, LF/CRLF →
   `\n`, tab → `\t`).
3. **Generate the CI entry** `<project>/ci-run-<test-stem>.maude` per
   [driver-module.md §3](driver-module.md).
4. **Print** the next steps verbatim: the exact `maude_run` call (path/module/steps JSON) and the
   plain-`maude` CI invocation.

## Guarantees

- **Idempotent**: re-running regenerates the same files; `--force` skips the confirmation.
- **Explicit**: it writes only inside `--project`, only the files named above; it never touches
  the user's module or test files.
- **Deterministic output**: identical inputs → byte-identical generated files (the recipe
  verification test relies on this).
- **Attribution travels**: the sidecars inside `assets/` are copied along with the `.maude` files.

## Errors (exit codes and messages)

| Condition | Exit | Message names |
| --- | --- | --- |
| missing `--test` file / unreadable | 2 | the file, the reason |
| `--project` not a directory / not writable (incl. read-only tree) | 2 | the directory, the reason; nothing partially copied |
| existing generated files without `--force` | 3 | the files; `--force` to overwrite |
| test file not valid UTF-8 | 2 | the file; lossy reading is NOT applied (test text must round-trip exactly) |

No stack traces for user errors; every message states what to do next. The script never invokes
Maude, never touches Harold, and never reads outside `--project` and its own skill directory.
