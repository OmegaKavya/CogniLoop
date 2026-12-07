"""Hand-written hard practice questions for Quantitative Aptitude.

A hard practice quiz on this topic is drawn from here instead of being written
by the model. The model in use (openai/gpt-oss-20b) writes "hard" questions
that are correct but not hard, and the larger openai/gpt-oss-120b writes
hard-looking ones that are often wrong or unanswerable (contradictory givens,
wrong keys, more than one answer). Only hard questions reach the learners the
difficulty rule has moved up, so they are the ones that must be right. The
model still writes medium quizzes, whose keys are reliable; easy quizzes come
from a written pool too (backend/quiz/easy_pool.py).

A hundred questions, in 24 kinds of twist, all within the topic's areas:
percentages, ratios, speed and distance, and time and work, with interest,
mixtures and averages. None of them is a kind used in the starting and check
quizzes (backend/quiz/probe_sets.py), so hard practice cannot rehearse the
questions the study measures with. Every answer is
recomputed in tests/test_hard_pool.py, every hint names a method and never
the answer, and where an answer is a decimal another option is too.
"""

HARD_POOL = {
    "qa": [
        # Simple interest: linear yearly growth, rate differences, and two-period amounts.
        {"text": "At simple interest a sum doubles in 8 years. In how many years does it become "
                 "4 times itself?",
         "answer": "24 years", "options": ["24 years", "16 years", "32 years", "20 years"],
         "hint": "Simple interest adds the same amount every year. Count how many times the sum "
                 "itself has to be added.",
         "explanation": "Doubling adds the sum once in 8 years. Four times means adding it 3 "
                        "times: 24 years. 16 years doubles twice, which is compound interest."},
        {"text": "A sum put at simple interest for 4 years would have fetched Rs 360 more had it "
                 "been invested at a 3% higher annual rate. What is the sum?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 12,000", "Rs 1,200", "Rs 900"],
         "hint": "You do not need the starting rate: the extra interest comes solely from the extra "
                 "percentage over 4 years.",
         "explanation": "An extra 3% a year for 4 years adds 12% of the sum, so 12% = Rs 360 and "
                        "the sum is Rs 3,000. Rs 12,000 forgets the 4 years and divides by 3% "
                        "alone."},
        {"text": "At simple interest a sum amounts to Rs 1,120 in 4 years and Rs 1,200 in 5 "
                 "years. What is the principal?",
         "answer": "Rs 800", "options": ["Rs 800", "Rs 1,040", "Rs 880", "Rs 720"],
         "hint": "Use the jump from year 4 to year 5 to find one year's interest, then work back to "
                 "year 0.",
         "explanation": "One year adds 1,200 - 1,120 = Rs 80, so 4 years add Rs 320 and the "
                        "principal is 1,120 - 320 = Rs 800. Rs 1,040 subtracts only one year's "
                        "interest; Rs 880 subtracts 4 years from the 5-year amount."},

        # Mixing: find the mixture's real cost (or strength) before comparing.
        {"text": "Tea at Rs 120 and Rs 180 a kg is blended and sold at Rs 168 a kg for a 20% "
                 "profit. In what ratio were the cheaper and dearer teas blended?",
         "answer": "2:1", "options": ["2:1", "1:4", "1:2", "3:2"],
         "hint": "Find what the blend cost per kg before the profit, then compare it with each "
                 "price.",
         "explanation": "The blend cost 168 / 1.2 = 140 a kg. Cheaper : dearer = (180 - 140) : "
                        "(140 - 120) = 2:1. Taking 168 as the cost gives the wrong 1:4."},
        {"text": "Sugar at Rs 30 and Rs 45 a kg is mixed and sold at Rs 44 a kg for a 10% "
                 "profit. In what ratio were the cheaper and dearer sugars mixed?",
         "answer": "1:2", "options": ["1:2", "1:14", "2:1", "1:3"],
         "hint": "Find what the mixture cost per kg before the profit, then compare it with each "
                 "price.",
         "explanation": "The mixture cost 44 / 1.1 = 40 a kg. Cheaper : dearer = (45 - 40) : "
                        "(40 - 30) = 1:2. Taking 44 as the cost gives the wrong 1:14."},
        {"text": "Vessel P holds milk and water in the ratio 3:1, and vessel Q in the ratio 5:3. "
                 "In what ratio must P and Q be mixed to get milk and water in the ratio 2:1?",
         "answer": "1:2", "options": ["1:2", "2:1", "1:1", "3:2"],
         "hint": "Write the fraction of milk in each vessel and in the mixture you want.",
         "explanation": "Milk is 3/4 of P, 5/8 of Q and 2/3 of the mixture. P : Q = (2/3 - 5/8) "
                        ": (3/4 - 2/3) = 1/24 : 2/24 = 1:2. Swapping the differences gives 2:1."},

        # Boats: stream is half the difference, and speed ratios match time ratios inversely.
        {"text": "A boat goes 30 km downstream and comes back upstream in 8 hours in all. It "
                 "covers 5 km downstream in the time it covers 3 km upstream. What is the speed "
                 "of the stream?",
         "answer": "2 km/h", "options": ["2 km/h", "4 km/h", "1 km/h", "3 km/h"],
         "hint": "Write the two speeds as 5k and 3k, then use the total time.",
         "explanation": "30/5k + 30/3k = 16/k = 8, so k = 2: 10 km/h downstream and 6 km/h "
                        "upstream. The stream is half the difference, 2 km/h; 4 km/h forgets to "
                        "halve."},
        {"text": "A boat takes twice as long to row upstream as to row downstream over the same "
                 "distance. If the stream flows at 3 km/h, what is the boat's speed in still "
                 "water?",
         "answer": "9 km/h", "options": ["9 km/h", "6 km/h", "12 km/h", "3 km/h"],
         "hint": "Turn the time ratio into a ratio of downstream speed to upstream speed.",
         "explanation": "(b + 3) / (b - 3) = 2 gives b + 3 = 2b - 6, so b = 9 km/h. 6 km/h "
                        "doubles the stream speed directly, and 12 km/h is the downstream speed."},
        {"text": "A man rows 24 km upstream in 6 hours and the same distance downstream in 4 "
                 "hours. How long would he take to row 15 km in still water?",
         "answer": "3 hours", "options": ["3 hours", "2.5 hours", "3.75 hours", "3.5 hours"],
         "hint": "Find his upstream and downstream speeds first.",
         "explanation": "4 km/h upstream and 6 km/h downstream make 5 km/h in still water, so "
                        "15 km takes 3 hours. 3.75 hours uses the upstream speed, 2.5 the "
                        "downstream one."},

        # Pipes: the rate changes partway, or the tank does not start empty.
        {"text": "Pipes A and B fill a tank in 10 and 15 hours. Both are opened together, but a "
                 "leak empties a thirtieth of the tank every hour until it is found and fixed "
                 "after 4 hours. How long does the tank take to fill in all?",
         "answer": "6.8 hours", "options": ["6.8 hours", "6 hours", "7.5 hours", "6.4 hours"],
         "hint": "Work out how much is filled in the first 4 hours with the leak, then what is "
                 "left without it.",
         "explanation": "With the leak the tank fills at 1/10 + 1/15 - 1/30 = 2/15 an hour, so "
                        "8/15 in 4 hours. The other 7/15 at 1/6 an hour takes 2.8 hours: 6.8 in "
                        "all. 6 hours ignores the leak; 7.5 keeps it open throughout."},
        {"text": "A tank has two inlets that fill it in 12 and 15 hours, and an outlet that "
                 "empties it in 10 hours. All three are opened when the tank is half full. How "
                 "long does it take to fill?",
         "answer": "10 hours", "options": ["10 hours", "20 hours", "5 hours", "15 hours"],
         "hint": "Find the net rate of the three together, then how much is left to fill.",
         "explanation": "Together they fill 1/12 + 1/15 - 1/10 = 1/20 of the tank an hour, and "
                        "half a tank takes 10 hours. 20 hours fills it from empty."},
        {"text": "Pipe A fills a tank in 20 minutes and pipe B in 30 minutes. Both are opened "
                 "together, but A is turned off before the tank is full and B finishes the job, "
                 "so the tank fills in 18 minutes in all. For how many minutes was A open?",
         "answer": "8 minutes", "options": ["8 minutes", "12 minutes", "10 minutes", "6 minutes"],
         "hint": "B runs the whole time. Work out what B fills, and what is left for A.",
         "explanation": "B fills 18/30 = 3/5 of the tank, so A filled 2/5, which takes it 2/5 x "
                        "20 = 8 minutes. 12 minutes times A's share at B's rate."},

        # Work: someone leaves early, or workers alternate day by day.
        {"text": "A and B can finish a job in 12 and 18 days. They start together, but A leaves "
                 "3 days before the job is done. How many days does the job take in all?",
         "answer": "9 days", "options": ["9 days", "7.2 days", "10.2 days", "8 days"],
         "hint": "Add back the work A missed in the last 3 days as if both had stayed the whole "
                 "time.",
         "explanation": "If A had stayed all T days, they would have completed 1 + 3/12 = 5/4 of "
                        "the job at 1/12 + 1/18 = 5/36 a day, so T = 9 days. 7.2 days omits A's "
                        "absence; 10.2 adds 3 days to 7.2."},
        {"text": "A and B can do a job in 6 and 12 days. They work together for 2 days, after "
                 "which B is replaced by C, who works twice as fast as B. How many days does "
                 "the job take in all?",
         "answer": "3.5 days", "options": ["3.5 days", "4 days", "4.5 days", "3 days"],
         "hint": "Find what is done before the change, then the new team's daily rate.",
         "explanation": "In 2 days A and B do 2 x (1/6 + 1/12) = 1/2. A and C then do 1/6 + 1/6 = "
                        "1/3 a day, so the other half takes 1.5 days: 3.5 in all. 4 days keeps B "
                        "on throughout, and 3 days has C from the start."},
        {"text": "A can do a job in 20 days and B in 30 days. A works alone for the first 5 "
                 "days, then B joins him. How many days does the whole job take?",
         "answer": "14 days", "options": ["14 days", "9 days", "12 days", "17 days"],
         "hint": "Find what A finishes alone first, then the rate of the two together.",
         "explanation": "A does 5/20 = 1/4 alone. The remaining 3/4 at 1/20 + 1/30 = 1/12 a day "
                        "takes 9 days, so 14 in all. 9 days leaves out A's first 5."},

        # Averages: group alligation, reversed joining count, and overlapping subsets.
        {"text": "In an exam, the boys average 72 and the girls average 80, while the class as a "
                 "whole averages 75. If there are 15 boys, how many girls took the exam?",
         "answer": "9", "options": ["9", "25", "12", "10"],
         "hint": "Compare how far each group's average sits from the class average.",
         "explanation": "Boys : girls = (80 - 75) : (75 - 72) = 5:3. Since 5 parts = 15 boys, "
                        "3 parts = 9 girls. Reversing the ratio gives the wrong 25."},
        {"text": "When a 74 kg player joins an 11-member squad, the average weight rises by 2 kg. "
                 "What was the original average weight?",
         "answer": "50 kg", "options": ["50 kg", "52 kg", "72 kg", "48 kg"],
         "hint": "The new player's extra weight lifts the average across the whole expanded squad.",
         "explanation": "All 12 members now average 2 kg more, so the newcomer gave away 12 x 2 "
                        "= 24 kg: the original average was 74 - 24 = 50 kg (new average 52 kg). "
                        "52 kg multiplies 2 kg by 11 instead of 12, and 72 kg subtracts 2 once."},
        {"text": "The average of 11 results is 50. The first 6 average 49 and the last 6 average "
                 "52. What is the sixth result?",
         "answer": "56", "options": ["56", "52", "51", "60"],
         "hint": "The sixth result is in both groups of six.",
         "explanation": "The first six total 294 and the last six 312, together 606, which "
                        "counts the sixth result twice against the overall total of 550. So it "
                        "is 606 - 550 = 56. 52 only echoes the second group's average."},

        # Compound interest: 2-year and 3-year difference over simple interest, and year-on-year growth.
        {"text": "On a certain sum, compound interest for 2 years at 10% a year is Rs 50 more "
                 "than simple interest. What is the sum?",
         "answer": "Rs 5,000", "options": ["Rs 5,000", "Rs 500", "Rs 2,500", "Rs 10,000"],
         "hint": "The extra in the second year is interest on the first year's interest.",
         "explanation": "The difference is interest on the first year's interest: P x 10% x 10% "
                        "= P/100 = 50, so P = Rs 5,000. Rs 500 divides by 10% only once."},
        {"text": "At 10% a year, compound interest on a sum over 3 years exceeds simple interest "
                 "by Rs 930. What is the sum?",
         "answer": "Rs 30,000", "options": ["Rs 30,000", "Rs 93,000", "Rs 31,000", "Rs 27,900"],
         "hint": "Compare 3 years of compounding at 10% with 30% simple interest.",
         "explanation": "Over 3 years at 10%, CI is 33.1% against 30% SI, a difference of 3.1% "
                        "of the sum: 930 / 0.031 = Rs 30,000. Rs 93,000 uses the 2-year 1% "
                        "difference, and Rs 31,000 uses 3%."},
        {"text": "A sum invested at compound interest amounts to Rs 4,840 in 2 years and Rs 5,324 "
                 "in 3 years. What is the annual rate of interest?",
         "answer": "10%", "options": ["10%", "9%", "11%", "8%"],
         "hint": "Look at how much the balance grew during the third year alone.",
         "explanation": "In year 3 the balance grows by 5,324 - 4,840 = 484 on 4,840: 10% a "
                        "year. 9% divides 484 by 5,324 instead."},

        # Ages: non-back-solvable sums and invariant differences.
        {"text": "Five years ago A was three times as old as B. Ten years from now A will be "
                 "twice as old as B. What is the sum of their ages now?",
         "answer": "70", "options": ["70", "50", "65", "60"],
         "hint": "Find both ages from the two conditions, then add them.",
         "explanation": "A - 5 = 3(B - 5) and A + 10 = 2(B + 10) give B = 20 and A = 50, so "
                        "their sum now is 70. 50 is A's age alone, and 60 shifts their sum 5 years "
                        "back."},
        {"text": "A father is 3 times as old as his son now. Four years ago he was 4 times as "
                 "old as his son. What will the sum of their ages be 5 years from now?",
         "answer": "58", "options": ["58", "48", "53", "62"],
         "hint": "Find their ages today first, then move both forward by 5 years.",
         "explanation": "3S - 4 = 4(S - 4) gives S = 12 and F = 36 today, so in 5 years the sum "
                        "is 17 + 41 = 58. 48 is the sum today, and 53 adds 5 only once."},
        {"text": "The ratio of A's age to B's is 3:5. Eight years ago it was 1:3. What is the "
                 "difference between their ages?",
         "answer": "8", "options": ["8", "12", "4", "16"],
         "hint": "Notice that the age gap between two people never changes over time.",
         "explanation": "Both 3:5 and 1:3 already differ by 2 parts, while each person aged by "
                        "3 - 1 = 2 parts over 8 years: 2 parts = 8 years. 12 is A's age and 4 is "
                        "one part."},

        # Price changes: the money saved buys the extra quantity.
        {"text": "A 20% drop in the price of sugar lets a buyer get 5 kg more for Rs 800. What "
                 "is the new price per kg?",
         "answer": "Rs 32", "options": ["Rs 32", "Rs 40", "Rs 30", "Rs 36"],
         "hint": "The money saved by the drop buys exactly the extra sugar.",
         "explanation": "The drop saves 20% of 800 = Rs 160, which buys the extra 5 kg: Rs 32 a "
                        "kg. Rs 40 is the old price."},
        {"text": "A 25% rise in the price of rice means a buyer gets 4 kg less for Rs 1,200. "
                 "What was the price per kg before the rise?",
         "answer": "Rs 60", "options": ["Rs 60", "Rs 75", "Rs 50", "Rs 48"],
         "hint": "Compare how much the same money buys at the old and the new price.",
         "explanation": "At the new price the money buys 1/1.25 = 80% as much, so the 4 kg lost "
                        "are 20% of the old amount, 20 kg. The old price was 1,200 / 20 = Rs 60; "
                        "Rs 75 is the new price."},
        {"text": "A 10% drop in the price of oil lets a buyer get 2 litres more for Rs 1,800. "
                 "What was the price per litre before the drop?",
         "answer": "Rs 100", "options": ["Rs 100", "Rs 90", "Rs 110", "Rs 95"],
         "hint": "The money saved by the drop buys exactly the extra oil.",
         "explanation": "The drop saves 10% of 1,800 = Rs 180, which buys 2 litres at the new "
                        "price: Rs 90 a litre. The old price was 90 / 0.9 = Rs 100; Rs 90 is the "
                        "new price."},

        # Partnerships: money is weighed by the months it was in.
        {"text": "A starts a business with Rs 30,000. B joins 4 months later with Rs 40,000. Out "
                 "of a year-end profit of Rs 17,000, what is B's share?",
         "answer": "Rs 8,000", "options": ["Rs 8,000", "Rs 9,000", "Rs 9,714", "Rs 7,500"],
         "hint": "Weigh each investment by the months it was in the business.",
         "explanation": "A had 30,000 in for 12 months and B 40,000 for 8, in the ratio 360 : "
                        "320 = 9:8, so B gets 8/17 of 17,000 = Rs 8,000. Rs 9,714 ignores the "
                        "months; Rs 9,000 is A's share."},
        {"text": "A and B invest Rs 20,000 and Rs 30,000. After 6 months A puts in Rs 10,000 "
                 "more. Out of a year-end profit of Rs 22,000, what is A's share?",
         "answer": "Rs 10,000", "options": ["Rs 10,000", "Rs 8,800", "Rs 12,000", "Rs 11,000"],
         "hint": "Weigh each amount by the months it was invested.",
         "explanation": "A had 20,000 in for 6 months and 30,000 for 6, against B's 30,000 for "
                        "12: 300 : 360 = 5:6, so A gets 5/11 of 22,000 = Rs 10,000. Rs 8,800 "
                        "ignores the extra money."},
        {"text": "A invests Rs 40,000 and B invests Rs 60,000 in a business. A takes 20% of a "
                 "Rs 15,000 profit for managing it, and the rest is split by capital. What is A's "
                 "total share?",
         "answer": "Rs 7,800", "options": ["Rs 7,800", "Rs 6,000", "Rs 9,000", "Rs 7,500"],
         "hint": "Set aside the management fee first, then split only what remains in the capital "
                 "ratio.",
         "explanation": "A gets 20% of 15,000 = Rs 3,000 for management, leaving Rs 12,000 split "
                        "2:3: A gets 4,800 more, Rs 7,800 in all. Rs 6,000 omits management; Rs "
                        "9,000 takes 2/5 of the whole 15,000 on top of the 3,000 fee."},
        # Work and wages: pay follows the share of the work each person did.
        {"text": "A and B can do a job in 12 and 15 days. With C's help they finish it in 5 days "
                 "and are paid Rs 4,500 in all. What is C's share?",
         "answer": "Rs 1,125", "options": ["Rs 1,125", "Rs 1,500", "Rs 900", "Rs 1,350"],
         "hint": "Work out what fraction of the job A and B did in those 5 days; C did the rest.",
         "explanation": "In 5 days A does 5/12 and B does 5/15 = 4/12, leaving 3/12 = 1/4 for C, "
                        "who earns 1/4 of 4,500 = Rs 1,125. Splitting equally gives the wrong "
                        "Rs 1,500."},
        {"text": "A finishes 1/3 of a job in 4 days and B finishes 1/4 of it in 6 days. Together "
                 "they finish the whole job and are paid Rs 3,600. What is A's share?",
         "answer": "Rs 2,400", "options": ["Rs 2,400", "Rs 1,200", "Rs 1,440", "Rs 1,800"],
         "hint": "Find how many days each would need for the whole job before comparing their "
                 "daily shares.",
         "explanation": "A takes 12 days and B takes 24 days, so daily work is 2:1 and A earns "
                        "2/3 of 3,600 = Rs 2,400. Rs 1,440 compares 4 and 6 days directly; Rs "
                        "1,200 is B's share."},
        {"text": "A camp of 150 soldiers has food for 40 days. After 10 days, 50 soldiers leave. "
                 "How many days in all does the food last from the start?",
         "answer": "55 days", "options": ["55 days", "45 days", "60 days", "50 days"],
         "hint": "Count the soldier-days of food remaining at day 10 before dividing among those "
                 "left.",
         "explanation": "At day 10, 150 x 30 = 4,500 soldier-days remain for 100 soldiers, lasting "
                        "45 more days, so 55 days in all. 45 days forgets the first 10 days, and "
                        "60 days redistributes all 40 days without subtracting what was eaten."},
        {"text": "A, B and C can do a job in 10, 12 and 15 days. They do it together and are paid "
                 "Rs 7,500. What is C's share?",
         "answer": "Rs 2,000", "options": ["Rs 2,000", "Rs 2,500", "Rs 3,000", "Rs 1,875"],
         "hint": "Pay follows work done, and work done follows each person's daily rate.",
         "explanation": "Daily rates of 1/10, 1/12 and 1/15 are in the ratio 6:5:4, so C earns "
                        "4/15 of 7,500 = Rs 2,000. Splitting equally gives the wrong Rs 2,500, "
                        "and Rs 3,000 is A's share."},
        {"text": "A is twice as efficient as B and finishes a job in 12 days less than B. Working "
                 "together, how long do they take?",
         "answer": "8 days", "options": ["8 days", "12 days", "6 days", "16 days"],
         "hint": "Turn the efficiency ratio into each person's own time difference of 12 days.",
         "explanation": "Since A is twice as fast, B takes twice A's time, so B - A = A = 12 days "
                        "and B = 24 days. Together: 1/12 + 1/24 = 1/8, 8 days. 6 days halves 12; "
                        "12 days is A's time alone."},

        # Men, women and boys: turn everyone into one kind of worker first.
        {"text": "2 men or 3 women can do a job in 12 days. How long will 4 men and 6 women take "
                 "together?",
         "answer": "3 days", "options": ["3 days", "6 days", "4 days", "2 days"],
         "hint": "Convert everyone into men first.",
         "explanation": "3 women do what 2 men do, so 6 women equal 4 men and the team is 8 men. If "
                        "2 men take 12 days, 8 men take 12 x 2 / 8 = 3 days. 6 days forgets the "
                        "men already in the team."},
        {"text": "4 men or 6 boys can finish a job in 20 days. How long will 6 men and 11 boys "
                 "take together?",
         "answer": "6 days", "options": ["6 days", "8 days", "10 days", "5 days"],
         "hint": "Express all workers as boy-equivalents using the first sentence.",
         "explanation": "4 men equal 6 boys, so 6 men equal 9 boys and the team is 20 boys. "
                        "Total work is 6 x 20 = 120 boy-days, taking 6 days. 8 days miscalculates "
                        "1 man as 1 boy."},
        {"text": "4 men and 6 women finish a job in 8 days, while 3 men and 7 women finish it in "
                 "10 days. How long would 10 women take?",
         "answer": "40 days", "options": ["40 days", "32 days", "50 days", "36 days"],
         "hint": "The two teams do the same job, so set their total work equal.",
         "explanation": "8(4m + 6w) = 10(3m + 7w) gives m = 11w. The job is 8 x 50 = 400 "
                        "woman-days, so 10 women take 40 days. 32 days uses 8(4+6) / ... without "
                        "solving m = 11w."},
        {"text": "6 men and 8 boys can do a job in 10 days, and 26 men and 48 boys can do it in 2 "
                 "days. How long will 15 men and 10 boys take?",
         "answer": "5 days", "options": ["5 days", "4 days", "6 days", "8 days"],
         "hint": "Equate total work in both teams to express 1 man in terms of boys.",
         "explanation": "10(6m + 8b) = 2(26m + 48b) gives m = 2b, so the job is 10 x 20 = 200 "
                        "boy-days. 15 men and 10 boys equal 40 boys, taking 5 days. 4 days "
                        "assumes 15m + 20b scaling."},
        {"text": "A man, a woman and a boy can do a job in 3, 4 and 12 days. How many boys must "
                 "help 1 man and 1 woman to finish it in 1 day?",
         "answer": "5", "options": ["5", "4", "6", "7"],
         "hint": "Work out what the man and the woman do in one day, and what is left.",
         "explanation": "In a day the man does 1/3 and the woman 1/4, together 7/12. The other "
                        "5/12 needs 5 boys at 1/12 each."},

        # Repeated replacement: each round keeps the same fraction of what is left.
        {"text": "A 40-litre can is full of milk. 4 litres are taken out and replaced with water, "
                 "and this is done once more. How much milk is left?",
         "answer": "32.4 litres",
         "options": ["32.4 litres", "32 litres", "33.6 litres", "31.6 litres"],
         "hint": "Each replacement keeps the same fraction of the milk that was there before it.",
         "explanation": "Each round keeps 36/40 = 0.9 of the milk: 40 x 0.9 x 0.9 = 32.4 litres. "
                        "Taking out 8 litres of milk in all gives the wrong 32, since the second 4 "
                        "litres are only part milk."},
        {"text": "A 50-litre vessel is full of juice. 5 litres are removed and replaced with water, "
                 "three times in all. How much juice is left?",
         "answer": "36.45 litres",
         "options": ["36.45 litres", "35 litres", "37.45 litres", "35.55 litres"],
         "hint": "Each replacement keeps the same fraction of the juice that was there before it.",
         "explanation": "Each round keeps 45/50 = 0.9 of the juice: 50 x 0.9 x 0.9 x 0.9 = 36.45 "
                        "litres. Removing 15 litres of juice in all gives the wrong 35."},
        {"text": "A tank holds 80 litres of pure acid. 20 litres are drawn off and replaced with "
                 "water, and this is done once more. What is the ratio of acid to water now?",
         "answer": "9:7", "options": ["9:7", "1:1", "3:1", "7:9"],
         "hint": "Each replacement keeps the same fraction of the acid that was there before it.",
         "explanation": "Each round keeps 3/4 of the acid: 80 x 3/4 x 3/4 = 45 litres, so water is "
                        "35 and the ratio is 9:7. Removing 40 litres of acid gives the wrong 1:1."},
        {"text": "From a 60-litre jar of wine, 6 litres are drawn and replaced with water, twice "
                 "in all. What percentage of the jar is now wine?",
         "answer": "81%", "options": ["81%", "80%", "79%", "90%"],
         "hint": "Each replacement keeps the same fraction of the wine that was there before it.",
         "explanation": "Each round keeps 0.9 of the wine, so 0.9 x 0.9 = 81% of the jar is wine. "
                        "Removing 12 litres of wine in all gives the wrong 80%."},
        {"text": "From a 25-litre container of milk, 5 litres are removed and replaced with water, "
                 "again and again. How many times in all must this be done before less than half "
                 "the container is milk?",
         "answer": "4", "options": ["4", "3", "2", "5"],
         "hint": "Each round keeps the same fraction of the milk; keep multiplying until it drops "
                 "below one half.",
         "explanation": "Each round keeps 20/25 = 0.8 of the milk: 0.8, 0.64, 0.512, then 0.4096 "
                        "after the fourth. Three rounds still leave 51.2% milk; counting 12.5 "
                        "litres off in 5-litre steps also wrongly gives 3."},

        # Income, spending and savings: savings are what is left of each.
        {"text": "The incomes of A and B are in the ratio 3:2 and their spending in the ratio 5:3. "
                 "If each saves Rs 2,000, what is A's income?",
         "answer": "Rs 12,000", "options": ["Rs 12,000", "Rs 8,000", "Rs 10,000", "Rs 6,000"],
         "hint": "Write the incomes as 3x and 2x and the spending as 5y and 3y, then use the "
                 "savings.",
         "explanation": "3x - 5y = 2,000 and 2x - 3y = 2,000 give y = 2,000 and x = 4,000, so A "
                        "earns 3 x 4,000 = Rs 12,000. Rs 8,000 is B's income and Rs 10,000 A's "
                        "spending."},
        {"text": "Two numbers are in the ratio 3:5. When 9 is subtracted from each, the ratio "
                 "becomes 12:23. What is the smaller number?",
         "answer": "33", "options": ["33", "55", "24", "27"],
         "hint": "Keep the gap between the two numbers equal across both ratios before matching "
                 "the shift of 9.",
         "explanation": "Scaling 3:5 by 11 gives 33:55 (gap 22), and scaling 12:23 by 2 gives "
                        "24:46 (gap 22). Each term dropped by 9 parts = 9, so the smaller number "
                        "is 33. 55 is the larger number, 24 is after subtracting 9, and 27 scales "
                        "3 by 9."},
        {"text": "A man's income rises by 20% and his spending by 10%, and his savings rise by 50%. "
                 "What percentage of his income did he save before?",
         "answer": "25%", "options": ["25%", "20%", "30%", "50%"],
         "hint": "Write the income as I and the spending as E, and set the new savings equal to "
                 "1.5 times the old.",
         "explanation": "1.2I - 1.1E = 1.5(I - E) gives 0.4E = 0.3I, so he spent 75% of his "
                        "income and saved 25%. 30% adds the 20% and 10% changes, and 50% echoes "
                        "the savings rise."},
        {"text": "A family spends 80% of its income. When its income rises by 25% and its spending "
                 "by 15%, by what percentage do its savings rise?",
         "answer": "65%", "options": ["65%", "10%", "40%", "25%"],
         "hint": "Take the income as 100 and work out the savings before and after.",
         "explanation": "On an income of 100 the family spends 80 and saves 20. Afterwards it "
                        "earns 125, spends 92 and saves 33, a rise of 13/20 = 65%. Subtracting "
                        "the percentages gives the wrong 10%."},
        {"text": "A and B earn in the ratio 4:3. A spends 75% of his income and B spends 80% of "
                 "his. If B saves Rs 3,000, how much does A save?",
         "answer": "Rs 5,000", "options": ["Rs 5,000", "Rs 4,000", "Rs 3,750", "Rs 4,500"],
         "hint": "Find B's income from his savings first.",
         "explanation": "B saves 20% of his income, so he earns 15,000 and A earns 20,000. A saves "
                        "25% of that: Rs 5,000. Scaling B's savings by 4/3 gives the wrong "
                        "Rs 4,000."},

        # Elections: margins are shares of the valid votes, and not every vote is valid.
        {"text": "In an election between two candidates, 10% of the votes cast were invalid. The "
                 "winner got 60% of the valid votes and won by 900 votes. How many votes were "
                 "cast?",
         "answer": "5,000", "options": ["5,000", "4,500", "5,500", "4,050"],
         "hint": "The winning margin is the difference between the two candidates' shares of the "
                 "valid votes.",
         "explanation": "The margin is 60% - 40% = 20% of the valid votes, so 4,500 votes were "
                        "valid, which is 90% of the 5,000 cast. 4,500 forgets the invalid votes."},
        {"text": "In an election between two candidates, 20% of the voters on the roll did not "
                 "vote and 10% of the votes cast were invalid. The winner got 55% of the valid "
                 "votes and won by 360 votes. How many voters were on the roll?",
         "answer": "5,000", "options": ["5,000", "4,000", "3,600", "4,500"],
         "hint": "Work back from the margin to the valid votes, then to the votes cast, then to "
                 "the roll.",
         "explanation": "The margin is 55% - 45% = 10% of the valid votes, so 3,600 were valid. "
                        "They are 90% of the 4,000 cast, which is 80% of the 5,000 on the roll. "
                        "4,000 stops at votes cast and 3,600 stops at valid votes."},
        {"text": "Three candidates got valid votes in the ratio 2:3:5, and the winner beat the "
                 "runner-up by 1,800 votes. 10% of the votes cast were invalid. How many votes "
                 "were cast?",
         "answer": "10,000", "options": ["10,000", "9,000", "18,000", "11,000"],
         "hint": "The margin is the winner's share minus the runner-up's, as a fraction of the "
                 "valid votes.",
         "explanation": "Of the valid votes the winner got 5/10 and the runner-up 3/10, so 2/10 of "
                        "them is 1,800: 9,000 valid votes, which are 90% of 10,000 cast. 9,000 "
                        "forgets the invalid votes."},
        {"text": "In an election between two candidates, the winner got 54% of all the votes "
                 "cast, 2% of the votes cast were invalid, and the winner won by 400 votes. How "
                 "many votes were cast?",
         "answer": "4,000", "options": ["4,000", "5,000", "3,920", "4,500"],
         "hint": "Work out the loser's share of all the votes cast before taking the difference.",
         "explanation": "The loser got 100 - 54 - 2 = 44% of the votes cast, so the margin is 10% "
                        "of them: 4,000 votes. Forgetting the invalid votes gives the loser 46% "
                        "and the wrong 5,000."},
        {"text": "60% of a town's voters are men. 70% of the men and 50% of the women voted. What "
                 "percentage of all the voters voted?",
         "answer": "62%", "options": ["62%", "60%", "58%", "65%"],
         "hint": "Weigh each group's turnout by its share of the voters.",
         "explanation": "0.6 x 70% + 0.4 x 50% = 42% + 20% = 62%. Averaging 70% and 50% gives the "
                        "wrong 60%."},

        # Races: leads in metres and seconds, transitive comparisons, and head starts.
        {"text": "In a 1 km race A beats B by 40 m, or by 8 seconds. How long does A take to run "
                 "the race?",
         "answer": "192 s", "options": ["192 s", "200 s", "208 s", "184 s"],
         "hint": "The 40 m and the 8 seconds describe the same gap, so together they give B's "
                 "speed.",
         "explanation": "B covers 40 m in 8 s, so 5 m/s, and needs 200 s for 1,000 m. A finishes 8 "
                        "s sooner: 192 s. 200 s is B's time."},
        {"text": "In a 100 m race A beats B by 20 m, and in the same race A beats C by 28 m. In "
                 "a 100 m race, by how many metres does B beat C?",
         "answer": "10 m", "options": ["10 m", "8 m", "12 m", "15 m"],
         "hint": "Find how far C runs in the time B runs 80 m, then scale B up to 100 m.",
         "explanation": "When B is at 80 m, C is at 72 m, so C covers 72/80 = 90% of B's distance: "
                        "over 100 m, B wins by 10 m. Subtracting 28 - 20 gives the wrong 8 m."},
        {"text": "A can run 1 km in 3 minutes 10 seconds and B in 3 minutes 20 seconds. By how "
                 "many metres does A beat B in a 1 km race?",
         "answer": "50 m", "options": ["50 m", "10 m", "47.5 m", "52.5 m"],
         "hint": "Work out how far B gets in the time A takes.",
         "explanation": "B runs at 1,000 / 200 = 5 m/s, so in A's 190 s B covers 950 m: A wins by "
                        "50 m. 10 m mistakes the 10-second gap for a distance."},
        {"text": "A runs 25% faster than B. How much of a start can A give B in a 1 km race so "
                 "that they finish together?",
         "answer": "200 m", "options": ["200 m", "250 m", "225 m", "180 m"],
         "hint": "In the time A runs the full race, B must run the race minus the start.",
         "explanation": "While A runs 1,000 m at 1.25 times B's speed, B runs 1,000 / 1.25 = 800 "
                        "m, so the start is 200 m. 250 m is 25% of 1,000 m, but A is 25% faster "
                        "than B, not B 25% slower than A."},
        {"text": "In a 200 m race A beats B by 20 m, and in a 200 m race B beats C by 25 m. By how "
                 "many metres does A beat C in a 200 m race?",
         "answer": "42.5 m", "options": ["42.5 m", "45 m", "40.5 m", "47.5 m"],
         "hint": "Use how far C runs while B runs 180 m.",
         "explanation": "When A finishes, B has run 180 m, and C runs 175/200 of B's distance: "
                        "157.5 m. A wins by 42.5 m. Adding the margins gives the wrong 45 m."},

        # Circular tracks: gaining a whole lap, and laps that must all be whole.
        {"text": "A and B run round a 600 m circular track at 5 m/s and 3 m/s, starting together "
                 "from the same point in the same direction. After how many seconds do they "
                 "first meet again?",
         "answer": "300 s", "options": ["300 s", "75 s", "120 s", "200 s"],
         "hint": "Going the same way, the faster runner has to gain a full lap on the slower.",
         "explanation": "A gains 5 - 3 = 2 m every second, so a full 600 m lap takes 300 s. 75 s "
                        "is when they would meet running in opposite directions."},
        {"text": "A and B run round a 400 m circular track at 6 m/s and 4 m/s in the same "
                 "direction, starting together. How many times does A overtake B in the first 11 "
                 "minutes?",
         "answer": "3", "options": ["3", "2", "15", "6"],
         "hint": "Each overtaking means A has gained one full lap on B.",
         "explanation": "A gains 2 m a second, a full lap every 200 s, so in 660 s he overtakes B "
                        "3 times (at 200, 400 and 600 s). 2 misses the third pass; 6 uses 400 m "
                        "at 6 m/s."},
        {"text": "A and B start together from the same point of a circular track and run the same "
                 "way, A completing a lap in 30 s and B in 50 s. After how many seconds are they "
                 "next together at the starting point?",
         "answer": "150 s", "options": ["150 s", "75 s", "80 s", "300 s"],
         "hint": "Both must have completed a whole number of laps at that moment.",
         "explanation": "They are at the start together when both lap counts are whole: the LCM of "
                        "30 and 50, 150 s. A first passes B at 75 s, but not at the start."},
        {"text": "Two runners start together from the same point and run in the same direction "
                 "round a circular track with speeds in the ratio 7:3. At how many distinct "
                 "points on the track do they meet?",
         "answer": "4", "options": ["4", "10", "3", "7"],
         "hint": "Work with the reduced speed ratio: how many extra laps does the faster runner "
                 "gain before returning to the start together?",
         "explanation": "Running in the same direction at coprime speeds 7:3, they meet at |7 - 3| "
                        "= 4 distinct points round the track. 10 points (7 + 3) applies to running "
                        "in opposite directions."},
        {"text": "On a circular track, A completes a lap in 6 minutes and B in 9 minutes, running "
                 "the same way from the same point. How many times does A pass B in 1 hour?",
         "answer": "3", "options": ["3", "4", "10", "2"],
         "hint": "Work out how many laps A gains on B each minute.",
         "explanation": "A gains 1/6 - 1/9 = 1/18 of a lap a minute, a whole lap every 18 minutes, "
                        "so in 60 minutes he passes B 3 times. 4 rounds up 60/18, and 10 counts "
                        "A's total laps."},

        # Escalators and walkways: the walker's and the stairs' speeds add or subtract.
        {"text": "Walking up a moving escalator takes 20 seconds, and standing still on it takes "
                 "30 seconds. How long would walking up take if it were switched off?",
         "answer": "60 s", "options": ["60 s", "10 s", "50 s", "25 s"],
         "hint": "Work with the fraction of the escalator covered each second.",
         "explanation": "Walking on the moving escalator covers 1/20 of it a second and the "
                        "escalator alone 1/30, so walking alone covers 1/60: 60 s. 10 s subtracts "
                        "the times instead of the rates."},
        {"text": "A moving walkway carries a standing person along it in 45 seconds. Walking on "
                 "it, the person takes 18 seconds. How long would walking the same length on the "
                 "ground take?",
         "answer": "30 s", "options": ["30 s", "27 s", "63 s", "36 s"],
         "hint": "Work with the fraction of the walkway covered each second.",
         "explanation": "Walking on the walkway covers 1/18 of it a second and the walkway alone "
                        "1/45, so walking alone covers 1/18 - 1/45 = 1/30: 30 s. 27 s subtracts the "
                        "times."},
        {"text": "At the same walking pace, walking down a moving escalator takes 15 seconds and "
                 "walking up the same escalator against its motion takes 60 seconds. How long "
                 "would standing on it take to ride down?",
         "answer": "40 s", "options": ["40 s", "45 s", "24 s", "30 s"],
         "hint": "Going down, the speeds add; going up, they subtract. Solve for the escalator's "
                 "own speed.",
         "explanation": "w + e = 1/15 and w - e = 1/60 give e = 1/40 of the escalator a second, so "
                        "standing takes 40 s. 24 s takes the harmonic mean of 15 and 60, and 45 s "
                        "subtracts 15 from 60."},
        {"text": "An escalator has 60 steps visible. Taking 1 step a second up the moving stairs, "
                 "a man reaches the top in 20 seconds. How long would he take standing still?",
         "answer": "30 s", "options": ["30 s", "60 s", "40 s", "20 s"],
         "hint": "Work out how many steps the escalator itself moved in those 20 seconds.",
         "explanation": "He climbs 20 of the 60 steps himself, so the escalator moves the other 40 "
                        "in 20 s, 2 steps a second. Standing, 60 steps take 30 s. 60 s ignores his "
                        "steps, and 40 s uses the steps carried directly."},
        {"text": "Taking 2 steps a second up a moving escalator, a man reaches the top in 10 "
                 "seconds; taking 3 steps a second, he takes 8 seconds. How many steps are visible "
                 "on the escalator?",
         "answer": "40", "options": ["40", "20", "24", "48"],
         "hint": "Equate the escalator's total visible steps expressed from both walks without "
                 "assuming its speed.",
         "explanation": "Both trips cover all visible steps: 20 + 10e = 24 + 8e gives e = 2 steps "
                        "a second, so there are 40 steps. 20 and 24 count only the steps he "
                        "climbed himself."},

        # Counting articles: profit is compared with the cost of what is sold.
        {"text": "A shopkeeper sells 20 pens for the price he paid for 25. What is his profit "
                 "percentage?",
         "answer": "25%", "options": ["25%", "20%", "5%", "15%"],
         "hint": "Compare what the pens he sells cost him with what he receives for them.",
         "explanation": "He receives the cost of 25 pens for 20 of them, a profit of 5 pens' cost "
                        "on 20: 25%. Dividing by 25 gives the wrong 20%."},
        {"text": "The cost price of 21 chairs equals the selling price of 18 chairs. What is the "
                 "profit percentage?",
         "answer": "16.67%", "options": ["16.67%", "14.29%", "15.00%", "18.75%"],
         "hint": "Compare the chairs' cost with what selling them brings in.",
         "explanation": "Selling 18 brings in the cost of 21, a profit of 3 chairs' cost on 18: "
                        "3/18 = 16.67%. Dividing by 21 gives the wrong 14.29%."},
        {"text": "By selling 33 metres of cloth, a trader gains the selling price of 11 metres. "
                 "What is his gain percentage?",
         "answer": "50%", "options": ["50%", "33.33%", "25%", "66.67%"],
         "hint": "Remember profit is measured against cost price: express the cost of 33 metres "
                 "as the selling price of a smaller length first.",
         "explanation": "The cost of 33 m equals the selling price of 33 - 11 = 22 m, so the gain "
                        "is 11 / 22 = 50%. Taking 11 / 33 gives the wrong 33.33%."},
        {"text": "A vendor loses 20% by selling 24 oranges for Rs 100. How many should he sell for "
                 "Rs 100 to gain 20%?",
         "answer": "16", "options": ["16", "20", "18", "12"],
         "hint": "The number sold for a fixed sum is inversely proportional to the price of each.",
         "explanation": "The price of an orange must go from 80% to 120% of its cost, 1.5 times as "
                        "much, so he sells 24 / 1.5 = 16 for Rs 100."},
        {"text": "A shopkeeper buys oranges at 6 for Rs 10 and sells them at 4 for Rs 10. What is "
                 "his profit percentage?",
         "answer": "50%", "options": ["50%", "33.33%", "20%", "66.67%"],
         "hint": "Work out the cost and the selling price of the same number of oranges.",
         "explanation": "12 oranges cost Rs 20 and sell for Rs 30, a 50% profit. Measuring the "
                        "gain against the selling price gives the wrong 33.33%, and 2/3 gives 66.67%."},

        # A sum split between two rates: the average rate decides the split.
        {"text": "Rs 10,000 is lent in two parts, one at 8% and the other at 10% simple interest a "
                 "year. The total interest after one year is Rs 920. How much was lent at 8%?",
         "answer": "Rs 4,000", "options": ["Rs 4,000", "Rs 6,000", "Rs 5,000", "Rs 4,600"],
         "hint": "Treat it like a mixture: find the average rate first.",
         "explanation": "The average rate is 920 / 10,000 = 9.2%, so the parts at 8% and 10% are in "
                        "the ratio (10 - 9.2) : (9.2 - 8) = 2:3. Rs 4,000 was lent at 8%; Rs 6,000 "
                        "is the part at 10%."},
        {"text": "A man invests Rs 12,000 at 5% and another sum at 8% simple interest a year. "
                 "After one year his total interest is 7% of all the money invested. What is the "
                 "second sum?",
         "answer": "Rs 24,000", "options": ["Rs 24,000", "Rs 6,000", "Rs 12,000", "Rs 18,000"],
         "hint": "Treat the overall 7% as a weighted average between 5% and 8%.",
         "explanation": "5% and 8% average to 7% in the ratio (8 - 7) : (7 - 5) = 1:2, so the "
                        "second sum is double Rs 12,000 = Rs 24,000. Reversing the ratio gives "
                        "Rs 6,000."},
        {"text": "Rs 11,000 is split into two parts so that the simple interest on the first at 5% "
                 "a year for 4 years equals the simple interest on the second at 8% a year for 3 "
                 "years. What is the first part?",
         "answer": "Rs 6,000", "options": ["Rs 6,000", "Rs 5,000", "Rs 6,600", "Rs 4,400"],
         "hint": "Write each interest as a percentage of its own part.",
         "explanation": "5% for 4 years is 20% and 8% for 3 years is 24%, so the parts are in the "
                        "ratio 24:20 = 6:5. The first is 6/11 of 11,000 = Rs 6,000, and Rs 5,000 "
                        "is the second part."},
        {"text": "Rs 12,000 is lent partly at 10% and partly at 15% simple interest. The interest "
                 "after one year is 12% of the whole sum. How much was lent at 15%?",
         "answer": "Rs 4,800", "options": ["Rs 4,800", "Rs 7,200", "Rs 6,000", "Rs 3,600"],
         "hint": "The average rate is given; compare it with each of the two rates.",
         "explanation": "10% and 15% average to 12% in the ratio (15 - 12) : (12 - 10) = 3:2, so "
                        "Rs 4,800 is at 15% and Rs 7,200 at 10%."},
        {"text": "A man invests Rs 20,000, part at 5% and the rest at 8% simple interest a year. "
                 "Had he swapped the two rates, he would have earned Rs 120 more in a year. How "
                 "much did he invest at 8%?",
         "answer": "Rs 8,000", "options": ["Rs 8,000", "Rs 12,000", "Rs 10,000", "Rs 4,000"],
         "hint": "Swapping the rates changes the interest by 3% of the difference between the two "
                 "parts.",
         "explanation": "Swapping gains 3% on the part at 5% and loses 3% on the part at 8%, a net "
                        "3% of their difference: 120 / 3% = 4,000. The parts are 12,000 and 8,000, "
                        "and since swapping helped, the larger part was at 5%: Rs 8,000 was at "
                        "8%."},

        # Coins and shares: count in groups, relative fractions, and markups.
        {"text": "A bag has 1-rupee, 2-rupee and 5-rupee coins in the ratio 5:3:2, worth Rs 210 in "
                 "all. How many 2-rupee coins are there?",
         "answer": "30", "options": ["30", "63", "21", "60"],
         "hint": "Work out the value of one group of 5, 3 and 2 coins.",
         "explanation": "One group of 5 + 3 + 2 coins is worth 5 + 6 + 10 = Rs 21, so there are 10 "
                        "groups and 30 two-rupee coins. Taking 3/10 of Rs 210 gives the wrong 63."},
        {"text": "A bag holds Rs 90 in 50-paise, 25-paise and 10-paise coins. There are twice as "
                 "many 25-paise coins as 50-paise coins, and five times as many 10-paise coins as "
                 "50-paise coins. How many 25-paise coins are there?",
         "answer": "120", "options": ["120", "60", "300", "180"],
         "hint": "Find the value of one group containing one 50-paise coin and its matching "
                 "counts.",
         "explanation": "Each group of (1 x 50p, 2 x 25p, 5 x 10p) is worth Rs 1.50, giving 60 "
                        "groups and 120 twenty-five-paise coins. 60 is the 50-paise count and 300 "
                        "the 10-paise count."},
        {"text": "The values of the 1-rupee, 2-rupee and 5-rupee coins in a box are in the ratio "
                 "1:2:5, and the box holds Rs 400. How many coins are there in all?",
         "answer": "150", "options": ["150", "160", "80", "200"],
         "hint": "Split the money by value first, then turn each value into a number of coins.",
         "explanation": "The values are 400 x 1/8 = 50, 100 and 250, which are 50 coins of each "
                        "kind: 150 in all. 80 adds the ratio directly, and 160 treats 1:2:5 as "
                        "coin counts."},
        {"text": "Rs 2,400 is divided among A, B and C so that A gets one-third of what B and C "
                 "get together, and B gets one-fourth of what A and C get together. How much does "
                 "C get?",
         "answer": "Rs 1,320", "options": ["Rs 1,320", "Rs 1,000", "Rs 1,080", "Rs 1,400"],
         "hint": "Turn 'a third of the other two' into A's fraction of the whole sum.",
         "explanation": "A gets 1/(1+3) = 1/4 of 2,400 = Rs 600, and B gets 1/(1+4) = 1/5 of "
                        "2,400 = Rs 480, leaving Rs 1,320 for C. Taking 1/3 and 1/4 of the whole "
                        "2,400 leaves Rs 1,000."},
        {"text": "After allowing a 20% discount on the marked price, a trader still earns a 20% "
                 "profit. By what percentage did he mark up his goods above cost?",
         "answer": "50%", "options": ["50%", "40%", "44%", "25%"],
         "hint": "Match the discounted marked price to the profit-marked selling price.",
         "explanation": "0.8M = 1.2C gives M/C = 1.5, a 50% markup. Adding 20% + 20% gives the "
                        "wrong 40%, and compounding 1.2 x 1.2 gives 44%."},

        # Time saved by going faster: speed changes and non-pluggable targets.
        {"text": "A car covers a fixed route. Going 10 km/h faster would save 1 hour, while going "
                 "10 km/h slower would take 1.5 hours longer. How long is the route?",
         "answer": "300 km", "options": ["300 km", "250 km", "240 km", "360 km"],
         "hint": "Use the symmetry of +/- 10 km/h around the usual speed to find that speed "
                 "first.",
         "explanation": "v(v+10)/10 x 1 = v(v-10)/10 x 1.5 gives v+10 = 1.5v - 15, so usual speed "
                        "is 50 km/h (6 hours), and the route is 300 km. 250 km multiplies 50 by 5 "
                        "hours, and 240 km swaps the time factors."},
        {"text": "A train covers 360 km at a uniform speed. Delayed by 1 hour at departure, it "
                 "runs 12 km/h faster to arrive on time. What is the ratio of its usual speed to "
                 "the increased speed?",
         "answer": "5:6", "options": ["5:6", "4:5", "6:7", "3:4"],
         "hint": "Find the two speeds from the 360 km times, then simplify their ratio.",
         "explanation": "360/v - 360/(v + 12) = 1 gives v(v + 12) = 4,320, so v = 60 km/h (6 h vs "
                        "5 h) and v + 12 = 72 km/h, in the ratio 5:6. Guessing 48:60 gives 4:5."},
        {"text": "Walking at 4 km/h a man reaches his office 10 minutes late, and at 5 km/h 5 "
                 "minutes early. How far is his office?",
         "answer": "5 km", "options": ["5 km", "4 km", "6 km", "10 km"],
         "hint": "The two journey times differ by 15 minutes.",
         "explanation": "d/4 - d/5 = 15/60 hours gives d/20 = 1/4, so d = 5 km; doubling the "
                        "15-minute gap gives 10 km."},
        {"text": "Increasing her speed by 25% saves a cyclist 12 minutes on her usual route. What "
                 "is her usual time?",
         "answer": "60 minutes", "options": ["60 minutes", "48 minutes", "50 minutes", "75 minutes"],
         "hint": "Compare the ratio of the new speed to the usual speed; for a fixed distance, "
                 "time moves in the inverse ratio.",
         "explanation": "Speed 5/4 means time 4/5 of usual, so the saving is 1/5 of t = 12 minutes "
                        "and t = 60. Taking 25% of the time as the saving gives the wrong 48."},
        {"text": "A plane delayed by 30 minutes flew 100 km/h faster than planned to arrive on "
                 "time after a 1,500 km flight. What was its planned speed?",
         "answer": "500 km/h", "options": ["500 km/h", "600 km/h", "400 km/h", "750 km/h"],
         "hint": "Write the two flight times and set their difference to half an hour.",
         "explanation": "1,500/v - 1,500/(v + 100) = 0.5 gives v(v + 100) = 300,000, so v = 500 "
                        "km/h: 3 hours planned against 2.5 hours flown. 600 km/h is the higher "
                        "speed actually flown, and 750 km/h halves 1,500 without subtracting the "
                        "planned time."},

        # Efficiency: more efficient means more work a day, so less time.
        {"text": "A is 25% more efficient than B, and C is 20% less efficient than B. C needs 30 "
                 "days to finish a job. How many days does A need for the same job?",
         "answer": "19.2 days", "options": ["19.2 days", "20 days", "24 days", "37.5 days"],
         "hint": "Fix B's daily work first; C does 20% less than that, and A does 25% more.",
         "explanation": "Give B 4 units a day. C does 20% less, 3.2 units, and A does 25% more, 5 "
                        "units. The job is 30 x 3.2 = 96 units, so A needs 96 / 5 = 19.2 days. 20 "
                        "days reads 'C is 20% less efficient than B' as 'B is 20% more efficient "
                        "than C', and 24 days is B's time."},
        {"text": "Working 8 hours a day, A finishes a job in 15 days. B does in 4 hours what A does "
                 "in 5. How many days does B need for the same job, working 6 hours a day?",
         "answer": "16 days", "options": ["16 days", "25 days", "20 days", "12 days"],
         "hint": "Turn A's work into total hours, then ask whether B needs more or fewer hours "
                 "than A.",
         "explanation": "A works 15 x 8 = 120 hours. B does 5 hours of A's work in 4, so B needs "
                        "120 x 4/5 = 96 hours: 16 days at 6 hours a day. 25 days scales the hours "
                        "the wrong way, as if B were the slower one."},
        {"text": "A can do 2/3 of a job in 10 days, and B can do 3/5 of it in 6 days. How long do "
                 "they take together for the whole job?",
         "answer": "6 days", "options": ["6 days", "8 days", "5 days", "4 days"],
         "hint": "Work out each one's time for the whole job first.",
         "explanation": "A needs 10 / (2/3) = 15 days and B 6 / (3/5) = 10 days for the whole job, "
                        "so together they do 1/15 + 1/10 = 1/6 a day: 6 days; 10 - 6 gives 4 days."},
        {"text": "B is 60% as efficient as A and takes 8 days longer than A to finish a job. How "
                 "long does A take?",
         "answer": "12 days", "options": ["12 days", "20 days", "8 days", "16 days"],
         "hint": "Turn the 60% efficiency ratio into the ratio of B's time to A's time, then "
                 "match the difference to 8 days.",
         "explanation": "At 3/5 of A's speed, B takes 5/3 of A's time, so the extra 2/3 of A's "
                        "time equals 8 days and A takes 12 days. 20 days is B's time."},
        {"text": "A can do a job in 12 days. He works on it for 4 days and leaves, and B finishes "
                 "it in 12 more days. How long would they have taken working together from the "
                 "start?",
         "answer": "7.2 days", "options": ["7.2 days", "7.5 days", "6 days", "8.4 days"],
         "hint": "Find what fraction A finished, then B's time for the whole job.",
         "explanation": "A's 4 days do 1/3 of the job, so B does 2/3 in 12 days and needs 18 for "
                        "all of it. Together they do 1/12 + 1/18 = 5/36 a day: 7.2 days."},

        # Strength of a mixture: fixed ingredient, unequal glasses, and ratio reversal.
        {"text": "How many litres of water must be added to 30 litres of a 40% acid solution to "
                 "make it 25% acid?",
         "answer": "18 litres", "options": ["18 litres", "15 litres", "12 litres", "20 litres"],
         "hint": "The amount of acid stays the same; only the total changes.",
         "explanation": "The 12 litres of acid must be 25% of the new total, 48 litres, so 18 "
                        "litres of water are added."},
        {"text": "How much pure alcohol must be added to 40 litres of a 20% alcohol solution to "
                 "make it 50% alcohol?",
         "answer": "24 litres", "options": ["24 litres", "12 litres", "20 litres", "16 litres"],
         "hint": "Both the alcohol and the total grow by what is added.",
         "explanation": "(8 + x) / (40 + x) = 1/2 gives x = 24 litres. Adding 30% of 40 = 12 "
                        "litres forgets that the total grows too."},
        {"text": "Two equal glasses are respectively 1/3 and 1/4 full of milk, then filled up "
                 "with water and poured into one jug. What is the ratio of milk to water in the "
                 "jug?",
         "answer": "7:17", "options": ["7:17", "7:12", "5:7", "2:5"],
         "hint": "Add the milk fractions out of 2 full glasses, then subtract from 2 for water.",
         "explanation": "Milk is 1/3 + 1/4 = 7/12 of one glass out of 2 glasses total, so water is "
                        "2 - 7/12 = 17/12 and milk : water = 7:17. 7:12 takes milk out of 1 glass "
                        "instead of 2, and 2:5 adds the denominators."},
        {"text": "A 60-litre vessel holds milk and water in the ratio 2:1. How many litres of "
                 "water must be added to reverse the ratio to 1:2?",
         "answer": "60 litres", "options": ["60 litres", "30 litres", "40 litres", "20 litres"],
         "hint": "Milk stays unchanged at twice its new water ratio: keep the 40 litres of milk "
                 "fixed.",
         "explanation": "The vessel holds 40 litres of milk and 20 litres of water. To make milk : "
                        "water = 1:2, water must reach 80 litres, so 60 litres are added. 20 "
                        "litres only matches the initial water."},
        {"text": "A 60-litre mixture of milk and water is 20% water. How much milk must be added "
                 "to make the water 15% of the mixture?",
         "answer": "20 litres", "options": ["20 litres", "3 litres", "15 litres", "12 litres"],
         "hint": "The water stays the same; only the total changes.",
         "explanation": "The 12 litres of water must be 15% of the new total, 80 litres, so 20 "
                        "litres of milk are added. 3 litres is 5% of 60 and forgets that the total "
                        "grows."},
    ],
}

from backend.quiz.pool_notes import attach_notes  # noqa: E402

attach_notes(HARD_POOL["qa"])

from backend.quiz.hard_pool_by_family import HARD_BY_FAMILY  # noqa: E402

HARD_POOL["qa"].extend(dict(q) for q in HARD_BY_FAMILY)

# Logical Reasoning's written questions (backend/quiz/lr_pools.py).
from backend.quiz.lr_pools import LR_HARD  # noqa: E402

HARD_POOL["lr"] = [dict(q) for q in LR_HARD]
