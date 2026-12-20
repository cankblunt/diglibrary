"""The texts a user reads spell the organizing verb one way.

Two spellings of it stood on the front page at once, one in the headline and one
in the card beneath it, and had for as long as the page existed: nothing refused
the second. The form that was kept is the one three surfaces outside this
repository already carried, so it is the one a reader has met before arriving.

The retired form stays where no reader of the application meets it — comments,
docstrings and tests — so this reads the texts that are shown or shipped as
prose and nothing else.
"""

from __future__ import annotations

import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent

RETIRED = re.compile(r"\borganis", re.IGNORECASE)
KEPT = re.compile(r"\borganiz", re.IGNORECASE)


def _texts_a_user_reads() -> list[Path]:
    return [
        PROJECT / "README.md",
        PROJECT / "CHANGELOG.md",
        PROJECT / "pyproject.toml",
        PROJECT / "docs" / "EXTENDING.md",
        *sorted((PROJECT / "docs").glob("*.html")),
        PROJECT / "src" / "diglibrary" / "ui" / "web" / "index.html",
        PROJECT / "src" / "diglibrary" / "ui" / "web" / "strings.js",
    ]


def test_no_text_a_user_reads_carries_the_retired_spelling() -> None:
    texts = _texts_a_user_reads()
    missing = [str(path.relative_to(PROJECT)) for path in texts if not path.is_file()]
    assert missing == [], f"this guard names a text that is not there: {missing}"

    read = {path: path.read_text(encoding="utf-8") for path in texts}
    # A guard that read nothing passes, so the verb has to be found at all.
    assert any(KEPT.search(text) for text in read.values()), "none of these texts uses the verb"

    offenders = [
        f"{path.relative_to(PROJECT)}:{number}: {line.strip()[:80]}"
        for path, text in read.items()
        for number, line in enumerate(text.splitlines(), start=1)
        if RETIRED.search(line)
    ]
    assert offenders == [], f"the verb is spelled two ways where a user reads it: {offenders}"
