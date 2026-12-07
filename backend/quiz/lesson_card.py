"""The short lesson shown before a practice quiz, on the learner's weakest kind
of question (both groups alike).

The card is one section of that lesson's written notes (utils/lesson_notes.py):
the idea, the steps, and one worked example. The kind is the weakest one in
the learner's answers so far (backend/quiz/progress_by_type.py) once it has
enough answers; before that, the kind they missed most in their last quiz.
Nothing is generated: every word comes from the checked notes.
"""
from backend.quiz.progress_by_type import progress_by_type
from backend.quiz.revision import _FAMILY_SECTIONS, missed_by_lesson


def lesson_card(topic_id, attempts):
    """{"family", "lesson", "title", "idea", "steps", "example"} or None."""
    from utils.lesson_notes import LESSON_NOTES
    notes = LESSON_NOTES.get(topic_id) or []
    if not notes or not attempts:
        return None
    family = lesson = None
    # The lowest-rated kind even at 100%, as the study has always chosen it.
    lowest = progress_by_type(topic_id, attempts)["lowest"]
    if lowest:
        family, lesson = lowest["name"], lowest["lesson"]
    else:
        last = sorted(attempts, key=lambda a: str(a.get("timestamp", "")))[-1]
        groups = [g for g in missed_by_lesson(topic_id, last.get("question_results") or [])
                  if g["lesson_index"] is not None]
        if groups:
            family, lesson = groups[0]["families"][0], groups[0]["lesson_index"]
    if family is None or lesson is None or lesson >= len(notes):
        return None
    sections = notes[lesson].get("sections") or []
    index = (_FAMILY_SECTIONS.get(family) or [0])[0]
    if index >= len(sections):
        return None
    section = sections[index]
    examples = section.get("examples") or []
    return {"family": family, "lesson": lesson, "title": section.get("title"),
            "idea": section.get("idea"), "steps": section.get("steps") or [],
            "example": examples[0] if examples else None}
