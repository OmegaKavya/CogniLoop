"""The pilot design adopted on 3 Dec 2026, after the first participant.

- The starting and check quizzes are written by hand (two matched forms), have
  no hints, and their answers wait until the check quiz is done.
- A participant's group is given after the starting quiz, balanced on its score.
- The experimental group's practice level follows the learner's own last result;
  the bandit only shadows that rule, learning from every answer.
"""
import json
import random
import uuid
from unittest.mock import patch

import pytest

import app as app_module
from backend import config
from backend.adaptation.difficulty_rule import next_tier, step
from backend.quiz.probe_sets import PROBE_FORMS, probe_texts
from backend.quiz.quiz_evaluator import QuizEvaluator
from backend.quiz.quiz_generator import QuizGenerator
from backend.quiz.quiz_session import public_view
from backend.repositories.core_repositories import assign_balanced_group
from helpers import set_study_group

VIDEOS = [{'id': 'test_topic', 'title': 'Test Topic', 'video_id': 'xyz123'},
          {'id': 'qa', 'title': 'Quantitative Aptitude', 'video_id': 'qa123'}]


@pytest.fixture
def qa_client(client):
    with patch.object(app_module.video_repo, 'get_all_videos', return_value=VIDEOS), \
         patch('app.refine_insights_in_background'):
        yield client


def _register(client):
    email = f"pilot-{uuid.uuid4().hex[:10]}@test.com"
    client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                   "name": "P", "email": email, "password": "pw"})
    with client.session_transaction() as sess:
        return sess['user_id']


def _issue(client, topic='qa', check=False):
    return json.loads(client.get(f'/api/quiz-data/{topic}' + ('?check=1' if check else '')).data)


def _answer(client, issued, pick):
    """Submit with `pick(question_number) -> True` for a right answer."""
    form = issued['quiz'].get('form')
    responses = []
    for q in issued['quiz']['questions']:
        stored = app_module.active_quiz_store.get(issued['quiz_token'], _uid(client))
        key = next(x['answer'] for x in stored['questions'] if x['id'] == q['id'])
        wrong = next(o for o in q['options'] if o != key)
        responses.append({"question_id": q['id'], "time_taken": 20,
                          "selected_answer": key if pick(q['id']) else wrong})
    return json.loads(client.post('/api/quiz-submit', json={
        "quiz_token": issued['quiz_token'], "responses": responses}).data)


def _uid(client):
    with client.session_transaction() as sess:
        return sess['user_id']


def _generator(texts_per_quiz=3):
    calls = []

    def generate(topic_id, topic_name, youtube_id, watch_time=0, difficulty="medium", mastery=0.3,
                 cluster="General Learner", speed_label="Steady", avoid_questions=None,
                 exclude_questions=None, **kwargs):
        calls.append({"difficulty": difficulty, "exclude": list(exclude_questions or [])})
        n = len(calls)
        return {"topic_id": topic_id, "difficulty": difficulty, "source": "model", "questions": [
            {"id": i, "text": f"P{n}.{i}?", "options": ["A", "B", "C", "D"], "answer": "A",
             "hint": "Think."} for i in range(1, texts_per_quiz + 1)]}
    generate.calls = calls
    return generate


# --- Written starting and check quizzes ---------------------------------------

def test_the_starting_quiz_is_a_written_form_with_no_hints_and_nothing_to_give_it_away(qa_client):
    _register(qa_client)
    with patch.object(app_module.quiz_gen, 'generate_quiz') as model:
        issued = _issue(qa_client)
    model.assert_not_called()
    quiz = issued['quiz']
    assert quiz['probe'] == 'pre' and quiz['hints'] is False
    assert 'source' not in quiz and 'form' not in quiz
    stored = app_module.active_quiz_store.get(issued['quiz_token'], _uid(qa_client))
    assert stored['source'] == 'form' and stored['form'] in ('A', 'B')
    assert len(quiz['questions']) == 10
    for q in quiz['questions']:
        for hidden in ('answer', 'note', 'level', 'explanation'):
            assert hidden not in q
    texts = {q['text'] for q in quiz['questions']}
    assert texts in ({q['text'] for q in PROBE_FORMS['qa'][f]} for f in 'AB')


