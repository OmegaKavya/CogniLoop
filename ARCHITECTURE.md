# Architecture: CogniLoop

**Author**: Kavya Aggarwal

How CogniLoop is put together: the request path, the models behind each
decision, the storage layer, and the safeguards for the research pilot. For
what the system is and how to run it, see [README.md](README.md).

---

## 1. System overview

```mermaid
flowchart LR
    U[Learner's browser] -->|HTTP + JSON, CSRF token| F[Flask app: app.py]

    F --> T[Jinja templates + page scripts]
    F --> A[Auth, sessions, consent]
    F --> QG[Quiz generator]
    F --> QE[Quiz evaluator]
    F --> QI[Feedback and diagnosis]
    F --> DR[Difficulty rule]
    F --> CB[Contextual bandit, shadowing]
    F --> BKT[Bayesian Knowledge Tracing]
    F --> MP[Video-behaviour patterns]
    F --> RA[Research report]

    QG -->|primary| GR[Groq: openai/gpt-oss-20b]
    QG -->|development only| O[Ollama: llama3.2]
    QG -->|always available| HB[Hand-written question bank]
    QG -->|Quantitative Aptitude, every level| HP[Hand-written pools: easy, medium, hard]
    F --> PF[Written First check and Final check]
    QI -->|review summary, in the background| GR
    QG --> RAG[Transcript retrieval: ChromaDB]
    RAG --> YT[YouTube transcripts, when available]

    F --> REP[Repositories]
    REP --> D[(Documents: Postgres when DATABASE_URL is set, else JSON files)]
```

---

## 2. Layers

### Presentation (`frontend/templates/`, `static/`)
- **Pages:** landing, sign-up (with the consent statement), log-in, privacy,
  How CogniLoop works (`/about`), dashboard, lesson (video, checkpoints,
  study notes), quiz and results, quiz review, progress, and a printable
  revision sheet (`export_cheat_sheet.html`).
- **Landing page:** a self-playing 3D sequence drawn with three.js
  (`frontend/src/landing3d.js`). `scripts/build_landing3d.sh` bundles only the
  parts of three.js the scene imports, at pinned versions, into
  `static/js/landing3d.min.js`; rerun it after editing the source. The page is
  usable while the sequence plays, the visitor can pause it, and under
  reduced motion nothing animates.
- **Question figures:** reasoning questions that need a picture carry a figure
  spec, which `backend/quiz/figures.py` draws as inline SVG on the server, with
  a text description for screen readers. The browser never receives the spec.
- **Design system:** teal and amber on a light or dark surface, Literata for
  headings and IBM Plex Sans for text (`static/css/style.css`). Icons are
  Lucide (ISC licence) from one sprite, `static/icons/lucide.svg`, through the
  `icon()` macro in `frontend/templates/_icons.html`. Themes follow the system
  setting and can be switched per browser (`static/js/theme.js`).
- **Request security:** `static/js/security_guard.js` attaches the CSRF token
  to every state-changing `fetch` (double-submit cookie). It once tried to
  block right-click and developer tools; that was removed, because the
  protection belongs on the server, where the answer key is now kept.
- **What the server sends:** quizzes reach the page without their answer key,
  as a redacted copy plus an opaque token (`public_view` in
  `backend/quiz/quiz_session.py`).

### Application (`app.py`)
- Routes, sessions and the request pipeline. Passwords are hashed with
  PBKDF2-HMAC-SHA256 (600,000 iterations, per-account salt, constant-time
  comparison).
- **Sessions:** the signed cookie holds the user id, name, CSRF token and a
  session epoch, and nothing about the study arm, which is read from the
  stored account on each request. Logging out bumps the account's epoch, so
  every earlier copy of the cookie stops working. Request bodies are capped
  at 256 KB, and a quiz submission keeps only the four fields it uses.
