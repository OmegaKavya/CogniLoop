import logging
import json
import random
import re
from decimal import Decimal, InvalidOperation

from backend import config
from backend.llm import LLMClient, llm_client
from backend.quiz.easy_pool import EASY_POOL
from backend.quiz.figures import seen_key
from backend.quiz.hard_pool import HARD_POOL
from backend.quiz.medium_pool import MEDIUM_POOL

log = logging.getLogger(__name__)

# What each level means, written out for the model. Given only "Difficulty:
# hard", the model's idea of hard for Quantitative Aptitude is the textbook
# average-speed question, so the levels barely differ.
LEVEL_DEFINITIONS = {
    "easy": (
        "Easy: two steps of reasoning with the standard method and no trick, such as "
        "combining two facts, or one conversion followed by one calculation. A learner who "
        "has studied the topic gets it right after a little thought. Too easy, never write: "
        "a single recalled fact, a single arithmetic operation, a percentage of a number, a "
        "unit conversion, the average of a few numbers, or distance from speed and time. For "
        "a computer science topic, apply one concept to a small concrete case (trace three "
        "operations on a stack, say) rather than ask for a definition."
    ),
    "medium": (
        "Medium: three or more steps, or a common mistake waiting to happen. One of the "
        "wrong options must be exactly what that mistake produces. A two-step textbook "
        "exercise is easy, not medium."
    ),
    "hard": (
        "Hard: a twist that defeats the usual method, such as a hidden condition, two "
        "unknowns that must be set up together, a repeating cycle, or a shortcut that only "
        "works once the problem is seen the right way. A strong student who has practiced "
        "the topic should find it genuinely difficult, and the wrong options must be what "
        "the most likely wrong methods produce. Not hard: a ratio with its sum or difference "
        "given, a sequence to continue, or anything finished in two routine steps. It must "
        "still be answerable within the time limit once the twist is seen, so no long "
        "calculations."
    ),
}

# Worked examples per level for Quantitative Aptitude, the topic the pilot
# uses. Deliberately unlike any question in the written starting and check
# quizzes (backend/quiz/probe_sets.py), so the model is not nudged toward
# writing practice versions of the questions the study measures with.
LEVEL_EXAMPLES = {
    "qa": {
        "easy": [
            "A sum earns Rs 960 at 8% simple interest a year over 3 years. What is the sum? "
            "(Rs 4,000: 960 / 3 = 320 a year, and 320 / 0.08 = 4,000.)",
            "Pens bought at Rs 8 each are sold at Rs 10 each. What is the profit percentage? "
            "(25%: a profit of 2 on a cost of 8.)",
        ],
        "medium": [
            "A's salary is 25% more than B's. By what percentage is B's salary less than A's? "
            "(20%: 25 / 125. The mistake gives 25%.)",
            "Walking at 5 km/h a student reaches school 6 minutes late, and at 6 km/h 4 minutes "
            "early. How far away is the school? (5 km: d/5 - d/6 = 10/60 hours.)",
        ],
        "hard": [
            "A boat travels 48 km downstream and 48 km back upstream in 14 hours. It covers "
            "4 km downstream in the time it covers 3 km upstream. What is the speed of the "
            "stream? (1 km/h: the speeds are 4k and 3k, 48/4k + 48/3k = 14 gives k = 2, so "
            "8 and 6 km/h.)",
            "At simple interest a sum becomes 4 times itself in 10 years. In how many years "
            "does it become 10 times itself? (30 years: it gains 3 times itself every 10 "
            "years and needs to gain 9 times. Scaling 10 years by 10/4 gives the wrong 25.)",
            "Rice at Rs 40 and Rs 55 a kg is mixed and sold at Rs 54 a kg for a 20% profit. "
            "In what ratio were they mixed? (2:1: the mixture cost 54 / 1.2 = 45 a kg, and "
            "(55 - 45) : (45 - 40) = 2:1. Taking 54 as the cost gives the wrong 1:14.)",
        ],
    },
}

# An option made of a number with optional text before and after it, such as
# "Rs 1,250", "12.5%" or "8.75 km/h". A fraction such as "3/4" does not match.
_NUMERIC_OPTION = re.compile(r"^(\D*?)(-?\d[\d,]*(?:\.\d+)?)(\D*)$")


