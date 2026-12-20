"""An album filed somewhere else between two launches, and the card it comes back as.

The case: an organized album is moved in the file manager while the application
is closed. The next launch finds it — ``_look_for_moved`` looks in the places
this app has been shown — and writes the new path down. The card drawn for it
must then say where it is, not that it is missing.

It failed because the light shelf is filled *before* the restore thread starts,
so the row it holds is the row as it was at that instant: the old path. The
follow corrected the database and left that copy naming a folder that no longer
exists, and `_shelf_summary` asks the disk about the path on the row — so the
card wore `not where it was` over an album sitting where this very launch had
just found it.

Nothing else repairs it. The presence check behind the Library reads the
*database*, finds the folder answering, and reports neither a loss nor a
follow — so the window is handed nothing to redraw, and the mark stays until
the album is opened or the application is started again.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from tests.application.test_api import (
    FIXTURES,
    ORGANIZED,
    FakeSource,
    _api,
    _finish,
    _release,
    _scan_and_wait,
)


def _two_places(tmp_path: Path) -> tuple[Path, Path, Path]:
    """A root with two folders that hold albums, which is what makes both known.

    ``_look_for_moved`` searches the root last scanned and the parents of albums
    already recorded. The second album exists only so that the folder it lives
    in is one of those parents, which is what an album filed into a collection
    relies on.
    """
    library = tmp_path / "library"
    arrived = library / "downloads" / "marina do acordeao - forro"
    arrived.mkdir(parents=True)
    shutil.copy(FIXTURES / "tone.flac", arrived / "aaa.flac")
    shutil.copy(FIXTURES / "tone-long.flac", arrived / "bbb.flac")
    collection = library / "collection" / "another record"
    collection.mkdir(parents=True)
    shutil.copy(FIXTURES / "tone-long.flac", collection / "ccc.flac")
    return library, arrived, library / "collection"


def _organized_then_filed(tmp_path: Path) -> tuple[object, int, Path]:
    """Organize the album, then move it into the collection with the app closed."""
    library, _, collection = _two_places(tmp_path)
    source = FakeSource(
        summaries=(_release("r1", (400, 900)),),
        details={"r1": _release("r1", (400, 900))},
    )
    api = _api(tmp_path, source)
    _scan_and_wait(api, library)
    unit_id = next(
        album["unit_id"]
        for album in api.state()["albums"]
        if "marina" in str(album["folder"]).lower() or album["folder"] == ORGANIZED
    )
    approved = api.approve(unit_id)
    assert approved["ok"], "organized is the state this case is about"
    organized = api._store.unit_by_id(unit_id).folder_path
    assert organized.is_dir(), "the apply renamed it and the row followed"
    filed = collection / organized.name
    shutil.move(str(organized), str(filed))
    return api, unit_id, filed


def _card(api: object, unit_id: int) -> dict[str, object]:
    return next(
        album for album in api.state()["albums"] if album["unit_id"] == unit_id  # type: ignore[attr-defined]
    )


def test_the_launch_finds_it(tmp_path: Path) -> None:
    """The premise: the follow itself works, and the database is corrected.

    Stated on its own so that a failure below is read as what it is — the card
    disagreeing with the row — rather than as a follow that never happened.
    """
    _, unit_id, filed = _organized_then_filed(tmp_path)
    source = FakeSource(
        summaries=(_release("r1", (400, 900)),),
        details={"r1": _release("r1", (400, 900))},
    )

    reopened = _api(tmp_path, source)
    _finish(reopened._restore_job, "restore")

    assert reopened._store.unit_by_id(unit_id).folder_path == filed, "the row says where it is"


def test_an_album_followed_at_launch_is_not_drawn_as_missing(tmp_path: Path) -> None:
    """The card says where the album is, not that it could not be found."""
    _, unit_id, filed = _organized_then_filed(tmp_path)
    source = FakeSource(
        summaries=(_release("r1", (400, 900)),),
        details={"r1": _release("r1", (400, 900))},
    )

    reopened = _api(tmp_path, source)
    _finish(reopened._restore_job, "restore")
    card = _card(reopened, unit_id)

    assert card["folder_missing"] is False, "the folder answers, so the card must not say otherwise"
    assert card["folder_path"] == str(filed), "and it names where the album is now"


def test_the_presence_check_has_nothing_left_to_report(tmp_path: Path) -> None:
    """And the sweep that stands behind the Library agrees with the card.

    This is the half that made the mark permanent: the check reads the database,
    which the follow corrected, so it answers with neither a loss nor a follow
    and the window is handed nothing to redraw. That answer is only true if the
    card was already right.
    """
    _, unit_id, _ = _organized_then_filed(tmp_path)
    source = FakeSource(
        summaries=(_release("r1", (400, 900)),),
        details={"r1": _release("r1", (400, 900))},
    )

    reopened = _api(tmp_path, source)
    _finish(reopened._restore_job, "restore")
    present = reopened.library_present()

    assert unit_id not in present["missing"], "nothing is lost"
    assert unit_id not in present["followed"], "and there was nothing left to follow"
    assert _card(reopened, unit_id)["folder_missing"] is False
