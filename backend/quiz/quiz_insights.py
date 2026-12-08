import logging
import json
import re
from backend import config

from backend.llm import LLMClient, llm_client
from utils.constants import STATIC_CHEAT_SHEETS, SUBMODULE_DEFINITIONS

log = logging.getLogger(__name__)


def safe_link(url):
    """`url` if it is an https link or a path on this site, else None.

    Resource links come from a model, and a model can be steered by the
    answers it is shown. `javascript:` or `data:` in an href runs in the
    learner's session when clicked, and the page's policy allows inline
    script. A protocol-relative `//host` is refused too: it leaves the site
    while looking like a path.
    """
    if not isinstance(url, str):
        return None
    url = url.strip()
    if url.lower().startswith("https://") and len(url) > len("https://"):
        return url
    if url.startswith("/") and not url.startswith("//") and "\\" not in url:
        return url
    return None


def _practice_links(topic_id, topic_name, advanced=False):
    """Outside practice for a topic.

    Aptitude gets aptitude practice, not the GATE computer science links the
    other topics get: a learner on it may have no computer science background.
    """
    if topic_id == "qa":
        return [
            {"title": "Aptitude questions and answers - GeeksforGeeks",
             "url": "https://www.geeksforgeeks.org/aptitude/aptitude-questions-and-answers/"},
            {"title": "Aptitude practice by topic - IndiaBix",
             "url": "https://www.indiabix.com/aptitude/questions-and-answers/"},
        ]
    if topic_id == "lr":
        # IndiaBix files series, blood relations, directions and seating under
        # verbal reasoning, and number series, analogies and odd one out under
        # logical reasoning.
        return [
            {"title": "Series, blood relations, directions and seating - IndiaBix",
             "url": "https://www.indiabix.com/verbal-reasoning/questions-and-answers/"},
            {"title": "Number series, analogies and odd one out - IndiaBix",
             "url": "https://www.indiabix.com/logical-reasoning/questions-and-answers/"},
        ]
    # Fixed and checked addresses, not slugs guessed from the topic name, which
    # can be 404s. Checked by tests/test_quiz_insights_links.py.
    gate = f"https://www.geeksforgeeks.org/gate-cs-notes-gq/?q={topic_name.replace(' ', '+')}"
    pages = {
        "ds": ("Data Structures - GeeksforGeeks", "https://www.geeksforgeeks.org/data-structures/", None),
        "os": ("Operating Systems - GeeksforGeeks", "https://www.geeksforgeeks.org/operating-systems/",
               ("Operating systems interview questions", "https://www.geeksforgeeks.org/operating-systems/operating-systems-interview-questions/")),
        "dbms": ("DBMS - GeeksforGeeks", "https://www.geeksforgeeks.org/dbms/",
                 ("Commonly asked DBMS interview questions", "https://www.geeksforgeeks.org/dbms/commonly-asked-dbms-interview-questions/")),
        "cn": ("Computer Networks - GeeksforGeeks", "https://www.geeksforgeeks.org/computer-networks/computer-network-tutorials/", None),
    }
    title, url, extra = pages.get(topic_id, (f"{topic_name} - GeeksforGeeks", "https://www.geeksforgeeks.org/", None))
    links = [{"title": title, "url": url}, {"title": f"{topic_name} - GATE practice questions", "url": gate}]
    if advanced and extra:
        links = [links[1], {"title": extra[0], "url": extra[1]}]
    return links


def _clean_model_insights(parsed):
    """The model's JSON reduced to the shape the pages render, or None.

    Strings stay strings (the templates escape them), lists of strings stay
    lists of strings, and a resource survives only with a safe link.
    """
    if not isinstance(parsed, dict):
        return None

    def strings(value, limit):
        if not isinstance(value, list):
            return []
        return [v.strip() for v in value if isinstance(v, str) and v.strip()][:limit]

    summary = parsed.get("summary")
    focus = strings(parsed.get("focus_concepts"), 3)
    if not isinstance(summary, str) or not summary.strip() or not focus:
        return None

    # The model is never trusted with links: a well-formed URL it made up
    # still leads nowhere. Resources come only from _practice_links.
    resources = []

    return {
        "focus_concepts": focus,
        "cheat_sheet": strings(parsed.get("cheat_sheet"), 4),
        "resources": resources[:4],
        "summary": summary.strip(),
    }


