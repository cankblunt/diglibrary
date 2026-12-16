"""The veil over a drag, run rather than read.

The veil is raised and lowered by a count of `dragenter` against `dragleave`,
and a count is a latch: a `dragenter` whose `dragleave` never arrives leaves
the count above zero for the life of the window. Nothing about the source says
so — every line is right, and the defect is in what the count assumes.

Run here over the listeners themselves, with a clock the test moves, because
the thing under test is what happens *after* an event that does not come.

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

# Everything the three listeners touch and nothing else, so that anything they
# reach for which is not here fails loudly. The clock and the timers are the
# test's: a watchdog measured against the real clock would make this a test
# that waits.
HARNESS = """
const listeners = {};
const bodyClasses = new Set();
const document = {
  body: {
    classList: {
      toggle: (name, on) => (on ? bodyClasses.add(name) : bodyClasses.delete(name)),
    },
  },
  addEventListener: (name, run) => { listeners[name] = run; },
};
const state = { adopting: 0 };
const $ = () => ({ set textContent(_) {} });
const STR = { adopting: "Adding..." };
let switched = 0;
function switchTab() { switched += 1; }
function ensurePolling() {}
function renderGrid() {}
function toastError() {}
const api = () => ({ adopt_dropped: async () => ({}) });

let now = 1000;
const timers = new Map();
let nextTimer = 1;
const Date = { now: () => now };
const setInterval = (run, every) => {
  timers.set(nextTimer, { run, every, next: now + every });
  return nextTimer++;
};
const clearInterval = (id) => { timers.delete(id); };
function tick(ms) {
  const until = now + ms;
  for (;;) {
    let due = null;
    for (const [id, timer] of timers) {
      if (timer.next <= until && (due === null || timer.next < due.next)) due = timer;
    }
    if (due === null) break;
    now = due.next;
    due.next = now + due.every;
    due.run();
  }
  now = until;
}

const files = { types: ["Files"] };
const event = () => ({ dataTransfer: files, preventDefault() {} });
const veil = () => bodyClasses.has("is-dropping");
// A drag that crosses `enters` elements and is seen to leave `leaves` of them.
// They differ when a row the pointer is over is taken off the page by a redraw.
function drag(enters, leaves) {
  const before = switched;
  for (let i = 0; i < enters; i += 1) listeners.dragenter(event());
  const raised = switched > before;
  for (let i = 0; i < leaves; i += 1) listeners.dragleave();
  return raised;
}
"""


def _run(body: str) -> dict:
    """Run the drag listeners in node and report what the window was left like."""
    source = SCRIPT.read_text(encoding="utf-8")
    found = re.search(r"\nlet dragDepth = 0;[\s\S]+?\n\}\);\n(?=\n\$\(\"choose-folder\"\))", source)
    assert found, "no drag listeners to run, so this guard is looking at the wrong file"
    return json.loads(run_node(HARNESS + found.group(0) + body).stdout.strip())


def test_a_drag_that_leaves_everything_it_entered_takes_the_veil_with_it() -> None:
    """The ordinary gesture: the veil goes up on arrival and comes down on leaving."""
    said = _run("""
        const raised = drag(3, 3);
        console.log(JSON.stringify({ raised, veilAfter: veil() }));
        """)

    assert said["raised"] is True, "crossing the window raises the veil"
    assert said["veilAfter"] is False, "and leaving it takes the veil down"


def test_a_dragleave_that_never_arrives_does_not_latch_the_window() -> None:
    """One lost `dragleave` used to cost the window every later drag.

    The count stayed above zero, so the veil stayed drawn over a window nothing
    was being dragged over, and `dragDepth === 1` was never true again — no
    later drag raised anything at all. Both halves are asserted, because the
    second is the one the user meets second and reports as a different fault.
    """
    said = _run("""
        drag(3, 3);
        drag(3, 2);               // a row went off the page under the pointer
        const stuckAtOnce = veil();
        tick(2500);               // and nothing more is heard from the drag
        const stuckAfterSilence = veil();
        const raisedAgain = drag(3, 3);
        console.log(JSON.stringify({
          stuckAtOnce, stuckAfterSilence, raisedAgain, veilAfter: veil(),
        }));
        """)

    assert said["stuckAtOnce"] is True, "the veil is still up the moment the leave is missed"
    assert said["stuckAfterSilence"] is False, "and a drag nothing is heard from has ended"
    assert said["raisedAgain"] is True, "the next drag raises the veil, as it always should"
    assert said["veilAfter"] is False, "and takes it down again"


def test_a_drag_held_still_over_the_window_keeps_the_veil() -> None:
    """Silence is the window hearing nothing, not the pointer standing still.

    The platform iterates over whatever is under the pointer and the page hears
    it, so a drag held in one place goes on saying so. A watchdog that read a
    motionless pointer as a finished drag would take the veil down under
    somebody still holding the folder.
    """
    said = _run("""
        listeners.dragenter(event());
        for (let i = 0; i < 20; i += 1) { tick(350); listeners.dragover(event()); }
        console.log(JSON.stringify({ heldFor: 20 * 350, veil: veil() }));
        """)

    assert said["veil"] is True, "seven seconds of a held drag is not silence"


def test_the_drop_takes_the_veil_down_and_leaves_nothing_running() -> None:
    """A dropped folder ends the drag outright, watchdog included."""
    said = _run("""
        drag(2, 0);
        listeners.drop(event());
        console.log(JSON.stringify({ veilAfter: veil(), timersLeft: timers.size }));
        """)

    assert said["veilAfter"] is False, "the drop takes the veil down"
    assert said["timersLeft"] == 0, "and leaves no timer watching a drag that is over"
