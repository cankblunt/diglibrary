"""Unit tests for the release an album's own tags describe.

These are about the reading rules only. Whether the reading reaches the screen
is tested through the API, because a rule that is never wired is a rule that
does not exist.
"""

from datetime import UTC, datetime
from pathlib import Path

import pytest

from diglibrary.application.contracts import MetadataSources
from diglibrary.library.audio import AudioProperties
from diglibrary.library.models import AlbumUnit, AudioFileFacts
from diglibrary.library.tagrelease import (
    VARIOUS_ARTISTS,
    _credit_of_many,
    read_tags,
    release_from_tags,
    year_in_folder_name,
)

FOLDER = Path("/music/an album")


class Tags:
    """A tag store answering from a map, and raising for a file it was told to."""

    def __init__(self, values: dict[str, dict[str, tuple[str, ...]]], broken: str = "") -> None:
        self._values = values
        self._broken = broken

    def read(self, path: Path) -> dict[str, tuple[str, ...]]:
        """Return this file's tags, or raise the way an unreadable file does."""
        if path.name == self._broken:
            raise OSError("this file cannot be read")
        return dict(self._values.get(path.name, {}))

    def write(self, path: Path, tags: object) -> None:
        """Never called: this module reads."""
        raise AssertionError("the tag path writes nothing")


def _unit(*names: str, durations: tuple[int, ...] = ()) -> AlbumUnit:
    lengths = durations or tuple(1_000 * (index + 1) for index in range(len(names)))
    return AlbumUnit(
        folder_path=FOLDER,
        unit_signature="unit",
        audio_files=tuple(
            AudioFileFacts(
                path=FOLDER / name,
                content_signature=f"signature-{name}",
                file_size_bytes=1_000,
                modified_at=datetime(2001, 2, 3, tzinfo=UTC),
                properties=AudioProperties(
                    codec="flac", duration_ms=length, sample_rate=44_100, channels=2
                ),
            )
            for name, length in zip(names, lengths, strict=True)
        ),
    )


def _tags(album: str = "Zorvembro", **extra: tuple[str, ...]) -> dict[str, tuple[str, ...]]:
    values = {
        "albumartist": ("Quarteto Zunca",),
        "album": (album,),
        "date": ("1980",),
    }
    values.update(extra)
    return values


def test_a_complete_album_names_itself_and_says_the_tags_named_it() -> None:
    """Everything a name needs, and the source is the one that is not a catalogue."""
    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": _tags(title=("Zapa Plimbador",), tracknumber=("1",)),
            "b.flac": _tags(title=("Vorca Carnival",), tracknumber=("2",)),
        }
    )

    release = release_from_tags(unit, store)

    assert release is not None
    assert release.source == MetadataSources.TAGS
    assert release.title == "Zorvembro"
    assert [artist.name for artist in release.artists] == ["Quarteto Zunca"]
    assert release.released_on is not None and release.released_on.year == 1980
    assert [track.title for track in release.tracks] == ["Zapa Plimbador", "Vorca Carnival"]
    # Keyed by the audio, never by the path: organizing renames the whole folder.
    assert release.source_release_id == "unit"
    # Every track carries the length of the file it came from, which is what
    # lets the ordinary aligner pair them at nothing apart.
    assert [track.duration_ms for track in release.tracks] == [1_000, 2_000]


def test_a_year_no_record_could_have_been_released_in_is_no_year_at_all() -> None:
    """A `0000` date is a value files do carry, and a folder named for it would be wrong."""
    unit = _unit("a.flac")
    store = Tags({"a.flac": _tags(date=("0000",), title=("Whatever",), tracknumber=("1",))})

    assert release_from_tags(unit, store) is None


def test_the_year_comes_from_date_before_originaldate() -> None:
    """`date` is the pressing in hand and `originaldate` is the first release.

    What a file's tags describe is most often the record in hand, so `date` is
    read first.
    """
    unit = _unit("a.flac")
    store = Tags(
        {
            "a.flac": _tags(
                date=("1980-05-01",),
                originaldate=("1975",),
                title=("Vorca Carnival",),
                tracknumber=("1",),
            )
        }
    )

    release = release_from_tags(unit, store)

    assert release is not None and release.released_on is not None
    assert release.released_on.year == 1980


