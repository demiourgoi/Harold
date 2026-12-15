# harold-mcp Constitution

Harold (`harold-mcp`) is a Python MCP server for AI-assisted Maude programming: it diagnoses Maude
programs (`maude_program_diagnostics`), runs bounded interpreter sessions (`maude_run`), and plans
a docs-RAG tool. This constitution binds every Spec Kit workflow (specify, plan, tasks, implement,
checklist, analyze) to the project's non-negotiable invariants.

## Core Principles

### I. Knowledge-Base-First Development
Before designing, planning, or changing anything in this repository, agents MUST consult the
committed knowledge base. `AGENTS.md` is the entry point; `.agents/summary/index.md` is the
reference for this code base and routes every question (architecture, components, interfaces,
data models, workflows, dependencies) to the document that answers it. Design rationale and prior
PDD cycles live in `.agents/planning/` and MUST be consulted before implementing a planned
feature. After any significant architecture or functionality change, the knowledge base MUST be
refreshed (re-run the codebase-summary skill) and new modules documented in `docs/modules.md`;
it must never drift from the code.

### II. Process Isolation: The Server Never Imports Maude
The MCP server process MUST never import the `maude` SWIG bindings; only per-call worker children
touch the interpreter, and that import stays lazy inside worker-side functions (`maude/worker.py`,
`maude/session.py`). The heuristic linter (`heuristic/`) and the diagnostics seam (`diagnostics/`)
stay `maude`-free as well. This split is what provides stream isolation for output capture, SIGSEGV
containment (a crashed child affects only its own call), and a server that keeps serving.

### III. Hermetic Calls
Every tool call MUST run on a fresh interpreter in a dedicated one-shot child process: one JSON
request/response, then the child exits; nothing survives across calls. Features MUST NOT introduce
warm, shared, or persistent interpreter state; cross-call state is the client's responsibility
(re-submit a result term or write a wrapper module). Concurrency is bounded by `HAROLD_MAUDE_WORKERS`
admission; every call operates under a whole-call timeout with explicit size/result caps; relative
input paths are resolved to absolute paths because a fresh child does not share the client's
working directory.

### IV. Safety by Default
Tools are read-only. Both existing tools declare the full read-only `ToolAnnotations` profile; fixes
are report-only (the server never writes to user files); and Maude IO is disabled inside the child
(`setAllowDir/File/Processes(False)`), so a loaded program cannot touch the filesystem or spawn
processes. Worker crashes, timeouts and cancellations map to typed errors, and the executor never
auto-retries a failed call (the MCP client retries). Any new tool MUST declare its effect/safety
profile in `ToolAnnotations` - never in tags - and must not mutate user state unless this
constitution is amended.

### V. Layered Seams, Generated Artifacts, Split Error Vocabulary
The provider seam (`harold_mcp.diagnostics/`) stays stdlib-only and provider-agnostic; concrete
providers live with their capability package and are wired only in the tool module
(`get_diagnostic_providers`); diagnostics aggregation is all-or-nothing. Generated artifacts MUST
never be hand-edited: the prelude snapshot (`heuristic/prelude_sorts.py`) is regenerated via
`harold-update-prelude-sorts`, and the bundled skill tree (`src/harold_mcp/skills/`) is built by
`make skills` and ships only through the hatchling `artifacts` entries. The error vocabulary is
split by layer, and Maude errors reach the tool boundary only as chained causes.

### VI. Failures Are Bounded, Attributed Data
Whole-call failures surface as rich, categorized, bounded error reports (`format_error_report`:
category, merged context, cause chain, originating traceback; the uncapped report is always logged
server-side, the capped text reaches the client). Per-step session failures are data, not
exceptions (`parse-error`, `too-large`); the run stops at the first failure and keeps the outcomes
that ran. Diagnostics warnings attributed to a `load`/`in` dependency become whole-file diagnostics
naming that file - never a fabricated position in the diagnosed file. Every limit, timeout, and
failure category MUST be documented in the tool descriptions.

