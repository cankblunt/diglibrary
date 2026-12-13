"""Whether the Homebrew formula names an interpreter its own wheel is built for.

The tap's formula borrowed Homebrew's `numpy` build rather than carrying one, so
the interpreter it named had to be one Homebrew built that package for. When
Homebrew moved its numpy to a newer pair of interpreters the formula went on
naming the old one: `brew install` refused outright, and an installation that
already existed lost the directory its path file pointed at and failed on an
absent module at every launch. Nothing here noticed for five releases, because
the only check that ran against the formula downloaded its archive, and the
refusal happens when the archive is installed.

numpy is pinned as a wheel now, so the pairing is between two lines of this one
file and can be read without a network, a compiler or Homebrew itself. What
cannot be read here is whether the formula builds — that is what installing it
answers, and this asks the question that installing it answered wrongly.

Read as text rather than by running Ruby: the pairing is a fact about what the
file says, and a parser for a language this project does not otherwise use is a
larger thing to trust than the two regular expressions below.
"""

import re
import tomllib
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
FORMULA = PROJECT / "packaging" / "homebrew" / "diglibrary.rb"
PYPROJECT = PROJECT / "pyproject.toml"


def _formula() -> str:
    assert FORMULA.is_file(), f"{FORMULA} is the formula the tap serves, and it is not here"
    return FORMULA.read_text(encoding="utf-8")


def _declared_series(text: str) -> str:
    """The interpreter series the formula depends on, as `3.14`."""
    found = re.findall(r'depends_on "python@(\d+\.\d+)"', text)
    assert len(found) == 1, f"the formula names {len(found)} interpreters, and it installs with one"
    return found[0]


def _wheels(text: str) -> list[str]:
    """Every wheel the formula pins, by file name."""
    return [url.rsplit("/", 1)[1] for url in re.findall(r'url "(\S+\.whl)"', text)]


def test_every_wheel_is_built_for_the_interpreter_the_formula_installs_with() -> None:
    """A wheel for another interpreter cannot be installed by this one.

    This is the pairing that broke the published route. It failed as a borrowed
    build rather than as a pinned wheel, but the shape is the same: two places
    name an interpreter, and only one of them was ever changed.
    """
    text = _formula()
    series = _declared_series(text)
    expected = "cp" + series.replace(".", "")
    wheels = _wheels(text)
    # A check that found no wheel passes, and proves nothing.
    assert wheels, "the formula pins no wheel at all, so this asked nothing"
    for wheel in wheels:
        tags = wheel.removesuffix(".whl").split("-")
        assert (
            expected in tags or "py3" in tags
        ), f"{wheel} is not built for python {series}, which is what this formula installs with"


def test_the_interpreter_is_named_in_exactly_one_place() -> None:
    """A series stated twice is a series that gets bumped in one of them.

    The install block used to repeat it, so the formula could depend on one
    interpreter and build its virtualenv with another. Homebrew finds the
    dependency on its own and raises when there is more than one, which is why
    naming it a second time buys nothing and risks the oldest defect here.
    """
    text = _formula()
    stated = re.findall(r"python@?(\d+\.\d+)", text)
    assert (
        len(stated) == 1
    ), f"the formula names an interpreter series {len(stated)} times: {stated}"


def test_a_wheel_is_pinned_for_every_architecture_the_formula_runs_on() -> None:
    """A machine the formula names no wheel for cannot install it at all.

    Written as both architectures rather than as the one this was authored on,
    since the one that is missing is the one nobody here would notice.
    """
    text = _formula()
    for block in ("on_arm", "on_intel"):
        assert block in text, f"the formula pins nothing under `{block}`"
    for architecture in ("arm64", "x86_64"):
        assert any(
            architecture in wheel for wheel in _wheels(text)
        ), f"no pinned wheel is built for {architecture}"


def test_a_pinned_wheel_is_kept_a_file_for_pip() -> None:
    """Homebrew stages a wheel it does not recognise by unpacking it.

    Its resource installer appends a wheel's own name to the staged path only
    for one built for any interpreter, and hands every other resource over as
    the directory it was unpacked into — which is not something pip can install.
    `:nounzip` is what keeps the file a file.
    """
    text = _formula()
    for url, following in re.findall(r'url "(\S+\.whl)",?(.*?)sha256', text, re.S):
        if "py3-none-any" in url:
            continue
        assert "nounzip" in following, (
            f"{url.rsplit('/', 1)[1]} is pinned without `using: :nounzip`, so Homebrew "
            "unpacks it and pip is handed a directory"
        )


def test_the_formula_does_not_depend_on_a_build_somebody_else_keeps() -> None:
    """The coupling that broke the published route, written as a refusal.

    Homebrew builds its `numpy` for whichever interpreters it currently ships,
    and that set moves without this repository hearing about it. A wheel pinned
    here moves when this file says so.
    """
    text = _formula()
    assert 'depends_on "numpy"' not in text, (
        "the formula depends on Homebrew's numpy again, which ties the interpreter it "
        "may install with to a decision made in another repository"
    )
    assert 'resource "numpy"' in text, "numpy reaches the virtualenv from nowhere"


def test_the_interpreter_the_formula_installs_with_is_one_the_project_supports() -> None:
    """The formula may not install with an interpreter the package refuses."""
    series = _declared_series(_formula())
    floor = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["requires-python"]
    assert floor.startswith(">="), f"this reads a floor written as `>=`, and it says {floor!r}"
    wanted = tuple(int(part) for part in floor.removeprefix(">=").strip().split("."))
    assert (
        tuple(int(part) for part in series.split(".")) >= wanted
    ), f"the formula installs with python {series}, under this package's floor of {floor}"