def test_one_track_without_a_title_stops_the_whole_proposal() -> None:
    """A name assembled around a hole is the one mistake this path could ship."""
    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": _tags(title=("Zapa Plimbador",), tracknumber=("1",)),
            "b.flac": _tags(tracknumber=("2",)),
        }
    )

    assert release_from_tags(unit, store) is None


def test_an_unreadable_file_stops_it_rather_than_raising() -> None:
    """A damaged file among the good ones is an answer of `None`, not an exception.

    This runs while a folder is being read, and an exception here is the
    difference between a card on screen and a folder that vanishes silently.
    """
    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {"a.flac": _tags(title=("Zapa Plimbador",), tracknumber=("1",))},
        broken="b.flac",
    )

    assert release_from_tags(unit, store) is None


def test_the_tags_numbers_decide_the_order_when_the_disk_disagrees() -> None:
    """The file order on disk is alphabetical; the album order is the tag's."""
    unit = _unit("zzz.flac", "aaa.flac", durations=(1_000, 2_000))
    store = Tags(
        {
            "zzz.flac": _tags(title=("First",), tracknumber=("1",)),
            "aaa.flac": _tags(title=("Second",), tracknumber=("2",)),
        }
    )

    release = release_from_tags(unit, store)

    assert release is not None
    assert [track.title for track in release.tracks] == ["First", "Second"]
    assert [track.position_on_medium for track in release.tracks] == [1, 2]
    # And each keeps the length of its own file, wherever the sorting put it.
    assert [track.duration_ms for track in release.tracks] == [1_000, 2_000]


def test_two_files_claiming_one_track_number_fall_back_to_the_order_on_disk() -> None:
    """All or nothing for the album: half an index would leave the rest invented."""
    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": _tags(title=("First",), tracknumber=("3",)),
            "b.flac": _tags(title=("Second",), tracknumber=("3",)),
        }
    )

    release = release_from_tags(unit, store)

    assert release is not None
    assert [track.position_on_medium for track in release.tracks] == [1, 2]


def test_a_disc_number_reaches_the_track_that_carries_it() -> None:
    """`7/12` is seven, and the disc is what tells two track sevens apart."""
    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": _tags(title=("One",), tracknumber=("1/6",), discnumber=("2",)),
            "b.flac": _tags(title=("Two",), tracknumber=("1/6",), discnumber=("1",)),
        }
    )

    release = release_from_tags(unit, store)

    assert release is not None
    assert [track.title for track in release.tracks] == ["Two", "One"]
    assert [track.medium_number for track in release.tracks] == [1, 2]


def test_the_album_is_what_most_of_its_files_agree_on() -> None:
    """A retag that reached eleven files of twelve leaves the album the eleven."""
    unit = _unit("a.flac", "b.flac", "c.flac")
    store = Tags(
        {
            "a.flac": _tags(title=("One",), tracknumber=("1",)),
            "b.flac": _tags(title=("Two",), tracknumber=("2",)),
            "c.flac": _tags(
                album="Zorvembro (Remasterizado)", title=("Three",), tracknumber=("3",)
            ),
        }
    )

    release = release_from_tags(unit, store)

    assert release is not None and release.title == "Zorvembro"


def test_a_compilation_is_credited_the_way_its_album_artist_writes_it() -> None:
    """Reading `artist` first would name the record after whoever sings track one."""
    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": {
                "albumartist": ("Various Artists",),
                "artist": ("Tom Zaia",),
                "album": ("Zambass",),
                "date": ("1998",),
                "title": ("One",),
                "tracknumber": ("1",),
            },
            "b.flac": {
                "albumartist": ("Various Artists",),
                "artist": ("Plassiano",),
                "album": ("Zambass",),
                "date": ("1998",),
                "title": ("Two",),
                "tracknumber": ("2",),
            },
        }
    )

    release = release_from_tags(unit, store)

    assert release is not None
    assert [artist.name for artist in release.artists] == ["Various Artists"]
    # And each track keeps its own credit, which is what puts an artist into a
    # compilation's file names.
    assert [track.artists[0].name for track in release.tracks] == ["Tom Zaia", "Plassiano"]


