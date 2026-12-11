# Testing CogniLoop

Thanks for doing this.

I know reading instructions for someone else's project is the boring part.
Please read this one through anyway: it takes about seven minutes, and almost
everything that can quietly ruin a session (rushing, skipping the
Final check) is covered below. Your time is what makes the
study work, and I'm grateful for it.

CogniLoop is an adaptive learning system I built. It changes the difficulty of
your next quiz based on how you answered the last one. Five people tried the
first version, and this one is rebuilt from what they found. I need more real
learners.

**Getting answers wrong is useful.** Possibly more useful than getting them
right.

## Why I'm asking you

You're doing two jobs for me, and they matter equally:

1. **Giving me data.** Your answers and timings are what the study runs on.
   Simulated learners can only tell me what I already assumed.
2. **Telling me what's bad.** I built this, so I'm the worst person to judge
   it. I need you to find what doesn't work: a wrong answer key, a badly
   worded question, an "easy" question that's trivial or a "hard" one that
   isn't, a summary that says nothing, a screen that confuses you, anything that
   looks broken or cheap.

**Please don't be polite.** "This is fine" tells me nothing. "Question 6 had
two right answers" or "the progress chart makes no sense" is exactly what I'm
after. I'd much rather hear it from you now than from a stranger later. Not
every point will change the system, but every one gets read and checked
against your data.

---

## Before you start: one line of consent

The study is open to adults only (18 or over). By taking part you're agreeing
that your quiz answers, response times and scores can be used in my research,
including in an academic paper, **reported only as anonymous aggregates, never
individually and never by name**.

**One thing you should know:** the questions are written by hand, but an AI
model writes the short summary after each quiz and some worked solutions. For
that, the system sends quiz content to an external AI provider (Groq): the
questions and their answers, which options you picked, and what the system
works out from your quiz, such as how many you got right. **Your name, email
and account are never sent.** If you'd rather that didn't happen, don't take part,
and no hard feelings.

You can stop at any point, and ask me to delete your data, without giving a
reason. Tell me, or email aggarwalkaavya23@gmail.com: I have a script that
removes your account, attempts, progress and learning estimates, and confirms
nothing is left. The only thing it can't take back is your small share in
group-level statistics, computed across everyone, that hold no name, email or
id. The full privacy notice is at
https://cogniloop-2svo.onrender.com/privacy.

---

## Pick your track

| | **Track A: one sitting** | **Track B: two sessions** |
|---|---|---|
| Time | Up to about an hour of quizzes, once | Up to about 40 minutes, then up to about 30 minutes at least two days later |
| What it gives me | Response-time data, bug reports, question quality | All of that **plus** whether missed questions stick after a real gap |
| Pick this if | You can spare one block | You're willing to come back once |

**Track B is worth more to me**, because it is the only way to see whether the
questions you missed come back right after a gap. But Track A is genuinely
useful, so don't pick B unless you'll actually return.

You choose the track on the Start card of your first quiz, and the choice is
kept for that topic.

---

## Setup (both tracks)

**1. Open the link now:** https://cogniloop-2svo.onrender.com

First load can take a minute, because the free server sleeps. Leave it open while you
read on.

**2. Sign up.** Any email, never contacted or shared. **Use a throwaway
password, not a real one.** The sign-up page shows the consent statement in
short and asks you to tick a box agreeing to it. **If you took part in the
first round,** log in with your old account instead. You will be asked to read
the updated consent statement and agree to it. Your first-round answers stay
with that round's findings and are not carried into this one, so you start
from the beginning.

**3. Open Quantitative Aptitude or Logical Reasoning.** Pick one and keep to
it for all five quizzes, so your results can be compared. Quantitative
Aptitude covers percentages, ratios, speed and distance, and time and work.
Logical Reasoning covers series, coding, blood relations and directions, and
seating and ranking. Neither needs any background, though the hardest
questions are genuinely hard.

---

## How the quizzes work

There are five quizzes: a **First check**, three **practice quizzes** and a
**Final check**. The First check and the Final check are 10 questions each;
each practice quiz is 8. You get 90 seconds a question in Quantitative
Aptitude and 60 in Logical Reasoning.

- Each quiz opens with a **Start** button, and the timer starts when you press
  it. After that, leaving or refreshing the page does not pause it: you come
  back to the question you were on, with the time that is left.
- Press **Save and next** to lock in each answer; you cannot go back to an
  earlier question. With nothing picked, it asks you to press again before
  skipping.
- The **First check** runs from easy to hard and has no hints, so don't worry
  about the hard ones. The Final check has no hints either.
- In practice quizzes, a hint becomes available halfway through each question's time.
- Questions you missed come back in later practice quizzes.

After each quiz you get a results page with your score, where you lost marks
and one step to practice. **Open the review**: it starts with a short summary,
then shows one question at a time, the ones you missed first, and asks you to
try a missed question again before showing the solution. The retry is practice
and never changes your score.

