# Changelog

## [0.1.1]

MUnit unit testing for Maude arrives as a new `munit-testing` agent skill (with the library
vendored, a non-interactive driver, and a script that wires a project up), and `harold-mcp setup`
now installs every bundled skill instead of a hard-coded one.

### Added

- **`munit-testing` agent skill** — teaches coding agents to unit test Maude modules with
  [MUnit](https://github.com/ariesco/MUnit): the `munit <module> is <assertions> endu` syntax, all
  twelve assertion kinds with their semantics, three worked suites, a troubleshooting table, and
  the recipe to run a suite non-interactively through `maude_run` (no prompt loop, no stdin, no
  stdout scraping). It ships the pinned upstream library (`mUnit.maude`, v2.0 @ `5fa2fd8`,
  byte-identical), a non-interactive driver (`munit-driver.maude`, a documented GPLv3 derivative of
  upstream `io.maude` exposing `runTests : String -> String`), and the attribution sidecars
  (`NOTICE.md`, `LICENSE-*`, `GPLv3.txt`) that travel with every copy. The MCP tools are unchanged:
  a test suite is ordinary project content, run by `reduce runTests(<constant>)`.
- **`scripts/munit_setup.py`** — the skill's stdlib-only tool: copies the MUnit files into
  `<project>/munit/`, generates the runner wrapper and the CI entry from a test file (escaping the
  test text deterministically), and prints the exact `maude_run` call and plain-`maude` invocation.
  Idempotent, guarded by `--force`, and specific about its error codes.
- **CI parity** — the generated `ci-run-<suite>.maude` runs the same wrapper with plain `maude`, so
  a project set up by the skill reports identical outcomes on CI. The skill documents it and the
  integration tests assert it.
- **`make munit-fixtures`** — copies the skill's own MUnit files into
  `tests/integration/fixtures/munit_project/munit/` (git-ignored, single source of truth); `test`
  and `test-integration` depend on it and skip the MUnit tests in a plain checkout.
- **MUnit reference integration tests** — `test_maude_munit_integration.py` runs the committed
  reference suite (ten assertions, one intentional failure, a bounded search) through `maude_run`
  and asserts the report's counts and per-assertion text, and
  `test_maude_munit_recipe_integration.py` runs the skill's script on a temporary project and then
  runs the *generated* wrapper, so the recipe agents follow stays verified.

### Changed

- **`harold-mcp setup` installs the whole bundled skill set** — the installer discovers the skills
  from the packaged tree at install time (one directory per skill) instead of naming `maude-manual`,
  reports each installed path, and still fails with the `make skills` error when the packaged tree
  is absent or empty (never a silent zero-skill install). Per-skill full-refresh semantics are
  unchanged, and installing one skill leaves its siblings alone.
- **`make skills` copies every monorepo skill directory** into the package tree, so a new skill
  ships with no Makefile change. As a consequence the wheel, the sdist and `setup` now also carry
  `maude-primer`, which was previously monorepo-only.
- **Type-check configuration** — the bundled skills tree (`src/harold_mcp/skills`, generated and
  git-ignored) is excluded from mypy and basedpyright, and `.specify/` from ruff, so the quality
  gates no longer depend on whether `make skills` ran and no longer reformat the vendored speckit
  scaffolding.
- **README** — the `setup` section documents the bundled skill set and what each skill provides.

### Fixed

- **Dependency attribution in `maude_program_diagnostics`** — a warning Maude attributes to a
  dependency that shares the diagnosed file's name now falls back to a whole-file diagnostic naming
  that dependency instead of fabricating a line in the diagnosed file (issue #4).
- **Skill refresh over a symlinked destination** — a symlinked skill directory is unlinked before
  the copy instead of being removed recursively (issue #4).
- **Server instructions** — advertise the two tool areas and mark documentation search as planned
  (issue #4).

### General fixes

- Assorted documentation and planning updates: the spec-kit scaffolding and project constitution,
  the MUnit feature's specification/plan/contracts/task breakdown, dependency-name scanning notes,
  and restored Zed/opencode MCP configuration examples in the README.

## [0.1.0]

New `harold-mcp setup` command, and the `maude-manual` skill now ships inside the
PyPI artifacts: the skill is copied into the package tree at build time
(`make skills`, run by `make build` and the release workflow), and `setup`
installs or refreshes it for coding agents.

### Added

- **`harold-mcp setup` command** — installs the bundled `maude-manual` skill
  (the Maude 3.5.1 manual as an agent skill) into `./.agents/skills` by default,
  `~/.agents/skills` with `-g`/`--global`, or any directory with `--directory`,
  following the standard agent skills locations. Re-running it after
  `uvx --refresh` refreshes the installed skill (a full re-copy) without touching
  anything else in the directory.
- **Bundled skill in the build artifacts** — `make skills` copies the monorepo's
  `skills/maude-manual` into `src/harold_mcp/skills` (git-ignored, re-included
  via hatchling `artifacts`), so the wheel and sdist contain the skill and the
  released `setup` always matches the installed server version.

### General fixes

- Assorted documentation and planning updates, including a README installation guide
  rewritten around the `setup` command, and a restored `make help` recipe.

## [0.0.5]

New `maude_run` tool: bounded Maude interpreter sessions — load one file, select a module,
and run `reduce`, `rewrite`, `frewrite`, `erewrite`, `match` and `search` steps with
REPL-style threading, and every `search` solution can carry its rewrite path. A shared
stream-capture layer also closes a latent stdout leak in the diagnostics worker.

### Added

- **`maude_run` MCP tool** — runs a bounded Maude interpreter session in one hermetic
  call: one file, one explicit module, and an ordered step list of `reduce`, `rewrite`,
  `frewrite`, `erewrite`, `match` and `search`. Commands thread a current term
  REPL-style (omit a step's term/subject to use the previous result), expose Maude's
  `bound`, `gas` and `depth` (range-validated at the tool boundary), and return every
  intermediate result (`term`/`rewrites`, match substitutions, and search solutions with
  their bindings and rewrite counts).
  Per-step failures (`parse-error`, `too-large`) stop the run and are returned as
  outcomes; load warnings are reported while evaluation proceeds; every phase reports
  ANSI-stripped captured stdout/stderr. `match`/`search` results are capped with a
  `truncated` flag, result terms respect the configured length limit, and missing paths,
  load failures, missing/theory modules and worker crashes/timeouts fail the whole call
  with `MaudeRunError`. The tool advertises the same read-only annotation profile as the
  diagnostics tool and carries the `interpreter` tag.
- **Interpreter settings** — `HAROLD_INTERPRETER_TIMEOUT_SECS` and
  `HAROLD_INTERPRETER_MAX_STEPS`, `..._MAX_REWRITE_BOUND`, `..._MAX_SOLUTIONS`,
  `..._MAX_TERM_LENGTH`, `..._MAX_RESULT_LENGTH` and `..._MAX_OUTPUT_LENGTH`, plus the
  tool's per-call `timeout_secs` override.
- **Shared stream capture (`harold_mcp.maude.capture`)** — redirects fds 1 and 2 to temp
  files, restores them in `finally`, strips ANSI codes, decodes lossily, parses Maude's
  warnings and truncates output; used by both the diagnostics load and interpreter
  sessions.
- **Worker session engine (`harold_mcp.maude.session`)** — the bounded session
  implementation and its worker protocol types, exposed through
  `MaudeExecutor.run_session`.
- **Search paths in `maude_run`** — each `search` step takes `path`: `"labels"`
  (the default) returns the ordered rule labels of the solution's rewrite path,
  `"full"` also the full rule text and the intermediate states, and `"none"` omits
  the path. A path is `{initial, transitions}` where `initial` is the search subject
  and each transition carries the applied rule (label, and text in `"full"` mode;
  `null` for an unlabeled rule's label) and, in `"full"` mode, the state it produced
  (the last state equals the solution's `term`); zero-transition paths (reflexive
  `=>*`, `=>#`) have an empty `transitions` list. Paths are reconstructed
  iteratively from the search graph's parent links in the worker, so a deep search
  reports a bounded `too-large` step outcome instead of failing the call.
- **`HAROLD_INTERPRETER_MAX_PATH_STEPS`** — new setting (default `100`) bounding
  the transitions per solution path. A path over that cap, or any path string over
  `HAROLD_INTERPRETER_MAX_RESULT_LENGTH`, makes the step `too-large` with the limit
  and a `message` naming the setting to raise.
- **Isolated interpreter workers** — every diagnostics/interpreter call now runs in
  its own dedicated `spawn` process (one JSON request/response over a pipe, no shared
  pool). A crash, timeout or initialization failure affects only the call that owns
  the process; concurrent calls are unaffected. `HAROLD_MAUDE_WORKERS` bounds concurrent
  interpreters, and the whole-call timeout covers admission, spawn, Maude
  initialization, the load and every step.
- **Rich, bounded tool errors** — whole-call failures now return a stable category
  (`timeout`, `crash`, `spawn-failure`, `init-failure`, `remote-exception`,
  `cancelled`, `protocol-error`, or the existing specific input-error message), the
  call context (resolved path, module, steps, timeout and worker pid/phase/step), the
  full cause chain and a bounded originating traceback. A diagnostics collection
  failure lists every failing provider with its own section. The full report is always
  logged, and the client-visible text is capped by the new
  `HAROLD_ERROR_DETAIL_MAX_CHARS` setting.
- **`HAROLD_IPC_MAX_RESPONSE_BYTES`** — new hardening setting (default 2 GiB) capping
  a worker response read; an oversized response is a protocol error naming the setting
  instead of unbounded buffering.

### Changed

- **Breaking: `HAROLD_MAUDE_WORKER_TIMEOUT_SECS` renamed to
  `HAROLD_DIAGNOSTICS_TIMEOUT_SECS`** — it is the diagnostics timeout (and the lifespan's
  init-ping budget). The old environment variable is ignored.
- **Timeout ownership** — `MaudeExecutor` no longer picks a default timeout: diagnostics
  passes its setting, `maude_run` passes its own setting or the per-call override, and the
  lifespan passes the diagnostics timeout to the startup check. Both timeouts cover the
  whole worker call (admission included) and remain best effort: a timeout kills only that
  call's process, so other concurrent calls are unaffected.
- **Absolute paths in both tools** — the `maude_program_diagnostics` and `maude_run`
  descriptions now state that `path` must be absolute, because the server's working
  directory is not the client's.
- **Concurrent-call wording** — `HAROLD_MAUDE_WORKERS` is documented as the cap on
  concurrent diagnostics and interpreter sessions; every call gets a fresh process, so it
  bounds concurrent interpreters, not warm workers.
- **Per-call process architecture** — `MaudeExecutor` no longer uses a
  `ProcessPoolExecutor`: it owns a process runner plus a semaphore, and each call gets a
  fresh `spawn` process (still hermetic, with no state carried across calls). The old
  pool-wide recovery and the `executor.submit` API are gone.
- **Worker exceptions are remote exceptions** — an exception raised inside the child now
  reaches the client as `MaudeWorkerRemoteError` with the remote type, message and
  traceback preserved, instead of a raw exception propagated through a pool.
- **`MaudeInitError` hierarchy** — it now subclasses `MaudeWorkerError` (and is still a
  `MaudeError`/`RuntimeError`), so initialization failures are reported as
  `init-failure` instead of an “Unexpected failure”.
- **`too-large` outcomes name their limit** — every `too-large` step outcome now
  carries a `message` naming the exceeded setting (`interpreter_max_result_length`,
  `interpreter_max_path_steps`), so the two equal-valued caps can be told apart.
  Search solutions that omit `path` now receive the labels path by default; clients
  that want the previous payload can set `path: "none"`.

### Fixed

- **No stdout leak from loaded files** — diagnostics now captures the worker's stdout
  around `maude.load`, so a diagnosed file's embedded REPL commands (e.g. a `red`) can no
  longer write into the MCP stdio transport. The captured output is discarded; warnings
  are still parsed from stderr only.
- **Complete captured output** — `capture_streams` now flushes Python and C/C++ stdio
  buffers while fds 1/2 still point at the capture files. A load whose last command is a
  bounded `search` that stops at its bound no longer loses that result block, and the
  unflushed bytes can no longer surface in a later phase or reach the MCP stdio
  transport. This closes the remaining case behind the "no stdout leak" fix above.
- **Diagnosable unexpected failures** — a non-`MaudeWorkerError` from `maude_run` now
  reports the exception type and message in the client-visible `MaudeRunError` (the cause
  stays chained) and logs the traceback, with the file and module, server-side, instead
  of returning only the generic "Unexpected failure running the Maude interpreter
  session" text.
- **No collateral failures from a timeout or crash** — a timed-out or crashed call used
  to replace the shared worker pool, killing or cancelling unrelated in-flight calls
  (`Maude worker crashed` / `CancelledError`). With one process per call only the failing
  call is affected; a call that never got a slot times out on admission with a named
  message instead of taking the pool down.
- **No orphaned workers on shutdown** — shutdown marks the executor closed, kills and
  reaps every active child, and any in-flight call reports a cancellation error rather
  than an untyped failure.

### General fixes

- Assorted typos, formatting, documentation polish, internal refactors, PDD planning and
  review records, agent-skill additions and updates (including the Maude manual and Maude
  primer skills), and developer command allow-list, review-workflow and skill-setup
  changes.

## [0.0.4]

Heuristic linter port: `maude_program_diagnostics` now reports the Maude interpreter load
*and* Harold's heuristic checks in one call, with provenance, precise positions,
report-only fixes, and an `info` severity for findings that do not affect the load.
Calls are hermetic — each loads the file into a fresh Maude interpreter — so parser
state cannot leak across calls, and interpreter findings are attributed to the file they
belong to.

### Added

- **Heuristic linter inside `maude_program_diagnostics`** — the tool runs Harold's
  pattern-based checks on the file's text next to the interpreter load, so no separate
  lint tool is needed. The rules, ported from `improve-rag/improvement/linter.py` (which
  is untouched) and hardened against false positives, are `non-ascii-character`,
  `when-guard`, `dash-comment`, `eq-in-term`, `non-linear-pattern`,
  `undeclared-identifier` and the new `prelude-sort-redeclared`. Findings never come from
  inside string literals, quoted identifiers, comments, statement labels or declaration
  lines, and rule 6's allow-list knows the sorts the prelude declares.
- **`prelude-sort-redeclared` rule + bundled prelude sort snapshot** —
  `harold_mcp.heuristic.prelude_sorts` is a generated module listing the 164 sorts the
  Maude 3.5.1 prelude declares (theory sorts excluded), consumed by the rule and by rule
  6. The new `harold-update-prelude-sorts <prelude.maude> [--check]` console script
  regenerates it and verifies the committed data is fresh; see `DEVELOPER_GUIDE.md`.
- **Diagnostic provider seam** — `harold_mcp.diagnostics` defines the
  `DiagnosticProvider` protocol, the seam value types (`SourceFile`,
  `ProviderDiagnostic`, `FixSuggestion`) and the aggregator (`collect_diagnostics`), so
  future Maude linters and static analyses plug in without touching the tool. The
  interpreter provider lives in `harold_mcp.maude.provider`; the heuristic linter is its
  own `harold_mcp.heuristic` package and runs in the server process (it never imports the
  `maude` bindings).
- **Hermetic diagnostics calls (fresh interpreter per call)** — the worker pool recycles
  its processes after every call (`max_tasks_per_child=1`), fixing the deferred-`q .`
  parser-residue bug (`.agents/planning/no_new_module_quirk/`): a file containing a
  top-level `q .`/`quit .` used to leave the parser half-parsed, silently contaminating
  the *next* call with a misattributed `syntax error` (or, for relative paths, a bogus
  hard failure). Loading is now order-independent and concurrent calls cannot share
  interpreter state.
- **Honest dependency attribution** — when Maude reports a warning for a file the
  diagnosed file pulled in (`load`/`in`), the tool reports it as a whole-file diagnostic
  whose message names the dependency and suggests running `maude_program_diagnostics` on
  it; warnings spelled with `(fmod X) :` (space before the colon), previously dropped
  silently, are now kept.
- **Developer workflow** — `make test-unit` (hermetic, ~2 s) and `make test-integration`
  (parallel via pytest-xdist, `-n auto`) targets for quick iteration; `make test` stays
  the authoritative sequential run used by CI and `make release`.

### Changed

- **Diagnostics schema (breaking for exhaustive clients)** — every diagnostic now carries
  `source` (`"interpreter"` or `"heuristic-linter"`) and `code` (`"compiler"` for the
  interpreter, the rule name for heuristic findings), an optional report-only `fix`
  (description plus applyable edits with exclusive `range.end`), and exact columns for
  heuristic findings. `severity` gained `"info"` and `summary` gained `info`.
- **`success` semantics** — `success` is `true` only when no diagnostic has severity
  `warning` or `error`; `info`-only results (a shadowed prelude sort, non-ASCII
  punctuation Maude accepts) now count as success. Diagnostics are ordered by file
  position, with interpreter findings first on a line and whole-file problems last.
- **Fresh interpreter per call (breaking for session state)** — the "last load wins"
  session behavior is gone: modules loaded by a previous call are no longer visible, and
  relative input paths (resolved against the server's working directory, echoed back
  absolute) always work.
- **`HAROLD_MAUDE_WORKERS` default** — now half the logical CPUs, capped at 3
  (`max(1, min(3, cpu_count // 2))`); it bounds how many fresh interpreters may spawn
  concurrently (~100 MB each), not how many stay warm. The environment variable still
  overrides it.
- **Failure semantics** — when any provider fails, the whole call fails with
  `DiagnosticCollectionError`, which names every failing provider and its cause (a worker
  crash or timeout is chained from the interpreter provider). Successful providers'
  findings are never returned alongside the error, because MCP cannot express
  "error + content".
- **Tool description** — rewritten to explain both sources, the severity meanings, the
  `fix` payload, the ordering, the fresh-interpreter-per-call semantics and the
  whole-load/dependency behavior, and the result models document every field, so those
  descriptions reach clients through the tool's output schema. The tool keeps its
  read-only annotation profile (`readOnlyHint`, `destructiveHint=False`, `idempotentHint`,
  `openWorldHint=False`) and never modifies the diagnosed file.
- **License** — switched from Apache 2.0 to the GNU General Public License v2; the
  repository and package `LICENSE` files were updated together.
- **Python version support** — capped to the 3.14 series: `requires-python` is now
  `>=3.14,<3.15` (was `>=3.14`), because `maude` 1.6.0 ships cp314-only wheels, so a
  newer interpreter would have no wheel to install. `README.md` explains that `uvx`
  downloads 3.14 automatically when needed, or can be pointed at it explicitly, and
  `.python-version` pins the development interpreter.
- **General fixes** — assorted typos, formatting, documentation polish, and internal
  housekeeping.

### Removed

- **`MaudeFileNotFoundError`** — the tool's input-file error is now
  `harold_mcp.diagnostics.SourceFileNotFoundError`, raised by `SourceFile.from_path`
  (a missing file is a diagnostics-tool concern, not an interpreter error). `MaudeError`
  and its remaining subclasses are unchanged.

## [0.0.3]

### Added

- **Developer skill: update-changelog-for-release** — new agent skill that keeps
  `CHANGELOG.md` in sync with the commits before each release, as documented in
  `DEVELOPER_GUIDE.md`.

### Changed

- **Tool tags** — `maude_program_diagnostics` now advertises the tags `maude`,
  `programming`, and `diagnostics`, defined in the shared `harold_mcp.server.tags`
  vocabulary so future tools reuse the same strings. Tags power server-side
  visibility control (e.g. `mcp.disable(tags={"diagnostics"})`); with mcp SDK 1.29
  (spec 2025-06-18) they are not serialized to clients, but they are ready for
  protocol revisions that do.
- **Richer tool annotations** — `maude_program_diagnostics` now advertises the full
  read-only profile (`readOnlyHint=True`, `destructiveHint=False`, `idempotentHint=True`,
  `openWorldHint=False`) so clients can skip confirmations and treat the tool as safe
  to retry.
- **Maude IO disabled in the worker** — after initialization the interpreter
  forbids directory access, file access, and process spawning
  (`setAllowDir/File/Processes(False)`), so a Maude program loaded by
  `maude_program_diagnostics` cannot touch the filesystem or spawn processes
  inside the worker.
- **cyclopts-based CLI** — the `harold-mcp` console script is now a cyclopts
  app: the default command and the new `serve` subcommand both start the MCP
  server over stdio, with `--help`/`--version` support.
- **Installation via `uvx`** — `README.md` now documents installing and updating
  the server with `uvx harold-mcp` (including version pinning), and the
  Zed/opencode/Cline MCP configuration examples use `uvx harold-mcp` as the
  command.
- **Developer guide moved to `DEVELOPER_GUIDE.md`** — the developer-focused
  content (environment setup, agent-skill recommendations, release process)
  moved out of `README.md` into a dedicated `DEVELOPER_GUIDE.md`.
- **General fixes** — assorted typos, formatting, and documentation polish.

## [0.0.2] - 2026-08-27

First functional tool: `maude_program_diagnostics`.

### Added

- **`maude_program_diagnostics` MCP tool** — loads a Maude source file into the
  interpreter and reports every problem found, including recoverable warnings, as a
  structured LSP-style result (`path`, `success`, per-severity `summary`, and
  diagnostics with 1-based line ranges; `range=None` for whole-file problems).
- **Dedicated Maude worker process** — the interpreter runs in a spawned worker
  (`ProcessPoolExecutor`, spawn context): OS-level capture of Maude's `Warning:` lines
  (fd-2 redirection, ANSI stripping, lossy decoding), SIGSEGV containment, and automatic
  pool replacement on worker crash/timeout (a timed-out worker is killed — graceful
  shutdown cannot stop a hung `maude.load`).
- **`MaudeExecutor` client** — warm-up pings (fail-fast at startup), per-call timeouts,
  and a generic `_run_task` runner for future worker ops.
- **Configuration** via `pydantic-settings`: `HAROLD_MAUDE_WORKERS` (default `1`) and
  `HAROLD_MAUDE_WORKER_TIMEOUT_SECS` (default `60`).
- **Server lifecycle** — FastMCP lifespan (pool warm-up + graceful teardown) and SIGTERM
  handling with a clean exit.
- **Package reorganization** — `harold_mcp.server` (FastMCP instance + tools) and
  `harold_mcp.maude` (executor client + worker code) packages; new `harold_mcp.settings`.
- **Test suite** — 57 unit + integration tests, including a real MCP stdio smoke test.

### Removed

- Placeholder `greet` tool.
- In-process `MaudeRuntime` wrapper and its error types (`MaudeLoadError`,
  `MaudeModuleNotFoundError`).

## [0.0.1]

Initial skeleton.

- MCP server over stdio (FastMCP) with a hello-world `greet` tool.
- Thread-safe in-process wrapper over the Maude bindings (`MaudeRuntime`).
- Packaging, docs, and CI scaffolding (uv, hatchling, MkDocs, ruff/mypy/deptry).
