# Testing CogniLoop

Thanks for doing this.

I know reading instructions for someone else's project is the boring part.
Please read this one through anyway: it takes about seven minutes, and almost
everything that can quietly ruin a session (rushing, skipping the
final check quiz) is covered below. Your time is what makes the
study work, and I'm grateful for it.

CogniLoop is an adaptive learning system I built. It changes the difficulty of
your next quiz based on how you answered the last one. It has only ever been
tested on simulated learners. I need real ones.

**Getting answers wrong is useful.** Possibly more useful than getting them
right.

## Why I'm asking you

You're doing two jobs for me, and they matter equally:

1. **Giving me data.** Your answers and timings are what the study runs on.
   Simulated learners can only tell me what I already assumed.
2. **Telling me what's bad.** I built this, so I'm the worst person to judge
   it. I need you to find what doesn't work: a wrong answer key, a badly
   worded question, an "easy" question that's trivial or a "hard" one that
   isn't, advice that says nothing, a screen that confuses you, anything that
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

**One thing you should know:** to generate questions and write your feedback,
the system sends quiz content to an external AI provider (Groq): the
questions and their answers, which options you picked and how long you took,
your score, and the system's estimate of your level. **Your name, email and
account are never sent.** If you'd rather that didn't happen, don't take part,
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

| | **Track A: one sitting** | **Track B: contributor** |
|---|---|---|
| Time | About 20 to 30 minutes, once | About 15 minutes × 3, over ~2 weeks |
| What it gives me | Response-time data, bug reports, question quality | All of that **plus** whether people actually learn |
| Pick this if | You can spare one block | You're willing to come back twice |

**Track B is worth far more to me**, because improvement can only be measured
across sessions. But Track A is genuinely useful, so don't pick B unless you'll
actually return.

---

## Setup (both tracks)

**1. Open the link now:** https://cogniloop-2svo.onrender.com

First load can take a minute, because the free server sleeps. Leave it open while you
read on.

**2. Sign up.** Any email, never contacted or shared. **Use a throwaway
password, not a real one.** The sign-up page shows the consent statement in
short and asks you to tick a box agreeing to it.

**3. Open Quantitative Aptitude.** It is the only topic open in this pilot,
so that everyone's results can be compared: percentages, ratios, speed and
distance, time and work. It needs no background, though the hardest
questions are genuinely hard.

---

## Track A: one sitting

Take the same quiz **4 times in a row**. Each practice run is 8 questions, with
60 seconds a question; the starting and final check quizzes are 10. Each quiz
opens with a **Start** button, and the timer starts when you press it. After
that, leaving or refreshing the page does not pause it: you come back to the
question you were on, with the time that is left. Press **Save and next** to lock in each answer; you cannot go back to an earlier question. With nothing picked, it asks you to press again before skipping. Your
first one is labelled **Starting quiz**: it runs from easy to hard and has no
hints, so don't worry about the hard ones.

Then press **Take the final check quiz** on the results page and do that one
too. **This last one is the one that counts most**: without it, your runs
can't be measured.

Glance at your results page between runs. That's it. Then answer the four
questions at the bottom of this page.

---

## Track B: contributor

**Session 1 (today):** take the quiz **3 times**. The first is labelled
**Starting quiz**: that's your starting point. The results page starts
offering **Take the final check quiz** from session 2. **Don't take it until
the end of session 3**: it can be taken only once.

**Then, before session 2:** spend 10 to 15 minutes on that topic's modules inside
the app (the videos and notes on the topic page). This matters: I'm testing
whether the system teaches, so please learn from *it*, not from elsewhere.

**Session 2 (2 to 4 days later):** take the quiz **3 times**, and again skip
the final check quiz.

**Session 3 (about a week after that):** take the quiz **3 times**, then press
**Take the final check quiz** on the results page and do that one too. It's
the one that counts most. Then answer the four questions below.

Same login, same topic, every time. If you miss the timing by a few days it's
fine. Just don't stop halfway, because a half-finished Track B tells me less
than a completed Track A.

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
**starting quiz** and **final check quiz** are the same two hand-written
quizzes for everyone, whatever group you're in. Comparing those two is what
tells me whether you learned, not just whether you were given easier questions.

→ *This is why one quiz is no use.*

**3. Whether the generated questions are any good.** Practice questions are
written by a model, fresh for each quiz, except the easy and hard ones, which
are hand-written and checked, like the starting and final check quizzes. A few may
come from a short hand-written set when the model is unavailable. Nobody
outside my own testing has judged them.

→ *This is why "question 4 was nonsense" is genuinely valuable.*

**Track B adds a fourth:** whether your scores move across sessions. That is
the only question that cannot be answered in a single sitting, and it's the
one I care most about.

**What I'm not measuring: you.** There's no pass mark. A session where you got
everything wrong is exactly as useful as one where you aced it.

---

## Tell me how it went, on the Feedback page

When you finish, open **Feedback** in the menu, or **Tell me how it went** on your
results page. It asks:

1. **Did the difficulty change** as you went, or feel flat?
2. **Were the questions sensible?** Say which ones were nonsense or wrong.
3. **Was the advice after each quiz useful, or generic filler?**
4. **Did anything break, look wrong or confuse you?** Especially small things.
5. **What would make it better to use?** Anything you wished it did.

*Track B, also:* whether it felt easier by session 3. Short answers are fine, and you
can send it more than once. It comes straight to me; nobody else sees it.

---

## Privacy

Recorded: your name and email (to sign in, never contacted), your quiz
answers, timings and scores, whether you opened hints, how you watch the topic
videos, and what the system estimates from those. The full list, who else
handles it, and how long it's kept are on the privacy page:
https://cogniloop-2svo.onrender.com/privacy.

Your quiz content passes through an external AI provider (Groq) to generate
questions and write feedback, **without your name or email attached**.
Grading is done on the server. No one but me sees your individual results.

Say the word, or email aggarwalkaavya23@gmail.com, and I delete your data,
apart from your small share in the anonymous group-level statistics.

## If something goes wrong

- **Won't load first time** → wait a minute, refresh. Server waking up.
- **Left a quiz by mistake** → go back to the dashboard and press **Continue
  your quiz**. Your answers are saved; the question you were on kept its timer.
- **"Quiz session expired"** → refresh, start the quiz again.
- **Anything else** → stop and tell me what you saw, on the Feedback page or
  directly. A bug you found beats a quiz you finished.

Thanks. This is the part I can't do alone.
