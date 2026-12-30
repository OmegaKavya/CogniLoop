"""Serves CogniLoop with a starting quiz open on each topic, for the answer
leak check in .github/workflows/ci.yml.

Before it starts serving it writes, to the folder given, the sign-in of a
made-up learner and the answer key of each quiz. cheatlint opens the quizzes
with that sign-in and compares what the browser receives with the key.

    python tests/leak_check_server.py /tmp/leak-check
"""
import json
import os
import random
import sys
import tempfile
from pathlib import Path

# Set before the app is imported, which reads .env: a value that is already
# there, even an empty one, is kept. The learner must never reach a real
# database or the project's own data files, and no model may be called.
os.environ.update(DATABASE_URL='', GROQ_API_KEY='', LLM_FALLBACK_API_KEY='', OLLAMA_ENABLED='0')
STATE = tempfile.mkdtemp()
for name in ('USERS', 'USER_PROGRESS', 'QUIZ_ATTEMPTS', 'MICRO_PATTERNS', 'BKT_STATE', 'BANDIT_TABLE',
             'ACTIVE_QUIZ', 'FEEDBACK', 'QUESTION_REPORTS', 'SUMMARY_FEEDBACK', 'VERSION_ARCHIVE'):
    os.environ[f'{name}_PATH'] = os.path.join(STATE, f'{name.lower()}.json')
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app, active_quiz_store, config  # noqa: E402

TOPICS = ('qa', 'lr')


def main(out, port=5001):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    # The same quizzes on every run: a shuffle that happens to line up the
    # right options would look like a leak, and could not be repeated.
    random.seed(2)

    learner = app.test_client()
    signed_up = learner.post('/register', json={
        'name': 'Leak Check', 'email': 'leak-check@example.com',
        'password': 'Leak-check-9173!', 'consent': True,
        'consent_version': config.consent_version(), 'used_before': 'no'}).get_json()
    if not signed_up['success']:
        sys.exit(signed_up['message'])

    with learner.session_transaction() as session:
        user_id = session['user_id']
    for topic in TOPICS:
        reply = learner.get(f'/api/quiz-data/{topic}').get_json()
        if not reply['success']:
            sys.exit(f"{topic}: {reply['message']}")
        quiz = active_quiz_store.get(reply['quiz_token'], user_id)
        key = [{'question': q['text'], 'options': q['options'], 'answer': q['answer']}
               for q in quiz['questions']]
        (out / f'{topic}.json').write_text(json.dumps(key))

    (out / 'login.json').write_text(json.dumps({'origins': [], 'cookies': [
        {'name': name, 'value': learner.get_cookie(name).value, 'domain': '127.0.0.1', 'path': '/',
         'expires': -1, 'httpOnly': False, 'secure': False, 'sameSite': 'Lax'}
        for name in ('session', 'csrf_token')]}))
    app.run(host='127.0.0.1', port=port)


if __name__ == '__main__':
    main(sys.argv[1])
