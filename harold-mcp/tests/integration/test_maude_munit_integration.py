"""Integration test: the reference MUnit suite runs through `maude_run`.

This is the canonical worked example of using MUnit with Harold. The MUnit library
and driver it loads are the skill's own assets, copied next to the fixture by
`make munit-fixtures` (git-ignored, so there is a single source of truth). In a
plain checkout without the Harold monorepo the copy is absent and the test skips.

Calls go directly to the tool function with an explicit executor and settings
(FastMCP dependency defaults are not resolved on direct calls), like the other
integration tests.
"""

import re
from collections.abc import Iterator
from pathlib import Path

import pytest

from harold_mcp.maude import MaudeExecutor
from harold_mcp.server.tools.interpreter import MaudeRunResult, ReduceStep, maude_run
from harold_mcp.settings import Settings

PROJECT_DIR = Path(__file__).parent / "fixtures" / "munit_project"
ASSETS_DIR = PROJECT_DIR / "munit"
WRAPPER = PROJECT_DIR / "run-counter-test.maude"
MODULE = "COUNTER-TEST-RUN"
CONTENT_CONSTANT = "counterTest"


@pytest.fixture(scope="module")
def environment() -> Iterator[tuple[MaudeExecutor, Settings]]:
    settings = Settings(maude_workers=1)
    executor = MaudeExecutor(settings=settings)
    executor.start(settings.diagnostics_timeout_secs)
    try:
        yield executor, settings
    finally:
        executor.shutdown()


def _require_copied_assets() -> None:
    if not (ASSETS_DIR / "mUnit.maude").is_file():
        pytest.skip("MUnit assets absent from the fixtures; run `make munit-fixtures` (needs the monorepo skills/)")
    if not WRAPPER.is_file():  # pragma: no cover - the fixtures are committed
        pytest.skip("the reference runner wrapper is missing")


@pytest.fixture(scope="module")
def result(environment: tuple[MaudeExecutor, Settings]) -> MaudeRunResult:
    _require_copied_assets()
    executor, settings = environment
    return maude_run(
        str(WRAPPER),
        MODULE,
        [ReduceStep(command="reduce", term=f"runTests({CONTENT_CONSTANT})")],
        executor=executor,
        settings=settings,
    )


@pytest.fixture(scope="module")
def report(result: MaudeRunResult) -> str:
    """The report text, unwrapped from the Maude string literal the step returns."""
    assert result.completed is True
    outcome = result.steps[0]
    assert outcome.status == "ok"
    assert outcome.term is not None
    assert outcome.term.startswith('"') and outcome.term.endswith('"')
    return outcome.term


def test_the_run_loads_cleanly_and_completes(result: MaudeRunResult) -> None:
    assert result.path == str(WRAPPER.resolve())
    assert result.module == MODULE
    assert result.load.warnings == []
    assert result.completed is True
    assert len(result.steps) == 1
    assert result.steps[0].command == "reduce"


def test_the_report_counts_match_the_suite(report: str) -> None:
    executed = re.search(r"(\d+) test cases were executed\.", report)
    failed = re.search(r"(\d+) failures\.", report)
    assert executed is not None
    assert failed is not None
    assert int(executed.group(1)) == 10
    assert int(failed.group(1)) == 1
    # executed = passed + failed, counted from the per-assertion blocks
    assert report.count(" passed.") == 9
    assert report.count(" failed.") == 1


@pytest.mark.parametrize(
    "line",
    [
        "assertEqual(3, add(1, 2)) passed.",
        "assertTrue(even(8)) passed.",
        "assertTrue(even(7)) failed.",
        "assertDifferent(double(2), 5) passed.",
        "assertSort(3, NzNat) passed.",
        "assertLeqSort(3, Nat) passed.",
        "assertNoSort(tally(true)) passed.",
        "assertReachableBnd(n(3), n(0), 5) passed.",
        "hasSolution(n(3), n(0), *, unbounded, true = true) passed.",
    ],
)
def test_each_assertion_is_reported(report: str, line: str) -> None:
    assert line in report


def test_a_failure_carries_its_reason(report: str) -> None:
    assert "Term reduced to false" in report


def test_an_assertion_message_is_reported(report: str) -> None:
    assert "eight is even" in report


def test_the_report_carries_no_ansi_escapes(report: str) -> None:
    assert "\x1b[" not in report