- **Input checks:** sign-up refuses a name over 80 characters or with
  control characters, an email over 254 characters or not shaped like one,
  and a password outside 8 to 128 characters (`registration_problem` in
  `backend/auth/auth_service.py`). Log-in checks only lengths, so a password
  set before the minimum existed still works.
- **Logging:** one logger, `cogniloop`, writes to stdout at `LOG_LEVEL`
  (default INFO). A crash is logged with the request path and user id only,
  and answered with an error page the learner can act on; lockouts are logged
  without the account or address.
- **Consent:** registration requires an explicit `consent: true` and the
  current `consent_version` (409 if the page was loaded under an older
  statement), and stores `consented_at` (UTC) and `consent_version` on the
  account. A second model provider, if configured, is part of the version.
  Log-in signs in an account whose stored version is not the current one only
  when the same request agrees to the current statement, which the log-in page
  then shows; agreeing records the new version and time. An account from an
  earlier study version also starts the current one empty: in one transaction
  `backend/version_archive.py` moves its attempts, progress, mastery, behaviour
  log, feedback and study fields to `data/version_archive.json`, drops any open
  quiz, and marks it as used before. The research report for that earlier
  version reads the archive entry as a participation of its own, under the
  account fields it was recorded with. A session opened before the statement
  changed ends on its next request, so its holder signs in and agrees.
  `scripts/delete_participant.py` removes the archive entry with everything
  else. Accounts on `ADMIN_EMAILS` are exempt from
  the consent check: they are the researcher's, not participants', and every
  analysis leaves them out.
- **Pages built from the stored state:** the dashboard derives the learner's
  focus topic and study-track position from their attempts; progress derives
  per-topic averages and the estimate after each quiz.
- **Security headers** on every response, including a Content Security Policy
  that allows scripts only from the app itself (its pages use inline scripts)
  and from YouTube's player.

### Domain services (`backend/`)
- `backend/bkt/bkt_engine.py`: **Bayesian Knowledge Tracing.** Mastery is a
  latent binary state $P(L_n)$ per topic, with guess $P(G)$ and slip $P(S)$
  set by difficulty tier (easy $0.30/0.05$, medium $0.20/0.10$, hard
  $0.10/0.15$). `scripts/train_models.py` can fit per-skill parameters and
  refuses degenerate fits.
- `backend/adaptation/difficulty_rule.py`: **the pilot's difficulty rule** for
  the experimental group. After a practice quiz, 70% or more moves the learner
  up a tier, under 40% down one; a First check or Final check mixes the tiers, so
  its score is read as if taken at medium. Per learner and immediate. The
  control group stays at medium.
- `backend/adaptation/bandit_policy.py`: **contextual bandit** over the three
  tiers, one Beta posterior per tier per context $s = \langle C, M_{bin}
  \rangle$, updated with one success or failure per question served, a timeout counting as a failure (a
  written question at its own tier) in the context recorded when the quiz was
  issued; the estimate after the update belongs to the next decision, not this
  one. In the pilot it decides nothing: every practice quiz records the tier it
  would have served, and it learns from both groups. With
  `DIFFICULTY_POLICY=bandit` it decides for the experimental group and learns
  from that group only. The default `thompson` strategy picks the tier with
  the best sampled success rate; `target` picks the tier nearest
  `BANDIT_TARGET_RATE` (0.70). Simulated with the pilot's settings, it served
  the first strong participants easy on 45 to 63% of practice quizzes, because
  it learns across learners; that is why the pilot runs the rule.
- `backend/adaptation/micro_pattern.py`: records pause, rewind, skip and
  watch-percentage events, and classifies learners with a K-Means model when
  one has been fitted. None is fitted in the deployed pilot, so the context
  $C$ is "General Learner" for everyone and the bandit adapts on mastery band
  alone.
