"""The short personal summary at the top of the review page.

Built from facts computed out of the learner's own answers, so it is never
generic: one real strength, the kind of
question that cost the most marks (with the question numbers), and one next
step taken from the written notes. A plain version is written from the facts
at once. The model may then rewrite it into easier prose, but only from those
facts: a check rejects any text that names a question or kind of question not
in them, praises, or guesses at the learner's reasoning, and the plain version
stays.
"""
import json
import re

from backend.quiz.progress_by_type import progress_by_type
from backend.quiz.revision import LR_LESSON_OF, _FAMILY_SECTIONS, missed_by_lesson

ALL_KINDS = ["Simple interest", "Percentages", "Profit and loss", "Ratios", "Numbers and fractions",
             "Partnership", "Mixtures", "Ages", "Averages", "Speed, distance and time", "Time and work",
             *LR_LESSON_OF]
PRAISE = re.compile(r"\b(great|excellent|amazing|awesome|fantastic|well done|good job|keep it up|"
                    r"brilliant|impressive|nice work|proud)\b", re.I)
# The strength is counted over every quiz on the topic, the score over this
# quiz alone; a sentence giving the strength's count must say which it is.
ACROSS = re.compile(r"\b(so far|across (your|all|every)|in all your|over (your|all)|all your quizzes)\b", re.I)
GUESSING = re.compile(r"\b(you (probably|may have|might have|must have|seem to have) "
                      r"(thought|assumed|confused|forgot|guessed|rushed))\b", re.I)


def summary_facts(topic_id, question_results, topic_attempts):
    """What the summary may say, all from the learner's own answers."""
    results = question_results or []
    facts = {"right": sum(1 for q in results if q.get("is_correct")), "total": len(results),
             "strength": None, "main_cost": None, "method": None, "notes": None}
    types = progress_by_type(topic_id, topic_attempts)
    if types["strongest"]:
        s = types["strongest"]
        facts["strength"] = {"kind": s["name"], "right": s["right"], "total": s["total"]}
    groups = [g for g in missed_by_lesson(topic_id, results) if g["lesson_index"] is not None]
    if groups:
        g = groups[0]
        kind = g["families"][0]
        facts["main_cost"] = {"kind": kind, "questions": g["questions"], "lesson": g["lesson"],
                              "lesson_index": g["lesson_index"]}
        facts["notes"] = g["lesson"]
        from utils.lesson_notes import LESSON_NOTES
        notes = LESSON_NOTES.get(topic_id) or []
        if g["lesson_index"] < len(notes):
            sections = notes[g["lesson_index"]].get("sections") or []
            index = (_FAMILY_SECTIONS.get(kind) or [0])[0]
            if index < len(sections) and sections[index].get("steps"):
                facts["method"] = sections[index]["steps"][0]
    return facts


def _questions(numbers):
    named = [f"Q{n}" for n in numbers]
    return named[0] if len(named) == 1 else ", ".join(named[:-1]) + " and " + named[-1]


def plain_summary(facts):
    """The summary written from the facts alone, with no model."""
    parts = []
    if facts["total"] and facts["right"] == facts["total"]:
        parts.append(f"You answered all {facts['total']} correctly.")
    if facts["strength"]:
        s = facts["strength"]
        parts.append(f"Your strongest kind of question so far is {s['kind'].lower()}: "
                     f"{s['right']} of {s['total']} right.")
    if facts["main_cost"]:
        m = facts["main_cost"]
        parts.append(f"Most of the marks you lost were on {m['kind'].lower()}: "
                     f"{_questions(m['questions'])}.")
        if facts["method"]:
            parts.append(f"The step to practice: {facts['method'].rstrip('.')}.")
        parts.append(f"The {m['lesson']} notes work through it, and your next practice quiz "
                     f"brings this kind of question back.")
    return " ".join(parts)


def model_prompt(facts):
    return (
        "Write a short summary for a learner who has just finished a practice quiz. "
        "Use only the facts in the JSON below. Write 2 to 4 sentences, addressed to the learner as "
        "\"you\", plain and specific: say the strength if there is one, what cost the most marks "
        "(name the question numbers), and the one step to practice. \"right\" and \"total\" count this "
        "quiz only; the strength is counted across all the learner's quizzes on the topic, so if you give "
        "its numbers, say \"across your quizzes so far\". Do not praise or encourage, "
        "do not guess why they chose an answer, and do not mention any question number or kind of "
        "question that is not in the facts. Write \"practice\" for both the noun and the verb, "
        "never \"practise\", as the rest of the site does. Return JSON: {\"summary\": \"...\"}\n\n"
        f"Facts: {json.dumps(facts)}")


def validate_summary(text, facts):
    """None if the model's text may be shown; otherwise why not."""
    if not isinstance(text, str) or not text.strip():
        return "empty"
    if len(text) > 700:
        return "too long"
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
    if not 1 <= len(sentences) <= 5:
        return "wrong length"
    allowed = set((facts.get("main_cost") or {}).get("questions") or [])
    for n in re.findall(r"\bQ(?:uestion)?\s*(\d+)\b", text, re.I):
        if int(n) not in allowed:
            return f"names Q{n}, which is not in the facts"
    # A lesson's name may contain a kind ("Series and analogies" holds
    # "Analogies"), so the lesson the facts point to is taken out first.
    lesson = (facts.get("main_cost") or {}).get("lesson")
    scanned = re.sub(re.escape(lesson), " ", text, flags=re.I) if lesson else text
    named = {k for k in ALL_KINDS if re.search(r"\b" + re.escape(k) + r"\b", scanned, re.I)}
    # The kinds in the facts, and the lesson whose notes it points to
    # ("Percentages" is both a lesson and a kind of question).
    known = {(facts.get("strength") or {}).get("kind"), (facts.get("main_cost") or {}).get("kind"),
             (facts.get("main_cost") or {}).get("lesson")}
    if named - known:
        return f"names {sorted(named - known)[0]}, which is not in the facts"
    strength = facts.get("strength")
    if strength:
        count = re.compile(rf"\b{strength['right']}\s*(of|out of|/)\s*{strength['total']}\b")
        # The strength by its name, a word of its name ("speed" for "Speed,
        # distance and time") or by calling it a strength.
        stems = [w[:5] for w in re.findall(r"[a-z]+", strength["kind"].lower()) if len(w) > 3]
        about_strength = re.compile(r"\b(strength|strong|best|" + "|".join(map(re.escape, stems)) + ")", re.I)
        # When this quiz's own score is the same pair of numbers, a sentence
        # that does not point at the strength is about this quiz.
        same_as_score = (strength["right"], strength["total"]) == (facts.get("right"), facts.get("total"))
        for sentence in sentences:
            if count.search(sentence) and not ACROSS.search(sentence) and (
                    about_strength.search(sentence) or not same_as_score):
                return "gives the strength's count without saying it covers every quiz"
    if PRAISE.search(text):
        return "praises"
    if GUESSING.search(text):
        return "guesses at the learner's reasoning"
    return None


def model_summary(facts, client):
    """The model's version if it passes validate_summary, else None."""
    if not (facts.get("main_cost") or facts.get("strength")):
        return None
    # Room for the reasoning as well as the text, at low effort: a small
    # budget can be spent on reasoning before anything is written.
    reply = client.complete_json(model_prompt(facts), max_tokens=1500, temperature=0.2,
                                 reasoning_effort="low")
    text = (reply or {}).get("summary") if isinstance(reply, dict) else None
    return text.strip() if text and validate_summary(text, facts) is None else None