def test_the_reading_names_the_files_that_dissent_from_the_majority() -> None:
    """An arrangement is a majority's answer, and the minority is named.

    A retag that reached eleven files of twelve leaves one dissenting value, and
    what the majority chose against is what should be read before a rename
    built on it is approved.
    """
    from diglibrary.library.tagrelease import read_tags

    unit = _unit("a.flac", "b.flac", "c.flac")
    store = Tags(
        {
            "a.flac": _tags(title=("One",), tracknumber=("1",)),
            "b.flac": _tags(title=("Two",), tracknumber=("2",)),
            "c.flac": _tags(album="Zorvembro (Remaster)", title=("Three",), tracknumber=("3",)),
        }
    )

    reading = read_tags(unit, store)

    assert reading.release is not None
    assert reading.files == 3
    assert reading.album == "Zorvembro" and reading.album_agree == 2
    assert reading.dissent == ("c.flac: album “Zorvembro (Remaster)”",)
    assert reading.numbered is True


def test_the_reading_says_what_is_missing_when_it_cannot_name() -> None:
    """`None` with reasons, because "cannot" without "why" is a dead end on screen."""
    from diglibrary.library.tagrelease import read_tags

    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": {
                "albumartist": ("Quarteto Zunca",),
                "album": ("Zorvembro",),
                "title": ("One",),
            },
            "b.flac": {"albumartist": ("Quarteto Zunca",), "album": ("Zorvembro",)},
        }
    )

    reading = read_tags(unit, store)

    assert reading.release is None
    assert "no plausible year in any file" in reading.missing
    assert "1 of 2 files have no title" in reading.missing


def test_a_collaboration_keeps_every_name_the_tag_credits() -> None:
    """A credit is several values, and reading the first alone loses the rest.

    This project writes a collaboration as one value per artist, so a player and
    Rekordbox can group by either name. Reading `values[0]` alone would read an
    album this application tagged itself back as its first artist only, and
    arranging that folder would take the co-artist off its name.
    """
    from diglibrary.library.tagrelease import read_tags

    unit = _unit("a.flac", "b.flac")
    both = ("Zamil Plem", "Vara De Zândido")
    store = Tags(
        {
            "a.flac": _tags(albumartist=both, title=("One",), tracknumber=("1",)),
            "b.flac": _tags(albumartist=both, title=("Two",), tracknumber=("2",)),
        }
    )

    reading = read_tags(unit, store)

    assert reading.release is not None
    assert [artist.name for artist in reading.release.artists] == list(both)
    # And the name the policy renders from it is the whole credit, which is the
    # only reason any of this matters.
    assert reading.artist == "Zamil Plem & Vara De Zândido"
    assert reading.artist_agree == 2 and reading.dissent == ()


def test_a_compilation_track_keeps_every_name_its_own_credit_holds() -> None:
    """The same field, one row down: a track credited to two writes two values."""
    from diglibrary.library.tagrelease import read_tags

    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": {
                "albumartist": ("Various Artists",),
                "artist": ("Tom Zaia", "Plassiano"),
                "album": ("Zambass",),
                "date": ("1998",),
                "title": ("One",),
                "tracknumber": ("1",),
            },
            "b.flac": {
                "albumartist": ("Various Artists",),
                "artist": ("Zeraldo Plampos",),
                "album": ("Zambass",),
                "date": ("1998",),
                "title": ("Two",),
                "tracknumber": ("2",),
            },
        }
    )

    reading = read_tags(unit, store)

    assert reading.release is not None
    first, second = reading.release.tracks
    assert [artist.name for artist in first.artists] == ["Tom Zaia", "Plassiano"]
    assert [artist.name for artist in second.artists] == ["Zeraldo Plampos"]