- `backend/quiz/quiz_generator.py`: a topic with a written pool at the
  requested level is served from it and never reaches a model (Quantitative
  Aptitude has all three: `easy_pool.py`, `medium_pool.py`, `hard_pool.py`).
  Otherwise generation through Groq, then Ollama in development, then the
  hand-written bank. The prompt defines each tier in
  words, with worked Quantitative Aptitude examples, and the tier is the only
  thing that sets difficulty. A malformed question is dropped on its own
  rather than sinking the quiz, and numeric options are written to the same
  number of decimal places so a lone decimal cannot give the answer away. Easy
  and hard Quantitative Aptitude quizzes come from hand-written pools,
  `backend/quiz/easy_pool.py` (two hundred) and `backend/quiz/hard_pool.py` (a
  hundred), whose answers `tests/test_easy_pool.py` and `tests/test_hard_pool.py`
  recompute.
  The model reasons before it answers, and the reasoning counts against the
  output budget (`QUIZ_MAX_TOKENS`) and the provider's per-minute allowance; a
  quiz refused for that waits once and retries. Every practice quiz has 8
  questions in both groups (`PRACTICE_QUESTIONS`; it used to follow mastery and
  pace, which gave the two groups different lengths); recent questions are
  excluded to avoid repeats. Each question gets 30 seconds, or 60 for Quantitative Aptitude, at
  every tier (`config.question_seconds`), and each attempt records its limit.
  Maths the model writes as LaTeX is kept through JSON parsing and returned as
  plain text such as 3/4, x² and × (`backend/math_text.py`).
- `backend/quiz/rag_retriever.py`: indexes lecture transcripts in ChromaDB and
  adds relevant passages to the generation prompt when a transcript is
  available; otherwise the prompt proceeds without one.
- `backend/quiz/quiz_evaluator.py`: grades multiple-choice answers by exact
  match. The model writes one sentence of feedback per question and is told
  the verdict rather than asked for it, so feedback cannot contradict the
  grade. A question with a hand-written explanation uses that instead, and the
  the First check and Final check get no feedback, since the First check's
  explanations would teach the Final check.
- `backend/quiz/quiz_insights.py`: a deterministic diagnosis from answer times
  (a rushed guess is faster than the quickest 10% of correct answers on that
  topic and level; "took long, still wrong" is slower than 90% of them, which
  timing cannot split into a gap in the idea or a slip in the working; a
  correct answer is never flagged). The cutoffs are learned from participants'
  correct answers in `backend/quiz/time_cutoffs.py`, with fallbacks (8 s, and
  `config.DIAGNOSIS_CONFUSED_FRACTION` of the limit) until a topic and level
  has 30 correct answers, and each attempt stores the cutoffs that labelled
  it. With focus concepts, rules to remember and
  links from a fixed list of checked pages. The model never supplies links.
  These are stored with the attempt for the study but no longer shown to
  learners, who see their answers, the worked solutions and where they lost
  marks instead.
  - **No model rewrite of the advice.** A background thread used to ask the
    model to rewrite it after the response; no page shows the advice any
    more, so that call is gone, and the same thread and in-flight cap now
    write the review summary (`backend/quiz/summary.py`). The score, the
    mastery update and the next difficulty are computed locally.
