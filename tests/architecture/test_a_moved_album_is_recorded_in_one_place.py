"""An album's new folder is written down in one place, so both copies of it move.

Where an album lives is held twice: the row in the database, which the next
launch restores from, and the light row this session draws the card from. Eight
routes of the application move an album, and one of them corrected the second
copy — so a launch that followed an album left the card wearing `not where it
was` over a folder the same launch had just found, and the presence check behind
the Library could not take the mark off, because it reads the database and the
database was already right.

`_record_the_move` is the one door. This guard covers the ninth route rather
than the eight that exist: a method that calls the store directly would move the
row, pass every test about where the album is recorded, and leave the card
behind.
"""

from __future__ import annotations

import ast
from pathlib import Path

API = Path(__file__).resolve().parents[2] / "src/diglibrary/application/api.py"

# The one method allowed to move an album in the database. Every route hands
# the move to it.
THE_DOOR = "_record_the_move"


def _methods_of_the_api() -> list[ast.FunctionDef]:
    tree = ast.parse(API.read_text(encoding="utf-8"))
    return [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]


def test_only_one_method_moves_an_album_in_the_database() -> None:
    """Any other caller of `relocate_unit` is a card left naming the old folder."""
    methods = _methods_of_the_api()
    assert any(
        method.name == THE_DOOR for method in methods
    ), f"`{THE_DOOR}` is gone, so this guard is watching a door that no longer exists"

    offenders: list[str] = []
    for method in methods:
        if method.name == THE_DOOR:
            continue
        for node in ast.walk(method):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "relocate_unit"
            ):
                offenders.append(f"{method.name}: line {node.lineno}")

    assert offenders == [], (
        "an album is moved in the database outside "
        f"`{THE_DOOR}`, so the row the card is drawn from keeps naming the folder "
        f"the album has just left: {offenders}"
    )


def test_the_shelf_row_is_moved_in_that_one_place_too() -> None:
    """A second writer of the row's path is a second rule about where an album is.

    Written as *no subscript assignment to `folder_path` anywhere else*, so that
    a route which corrects the card by hand — which is how this fact came to be
    kept in two places — is refused whether or not it also writes the database.
    """
    writers = {
        method.name
        for method in _methods_of_the_api()
        for node in ast.walk(method)
        if isinstance(node, ast.Subscript)
        and isinstance(node.ctx, ast.Store)
        and isinstance(node.slice, ast.Constant)
        and node.slice.value == "folder_path"
    }

    assert writers <= {
        THE_DOOR
    }, f"the path a card is drawn from is written outside `{THE_DOOR}`: {sorted(writers)}"
