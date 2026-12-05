import math

from backend import config
from backend.llm import LLMClient, llm_client

# Longer than any option text; see normalise_responses.
MAX_ANSWER_CHARS = 500


def _time_budget(quiz):
    try:
        limit = float(quiz.get("question_time_seconds") or config.DEFAULT_QUESTION_SECONDS)
    except (TypeError, ValueError):
        limit = float(config.DEFAULT_QUESTION_SECONDS)
    if not math.isfinite(limit) or limit <= 0:
        limit = float(config.DEFAULT_QUESTION_SECONDS)
    return limit


def normalise_responses(quiz, responses):
    """At most one well-formed response per question the server issued.

    The body is client-controlled. Graded as sent, ten copies of one correct
    answer on a ten-question quiz scored 100% (fifty scored 500%), and a
    negative `time_taken` produced a negative average that reads as "Fast".
    Both feed the mastery update and the stored attempt, which is the study's
    data. So:

    - a response must be a dict naming a question in this quiz; the first one
      for each question counts and later duplicates are dropped;
    - `time_taken` is clamped to [0, the quiz's per-question limit], with a
      missing or non-numeric value treated as the full limit - the client
      auto-advances at the limit, so an honest submission is never altered;
    - `selected_answer` must be a string, or it counts as no answer.

    Idempotent, so the handler and `evaluate` can both apply it.
    """
    if not isinstance(responses, list) or not isinstance(quiz, dict):
        return []
    issued = {str(q.get("id")) for q in quiz.get("questions", []) if isinstance(q, dict)}
    limit = _time_budget(quiz)

    cleaned, seen = [], set()
    for resp in responses:
        if not isinstance(resp, dict):
            continue
        q_id = str(resp.get("question_id"))
        if q_id not in issued or q_id in seen:
            continue
        seen.add(q_id)

        try:
            time_taken = float(resp.get("time_taken"))
        except (TypeError, ValueError):
            time_taken = limit
        if not math.isfinite(time_taken):
            time_taken = limit
        time_taken = min(max(time_taken, 0.0), limit)

        selected = resp.get("selected_answer")
        if isinstance(selected, (int, float)) and not isinstance(selected, bool):
            selected = str(selected)
        if not isinstance(selected, str):
            selected = None
        elif len(selected) > MAX_ANSWER_CHARS:
            # Options are a few words. Anything this long is not a choice the
            # page offered, and storing it would let one request write
            # arbitrarily large text into the attempt record.
            selected = selected[:MAX_ANSWER_CHARS]

        # Only the four fields the grader and the record use. Copying the
        # whole client object used to store any extra keys a request added.
        cleaned.append({
            "question_id": q_id,
            "time_taken": time_taken,
            "selected_answer": selected,
            "used_hint": bool(resp.get("used_hint", False)),
        })
    return cleaned