---

## Track A: one sitting

Take the **First check**, then the three practice quizzes, pressing **Take
the next quiz** on each results page. After Practice 3 the
results page offers **Take the Final check**: do that one too. **This
last one is the one that counts most**: without it, your runs can't be
measured.

Glance at the review between quizzes. Then fill in the Feedback page (below).

---

## Track B: two sessions

**Session 1 (today):** the **First check** and Practice 1 and Practice 2.

**Then, before session 2:** spend 10 to 15 minutes on the topic's lessons
inside the app (the videos and notes on the topic page). This matters: I'm
testing whether the system teaches, so please learn from *it*, not from
elsewhere.

**Session 2 (2 to 4 days later):** Practice 3, then **Take the Final check**
on its results page. It's the one that counts most. Then fill in the
Feedback page.

Session 2 opens two days after your First check; before that, the site tells
you when it opens. Same login, same topic, both times. If you miss the timing
by a few days it's fine. Just don't stop halfway, because a half-finished
Track B tells me less than a completed Track A.

After the Final check you can keep practicing as much as you like, if you
want to: untimed, with a hint on every question, or timed. It isn't part of
the study.

---

## How to answer (both tracks)

**Answer exactly as you normally would.** Please do **not**:

- rush to finish quicker
- get things wrong on purpose to test it
- look anything up mid-quiz

If you don't know, guess and move on, or let the timer run out. Both are real
and both are useful. An answer you have picked is kept even if the time runs
out before you press Save and next.

---

## What I'm actually measuring

Three things. None of them is whether you did well.

**1. How long you take on each question.** The main one. The system tries to
tell apart: you guessed instantly, you worked at it and got it wrong, or you
knew it. The cutoffs between those are currently numbers I made up. Your
timings replace my guesses with real ones.

→ *This is why rushing ruins it.* A fast wrong answer is recorded as a guess.
Speed up to save me time, and you'll be logged as guessing on questions you
were genuinely thinking about.

**2. Whether difficulty adaptation does anything.** In one of two groups, each
quiz gets harder or easier depending on how you did on the last one; in the
other it stays at one level. You won't be told which group you're in. Your
**First check** and **Final check** are the same two hand-written
quizzes for everyone, whatever group you're in. Comparing those two is what
tells me whether you learned, not just whether you were given easier questions.

→ *This is why one quiz is no use.*

**3. Whether the questions are any good.** Every question is written and
checked by hand, its answer recomputed, but nobody outside my own testing has
judged them. If one looks wrong, press **Report this question** on the review
page: wrong answer key, unclear wording, too easy or too hard for its level.

→ *This is why "question 4 was nonsense" is genuinely valuable.*

**Track B adds a fourth:** whether the questions you missed in session 1 come
back right after the gap. That is the one thing a single sitting cannot show.

**What I'm not measuring: you.** There's no pass mark. A session where you got
everything wrong is exactly as useful as one where you aced it.

---

## Tell me how it went, on the Feedback page

When you finish, open **Feedback** in the menu, or **Tell me how it went** on your
results page. It asks five short questions, one per screen, each skippable:

1. **Did the difficulty change** as you went?
2. **Was your review after each quiz useful?**
3. **Would you come back to practice on your own?** And why, or why not.
4. **Did anything break, look wrong or confuse you?** Especially small things.
   You can attach a screenshot.
5. **What would you change?** Anything you wished it did.

Two smaller questions come up along the way: **Report this question** on each
question in the review, and **Did this summary make sense?** under the summary.
Short answers are fine, and you can send feedback more than once. It comes
straight to me; nobody else sees it.

---

## Privacy

Recorded: your name and email (to sign in, never contacted), your quiz
answers, timings and scores, whether you opened hints, your retries on the
review page, how you watch the topic videos, what the system estimates from
those, and any feedback, question reports or screenshots you send. The full list, who else
handles it, and how long it's kept are on the privacy page:
https://cogniloop-2svo.onrender.com/privacy.

Your quiz content passes through an external AI provider (Groq) to write the
summary and some worked solutions, **without your name or email attached**.
Grading is done on the server. No one but me sees your individual results.

Say the word, or email aggarwalkaavya23@gmail.com, and I delete your data,
apart from your small share in the anonymous group-level statistics.

## If something goes wrong

- **Won't load first time** → wait a minute, refresh. Server waking up.
- **Left a quiz by mistake** → go back to the dashboard and press **Continue
  your quiz**. Your answers are saved; the question you were on kept its timer.
- **"Quiz session expired"** → refresh, start the quiz again.
- **"Track B: your second session opens two days after your First check"**
  → that's expected. Come back after the time it shows.
- **Anything else** → stop and tell me what you saw, on the Feedback page or
  directly. A bug you found beats a quiz you finished.

Thanks. This is the part I can't do alone.
