""""What to revise" names the lesson behind each missed question.

The results and review pages list the missed questions by lesson and link to
that lesson's notes; the revision sheet adds why each went wrong and how to
get it right, from the same notes.
"""
from backend.quiz.easy_pool import EASY_POOL
from backend.quiz.probe_sets import PROBE_FORMS
from backend.quiz.revision import QA_LESSONS, missed_by_lesson, qa_family, revision_sheet

# The easy pool is written in ten labelled families of twenty, in this order.
_EASY_FAMILY_LESSONS = [0, 0, 0, 1, 1, 2, 3, 1, 1, 1]


def test_easy_pool_questions_land_in_their_lesson():
    """The wording rules, still used for model-written questions, checked on
    the 200 easy questions written in blocks of 20."""
    questions = EASY_POOL["qa"][:200]
    misses = [q["text"] for i, q in enumerate(questions)
              if (qa_family(q["text"]) or (None, None))[1] != _EASY_FAMILY_LESSONS[i // 20]]
    # Five borderline unit-rate questions (fuel per km, pages per minute) sit
    # in another lesson; anything more means a rule has started to misfire.
    assert len(misses) <= 5, misses


def test_written_questions_are_filed_by_their_family_label():
    from backend.quiz.revision import family_of
    for i, q in enumerate(EASY_POOL["qa"][:200]):
        assert family_of(q)[1] == _EASY_FAMILY_LESSONS[i // 20], q["text"][:60]


def test_every_starting_and_check_question_has_the_right_lesson():
    expected = {"Profit and loss": 0, "Percentages": 0, "Ratios": 1,
                "Speed, distance and time": 2, "Time and work": 3}
    for form in PROBE_FORMS["qa"].values():
        for q in form:
            family, lesson = qa_family(q["text"])
            assert expected[family] == lesson, q["text"]
    rigged = "A shopkeeper's scale is rigged: when it shows 1 kg, the customer gets 900 g."
    assert qa_family(rigged)[0] != "Ratios"


def test_missed_questions_are_grouped_by_lesson_with_the_largest_first():
    results = [
        {"text": "A train at 72 km/h passes a pole.", "is_correct": False},
        {"text": "A and B finish a job in 12 and 24 days.", "is_correct": False},
        {"text": "Pipes fill a tank in 6 and 9 hours.", "is_correct": False},
        {"text": "Rs 1,440 is shared in the ratio 5:7.", "is_correct": True},
    ]
    groups = missed_by_lesson("qa", results)
    assert [g["lesson"] for g in groups] == ["Time and Work", "Speed, Distance and Time"]
    assert groups[0]["questions"] == [2, 3] and groups[1]["questions"] == [1]
    assert missed_by_lesson("os", results) == []
    assert missed_by_lesson("qa", [dict(r, is_correct=True) for r in results]) == []
    assert QA_LESSONS[groups[0]["lesson_index"]] == "Time and Work"


def test_the_revision_sheet_explains_and_hides_the_key_when_asked():
    results = [{"text": "Tea at Rs 200 and Rs 300 a kg is mixed to cost Rs 240.",
                "is_correct": False, "selected_answer": "1:1", "correct_answer": "3:2",
                "explanation": "Alligation gives 60:40."}]
    sheet = revision_sheet("qa", results)
    assert sheet[0]["lesson"] == "Ratio and Proportion"
    assert sheet[0]["missed"][0]["correct"] == "3:2"
    assert [s["title"] for s in sheet[0]["sections"]] == ["Mixtures"]
    assert sheet[0]["mistakes"]
    held = revision_sheet("qa", results, hide_key=True)[0]["missed"][0]
    assert held["correct"] is None and held["why"] is None and held["selected"] == "1:1"


# --- The pages ---------------------------------------------------------------
import re
import uuid

from backend import config
from backend.repositories.core_repositories import quiz_repo


def _register(client):
    email = f"rev-{uuid.uuid4().hex[:10]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "R", "email": email, "password": "pw-test-pw"})
    with client.session_transaction() as sess:
        return sess['user_id']


def _attempt(user_id, n, probe, mastery, ts, mastery_before=None, score=50.0):
    attempt = {
        "attempt_id": f"{user_id}-rev{n}", "user_id": user_id, "topic_id": "qa",
        "topic_name": "Quantitative Aptitude", "timestamp": ts, "score": score,
        "mastery": mastery, "avg_time": 20, "total_time": 40,
        "adaptation": {"speed_label": "Steady"}, "behavior_cluster": "General Learner",
        "recommendation": "r", "ai_insights": {"summary": "s", "resources": []},
        "quiz_meta": {"probe": probe, "timer_seconds": 60},
        "question_results": [
            {"id": "1", "text": "A train at 72 km/h passes a 100 m platform.", "is_correct": False,
             "selected_answer": "10 s", "correct_answer": "15 s", "time_taken": 41,
             "explanation": "Add the platform to the train's length."},
            {"id": "2", "text": "A finishes a job in 12 days.", "is_correct": True,
             "selected_answer": "8 days", "correct_answer": "8 days", "time_taken": 30},
        ],
    }
    if mastery_before is not None:
        attempt["mastery_before"] = mastery_before
    quiz_repo.add_attempt(attempt)
    return attempt["attempt_id"]


def test_review_page_shows_answers_and_where_marks_went_and_the_real_change(client):
    user_id = _register(client)
    _attempt(user_id, 1, "pre", 0.24, "2026-12-05T10:00:00")
    practice = _attempt(user_id, 2, None, 0.31, "2026-12-05T10:10:00")
    html = client.get(f"/quiz-review/{practice}").get_data(as_text=True)
    assert "Where you lost marks" in html and "Your answers" in html
    # No pointer cards, model advice or outside links: generic filler.
    for gone in ("Open the notes", "What to revise", "More practice", "Concepts to revise"):
        assert gone not in html
    # The estimate before this quiz is the one after the previous quiz, not
    # "after minus 8 points".
    assert "went from 24% to <b>31%</b>" in html
    assert "/video/qa#notes-2" in html and "Speed, Distance and Time" in html
    assert "Correct answer" in html and "15 s" in html
    assert "Rules to remember" not in html


def test_the_revision_sheet_says_why_and_how(client):
    user_id = _register(client)
    _attempt(user_id, 1, "pre", 0.24, "2026-12-05T10:00:00")
    practice = _attempt(user_id, 2, None, 0.31, "2026-12-05T10:10:00", mastery_before=0.24)
    html = client.get(f"/export-cheat-sheet/{practice}").get_data(as_text=True)
    assert "Why it went wrong" in html and "How to get it right" in html
    assert "Trains, relative speed and boats" in html
    assert "Add the platform" in html and "Quick drills" not in html
    pre_sheet = client.get(f"/export-cheat-sheet/{user_id}-rev1").get_data(as_text=True)
    assert "stay hidden until your Final check" in pre_sheet and "Add the platform" not in pre_sheet
    assert client.get(f"/export-cheat-sheet/{user_id}-unknown").status_code == 404


def test_results_page_has_no_generic_advice_blocks():
    """The fixed "Worth revising" line, the model's concepts and rules, and
    the outside practice links are gone from the results page."""
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    html = open(os.path.join(root, "frontend", "templates", "quiz.html")).read()
    for gone in ("recommendation-box", "insights-box", "Rules to remember", "More practice",
                 "pollRefinedInsights", "What to revise"):
        assert gone not in html
    # Short: the answers live on the review page only.
    assert 'id="lost-marks"' in html and "See your full review" in html
    assert 'id="question-breakdown"' not in html


def test_evaluator_adds_no_stock_sentence_when_it_has_nothing_specific():
    from backend.quiz.quiz_evaluator import QuizEvaluator

    class Silent:
        def complete_json(self, *args, **kwargs):
            return []

    quiz = {"questions": [
        {"id": 1, "text": "A train covers 120 km in 2 hours. Its speed?", "options": ["50", "60", "70", "80"],
         "answer": "60"},
        {"id": 2, "text": "20% of 50?", "options": ["5", "10", "15", "20"], "answer": "10"},
    ]}
    result = QuizEvaluator(client=Silent()).evaluate(quiz, [
        {"question_id": 1, "selected_answer": "50", "time_taken": 9},
        {"question_id": 2, "selected_answer": "", "time_taken": 60},
    ])
    feedback = [q["feedback"] for q in result["question_results"]]
    assert feedback == ["", "No answer was selected."]


def test_a_miss_no_rule_recognises_is_listed_last_not_dropped():
    results = [
        {"text": "Find the next term in 2, 6, 12, 20.", "is_correct": False},
        {"text": "A train at 72 km/h passes a pole.", "is_correct": False},
    ]
    groups = missed_by_lesson("qa", results)
    assert [g["lesson"] for g in groups] == ["Speed, Distance and Time", "Other questions"]
    assert groups[-1]["questions"] == [1] and groups[-1]["lesson_index"] is None
    sheet = revision_sheet("qa", results)
    assert sheet[-1]["lesson"] == "Other questions"
    assert sheet[-1]["sections"] == [] and sheet[-1]["missed"][0]["number"] == 1


def test_the_review_shows_the_written_solution_for_a_blank_check_question(client):
    user_id = _register(client)
    attempt_id = f"{user_id}-blank1"
    quiz_repo.add_attempt({
        "attempt_id": attempt_id, "user_id": user_id, "topic_id": "qa",
        "topic_name": "Quantitative Aptitude", "timestamp": "2026-12-06T10:00:00", "score": 0,
        "mastery": 0.3, "quiz_meta": {"probe": "post", "difficulty": "medium"},
        "question_results": [{"id": "1", "text": "A train at 72 km/h passes a pole.", "is_correct": False,
                              "time_taken": 90, "selected_answer": "", "correct_answer": "5 s",
                              "feedback": "No answer was selected.",
                              "explanation": "72 km/h is 20 m/s, so 100 m takes 5 s."}],
    })
    html = client.get(f"/quiz-review/{attempt_id}").get_data(as_text=True)
    assert "72 km/h is 20 m/s" in html


def test_a_blank_practice_question_without_a_solution_gets_the_working():
    from backend.quiz.quiz_evaluator import QuizEvaluator

    class Working:
        def __init__(self):
            self.prompts = []

        def complete_json(self, prompt, **kwargs):
            self.prompts.append(prompt)
            return [{"id": "1", "feedback": "Speed is 120 / 2 = 60 km/h."}]

    model = Working()
    quiz = {"questions": [{"id": 1, "text": "A train covers 120 km in 2 hours. Its speed?",
                           "options": ["50", "60", "70", "80"], "answer": "60"}]}
    result = QuizEvaluator(client=model).evaluate(
        quiz, [{"question_id": 1, "selected_answer": "", "time_taken": 60}])
    assert result["question_results"][0]["feedback"] == (
        "No answer was selected. Speed is 120 / 2 = 60 km/h.")
    assert "(no answer)" in model.prompts[0]



def test_a_half_percent_reads_the_same_on_every_page(client):
    """12.5% (1 of 8) rounds up on every page, as the pages' JavaScript does."""
    user_id = _register(client)
    _attempt(user_id, 1, "pre", 0.24, "2026-12-05T10:00:00", score=12.5)
    _attempt(user_id, 2, None, 0.31, "2026-12-05T10:10:00", score=12.5)
    for path in ("/dashboard", "/progress", f"/quiz-review/{user_id}-rev2"):
        html = re.sub(r"<style.*?</style>", "", client.get(path).get_data(as_text=True), flags=re.S)
        assert "13%" in html and "12%" not in html, path
