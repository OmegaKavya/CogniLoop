"""Hand-written hard practice questions for Quantitative Aptitude.

A hard practice quiz on this topic is drawn from here instead of being written
by the model. Tried on 3 Dec 2026 with the new level definitions: the model in
use (openai/gpt-oss-20b) wrote eight "hard" questions with correct answers
that were not hard (a ratio with its difference given, a sequence to
continue), and the larger openai/gpt-oss-120b wrote hard-looking ones of which
six of eight were wrong or unanswerable (contradictory givens, a key of 891
where the answer is 693, two with more than one answer). Only hard questions
reach the learners the difficulty rule has moved up, so they are the ones that
must be right. The model still writes easy and medium quizzes, whose keys
were correct in all 40 checked that day.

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
        # Simple interest grows by the same amount each year, so it does not scale.
        {"text": "At simple interest a sum doubles in 8 years. In how many years does it become "
                 "4 times itself?",
         "answer": "24 years", "options": ["24 years", "16 years", "32 years", "20 years"],
         "hint": "Simple interest adds the same amount every year. Count how many times the sum "
                 "itself has to be added.",
         "explanation": "Doubling adds the sum once in 8 years. Four times means adding it 3 "
                        "times: 24 years. 16 years doubles twice, which is compound interest."},
        {"text": "At simple interest a sum becomes 3 times itself in 12 years. In how many years "
                 "does it become 5 times itself?",
         "answer": "24 years", "options": ["24 years", "20 years", "30 years", "18 years"],
         "hint": "Work out how long it takes to add the sum itself once.",
         "explanation": "Tripling adds the sum twice in 12 years, so once every 6 years. Five "
                        "times needs 4 additions: 24 years. Scaling 12 years by 5/3 gives the "
                        "wrong 20."},
        {"text": "At simple interest a sum becomes 5 times itself in 16 years. In how many years "
                 "does it become 3 times itself?",
         "answer": "8 years", "options": ["8 years", "9.6 years", "12 years", "10 years"],
         "hint": "Work out how long it takes to add the sum itself once.",
         "explanation": "Five times means the sum was added 4 times in 16 years, once every 4 "
                        "years. Three times needs 2 additions: 8 years. Scaling 16 by 3/5 gives "
                        "the wrong 9.6."},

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
                        ": (3/4 - 2/3) = 1/24 : 2/24 = 1:2."},

        # Boats: the stream is half the difference of the two speeds.
        {"text": "A boat goes 30 km downstream and comes back upstream in 8 hours in all. It "
                 "covers 5 km downstream in the time it covers 3 km upstream. What is the speed "
                 "of the stream?",
         "answer": "2 km/h", "options": ["2 km/h", "4 km/h", "1 km/h", "3 km/h"],
         "hint": "Write the two speeds as 5k and 3k, then use the total time.",
         "explanation": "30/5k + 30/3k = 16/k = 8, so k = 2: 10 km/h downstream and 6 km/h "
                        "upstream. The stream is half the difference, 2 km/h; 4 km/h forgets to "
                        "halve."},
        {"text": "A boat goes 36 km downstream and comes back upstream in 10 hours in all. It "
                 "covers 3 km downstream in the time it covers 2 km upstream. What is the speed "
                 "of the stream?",
         "answer": "1.5 km/h", "options": ["1.5 km/h", "3 km/h", "2.5 km/h", "1 km/h"],
         "hint": "Write the two speeds as 3k and 2k, then use the total time.",
         "explanation": "36/3k + 36/2k = 30/k = 10, so k = 3: 9 km/h downstream and 6 km/h "
                        "upstream. The stream is half the difference, 1.5 km/h; 3 km/h forgets "
                        "to halve."},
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

        # Work: someone leaves early or joins late.
        {"text": "A and B can finish a job in 12 and 18 days. They start together, but A leaves "
                 "3 days before the job is done. How many days does the job take in all?",
         "answer": "9 days", "options": ["9 days", "7.2 days", "10.2 days", "8 days"],
         "hint": "Call the total T days: B works all of them and A works T - 3.",
         "explanation": "(T - 3)/12 + T/18 = 1 gives 5T - 9 = 36, so T = 9. 7.2 days is the "
                        "time if both worked to the end; 10.2 adds 3 days to it."},
        {"text": "A and B can finish a job in 15 and 10 days. They start together, but B leaves "
                 "2 days before the job is done. How many days does the job take in all?",
         "answer": "7.2 days", "options": ["7.2 days", "6 days", "8 days", "8.4 days"],
         "hint": "Call the total T days: A works all of them and B works T - 2.",
         "explanation": "T/15 + (T - 2)/10 = 1 gives 5T - 6 = 30, so T = 7.2. 6 days is the "
                        "time if both worked to the end; 8 adds 2 days to it."},
        {"text": "A can do a job in 20 days and B in 30 days. A works alone for the first 5 "
                 "days, then B joins him. How many days does the whole job take?",
         "answer": "14 days", "options": ["14 days", "9 days", "12 days", "17 days"],
         "hint": "Find what A finishes alone first, then the rate of the two together.",
         "explanation": "A does 5/20 = 1/4 alone. The remaining 3/4 at 1/20 + 1/30 = 1/12 a day "
                        "takes 9 days, so 14 in all. 9 days leaves out A's first 5."},

        # Averages: the change in the total is what moves.
        {"text": "The average age of 8 men goes up by 2 years when two of them, aged 20 and 24, "
                 "are replaced by two women. What is the average age of the two women?",
         "answer": "30 years", "options": ["30 years", "24 years", "23 years", "32 years"],
         "hint": "Work out how much the total age of the group rose.",
         "explanation": "The total rose by 8 x 2 = 16, so the women together are 44 + 16 = 60: "
                        "30 years on average. 24 years adds the 2 years to the two men's "
                        "average."},
        {"text": "The average weight of 10 students goes up by 1.5 kg when one of them, weighing "
                 "45 kg, is replaced by a new student. What does the new student weigh?",
         "answer": "60 kg", "options": ["60 kg", "46.5 kg", "55 kg", "61.5 kg"],
         "hint": "Work out how much the total weight rose.",
         "explanation": "The total rose by 10 x 1.5 = 15 kg, so the new student weighs 45 + 15 "
                        "= 60 kg. 46.5 kg adds the 1.5 kg once instead of ten times."},
        {"text": "The average of 11 results is 50. The first 6 average 49 and the last 6 average "
                 "52. What is the sixth result?",
         "answer": "56", "options": ["56", "50.5", "51", "60"],
         "hint": "The sixth result is in both groups of six.",
         "explanation": "The first six total 294 and the last six 312, together 606, which "
                        "counts the sixth result twice against the overall total of 550. So it "
                        "is 606 - 550 = 56. 50.5 averages the two averages."},

        # Compound interest: interest on interest, and doublings multiply.
        {"text": "On a certain sum, compound interest for 2 years at 10% a year is Rs 50 more "
                 "than simple interest. What is the sum?",
         "answer": "Rs 5,000", "options": ["Rs 5,000", "Rs 500", "Rs 2,500", "Rs 10,000"],
         "hint": "The extra in the second year is interest on the first year's interest.",
         "explanation": "The difference is interest on the first year's interest: P x 10% x 10% "
                        "= P/100 = 50, so P = Rs 5,000. Rs 500 divides by 10% only once."},
        {"text": "On a certain sum, compound interest for 2 years at 5% a year is Rs 15 more "
                 "than simple interest. What is the sum?",
         "answer": "Rs 6,000", "options": ["Rs 6,000", "Rs 300", "Rs 3,000", "Rs 1,500"],
         "hint": "The extra in the second year is interest on the first year's interest.",
         "explanation": "P x 5% x 5% = P/400 = 15, so P = Rs 6,000. Rs 300 divides by 5% only "
                        "once."},
        {"text": "At compound interest a sum doubles in 4 years. In how many years does it "
                 "become 8 times itself?",
         "answer": "12 years", "options": ["12 years", "16 years", "32 years", "8 years"],
         "hint": "Count how many doublings make 8 times.",
         "explanation": "8 times is three doublings, so 3 x 4 = 12 years. 16 years scales the "
                        "time as if the interest were simple."},

        # Ages: two conditions at two different times.
        {"text": "Five years ago A was three times as old as B. Ten years from now A will be "
                 "twice as old as B. How old is A now?",
         "answer": "50", "options": ["50", "40", "45", "55"],
         "hint": "Write one equation for five years ago and one for ten years from now.",
         "explanation": "A - 5 = 3(B - 5) and A + 10 = 2(B + 10), so 3B - 10 = 2B + 10, giving "
                        "B = 20 and A = 50."},
        {"text": "The ages of a mother and her daughter add up to 50. Five years ago the mother "
                 "was 7 times as old as the daughter. How old will the daughter be in 5 years?",
         "answer": "15", "options": ["15", "10", "12", "20"],
         "hint": "Write one equation for their ages now and one for five years ago.",
         "explanation": "M + D = 50 and M - 5 = 7(D - 5), so 45 - D = 7D - 35, giving D = 10. "
                        "In 5 years she will be 15; 10 is her age now."},
        {"text": "The ratio of A's age to B's is 3:5. Eight years ago it was 1:3. How old is B "
                 "now?",
         "answer": "20", "options": ["20", "12", "25", "16"],
         "hint": "Write the ages as 3x and 5x and use the ratio eight years ago.",
         "explanation": "3(3x - 8) = 5x - 8 gives x = 4, so A is 12 and B is 20. 12 is A's "
                        "age."},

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
        {"text": "A, B and C invest money in the ratio 2:3:4, for 6, 4 and 3 months. Out of a "
                 "profit of Rs 9,000, what is C's share?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 4,000", "Rs 2,000", "Rs 3,600"],
         "hint": "Multiply each share of the money by its months.",
         "explanation": "2 x 6, 3 x 4 and 4 x 3 are all 12, so the profit is split equally: "
                        "Rs 3,000 each. Rs 4,000 ignores the months."},
        # Work and wages: pay follows the share of the work each person did.
        {"text": "A and B can do a job in 12 and 15 days. With C's help they finish it in 5 days "
                 "and are paid Rs 4,500 in all. What is C's share?",
         "answer": "Rs 1,125", "options": ["Rs 1,125", "Rs 1,500", "Rs 900", "Rs 1,350"],
         "hint": "Work out what fraction of the job A and B did in those 5 days; C did the rest.",
         "explanation": "In 5 days A does 5/12 and B does 5/15 = 4/12, leaving 3/12 = 1/4 for C, "
                        "who earns 1/4 of 4,500 = Rs 1,125. Splitting equally gives the wrong "
                        "Rs 1,500."},
        {"text": "A and B can do a job in 24 and 36 days. With C's help they finish it in 9 days "
                 "and are paid Rs 7,200 in all. What is C's share?",
         "answer": "Rs 2,700", "options": ["Rs 2,700", "Rs 2,400", "Rs 3,000", "Rs 2,250"],
         "hint": "Work out what fraction of the job A and B did in those 9 days; C did the rest.",
         "explanation": "In 9 days A does 9/24 = 3/8 and B does 9/36 = 2/8, leaving 3/8 for C: "
                        "3/8 of 7,200 = Rs 2,700. Splitting equally gives the wrong Rs 2,400."},
        {"text": "A can do a job in 6 days and B in 8 days. With C's help they finish it in 3 days "
                 "and are paid Rs 3,600 in all. How much should C get?",
         "answer": "Rs 450", "options": ["Rs 450", "Rs 1,200", "Rs 900", "Rs 600"],
         "hint": "Work out what fraction of the job A and B did in those 3 days; C did the rest.",
         "explanation": "In 3 days A does 3/6 = 1/2 and B does 3/8, leaving 1/8 for C: 1/8 of "
                        "3,600 = Rs 450. Splitting equally gives the wrong Rs 1,200."},
        {"text": "A, B and C can do a job in 10, 12 and 15 days. They do it together and are paid "
                 "Rs 7,500. What is C's share?",
         "answer": "Rs 2,000", "options": ["Rs 2,000", "Rs 2,500", "Rs 3,000", "Rs 1,875"],
         "hint": "Pay follows work done, and work done follows each person's daily rate.",
         "explanation": "Daily rates of 1/10, 1/12 and 1/15 are in the ratio 6:5:4, so C earns "
                        "4/15 of 7,500 = Rs 2,000. Splitting equally gives the wrong Rs 2,500, "
                        "and Rs 3,000 is A's share."},
        {"text": "A is twice as efficient as B, and B is twice as efficient as C. Working together "
                 "they earn Rs 2,800 for a job. What is B's share?",
         "answer": "Rs 800", "options": ["Rs 800", "Rs 1,600", "Rs 400", "Rs 700"],
         "hint": "Write all three efficiencies in terms of C's.",
         "explanation": "With C as 1, B is 2 and A is 4, so B earns 2/7 of 2,800 = Rs 800. Rs 1,600 "
                        "is A's share and Rs 400 C's."},

        # Men, women and boys: turn everyone into one kind of worker first.
        {"text": "2 men or 3 women can do a job in 12 days. How long will 4 men and 6 women take "
                 "together?",
         "answer": "3 days", "options": ["3 days", "6 days", "4 days", "2 days"],
         "hint": "Convert everyone into men first.",
         "explanation": "3 women do what 2 men do, so 6 women equal 4 men and the team is 8 men. If "
                        "2 men take 12 days, 8 men take 12 x 2 / 8 = 3 days."},
        {"text": "3 men or 5 women can do a job in 15 days. How long will 6 men and 5 women take "
                 "together?",
         "answer": "5 days", "options": ["5 days", "7.5 days", "6 days", "4.5 days"],
         "hint": "Convert everyone into men first.",
         "explanation": "5 women do what 3 men do, so the team is 6 + 3 = 9 men. If 3 men take 15 "
                        "days, 9 men take 15 x 3 / 9 = 5 days. 7.5 days counts only the men."},
        {"text": "4 men and 6 women finish a job in 8 days, while 3 men and 7 women finish it in "
                 "10 days. How long would 10 women take?",
         "answer": "40 days", "options": ["40 days", "32 days", "50 days", "36 days"],
         "hint": "The two teams do the same job, so set their total work equal.",
         "explanation": "8(4m + 6w) = 10(3m + 7w) gives m = 11w. The job is 8 x 50 = 400 "
                        "woman-days, so 10 women take 40 days."},
        {"text": "6 men and 8 boys can do a job in 10 days, and 26 men and 48 boys can do it in 2 "
                 "days. How long will 15 men and 20 boys take?",
         "answer": "4 days", "options": ["4 days", "5 days", "3 days", "6 days"],
         "hint": "The two teams do the same job, so set their total work equal.",
         "explanation": "10(6m + 8b) = 2(26m + 48b) gives m = 2b, so the job is 10 x 20 = 200 "
                        "boy-days. 15 men and 20 boys are worth 50 boys, who take 4 days."},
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
        {"text": "The incomes of A and B are in the ratio 5:4 and their spending in the ratio 3:2. "
                 "If each saves Rs 1,600, what is B's income?",
         "answer": "Rs 3,200", "options": ["Rs 3,200", "Rs 4,000", "Rs 2,400", "Rs 1,600"],
         "hint": "Write the incomes as 5x and 4x and the spending as 3y and 2y, then use the "
                 "savings.",
         "explanation": "5x - 3y = 1,600 and 4x - 2y = 1,600 give x = 800 and y = 800, so B earns "
                        "4 x 800 = Rs 3,200. Rs 4,000 is A's income."},
        {"text": "A man's income rises by 20% and his spending by 10%, and his savings rise by 50%. "
                 "What percentage of his income did he save before?",
         "answer": "25%", "options": ["25%", "20%", "30%", "50%"],
         "hint": "Write the income as I and the spending as E, and set the new savings equal to "
                 "1.5 times the old.",
         "explanation": "1.2I - 1.1E = 1.5(I - E) gives 0.4E = 0.3I, so he spent 75% of his income "
                        "and saved 25%."},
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
                 "vote and 5% of the votes cast were invalid. The winner got 55% of the valid "
                 "votes and won by 304 votes. How many voters were on the roll?",
         "answer": "4,000", "options": ["4,000", "3,200", "3,040", "3,800"],
         "hint": "Work back from the margin to the valid votes, then to the votes cast, then to "
                 "the roll.",
         "explanation": "The margin is 10% of the valid votes, so 3,040 were valid. They are 95% of "
                        "the 3,200 cast, which is 80% of the 4,000 on the roll."},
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

        # Races: a lead in metres and a lead in seconds describe the same gap.
        {"text": "In a 1 km race A beats B by 40 m, or by 8 seconds. How long does A take to run "
                 "the race?",
         "answer": "192 s", "options": ["192 s", "200 s", "208 s", "184 s"],
         "hint": "The 40 m and the 8 seconds describe the same gap, so together they give B's "
                 "speed.",
         "explanation": "B covers 40 m in 8 s, so 5 m/s, and needs 200 s for 1,000 m. A finishes 8 "
                        "s sooner: 192 s. 200 s is B's time."},
        {"text": "In a 500 m race A beats B by 50 m, or by 10 seconds. How long does A take to run "
                 "the race?",
         "answer": "90 s", "options": ["90 s", "100 s", "110 s", "80 s"],
         "hint": "The 50 m and the 10 seconds describe the same gap, so together they give B's "
                 "speed.",
         "explanation": "B covers 50 m in 10 s, so 5 m/s, and needs 100 s for 500 m. A finishes 10 "
                        "s sooner: 90 s. 100 s is B's time."},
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
                 "direction, starting together. How many times does A overtake B in the first 10 "
                 "minutes?",
         "answer": "3", "options": ["3", "2", "15", "6"],
         "hint": "Each overtaking means A has gained one full lap on B.",
         "explanation": "A gains 2 m a second, a full lap every 200 s, so in 600 s he overtakes B "
                        "3 times."},
        {"text": "A and B start together from the same point of a circular track and run the same "
                 "way, A completing a lap in 30 s and B in 50 s. After how many seconds are they "
                 "next together at the starting point?",
         "answer": "150 s", "options": ["150 s", "75 s", "80 s", "300 s"],
         "hint": "Both must have completed a whole number of laps at that moment.",
         "explanation": "They are at the start together when both lap counts are whole: the LCM of "
                        "30 and 50, 150 s. A first passes B at 75 s, but not at the start."},
        {"text": "Three runners complete a lap of a circular track in 12, 15 and 20 minutes. They "
                 "start together from the same point. After how many minutes are they next all "
                 "together at the start?",
         "answer": "60 minutes", "options": ["60 minutes", "47 minutes", "120 minutes", "30 minutes"],
         "hint": "Each runner must have completed a whole number of laps.",
         "explanation": "All three lap counts are first whole at the LCM of 12, 15 and 20: 60 "
                        "minutes."},
        {"text": "On a circular track, A completes a lap in 6 minutes and B in 9 minutes, running "
                 "the same way from the same point. How many times does A pass B in 1 hour?",
         "answer": "3", "options": ["3", "4", "10", "2"],
         "hint": "Work out how many laps A gains on B each minute.",
         "explanation": "A gains 1/6 - 1/9 = 1/18 of a lap a minute, a whole lap every 18 minutes, "
                        "so in 60 minutes he passes B 3 times."},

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
         "answer": "40 s", "options": ["40 s", "45 s", "24 s", "37.5 s"],
         "hint": "Going down, the speeds add; going up, they subtract. Solve for the escalator's "
                 "own speed.",
         "explanation": "w + e = 1/15 and w - e = 1/60 give e = 1/40 of the escalator a second, so "
                        "standing takes 40 s."},
        {"text": "An escalator has 60 steps visible. A man walking up it at 1 step a second "
                 "reaches the top in 20 seconds. How long would he take standing still?",
         "answer": "30 s", "options": ["30 s", "60 s", "40 s", "20 s"],
         "hint": "Work out how many steps the escalator itself moved in those 20 seconds.",
         "explanation": "He climbs 20 of the 60 steps himself, so the escalator moves the other 40 "
                        "in 20 s, 2 steps a second. Standing, 60 steps take 30 s."},
        {"text": "Walking up a moving escalator at 2 steps a second, a man reaches the top in 10 "
                 "seconds; walking at 3 steps a second, he takes 8 seconds. How many steps are "
                 "visible on the escalator?",
         "answer": "40", "options": ["40", "20", "24", "48"],
         "hint": "The number of steps is the same both times: time x (his pace + the escalator's).",
         "explanation": "10(2 + e) = 8(3 + e) gives e = 2 steps a second, so there are 10 x 4 = 40 "
                        "steps."},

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
         "hint": "His gain is measured against cost, and the cost of 33 metres equals the selling "
                 "price of 22.",
         "explanation": "The cost of 33 m equals the selling price of 33 - 11 = 22 m, so the gain "
                        "is the selling price of 11 m on a cost of 22 m's selling price: 50%. "
                        "11/33 gives the wrong 33.33%."},
        {"text": "A vendor loses 20% by selling 24 oranges for Rs 100. How many should he sell for "
                 "Rs 100 to gain 20%?",
         "answer": "16", "options": ["16", "20", "18", "12"],
         "hint": "The number sold for a fixed sum is inversely proportional to the price of each.",
         "explanation": "The price of an orange must go from 80% to 120% of its cost, 1.5 times as "
                        "much, so he sells 24 / 1.5 = 16 for Rs 100."},
        {"text": "A shopkeeper buys oranges at 6 for Rs 10 and sells them at 4 for Rs 10. What is "
                 "his profit percentage?",
         "answer": "50%", "options": ["50%", "33.33%", "20%", "40%"],
         "hint": "Work out the cost and the selling price of the same number of oranges.",
         "explanation": "12 oranges cost Rs 20 and sell for Rs 30, a 50% profit. Measuring the "
                        "gain against the selling price gives the wrong 33.33%."},

        # A sum split between two rates: the average rate decides the split.
        {"text": "Rs 10,000 is lent in two parts, one at 8% and the other at 10% simple interest a "
                 "year. The total interest after one year is Rs 920. How much was lent at 8%?",
         "answer": "Rs 4,000", "options": ["Rs 4,000", "Rs 6,000", "Rs 5,000", "Rs 4,600"],
         "hint": "Treat it like a mixture: find the average rate first.",
         "explanation": "The average rate is 920 / 10,000 = 9.2%, so the parts at 8% and 10% are in "
                        "the ratio (10 - 9.2) : (9.2 - 8) = 2:3. Rs 4,000 was lent at 8%; Rs 6,000 "
                        "is the part at 10%."},
        {"text": "Rs 15,000 is invested in two parts at 6% and 9% simple interest a year. After 2 "
                 "years the total interest is Rs 2,160. How much was invested at 9%?",
         "answer": "Rs 6,000", "options": ["Rs 6,000", "Rs 9,000", "Rs 7,500", "Rs 5,400"],
         "hint": "Find the interest for one year, then the average rate.",
         "explanation": "One year's interest is 1,080, an average rate of 7.2%. The 6% and 9% parts "
                        "are in the ratio (9 - 7.2) : (7.2 - 6) = 3:2, so Rs 6,000 is at 9%. "
                        "Forgetting the 2 years gives an impossible average of 14.4%."},
        {"text": "Rs 11,000 is split into two parts so that the simple interest on the first at 5% "
                 "a year for 4 years equals the simple interest on the second at 8% a year for 3 "
                 "years. What is the first part?",
         "answer": "Rs 6,000", "options": ["Rs 6,000", "Rs 5,000", "Rs 6,600", "Rs 4,400"],
         "hint": "Write each interest as a percentage of its own part.",
         "explanation": "5% for 4 years is 20% and 8% for 3 years is 24%, so the parts are in the "
                        "ratio 24:20 = 6:5. The first is 6/11 of 11,000 = Rs 6,000."},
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

        # Coins and shares: count in groups, or work in values.
        {"text": "A bag has 1-rupee, 2-rupee and 5-rupee coins in the ratio 5:3:2, worth Rs 210 in "
                 "all. How many 2-rupee coins are there?",
         "answer": "30", "options": ["30", "63", "21", "60"],
         "hint": "Work out the value of one group of 5, 3 and 2 coins.",
         "explanation": "One group of 5 + 3 + 2 coins is worth 5 + 6 + 10 = Rs 21, so there are 10 "
                        "groups and 30 two-rupee coins. Taking 3/10 of Rs 210 gives the wrong 63."},
        {"text": "A purse has 50-paise, 1-rupee and 2-rupee coins in the ratio 4:3:2, worth Rs 36 "
                 "in all. How many 50-paise coins are there?",
         "answer": "16", "options": ["16", "4", "12", "32"],
         "hint": "Work out the value of one group of 4, 3 and 2 coins.",
         "explanation": "One group is worth 2 + 3 + 4 = Rs 9, so there are 4 groups and 16 "
                        "fifty-paise coins."},
        {"text": "The values of the 1-rupee, 2-rupee and 5-rupee coins in a box are in the ratio "
                 "1:2:5, and the box holds Rs 400. How many coins are there in all?",
         "answer": "150", "options": ["150", "160", "80", "200"],
         "hint": "Split the money by value first, then turn each value into a number of coins.",
         "explanation": "The values are 400 x 1/8 = 50, 100 and 250, which are 50 coins of each "
                        "kind: 150 in all."},
        {"text": "A box has equal numbers of 1-rupee, 2-rupee and 5-rupee coins, worth Rs 240 in "
                 "all. How many coins are there in all?",
         "answer": "90", "options": ["90", "30", "80", "120"],
         "hint": "Work out the value of one coin of each kind together.",
         "explanation": "One coin of each kind is worth Rs 8, so there are 30 of each and 90 in "
                        "all. 30 is the number of each kind."},
        {"text": "Rs 1,000 is shared among A, B and C so that A gets Rs 100 more than B, and B gets "
                 "Rs 150 more than C. What is C's share?",
         "answer": "Rs 200", "options": ["Rs 200", "Rs 350", "Rs 250", "Rs 450"],
         "hint": "Write all three shares in terms of C's.",
         "explanation": "With C's share as c, B gets c + 150 and A gets c + 250, so 3c + 400 = "
                        "1,000 and c = Rs 200."},

        # Time saved by going faster: two journey times and their difference.
        {"text": "If a car went 10 km/h faster, it would take 1 hour less to cover 200 km. What is "
                 "its speed?",
         "answer": "40 km/h", "options": ["40 km/h", "50 km/h", "30 km/h", "45 km/h"],
         "hint": "Write the two journey times and set their difference to 1 hour.",
         "explanation": "200/v - 200/(v + 10) = 1 gives v(v + 10) = 2,000, so v = 40 km/h: 5 hours "
                        "against 4."},
        {"text": "A train would take 2 hours less to cover 360 km if its speed were 6 km/h more. "
                 "What is its speed?",
         "answer": "30 km/h", "options": ["30 km/h", "36 km/h", "24 km/h", "40 km/h"],
         "hint": "Write the two journey times and set their difference to 2 hours.",
         "explanation": "360/v - 360/(v + 6) = 2 gives v(v + 6) = 1,080, so v = 30 km/h: 12 hours "
                        "against 10."},
        {"text": "Walking at 4 km/h a man reaches his office 10 minutes late, and at 5 km/h 5 "
                 "minutes early. How far is his office?",
         "answer": "5 km", "options": ["5 km", "4 km", "6 km", "2.5 km"],
         "hint": "The two journey times differ by 15 minutes.",
         "explanation": "d/4 - d/5 = 15/60 hours gives d/20 = 1/4, so d = 5 km."},
        {"text": "Increasing her speed by 25% saves a cyclist 12 minutes on her usual route. What "
                 "is her usual time?",
         "answer": "60 minutes", "options": ["60 minutes", "48 minutes", "50 minutes", "75 minutes"],
         "hint": "At 1.25 times the speed, the time is 1/1.25 of the usual time.",
         "explanation": "The new time is t / 1.25 = 0.8t, so the saving is 0.2t = 12 minutes and "
                        "t = 60. Taking 25% of the time as the saving gives the wrong 48."},
        {"text": "A plane delayed by 30 minutes flew 100 km/h faster than planned to arrive on "
                 "time after a 1,500 km flight. What was its planned speed?",
         "answer": "500 km/h", "options": ["500 km/h", "600 km/h", "400 km/h", "750 km/h"],
         "hint": "Write the two flight times and set their difference to half an hour.",
         "explanation": "1,500/v - 1,500/(v + 100) = 0.5 gives v(v + 100) = 300,000, so v = 500 "
                        "km/h: 3 hours planned, 2.5 hours flown."},

        # Efficiency: more efficient means more work a day, so less time.
        {"text": "A is 50% more efficient than B. Together they finish a job in 18 days. How long "
                 "would A take alone?",
         "answer": "30 days", "options": ["30 days", "27 days", "45 days", "36 days"],
         "hint": "Write A's daily work as 1.5 times B's and add them.",
         "explanation": "A and B do 1.5 and 1 parts a day, 2.5 in all, so B alone takes 18 x 2.5 "
                        "= 45 days and A takes 45 / 1.5 = 30. 45 days is B's time."},
        {"text": "A is 50% more efficient than B, who can do a job alone in 18 days. How long do "
                 "they take working together?",
         "answer": "7.2 days", "options": ["7.2 days", "7.5 days", "9 days", "6.4 days"],
         "hint": "Find A's time alone first, then add the daily rates.",
         "explanation": "A takes 18 / 1.5 = 12 days, so together they do 1/12 + 1/18 = 5/36 a day "
                        "and take 7.2 days."},
        {"text": "A can do 2/3 of a job in 10 days, and B can do 3/5 of it in 6 days. How long do "
                 "they take together for the whole job?",
         "answer": "6 days", "options": ["6 days", "8 days", "5 days", "7.5 days"],
         "hint": "Work out each one's time for the whole job first.",
         "explanation": "A needs 10 / (2/3) = 15 days and B 6 / (3/5) = 10 days for the whole job, "
                        "so together they do 1/15 + 1/10 = 1/6 a day: 6 days."},
        {"text": "B is 60% as efficient as A and takes 8 days longer than A to finish a job. How "
                 "long does A take?",
         "answer": "12 days", "options": ["12 days", "20 days", "8 days", "16 days"],
         "hint": "At 60% of A's efficiency, B needs 1/0.6 of A's time.",
         "explanation": "B takes t / 0.6 = 5t/3 days, so 5t/3 - t = 8 gives t = 12 days. 20 days "
                        "is B's time."},
        {"text": "A can do a job in 12 days. He works on it for 4 days and leaves, and B finishes "
                 "it in 12 more days. How long would they have taken working together from the "
                 "start?",
         "answer": "7.2 days", "options": ["7.2 days", "7.5 days", "6 days", "8.4 days"],
         "hint": "Find what fraction A finished, then B's time for the whole job.",
         "explanation": "A's 4 days do 1/3 of the job, so B does 2/3 in 12 days and needs 18 for "
                        "all of it. Together they do 1/12 + 1/18 = 5/36 a day: 7.2 days."},

        # Strength of a mixture: one ingredient stays fixed while the total changes.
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
        {"text": "In what ratio must a 30% salt solution be mixed with a 50% salt solution to get "
                 "a 35% salt solution?",
         "answer": "3:1", "options": ["3:1", "1:3", "2:1", "3:2"],
         "hint": "Compare each solution's strength with the strength you want.",
         "explanation": "(50 - 35) : (35 - 30) = 15:5 = 3:1, more of the weaker solution because "
                        "35% is nearer 30%."},
        {"text": "Two alloys contain gold and copper in the ratios 2:3 and 3:7. In what ratio must "
                 "they be mixed to get an alloy that is 35% gold?",
         "answer": "1:1", "options": ["1:1", "2:3", "3:2", "3:7"],
         "hint": "Write the share of gold in each alloy.",
         "explanation": "The alloys are 40% and 30% gold, and 35% is exactly halfway, so they are "
                        "mixed equally."},
        {"text": "A 60-litre mixture of milk and water is 20% water. How much milk must be added "
                 "to make the water 15% of the mixture?",
         "answer": "20 litres", "options": ["20 litres", "3 litres", "15 litres", "12 litres"],
         "hint": "The water stays the same; only the total changes.",
         "explanation": "The 12 litres of water must be 15% of the new total, 80 litres, so 20 "
                        "litres of milk are added. 3 litres is 5% of 60 and forgets that the total "
                        "grows."},
    ],
}