class QuizEvaluator:
    """Grades submitted answers, using a language model where one is available.

    Grading never depends on the model: it is exact matching against the
    stored option text, which is deterministic and always correct for
    multiple-choice items. The model only writes the feedback sentence, and
    not even that where an explanation was written by hand. A starting or
    check quiz gets no feedback at all: those two quizzes measure the study's
    outcome, and the starting quiz's explanations would teach the check quiz,
    which asks the same ideas with new numbers.
    """

    def __init__(self, ollama_url=None, client=None):
        if client is not None:
            self.client = client
        elif ollama_url is not None:
            # Preserved for callers that point the evaluator at a specific host.
            self.client = LLMClient(ollama_url=ollama_url)
        else:
            self.client = llm_client

    @staticmethod
    def _match_fallback(selected, correct_answer):
        is_correct = str(selected).strip().lower() == str(correct_answer).strip().lower()
        # No stock sentence: testers read "Great focus on the core concept!"
        # and the like as filler. With nothing specific to say, say nothing.
        return {"is_correct": is_correct, "feedback": ""}

    def evaluate(self, quiz, responses):
        try:
            if not quiz:
                return None

            responses = normalise_responses(quiz, responses)
            measured = bool(quiz.get('probe'))
            correct_count = 0
            total_time = 0
            question_results = []
            
            # 1. Prepare evaluation requests
            eval_requests = []
            blank_requests = []  # unanswered practice questions with no written solution
            results_map = {}
            
            for resp in responses:
                q_id = str(resp['question_id'])
                selected = resp['selected_answer']
                time_taken = resp['time_taken']
                total_time += time_taken
                
                question_data = next((q for q in quiz['questions'] if str(q['id']) == q_id), None)
                if not question_data:
                    results_map[q_id] = {
                        "question_id": q_id,
                        "is_correct": False,
                        "time_taken": time_taken,
                        "feedback": "Question not found."
                    }
                    continue
                    
                correct_ans = question_data.get('answer') or question_data.get('correct_answer') or question_data.get('correct') or ""
                explanation = question_data.get('explanation') or ""
                if not selected or str(selected).strip() == "" or str(selected).strip().lower() == "none":
                    if measured:
                        feedback = "No answer was selected."
                    elif explanation:
                        feedback = f"No answer was selected. {explanation}"
                    else:
                        feedback = "No answer was selected."
                        blank_requests.append({
                            "id": q_id, "question": question_data.get('text', ''),
                            "correct_answer": correct_ans, "selected": "(no answer)",
                            "time_taken": time_taken, "explanation": "", "is_correct": False,
                        })
                    results_map[q_id] = {
                        "question_id": q_id,
                        "is_correct": False,
                        "time_taken": time_taken,
                        "feedback": feedback
                    }
                    continue
                    
                eval_requests.append({
                    "id": q_id,
                    "question": question_data.get('text', ''),
                    "correct_answer": correct_ans,
                    "selected": selected,
                    "time_taken": time_taken,
                    "explanation": explanation,
                })
                
            # 2. Grade deterministically. This is the authority, for every
            #    question, whether or not a model is reachable.
            #
            #    These are multiple-choice items and we hold the exact text of
            #    the correct option, so correctness is string equality. There is
            #    nothing here for a model to adjudicate, and letting one try
            #    means a single hallucinated `is_correct` silently flips the
            #    grade, the mastery update computed from it, and the difficulty
            #    the learner is routed to next.
            for req in eval_requests:
                graded = self._match_fallback(req['selected'], req['correct_answer'])
                req['is_correct'] = graded['is_correct']
                if measured:
                    feedback = ""
                else:
                    feedback = req['explanation'] or graded["feedback"]
                results_map[req['id']] = {
                    "question_id": req['id'],
                    "is_correct": graded["is_correct"],
                    "time_taken": req['time_taken'],
                    "feedback": feedback,
                }

            # 3. Ask the model for explanatory feedback only, and merge nothing
            #    else. It is told the verdict rather than asked for it, so its
            #    explanation always agrees with the grade the learner is shown.
            #    Not on a measured quiz, and not where a checked explanation
            #    was written by hand: the model's sentence can be wrong.
            to_explain = [] if measured else (
                [r for r in eval_requests if not r['explanation']] + blank_requests)
            blank_ids = {r['id'] for r in blank_requests}
            if to_explain:
                prompt = "Write feedback for each graded answer below.\n\n"
                for req in to_explain:
                    verdict = "CORRECT" if req['is_correct'] else "INCORRECT"
                    prompt += (f"[ID: {req['id']}]\nQuestion: {req['question']}\n"
                               f"Correct Answer: {req['correct_answer']}\n"
                               f"Student's Answer: {req['selected']}\n"
                               f"Verdict (already decided, do not dispute): {verdict}\n\n")

                # Testers called the old "supportive sentence" filler, and it
                # once invented a learner's reasoning ("slightly over due to
                # rounding" for an 8-second guess). Ask for the working only.
                prompt += """
                For each ID, show in one to three short sentences how to reach
                the correct answer: the method and the key numbers, worked
                through. Address the learner as "you". Do not guess why they
                chose their option, do not praise or encourage, and do not
                restate the verdict. The verdict is final and is not yours to
                change.

                Return ONLY a JSON array of objects with this structure (no markdown blocks, just raw JSON):
                [
                    {"id": "the_id", "feedback": "Your explanation here"}
                ]
                """

                batch_results = self.client.complete_json(
                    prompt,
                    system="You write the worked solution for quiz answers that "
                           "have already been graded. Return valid JSON only, "
                           "with no markdown.",
                    # Room for the reasoning as well as the sentences, at low
                    # effort: a 1,500 budget could be spent before any
                    # feedback was written (see config.QUIZ_MAX_TOKENS).
                    max_tokens=3000,
                    temperature=0.2,
                    reasoning_effort="low",
                    ollama_timeout=config.OLLAMA_EVAL_TIMEOUT,
                ) or []

                if isinstance(batch_results, dict):
                    # Models sometimes wrap the array, e.g. {"results": [...]}
                    batch_results = (batch_results.get('results')
                                     or batch_results.get('evaluations') or [])

                if isinstance(batch_results, list):
                    asked = {r['id'] for r in to_explain}
                    for res in batch_results:
                        if not isinstance(res, dict):
                            continue
                        res_id = str(res.get('id'))
                        entry = results_map.get(res_id) if res_id in asked else None
                        feedback = res.get('feedback')
                        # Only the prose is taken. `is_correct` is ignored even
                        # when the model volunteers one.
                        if entry and isinstance(feedback, str) and feedback.strip():
                            prefix = "No answer was selected. " if res_id in blank_ids else ""
                            entry["feedback"] = prefix + feedback.strip()

            # 4. Construct final results in order
            for resp in responses:
                q_id = str(resp['question_id'])
                res = results_map.get(q_id)
                if res:
                    question_results.append(res)
                    if res.get('is_correct'):
                        correct_count += 1

            q_count = len(quiz.get('questions', []))
            score = (correct_count / q_count) * 100 if q_count > 0 else 0
            avg_time = total_time / q_count if q_count > 0 else 0

            return {
                "score": round(score, 2),
                "avg_time": round(avg_time, 2),
                "total_time": round(total_time, 2),
                "question_results": question_results
            }
        except Exception as e:
            print(f"Evaluation error: {e}")
            import traceback
            traceback.print_exc()
            return None


evaluator = QuizEvaluator()
