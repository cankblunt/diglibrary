"""Whether the package installed in this environment is the one in this tree.

The application asks `importlib.metadata` what version it is, which answers from
the metadata an install wrote, not from `pyproject.toml`. An editable install
writes that metadata once and never revisits it, so a checkout can report a
version it stopped being many releases ago — and nothing says a word, because
every line of code is current and only the number is stale.

It has happened: a checkout reported a version from many releases before the
tree it was reading, and that number reached two places. One is cosmetic, the
version a desktop bundle declares to the system. The other is not: it is the
`User-Agent` of every request this application makes to a metadata source, so
the sources were being told something untrue on every search, which is both
discourteous to a service that asks to be told who is calling and useless to
anybody reading their logs for a version that misbehaves.

The release check that asks this question builds the package and installs it
into a throwaway environment, which is the right question for the version being
published and blind to the one somebody develops against. This asks it here.

It is written to skip rather than to fail where the package is not installed at
all: somebody who cloned this to read it has nothing to repair, and a check that
fails for them teaches them to ignore checks.
"""

import tomllib
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parent.parent.parent
PYPROJECT = PROJECT / "pyproject.toml"

REPAIR = ".venv/bin/python -m pip install -e . --no-deps"


def _declared() -> str:
    """The version this tree says it is."""
    return tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["version"]


def test_the_version_the_application_reports_is_the_version_of_this_tree() -> None:
    """A stale install reports a version this tree stopped being.

    Where the two disagree the environment is either holding metadata an earlier
    install wrote, or resolving the package from another checkout entirely —
    which is worse, because then these tests are not reading this tree at all.
    """
    try:
        installed = version("diglibrary")
    except PackageNotFoundError:
        pytest.skip("NOT RUN: this package is not installed in this environment")
    assert installed == _declared(), (
        f"this environment reports {installed} and this tree is {_declared()}: "
        f"the installed metadata is stale, or the package resolves to another "
        f"checkout. Repair it with `{REPAIR}`"
    )