def test_one_title_repeated_on_every_file_does_not_name_the_tracks() -> None:
    """The path that renders a file name out of a tag must not render this one.

    Files whose every `TIT2` reads one site address would otherwise give a
    complete release with nothing in `missing`, and the arrangement offered
    would write `01. <site address>.mp3` once per file. *A title on every
    single track* is this module's rule, and a value that names none of them
    does not satisfy it.
    """
    from diglibrary.library.tagrelease import read_tags

    unit = _unit("01- zunto livre.mp3", "02- plimba 64.mp3")
    said = {
        "albumartist": ("Artista",),
        "album": ("Zunvelho",),
        "date": ("1980",),
        "title": ("www.example-downloads.com",),
    }
    store = Tags({"01- zunto livre.mp3": said, "02- plimba 64.mp3": said})

    reading = read_tags(unit, store)

    assert reading.release is None
    assert reading.titled == 0
    assert "all 2 files carry one same title, which names none of them" in reading.missing


def test_titles_that_differ_still_name_the_tracks() -> None:
    """The refusal is about one value standing for every track, and nothing else."""
    from diglibrary.library.tagrelease import read_tags

    unit = _unit("a.flac", "b.flac")
    common = {"albumartist": ("Quarteto Zunca",), "album": ("Zorvembro",), "date": ("1974",)}
    store = Tags(
        {
            "a.flac": {**common, "title": ("Primeiro",)},
            "b.flac": {**common, "title": ("Segundo",)},
        }
    )

    reading = read_tags(unit, store)

    assert reading.release is not None
    assert [track.title for track in reading.release.tracks] == ["Primeiro", "Segundo"]
    assert reading.missing == ()


@pytest.mark.parametrize(
    ("credits", "expected"),
    [
        # One artist on every track, a guest beside them on one: still their album.
        ((("Ana Zinco",), ("Ana Zinco",), ("Ana Zinco", "Beto Pardo")), None),
        # One credit of three people on every track is that credit, not three.
        ((("Ana Zinco, Beto Pardo & Ciro Lume",),) * 3, None),
        # Two credits with nobody in common: a split, credited to both.
        ((("Ana Zinco",), ("Beto Pardo",), ("Ana Zinco",)), ("Ana Zinco", "Beto Pardo")),
        # A split whose one side is itself several people.
        (
            (("Ana Zinco, Beto Pardo & Ciro Lume",), ("Zerda Vale",)),
            ("Ana Zinco, Beto Pardo & Ciro Lume", "Zerda Vale"),
        ),
        # More than two credits and nobody on every track: a compilation.
        ((("Ana Zinco",), ("Beto Pardo",), ("Ciro Lume",)), (VARIOUS_ARTISTS,)),
    ],
)
def test_who_an_album_read_from_its_files_is_credited_to(credits, expected) -> None:
    assert _credit_of_many(credits) == expected


@pytest.mark.parametrize(
    ("name", "year"),
    [
        ("Coletanea Zorvo 1979", 1979),
        ("Zorvo - Coletanea (1979) [FLAC]", 1979),
        ("Zorvo - Coletanea [1979] [FLAC]", 1979),
        ("2001 Zorvo", None),  # a number inside a title is not the album's year
        ("Zorvo (Ed. 1993)", None),  # nor is a designator's
        ("Zorvo (Remasterizado - 1977) (2022)", 2022),
        ("Zorvo (1979) (1980)", None),  # two years answer nothing
        ("Zorvo (0000)", None),
        # A year the name states between separators, which no bracket holds and
        # which is not the last word. The shape a live recording arrives in.
        ("Zorvo - 1979 - Coletanea [FLAC]", 1979),
        ("Zorvo -1979- Coletanea", 1979),
        ("1979 - Coletanea", 1979),
        # A date is not the album's year, and the same year said twice — once
        # between separators and once inside a date — is still one year.
        ("Zorvo - Coletanea, Zorvanda 1979-10-16 [MP3 320]", None),
        ("Zorvo - 1979 - Coletanea, Zorvanda 1979-10-16 [MP3 320]", 1979),
        ("Zorvo - Coletanea 1979/10 [FLAC]", None),
        ("Zorvo - Coletanea (Ao vivo, 1979-1980) [FLAC]", None),
        # The form this app writes outranks a year left over from the name the
        # folder had before: both are read, and the bracketed one answers.
        ("Zorvo - 1990 - Coletanea (1979) [FLAC]", 1979),
        # Two years of the same rank still answer nothing.
        ("Zorvo - 1979 - Coletanea - 1983 [FLAC]", None),
    ],
)
def test_the_year_a_folder_name_states(name, year) -> None:
    assert year_in_folder_name(name) == year


