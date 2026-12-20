"""An album no source answers for keeps a plan, and one with holes in its tags has one too.

A folder dropped on the window arrives arranged from its own tags. Scanning it
then asked the catalogues, and when none of them returned the album the answer
*no candidate* replaced the arrangement: the album was left with nothing to
approve and nothing to type over, its dialog offered no gesture that led back,
and only quitting the application restored the plan it had arrived with. The
rule that an album comes back proposed stood on two routes and was missing from
the rest.

These tests drive the gestures — drop, scan, plan again, pick a release, the
batch — rather than the functions under them, and read what the window is
handed.
"""

from __future__ import annotations

import ast
import shutil
from pathlib import Path

from tests.application.test_api import (
    FIXTURES,
    FakeSource,
    _api,
    _finish,
    _finish_reads,
    _library,
    _release,
    _scan_and_wait,
    _tagged_album,
)

from diglibrary.application.contracts import MetadataQuery, ReleaseMetadata
from diglibrary.library.tags import MutagenTagStore

API = Path(__file__).resolve().parents[2] / "src/diglibrary/application/api.py"

# The two methods that give an album the plan its own files make: one for an
# album nobody has asked about, one for an album that was asked about and found
# nowhere.
THE_DOORS = {"_or_its_own_tags", "_from_its_own_tags"}


def _only_album(api: object) -> dict[str, object]:
    albums = api.state()["albums"]  # type: ignore[attr-defined]
    assert len(albums) == 1
    return albums[0]


def _renames(api: object, unit_id: int) -> dict[str, str]:
    """What the plan on this album would call each thing it renames."""
    plan = api._albums[unit_id].outcome.plan  # type: ignore[attr-defined]
    assert plan is not None
    return {
        operation.target_path.name: Path(str(operation.after_state["path"])).name
        for operation in plan.operations
        if operation.kind.value.startswith("rename")
    }


def test_a_scan_that_finds_nothing_leaves_the_plan_the_tags_make(tmp_path: Path) -> None:
    """Dropped, arranged, scanned, unanswered — and still an album with a plan."""
    library = tmp_path / "library"
    folder = _tagged_album(library / "quarteto rufo vesperal")
    api = _api(tmp_path, FakeSource())
    assert api.open_folder(str(library))["ok"]
    _finish_reads(api)
    arrived = _only_album(api)
    assert arrived["source"] == "tags" and arrived["applicable"] is True

    _scan_and_wait(api, library)

    album = _only_album(api)
    assert album["applicable"] is True, "the scan took away the plan the album arrived with"
    assert album["source"] == "tags"
    # The search is not forgotten: the album was looked up and nothing matched.
    assert album["looked_at"] is True
    assert album["unanswered"] is True
    unit_id = int(album["unit_id"])
    assert _renames(api, unit_id)[folder.name] == "Quarteto Rufo - Vesperal (1980) [FLAC]"
    # Nothing is recorded as an identification: no catalogue named this album,
    # and an arrangement is written down when it is applied.
    assert api._store.identification_for(unit_id) is None

    opened = api.album(unit_id)["album"]
    assert "No source returned a release resembling this album." in opened["reason"]
    assert "No source was asked" not in opened["reason"]


def test_the_plan_a_scan_left_can_be_applied(tmp_path: Path) -> None:
    """The gesture the plan exists for: approve it, and the files are renamed."""
    library = tmp_path / "library"
    folder = _tagged_album(library / "quarteto rufo vesperal")
    api = _api(tmp_path, FakeSource())
    _scan_and_wait(api, library)
    unit_id = int(_only_album(api)["unit_id"])

    assert api.approve(unit_id)["ok"]

    renamed = folder.parent / "Quarteto Rufo - Vesperal (1980) [FLAC]"
    assert renamed.is_dir() and not folder.exists()
    assert sorted(path.name for path in renamed.glob("*.flac")) == [
        "01. Tio Comunicador.flac",
        "02. Salto Carnival.flac",
    ]


def test_a_search_that_raises_leaves_a_plan_too(tmp_path: Path) -> None:
    """The route that fails is the route nobody rehearses."""
    library = tmp_path / "library"
    _tagged_album(library / "quarteto rufo vesperal")

    class Exploding(FakeSource):
        def search_releases(self, query: MetadataQuery) -> tuple[ReleaseMetadata, ...]:
            raise RuntimeError("the catalogue is on fire")

    api = _api(tmp_path, Exploding())
    _scan_and_wait(api, library)

    album = _only_album(api)
    assert album["applicable"] is True
    assert album["unanswered"] is True


