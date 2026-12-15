# Feature Specification: MUnit Unit-Testing Support for `maude_run`

**Feature Branch**: `feat/munit`

**Created**: 2026-12-15

**Status**: Draft

**Input**: User description: "Add support to the `maude_run` tool for running unit tests using the library https://github.com/ariesco/MUnit. For that we'll distribute the required Maude files as part of harold-mcp, and pre-load them automatically. We'll have to research how to use MUnit without the io loop that uses the prompt `MUnit>` that is described on the MUnit README. Do not try to hack this using stdout/stdin redirection, but choose a proper and simple non-interactive solution. Do an attribution of the origin of the MUnit Maude modules in the style of /home/juanrh/git/demiourgoi/epinoia. The description of the `maude_run` tool should specify that the MUnit library for unit testing is preloaded, but do not overdo it, as in a separate change we'll create a new agent skill similar to ../skills/maude-manual that provides instructions for using MUnit. Why do this? Coding agents like to write unit tests, so we want them to be able to write unit tests when developing Maude code with Harold. See example unit tests using MUnit on https://github.com/ariesco/MUnit/tree/master/examples and on https://github.com/fadoss/maudec/tree/main/tests."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Run a MUnit test suite against a module under development (Priority: P1)

A coding agent is developing a Maude module with Harold. Following the practice it knows from other languages, it writes a unit-test file in MUnit's documented syntax — a single `munit <module> is <assertions> endu` unit naming the module under test — and asks `maude_run` to execute it. The tool loads the module file, runs the test file's assertions, and returns a report: how many test cases ran, how many passed, how many failed, and a readable message for each assertion. The agent never leaves its editor or starts an interactive session; testing is one tool call, the same way `reduce` and `search` are.

**Why this priority**: This is the feature's entire reason to exist: coding agents write unit tests, and until now they have had no way to run them in Maude. Everything else exists to make this story safe and frictionless.

**Independent Test**: Write a module plus a MUnit test file (modeled on the upstream examples, e.g. `munit FOO+ is assertEqual(3, add(1, 2)) assertTrue(even(8)) endu`), call `maude_run` with both, and verify the returned report matches the assertions' expected outcomes. Delivers standalone value even with no other story implemented.

**Acceptance Scenarios**:

1. **Given** a loadable Maude file defining module `FOO+` and a test file containing `munit FOO+ is assertTrue(even(8)) endu`, **When** the client calls `maude_run` naming the module file and the test file, **Then** the result reports the test run: one assertion executed, one passed, zero failed, with the passing assertion's detail message.
2. **Given** the same session and a test file whose assertions include a failing one (`assertTrue(even(7))`), **When** the test run executes, **Then** the report shows the failure count, the failing assertion's name, and a message stating what the term reduced to.
3. **Given** a test file with several assertions of different kinds (e.g. `assertEqual`, `hasSolution`), **When** the run executes, **Then** every assertion appears in the outcome — a run is not stopped early by an individual assertion failing.

---

### User Story 2 - Use MUnit with zero setup (Priority: P1)

The agent writes the test file and simply runs it. It does not load MUnit first, does not know where the MUnit files live, does not pass any option, and does not care that every call runs on a fresh interpreter. The MUnit library that Harold distributes is preloaded automatically in every `maude_run` session, so a test file written per MUnit's public documentation works on the first call, and plain sessions that never mention MUnit behave exactly as they did before.

**Why this priority**: Setup steps are where coding agents fail. Preloading makes the feature usable by default and keeps MUnit consistent with Harold's stateless, one-call model (no paths to remember, no state to warm).

**Independent Test**: Take the previous story's test file and run it in a brand-new `maude_run` call with no MUnit-related preparation whatsoever; it must succeed. Also run a MUnit-free session (module plus ordinary steps) and verify nothing about its result changed.

**Acceptance Scenarios**:

1. **Given** a fresh client with no prior calls, **When** `maude_run` is called with a module file and a MUnit test file, **Then** the tests execute without the client naming, loading, or locating the MUnit library in any way.
2. **Given** any `maude_run` call that uses only the existing step kinds (no tests), **When** the call runs, **Then** its behavior, results, warnings, and error vocabulary are unchanged from before this feature.

---

### User Story 3 - Diagnose failures and iterate (Priority: P2)

When assertions fail, the agent needs to fix the code, not fight the tool. A failing test suite is reported information — the run completes and the report names each failing assertion with the reason (what the term reduced to, why the search found no solution, that the assertion text did not parse). The agent reads the report, edits the module or the test, and calls again. No failure inside a test file leaves the agent with an opaque crash.

**Why this priority**: The report is what the agent actually consumes; without pass/fail-as-data the loop of write-test, run, fix, re-run does not close. It is P2 rather than P1 only because a passing suite (Story 1) already delivers value.

**Independent Test**: Run a suite with mixed passing and failing assertions, including one whose text does not parse in the module under test; verify the report contains per-assertion outcomes and messages for all of them.

**Acceptance Scenarios**:

1. **Given** a test file where one assertion fails and others pass, **When** the run executes, **Then** the result is a normal successful tool result (not an error) whose report distinguishes passed from failed assertions with counts and per-assertion messages.
2. **Given** an assertion whose text cannot be parsed in the module under test, **When** the run executes, **Then** that assertion is reported as a failed test case with a message identifying the unparseable text (mirroring MUnit's own treatment), and the remaining assertions still run.
3. **Given** a report from a failed suite, **When** the agent fixes the module and calls again, **Then** the new report reflects the fix — the tool keeps no state between calls.

---

### User Story 4 - Get clear errors for broken test inputs (Priority: P2)

Some problems are not assertion outcomes but input errors, and the agent needs them named precisely: a test file that is missing or unreadable; a test file that is not a valid `munit ... endu` unit; a test file naming a module the session never loaded. These produce the tool's existing error vocabulary — input errors and per-step parse failures — so the agent immediately knows whether to fix its test file, its module file, or its test's module reference.

**Why this priority**: Broken inputs are inevitable when an agent writes its first test file; clear categories keep the iteration loop short. It rides on the machinery of the earlier stories.

**Independent Test**: Call `maude_run` with, in turn, a nonexistent test file, a test file containing garbage instead of a `munit` unit, and a test naming a never-defined module; verify each returns a distinct, correctly-categorized error.

**Acceptance Scenarios**:

1. **Given** a call whose test-file path does not exist or cannot be read, **When** the call runs, **Then** it fails as a whole-call input error, consistent with the tool's existing missing-input behavior.
2. **Given** a test file whose contents are not a valid single `munit <module> is ... endu` unit, **When** the test step executes, **Then** the step outcome is a parse failure and the run stops there, consistent with how other steps stop on per-step failures.
3. **Given** a valid test file whose `munit` header names a module that the session did not load, **When** the test step executes, **Then** the call reports a clear error naming that module, consistent with the tool's existing undefined-module error.

---

### User Story 5 - Redistribute Harold with visible MUnit provenance (Priority: P3)

A packager or compliance reviewer — or any user who wants to know what is inside the distribution — can see, without leaving the package or its repository, exactly which MUnit files Harold ships, where they came from (project, author, version/commit), under which license, whether they are verbatim or modified, and where the full license text lives. The attribution travels with the distributed files, so the obligations are met wherever the files are copied, and the project's own code remains clearly its own license.

**Why this priority**: It is a release gate, not the primary user value — the feature must not ship publicly without it — but it can be built and verified independently of the runtime behavior.

**Independent Test**: Inspect the repository and the built distribution: locate the third-party notices entry for MUnit, the full license text, and the per-file provenance (source, verbatim/derivative status), including a sidecar notice that ships inside the distribution next to the files it covers.

**Acceptance Scenarios**:

1. **Given** the repository after this feature, **When** a reviewer reads the third-party notices, **Then** they find a MUnit section stating the upstream project and author, the license, and a table mapping each distributed file to its upstream source and its status (verbatim copy or documented derivative).
2. **Given** the published distribution (wheel/sdist), **When** it is unpacked anywhere, **Then** the MUnit files are present together with their license information and provenance notice.
3. **Given** any adaptation Harold had to make to upstream files, **When** the reviewer reads the notice, **Then** the modifications are described, satisfying the upstream license's requirements for modified versions.

### Edge Cases

- A test file with an empty assertion list (`munit M is endu`): the run reports zero executed, zero failed — not an error.
- A search-based assertion (`hasSolution`/`noSolution`/`assertReachable` with an unbounded bound) whose search diverges: the run surfaces the tool's existing timeout failure; it can never hang the server.
- An assertion that is valid MUnit syntax but references operators absent from the module under test: reported as a failed test case with MUnit's no-parse message, not a tool error.
- A `munit` header naming a module that exists but cannot be selected as the context for evaluation (e.g. a theory module): a clear error naming the module, consistent with existing module-selection errors.
- An oversized test file or an oversized test report: the tool's existing input and output caps apply.
- Assertion messages containing MUnit's color markers: the report presents clean readable text with the markers removed.
- Several test files in one session (multiple test steps): each test step yields its own report, in step order.
- Concurrent `maude_run` calls, some running tests: admission control, isolation, and per-call budgets are unchanged; a test call is just a call.
- A broken installation where the distributed MUnit files are missing: the failure is a clear, attributable error — never a silent fallback or a crash without diagnosis.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `maude_run` MUST execute MUnit test files: given a loadable module file already part of the session, the tool MUST accept a separate test file written in MUnit's documented unit syntax (`munit <module> is <assertions> endu`) and MUST run the file's assertions with the named module as their evaluation context.
- **FR-002**: The MUnit library MUST be preloaded automatically in every `maude_run` session; the client MUST NOT need to load it, locate it, name it, or pass any option to use it, and calls that never use tests MUST behave exactly as before the feature.
- **FR-003**: All assertion kinds documented by MUnit MUST be supported with upstream MUnit semantics: `assertTrue`, `assertFalse`, `assertTrueMsg`, `assertEqual`, `assertDifferent`, `assertSort`, `assertLeqSort`, `assertNoSort`, `assertReachable`, `assertReachableBnd`, `hasSolution`, and `noSolution`.
- **FR-004**: A test run MUST return a structured report as tool-result data: the number of test cases executed, the number passed, the number failed, and a readable per-assertion message for each outcome, with MUnit's color markers removed.
- **FR-005**: Assertion failures MUST be reported data, not tool errors: a suite with failing (or unparseable) assertions completes and reports every assertion's outcome; the run is not aborted by an individual assertion failing.
- **FR-006**: A test file that is not a valid single `munit <module> is <assertions> endu` unit MUST produce the tool's per-step parse-failure outcome, stopping the run at that step, consistent with existing per-step failure semantics.
- **FR-007**: A missing or unreadable test file MUST produce the tool's whole-call input error, and a `munit` header naming a module the session did not load MUST produce a clear error naming that module — both consistent with the tool's existing error vocabulary for missing inputs and undefined modules.
- **FR-008**: Test execution MUST be non-interactive: no prompts, no reading of standard input, no scraping of interpreter output; outcomes MUST be obtained as data from the MUnit engine, not parsed from a transcript.
- **FR-009**: Running tests MUST NOT require enabling interpreter access to files, directories, or processes; the safety posture of `maude_run` (read-only profile, interpreter IO disabled inside the call) MUST be unchanged, with the tool itself reading the test file.
- **FR-010**: Test runs MUST stay inside the tool's existing per-call time budget and input/output size caps; a divergent test (e.g. an unbounded search assertion) MUST surface as the existing timeout failure rather than an unbounded wait.
- **FR-011**: The distributed MUnit files MUST ship inside the published package (wheel and sdist) together with their attribution: a third-party notice entry stating the upstream project, author, and license; a per-file table mapping each distributed file to its upstream source and its status (verbatim copy or derivative); the full license text; and a license/provenance sidecar that travels with the distributed files — in the project's established third-party-attribution style.
- **FR-012**: Vendored upstream MUnit files MUST be kept unmodified wherever possible; where an adaptation is necessary, it MUST be distributed as a documented derivative whose modifications are described in the attribution (satisfying the upstream license's requirements for modified versions).
- **FR-013**: The `maude_run` tool description MUST state, briefly, that the MUnit unit-testing library is preloaded — without a usage tutorial, which belongs to the separately planned MUnit agent skill.

### Key Entities

- **MUnit test file**: a file containing exactly one `munit <module> is <assertions> endu` unit, in MUnit's documented syntax; the header names the module under test, which must be among the modules the session loaded.
- **Assertion**: one MUnit test case of a documented kind, evaluated in the named module's context; it passes or fails, with a human-readable message recording the outcome.
- **Test report**: the structured result of one test file's execution — counts of executed, passed, and failed test cases plus per-assertion messages; failing assertions are part of the report, not error conditions.
- **Vendored MUnit library**: the third-party Maude files Harold distributes for this feature, together with the attribution artifacts that identify their upstream origin, license, and modification status.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An agent can go from a written module and MUnit test file to a complete test report in a single `maude_run` call, with zero MUnit-specific setup steps (no loads, paths, or options) — verified against the upstream MUnit examples' style of test files.
- **SC-002**: For any test run, the client receives executed/passed/failed counts plus per-assertion detail as structured data; a suite containing failures still completes and reports every outcome, enabling a fix-and-rerun loop.
- **SC-003**: Non-test behavior is unaffected: the project's existing quality gates pass with no regressions in `maude_run` behavior, results, warnings, or error categories for MUnit-free calls.
- **SC-004**: Anyone redistributing the published package can verify MUnit provenance, license, and modification status from the repository and the distribution alone, without consulting external sources.
- **SC-005**: No test input can hang a call: every test run is bounded by the existing per-call timeout and size caps, with divergent executions surfacing as the existing timeout failure.
- **SC-006**: A client reading the `maude_run` description learns in one brief sentence that the MUnit unit-testing library is preloaded — and no more than that.

## Assumptions

- Scope is `maude_run` only; `maude_program_diagnostics` is unchanged. A MUnit test file is not standard Maude source and is not expected to be diagnosable as one.
- The MUnit agent skill (usage instructions for coding agents, like the maude-manual skill) is planned as a separate change and is out of scope here; this feature only preloads the library, runs test files, and mentions the preload in the tool description.
- The vendored snapshot is upstream MUnit master at commit `5fa2fd8` (version 2.0, December 2025) under GPLv3; updates to it are deliberate re-vendoring decisions that refresh the attribution.
- Harold (GPLv2) distributes the GPLv3 MUnit Maude files as separate standalone works; any Harold-authored glue derived from upstream remains GPLv3 with its modifications documented, and the attribution states these license boundaries.
- MUnit's interactive io loop (the `MUnit>` prompt) is intentionally neither used nor distributed; only the pieces needed for non-interactive execution are.
- A test file contains exactly one `munit` unit, and its header names a module loaded by the session's own file — the pattern of the upstream examples and of maudec's test suites.
- Tests run in the existing fresh per-call interpreter with the existing admission control; the feature introduces no persistent interpreter state.
- Post-implementation housekeeping (knowledge-base refresh, `CHANGELOG.md` entry, `README.md` review, version-bump suggestion) follows the project's standing recommendations and is not part of this spec's requirements.
