"""Which lesson each missed question belongs to, for the "What to revise" tab.

The results and review pages say only which questions were missed in which
lesson, and link to that lesson's notes, which hold the explanations and
worked examples. Nothing from the notes is repeated here, so the advice stays
specific to the quiz.

Written questions carry a family label, which decides (family_of). Questions
the model writes have none, so they are placed by the words in them. The rules
are checked in order, and the first that matches wins: interest before
percentages, because an interest question also has a percent sign; mixtures
before percentages, because a salt solution is given as a percentage.
"""
import re

# Quantitative Aptitude's lessons, as in utils/constants.SUBMODULE_DEFINITIONS.
QA_LESSONS = ["Percentages", "Ratio and Proportion", "Speed, Distance and Time",
              "Time and Work"]

# Logical Reasoning's lessons, and the lesson that teaches each family. Every
# written Logical Reasoning question carries its family, so there are no
# wording rules for this topic: a question without a label is left unplaced
# rather than guessed at with the aptitude rules.
LR_LESSONS = ["Series and analogies", "Coding and decoding", "Blood relations and directions",
              "Seating and ranking arrangements"]
LR_LESSON_OF = {"Number series": 0, "Letter series": 0, "Analogies": 0, "Odd one out": 0,
                "Letter coding": 1, "Number coding": 1,
                "Blood relations": 2, "Direction sense": 2,
                "Ranking and order": 3, "Seating arrangement": 3}

# The topics whose questions are placed in lessons.
TOPIC_LESSONS = {"qa": QA_LESSONS, "lr": LR_LESSONS}

_QA_RULES = [
    ("Simple interest", 0, r"interest|per annum"),
    ("Mixtures", 1, r"\bmix|alloy|solution|\bmilk\b|blend|\bsalt|brine|syrup|\bacid|alcohol|"
                    r"juice|\bwine\b|replaced with water|evaporat"),
    ("Time and work", 3, r"\bjobs?\b|\bwork(s|ing|ed)?\b|\bpipes?\b|\btaps?\b|\bfills?\b|"
                         r"\bempt|cistern|food for|efficient|"
                         r"\b(men|women|boys|workers?|machines|masons|printers|pumps|crews?|painters?|"
                         r"soldiers)\b[^.]*\b(days?|hours?)\b"),
    ("Ratios", 1, r"\bmap\b|\bshadow"),
    ("Speed, distance and time", 2, r"km/h|m/s|\bspeed|\btrains?\b|travel|journey|\bboat|"
                                    r"stream|distance|\bdrives?\b|cyclist|\brid(es|ing)\b|\bkm\b|"
                                    r"\brace\b|\blaps?\b|\btrack\b|escalator|walkway"),
    ("Partnership", 1, r"partner|business|invest|capital|venture|contribut|"
                       r"\bfor (a full )?\d+[- ]months?\b"),
    ("Ages", 1, r"\bages?\b|years old|\bolder\b|\byounger\b|\bborn\b|years ago|years from now"),
    ("Averages", 1, r"\baverage|\bmean\b"),
    ("Profit and loss", 0, r"profit|\bloss\b|\bgain|cost price|selling price|discount|marked|"
                           r"\bsold\b|\bsells?\b|shopkeeper"),
    ("Ratios", 1, r"ratio|\d+\s*:\s*\d+|proportion|\bshared?\b|divided?\b|\bcosts?\b|"
                  r"at the same (rate|moment|speed|pace)"),
    ("Percentages", 0, r"%|percent"),
    ("Numbers and fractions", 1, r"consecutive|\bnumbers?\b|\d+/\d+|\bcoins?\b|"
                                 r"(one|two)-(third|fifth)s?|half of"),
]
_QA_COMPILED = [(name, lesson, re.compile(pattern, re.I)) for name, lesson, pattern in _QA_RULES]


def qa_family(text):
    """(family name, lesson index) for a Quantitative Aptitude question, or None."""
    for name, lesson, pattern in _QA_COMPILED:
        if pattern.search(text or ""):
            return name, lesson
    return None


# Written questions carry a family label; two labels are named differently
# from the lessons' families.
_LABEL_NAMES = {"Ratio and proportion": "Ratios", "Ages and number shares": "Ages"}
_LESSON_OF = {name: lesson for name, lesson, _ in _QA_RULES}


def family_of(question, topic_id=None):
    """(family name, lesson index) for a question: its written family label
    when it has one, else, for Quantitative Aptitude, the wording rules, which
    are only a guess and are kept for model-written questions. The two topics'
    family names do not overlap, so a label alone decides its topic."""
    if not isinstance(question, dict):
        return None
    if question.get("family") in LR_LESSON_OF:
        return question["family"], LR_LESSON_OF[question["family"]]
    if topic_id == "lr":
        return None
    found = qa_family(question.get("text", ""))
    name = _LABEL_NAMES.get(question.get("family"), question.get("family"))
    if name in _LESSON_OF:
        # "Ages and number shares" also holds number puzzles, which the
        # lessons teach under numbers and fractions.
        if name == "Ages" and found and found[0] == "Numbers and fractions":
            return found
        return name, _LESSON_OF[name]
    return found


