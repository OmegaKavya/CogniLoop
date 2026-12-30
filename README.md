# CogniLoop: Personalizing Open-Domain Video Curricula

**Author**: Kavya Aggarwal

[![Python Version](https://img.shields.io/badge/python-3.12-blue.svg)](https://python.org)
[![CI](https://github.com/OmegaKavya/CogniLoop/actions/workflows/ci.yml/badge.svg)](https://github.com/OmegaKavya/CogniLoop/actions/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/tests-920%2B-emerald.svg)](#verification)
[![Coverage](https://img.shields.io/badge/coverage-90%25-emerald.svg)](#verification)
[![License](https://img.shields.io/badge/license-MIT-amber.svg)](LICENSE)
[![Evaluation](https://img.shields.io/badge/real--learner%20pilot-in%20progress-lightgrey.svg)](#evaluation-status)

CogniLoop is an adaptive learning system built around video lectures. It
estimates what a learner knows with Bayesian Knowledge Tracing, chooses the
difficulty of each practice quiz from the learner's own results with a
contextual bandit learning alongside, and generates questions with a language
model, grounded in the lecture transcript when one is available. It is running as a small research pilot that compares
adaptive difficulty with a fixed medium difficulty.

Live at [cogniloop-2svo.onrender.com](https://cogniloop-2svo.onrender.com).
A methods paper from the project, on how simulated evaluations of adaptive
difficulty can mistake harder questions for better teaching, is under review
at the Journal of Educational Data Mining.

---

## What it does

- **Knowledge tracing.** Bayesian Knowledge Tracing with guess and slip set by
  difficulty tier updates a mastery estimate for each topic after every quiz.
- **Choosing difficulty.** In the pilot, the learner's last result picks easy,
  medium or hard for the next practice quiz: 70% or more moves up a level,
  under 40% down one. A contextual bandit sees every answer, one success or
  failure per question by mastery band, and records the tier it would have
  served; with `DIFFICULTY_POLICY=bandit` it decides instead. By default it
  favours the tier with the best sampled success rate; `target` mode aims at a
  set rate (70% by default; see Configuration). A K-Means model of
  video-watching behaviour can add a learner type to that context; none is
  fitted in the deployed pilot, so every learner is "General Learner" there.
- **Writing questions.** Groq (`openai/gpt-oss-20b` by default) writes each
  quiz to a written definition of its level, with transcript passages
  retrieved through ChromaDB when a transcript is available. In the pilot no
  model writes questions: every Quantitative Aptitude and Logical Reasoning
  quiz comes from hand-written, checked pools (Quantitative Aptitude: easy
  207, medium 300, hard 200; Logical Reasoning: easy 456, medium 508, hard
  233, with 276 questions drawn as figures), each key recomputed by a test. Tested on 3 December 2026, this model's hard questions
  were right but not hard, and a larger model's were hard but mostly wrong; in
  the first round its easy questions broke the level's rules and repeated
  across quizzes, and its medium questions were answered correctly only 24% of
  the time. The generator still serves the other topics. A hand-written question bank
  covers every topic when the model is unavailable, and each attempt records
  which source it used.
- **Grading and feedback.** Answers are graded by exact matching on the
  server. The model writes per-question feedback, told the verdict rather
  than asked for it, except where a checked explanation was written by hand;
  the First check and Final check get none. After each quiz the model writes a
  short summary in the background from facts the server computes (score, the
  strongest kind of question, the kind that cost most marks, one step to
  practice); a check rejects any summary naming a question or kind not in
  those facts, and a plain version built from the facts is shown until then
  or instead. Links shown with feedback come only from a fixed list of checked
  pages; the model is never trusted with a URL.
- **Graceful degradation.** Generation, feedback and insights fall back from
  the hosted model to a local Ollama model (development only) to the
  hand-written bank, so a missing key or an unreachable provider degrades the
  experience rather than breaking it.
- **Security.** PBKDF2-HMAC-SHA256 password hashing at 600,000 iterations with
  a per-account salt and constant-time comparison, login throttling, a CSRF
  token on every state-changing request made while signed in, `SameSite=Lax` and `Secure` session
  cookies, and a Content Security Policy.

---

## The research pilot

The pilot asks whether difficulty that adapts to a learner helps them learn.

- **Two groups.** Each participant is given a group after their starting
  quiz: `control` (fixed medium difficulty) or `experimental` (difficulty that
  follows their last result). They join whichever group has fewer people who
  scored on the same side of 50% on the First check, so the groups are
  balanced on ability as well as size.
- **What is measured.** The first quiz on a topic (the First check) and the
  Final check the learner starts after three practice quizzes are two
  matched hand-written forms per topic (Quantitative Aptitude and Logical
  Reasoning), running from easy to
  hard, with no hints. Each participant gets one form first and the other
  last, each form comes first equally often, and the First check's answers
  are shown only after the Final check. Learning is the normalised change
  between them; practice scores are not used, because their difficulty
  differs by group. The report also gives each group's score on each level of
  question, easy, medium and hard, on both quizzes, so whether practicing at
  a higher level helped on the hard questions reads straight off it. The admin-only report is at
  `/api/research-analytics`.
- **Blinding.** Nothing a participant can see differs by group, including in
  the browser's developer tools: no response carries a difficulty level or
  arm-specific text, the arm is never put in the session cookie, and both
  groups get the same feedback rule.
- **Consent.** Sign-up requires ticking a consent statement (adults only).
  The server refuses anything but an explicit agreement to the statement
  version currently shown, and stores the time and version on the account.
  Accounts without consent are left out of the report.
- **Privacy.** `/privacy` lists what is recorded, what is sent to the AI
  provider, the other services used, cookies, retention and deletion.
  `scripts/delete_participant.py` removes a participant on request. The study
  is independent research and has not been reviewed by an institutional
  ethics board, which `/privacy` states.
- **Taking part.** [TESTER_GUIDE.md](TESTER_GUIDE.md) is what participants
  are given: five quizzes on one topic, in one sitting of up to about an hour
  (Track A) or two sessions (Track B), the second at least 48 hours after the
  First check, which the server enforces. Version 1 was a formative round of
  five participants; its records carry no version tag and are never pooled
  with version 2. A version 1 participant who logs in again is asked to agree
  to the current consent statement and starts version 2 empty: their version 1
  data moves to an archive kept with that version's findings
  (`backend/version_archive.py`) and still counts in the version 1 report,
  and the account is marked as used before.

---

## System Architecture & Curriculum Structure

For the system design, models, module boundaries and request pipelines, see
[ARCHITECTURE.md](ARCHITECTURE.md).

The analysis of the estimator confound is written up as a manuscript. Its source is deliberately not tracked here, because similarity checkers crawl public repositories and the manuscript would match itself at submission. The code it refers to is public, which is what the reproducibility statement means.

### Curriculum
CogniLoop structures its subjects into modular learning paths: **28 lessons**
across six topics, totalling 18.5 hours of lecture video:

1. **Operating Systems (OS)**, 4 lessons: Process & Thread Lifecycle / Virtual Memory & Page Replacement / Process Synchronisation & Semaphores / Disk Scheduling Algorithms
2. **Data Structures (DS)**, 8 lessons: Complexity Analysis & Linear Structures / Stacks & Queues / Binary Search Trees & Traversals / Hashing & Hash Tables / Heaps & Priority Queues / Graphs: Representation & Traversal / Union-Find & Minimum Spanning Trees / Shortest Paths: Dijkstra's Algorithm
3. **Database Management Systems (DBMS)**, 4 lessons: Relational Model, Keys & SQL Fundamentals / Normalisation & Database Design / Transactions, Concurrency & Recovery / Indexing with B-Trees and B+ Trees
4. **Computer Networks (CN)**, 4 lessons: Network Architecture & Addressing / Transport Layer: TCP and UDP / Application Layer Protocols / Network Security & Cryptography
5. **Quantitative Aptitude (QA)**, 4 lessons: Percentages / Ratio and Proportion / Speed, Distance and Time / Time and Work
6. **Logical Reasoning (LR)**, 4 lessons: Series and analogies / Coding and decoding / Blood relations and directions / Seating and ranking arrangements

Quantitative Aptitude and Logical Reasoning require no computer science
background. They were added so that the system could be evaluated by people
outside the discipline, and their content is shaped by their question timers
(90 seconds for Quantitative Aptitude, 60 for Logical Reasoning, 30 for the
other topics), which rule out the multi-minute problems these subjects usually
imply. 276 of the 1,197 Logical Reasoning questions come with a figure
(number grids, letter wheels, family trees, seating rows, shape analogies),
drawn by the server in the page's own colours.

Every lesson includes:
- A lecture video, embedded with YouTube's privacy-enhanced player, which loads
  only when the learner presses play.
- Three checkpoint questions, shown at set points in the video.
- An exam tip (GATE for the computer science topics, recruitment aptitude
  tests for aptitude and reasoning).
- Study notes. For Quantitative Aptitude and Logical Reasoning each lesson's notes explain its
  ideas with step-by-step methods and worked examples, then list common
  mistakes and "check yourself" questions. The other topics' notes are built
  from the lesson's checkpoints and the topic's revision sheet.

---

## The interface

- **Dashboard:** the learner's next step, their position in the study track
  (First check, Practice 1 to 3, Final check), how their mastery
  estimate has moved, their topics and recent quizzes.
- **Results:** the score, the estimate before and after the quiz (the first
  quiz shows a starting estimate only, since the model's prior is not a
  measurement), where marks were lost, and one step to practice.
- **Review:** a short summary, then one question at a time, missed ones first,
  with a retry before the solution (stored, never scored) and a button to
  report the question. Missed questions come back in later practice quizzes.
- **Progress:** the estimate after each quiz, per-topic averages, and every
  quiz with a link to its review.
- **Lessons:** the video, the checkpoints and the study notes.
- **Landing page:** a self-playing 3D sequence built with three.js. Rebuild
  its bundle with `sh scripts/build_landing3d.sh` after editing
  `frontend/src/landing3d.js`; it pins its tool versions and installs them in
  a temporary folder, not the project.
- Icons are [Lucide](https://lucide.dev) (ISC licence), served from one sprite,
  `static/icons/lucide.svg`. Light and dark themes follow the system setting
  and can be switched per browser.

---

## Verification

**920+ automated tests** in pytest cover BKT transitions and parameter
fitting, bandit selection, concurrency safety of all persisted state,
credential handling and abuse limits, consent and blinding, LLM provider
routing, the links shown with feedback, and full-stack route flows. They
cover **90% of the application's lines and branches** (app.py, backend/ and
utils/). Every push and pull request runs the whole suite in GitHub Actions
(`.github/workflows/ci.yml`), including the Postgres tests against a
throwaway database, and the run fails if coverage drops below 90%. It then
starts the app and opens a quiz on each topic with
[cheatlint](https://github.com/OmegaKavya/cheatlint), and fails if a right
answer reaches the browser before the learner has answered.

To measure it locally: `pip install coverage pytest-cov`, then
`pytest --cov=app --cov=backend --cov=utils --cov-branch`.

---

## Configuration

All model parameters and storage paths are read from `backend/config.py` and can
be overridden by environment variable; nothing needs editing in code to retune a
deployment. The values that matter most:

| Variable | Default | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | unset | Hosted model for generation, grading and insights. Without it the system falls back to the static pool and exact-match grading. |
| `OLLAMA_ENABLED` | `true` | Set `false` wherever no local Ollama runs, otherwise every request pays a connection timeout. |
| `DIFFICULTY_POLICY` | `rule` | Who picks the experimental group's practice level: `rule` (the learner's last score against `RULE_MOVE_UP_AT`, 70, and `RULE_MOVE_DOWN_BELOW`, 40) or `bandit`. |
| `BANDIT_STRATEGY` | `thompson` | `target` selects the tier nearest `BANDIT_TARGET_RATE` (0.70) instead of maximising reward. Opt-in: it needs a target calibrated from real learners. |
| `QUIZ_MAX_TOKENS` | `12000` | Output budget for writing a quiz. The model's reasoning counts against it; 2,500 ran out before any question was written. |
| `BKT_USE_FITTED_PARAMS` | `true` | Loads per-skill parameters fitted by `scripts/train_models.py`; falls back to defaults when absent or unidentifiable. |
| `SESSION_COOKIE_SECURE` | on in production | Follows `FLASK_ENV`; must stay off for local HTTP development. |
| `ADMIN_EMAILS` | unset | Comma-separated emails allowed to read `/api/research-analytics`. Empty denies everyone. |
| `RESEARCH_CONTACT_EMAIL` | the author's | The address participants are told to write to on the sign-up page and `/privacy`. |
| `LLM_FALLBACK_URL`, `LLM_FALLBACK_NAME` | unset | An optional second model provider, tried when the first fails or is rate limited. A different company's name is added to the consent text and changes the consent version, so earlier sign-up pages are refused; a second Groq model, on Groq's own server, changes neither (decided by the address, not the name). |
| `PILOT_TOPICS` | `qa,lr` | Topics open to participants; admin accounts see every topic. Empty opens them all. |
| `LOG_LEVEL` | `INFO` | Level of the `cogniloop` logger, which writes to stdout. Log lines carry user ids, never emails, names, addresses or answers. |
| `DATABASE_URL` | unset | Postgres connection string. Set, documents are stored in Postgres; unset, they are JSON files under `data/`. Required in any deployment with an ephemeral filesystem, which is every free tier. Use the pooled endpoint. |

## Maintenance

Every script in `scripts/` resolves `backend` as a top-level package, so run
them from the repository root with it on the path:

```bash
PYTHONPATH=. python3 scripts/<name>.py
```

Without it they stop at `ModuleNotFoundError: No module named 'backend'`.

- `python3 scripts/check_video_links.py` verifies every curriculum video still
  resolves and is long enough to be a lecture rather than a trailer. It exits
  non-zero on failure, so it can be scheduled. Third-party videos disappear
  without warning and the player simply shows "unavailable".
- `python3 scripts/delete_participant.py --email someone@example.com --dry-run`
  shows what would be removed for one participant; `--confirm` removes it.
  Run with `DATABASE_URL` set to reach the live database.
- `python3 scripts/update_project_stats.py` runs the suite and records the
  figure the landing and About pages show: the total collected, less ten,
  rounded down to a ten. The total includes the Postgres tests, which skip
  without a test database and run in CI; the script refuses a run with any
  failure.
- `python3 scripts/train_models.py` fits BKT parameters from recorded responses.
  Fits that rest on a constraint boundary are rejected rather than deployed.
- `PYTHONPATH=. python3 scripts/migrate_json_to_postgres.py` copies the JSON
  documents in `data/` into Postgres. Run once per environment. It refuses to
  overwrite a document that already exists unless given `--overwrite`, so a
  second run cannot replace live data with a local copy, and `--dry-run`
  reports what it would do. The files are left in place as a point-in-time
  backup.

### Database maintenance

- **Schema.** One table, `documents(key TEXT PRIMARY KEY, data JSONB,
  updated_at TIMESTAMPTZ)`, created on first use. There is no migration tool
  and none is needed while the schema is one table; a second table would be
  the point to add one.
- **Backups.** Neon keeps point-in-time restore on its free tier, which covers
  accidental deletion. For an independent copy, read every document out with
  `PgStore` and write it to disk; the JSON files from the original migration
  are such a copy.
- **Connections.** The pool is `max_size=4` with `min_size=0`, so an idle
  instance holds none and a free Postgres is never exhausted. Prepared
  statements are disabled because a transaction-mode pooler reassigns backend
  connections between executions.
- **Growth.** `quiz_attempts` is the document that grows without bound. JSONB
  stores it compressed, 221 kB of files became 34 kB in the database, but the
  whole document is still read and rewritten on each append. Splitting
  attempts into rows is the next change if it becomes slow.
- **Tests.** `tests/test_storage_postgres.py` exercises the real database and
  skips without `DATABASE_URL`, so the default suite needs nothing installed:
  `DATABASE_URL=... PYTHONPATH=. pytest tests/test_storage_postgres.py`. It
  writes under a `tests/_pg_*` key prefix and deletes it afterwards, so it is
  safe to point at the production database.

## Quick Start & Installation

### Prerequisites
- Python 3.10+ (Python 3.12 recommended)
- Optional: Local Ollama runtime with `llama3.2` for offline development. Not viable in a small production container: the model file alone is several times the memory of a free-tier instance, so set `OLLAMA_ENABLED=false` there.
- Optional: a free Groq API key (`GROQ_API_KEY`); a quiz then takes about 2 seconds to generate

### Installation Step-by-Step
```bash
# 1. Clone the repository and navigate into the workspace
git clone <repository-url>
cd UpdatedEnancedNPTEL-main

# 2. Create and activate a Python virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install required dependencies
pip install -r requirements.txt

# 4. Configure environment variables (optional for Groq)
cp .env.template .env
# Edit .env to add your GROQ_API_KEY if available

# 5. Run the full automated verification suite
python3 -m pytest tests/

# 6. Launch the application server
python3 app.py
```

Open your web browser and navigate to `http://127.0.0.1:5001` to access the platform.

---

## Evaluation status

CogniLoop has **not yet** been evaluated with real learners, and makes no
claim of measured learning gains. The pilot described above, which began
recruiting in December 2026, is that evaluation.

An earlier version of this project reported a statistically significant gain
from a simulation of 60 learner profiles. That result was withdrawn after the
evaluation was found to be confounded: it read the Bayesian Knowledge Tracing
posterior back as the learning outcome while assigning the two arms different
learn rates, so the reported gain restated an assumption rather than measuring
anything. The scripts that produced it (`generate_report.py`,
`scripts/full_verified_analysis.py`,
`scripts/verify_and_export_figure_data.py`) are retained for provenance and
carry a notice at the top; their output should not be cited.

The corrected harness is `scripts/latent_learning_simulation.py`. It keeps
latent mastery separate from the estimator's belief, scores on a
difficulty-neutral probe, and is verified to reproduce the deployed knowledge
tracing implementation exactly. Analysis of the original failure mode is in the manuscript, which is not
tracked in this repository.

What the simulation does support, and what it does not:

| Claim | Status |
| --- | --- |
| The system runs end to end and persists state safely under concurrency | Covered by the test suite |
| Routing configuration changes measurably affect simulated outcomes | Supported, simulation only |
| CogniLoop improves learning for real students | **Not yet evaluated** (pilot in progress) |

---

## Third-party content and licence

- **Videos** are embedded with the official YouTube IFrame Player in
  privacy-enhanced mode (`youtube-nocookie.com`), loaded only when the learner
  presses play. Nothing is downloaded or
  redistributed, and each video plays from its creator's channel.
- **Transcripts**, where available, are fetched to ground question
  generation. They are not republished.
- **Licence:** MIT. See [LICENSE](LICENSE).