### VII. Verified Quality Gates
A change is done only when `make check` (lockfile sync; ruff lint + format, where any auto-fixable
issue fails CI; mypy strict; basedpyright; deptry) and `make test` (the authoritative sequential
full suite with coverage) pass. Typing is strict everywhere (`disallow_untyped_defs`; Maude values
are `Any` with explicitly narrowed boundaries). Every new tool, lint rule, or session command MUST
ship with tests (hermetic in `tests/unit/`; real-interpreter in `tests/integration/`, with distinct
basenames and per-`code` assertions for linter fixtures), docstring-based docs (new modules in
`docs/modules.md`; `make docs-test` green), and descriptions that follow the FastMCP docstring
conventions.

## Technology and Dependency Constraints

- Python 3.14 only (`requires-python >=3.14,<3.15`, capped by the cp314-only `maude` wheels); style
  floor `py314`, line length 120.
- Runtime stack: FastMCP, the official `mcp` SDK, `maude==1.6.0` (pinned), pydantic +
  pydantic-settings, cyclopts. The linter, the diagnostics seam, the session engine and the skill
  installer remain stdlib-only.
- Dependencies are managed exclusively with uv (`uv run` / `uv sync`); `uv.lock` is committed, and
  `make check` verifies sync via `uv lock --locked`. After dependency changes, relock and commit the
  lockfile.
- Build backend: hatchling; the git-ignored bundled `maude-manual` skill reaches the wheel/sdist
  only through the hatchling `artifacts` entries (`make skills` before `make build`).
- Extension points: new MCP tools go in `harold_mcp/server/tools/` registered on the FastMCP
  instance (tag sets via `harold_tags`); a new diagnostics source implements `DiagnosticProvider`;
  a new lint rule is appended to `RULES`; a new interpreter command belongs in `maude/session.py`
  plus the step union in `server/tools/interpreter.py`.

## Development Workflow

- The Makefile is the canonical command surface; in sandboxed environments prepend
  `UV_CACHE_DIR=/tmp/uv-cache` to `make` commands. `make test` is the authoritative full run and MUST
  pass before finishing a task; `make test-unit` / `make test-integration` exist for iteration.
- Planning: PDD design cycles live in `.agents/planning/` and MUST be consulted before implementing
  a planned feature; Spec Kit feature work follows specify -> plan -> tasks -> implement under this
  constitution.
- Agents MUST NOT run `git add` or create commits unless explicitly instructed; they suggest commits
  and use only read-only git commands. Read-only tools are preferred over shell commands that
  require approval. Files ending in `.md.html` next to a same-basename `.md` file are renders and
  MUST be ignored.
- After significant changes, agents MUST propose: refreshing the knowledge base (codebase-summary),
  a `CHANGELOG.md` entry, a review of `README.md`'s tool list, and a minor version bump in
  `pyproject.toml`.

## Governance

- This constitution governs every Spec Kit artifact (specs, plans, task lists, checklists,
  implementations); they MUST comply, and the constitution supersedes conflicting ad-hoc practices
  within those workflows.
- `AGENTS.md` is the maintained entry point for codebase conventions, and `.agents/summary/index.md`
  is the reference for this code base. The `Custom Instructions` section of `AGENTS.md` remains
  authoritative for day-to-day conventions; any conflict between it and this constitution MUST be
  resolved by an amendment, not by silent divergence.
- Amendments: propose with a concrete use case, justify the change, obtain maintainer approval,
  update the version per semantic versioning (MAJOR: incompatible principle removal or redefinition;
  MINOR: new or materially expanded principle or section; PATCH: clarifications and wording), and
  propagate to in-flight Spec Kit artifacts.
- Compliance: every review and pull request (for example `make review`) MUST verify constitution
  compliance; complexity beyond these principles must be justified; violations are documented with
  a remediation path.

**Version**: 1.0.0 | **Ratified**: 2026-12-15 | **Last Amended**: 2026-12-15
