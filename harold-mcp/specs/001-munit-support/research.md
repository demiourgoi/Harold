# Research: MUnit Unit-Testing Skill for Harold

**Feature**: `specs/001-munit-support/spec.md` | **Date**: 2026-12-15

Phase 0 consolidation of every unknown, with decisions, rationale, and rejected alternatives. Facts
established during `/speckit-specify` and `/speckit-clarify` are included so the design phase is
self-contained.

## 1. Feature architecture: where MUnit support lives

- **Decision**: All MUnit knowledge and assets live in a new agent skill, `../skills/munit-testing`
  (Harold monorepo). `maude_run` and `maude_program_diagnostics` are unchanged. harold-mcp bundles
  and installs the skill alongside `maude-manual`, and gains a reference integration test.
- **Rationale**: A hidden preload inside `maude_run` would make dev-time behavior diverge from CI
  in an ecosystem with no dependency management; the skill design keeps the tools library-agnostic
  and the user's project self-contained. Decided in the clarify session (`spec.md` → Clarifications).
- **Alternatives rejected**: tool-integrated transparent preload (CI illusion, hidden dependency);
  a tool-side `munit` step reading library files from the project (couples the tool to a specific
  library's file layout and adds tool surface for no parity benefit).

## 2. Non-interactive execution mechanism (the core design)

- **Decision**: The skill's assets ship a **non-interactive driver module** (a documented GPLv3
  derivative of MUnit's `io.maude`) exposing one public entry point, `runTests : String -> String`:
  test-file text in, formatted test report out. The skill's script generates a **runner wrapper**
  `.maude` file in the user's project that (a) `load`s the module under test, the vendored
  `mUnit.maude`, and the driver as siblings, and (b) defines a constants module holding the test-file
  text as an escaped Maude string. The agent runs the suite with `maude_run`:
  `path=<wrapper>`, `module=<constants module>`, `steps=[reduce runTests(<content constant>)]`.
  On CI, a generated one-line entry file (`load <wrapper> .` + `select` + `reduce`) runs the same
  wrapper with plain `maude`. Identical project files, identical outcomes.
- **Rationale**:
  - MUnit's core (`mUnit.maude`: `procMUnit`/`procProps`, returning `UnitResult = <passed:Nat,
    failed:Nat, info:QidList>`) is hermetic meta-level code; all interactivity (the `MUnit>` loop,
    STD-STREAM/FILE objects, `loop init-munit`) lives in `io.maude`, which we deliberately do not
    distribute or load.
  - Parsing test files is `metaParse(MUNIT-GRAMMAR, tokenize(text), '@MUnitModule@)` — the driver
    re-declares the grammar (MUNIT-SIGNATURE + BUBBLES/MUNIT-GRAMMAR declarations from `io.maude`)
    and calls it equationally, exactly as MUnit's own io loop does. META-LEVEL builtins
    (`metaParse`, `reduce`, `metaSearch`) evaluate inside equations — proven by construction:
    `mUnit.maude`'s `solveBubbles` calls `metaParse` the same way.
  - Harold's worker child disables Maude file/dir/process access (`setAllowFiles(False)` etc.), so
    the driver cannot read the test file inside a call — the test text must be inlined into the
    wrapper. Escaping is deterministic (see §3), done by the skill's script, not by the agent.
  - Nested `load`s work in the child and resolve against the loading file's directory,
    cwd-independently — proven by the existing green integration test
    `test_load_dependency_is_resolved_against_the_file_directory`. This is what makes the
    wrapper's sibling-relative `load`s work under Harold and plain Maude alike.
  - The `reduce` step result is `str(term)` (`session.py:_run_rewriting`), so the report reaches
    the agent as the step's result data — a quoted Maude string whose content is the report. No
    stdout scraping, no stdin, no interactive loop anywhere (spec FR-004).
  - The wrapper carries no trailing top-level commands: no `reduce` at load time (which would
    double-execute the suite and pay the parse twice), no residue — the deferred-`q .` residue
    lesson (`.agents/planning/no_new_module_quirk/`) forbids top-level residue in loaded files.
- **Alternatives rejected**: loading `io.maude` verbatim (installs the interactive REPL loop via
  `loop init-munit`, reads stdin — forbidden); a driver that reads the test file via Maude `FILE`
  external objects (blocked by the child's IO disablement; breaks Harold/CI parity); piping commands
  into the `MUnit>` loop (the stdout/stdin hack the user explicitly forbade); parsing the munit file
  in Python like maudec does (re-implements MUnit semantics instead of using the library — maudec
  does it because it *compiles* tests to other languages; we want the actual MUnit engine).

## 3. Test-text escaping

- **Decision**: The skill's script escapes the test file text into a Maude string literal:
  `\` → `\\`, `"` → `\"`, LF (and CRLF/CR) → `\n`, tab → `\t`. Unit-tested.
- **Rationale**: Maude `STRING` string literals accept these escapes; `io.maude` itself builds
  messages with `"\n"` concatenations. Deterministic escaping in the script avoids agent error on
  quoted identifiers, comments, and multiline assertions in test files.

## 4. Report rendering and color markers

- **Decision**: The driver's `runTests` formats the outcome adapted from `io.maude`'s `printUR`
  (`"<N> test cases were executed. <M> failures. <per-assertion detail>"`), **filtering MUnit's
  color marker quids** (`'\r`, `'\g`, `'\!`, `'\o`) from the `UnitResult` info list before
  rendering, so the report the agent reads is clean text.
- **Rationale**: MUnit's per-assertion messages embed ANSI color token quids; they are noise in a
  reduce result (ANSI stripping in `capture.py` only covers captured stdout, not term data).
- **Alternatives rejected**: returning the raw `UnitResult` triple as the step result (renders as
  a QidList soup with color tokens — unreadable); stripping colors in Python (would require tool
  changes — forbidden by scope).

## 5. Skill structure and conventions

- **Decision**: `../skills/munit-testing/` with:
  - `SKILL.md` — Agent-Specs-valid frontmatter (`name`, `description`, `metadata`), when-to-use
    guidance, the full recipe (copy assets → write test → generate wrapper → run via `maude_run` →
    read report), the CI recipe, and troubleshooting (parse errors, unloaded modules, missing
    copies).
  - `references/` — assertion reference (all twelve kinds with semantics), worked examples
    (grounded in the upstream MUnit examples and maudec's `tests/*-test.maude` pattern), and the
    wrapper/CI file formats.
  - `assets/` — `mUnit.maude` (verbatim upstream snapshot), the driver module, and the attribution
    sidecars (per-file provenance + license).
  - `scripts/munit_setup.py` — stdlib-only Python 3 (the agent-skill convention: scripts longer
    than 4 lines of bash must be Python 3): copies the `.maude` assets into the user's project on
    demand and generates the runner wrapper (and CI entry) from a test file.
  - A `README.md` entry in the monorepo `skills/` directory documenting origin, contents, usage —
    the maude-manual/maude-primer precedent; `make validate` (skills-ref) must pass.
- **Rationale**: Follows the monorepo's established skill layout (`../skills/README.md`) and the
  agent-skill conventions (epinoia's `agent-sop-author`); the skill is a knowledge + operational
  hybrid, not a pure SOP — the SOP format does not apply, but the frontmatter/validation tooling
  does.
- **Alternatives rejected**: a purely procedural SOP skill (the content is reference knowledge plus
  one recipe); teaching usage inside the MCP tool descriptions (rejected — bloats tool schema,
  and the skill was always the planned home for MUnit guidance).

## 6. Knowledge content generation

- **Decision**: Run the book-to-skill converter (https://github.com/virgiliojr94/book-to-skill,
  MIT) on a source folder with the MUnit documentation (upstream README, the upstream examples,
  and optionally the WRLA 2018 paper *MUnit: A Unit Framework for Maude*), then curate: keep the
  assertion semantics as paraphrased reference material, discard converter scaffolding that
  duplicates the monorepo skill format, and hand-write the Harold-specific recipe, CI recipe, and
  script. The monorepo README entry records the conversion date and sources, as maude-manual does.
- **Rationale**: book-to-skill accepts "any technical book, document folder, or collection of
  sources" and produced the monorepo's two existing knowledge skills; the converter gets the
  content 80% right, curation aligns it with the Harold workflow and the Agent Skills spec.
- **Licensing note**: MUnit's repo (including its README) is GPLv3. The skill's reference material
  **paraphrases** the documentation (facts, semantics, examples rewritten); any verbatim excerpts
  are attributed in the sidecar. The WRLA paper is a separate published work (Springer); cite, do
  not reproduce.

## 7. harold-mcp bundling and installation

- **Decision**:
  - `Makefile` `skills` target copies **every skill directory** under `../skills/` into
    `src/harold_mcp/skills/` (existing git-ignored, hatchling-`artifacts`-shipped pattern); a new
    monorepo skill ships with zero Makefile changes.
  - `skill_install.py` discovers the bundled skills **dynamically** — the set is whatever the
    packaged `harold_mcp/skills/` tree contains (directories only; no skill name is hard-coded
    anywhere in harold-mcp source). Per-skill install keeps the existing full-refresh semantics;
    an absent or empty packaged tree raises the `make skills` error (setup never succeeds as a
    silent zero-skill install). The `setup` command installs every discovered skill; its
    help/docs update accordingly. Stays stdlib-only (constitution).
  - Unit tests extended: discovery (which subdirectories are found); per-skill install/refresh
    behavior; the absent/empty-tree error; the existing skip-when-absent behavior preserved.
- **Rationale**: The clarify session chose bundling; the maude-manual pipeline (make skills →
  artifacts → wheel/sdist → `harold-mcp setup`) already exists. Dynamic discovery was chosen at
  the checklist first pass (reviewer decision) so FR-006's "no library-specific code" stays
  literal — a hard-coded skill list would itself be library-specific wiring.
- **Alternatives rejected**: monorepo-only distribution (agents would not discover the skill
  through Harold); bundling later (splits the release story for no gain); a hard-coded `SKILLS`
  tuple naming `munit-testing` (rejected — every new skill would need an installer edit, and the
  name in harold-mcp source contradicts FR-006).

## 8. Reference integration test

- **Decision**: Two integration tests under `tests/integration/` (distinct basenames, real
  interpreter):
  1. **Reference example test** — committed fixtures: a realistic module under test, a MUnit test
     file's content inlined in a committed runner wrapper, run through `maude_run` (the
     `FIXTURES_DIR` + absolute-path pattern of `test_maude_run_integration.py`), asserting the
     report's executed/passed/failed counts and per-assertion text. Doubles as the canonical
     worked example.
  2. **Recipe verification test** — runs the skill's `munit_setup.py` against a temporary project
     (module + test file), then runs the generated wrapper through `maude_run`, asserting the same
     outcomes — proving the recipe an agent follows actually works end-to-end.
  The MUnit `.maude` files these tests load come from a **Makefile-copied, git-ignored** directory
  `tests/integration/fixtures/munit_project/munit/` (new prerequisite target copying
  `../skills/munit-testing/assets/*.maude`), as the maintainer specified — single source of truth,
  no duplication. Both tests **skip cleanly** (with a reason naming the missing prerequisite) when
  the monorepo skill or the copied files are absent, preserving green plain checkouts — the
  `test_packaged_skill_source` precedent. `make test` and `make test-integration` depend on the
  copy target.
- **Rationale**: FR-005 (capability stays verified; fixture = reference example); the skip keeps
  the hermetic unit split and sdist-based CI runs green.
- **Alternatives rejected**: committing copies of the MUnit files as fixtures (duplication the
  maintainer explicitly rejected); copying at conftest time (maintainer specified the Makefile test
  target); no recipe-verification test (the wrapper generation would be untested).

## 9. Licensing and attribution

- **Decision**: Epinoia-style attribution, applied to the skill's assets:
  - `assets/mUnit.maude` — **verbatim** upstream copy (ariesco/MUnit master @ `5fa2fd8`, version
    2.0, December 2025, Adrián Riesco; GPLv3), kept byte-identical for diffability against
    upstream, with a `LICENSE`/`NOTICE` sidecar recording provenance.
  - Driver module — a **modified derivative** of `io.maude` (GPLv3): sidecar lists exactly what was
    reused (grammar declarations, report formatting) and what changed (no io loop, no FILE/STD-STREAM,
    `runTests` entry point, color filtering), per the upstream license's modification requirements.
  - A per-file provenance table (repo path | upstream source | status) in the skill's attribution
    notice, monorepo-`skills/README.md` entry, and the full upstream license text shipped with the
    assets.
  - Boundary statement: harold-mcp (GPLv2) distributes the GPLv3 files as separate standalone works
    (mere aggregation — the Maude files are data processed by the interpreter, not linked code);
    the skill's own prose/scripts are original demiourgoi content under the monorepo's license.
- **Rationale**: The user required the epinoia attribution style (`THIRD-PARTY-NOTICES.md` +
  `LICENSES/` + traveling sidecars); sidecars inside `assets/` travel with every copy — into user
  projects and into the wheel (FR-007).
- **Alternatives rejected**: SPDX headers prepended to the upstream files (breaks verbatim
  diffability — epinoia keeps verbatim copies byte-identical and puts attribution in sidecars).

## 10. Quality-gate mapping (constitution)

- No tool, worker, seam, or provider code changes → principles II (server never imports maude),
  III (hermetic calls), IV (read-only tools) are untouched. The skill's script is agent-side
  tooling (not an MCP tool): it writes only the MUnit assets and wrapper the user asked it to
  create, explicitly — consistent with how agent skills operate.
- The installer stays stdlib-only; the script is stdlib-only Python 3; `make check` and `make test`
  must pass; new tests in both `tests/unit/` and `tests/integration/`; docs unchanged unless the
  `setup` CLI help changes (then `docs/modules.md` + knowledge-base refresh after implementation,
  plus CHANGELOG, README tool-list review, version bump — the standing housekeeping).

## 11. Key empirical facts carried forward

- Upstream MUnit: `mUnit.maude` = `UNIT-RESULT` + `AUX` + `MUNIT-COMMAND-PROCESSING` (loads clean,
  standard fmods over prelude modules); `io.maude` = grammar + interactive loop; test file = one
  `munit <module> is <assertions> endu` unit; twelve assertion kinds; `procMUnit(Q, T)` requires
  the named module loaded (else `<0,0,'module 'is 'not 'loaded>`); messages carry color quids.
- maudec precedent: `tests/*-test.maude` naming; munit files parsed outside Maude (maudec
  compiles them away) — corroborates "test file as data", but our design runs the real MUnit engine.
- `maude_run` today already supports everything the recipe needs: one file with sibling-relative
  nested `load`s, module selection, and a `reduce` step returning `str(term)`.