def _first_form_counts():
    counts = {'A': 0, 'B': 0}
    for a in app_module.quiz_repo.all_attempts(include_responses=False):
        meta = a.get('quiz_meta') or {}
        if a.get('topic_id') == 'qa' and meta.get('probe') == 'pre' and meta.get('form') in counts:
            counts[meta['form']] += 1
    return counts


def test_the_check_quiz_is_the_other_form_and_forms_alternate_between_people(qa_client):
    before = _first_form_counts()
    firsts = []
    for _ in range(2):
        qa_client.get('/logout')
        user_id = _register(qa_client)
        with patch.object(app_module.quiz_gen, 'generate_quiz', _generator()):
            _answer(qa_client, _issue(qa_client), lambda n: True)
            for _ in range(3):
                _answer(qa_client, _issue(qa_client), lambda n: True)
            _answer(qa_client, _issue(qa_client, check=True), lambda n: True)
        probes = {a['quiz_meta']['probe']: a['quiz_meta']['form']
                  for a in app_module.quiz_repo.get_user_attempts(user_id, topic_id='qa')
                  if a['quiz_meta']['probe']}
        assert set(probes.values()) == {'A', 'B'}
        firsts.append(probes['pre'])
    after = _first_form_counts()
    assert after['A'] + after['B'] == before['A'] + before['B'] + 2
    # The less-used form always goes first, so the two never drift apart.
    assert abs(after['A'] - after['B']) <= max(1, abs(before['A'] - before['B']) - 2)
    if before['A'] == before['B']:
        assert set(firsts) == {'A', 'B'}


def test_practice_never_repeats_a_written_question(qa_client):
    _register(qa_client)
    gen = _generator()
    with patch.object(app_module.quiz_gen, 'generate_quiz', gen):
        _answer(qa_client, _issue(qa_client), lambda n: True)
        _issue(qa_client)
    assert gen.calls[0]['exclude'] == probe_texts('qa')


def test_written_questions_get_no_feedback_and_no_model_call():
    quiz = {"probe": "pre", "question_time_seconds": 60, "questions": [
        {"id": 1, "text": "Q?", "options": ["1", "2", "3", "4"], "answer": "1", "note": "Because."},
        {"id": 2, "text": "R?", "options": ["1", "2", "3", "4"], "answer": "2"}]}

    class Model:
        available = True

        def complete_json(self, *args, **kwargs):
            raise AssertionError("no model call on a measured quiz")

    result = QuizEvaluator(client=Model()).evaluate(quiz, [
        {"question_id": 1, "selected_answer": "2", "time_taken": 10},
        {"question_id": 2, "selected_answer": None, "time_taken": 60}])
    assert [r["feedback"] for r in result["question_results"]] == ["", "No answer was selected."]


def test_an_authored_explanation_is_the_feedback_and_the_model_explains_only_the_rest():
    quiz = {"question_time_seconds": 60, "questions": [
        {"id": 1, "text": "Bank?", "options": ["a", "b", "c", "d"], "answer": "a",
         "explanation": "The worked solution."},
        {"id": 2, "text": "Model?", "options": ["a", "b", "c", "d"], "answer": "a"}]}
    asked = []

    class Model:
        available = True

        def complete_json(self, prompt, **kwargs):
            asked.append(prompt)
            return [{"id": "1", "feedback": "Overwrite attempt."}, {"id": "2", "feedback": "Model's."}]

    result = QuizEvaluator(client=Model()).evaluate(quiz, [
        {"question_id": 1, "selected_answer": "b", "time_taken": 10},
        {"question_id": 2, "selected_answer": "a", "time_taken": 10}])
    assert [r["feedback"] for r in result["question_results"]] == ["The worked solution.", "Model's."]
    assert "Bank?" not in asked[0] and "Model?" in asked[0]


