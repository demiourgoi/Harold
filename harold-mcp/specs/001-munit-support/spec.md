# Feature Specification: MUnit Unit-Testing Skill for Harold

**Feature Branch**: `001-munit-support`

**Created**: 2026-12-15

**Status**: Draft

**Input**: User description: "Add support to the `maude_run` tool for running unit tests using the library https://github.com/ariesco/MUnit. For that we'll distribute the required Maude files as part of harold-mcp, and pre-load them automatically. We'll have to research how to use MUnit without the io loop that uses the prompt `MUnit>` that is described on the MUnit README. Do not try to hack this using stdout/stdin redirection, but choose a proper and simple non-interactive solution. Do an attribution of the origin of the MUnit Maude modules in the style of /home/juanrh/git/demiourgoi/epinoia. The description of the `maude_run` tool should specify that the MUnit library for unit testing is preloaded, but do not overdo it, as in a separate change we'll create a new agent skill similar to ../skills/maude-manual that provides instructions for using MUnit. Why do this? Coding agents like to write unit tests, so we want them to be able to write unit tests when developing Maude code with Harold. See example unit tests using MUnit on https://github.com/ariesco/MUnit/tree/master/examples and on https://github.com/fadoss/maudec/tree/main/tests."

## Clarifications

### Session 2026-12-15

