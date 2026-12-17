"""Unit tests for the bundled skill installer and the `setup` command.

The installer discovers the bundled skills from the packaged ``harold_mcp/skills``
tree (one directory per skill), installs every one of them, and refreshes an
existing installation in full. The tree is not in a source checkout: `make skills`
builds it, which is why the packaged-tree tests skip when it is absent.
"""

from pathlib import Path

import pytest

from harold_mcp import skill_install
from harold_mcp.skill_install import bundled_skills, install_skill, skill_source


@pytest.fixture
def skills_tree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A stand-in for the packaged skills tree: two skills plus a stray file."""
    root = tmp_path / "packaged" / "skills"
    for name in ("maude-manual", "munit-testing"):
        skill = root / name
        (skill / "assets").mkdir(parents=True)
        (skill / "SKILL.md").write_text(f"skill {name}")
        (skill / "assets" / "mUnit.maude").write_text("library")
    (root / "README.md").write_text("not a skill")
    monkeypatch.setattr(skill_install, "skills_root", lambda: root)
    return root


def test_bundled_skills_discovers_the_packaged_directories(skills_tree: Path) -> None:
    assert bundled_skills() == ("maude-manual", "munit-testing")


def test_bundled_skills_ignores_files_in_the_tree(skills_tree: Path) -> None:
    """Only directories are skills; a README next to them is not installed."""
    assert "README.md" not in bundled_skills()


def test_a_new_skill_directory_is_discovered_without_a_code_change(skills_tree: Path) -> None:
    (skills_tree / "another-skill").mkdir()
    (skills_tree / "another-skill" / "SKILL.md").write_text("new")

    assert bundled_skills() == ("another-skill", "maude-manual", "munit-testing")


def test_missing_packaged_tree_raises_a_clear_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(skill_install, "skills_root", lambda: tmp_path / "nowhere")

    with pytest.raises(FileNotFoundError, match="make skills"):
        _ = bundled_skills()


def test_empty_packaged_tree_raises_a_clear_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An empty tree must never install as a silent success."""
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setattr(skill_install, "skills_root", lambda: empty)

    with pytest.raises(FileNotFoundError, match="make skills"):
        _ = bundled_skills()


def test_skill_source_points_at_the_packaged_skill(skills_tree: Path) -> None:
    assert skill_source("munit-testing") == skills_tree / "munit-testing"


def test_fresh_install_copies_the_tree(skills_tree: Path, tmp_path: Path) -> None:
    installed = install_skill(tmp_path / "base", "munit-testing")

    assert installed == tmp_path / "base" / "munit-testing"
    assert (installed / "SKILL.md").read_text() == "skill munit-testing"
    assert (installed / "assets" / "mUnit.maude").read_text() == "library"


def test_every_discovered_skill_is_installed(skills_tree: Path, tmp_path: Path) -> None:
    base = tmp_path / "base"

    installed = [install_skill(base, name) for name in bundled_skills()]

    assert [path.name for path in installed] == ["maude-manual", "munit-testing"]
    assert (base / "maude-manual" / "SKILL.md").is_file()
    assert (base / "munit-testing" / "assets" / "mUnit.maude").is_file()


def test_reinstall_refreshes_and_drops_stale_files(skills_tree: Path, tmp_path: Path) -> None:
    base = tmp_path / "base"
    installed = install_skill(base, "munit-testing")
    stale = installed / "stale.md"
    stale.write_text("from an older skill")
    (skills_tree / "munit-testing" / "SKILL.md").write_text("skill v2")

    assert install_skill(base, "munit-testing") == installed
    assert not stale.exists()
    assert (installed / "SKILL.md").read_text() == "skill v2"


def test_reinstall_over_a_stray_file(skills_tree: Path, tmp_path: Path) -> None:
    base = tmp_path / "base"
    base.mkdir()
    (base / "munit-testing").write_text("not a directory")

    installed = install_skill(base, "munit-testing")

    assert (installed / "SKILL.md").is_file()


def test_reinstall_over_a_symlink_replaces_it(skills_tree: Path, tmp_path: Path) -> None:
    """A symlinked destination (e.g. dotfiles-managed) unlinks instead of rmtree."""
    base = tmp_path / "base"
    base.mkdir()
    linked = tmp_path / "linked"
    linked.mkdir()
    (linked / "SKILL.md").write_text("elsewhere")
    (base / "munit-testing").symlink_to(linked)

    installed = install_skill(base, "munit-testing")

    assert not installed.is_symlink()
    assert (installed / "SKILL.md").read_text() == "skill munit-testing"


def test_siblings_in_the_base_are_untouched(skills_tree: Path, tmp_path: Path) -> None:
    base = tmp_path / "base"
    other = base / "other-skill"
    other.mkdir(parents=True)
    (other / "SKILL.md").write_text("other")

    install_skill(base, "munit-testing")

    assert (other / "SKILL.md").read_text() == "other"


def test_installing_one_skill_leaves_the_other_alone(skills_tree: Path, tmp_path: Path) -> None:
    base = tmp_path / "base"
    install_skill(base, "munit-testing")
    install_skill(base, "munit-testing")
    install_skill(base, "maude-manual")

    assert (base / "munit-testing" / "SKILL.md").is_file()
    assert (base / "maude-manual" / "SKILL.md").is_file()


def test_missing_source_raises_a_clear_error(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="make skills"):
        _ = install_skill(tmp_path / "base", "munit-testing", source=tmp_path / "nowhere")


def test_unknown_skill_name_raises_a_clear_error(skills_tree: Path, tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="make skills"):
        _ = install_skill(tmp_path / "base", "no-such-skill")


def test_packaged_skills_are_well_formed() -> None:
    root = skill_install.skills_root()
    if not root.is_dir():  # dev checkout without `make skills`
        pytest.skip("packaged skills copy absent; run `make skills`")
    names = bundled_skills()
    assert names, "the packaged skills tree must not be empty"
    for name in names:
        assert (skill_source(name) / "SKILL.md").is_file(), name


def test_cli_setup_directory(skills_tree: Path, tmp_path: Path) -> None:
    from harold_mcp import main

    _ = main.app(["setup", "--directory", str(tmp_path / "cli")], result_action="return_value")

    assert (tmp_path / "cli" / "maude-manual" / "SKILL.md").is_file()
    assert (tmp_path / "cli" / "munit-testing" / "SKILL.md").is_file()


def test_cli_setup_global(skills_tree: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from harold_mcp import main

    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setattr(Path, "home", lambda: fake_home)

    _ = main.app(["setup", "-g"], result_action="return_value")

    assert (fake_home / ".agents" / "skills" / "maude-manual" / "SKILL.md").is_file()
    assert (fake_home / ".agents" / "skills" / "munit-testing" / "SKILL.md").is_file()
