# Harold agent skills

Validate every skill's frontmatter against the [Agent Skills specification](https://agentskills.io/specification.md) with `make validate` (runs the official `skills-ref` validator for each `*/SKILL.md` in this directory).

## maude-primer

Knowledge base generated from [*Maude 2.0 Primer, Version 1.0*](https://maude.cs.illinois.edu/documentation) (Theodore McCombs, SRI Computer Science Laboratory, August 2003; 137 pp.) via the [book-to-skill](https://github.com/virgiliojr94/book-to-skill.git) converter on 2026-11-09. Technical mode, Docling layout-aware extraction (no fallback).

**Contents**
- `SKILL.md` — 11 core frameworks (module-as-algebra, constructor discipline, equation direction, junk/confusion imports, kinds, state-transition modeling, LOOP-MODE reflection, objects/messages, parameterization lego, meta-level descent functions), chapter index, topic index
- `chapters/` — 8 summaries: ch01 Foundation, ch02 Functional Modules, ch03 System Modules, ch04 Full Maude & Object-Oriented, ch05 Parameterization, ch06 Meta-Programming, ch07 Exercises & Answers, ch08 Appendix inventory
- `glossary.md` (~70 terms), `patterns.md` (17 techniques), `cheatsheet.md` (decision tables + termination/parse smells)
- Total ~113 KB (~28K tokens); files load on demand, so a session only pays for what it opens (SKILL.md ~2.7K unless a chapter is requested).

**Usage**: load `maude-primer` for the core frameworks; ask about a topic (`views`, `kinds`, `search`, `gather`) or a chapter (`ch06`) to pull just that file.

**Origin**: source of truth at `/home/juanrh/systems/maude/manuals/.agents/skills/maude-primer/` (same files copied here); extracted from `/home/juanrh/systems/maude/manuals/maude-primer.pdf`.

**Caveat**: covers Maude 2.0 as of 2003 — verify syntax against `Maude3.5.1-manual.pdf` before running code on a current Maude binary.

## maude-manual

Knowledge base generated from [*Maude Manual (Version 3.5.1)*](https://maude.cs.illinois.edu/documentation) (Clavel, Durán, Eker, Escobar, Lincoln, Martí-Oliet, Meseguer, Rubio & Talcott; SRI International, July 2025; 612 pp.) via the [book-to-skill](https://github.com/virgiliojr94/book-to-skill.git) converter on 2026-11-09. Technical mode, Docling layout-aware extraction (no fallback).

**Contents**
- `SKILL.md` — core frameworks (programs-as-theories; the executability contract: Church-Rosser + termination + coherence; equations vs rules; sorts/kinds/preregularity; module algebra: importation modes, summation, renaming, theories/views/parameterization; the symbolic reasoning stack unification → variants → narrowing; invariant and LTL model checking; reflection with META-LEVEL descent functions; object-oriented desugaring and fair rewriting; strategies; predefined data library), chapter index, topic index
- `chapters/` — 23 summaries: ch01 Introduction, ch02 Using Maude, ch03 Syntax and Basic Parsing, ch04 Functional Modules, ch05 System Modules, ch06 Object-Oriented Modules, ch07 Module Operations, ch08 Predefined Data Modules, ch09 External Objects and IO, ch10 Strategy Language, ch11 Invariants through Search, ch12 LTL Model Checking, ch13 Unification, ch14 Variants, ch15 Narrowing, ch16 SMT Solving, ch17 Reflection & META-LEVEL, ch18 User Interfaces, ch19 Meta-interpreters, ch20 LaTeX Support, ch21 Debugging, ch22 Appendix A (command reference), ch23 Appendix B (grammar)
- `glossary.md` (~60 terms), `patterns.md` (13 design techniques), `cheatsheet.md` (module-kind / execution-command / unification-tier decision tables + smells→probes)
- Total ~273 KB (~70K tokens); files load on demand, so a session only pays for what it opens (SKILL.md ~3.4K unless a chapter is requested).

**Usage**: load `maude-manual` for the core frameworks; ask about a topic (`variant unification`, `coherence`, `dsrewrite`, `erewrite`) or a chapter (`ch07`) to pull just that file. Companion to `maude-primer`: the primer gives the 2.0-era pedagogy, this covers the current 3.5.1 language in full.

**Origin**: source of truth at `/home/juanrh/systems/maude/manuals/.agents/skills/maude-manual/` (same files copied here); extracted from `/home/juanrh/systems/maude/manuals/Maude3.5.1-manual.pdf`.

**Caveat**: chapter files are synthesized summaries, not the manual's text — for exact spellings trust ch22 (Appendix A commands) / ch23 (Appendix B grammar) and grep the PDF for page-level depth they omit. Bibliography and the subject/module/view indexes are not chapter-ified. Docling dropped some cells from Appendix A's wide command tables; ch22 reconstructs those families from the section prose.

## munit-testing

Operational skill for unit testing Maude with [MUnit](https://github.com/ariesco/MUnit) (Adrián Riesco; GPLv3, v2.0, pinned at commit `5fa2fd8`), curated from the upstream README and example suites on 2026-12-17. Not a book conversion: the knowledge content was written against MUnit's documented assertion semantics and its `mUnit.maude` / `io.maude` sources, with worked suites verified end to end.

**Contents**
- `SKILL.md` — the recipe (copy the library, write the test file, run through Harold's `maude_run`, run the same files on CI with plain `maude`), when-to-write-tests guidance, a troubleshooting table for the five failure shapes, and the boundaries (Harold's tools are development-time; plain-Maude CI is the production path; test files are run, not diagnosed)
- `references/assertions.md` — all twelve assertion kinds with MUnit's semantics, examples and failure messages
- `references/running-tests.md` — the runner-wrapper and CI-entry formats, the exact `maude_run` call, how to read the report, the CI-parity guarantee, regeneration
- `references/examples.md` — three worked suites (arithmetic + system module, search with variable patterns, sort discipline and the kind level), all verified under both Harold and plain Maude
- `assets/` — `mUnit.maude` (verbatim upstream snapshot), `munit-driver.maude` (non-interactive driver, GPLv3 derivative of upstream `io.maude`), and the attribution sidecars (`NOTICE.md`, `LICENSE-mUnit.maude`, `LICENSE-munit-driver.maude`, `GPLv3.txt`)
- `scripts/munit_setup.py` — stdlib Python 3: copies `assets/` into `<project>/munit/` and generates the runner wrapper and CI entry

**Usage**: load `munit-testing` when writing, running or debugging unit tests for a Maude module; run `python3 <skill>/scripts/munit_setup.py` from the project to wire it up, then follow the printed `maude_run` call. harold-mcp bundles this skill (see its `make skills` / `harold-mcp setup`) alongside `maude-manual`.

**Caveat**: the driver reuses MUnit's private bubble grammar from `io.maude`, so it is tied to the pinned upstream snapshot; re-vendoring (`mUnit.maude` + driver) is a deliberate change that must refresh `NOTICE.md` and re-run harold-mcp's MUnit integration tests.