- Q: Should we replace the transparent tool-integrated MUnit preload with the skill-based design (agent skill with MUnit assets copied into the user's project, non-interactive runner instructions, no hidden loading)? → A: Yes — pivot to the skill-based design, and additionally keep a reference integration test in harold-mcp: the Makefile test target copies the same MUnit Maude files used in the skill (git-ignored to avoid duplication) so the suite verifies that `maude_run` can run MUnit tests and provides a reference example of using MUnit with Harold.
  - Rationale recorded: a hidden preload makes dev-time behavior diverge from CI behavior in an ecosystem with no dependency management; the skill-based design keeps Harold's tools library-agnostic and the user's project self-contained.
- Q: Should harold-mcp bundle and install the munit-testing skill the same way it bundles maude-manual, or should the skill live only in the monorepo? → A: Bundle in harold-mcp — follow the maude-manual precedent: the build copies the skill into the package, the wheel/sdist ships it, and `harold-mcp setup` installs the set of bundled skills.
- Plan-phase amendment (2026-12-15, `/speckit-plan`): the User Story 4 scenario for invalid test content and the new FR-010 were corrected to the skill-based design's actual behavior — invalid test content surfaces as a driver-level error report (data), because the test text reaches the engine as a string; the tool's per-step parse-failure outcome applies only to the wrapper file and step term. The pre-pivot wording promised a tool-level per-step parse error, which only the abandoned tool-integrated design could produce.
- Checklist-pass amendment (2026-12-15, `/speckit-checklist` first pass): added FR-011 — the report-content and failures-are-data requirement (counts, per-assertion messages, color markers removed; a failing suite completes and reports every outcome) had survived only in User Story 1 scenarios, one edge case, and SC-005 after the clarify rewrite, with no functional requirement stating it.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Write and run MUnit tests through Harold (Priority: P1)

A coding agent developing a Maude module with Harold wants unit tests, as it would write them in any other language. The `munit-testing` agent skill teaches it the MUnit way: the test-file syntax (`munit <module> is <assertions> endu`), the documented assertion kinds, and a recipe to run those tests non-interactively through `maude_run` — including generated runner wrappers that make the run simple and robust. The agent writes the test file, follows the recipe, calls `maude_run`, and reads the outcome: how many test cases passed, how many failed, and the per-assertion messages. No interactive session, no prompt loop, no stdio tricks.

**Why this priority**: This is the feature's entire reason to exist: coding agents write unit tests, and until now they have had no way to run them in Maude. Everything else exists to make this story reliable and honest.

**Independent Test**: Write a module plus a MUnit test file (modeled on the upstream examples, e.g. `munit FOO+ is assertEqual(3, add(1, 2)) assertTrue(even(8)) endu`), follow the skill's recipe, and verify the `maude_run` result reports the assertions' expected outcomes. Delivers standalone value even with no other story implemented.

**Acceptance Scenarios**:

1. **Given** a Maude project whose module under test is loaded in the session, and a test file containing `munit FOO+ is assertTrue(even(8)) endu` run per the skill's recipe, **When** the agent calls `maude_run`, **Then** the result reports the test run: one assertion executed, one passed, zero failed, with the assertion's detail message.
2. **Given** a test file whose assertions include a failing one (`assertTrue(even(7))`), **When** the run executes, **Then** the outcome names the failure count, the failing assertion, and what the term reduced to — and the run itself completes normally, so the agent can iterate.
3. **Given** a test file with several assertions of different kinds (e.g. `assertEqual`, `hasSolution`), **When** the run executes, **Then** every assertion is accounted for — an individual assertion failing does not stop the suite.

---

### User Story 2 - The project runs the same tests on CI (Priority: P1)

The tests the agent writes in Harold are not Harold-only. Because the skill's copy step puts the MUnit library files and the driver module into the user's project itself — explicitly and visibly — the project is self-contained: a CI job with plain Maude runs the same test files and reports the same outcomes, with no Harold present. What works at the agent's desk works on CI; nothing is silently available only inside Harold.

**Why this priority**: Harold's tools are bounded development-time tools, and Maude has no dependency management. Hidden availability would let the user believe their project is CI-ready when it is not. CI parity is the property that makes the feature honest.

**Independent Test**: Take a project set up by the skill (MUnit files copied in, tests written, runner wrapper generated), run the tests once through `maude_run` and once with a plain Maude invocation as a CI job would, and verify both report the same results.

**Acceptance Scenarios**:

1. **Given** a project where the skill's copy step has placed the MUnit library and driver module, **When** the tests run, **Then** everything the tests need is inside the project — no Harold-specific state, no hidden library, no environment outside the project.
2. **Given** the same project, **When** a CI job runs the tests with plain Maude, **Then** the outcomes match the Harold run.
3. **Given** any `maude_run` or `maude_program_diagnostics` call, **When** it runs, **Then** the tools behave exactly as before this feature: no preloading, no new commands, no MUnit-specific behavior hidden inside the tools.

---

### User Story 3 - The skill gives correct, usable MUnit knowledge (Priority: P2)

The skill is not a pointer to upstream docs; it is a working knowledge base for the agent: the full assertion vocabulary with semantics, when to use each kind, worked examples based on the upstream MUnit examples and maudec's test suites, and the non-interactive runner recipe with its generated runner wrappers. An agent that has never seen Maude testing can, from the skill alone, write and run a correct suite.

**Why this priority**: The runtime pieces (assets, script) are worthless if the agent uses them wrong; the knowledge content is what closes the loop. It is P2 because Stories 1-2 can be demonstrated with hand-written instructions during development.

**Independent Test**: Give an agent the skill and a module to test; have it produce a test file and runner setup without consulting any other source; verify the suite runs and reports correctly.

**Acceptance Scenarios**:

1. **Given** an agent with the skill loaded, **When** it writes a test file, **Then** the syntax and assertion kinds follow MUnit's documented semantics (the twelve documented kinds, including `assertSort`, `assertReachable`, `hasSolution`, `noSolution`).
2. **Given** an agent with the skill loaded, **When** it sets up the runner, **Then** it follows the skill's recipe rather than inventing an interactive or stdio-driven approach.
3. **Given** a question about an assertion's meaning, **When** the agent answers from the skill, **Then** its answer matches upstream MUnit's documented behavior.

---

### User Story 4 - Broken test inputs fail clearly (Priority: P2)

When something is wrong — the test file is not valid MUnit syntax, the `munit` header names a module the session did not load, the copied library files are missing — the agent gets a clear, categorized failure from the existing tools and the skill's troubleshooting guidance, so it knows whether to fix its test file, its module file, its module reference, or its project setup.

**Why this priority**: Broken inputs are inevitable when an agent writes its first suite; clear categories keep the iteration loop short, and they come almost free from the unchanged tool semantics.

**Independent Test**: Run a suite with, in turn, garbage in the test text, a test naming a never-defined module, and a project missing the copied library files; verify each failure is distinct and attributable.

**Acceptance Scenarios**:

1. **Given** a run whose test content is not a valid `munit <module> is <assertions> endu` unit, **When** the run executes, **Then** the result is a clear error report naming the parse problem — reported data, not an exception.
2. **Given** a valid test unit whose header names a module the session did not load, **When** the run executes, **Then** the result names that module as the problem.
3. **Given** a project where the library files were not copied (or were removed), **When** the agent follows the skill's guidance, **Then** it can diagnose the missing dependency and repair it with the skill's copy step.

---

### User Story 5 - `maude_run`'s MUnit capability stays verified and exemplified (Priority: P2)

Harold's own test suite grows reference integration tests: the Makefile copies the same MUnit Maude files the skill ships (git-ignored, so no duplication) into the test tree, and the suite runs a realistic module + MUnit test through `maude_run` and asserts the outcomes. If a future change to `maude_run` breaks non-interactive MUnit runs, the suite fails; meanwhile, the fixture doubles as the canonical example of using MUnit with Harold.

**Why this priority**: It is the guard rail for everything above, and it prevents silent drift between the skill's recipe and the tool's behavior. It can land after the skill itself, so P2.

**Independent Test**: Run harold-mcp's test target; the MUnit integration tests copy the skill's files and pass, and their fixtures read as worked examples.

**Acceptance Scenarios**:

1. **Given** harold-mcp's repository, **When** its test target runs, **Then** the MUnit integration tests execute `maude_run` against a real MUnit suite and assert the expected pass/fail outcomes.
2. **Given** the skill's asset files, **When** the test target prepares, **Then** the MUnit files used by the test are copies of the skill's own assets (single source of truth; the copies are git-ignored).
3. **Given** a regression that breaks non-interactive MUnit runs, **When** the suite runs, **Then** the reference test fails, naming the broken capability.

---

### User Story 6 - Redistribute with visible MUnit provenance (Priority: P3)

A reviewer or redistributor — of Harold, of the skill, or of a user project that copied the MUnit files — can see exactly what the MUnit files are, where they came from (project, author, version/commit), under which license, verbatim or modified, and where the full license text lives. The attribution travels with the files wherever they are copied, and Harold's own code remains clearly under its own license.

**Why this priority**: A release gate rather than primary user value — the skill must not ship without it — but it is built and verified independently of the runtime behavior.

**Independent Test**: Inspect the skill directory: locate the per-file provenance (source, verbatim/derivative status), the license sidecars, and the full license text; copy the skill's assets into a scratch project and verify the attribution arrives with them.

**Acceptance Scenarios**:

1. **Given** the skill directory, **When** a reviewer inspects it, **Then** they find a provenance notice stating the upstream project and author, the license, and each file's status (verbatim copy or documented derivative).
2. **Given** the skill's assets copied into a user project, **When** the copy is inspected, **Then** the license information and provenance travel along with the MUnit files.
3. **Given** any adaptation of upstream files the skill includes, **When** the reviewer reads the notice, **Then** the modifications are described, satisfying the upstream license's requirements for modified versions.
4. **Given** a fresh environment with a published harold-mcp distribution, **When** the setup command runs, **Then** the bundled skills install and the MUnit assets arrive together with their attribution.

### Edge Cases

- Test content containing characters that need escaping (quotes, backslashes, newlines in assertions): the skill's wrapper-generation recipe must produce a correct runner regardless of the test text.
- An assertion that is valid MUnit syntax but references operators absent from the module under test: reported as a failed test case with MUnit's no-parse message, not a tool error.
- A `munit` header naming a module that exists but cannot serve as the evaluation context (e.g. a theory module): a clear error naming the module.
- A search-based assertion (`hasSolution`/`noSolution`/`assertReachable` unbounded) whose search diverges: the run surfaces the tool's existing timeout failure; it can never hang.
- An empty assertion list (`munit M is endu`): zero executed, zero failed — not an error.
- MUnit messages containing color markers: the outcome the agent reads is clean text with markers removed.
- Multiple test files in one session: the skill's recipe keeps each suite's report separate and identifiable.
- Diagnosing a raw MUnit test file with `maude_program_diagnostics`: a parse error is expected (test files are run, not diagnosed); the skill says so explicitly.
- A project directory where the copy step cannot write (read-only tree): a clear error, not a partial copy.
- An outdated vendored snapshot: the skill documents the upstream version it ships; updating is a deliberate re-vendoring that refreshes the attribution.
- A distribution built without the skill-copy step: the setup command must fail with its existing clear error naming the missing build step, not install a half skill set.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Harold MUST provide an agent skill named `munit-testing` that teaches coding agents to use MUnit with Harold: the MUnit test-file syntax and all twelve documented assertion kinds with their upstream semantics, guidance on when to write tests, a recipe to run test files non-interactively through `maude_run` (using generated runner wrappers where they simplify the run), and guidance to run the same tests on CI with plain Maude.
- **FR-002**: The skill's assets MUST include the MUnit library Maude files (a pinned, documented upstream snapshot) and the driver module the non-interactive recipe needs.
- **FR-003**: The skill MUST include a script that copies the MUnit library and driver module into the user's project directory on demand; the copy MUST be explicit and user-visible (the project must remain self-contained and CI-portable, with no Harold-only or hidden dependencies).
- **FR-004**: The skill's non-interactive recipe MUST work identically inside Harold — where `maude_run` runs on a fresh interpreter with Maude file access disabled inside the call — and under plain Maude on CI; it MUST NOT rely on interactive prompts, reading standard input, or scraping interpreter output.
- **FR-005**: harold-mcp's test suite MUST include reference integration tests verifying that `maude_run` executes MUnit test files correctly (a realistic module under test with passing and failing assertions plus a search case, a MUnit test file, and the skill's runner recipe), and the MUnit files used by those tests MUST be copies of the skill's own asset files, produced by the test target from the skill directory and git-ignored in harold-mcp (single source of truth, no duplication).
- **FR-006**: `maude_run` and `maude_program_diagnostics` MUST NOT change behavior: no MUnit preloading, no new commands, no library-specific code; Harold's tools stay library-agnostic, and the only harold-mcp-side additions are the reference integration tests and the skill's distribution wiring.
- **FR-007**: The vendored MUnit files and any derivatives MUST carry attribution in the project's established third-party style: a provenance notice stating the upstream project, author, and license; a per-file status table (verbatim copy or documented derivative with its modifications stated); the full upstream license text; and license sidecars that travel with the files wherever the skill's assets are copied.
- **FR-008**: The skill MUST follow the monorepo's agent-skill conventions: valid Agent Skills frontmatter (the monorepo's skill validation must pass), a documented entry in the monorepo skills README describing origin, contents, and usage, and content grounded in the upstream MUnit documentation and the upstream example suites (MUnit examples and maudec's tests).
- **FR-009**: harold-mcp MUST bundle the skill the way it bundles maude-manual: the build copies the skill into the package, the published wheel and sdist ship it together with its attribution, and the setup command installs the set of bundled skills (so a fresh `harold-mcp setup` delivers both the manual and the MUnit skill).
- **FR-010**: Broken test inputs MUST be reported data with clear attribution: test content that is not a valid single `munit <module> is <assertions> endu` unit yields an error report naming the parse problem; a `munit` header naming a module the session did not load yields a report naming that module; an assertion that does not parse in the module under test is a failed test case with a no-parse message. None of these abort the suite's remaining assertions or raise tool errors; a malformed wrapper file or step term keeps the tool's existing load-failure and per-step parse-failure outcomes.
- **FR-011**: A test run's outcome MUST be a readable report delivered as the run's result data: the counts of test cases executed, passed, and failed, and a per-assertion message for each outcome, with MUnit's color markers removed. Assertion failures are part of the report, not error conditions: a suite containing failing assertions completes and reports every assertion's outcome.

### Key Entities

- **MUnit test file**: a file containing exactly one `munit <module> is <assertions> endu` unit, in MUnit's documented syntax; the header names the module under test, which must be among the modules the session loads.
- **Assertion**: one of MUnit's twelve documented test kinds, evaluated in the named module's context; it passes or fails, with a readable message recording the outcome; failures are reported data, never exceptions.
- **Runner wrapper**: the Maude file(s) the skill's recipe generates in the user's project — loading the module under test and the MUnit library, carrying the test content, and invoking the driver (which in turn invokes the MUnit engine) non-interactively.
- **The `munit-testing` skill**: an agent skill (knowledge content, MUnit library assets, provenance notices, and the copy script) that lives in the Harold monorepo's skills directory.
- **Reference integration test**: harold-mcp's test-suite entry that exercises the MUnit flow through `maude_run` using the skill's own asset files.
- **Vendored MUnit snapshot**: the pinned upstream release the skill distributes, together with the attribution artifacts identifying its origin, license, and modification status.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An agent with the skill and Harold goes from a written module and test file to a complete pass/fail outcome in a single `maude_run` session, with no interactive step — verified against test files modeled on the upstream examples.
- **SC-002**: A project set up by the skill runs the identical test files with plain Maude (as CI would) and reports the identical outcomes; the project contains everything the tests need.
- **SC-003**: harold-mcp's existing quality gates pass with no behavior change in its tools, and the new reference MUnit integration tests pass as part of the suite.
- **SC-004**: Anyone receiving the skill's assets — from the monorepo, a Harold distribution, or a user project — can verify MUnit provenance, license, and modification status from the files alone.
- **SC-005**: The skill passes the monorepo's skill validation, and the outcome an agent reads is clean, per-assertion readable text (pass/fail counts and messages, no stray formatting artifacts).
- **SC-006**: No test input can hang a run: MUnit test runs stay inside `maude_run`'s existing per-call timeout and size caps, with divergent executions surfacing as the existing timeout failure.
- **SC-007**: A fresh run of the setup command in a clean environment installs the full set of bundled skills — the Maude manual and the MUnit skill with its assets and attribution — verified by inspecting the installed tree.

## Assumptions

- The skill lives in the Harold monorepo's skills directory (`../skills/munit-testing`), following the maude-manual/maude-primer precedent, and harold-mcp bundles and installs it alongside maude-manual; its knowledge content starts from a book-to-skill conversion of the MUnit documentation and upstream example suites (MUnit examples and maudec's tests), then is curated for the Harold workflow.
- `maude_run` and `maude_program_diagnostics` are unchanged by this feature; all MUnit knowledge moves into the skill, and the harold-mcp-side work is the reference integration test plus the skill's bundling and setup wiring.
- The non-interactive mechanism inlines the test content into the runner wrapper (Maude file access is disabled inside Harold's calls, so the runner cannot read the test file there); the same wrapper runs unchanged on CI, preserving parity. No interactive `MUnit>` loop, no stdin/stdout driving, anywhere.
- The vendored snapshot is upstream MUnit master at commit `5fa2fd8` (version 2.0, December 2025) under GPLv3; the driver module derived from upstream remains GPLv3 with its modifications documented; Harold (GPLv2) distributes them as separate standalone works with the boundaries stated in the attribution.
- A test file contains exactly one `munit` unit, and its header names a module loaded by the session — the pattern of the upstream examples and maudec's suites.
- Diagnosing a raw MUnit test file yields a parse error by design (it is not standard Maude); the skill teaches that test files are run, not diagnosed.
- Post-implementation housekeeping (knowledge-base refresh, `CHANGELOG.md` entry, `README.md` review, version-bump suggestion) follows the project's standing recommendations and is not part of this spec's requirements.
