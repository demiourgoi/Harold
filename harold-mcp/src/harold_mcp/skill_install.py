"""Install the agent skills bundled with ``harold_mcp``.

The bundled set is discovered from the packaged ``harold_mcp/skills`` tree: one
subdirectory per skill, nothing hard-coded here. ``make skills`` copies every
skill directory of the monorepo into that tree, hatchling's ``artifacts`` ship it,
and this module installs whatever it finds — so a new skill needs no change on
this side.
"""

from importlib.resources import files
from pathlib import Path
from shutil import copytree, rmtree

#: Directory of the package that holds one subdirectory per bundled skill.
SKILLS_DIRNAME = "skills"


def skills_root() -> Path:
    """Return the packaged tree that holds the bundled skills."""
    return Path(str(files("harold_mcp").joinpath(SKILLS_DIRNAME)))


def _missing_build_error(root: Path, detail: str = "") -> FileNotFoundError:
    return FileNotFoundError(
        f"The bundled agent skills are missing from this harold-mcp installation "
        f"({detail}at {root}); the artifact was built without 'make skills'."
    )


def bundled_skills() -> tuple[str, ...]:
    """Return the names of the bundled skills, in a stable order.

    Only directories count: the tree may also carry a README or other files.
    An absent or empty tree raises: installing nothing must never look like a
    successful install.
    """
    root = skills_root()
    if not root.is_dir():
        raise _missing_build_error(root)
    names = tuple(sorted(path.name for path in root.iterdir() if path.is_dir()))
    if not names:
        raise _missing_build_error(root, detail="no skill directories found ")
    return names


def skill_source(skill_name: str) -> Path:
    """Return the packaged source directory of one bundled skill."""
    return skills_root() / skill_name


def install_skill(destination_base: Path, skill_name: str, *, source: Path | None = None) -> Path:
    """Copy one bundled skill to ``destination_base / skill_name`` and return it.

    An existing installation is removed first, so re-running this after an
    upgrade is a full refresh: files dropped from a newer skill never survive.
    Nothing else inside ``destination_base`` is touched, and installing one skill
    leaves its siblings alone.
    """
    src = source if source is not None else skill_source(skill_name)
    if not src.is_dir():
        raise _missing_build_error(src)
    destination = destination_base / skill_name
    destination_base.mkdir(parents=True, exist_ok=True)
    if destination.is_symlink() or (destination.exists() and not destination.is_dir()):
        destination.unlink()
    elif destination.is_dir():
        rmtree(destination)
    _ = copytree(src, destination)
    return destination