- `backend/quiz/progress_by_type.py`: each learner's answers on a topic counted by kind of question (placed by wording, as in `revision.py`) and by session (a gap of six hours or more starts a new one), with a trend per kind. The dashboard names the kind costing the most marks and, when one is at least half right, the strongest; the Progress page shows every kind per session. Built from the learner's own answers only.
- `backend/quiz/lesson_card.py`: the short lesson on the Start card of each practice quiz in the study, both groups alike: one section of the written notes (idea, steps, one worked example) for the learner's weakest kind of question, or the kind missed most in their last quiz before there are enough answers. The attempt records which kind was shown and how many seconds the card was on screen before Start.
- **Your mistakes come back** (`QuizGenerator._from_pool`, `app.missed_kinds`): up to half of a practice quiz drawn from a written pool is unseen questions of the kinds the learner has missed on that topic, most missed first and spread across them, the same rule for both groups. Such questions are marked `comeback`, and each attempt records how many it had.
- `backend/quiz/summary.py`: the short summary at the top of the review page. Facts come from the learner's own answers (a real strength, at least half right; the kind that cost the most marks, with question numbers; one step from the written notes), and a plain version is stored with the attempt at once. After a practice quiz, a background thread (`app.write_summary_in_background`) asks the model to rewrite it from those facts only; a check rejects text naming a question or kind not in the facts, praise, or guesses at the learner's reasoning, and the plain version stays. Never rewritten after a First check.
- `backend/analytics/metrics.py`: Computes each arm's normalised change from pre to post (Marx and Cummings, 2007): a gain divided by the room to gain, $\frac{\text{Post} - \text{Pre}}{100 - \text{Pre}}$, a loss by the room to lose, $\frac{\text{Post} - \text{Pre}}{\text{Pre}}$, so every participant lies in $[-1, 1]$ and one bad Final check cannot outweigh several gains. No change at 0 or 100 is undefined and counted as `gain_undefined`. Arms are compared with Welch's t-test, which does not assume equal variances.
  - **One unit per participant and topic.** Each topic a participant took both probes on counts once, in the group recorded on that topic's First check; arms are compared pooled across topics, each topic is also reported alone (`by_topic`), and `people_in_both_groups` counts those who contributed to each arm, whose units are not independent (the report says so beside the p-value). `?version=v2` or `v1` limits the report to one round of the pilot.
  - **Pre and Post are probe quizzes, not practice quizzes.** The first quiz on a topic (pre) and the Final check the learner starts (post) are the same for both arms: for Quantitative Aptitude, two matched hand-written forms, each given first equally often; for other topics, generated with identical inputs (`app.PROBE_INPUTS`: medium difficulty, fixed mastery and profile). Practice quizzes differ by arm by design, so comparing first and last practice scores would measure which tier was served as much as what was learned, the difficulty confound in raw scores. Participants who never take the Final check are reported per arm as `without_check_quiz`, so differential drop-out is visible. The server records one Final check per topic, after the pre-test and three practice quizzes, and for a Track B participant (the track is chosen on the First check's Start card) practice 3 and the Final check open no earlier than `config.TRACK_B_GAP_HOURS` (48) after the First check; a pre-test or Final check not yet submitted is handed back unchanged on reload (and never evicted by the cap on open quizzes, and issued once even under simultaneous requests), so neither can be redrawn while it is open; one abandoned for over three hours expires. Practice quizzes avoid the questions of an open probe. The Final check avoids every question the learner has seen, the pre-test's first; a model quiz left short by that filter is topped up from the topic's authored bank, and a quiz drawn wholly or partly from the bank may repeat some seen questions. Each attempt records its `source` (form, model, mixed, fallback, or pool for a hard practice quiz from the written pool) and, on a probe, its `form`, and the report counts, per arm, the participants with a probe drawn from the bank (`participants_with_bank_probe`). A duplicate probe from a second tab is recorded as practice. Each attempt records the arm it was served under. Gains are reported pooled and split by the time between the two probes (same day, or across sessions), since the tester guide's one-sitting and two-week tracks measure different things. Each arm's mean score on each level of question (`by_level`: easy, medium, hard) on the written First check and Final check is reported too, with its change.

### Repository & Persistence Layer (`backend/repositories/` & `data/`)
- Implements the Repository Pattern over `backend/storage.py`, which holds a single advisory lock across each read-modify-write and swaps the file in with an atomic `os.replace`. Reading and writing under separate locks loses concurrent updates, which is what the earlier implementation did.
- This gives atomicity and isolation for a single file and durability via `fsync`. It is **not** a transactional database: there are no cross-file transactions, so operations spanning two files are not atomic together.

**Since v4.0 the backend is selectable.** `backend/storage.py` exposes `open_store`, which returns a Postgres-backed `PgStore` when `DATABASE_URL` is set and the file-backed `JsonStore` otherwise. Both implement one contract, so the five call sites are identical either way and the test suite still runs with no database. The topic catalogue, `data/videos.json`, is the exception: it is content that ships with the code, so `VideoRepository` reads the file in every environment, and a topic added to it appears with the next deploy. On Render, start-up also copies the file into Postgres when the copy differs (`mirror_to_database`), so the database's copy follows every push to main; nowhere else is it written, since a local file may hold unpushed changes.

This was not a preference. Render's free tier has an ephemeral filesystem and `render.yaml` declares no disk, so every deploy, restart and idle spin-down destroyed every account, mastery estimate and attempt history. Measured, not assumed: an account registered at 15:01 could not log in at 16:05 the same day.

`PgStore` keeps the file path as the document key, so `data/users.json` addresses the same document in either backend and the migration script, the backups and the call sites all name things the same way. `update()` holds `SELECT ... FOR UPDATE` across the read-modify-write, which is the cross-machine equivalent of the advisory lock it replaces. That makes this the first version that would survive running more than one instance, which the file backend never could.

**Reads are filtered and projected in the store, not in Python.** Moving to a
database turned a previously harmless habit into a real cost: reading a whole
document to use part of it is free against a local file and is network
transfer against a host elsewhere. The attempts document is the one that grows
without bound, since every learner appends to the same array and every entry
carries the full text, options and per-question feedback of the quiz that
produced it, so rendering one learner's dashboard was transferring every
attempt by every learner.

`query_list(match, drop_keys)` pushes the filter and the key removal into
SQL. `JsonStore` implements the same method against the parsed document, so
callers cannot tell the backends apart; matches compare as
text on both, because Postgres `->>` always yields text and a silent
string-versus-integer disagreement would only appear in production. Document
order is preserved through `WITH ORDINALITY`, since callers read the last
element as the most recent attempt.

- Locks are advisory and per-file, so they coordinate processes on one host. They do not coordinate across hosts.

---

## 3. Request lifecycles

### A. Watching a lesson
1. The player sends timestamp events to `POST /api/video-track`.
2. The server records watch progress and the pause, rewind and skip pattern,
   and the page shows checkpoint questions at set points in the video.
3. With a fitted K-Means model, the pattern sets the learner's type for later
   quizzes; without one, nothing downstream changes.

### B. Building a quiz (`GET /api/quiz-data/<topic_id>`)
1. While the pilot runs, only the topics in `PILOT_TOPICS` (default `qa,lr`) are
   open to participants: the dashboard lists only those, and the quiz and
   video pages and this endpoint refuse the rest (403 here). Admin accounts
   see every topic; setting `PILOT_TOPICS` empty opens all of them.
2. The server decides whether this is the First check (first on the topic),
   the Final check (requested with `?check=1`, allowed once after three
   practice quizzes) or practice.
3. A quiz already open on the topic is handed back instead of a new one: one
   the learner started, at the question it reached with the time left on it
   (`ActiveQuizStore.find_open`); else an open First check or Final check; else a
   practice quiz issued but not started. Pressing Start (`POST
   /api/quiz-start`) starts the clock, and each answer is kept as it is given
   (`POST /api/quiz-progress`), so leaving the page neither pauses the timer
   nor lets the learner draw a different quiz. A question whose time ran out
   while the learner was away is recorded as unanswered. Kept answers are the
   ones graded, and the attempt records how often the page was left
   (`quiz_meta.resumes`).
4. The First check and Final check are the same for both groups and are held
   unchanged until submitted. For Quantitative Aptitude they are two matched
   hand-written forms (`backend/quiz/probe_sets.py`), easy to hard, no hints;
   the form given first alternates between participants. Other topics
   generate them with fixed inputs (`app.PROBE_INPUTS`).
5. Practice quizzes use medium difficulty for the control group and the
   difficulty rule for the experimental group; the bandit's own choice is
   recorded for both.
6. The generator builds the prompt (with transcript passages when available),
   filters repeats, and returns a redacted copy and a token.

### C. Submitting and reviewing (`POST /api/quiz-submit`)
1. The token is checked, answers are graded by exact match, and the mastery
   estimate is updated; the bandit learns one success or failure per answer.
   A participant's First check on a topic gives them a group on that
   topic, balanced on its score and form among people in the same topic and
   round (`UserRepository.assign_group_once`). Someone who takes both topics
   may be adaptive in one and fixed in the other.
2. The response carries the score, the estimate before and after, the
   deterministic feedback and whether the Final check is now open. Nothing in
   it differs by group, whether the page displays it or not.
3. `/quiz-review/<attempt_id>` and `/export-cheat-sheet/<attempt_id>` show the
   full review and a printable revision sheet. The results and review pages
   say where marks were lost, placing each missed question in a lesson by
   its wording (`backend/quiz/revision.py`), then show every answer: yours,
   the correct one and the worked solution. They repeat nothing from the
   lesson notes (`utils/lesson_notes.py`). The sheet is built from the same grouping: for
   each lesson, why the answers went wrong, then only the note sections that
   teach the kinds of question missed. A First check's correct answers and
   solutions are held back until the Final check on that topic is done.

---

## 4. Verification

**920+ unit and integration tests** in `pytest`, covering 90% of the
application's lines and branches. GitHub Actions runs them on every push and
pull request (`.github/workflows/ci.yml`), with a throwaway Postgres for the
database tests, and fails the run below 90% coverage. The same run opens a quiz
on each topic with cheatlint, a tool that fails it if a right answer reaches the
browser before the learner has answered. The tests cover:
- **Models:** knowledge-tracing updates and parameter fitting, and Beta
  posterior behaviour in the bandit.
- **Concurrency:** concurrent writes against every persisted store, asserting
  that no record is lost and no file is left unparseable, which earlier
  implementations failed.
- **Resilience:** generation, grading and insights with no provider, with one
  unreachable, and under rate limiting.
- **Research safeguards:** consent required and recorded, stale consent
  versions refused, unconsented accounts left out of the report, identical
  feedback for both groups, probe quizzes held and issued once, groups
  balanced on the First check, and every answer in the written First check,
  Final check and hard practice quizzes recomputed from the question's numbers,
  and every Logical Reasoning key and figure checked the same way.
- **Routes:** every page and endpoint, authentication flows and report
  exports, end to end.

---

## 5. Research ethics and privacy

- **Consent** is required at sign-up and recorded per account with its
  version; see section 2.
- **Blinding:** no page, response or cookie carries anything that depends on
  a participant's group. Tests assert the feedback rule is shared, that the
  quiz result carries no difficulty or arm-specific text, and that the arm
  never enters the session cookie.
- **Privacy:** `/privacy` states what is recorded, what is sent to the AI
  provider (never a name, email or account), the other services used, the two
  cookies, retention (identifying data deleted within six months of the study
  ending, and no later than 30 June 2027) and how to request deletion.
  `scripts/delete_participant.py` removes a participant's account, attempts,
  progress, estimates, behaviour rows, open quizzes and feedback.
- **Feedback:** `/feedback` asks the tester guide's questions plus one for bugs
  and one for improvements, the same for both arms. Choices are fixed so they
  can be counted; text is capped at 2,000 characters and submissions are
  rate-limited per account. Entries are stored against the account
  (`data/feedback.json`) and readable only by admin accounts at
  `/admin/feedback`, which counts each choice by arm.
- **Ethics review:** the pilot is independent research without institutional
  review, which `/privacy` states.
- **Third-party content:** videos play through the official YouTube player in
  privacy-enhanced mode, loaded only when the learner presses play; nothing
  is downloaded or redistributed.