def test_a_starting_quizs_answers_wait_for_the_check_quiz(qa_client):
    user_id = _register(qa_client)
    with patch.object(app_module.quiz_gen, 'generate_quiz', _generator()):
        pre = _answer(qa_client, _issue(qa_client), lambda n: n > 5)
        page = qa_client.get(f"/quiz-review/{pre['attempt_id']}").get_data(as_text=True)
        assert "Correct answer" not in page and "appear here after your final check quiz" in page
        for _ in range(3):
            _answer(qa_client, _issue(qa_client), lambda n: True)
        _answer(qa_client, _issue(qa_client, check=True), lambda n: True)
        page = qa_client.get(f"/quiz-review/{pre['attempt_id']}").get_data(as_text=True)
    assert "Correct answer" in page and "appear here after your final check quiz" not in page
    stored = app_module.quiz_repo.get_attempt(user_id, pre['attempt_id'])
    assert all(q.get('level') and q.get('explanation') for q in stored['question_results'])


def test_no_model_rewrite_of_the_advice_after_any_quiz(client):
    """No page shows a rewritten advice any more, so nothing is sent for one."""
    _register(client)
    with patch.object(app_module.quiz_gen, 'generate_quiz', _generator()), \
         patch.object(app_module.video_repo, 'get_all_videos', return_value=VIDEOS), \
         patch('app.refine_insights_in_background') as refine:
        _answer(client, _issue(client), lambda n: False)
        _answer(client, _issue(client), lambda n: False)
        assert refine.call_count == 0


# --- A group after the starting quiz, balanced on its score ------------------

def test_sign_up_gives_no_group_and_the_starting_quiz_gives_one(qa_client):
    user_id = _register(qa_client)
    from backend.repositories.core_repositories import group_for
    assert group_for(app_module.user_repo.find_by_id(user_id), 'qa') is None
    body = _answer(qa_client, _issue(qa_client), lambda n: n <= 7)
    assert body['score'] == 70.0
    user = app_module.user_repo.find_by_id(user_id)
    # Version 2: the group is per topic, recorded under the topic.
    assert user['study_groups']['qa'] in ('control', 'experimental')
    balance = user['group_balances']['qa']
    assert balance['stratum'] == 'high' and balance['starting_score'] == 70.0
    assert balance['form'] in ('A', 'B')
    pre = app_module.quiz_repo.get_user_attempts(user_id, topic_id='qa')[0]
    assert pre['study_group'] == user['study_groups']['qa']


def test_a_participant_with_a_group_keeps_it(qa_client):
    user_id = _register(qa_client)
    set_study_group(user_id, 'control')
    for seed in range(5):
        random.seed(seed)
        assert app_module.user_repo.assign_group_once(user_id, 90.0, 'now') == 'control'


def test_each_half_of_the_score_range_is_split_evenly():
    rng = random.Random(7)
    users = []
    for score in (90, 20, 85, 30, 95, 10, 80, 40):
        group, stratum = assign_balanced_group(users, score, cut=50, rng=rng)
        users.append({"study_group": group, "group_balance": {"stratum": stratum}})
    for stratum in ('high', 'low'):
        groups = [u['study_group'] for u in users if u['group_balance']['stratum'] == stratum]
        assert groups.count('control') == groups.count('experimental') == 2


def test_the_form_each_person_started_on_is_balanced_as_well():
    """Balancing ability alone left the form order to chance: the groups'
    shares starting on form A differed by 60 points or more in about 38% of
    simulated ten-person pilots. Whatever way the ties fall, this sequence
    must end with each group holding two of each half and two of each form."""
    people = ((80, "A"), (80, "B"), (80, "A"), (80, "B"), (20, "A"), (20, "B"), (20, "B"), (20, "A"))
    for seed in range(40):
        rng, users = random.Random(seed), []
        for score, form in people:
            group, stratum = assign_balanced_group(users, score, cut=50, form=form, rng=rng)
            users.append({"study_group": group, "group_balance": {"stratum": stratum, "form": form}})
        for group in ("control", "experimental"):
            members = [u["group_balance"] for u in users if u["study_group"] == group]
            assert [m["form"] for m in members].count("A") == 2, seed
            assert [m["stratum"] for m in members].count("high") == 2, seed


