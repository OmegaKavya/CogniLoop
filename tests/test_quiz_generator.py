from unittest.mock import patch, MagicMock
from backend.quiz.quiz_generator import QuizGenerator

def test_get_question_count():
    from backend import config
    with patch.object(config, 'PRACTICE_QUESTIONS', 0):
        _check_varying_counts()


def _check_varying_counts():
    gen = QuizGenerator()
    
    # Low mastery -> higher question count
    count_low = gen._get_question_count(mastery=0.2, speed_label="Steady")
    assert 8 <= count_low <= 10  # Steady + low mastery: min=8, max capped at 10
    
    # High mastery -> lower question count
    count_high = gen._get_question_count(mastery=0.9, speed_label="Steady")
    assert 6 <= count_high <= 10  # Steady + high mastery: min reduced to 7
    
def test_ensure_unique_questions():
    gen = QuizGenerator()
    questions = [
        {"text": "What is OS?"},
        {"text": "What is OS? "}, # Duplicate
        {"text": "Define kernel."}
    ]
    
    unique = gen._ensure_unique_questions(questions, num_questions=5, avoid_questions=["Define kernel."])
    
    # Should avoid the duplicate and the one in avoid_questions
    assert len(unique) == 1
    assert unique[0]["text"] == "What is OS?"
    assert unique[0]["id"] == 1

@patch('requests.post')
def test_generate_quiz_success(mock_post):
    import json
    mock_response = MagicMock()
    mock_response.status_code = 200
    questions = [
        {"text": f"Question {i}?", "options": ["A", "B", "C", "D"], "answer": "A", "hint": f"Hint {i}"}
        for i in range(1, 11)
    ]
    # One question written the way the model writes maths: LaTeX, with the
    # backslash unescaped inside the JSON string. "\frac" parsed as a form feed
    # and "rac", and a participant saw "( rac{3}{4} + rac{2}{5} )".
    questions[1] = {"text": "What is \\( \\frac{3}{4} + \\frac{2}{5} \\)?",
                    "options": ["\\frac{23}{20}", "19/20", "13/20", "11/20"],
                    "answer": "\\frac{23}{20}", "hint": "4 \\times 5 = 20, and n^2 grows fast"}
    mock_response.json.return_value = {
        'response': json.dumps({"questions": questions}).replace("\\\\", "\\")
    }
    mock_post.return_value = mock_response

    gen = QuizGenerator()
    gen.client.ollama_enabled = True   # the suite disables providers; this test stubs one
    quiz = gen.generate_quiz("topic_1", "Test Topic", youtube_id=None)

    assert quiz['num_questions'] >= 5
    assert quiz['questions'][0]['text'] == "Question 1?"
    maths = next(q for q in quiz['questions'] if '3/4' in q['text'])
    assert maths['text'] == "What is 3/4 + 2/5?"
    assert maths['answer'] == "23/20" and "23/20" in maths['options']
    assert maths['hint'] == "4 × 5 = 20, and n² grows fast"

@patch('requests.post')
def test_generate_quiz_fallback(mock_post):
    mock_post.side_effect = Exception("Connection refused")
    
    gen = QuizGenerator()
    quiz = gen.generate_quiz("topic_1", "Test Topic", youtube_id=None)
    
    # Should fallback to static questions
    assert quiz['num_questions'] > 0
    assert "Test Topic" in quiz['questions'][0]['text'] or "Test Topic" in quiz['questions'][1]['text']


def test_practice_quizzes_have_the_same_length_in_both_groups():
    """A fixed count by default: control's fixed inputs gave it 8 to 10
    questions while experimental could get 6 or 7."""
    from backend import config
    gen = QuizGenerator()
    counts = {gen._get_question_count(m, s) for m in (0.1, 0.5, 0.95) for s in ("Slow", "Steady", "Fast")}
    assert counts == {config.PRACTICE_QUESTIONS} == {8}