def missed_by_lesson(topic_id, question_results):
    """The missed questions of an attempt, grouped by lesson.

    Returns a list of {"lesson", "lesson_index", "questions", "families",
    "kinds"} (kinds: the families other than the lesson's own name),
    the lesson with most misses first (lesson order on a tie), where
    "questions" are 1-based positions in the quiz.
    Empty for a topic without lesson mapping, or when nothing was missed.
    """
    if topic_id not in TOPIC_LESSONS:
        return []
    groups = {}
    for position, q in enumerate(question_results or [], start=1):
        if not isinstance(q, dict) or q.get("is_correct"):
            continue
        found = family_of(q, topic_id)
        if not found:
            # Listed, not dropped: a miss the rules cannot place still counts.
            group = groups.setdefault(None, {"lesson": "Other questions", "lesson_index": None,
                                             "questions": [], "families": []})
            group["questions"].append(position)
            continue
        family, lesson = found
        group = groups.setdefault(lesson, {"lesson": TOPIC_LESSONS[topic_id][lesson], "lesson_index": lesson,
                                           "questions": [], "families": []})
        group["questions"].append(position)
        if family not in group["families"]:
            group["families"].append(family)
    for group in groups.values():
        # The kinds worth naming beside the lesson: "Percentages" beside the
        # Percentages lesson says nothing, "Profit and loss" does.
        group["kinds"] = [f for f in group["families"] if f.lower() != group["lesson"].lower()]
    # Lessons by most misses, then lesson order; the unplaced group last.
    return sorted(groups.values(), key=lambda g: (g["lesson_index"] is None, -len(g["questions"]),
                                                  g["lesson_index"] if g["lesson_index"] is not None else 0))


# Which sections of a lesson's notes (utils/lesson_notes.py) teach a family.
_FAMILY_SECTIONS = {
    "Percentages": [0], "Profit and loss": [1], "Simple interest": [2],
    "Ratios": [0], "Numbers and fractions": [0], "Partnership": [1], "Mixtures": [2],
    "Ages": [3], "Averages": [3],
    "Speed, distance and time": [0, 1],
    "Time and work": [0, 1],
    # Logical Reasoning: one section per family, in each lesson's own order.
    "Number series": [0], "Letter series": [1], "Analogies": [2], "Odd one out": [3],
    "Letter coding": [0], "Number coding": [1],
    "Blood relations": [0], "Direction sense": [1],
    "Ranking and order": [0], "Seating arrangement": [1],
}


def _missed(number, q, hide_key):
    return {
        "number": number,
        "text": q.get("text"),
        "selected": q.get("selected_answer"),
        "correct": None if hide_key else q.get("correct_answer"),
        "why": None if hide_key else (q.get("explanation") or q.get("feedback")),
        # A figure question cannot be read again without its figure.
        "figure": q.get("figure"),
        "figure_alt": q.get("figure_alt"),
    }


def revision_sheet(topic_id, question_results, hide_key=False):
    """The printable revision sheet: for each lesson with misses, why the
    answers went wrong and how to get them right.

    Each entry has the missed questions (with the correct answer and its
    explanation unless `hide_key`, as on a starting quiz), the lesson's
    mistakes to avoid, and only the sections of its notes that teach the
    kinds of question missed. Empty for a topic without lesson notes.
    """
    from utils.lesson_notes import LESSON_NOTES
    notes = LESSON_NOTES.get(topic_id) or []
    results = question_results or []
    if topic_id not in TOPIC_LESSONS:
        # No lesson mapping or notes for this topic yet: list what was missed,
        # with its solution, rather than rules every learner gets.
        missed = [_missed(n, q, hide_key) for n, q in enumerate(results, start=1)
                  if isinstance(q, dict) and not q.get("is_correct")]
        return [{"lesson": "Questions you missed", "missed": missed, "mistakes": [], "sections": []}] if missed else []
    sheet = []
    for group in missed_by_lesson(topic_id, results):
        index = group["lesson_index"]
        lesson_notes = notes[index] if index is not None and index < len(notes) else None
        # A lesson whose notes are not written yet still lists its misses.
        lesson_notes = lesson_notes or {"sections": [], "mistakes": []}
        wanted = []
        for family in group["families"]:
            for i in _FAMILY_SECTIONS.get(family, []):
                if i not in wanted and i < len(lesson_notes["sections"]):
                    wanted.append(i)
        missed = [_missed(n, results[n - 1], hide_key) for n in group["questions"]]
        sheet.append({
            "lesson": group["lesson"],
            "missed": missed,
            "mistakes": lesson_notes.get("mistakes", []),
            "sections": [lesson_notes["sections"][i] for i in sorted(wanted)],
        })
    return sheet