def test_ties_go_to_the_smaller_group_overall_and_old_accounts_count_only_there():
    old = [{"study_group": "control"}]          # assigned at sign-up, no half recorded
    for seed in range(20):
        group, _ = assign_balanced_group(old, 60, cut=50, rng=random.Random(seed))
        assert group == 'experimental'


def test_admin_accounts_are_not_counted():
    admin = {"email": "Admin@Test.invalid", "study_group": "control",
             "group_balance": {"stratum": "high"}}
    with patch.object(config, 'ADMIN_EMAILS', frozenset({"admin@test.invalid"})):
        seen = {assign_balanced_group([admin], 80, cut=50, rng=random.Random(s))[0]
                for s in range(30)}
    assert seen == {'control', 'experimental'}


# --- The rule, and the bandit beside it --------------------------------------

@pytest.mark.parametrize("tier,score,expected", [
    ("medium", 70, "hard"), ("medium", 69.9, "medium"), ("medium", 40, "medium"),
    ("medium", 39.9, "easy"), ("hard", 100, "hard"), ("easy", 0, "easy"),
    ("easy", 75, "medium"), ("hard", 30, "medium"), ("bogus", 80, "hard"),
])
def test_one_step_at_a_time(tier, score, expected):
    assert step(tier, score) == expected


def test_the_first_practice_level_comes_from_the_starting_quiz():
    def probe(score):
        return {"score": score, "quiz_meta": {"probe": "pre", "difficulty": "medium"}}
    assert next_tier([probe(80)]) == "hard"
    assert next_tier([probe(50)]) == "medium"
    assert next_tier([probe(30)]) == "easy"
    assert next_tier([]) == "medium"
    practice = {"score": 75, "quiz_meta": {"probe": None, "difficulty": "easy"}}
    assert next_tier([probe(30), practice]) == "medium"


def test_the_experimental_level_moves_with_each_result(qa_client):
    user_id = _register(qa_client)
    gen = _generator(texts_per_quiz=5)
    with patch.object(app_module.quiz_gen, 'generate_quiz', gen):
        _answer(qa_client, _issue(qa_client), lambda n: n <= 8)      # 80%: starts at hard
        set_study_group(user_id, 'experimental')
        _answer(qa_client, _issue(qa_client), lambda n: n <= 1)      # 20% at hard: down
        _answer(qa_client, _issue(qa_client), lambda n: n <= 3)      # 60% at medium: stays
        _issue(qa_client)
    assert [c['difficulty'] for c in gen.calls] == ['hard', 'medium', 'medium']


def test_written_answers_teach_the_bandit_at_each_questions_own_level(qa_client):
    _register(qa_client)
    with patch.object(app_module.bandit_adapter, 'record_answers') as credit:
        _answer(qa_client, _issue(qa_client), lambda n: n <= 6)
    by_level = {call.args[2]: call.args[3:] for call in credit.call_args_list}
    assert by_level == {"easy": (2, 2), "medium": (4, 4), "hard": (0, 4)}


def test_per_question_learning_moves_the_bandit_by_every_answer(tmp_path):
    from backend.adaptation.bandit_policy import ContextualBanditAdapter
    bandit = ContextualBanditAdapter(storage_path=str(tmp_path / "b.json"), strategy="target")
    bandit.record_answers("General Learner", 0.9, "easy", 9, 9)
    arm = bandit._load_q_table()["General Learner_High"]["easy"]
    # The prior is Beta(4, 1); nine right answers add nine, not one.
    assert (arm["alpha"], arm["beta"], arm["count"]) == (13.0, 1.0, 9)
    bandit.record_answers("General Learner", 0.9, "hard", 2, 5)
    arm = bandit._load_q_table()["General Learner_High"]["hard"]
    assert (arm["alpha"], arm["beta"]) == (3.0, 4.0)
    bandit.record_answers("General Learner", 0.9, "nonsense", 2, 5)
    bandit.record_answers("General Learner", 0.9, "hard", 0, 0)
    assert bandit._load_q_table()["General Learner_High"]["hard"]["count"] == 5