class QuizGenerator:
    """Builds adaptive quizzes, falling back to a static pool without a model.

    Provider selection, gating and timeouts live in LLMClient so that generation
    and evaluation cannot drift apart in which providers they support.
    """

    def __init__(self, ollama_url=None, model=None, client=None):
        if client is not None:
            self.client = client
        elif ollama_url is not None or model is not None:
            self.client = LLMClient(ollama_url=ollama_url, ollama_model=model)
        else:
            self.client = llm_client

    def _get_transcript_text(self, youtube_id, watch_time=0):
        if not youtube_id:
            return None
        try:
            from backend.quiz.rag_retriever import rag_retriever
            query = "Core concepts, definitions, mechanisms, and examples"
            context = rag_retriever.get_context(youtube_id, query=query, top_k=5)
            return context if context else None
        except Exception as e:
            log.warning(f"RAG service error: {e}", exc_info=True)
            return None

    def _get_question_count(self, mastery, speed_label):
        if config.PRACTICE_QUESTIONS > 0:
            return config.PRACTICE_QUESTIONS
        speed = (speed_label or "Steady").lower()
        if speed == "slow":
            base_min, base_max = 9, 10
        elif speed == "fast":
            base_min, base_max = 7, 8
        else:
            base_min, base_max = 8, 10

        if mastery < 0.35:
            base_max = min(base_max + 1, 10)
        elif mastery > 0.75:
            base_min = max(base_min - 1, 6)

        return random.randint(base_min, base_max)

    def _get_adaptive_difficulty(self, difficulty, speed_label):
        """The difficulty tier to serve. This is the caller's tier, unchanged.

        It must not override the caller (for example by speed label): the
        selected arm would then be credited with the outcome of a different
        served tier, and a policy cannot learn from an action log that does not
        record what it actually did.

        Difficulty has exactly one owner - the bandit (or the fixed tier,
        for the control group). Response speed still adapts the quiz, but
        through `_get_question_count`, where it does not contend for the same
        decision.
        """
        return difficulty

    def _normalize_text(self, text):
        return " ".join(str(text or "").strip().lower().split())

    def _ensure_unique_questions(self, questions, num_questions, avoid_questions=None):
        avoid = {self._normalize_text(q) for q in (avoid_questions or []) if q}
        seen = set(avoid)
        unique = []

        if isinstance(questions, list):
            for question in questions:
                if not isinstance(question, dict):
                    continue
                # A question with a figure is told apart by its figure too.
                norm = self._normalize_text(seen_key(question)) if question.get("text") else ""
                if not norm or norm in seen:
                    continue
                seen.add(norm)
                unique.append(question)
                if len(unique) >= num_questions:
                    break

        for idx, question in enumerate(unique, start=1):
            question["id"] = idx

        return unique

    def _build_prompt(self, topic_id, topic_name, num_questions, adaptive_difficulty,
                      cluster, speed_label, mastery, context_prompt, avoid_questions):
        """The generation prompt. The level is the only thing that sets how
        hard the questions are.

        Nothing chosen by mastery is added, so two quizzes at one level do not
        differ by learner. `cluster`, `speed_label` and `mastery` are kept in
        the signature for callers but do not reach the prompt.
        """
        level = adaptive_difficulty if adaptive_difficulty in LEVEL_DEFINITIONS else "medium"
        examples = (LEVEL_EXAMPLES.get(topic_id) or {}).get(level) or []
        example_line = "".join(f"\nExample at this level (do not reuse it): {e}" for e in examples)

        # Forty, not fifteen: the check quiz passes every question the learner
        # has seen, and with only fifteen in the prompt the model was free to
        # write the rest again, leaving the filter too few new ones to keep.
        avoid_list = json.dumps((avoid_questions or [])[:40])

        return f"""{context_prompt}
Generate a {num_questions}-question MCQ quiz on: {topic_name}
Difficulty: {level}.
{LEVEL_DEFINITIONS[level]}{example_line}

Rules:
1. Questions MUST test {topic_name} concepts only - no study habits or generic advice.
2. Every question is at the level above. Order them from the most direct to the most twisted within that level.
3. Each question has exactly one correct option and three wrong ones. Solve each question yourself before writing it, check that what it describes is possible, and give as "answer" the exact text of the correct option. Write amounts of money in Rs.
4. If the answer is a number with decimals, write the other options with the same number of decimal places.
5. A hint names the method or the first step. It never contains the answer or a number from the working.
6. Avoid repeating: {avoid_list}
7. Write maths as plain text a learner can read, never LaTeX: fractions as 3/4, powers as x², × for multiplication, no backslashes or dollar signs.

Return ONLY valid JSON:
{{"topic_id":"{topic_id}","difficulty":"{level}","num_questions":{num_questions},"questions":[{{"id":1,"text":"...","options":["A","B","C","D"],"answer":"exact correct option text","hint":"..."}}]}}"""

    def _valid_questions(self, questions):
        """The well-formed questions, each with `answer` set to its option's
        exact text.

        Only a bad question is dropped, not the whole quiz, so one answer that
        does not match its options does not send all ten to the authored bank.
        The generator makes up a short quiz from the bank, as it does when
        questions are filtered out as seen.
        """
        valid = []
        for idx, q in enumerate(questions if isinstance(questions, list) else []):
            if not self._is_valid_quiz({"questions": [q]}, min_questions=1):
                log.warning(f"[QuizGen] dropped question {idx + 1}: malformed")
                continue
            wanted = self._normalize_text(q.get("answer"))
            q["answer"] = next(opt for opt in q["options"] if self._normalize_text(opt) == wanted)
            valid.append(self._match_decimal_places(q))
        return valid

    @staticmethod
    def _match_decimal_places(question):
        """Write all of a question's numeric options to the same number of
        decimal places.

        A decimal answer among whole numbers (8.75 next to 9, 10 and 11) gives
        itself away. Formatting every option alike removes the cue. Options
        that are not all numbers with the same surrounding text are left
        alone.
        """
        options = question.get("options")
        if not isinstance(options, list) or len(options) < 2:
            return question
        parts = []
        for option in options:
            match = _NUMERIC_OPTION.match(str(option).strip())
            if not match:
                return question
            parts.append(match.groups())
        if len({p[0].strip() for p in parts}) > 1 or len({p[2].strip() for p in parts}) > 1:
            return question
        places = [len(p[1].split(".")[1]) if "." in p[1] else 0 for p in parts]
        target = max(places)
        if target == 0 or min(places) == target:
            return question
        grouped = any("," in p[1] for p in parts)
        try:
            formatted = [
                f"{p[0]}{Decimal(p[1].replace(',', '')):{',' if grouped else ''}.{target}f}{p[2]}"
                for p in parts
            ]
        except InvalidOperation:
            return question
        if len(set(formatted)) != len(formatted):
            return question
        mapping = dict(zip(options, formatted))
        if question.get("answer") in mapping:
            question["answer"] = mapping[question["answer"]]
            question["options"] = formatted
            # The notes on wrong options are keyed by the option's text.
            if isinstance(question.get("wrong_options"), dict):
                question["wrong_options"] = {mapping.get(k, k): v
                                             for k, v in question["wrong_options"].items()}
        return question

    def _is_valid_quiz(self, quiz_data, min_questions=5):
        if not quiz_data or not isinstance(quiz_data, dict):
            return False
        questions = quiz_data.get("questions")
        if not questions or not isinstance(questions, list):
            return False
        if len(questions) < min_questions:
            log.warning(f"[QuizGen] Validation failed: got only {len(questions)} questions, expected at least {min_questions}")
            return False
        for idx, q in enumerate(questions):
            if not isinstance(q, dict):
                log.warning(f"[QuizGen] Validation failed at index {idx}: question is not a dictionary")
                return False
            text = q.get("text")
            options = q.get("options")
            answer = q.get("answer")
            if not text or not isinstance(text, str) or not text.strip():
                log.warning(f"[QuizGen] Validation failed at index {idx}: missing or empty 'text'")
                return False
            if not options or not isinstance(options, list) or len(options) < 4:
                log.warning(f"[QuizGen] Validation failed at index {idx}: 'options' must be a list with at least 4 items")
                return False
            if not all(isinstance(opt, str) and opt.strip() for opt in options):
                log.warning(f"[QuizGen] Validation failed at index {idx}: 'options' contains empty or non-string elements")
                return False
            normalized_answer = self._normalize_text(answer)
            normalized_options = [self._normalize_text(opt) for opt in options]
            if not normalized_answer or normalized_answer not in normalized_options:
                log.warning(f"[QuizGen] Validation failed at index {idx}: 'answer' ({answer}) must match one of the 'options'")
                return False
        return True

    def generate_quiz(self, topic_id, topic_name, youtube_id, watch_time=0,
                      difficulty="medium", mastery=0.3, cluster="General Learner",
                      speed_label="Steady", avoid_questions=None, exclude_questions=None,
                      focus_kinds=None):
        """A quiz at `difficulty`, written by the model where it can be.

        `avoid_questions` are shown to the model and filtered out of what it
        writes. `exclude_questions` are only filtered out, never shown: they
        are the written starting and check quizzes, and listing them in the
        prompt would invite practice versions of exactly those questions.
        `focus_kinds` are the kinds of question the learner has missed, most
        missed first: up to half of a written-pool quiz is drawn from them.
        """

        num_questions = self._get_question_count(mastery, speed_label)
        adaptive_difficulty = self._get_adaptive_difficulty(difficulty, speed_label)
        log.info(f"[QuizGen] difficulty={adaptive_difficulty}, questions={num_questions}, mastery={mastery:.2f}, cluster={cluster}, speed={speed_label}")

        # A topic with a written pool never gets model-written questions at
        # that level: see easy_pool.py, medium_pool.py and hard_pool.py.
        pools = {"easy": EASY_POOL, "medium": MEDIUM_POOL, "hard": HARD_POOL}
        pool = pools.get(adaptive_difficulty, {}).get(topic_id)
        if pool:
            quiz = self._from_pool(topic_id, pool, adaptive_difficulty, num_questions,
                                   list(avoid_questions or []) + list(exclude_questions or []),
                                   focus_kinds=focus_kinds)
            log.info(f"[QuizGen] {adaptive_difficulty} quiz from the written pool: "
                  f"{len(quiz['questions'])} questions")
            return quiz

        transcript_context = self._get_transcript_text(youtube_id, watch_time)
        if transcript_context and transcript_context != "No relevant context found in transcript.":
            context_prompt = f"Use this retrieved video transcript context:\n\n{transcript_context}\n"
        else:
            context_prompt = f"Topic: {topic_name}. Use general academic knowledge.\n"

        prompt = self._build_prompt(
            topic_id, topic_name, num_questions, adaptive_difficulty,
            cluster, speed_label, mastery, context_prompt, avoid_questions
        )

        quiz_data = self.client.complete_json(
            prompt,
            system="You are an expert educational quiz generator. Always return "
                   "valid JSON only, no markdown, no explanation.",
            max_tokens=config.QUIZ_MAX_TOKENS,
            temperature=0.7,
            wait_on_limit=config.QUIZ_RATE_LIMIT_WAIT,
            # Default reasoning effort, on purpose. "low" uses about a tenth of
            # the tokens but writes many wrong answer keys; the reasoning is
            # what makes the keys right.
        )
        if not quiz_data:
            log.warning(f"[QuizGen] No model output from {self.client.providers() or 'any provider'}")

        # Static fallback
        if not quiz_data or "questions" not in quiz_data:
            log.warning("[QuizGen] Using static fallback questions")
            return self._fallback(topic_id, topic_name, adaptive_difficulty, num_questions, avoid_questions)

        written = quiz_data.get("questions", [])
        valid = self._valid_questions(written)
        cleaned_questions = self._ensure_unique_questions(
            valid,
            num_questions,
            avoid_questions=list(avoid_questions or []) + list(exclude_questions or [])
        )
        log.info(f"[QuizGen] model wrote {len(written) if isinstance(written, list) else 0} "
              f"questions: {len(valid)} well formed, {len(cleaned_questions)} new")

        quiz_data["questions"] = cleaned_questions
        quiz_data["num_questions"] = len(cleaned_questions)
        # The model echoes a `difficulty` field back, and what it echoes is not
        # reliably the tier it was asked for. The served tier is authoritative:
        # it is what the bandit chose and what its arm will be credited with.
        quiz_data["difficulty"] = adaptive_difficulty

        # Too few left once seen questions are filtered out: keep the model's
        # new ones and make up the number from the bank, rather than throwing
        # the whole quiz away. A check quiz in the control arm, which
        # practices with the probe's own inputs, is the likeliest to lose
        # questions this way, so discarding it pushed that arm onto the bank.
        if (0 < len(cleaned_questions) < 5
                and self._is_valid_quiz({"questions": cleaned_questions}, min_questions=1)):
            taken = [q.get("text") for q in cleaned_questions]
            bank = self._get_fallback_quiz(topic_id, topic_name, adaptive_difficulty, num_questions,
                                           list(avoid_questions or []) + taken)
            log.info(f"[QuizGen] mixed: {len(cleaned_questions)} from the model, "
                  f"{num_questions - len(cleaned_questions)} from the bank")
            questions = cleaned_questions + bank["questions"][:num_questions - len(cleaned_questions)]
            for idx, question in enumerate(questions, start=1):
                question["id"] = idx
            quiz_data["questions"] = questions
            quiz_data["num_questions"] = len(questions)
            quiz_data["source"] = "mixed"
            if self._is_valid_quiz(quiz_data, min_questions=5):
                return self._shuffle_question_options(quiz_data)

        if not self._is_valid_quiz(quiz_data, min_questions=5):
            log.warning("[QuizGen] no usable questions from the model; using the bank")
            return self._fallback(topic_id, topic_name, adaptive_difficulty, num_questions, avoid_questions)

        log.info(f"[QuizGen] Returning {len(cleaned_questions)} unique questions")
        quiz_data["source"] = "model"
        return self._shuffle_question_options(quiz_data)

    def _from_pool(self, topic_id, pool, difficulty, num_questions, avoid_questions,
                   focus_kinds=None):
        """A quiz drawn from a written pool, questions not yet seen first.

        Your mistakes come back: when the learner has missed some
        kinds of question, up to half the quiz is unseen questions of those
        kinds, the most-missed kind first, and the rest is the usual mix. The
        same rule for both groups. Each such question is marked "comeback".

        Copies, so that numbering and shuffling never touch the pool itself.
        """
        questions = [dict(q, options=list(q["options"])) for q in pool]
        random.shuffle(questions)
        comeback = []
        if focus_kinds:
            from backend.quiz.revision import family_of
            rank = {kind: i for i, kind in enumerate(focus_kinds)}
            unseen = self._ensure_unique_questions(questions, len(questions), avoid_questions=avoid_questions)
            matching = [q for q in unseen if (family_of(q, topic_id) or (None,))[0] in rank]
            matching.sort(key=lambda q: rank[family_of(q, topic_id)[0]])
            # Spread over the missed kinds rather than filling up on the first.
            by_kind = {}
            for q in matching:
                by_kind.setdefault(family_of(q, topic_id)[0], []).append(q)
            while len(comeback) < num_questions // 2 and any(by_kind.values()):
                for kind in sorted(by_kind, key=rank.get):
                    if by_kind[kind] and len(comeback) < num_questions // 2:
                        comeback.append(dict(by_kind[kind].pop(0), comeback=True))
        taken = {self._normalize_text(seen_key(q)) for q in comeback}
        rest = self._unseen_first([q for q in questions if self._normalize_text(seen_key(q)) not in taken],
                                  num_questions - len(comeback),
                                  list(avoid_questions or []) + [seen_key(q) for q in comeback])
        chosen = comeback + rest
        random.shuffle(chosen)
        self._open_with_a_quicker_question(chosen, pool)
        chosen = [self._match_decimal_places(q) for q in chosen]
        for idx, question in enumerate(chosen, start=1):
            question["id"] = idx
        quiz = {"topic_id": topic_id, "difficulty": difficulty,
                "num_questions": len(chosen), "questions": chosen, "source": "pool"}
        return self._shuffle_question_options(quiz)

    @staticmethod
    def _open_with_a_quicker_question(chosen, pool):
        """Move a question from the quicker half of the pool to the front, when
        the pool says how long every one of its questions takes, so no quiz
        opens on a wall. A pool with only some times has no fair median."""
        times = sorted(q["seconds_to_solve"] for q in pool if q.get("seconds_to_solve"))
        if not times or len(times) < len(pool):
            return
        median = times[len(times) // 2]
        quick = next((i for i, q in enumerate(chosen) if q.get("seconds_to_solve", median + 1) <= median), None)
        if quick:
            chosen[0], chosen[quick] = chosen[quick], chosen[0]

    def _fallback(self, topic_id, topic_name, difficulty, num_questions, avoid_questions):
        # Marked, because a topic's authored bank is small (twelve questions
        # for most topics) and a check quiz drawn from it may repeat questions
        # the learner has seen. The attempt records this so the analysis can
        # tell those quizzes apart.
        quiz = self._get_fallback_quiz(topic_id, topic_name, difficulty, num_questions, avoid_questions)
        quiz["source"] = "fallback"
        return self._shuffle_question_options(quiz)

    def _unseen_first(self, questions, num_questions, avoid_questions):
        """Questions not yet seen, then seen ones to make up the number."""
        unique = self._ensure_unique_questions(questions, num_questions, avoid_questions=avoid_questions)
        if len(unique) < num_questions:
            taken = {self._normalize_text(seen_key(q)) for q in unique}
            unique += [q for q in questions
                       if self._normalize_text(seen_key(q)) not in taken][:num_questions - len(unique)]
        return unique

    @staticmethod
    def _shuffle_question_options(quiz_data):
        """Randomise option order within each question.

        Authored fallback questions list the correct answer first, and a model
        asked for JSON tends to do the same. Served in that order, a learner who
        notices can score full marks by always picking the first option. That
        matters more here than for the in-video checkpoints: quiz scores feed
        mastery estimation and the difficulty policy, so a positional shortcut
        would saturate mastery and corrupt the signal the system adapts on.

        The answer is stored as its exact text rather than an index, so
        reordering the options cannot invalidate it.
        """
        for question in (quiz_data or {}).get("questions", []):
            options = question.get("options")
            if isinstance(options, list) and len(options) > 1:
                random.shuffle(options)
        return quiz_data

    def _get_fallback_quiz(self, topic_id, topic_name, difficulty, num_questions=7, avoid_questions=None):
        try:
            from utils.constants import SUBMODULE_DEFINITIONS
            if topic_id in SUBMODULE_DEFINITIONS:
                all_questions = []
                for sub in SUBMODULE_DEFINITIONS[topic_id]:
                    for cp in sub.get("checkpoints", []):
                        correct_text = cp["options"][cp["correct_index"]]
                        all_questions.append({
                            "id": cp["id"],
                            "text": cp["question"],
                            # A copy: the quiz's options are shuffled in place
                            # below, and shuffling the bank's own list would
                            # reorder it under its correct_index, grading later
                            # quizzes and checkpoints against the wrong answer.
                            "options": list(cp["options"]),
                            "answer": correct_text,
                            # The hint is not the worked explanation, which
                            # would hand over the answer. The explanation is
                            # shown only after answering.
                            "hint": cp.get("hint", ""),
                            "explanation": cp["explanation"]
                        })
                if all_questions:
                    random.shuffle(all_questions)
                    unique_questions = self._unseen_first(all_questions, num_questions, avoid_questions)
                    for idx, question in enumerate(unique_questions, start=1):
                        question["id"] = idx
                    return {
                        "topic_id": topic_id,
                        "difficulty": difficulty,
                        "num_questions": len(unique_questions),
                        "questions": unique_questions
                    }
        except Exception as e:
            log.warning(f"[QuizGen] Specific fallback failed, using generic: {e}", exc_info=True)

        all_questions = [
            {"id": 1, "text": f"Which statement best defines the core purpose of {topic_name}?",
             "options": ["A framework for modeling and solving domain-specific problems", "A memorization-only method with no decision-making", "A topic used only for historical context", "A concept unrelated to system behavior"],
             "answer": "A framework for modeling and solving domain-specific problems", "hint": "Pick the option that captures what the topic is fundamentally used for."},
            {"id": 2, "text": f"In {topic_name}, why are foundational concepts introduced before advanced techniques?",
             "options": ["Advanced reasoning depends on core principles", "Because advanced concepts are less useful", "Only beginners need theory", "Order does not affect understanding"],
             "answer": "Advanced reasoning depends on core principles", "hint": "Look for the dependency relationship between basics and advanced ideas."},
            {"id": 3, "text": f"Which scenario is the best example of applying {topic_name} conceptually rather than mechanically?",
             "options": ["Choosing an approach based on constraints and explaining why", "Applying the same fixed steps to every problem", "Ignoring assumptions and focusing only on final output", "Selecting options by pattern matching alone"],
             "answer": "Choosing an approach based on constraints and explaining why", "hint": "Conceptual use means adapting ideas to context."},
            {"id": 4, "text": f"When comparing two methods in {topic_name}, which criterion most directly reflects conceptual correctness?",
             "options": ["How well assumptions match the problem model", "How quickly the answer was guessed", "How long the option text is", "How familiar the method name sounds"],
             "answer": "How well assumptions match the problem model", "hint": "Correctness starts with valid assumptions."},
            {"id": 5, "text": f"A common misconception in {topic_name} is that one rule fits all situations. Why is this incorrect?",
             "options": ["Different constraints require different conceptual choices", "Rules never work in any context", "Concepts are optional for real systems", "All problems in the topic are identical"],
             "answer": "Different constraints require different conceptual choices", "hint": "Think about variability in constraints and goals."},
            {"id": 6, "text": f"In {topic_name}, what is the most reliable way to evaluate whether a solution generalizes beyond one example?",
             "options": ["Test reasoning against edge cases and changed assumptions", "Check only one successful case", "Prefer the shortest explanation", "Reuse the previous answer unchanged"],
             "answer": "Test reasoning against edge cases and changed assumptions", "hint": "Generalization requires stress-testing the model, not one sample."},
            {"id": 7, "text": f"Which change would most likely break a valid solution approach in {topic_name}?",
             "options": ["Violating a core assumption of the approach", "Renaming variables consistently", "Reordering equivalent explanation steps", "Using clearer notation"],
             "answer": "Violating a core assumption of the approach", "hint": "Identify what the approach fundamentally depends on."},
            {"id": 8, "text": f"An advanced decision in {topic_name} usually involves which trade-off?",
             "options": ["Balancing optimality, complexity, and constraints", "Choosing whichever method is newest", "Maximizing steps regardless of outcomes", "Ignoring failure modes"],
             "answer": "Balancing optimality, complexity, and constraints", "hint": "Advanced decisions are rarely one-dimensional."},
            {"id": 9, "text": f"In a failure analysis for {topic_name}, what question best targets root cause?",
             "options": ["Which assumption or model condition was violated?", "Who answered fastest?", "Which explanation used more keywords?", "How many times was the solution repeated?"],
             "answer": "Which assumption or model condition was violated?", "hint": "Root cause analysis starts from model breakdowns."},
            {"id": 10, "text": f"Which option represents higher-order understanding in {topic_name}?",
             "options": ["Predicting behavior under unseen constraints", "Recalling one definition verbatim", "Selecting by elimination without reasoning", "Repeating a solved example exactly"],
             "answer": "Predicting behavior under unseen constraints", "hint": "Higher-order understanding supports prediction in new situations."},
        ]
        random.shuffle(all_questions)
        unique_questions = self._unseen_first(all_questions, num_questions, avoid_questions)
        for idx, question in enumerate(unique_questions, start=1):
            question["id"] = idx

        return {
            "topic_id": topic_id,
            "difficulty": difficulty,
            "num_questions": len(unique_questions),
            "questions": unique_questions
        }


quiz_gen = QuizGenerator()