def test_a_release_that_cannot_be_fetched_replaces_nothing(tmp_path: Path) -> None:
    """Picking a release the source cannot serve leaves the album as it stood."""
    library = tmp_path / "library"
    _tagged_album(library / "quarteto rufo vesperal")
    api = _api(tmp_path, FakeSource())
    _scan_and_wait(api, library)
    unit_id = int(_only_album(api)["unit_id"])
    before = _renames(api, unit_id)

    # A source this application has no client for answers with no release, which
    # is the same answer a release its source can no longer serve gets.
    answer = api.adopt(unit_id, "musicbrainz", "a release nobody has")

    assert answer["ok"] is False
    assert answer["error"]
    assert _renames(api, unit_id) == before
    assert _only_album(api)["applicable"] is True


def test_tags_with_no_year_arrange_the_album_without_one(tmp_path: Path) -> None:
    """A hole stays a hole: the name is rendered around it, and nothing fills it."""
    library = tmp_path / "library"
    folder = _tagged_album(
        library / "pale as a lantern", album="Pale As A Lantern", year="", titles=("Pelma", "Runo")
    )
    api = _api(tmp_path, FakeSource())
    assert api.open_folder(str(library))["ok"]
    _finish_reads(api)

    album = _only_album(api)
    assert album["applicable"] is True
    unit_id = int(album["unit_id"])
    renames = _renames(api, unit_id)
    assert renames[folder.name] == "Quarteto Rufo - Pale as a Lantern [FLAC]"
    assert renames["track1.flac"] == "01. Pelma.flac"
    reason = api.album(unit_id)["album"]["reason"]
    assert "no plausible year in any file" in reason, "what is absent is said where it is approved"

    assert api.approve(unit_id)["ok"]
    written = MutagenTagStore().read(folder.parent / renames[folder.name] / "01. Pelma.flac")
    assert not written.get("date"), "a year nobody stated was written into the file"


def test_untagged_files_are_named_by_what_the_folder_and_the_files_say(tmp_path: Path) -> None:
    """No tag at all: the folder's `Artist - Album` and the file names are the words."""
    library = _library(tmp_path)
    folder = library / "marina do acordeao - forro"
    api = _api(tmp_path, FakeSource())
    _scan_and_wait(api, library)

    album = _only_album(api)
    assert album["applicable"] is True
    unit_id = int(album["unit_id"])
    reason = api.album(unit_id)["album"]["reason"]
    assert "is read from the folder's name" in reason
    assert "track titles are read from the file names" in reason

    assert api.approve(unit_id)["ok"]
    after = _only_album(api)
    files = sorted(Path(str(after["folder_path"])).glob("*.flac"))
    assert len(files) == 2
    tags = MutagenTagStore().read(files[0])
    assert [value.casefold() for value in tags["album"]] == ["forro"]
    assert [value.casefold() for value in tags["albumartist"]] == ["marina do acordeao"]
    assert not tags.get("date")
    assert folder.name.casefold() in str(after["folder_path"]).casefold()


def test_an_album_with_no_artist_anywhere_keeps_its_folder_name(tmp_path: Path) -> None:
    """A folder name is not rendered around an empty word."""
    library = tmp_path / "library"
    folder = library / "loose things"
    folder.mkdir(parents=True)
    store = MutagenTagStore()
    # A title and a number on each file, and not one word about the album.
    for index, (fixture, title) in enumerate(
        (("tone.flac", "Pelma"), ("tone-long.flac", "Runo")), start=1
    ):
        path = folder / f"track{index}.flac"
        shutil.copy(FIXTURES / fixture, path)
        store.write(path, {"title": (title,), "tracknumber": (str(index),)})
    api = _api(tmp_path, FakeSource())
    assert api.open_folder(str(library))["ok"]
    _finish_reads(api)

    album = _only_album(api)
    assert album["applicable"] is True
    renames = _renames(api, int(album["unit_id"]))
    assert folder.name not in renames, "a folder was renamed around a word nobody gave"
    assert renames["track1.flac"] == "01. Pelma.flac"


def test_the_unattended_batch_arranges_only_a_whole_name(tmp_path: Path) -> None:
    """Nobody reads what the batch applies, so it takes everything or nothing."""
    library = tmp_path / "library"
    folder = _tagged_album(library / "pale as a lantern", year="", titles=("Pelma", "Runo"))
    api = _api(tmp_path, FakeSource())
    assert api.open_folder(str(library))["ok"]
    _finish_reads(api)
    unit_id = int(_only_album(api)["unit_id"])

    assert api.arrange_marked([unit_id])["ok"]
    _finish(api._job, "arrange")

    assert folder.is_dir(), "an album arranged as far as its tags go was applied unread"
    assert sorted(path.name for path in folder.glob("*.flac")) == ["track1.flac", "track2.flac"]