# --- Generator ------------------------------------------------------------------

def test_one_malformed_question_no_longer_sinks_the_quiz():
    gen = QuizGenerator(client=None)
    questions = [{"text": f"Q{i}?", "options": ["1", "2", "3", "4"], "answer": "1"} for i in range(6)]
    questions[2]["answer"] = "not an option"
    valid = gen._valid_questions(questions)
    assert [q["text"] for q in valid] == ["Q0?", "Q1?", "Q3?", "Q4?", "Q5?"]


def test_the_answer_is_set_to_its_options_exact_text():
    gen = QuizGenerator(client=None)
    [q] = gen._valid_questions([{"text": "Q?", "options": ["20  m/s", "18 m/s", "25 m/s", "36 m/s"],
                                 "answer": "20 M/S"}])
    assert q["answer"] == "20  m/s"


@pytest.mark.parametrize("options,answer,expected_options,expected_answer", [
    (["10", "8.75", "11", "9"], "8.75", ["10.00", "8.75", "11.00", "9.00"], "8.75"),
    (["22 km/h", "15 km/h", "17.65 km/h", "20 km/h"], "17.65 km/h",
     ["22.00 km/h", "15.00 km/h", "17.65 km/h", "20.00 km/h"], "17.65 km/h"),
    (["Rs 1,250", "Rs 1,200.5", "Rs 980", "Rs 1,100"], "Rs 1,200.5",
     ["Rs 1,250.0", "Rs 1,200.5", "Rs 980.0", "Rs 1,100.0"], "Rs 1,200.5"),
    (["12", "15", "18", "20"], "15", ["12", "15", "18", "20"], "15"),
    (["3/4", "0.5", "1", "2"], "3/4", ["3/4", "0.5", "1", "2"], "3/4"),
    (["2.5 h", "3 days", "4 h", "5 h"], "3 days", ["2.5 h", "3 days", "4 h", "5 h"], "3 days"),
    (["2.5", "2.50", "3", "4"], "3", ["2.5", "2.50", "3", "4"], "3"),
])
def test_numeric_options_are_written_alike(options, answer, expected_options, expected_answer):
    question = QuizGenerator._match_decimal_places({"options": list(options), "answer": answer})
    assert question["options"] == expected_options
    assert question["answer"] == expected_answer


def test_excluded_questions_are_filtered_but_never_shown_to_the_model():
    class Model:
        available = True
        prompts = []

        def providers(self):
            return ["stub"]

        def complete_json(self, prompt, **kwargs):
            Model.prompts.append(prompt)
            return {"questions": [
                {"text": "Secret measured question?", "options": ["1", "2", "3", "4"], "answer": "1"}]
                + [{"text": f"Fresh {i}?", "options": ["1", "2", "3", "4"], "answer": "1"}
                   for i in range(8)]}

    gen = QuizGenerator(client=Model())
    with patch.object(gen, '_get_transcript_text', return_value=""), \
         patch.object(gen, '_get_question_count', return_value=6):
        quiz = gen.generate_quiz("qa", "QA", "vid", avoid_questions=["Seen?"],
                                 exclude_questions=["Secret measured question?"])
    assert "Secret measured question?" not in Model.prompts[0]
    assert "Seen?" in Model.prompts[0]
    assert "Secret measured question?" not in [q["text"] for q in quiz["questions"]]
    assert quiz["source"] == "model"


