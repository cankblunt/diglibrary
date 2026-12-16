"""Which cards ask for their sleeve when a screen is arrived at, run rather than read.

A sleeve is not a cheap question: the server answers it by reading the album
off the disk, so asking for one card too many is paid for once per card. The
test that matters is therefore about *which* cards ask, and the source reads
the same whether the answer is twelve or the whole shelf — `getClientRects()`
is empty only for an element nothing lays out, so a card far below the fold
passed a test meant to say it was on screen.

Skipped where `node` is not installed; nothing here is a dependency of the
application, only of checking it.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import pytest
from tests.ui.node_program import run_node

SCRIPT = Path(__file__).resolve().parents[2] / "src/diglibrary/ui/web/app.js"

pytestmark = pytest.mark.skipif(
    shutil.which("node") is None, reason="node is not installed on this machine"
)

# A window 800 tall, and cards placed in it by the test. `card(top, height)`
# puts one where it says; `filled` is a card whose picture has already arrived,
# which is the one case that was never in question.
HARNESS = """
const asked = [];
function requestCover(unitId) { asked.push(unitId); }
const window = { innerHeight: 800, innerWidth: 1200 };
const cards = [];
let nextId = 1;
function card(top, height, { filled = false, laidOut = true } = {}) {
  const id = nextId++;
  cards.push({
    dataset: { unitId: String(id) },
    querySelector: (what) =>
      what === ".card-cover-placeholder" && !filled ? { tag: "div" } : null,
    getBoundingClientRect: () =>
      laidOut
        ? { top, bottom: top + height, left: 0, right: 300, width: 300, height }
        : { top: 0, bottom: 0, left: 0, right: 0, width: 0, height: 0 },
    // The other way a card can be asked where it is. Answered too, so that
    // this harness can run the reading that was replaced as well as the one
    // that replaced it: a card below the fold has rects, which is the whole
    // defect, and a guard that cannot run the defect proves nothing.
    getClientRects: () => (laidOut ? [{ top, bottom: top + height }] : []),
  });
  return id;
}
const document = {
  documentElement: { clientHeight: 800, clientWidth: 1200 },
  querySelectorAll: (what) => (what === "[data-unit-id]" ? cards : []),
};
"""


def _run(body: str) -> dict:
    """Run `requestVisibleCovers` in node and report which cards asked."""
    source = SCRIPT.read_text(encoding="utf-8")
    margin = re.search(r"\nconst COVER_MARGIN = \d+;", source)
    assert margin, "no COVER_MARGIN to read, so this guard is looking at the wrong file"
    found = re.search(r"\nfunction requestVisibleCovers\(\) \{[\s\S]+?\n\}", source)
    assert found, "no requestVisibleCovers() to run"
    answer = run_node(HARNESS + margin.group(0) + found.group(0) + body)
    return json.loads(answer.stdout.strip())


def test_a_card_far_below_the_fold_does_not_ask_for_its_sleeve() -> None:
    """The shelf holds thousands of cards and the window draws a dozen.

    Measured on a real library before this was a position rather than a box:
    one arrival at the Library asked for 2,386 albums in a window drawing
    twelve, and the server answered each by reading an album off the disk.
    """
    said = _run("""
        const onScreen = [card(0, 240), card(260, 240), card(520, 240)];
        const justBelow = card(900, 240);          // inside the margin
        const farBelow = [];
        for (let i = 0; i < 2000; i += 1) farBelow.push(card(1200 + i * 240, 240));
        const above = card(-900, 240);
        requestVisibleCovers();
        console.log(JSON.stringify({ asked, onScreen, justBelow, above, shelf: cards.length }));
        """)

    assert said["shelf"] == 2005, "the shelf under test is a large one"
    assert said["asked"] == said["onScreen"] + [
        said["justBelow"]
    ], "only the cards on screen, and the one the observer's own margin reaches, ask"
    assert said["above"] not in said["asked"], "a card scrolled past does not ask again"


def test_a_card_whose_picture_already_arrived_is_not_asked_for_again() -> None:
    """The placeholder is what says a card is still waiting for its sleeve."""
    said = _run("""
        const waiting = card(0, 240);
        card(260, 240, { filled: true });
        requestVisibleCovers();
        console.log(JSON.stringify({ asked, waiting }));
        """)

    assert said["asked"] == [said["waiting"]]


def test_a_card_nothing_lays_out_does_not_ask() -> None:
    """A screen that is not in front holds cards with no box at all.

    This is the one question the rect count was really answering, and it is
    kept: the Library's cards are built whether its screen is in front or not.
    """
    said = _run("""
        const drawn = card(0, 240);
        card(0, 240, { laidOut: false });
        requestVisibleCovers();
        console.log(JSON.stringify({ asked, drawn }));
        """)

    assert said["asked"] == [said["drawn"]]