def test_an_outcome_with_no_candidate_goes_through_a_door() -> None:
    """The route added later is the one this covers.

    Three things in the API can come back naming no release: a search, a
    release fetched by its address, and an outcome built by hand as
    `UNIDENTIFIED`. A method that does any of them and reaches neither door
    hands an album an answer with no plan — or, for the release, must be seen
    to refuse it; those two are listed with their reason.
    """
    tree = ast.parse(API.read_text(encoding="utf-8"))
    methods = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
    assert {method.name for method in methods} >= THE_DOORS, "a door this guard watches is gone"

    # A release that cannot be fetched replaces nothing: both gestures answer
    # with the failure and leave the album's plan where it was.
    refuses_instead = {"adopt", "adopt_link"}

    def comes_back_empty(method: ast.FunctionDef) -> bool:
        for node in ast.walk(method):
            if isinstance(node, ast.Attribute) and node.attr == "UNIDENTIFIED":
                return True
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in {"identify", "adopt"}
                and isinstance(node.func.value, ast.Attribute)
                and node.func.value.attr == "workflow"
            ):
                return True
        return False

    def reaches_a_door(method: ast.FunctionDef) -> bool:
        return any(
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in THE_DOORS
            for node in ast.walk(method)
        )

    def refuses(method: ast.FunctionDef) -> bool:
        return "if outcome.candidate is None:" in ast.unparse(method)

    found = [method for method in methods if comes_back_empty(method)]
    assert found, "nothing in the API identifies an album, so this guard reads the wrong file"
    offenders = [
        method.name
        for method in found
        if method.name not in THE_DOORS
        and not reaches_a_door(method)
        and not (method.name in refuses_instead and refuses(method))
    ]
    assert offenders == [], (
        "an album can be handed an answer that names no release, and therefore no "
        f"plan, by a method that reaches neither {sorted(THE_DOORS)}: {offenders}"
    )


def test_no_match_is_still_the_cards_word_after_a_restart(tmp_path: Path) -> None:
    """A search on record is a search, whichever session made it.

    The album no source returned has no identification, so nothing told it
    apart from an album nobody had scanned, and it came back as `not scanned`
    while every other word a card wears is kept between sessions.
    """
    library = tmp_path / "library"
    _tagged_album(library / "quarteto rufo vesperal")
    api = _api(tmp_path, FakeSource())
    _scan_and_wait(api, library)
    unit_id = int(_only_album(api)["unit_id"])

    reopened = _api(tmp_path, FakeSource())
    # Before the album is read back, the card is drawn from the row alone.
    row = next(album for album in reopened.state()["albums"] if album["unit_id"] == unit_id)
    assert row["unanswered"] is True and row["looked_at"] is True
    reopened._restore_library()

    album = _only_album(reopened)
    assert album["unanswered"] is True
    assert album["looked_at"] is True, "a scanned album came back as one nobody scanned"
    assert album["applicable"] is True
    reason = reopened.album(unit_id)["album"]["reason"]
    assert "No source returned a release resembling this album." in reason
    assert "No source was asked" not in reason


def test_dropping_the_folder_again_does_not_undo_the_search(tmp_path: Path) -> None:
    """The other way back to an album the shelf already holds."""
    library = tmp_path / "library"
    _tagged_album(library / "quarteto rufo vesperal")
    api = _api(tmp_path, FakeSource())
    _scan_and_wait(api, library)

    reopened = _api(tmp_path, FakeSource())
    assert reopened.open_folder(str(library))["ok"]
    _finish_reads(reopened)

    album = _only_album(reopened)
    assert album["unanswered"] is True and album["looked_at"] is True


def test_a_catalogue_that_answers_later_takes_the_word_off(tmp_path: Path) -> None:
    """It stops being the album no source knows the moment one does."""
    library = _library(tmp_path)
    source = FakeSource()
    api = _api(tmp_path, source)
    _scan_and_wait(api, library)
    unit_id = int(_only_album(api)["unit_id"])
    assert _only_album(api)["unanswered"] is True

    release = _release("r1", (400, 900))
    source._summaries = (release,)
    source._details = {"r1": release}
    _scan_and_wait(api, library)

    assert _only_album(api)["unanswered"] is False
    assert api._store.unanswered_for(unit_id) == ""