def test_bank_hints_point_the_way_without_the_answer(client):
    gen = QuizGenerator(client=None)
    quiz = gen._get_fallback_quiz("qa", "Quantitative Aptitude", "medium", num_questions=12)
    assert len(quiz["questions"]) == 12
    for q in quiz["questions"]:
        assert q["hint"] and q["explanation"] and q["hint"] != q["explanation"]
        number = q["answer"].split()[0].rstrip('%')
        assert number not in q["hint"], q["text"]


def test_the_browser_copy_drops_everything_that_gives_an_answer_away():
    quiz = {"policy": "rule", "form": "A", "bandit_shadow": {"would_choose": "easy"},
            "bandit_context": {}, "hints": False, "questions": [
                {"id": 1, "text": "Q?", "options": ["a"], "answer": "a", "note": "n",
                 "level": "hard", "explanation": "e", "hint": "h"}]}
    view = public_view(quiz)
    assert set(view) == {"hints", "questions"}
    assert view["questions"][0] == {"id": 1, "text": "Q?", "options": ["a"], "hint": "h"}
    assert quiz["questions"][0]["answer"] == "a"


def test_the_browser_copy_cannot_tell_the_groups_apart(qa_client):
    """The control group is always served medium and only hard quizzes come
    from the written pool, so the level or the source in the quiz response,
    or the served tier in the submit response, would reveal the group in the
    browser's developer tools. After a 90% starting quiz the experimental
    group is served hard, so a leak would show here."""
    seen, submitted = {}, {}
    for group in ("control", "experimental"):
        qa_client.get('/logout')
        user_id = _register(qa_client)
        with patch.object(app_module.quiz_gen, 'generate_quiz', _generator()):
            _answer(qa_client, _issue(qa_client), lambda n: n <= 9)
            set_study_group(user_id, group)
            issued = _issue(qa_client)
            body = _answer(qa_client, issued, lambda n: True)
        quiz = issued['quiz']
        assert not {"difficulty", "source", "policy", "bandit_shadow", "form"} & set(quiz), group
        text = json.dumps(body).lower()
        assert '"hard"' not in text and '"medium"' not in text and '"easy"' not in text, group
        assert "adaptation" not in body and "new_difficulty" not in text, group
        seen[group], submitted[group] = set(quiz), set(body)
    assert seen["control"] == seen["experimental"]
    assert submitted["control"] == submitted["experimental"]


def test_a_starting_quiz_drawn_again_after_expiry_keeps_its_form(qa_client):
    """An open starting quiz expires after three hours and is then drawn
    again; drawing the form afresh could swap it, spoiling the check quiz."""
    user_id = _register(qa_client)
    first = _issue(qa_client)
    stored = app_module.active_quiz_store.get(first['quiz_token'], user_id)
    with patch.object(app_module.active_quiz_store, 'find_probe', return_value=None), \
         patch('app._choose_form', side_effect=AssertionError("form chosen twice")):
        again = _issue(qa_client)
    second = app_module.active_quiz_store.get(again['quiz_token'], user_id)
    assert second['form'] == stored['form']
    assert app_module.user_repo.find_by_id(user_id)['probe_forms'] == {'qa': stored['form']}


def test_admin_starting_quizzes_do_not_move_the_form_count():
    attempts = [{"user_id": "admin1", "topic_id": "qa", "quiz_meta": {"probe": "pre", "form": "A"}},
                {"user_id": "admin1", "topic_id": "qa", "quiz_meta": {"probe": "pre", "form": "A"}},
                {"user_id": "p1", "topic_id": "qa", "quiz_meta": {"probe": "pre", "form": "B"}}]
    users = [{"id": "admin1", "email": "boss@test.invalid"}, {"id": "p1", "email": "p1@test.invalid"}]
    with patch.object(config, 'ADMIN_EMAILS', frozenset({"boss@test.invalid"})), \
         patch.object(app_module.quiz_repo, 'all_attempts', return_value=attempts), \
         patch.object(app_module.user_repo, 'get_all', return_value=users):
        # Counting the admin would give A=2, B=1 and pick B; without it, A=0, B=1.
        assert {app_module._choose_form('qa') for _ in range(20)} == {'A'}
