"""Integration test: the skill's recipe actually works, end to end.

The test runs `scripts/munit_setup.py` from the monorepo skill against a temporary
project (a module under test plus a MUnit test file), then runs the *generated*
runner wrapper through `maude_run` and asserts the same outcomes the reference
fixture test asserts. That is what an agent following the skill does.

Skipped in a plain checkout without the Harold monorepo next to harold-mcp.
"""

import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from harold_mcp.maude import MaudeExecutor
from harold_mcp.server.tools.interpreter import ReduceStep, maude_run
from harold_mcp.settings import Settings

SKILL_DIR = Path(__file__).parents[2].parent / "skills" / "munit-testing"
SETUP_SCRIPT = SKILL_DIR / "scripts" / "munit_setup.py"

MODULE_SOURCE = """\
fmod NUMERALS is
  pr NAT .

  vars N M : Nat .

  op even : Nat -> Bool .
  eq even(0) = true .
  eq even(s N) = not even(N) .

  op add : Nat Nat -> Nat .
  eq add(0, N) = N .
  eq add(s M, N) = s add(M, N) .
endfm

mod COUNTDOWN is
  pr NUMERALS .

  sort Countdown .
  op n : Nat -> Countdown [ctor] .

  var N : Nat .
  rl [down] : n(s N) => n(N) .
endm
"""

TEST_SOURCE = """\
munit COUNTDOWN is
  assertEqual(3, add(1, 2))
  assertTrue(even(8))
  assertTrue(even(7))
  assertTrueMsg(even(8), "eight is even")
  assertReachableBnd(n(3), n(0), 5)
  hasSolution(n(3), n(0), *, unbounded, true = true)
endu
"""

WRAPPER_NAME = "run-counter-test.maude"
CI_NAME = "ci-run-counter-test.maude"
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


def _require_skill() -> Path:
    if not SETUP_SCRIPT.is_file():
        pytest.skip(f"the munit-testing skill is absent at {SKILL_DIR}; needs the Harold monorepo checkout")
    return SETUP_SCRIPT


def _project(root: Path) -> Path:
    """A minimal project: one module under test and one MUnit test file."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "counter.maude").write_text(MODULE_SOURCE)
    (root / "counter_test.maude").write_text(TEST_SOURCE)
    return root


def _run_setup(project: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    script = _require_skill()
    return subprocess.run(  # noqa: S603 - fixed argv, no shell
        [sys.executable, str(script), "--project", str(project), "--test", "counter_test.maude", *extra],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )


def test_the_recipe_generates_runnable_files(tmp_path: Path) -> None:
    project = _project(tmp_path)
    completed = _run_setup(project)

    assert completed.returncode == 0, completed.stderr
    assert (project / WRAPPER_NAME).is_file()
    assert (project / CI_NAME).is_file()
    assert (project / "munit" / "mUnit.maude").is_file()
    assert (project / "munit" / "munit-driver.maude").is_file()
    # the attribution sidecars travel with the assets
    assert (project / "munit" / "NOTICE.md").is_file()
    assert (project / "munit" / "GPLv3.txt").is_file()
    # the printed next step is the call the agent must issue
    assert MODULE in completed.stdout
    assert f"runTests({CONTENT_CONSTANT})" in completed.stdout


def test_regenerating_is_idempotent_and_guarded(tmp_path: Path) -> None:
    script = _require_skill()
    first = _project(tmp_path / "one")
    second = _project(tmp_path / "two")

    assert _run_setup(first).returncode == 0
    wrapper = (first / WRAPPER_NAME).read_bytes()
    ci_entry = (first / CI_NAME).read_bytes()

    # deterministic: identical inputs, byte-identical generated files
    assert _run_setup(second).returncode == 0
    assert (second / WRAPPER_NAME).read_bytes() == wrapper
    assert (second / CI_NAME).read_bytes() == ci_entry

    # a plain re-run refuses to overwrite, --force does it
    assert _run_setup(first).returncode == 3
    assert _run_setup(first, "--force").returncode == 0
    assert (first / WRAPPER_NAME).read_bytes() == wrapper
    assert script.is_file()


def test_the_generated_wrapper_runs_through_maude_run(
    environment: tuple[MaudeExecutor, Settings],
    tmp_path: Path,
) -> None:
    project = _project(tmp_path)
    assert _run_setup(project).returncode == 0
    executor, settings = environment

    result = maude_run(
        str(project / WRAPPER_NAME),
        MODULE,
        [ReduceStep(command="reduce", term=f"runTests({CONTENT_CONSTANT})")],
        executor=executor,
        settings=settings,
    )

    assert result.completed is True
    assert result.load.warnings == []
    assert result.steps[0].status == "ok"
    report = result.steps[0].term
    assert report is not None
    assert "6 test cases were executed." in report
    assert "1 failures." in report
    assert "assertEqual(3, add(1, 2)) passed." in report
    assert "assertTrue(even(7)) failed." in report
    assert "Term reduced to false" in report
    assert "eight is even" in report
    assert "assertReachableBnd(n(3), n(0), 5) passed." in report
    assert "hasSolution(n(3), n(0), *, unbounded, true = true) passed." in report
    assert "\x1b[" not in report