def test_a_year_only_the_folder_name_states_reaches_the_release() -> None:
    """The reader is wired, not merely correct.

    An album whose files carry everything but a year, in a folder that states
    one between separators: the shape a live recording arrives in. Before the
    reader was written as what disqualifies a year, such an album could not be
    arranged at all — the release came back ``None`` for want of a year its own
    folder name said twice.
    """
    import dataclasses

    from diglibrary.library.tagrelease import read_tags

    unit = _unit("01. One.mp3", "02. Two.mp3")
    unit = dataclasses.replace(
        unit, folder_path=Path("/music/Quarteto Zunca - 1972 - Zorvembro 1972-10-16 [mp3 320]")
    )
    store = Tags(
        {
            "01. One.mp3": {
                "albumartist": ("Quarteto Zunca",),
                "album": ("Zorvembro",),
                "title": ("One",),
                "tracknumber": ("1",),
            },
            "02. Two.mp3": {
                "albumartist": ("Quarteto Zunca",),
                "album": ("Zorvembro",),
                "title": ("Two",),
                "tracknumber": ("2",),
            },
        }
    )

    reading = read_tags(unit, store)

    assert reading.missing == ()
    assert reading.release is not None
    assert reading.release.released_on is not None
    assert reading.release.released_on.year == 1972
    assert reading.year_from == "folder"


def test_tags_that_lack_a_year_still_describe_the_album_as_far_as_they_go() -> None:
    """The complete reading refuses, and the sparse one carries every word that exists."""
    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": _tags(date=("",), title=("Zapa Plimbador",), tracknumber=("1",)),
            "b.flac": _tags(date=("",), title=("Vorca Carnival",), tracknumber=("2",)),
        }
    )

    reading = read_tags(unit, store)

    assert reading.release is None, "an unattended arrangement still takes a whole name or none"
    assert reading.missing == ("no plausible year in any file",)
    assert reading.sparse is not None
    assert reading.sparse.title == "Zorvembro"
    assert reading.sparse.released_on is None, "a year nobody stated was made up"
    assert [track.title for track in reading.sparse.tracks] == ["Zapa Plimbador", "Vorca Carnival"]
    assert reading.borrowed == ()


def test_a_track_with_no_title_is_named_by_its_file_and_that_is_said() -> None:
    """The file's name is the word the track is already read by."""
    unit = _unit("01 - Zapa Plimbador.flac", "02 - Vorca Carnival.flac")
    store = Tags(
        {
            "01 - Zapa Plimbador.flac": _tags(title=("Zapa Plimbador",), tracknumber=("1",)),
            "02 - Vorca Carnival.flac": _tags(tracknumber=("2",)),
        }
    )

    reading = read_tags(unit, store)

    assert reading.release is None
    assert reading.sparse is not None
    assert [track.title for track in reading.sparse.tracks] == ["Zapa Plimbador", "Vorca Carnival"]
    assert reading.borrowed == ("1 of 2 track titles are read from the file names",)


def test_no_word_is_taken_from_a_folder_name_that_does_not_state_artist_and_album() -> None:
    """`an album` names no artist, so the artist stays empty instead of being guessed."""
    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": {"title": ("Zapa Plimbador",), "tracknumber": ("1",)},
            "b.flac": {"title": ("Vorca Carnival",), "tracknumber": ("2",)},
        }
    )

    reading = read_tags(unit, store)

    assert reading.sparse is not None
    assert reading.sparse.artists == ()
    assert reading.sparse.title == ""
    assert reading.borrowed == ()


def test_a_complete_reading_carries_no_sparse_one() -> None:
    """One release per reading: the sparse one exists only where the whole one does not."""
    unit = _unit("a.flac", "b.flac")
    store = Tags(
        {
            "a.flac": _tags(title=("Zapa Plimbador",), tracknumber=("1",)),
            "b.flac": _tags(title=("Vorca Carnival",), tracknumber=("2",)),
        }
    )

    reading = read_tags(unit, store)

    assert reading.release is not None and reading.sparse is None
