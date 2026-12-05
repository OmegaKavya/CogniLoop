"""Stock advice and time verdicts must not come back into learner-facing text.

Participants called the old advice generic filler: the same sentences, rules
and drills after every quiz, whatever the answers were. Advice is built from
the learner's own answers instead. Time is shown as a plain fact ("12.4 s"),
never as a verdict: taking longer to read or check is not a gap.

The scan covers everything that renders or returns text to a learner, and
skips comment lines, where the phrases are quoted to explain their removal.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCANNED = ["app.py", "backend", "utils", os.path.join("frontend", "templates")]

BANNED = [
    # Stock advice that every learner received.
    "Great focus on the core concept",
    "Review the key principles",
    "Worth revising",
    "Quick drills",
    "Rules to remember",
    # Time presented as a verdict.
    "Rushed guess",
    "Took long",
    "Fast pace",
]

COMMENT = re.compile(r"^\s*(#|//|\{#|<!--|\*)")


def _files():
    for entry in SCANNED:
        path = os.path.join(ROOT, entry)
        if os.path.isfile(path):
            yield path
            continue
        for folder, _, names in os.walk(path):
            if "__pycache__" in folder:
                continue
            for name in names:
                if name.endswith((".py", ".html", ".js")):
                    yield os.path.join(folder, name)


def test_no_stock_advice_or_time_verdicts_in_learner_facing_text():
    found = []
    for path in _files():
        with open(path, encoding="utf-8") as handle:
            for number, line in enumerate(handle, start=1):
                if COMMENT.match(line):
                    continue
                for phrase in BANNED:
                    if phrase.lower() in line.lower():
                        found.append(f"{os.path.relpath(path, ROOT)}:{number}: {phrase}")
    assert not found, "stock advice or a time verdict is back:\n" + "\n".join(found)