class QuizInsightsEngine:
    """Produces post-quiz diagnostics, with a cheat-sheet fallback.

    Uses the shared LLM client so that insights, generation and grading agree on
    which providers exist.
    """

    def __init__(self, ollama_url=None, model=None, client=None):
        if client is not None:
            self.client = client
        elif ollama_url is not None or model is not None:
            self.client = LLMClient(ollama_url=ollama_url, ollama_model=model)
        else:
            self.client = llm_client

    @staticmethod
    def _limit(time_limit):
        """The per-question budget in seconds, falling back to the default."""
        try:
            limit = float(time_limit or config.DEFAULT_QUESTION_SECONDS)
        except (TypeError, ValueError):
            limit = float(config.DEFAULT_QUESTION_SECONDS)
        if limit != limit or limit <= 0 or limit == float("inf"):
            limit = float(config.DEFAULT_QUESTION_SECONDS)
        return limit

    def diagnose_question(self, q, time_limit=None, cutoffs=None):
        """Public alias, used by the review page so it labels each question
        with the same thresholds the insights were computed with."""
        return self._diagnose_question(q, time_limit, cutoffs)

    def _diagnose_question(self, q, time_limit=None, cutoffs=None):
        """Return a time-based learning signal for one answer.

        Thresholds are fractions of the question's own time limit, not fixed
        seconds. With fixed seconds the "confused" branch required more than 25
        seconds on a question the client cuts off at 10 to 15, so it never once
        fired; every wrong answer slower than five seconds became a
        misconception. Fractions also make a diagnosis mean the same thing on
        an easy question and a hard one, which differ by 50% in budget.

        "Confused" now means the learner spent most of the time available and
        still got it wrong, which is the signal that was intended.
        """
        limit = self._limit(time_limit)

        time_taken = q.get("time_taken", 0) or 0
        try:
            time_taken = float(time_taken)
        except (TypeError, ValueError):
            time_taken = 0.0

        is_correct = q.get("is_correct", False)
        if is_correct:
            # A fast right answer is not flagged: speed alone does not show a
            # lucky guess, and a quick correct answer is often just knowledge.
            return None
        # Learned from how long correct answers take (backend/quiz/time_cutoffs.py)
        # when the caller has them; the fractions of the limit otherwise.
        if cutoffs:
            guess, slow = cutoffs["guess"], cutoffs["slow"]
        else:
            guess = config.DIAGNOSIS_GUESSED_FRACTION * limit
            slow = config.DIAGNOSIS_CONFUSED_FRACTION * limit
        if time_taken < guess:
            return "guessed"       # answered too fast - likely random
        elif time_taken >= slow:
            return "confused"      # used the time and still wrong - genuine gap
        else:
            return "misconception" # moderate time - likely a specific misconception

    def _concept_from_cheat_sheet(self, topic_id, question_text):
        """Map a wrong question to the closest concept bullet in the cheat sheet."""
        sheet = STATIC_CHEAT_SHEETS.get(topic_id, {})
        core = sheet.get("core", [])
        pitfalls = sheet.get("pitfalls", [])
        q_lower = question_text.lower()
        for item in core + pitfalls:
            words = re.findall(r"[a-z]{4,}", item.lower())
            if any(w in q_lower for w in words[:6]):
                return item
        return None

    def _smart_fallback(self, topic_id, topic_name, score, mastery, incorrect_questions,
                        diagnoses):
        """Diagnostic fallback that uses the cheat sheet for concept mapping.

        `diagnoses` is the dict `_compute_diagnoses` already produced for this
        attempt. It is reused rather than recomputed: recomputing here dropped
        the quiz's time limit, so easy and hard quizzes were judged against the
        12-second default, and lucky guesses were reported as zero.
        """
        sheet = STATIC_CHEAT_SHEETS.get(topic_id, {})
        pitfalls = sheet.get("pitfalls", [])
        drills = sheet.get("drills", [])

        # Map wrong questions to cheat-sheet concepts
        focus_concepts = []
        for q in incorrect_questions[:3]:
            concept = self._concept_from_cheat_sheet(topic_id, q.get("text", ""))
            if concept and concept not in focus_concepts:
                focus_concepts.append(concept)

        if not focus_concepts:
            # Extract keywords from wrong question text
            joined = " ".join(q.get("text", "") for q in incorrect_questions)
            tokens = re.findall(r"[A-Za-z]{5,}", joined)
            stop = {"which", "state", "about", "their", "there", "these", "those",
                    "option", "question", "correct", "answer", "following", "primary", "topic"}
            seen, kws = set(), []
            for t in tokens:
                tl = t.lower()
                if tl not in stop and tl not in seen:
                    seen.add(tl); kws.append(t.title())
                if len(kws) >= 3: break
            # Last resort: name the topic's own lessons, not "core concepts".
            lessons = [m.get("title") for m in SUBMODULE_DEFINITIONS.get(topic_id, []) if m.get("title")]
            focus_concepts = kws or lessons[:3] or [topic_name]

        # Build action plan from pitfalls + drills
        cheat_sheet = []
        if pitfalls:
            cheat_sheet.append(f"Watch out: {pitfalls[0]}")
        if drills:
            cheat_sheet.append(f"Drill: {drills[0]}")
        if len(drills) > 1:
            cheat_sheet.append(f"Drill: {drills[1]}")
        if not cheat_sheet:
            cheat_sheet = [
                "Re-read the core definition of each wrong concept in one sentence.",
                "Write one example for each concept you missed.",
                "Attempt 3 similar questions before retaking the quiz."
            ]

        resources = [
            {"title": f"{topic_name} - CogniLoop Study Notes", "url": f"/video/{topic_id}#study-notes"},
        ] + _practice_links(topic_id, topic_name)

        # Addressed to the learner, with the score as they saw it (40%, not 40.0
        # or 22.22). Pace advice is not repeated here: the pages show it on its
        # own, from diagnoses["pace_advice"].
        shown = round(float(score))
        missed = len(incorrect_questions)
        if score >= 80:
            summary = (f"You scored {shown}%. Go over the {missed} "
                       f"{'question' if missed == 1 else 'questions'} you missed to make the result hold.")
        elif score >= 50:
            summary = f"You scored {shown}%. Review the concepts below before your next quiz."
        else:
            summary = f"You scored {shown}%. Read the lesson notes for the concepts below before your next quiz."

        return {
            "focus_concepts": focus_concepts[:3],
            "cheat_sheet": cheat_sheet[:4],
            "resources": resources,
            "summary": summary,
            "diagnoses": diagnoses
        }

    def _compute_diagnoses(self, question_results, time_limit=None, cutoffs=None):
        """Compute time-based diagnoses across ALL questions (correct and incorrect)."""
        all_diagnoses = [self._diagnose_question(q, time_limit, cutoffs) for q in question_results]
        incorrect_diagnoses = [d for d, q in zip(all_diagnoses, question_results) if not q.get("is_correct") and d]
        lucky_guesses = all_diagnoses.count("lucky_guess")
        guessed = incorrect_diagnoses.count("guessed")
        confused = incorrect_diagnoses.count("confused")
        misconception = incorrect_diagnoses.count("misconception")
        n = len(incorrect_diagnoses) or 1

        if not incorrect_diagnoses:
            # Nothing was wrong, so there is no pace problem to describe. The
            # final branch below must not run here: it says "some answers went
            # wrong".
            pace_advice = None
        elif guessed / n > 0.5:
            pace_advice = "Many wrong answers were selected very quickly: slow down and read each option carefully."
        elif confused / n > 0.5:
            # Timing cannot tell a gap in the idea from a slip in the working,
            # which on a calculation is the likelier one, so it says neither.
            pace_advice = ("Several questions took most of the time and were still wrong. Timing "
                           "can't tell a gap in the idea from a slip in the working, so redo them "
                           "step by step to see which.")
        else:
            pace_advice = ("Some answers went wrong after some thought: compare your working with "
                           "the explanation to find where it turned.")

        return {
            "guessed": guessed,
            "confused": confused,
            "misconception": misconception,
            "lucky_guess": lucky_guesses,
            "pace_advice": pace_advice
        }

    def generate_insights(self, topic_name, score, mastery, question_results,
                          topic_id="", use_model=True, time_limit=None, cutoffs=None):
        """Insights for an attempt.

        `use_model=False` returns the deterministic version without touching
        the network. The submit handler uses it so that a learner's result is
        not held behind a model call: scoring, mastery and the next difficulty
        are all computed locally and the model only ever rewrites the advice
        text. With three providers tried in turn at their own timeouts, a
        submission could otherwise wait minutes on a service that was down, for
        prose the learner has not scrolled to yet.

        The model version is produced afterwards, off the request, by
        `model_insights`, and written over this one.
        """
        incorrect = [q for q in question_results if not q.get("is_correct")]
        diagnoses = self._compute_diagnoses(question_results, time_limit, cutoffs)

        if not incorrect:
            return {
                "focus_concepts": ["Harder questions on this topic", "Explaining each answer without notes"],
                "cheat_sheet": [
                    "Explain one concept aloud in two minutes, from memory.",
                    "Solve one new problem and write out your reasoning.",
                    "Read the exam tips in each lesson's notes."
                ],
                "resources": _practice_links(topic_id, topic_name, advanced=True),
                "summary": "You answered every question correctly. Keep practicing so the result holds, and try explaining each answer without the notes.",
                "diagnoses": diagnoses
            }

        if use_model:
            parsed = self._model_attempt(topic_name, score, mastery, incorrect)
            if parsed:
                parsed["diagnoses"] = diagnoses
                parsed["source"] = "model"
                return parsed

        return self._smart_fallback(topic_id, topic_name, score, mastery, incorrect,
                                    diagnoses)

    def model_insights(self, topic_name, score, mastery, question_results,
                       time_limit=None):
        """The model-written version, or None if it is unavailable or failed.

        Separate from `generate_insights` so it can run after the response has
        gone out. Returns None rather than a fallback, because the caller
        already stored a fallback and should leave it alone unless there is
        something better to put there.
        """
        incorrect = [q for q in question_results if not q.get("is_correct")]
        if not incorrect:
            return None
        parsed = self._model_attempt(topic_name, score, mastery, incorrect)
        if not parsed:
            return None
        parsed["diagnoses"] = self._compute_diagnoses(question_results, time_limit)
        # Marks the stored attempt as carrying the model's version, which is
        # how the results screen knows the rewrite has arrived.
        parsed["source"] = "model"
        return parsed

    def _model_attempt(self, topic_name, score, mastery, incorrect):
        """Ask the model to rewrite the advice. None on any failure."""
        if self.client.available:
            try:
                # The subject, not "CS". The curriculum now includes
                # Quantitative Aptitude, and telling the model it is a computer
                # science coach while handing it a percentages question biases
                # the advice toward a framing the question does not have.
                # Addressed to the learner, who reads it on their own results
                # page ("The student struggled..." read as a report about
                # someone else). Rules and steps, not worked arithmetic: the
                # model's own sums were wrong at least once, (12+15+18+21)/4
                # given as 15. No links: see _clean_model_insights.
                prompt = f"""You scored {score}% on a {topic_name} quiz (estimated mastery: {mastery:.0%}).
Questions you got wrong: {json.dumps([{"question": q.get("text",""), "chosen": q.get("selected_answer",""), "correct": q.get("correct_answer",""), "time_s": q.get("time_taken",0)} for q in incorrect])[:1800]}

Write feedback addressed directly to the learner as "you". Plain, specific, encouraging without hype. No emoji.
- summary: two or three sentences on what the wrong answers have in common.
- focus_concepts: up to three concepts to revise, named plainly.
- cheat_sheet: up to three rules or steps to apply. State the rule or method; do not include worked numerical answers.
Do not include links.

Return ONLY JSON:
{{"focus_concepts":["concept 1","concept 2","concept 3"],"cheat_sheet":["rule or step 1","rule or step 2","rule or step 3"],"summary":"..."}}"""

                parsed = self.client.complete_json(
                    prompt,
                    system=f"You are an expert {topic_name} learning coach. "
                           "Return valid JSON only, with no markdown and no "
                           "explanation.",
                    # The model reasons before it writes, and the reasoning
                    # counts against this budget; 600 could run out first.
                    max_tokens=2000,
                    temperature=0.4,
                    reasoning_effort="low",
                )
                cleaned = _clean_model_insights(parsed)
                if cleaned:
                    return cleaned
            except Exception as e:
                log.warning(f"[Insights] model error: {e}", exc_info=True)
        return None


insights_engine = QuizInsightsEngine()
