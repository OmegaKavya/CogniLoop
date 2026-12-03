"""Hand-written easy practice questions for Quantitative Aptitude.

An easy practice quiz on this topic is drawn from here instead of being
written by the model. In the first pilot run on the new level definitions
(3 Dec 2026) the model ignored the list of things too easy to write: of the
16 questions in two easy quizzes, five were one-step items the prompt names
as never to write (a unit conversion, the average of three numbers, 15% of a
sum, distance from speed and time), and the second quiz rewrote four of the
first's questions with new numbers, one of them word for word, so the
learner's 100% was partly recall of the feedback just read.

Easy here means two steps by the standard method, no trick: a learner who has
studied the topic gets it after a little thought. Each wrong option is what a
named slip produces, and the explanation says which.

Only the experimental group is ever served easy practice (control practises
at medium), so none of these is a kind used in the starting and check
quizzes (backend/quiz/probe_sets.py): no discount followed by tax, no ratio
with its difference given, no rise followed by a fall, no round trip or
multi-leg average speed, no time for one worker from the pair's time, no
cost price from a selling price and a percentage, no rigged scale, no stops,
no worker joining on set days, no train passing a moving person. A question
of one of those kinds would rehearse the measure for one group only.

Every answer is recomputed in tests/test_easy_pool.py, every hint names a
method and never the answer, and no option is a decimal, so the format never
gives an answer away.
"""

EASY_POOL = {
    "qa": [
        # Simple interest
        {"text": "A sum earns Rs 600 at 5% simple interest a year over 4 years. What is the sum?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 12,000", "Rs 2,400", "Rs 1,500"],
         "hint": "Find the interest for one year first, then the sum that earns it at this rate.",
         "explanation": "600 / 4 = 150 a year, and 150 is 5% of 3,000. Rs 12,000 divides by 5% "
                        "without first dividing by the 4 years."},
        {"text": "Rs 5,000 is invested at 6% simple interest a year. What does it amount to "
                 "after 3 years?",
         "answer": "Rs 5,900", "options": ["Rs 5,900", "Rs 900", "Rs 5,300", "Rs 5,600"],
         "hint": "Work out the interest for all the years, then add it to the sum.",
         "explanation": "6% of 5,000 is 300 a year, 900 over 3 years, so the amount is 5,900. "
                        "Rs 900 is the interest alone, and Rs 5,300 counts one year."},
        {"text": "Rs 4,000 earns Rs 1,200 in simple interest over 5 years. What is the annual "
                 "rate?",
         "answer": "6%", "options": ["6%", "30%", "5%", "24%"],
         "hint": "Find one year's interest, then write it as a percentage of the sum.",
         "explanation": "1,200 / 5 = 240 a year, and 240 / 4,000 = 6%. 30% is all five years' "
                        "interest as a share of the sum."},
        {"text": "Rs 2,500 is lent at 8% simple interest a year. In how many years will it earn "
                 "Rs 800 in interest?",
         "answer": "4 years", "options": ["4 years", "8 years", "2 years", "5 years"],
         "hint": "Work out one year's interest, then count how many years make up the total.",
         "explanation": "8% of 2,500 is 200 a year, and 800 / 200 = 4 years."},
        {"text": "Rs 1,500 is lent at 4% simple interest a year and Rs 2,000 at 5%. What is the "
                 "total interest on the two loans for one year?",
         "answer": "Rs 160", "options": ["Rs 160", "Rs 315", "Rs 155", "Rs 175"],
         "hint": "Work out each loan's interest separately, then add.",
         "explanation": "60 + 100 = Rs 160. Rs 315 applies 4% + 5% = 9% to the whole Rs 3,500, "
                        "Rs 155 swaps the rates, and Rs 175 applies 5% to both."},
        {"text": "The simple interest on Rs 8,000 for 3 years is Rs 1,920. At the same rate, what "
                 "is the interest for 5 years?",
         "answer": "Rs 3,200", "options": ["Rs 3,200", "Rs 2,560", "Rs 3,840", "Rs 9,600"],
         "hint": "Simple interest grows by the same amount every year: find one year's share.",
         "explanation": "1,920 / 3 = 640 a year, so 5 years earn 3,200. Rs 2,560 counts 4 years, "
                        "and Rs 9,600 multiplies the 3-year interest by 5."},
        {"text": "What is the simple interest on Rs 10,000 at 7% a year for 2 years and "
                 "6 months?",
         "answer": "Rs 1,750", "options": ["Rs 1,750", "Rs 1,820", "Rs 1,400", "Rs 2,100"],
         "hint": "Write the time in years before multiplying.",
         "explanation": "2 years 6 months is 2.5 years: 700 a year x 2.5 = 1,750. Rs 1,820 reads "
                        "6 months as 0.6 of a year, and Rs 1,400 drops the 6 months."},

        # Percentages
        {"text": "30% of a number is 54. What is 45% of the same number?",
         "answer": "81", "options": ["81", "69", "90", "63"],
         "hint": "Find the whole number from the part you know, then take the new percentage.",
         "explanation": "54 / 0.3 = 180, and 45% of 180 is 81. Or: 45% is one and a half times "
                        "30%, so 54 x 1.5. 69 adds the 15 percentage points to 54 as if they "
                        "were marks."},
        {"text": "A candidate needs 40% of the maximum marks to pass. He scores 180 and fails by "
                 "20 marks. What are the maximum marks?",
         "answer": "500", "options": ["500", "450", "400", "550"],
         "hint": "Work out the pass mark first; it is the given percentage of the maximum.",
         "explanation": "The pass mark is 180 + 20 = 200, which is 40% of 500. 450 treats 180 as "
                        "the pass mark, and 400 subtracts the 20 instead of adding it."},
        {"text": "The price of sugar goes up from Rs 40 to Rs 50 a kg. By what percentage has "
                 "the price gone up?",
         "answer": "25%", "options": ["25%", "20%", "10%", "80%"],
         "hint": "Find the increase in rupees, then compare it with the old price.",
         "explanation": "The increase is Rs 10 on the old price of Rs 40: 25%. 20% divides by the "
                        "new price, and 10% is the increase in rupees."},
        {"text": "A town has 12,000 people. 45% of them are men, and 40% of the men are "
                 "employed. How many employed men are there?",
         "answer": "2,160", "options": ["2,160", "4,800", "5,400", "3,240"],
         "hint": "Find the number of men first, then the share of them who are employed.",
         "explanation": "45% of 12,000 is 5,400 men, and 40% of them is 2,160. 4,800 takes 40% of "
                        "the whole town, and 3,240 is the men who are not employed."},
        {"text": "A student scores 36 out of 50 in one paper and 54 out of 100 in another. What "
                 "is her overall percentage?",
         "answer": "60%", "options": ["60%", "63%", "72%", "54%"],
         "hint": "Add the marks and the maximums before turning them into a percentage.",
         "explanation": "90 marks out of 150 is 60%. 63% averages 72% and 54%, but the second "
                        "paper carries twice the marks of the first."},
        {"text": "A man spends 70% of his monthly income and saves Rs 6,000 a month. What is his "
                 "monthly income?",
         "answer": "Rs 20,000", "options": ["Rs 20,000", "Rs 10,200", "Rs 14,000", "Rs 8,000"],
         "hint": "Work out what percentage of the income the savings are.",
         "explanation": "The savings are the other 30%, so 6,000 is 30% of 20,000. Rs 14,000 is "
                        "what he spends, and Rs 10,200 adds 70% to the savings."},
        {"text": "In a library, 60% of the books are fiction and the other 180 are non-fiction. "
                 "How many books does the library have?",
         "answer": "450", "options": ["450", "300", "270", "108"],
         "hint": "Work out what percentage of the books are non-fiction.",
         "explanation": "Non-fiction is the other 40%, so 180 is 40% of 450. 300 divides 180 by "
                        "the fiction share, 270 adds half again, and 108 takes 60% of 180."},

        # Profit and loss
        {"text": "A shopkeeper buys 20 pens for Rs 200 and sells each pen for Rs 12. What is his "
                 "profit percentage?",
         "answer": "20%", "options": ["20%", "2%", "10%", "25%"],
         "hint": "Find the cost of one pen, then compare the profit on one pen with that cost.",
         "explanation": "Each pen costs 200 / 20 = Rs 10, so Rs 2 profit on Rs 10 is 20%. 2% "
                        "reads the Rs 2 profit as a percentage."},
        {"text": "A trader buys an old scooter for Rs 8,000, spends Rs 2,000 on repairs and "
                 "sells it for Rs 12,000. What is his profit percentage?",
         "answer": "20%", "options": ["20%", "50%", "40%", "25%"],
         "hint": "The real cost includes everything spent before the sale.",
         "explanation": "The real cost is 8,000 + 2,000 = 10,000, so the profit of 2,000 is 20%. "
                        "50% leaves out the repairs, and 40% takes 12,000 - 8,000 over the full "
                        "cost."},
        {"text": "An article costing Rs 640 is sold at a loss of 15%. For how much is it sold?",
         "answer": "Rs 544", "options": ["Rs 544", "Rs 736", "Rs 96", "Rs 625"],
         "hint": "Work out the loss in rupees from the cost, then take it off.",
         "explanation": "15% of 640 is 96, so it sells for 544. Rs 736 adds the loss, Rs 96 is the "
                        "loss itself, and Rs 625 takes off 15 rupees."},
        {"text": "A fruit seller buys mangoes at 5 for Rs 40 and sells them at 4 for Rs 40. What "
                 "is his profit percentage?",
         "answer": "25%", "options": ["25%", "20%", "10%", "2%"],
         "hint": "Find the cost and the selling price of a single mango.",
         "explanation": "Each mango costs 40 / 5 = Rs 8 and sells for 40 / 4 = Rs 10: Rs 2 on 8 "
                        "is 25%. 20% takes the profit over the selling price."},
        {"text": "By selling a bag for Rs 1,000, a shopkeeper makes a profit of Rs 200. What is "
                 "his profit percentage?",
         "answer": "25%", "options": ["25%", "20%", "30%", "15%"],
         "hint": "Find the cost price first; profit is a percentage of it.",
         "explanation": "The cost is 1,000 - 200 = 800, and 200 on 800 is 25%. 20% takes the "
                        "profit over the selling price."},
        {"text": "A man buys a cycle for Rs 2,400 and sells it at a profit of 12.5%. For how "
                 "much does he sell it?",
         "answer": "Rs 2,700", "options": ["Rs 2,700", "Rs 300", "Rs 2,100", "Rs 2,640"],
         "hint": "Work out the profit in rupees, then add it to the cost.",
         "explanation": "12.5% is an eighth, so the profit is 2,400 / 8 = 300 and he sells at "
                        "2,700. Rs 300 is the profit alone, Rs 2,100 subtracts it, and Rs 2,640 "
                        "uses 10%."},
        {"text": "The cost price of 15 pens equals the selling price of 12 pens. What is the "
                 "profit percentage?",
         "answer": "25%", "options": ["25%", "20%", "3%", "30%"],
         "hint": "Give one pen a convenient cost and compare cost and sale for the same number "
                 "of pens.",
         "explanation": "Say a pen costs Rs 1: 12 pens cost Rs 12 and sell for Rs 15, a profit of "
                        "3 on 12, which is 25%. 20% divides the 3 by 15."},

        # Ratio and proportion
        {"text": "Rs 1,800 is divided between A and B in the ratio 4:5. What is B's share?",
         "answer": "Rs 1,000", "options": ["Rs 1,000", "Rs 800", "Rs 360", "Rs 900"],
         "hint": "Find the value of one part from the total, then count B's parts.",
         "explanation": "9 parts make 1,800, so one part is 200 and B's 5 parts are 1,000. Rs 800 "
                        "is A's share, Rs 360 divides by 5 alone, and Rs 900 is an equal split."},
        {"text": "A:B = 2:3 and B:C = 4:5. What is A:C?",
         "answer": "8:15", "options": ["8:15", "2:5", "10:12", "3:4"],
         "hint": "Rewrite both ratios so that B has the same number of parts in each.",
         "explanation": "A:B = 8:12 and B:C = 12:15, so A:C = 8:15. 2:5 joins the two ratios "
                        "without first matching B."},
        {"text": "If 6 kg of rice costs Rs 270, how much do 10 kg cost?",
         "answer": "Rs 450", "options": ["Rs 450", "Rs 162", "Rs 500", "Rs 420"],
         "hint": "Find the cost of one kilogram first.",
         "explanation": "One kg costs 270 / 6 = 45, so 10 kg cost 450. Rs 162 sets up the "
                        "proportion upside down."},
        {"text": "A recipe uses flour and sugar in the ratio 5:2. How much sugar goes with 750 g "
                 "of flour?",
         "answer": "300 g", "options": ["300 g", "1,875 g", "150 g", "450 g"],
         "hint": "The flour is a known number of parts: find the size of one part.",
         "explanation": "750 g is 5 parts, so one part is 150 g and the sugar's 2 parts are "
                        "300 g. 1,875 g sets up the ratio upside down, and 150 g is one part."},
        {"text": "On a map drawn to a scale of 1:50,000, two towns are 6 cm apart. How far apart "
                 "are they on the ground?",
         "answer": "3 km", "options": ["3 km", "30 km", "300 km", "12 km"],
         "hint": "Scale up the map distance first, then convert the unit.",
         "explanation": "6 cm x 50,000 = 300,000 cm, which is 3 km. 30 km and 300 km slip a power "
                        "of ten converting centimetres to kilometres."},
        {"text": "The ages of a father and his son are in the ratio 7:2. The father is 35. How old "
                 "will the son be in 5 years?",
         "answer": "15", "options": ["15", "10", "20", "12"],
         "hint": "Find the value of one part from the father's age, then the son's age now.",
         "explanation": "35 is 7 parts, so one part is 5 and the son is 10 now, 15 in five years. "
                        "10 is his age now."},
        {"text": "Find the fourth proportional to 4, 9 and 12.",
         "answer": "27", "options": ["27", "108", "17", "36"],
         "hint": "Set the first two numbers in the same ratio as the third and the unknown.",
         "explanation": "4:9 = 12:x, so x = 9 x 12 / 4 = 27. 108 multiplies without dividing by 4, "
                        "and 17 adds the step from 4 to 9 onto 12."},
        {"text": "If a:b = 3:4, what is (2a + b):(a + 2b)?",
         "answer": "10:11", "options": ["10:11", "3:4", "11:10", "5:6"],
         "hint": "Put in numbers for a and b that keep their ratio, then work out each side.",
         "explanation": "Take a = 3 and b = 4: 2a + b = 10 and a + 2b = 11. 11:10 swaps the two "
                        "expressions."},

        # Averages
        {"text": "The average of 5 numbers is 24. One number is removed and the average of the "
                 "other four is 22. What number was removed?",
         "answer": "32", "options": ["32", "2", "46", "22"],
         "hint": "Turn each average into a total.",
         "explanation": "The total falls from 5 x 24 = 120 to 4 x 22 = 88, so the number was 32. "
                        "2 is the change in the average, and 46 adds the two averages."},
        {"text": "The average weight of 9 people is 60 kg. A person weighing 80 kg joins them. "
                 "What is the new average weight?",
         "answer": "62 kg", "options": ["62 kg", "70 kg", "61 kg", "68 kg"],
         "hint": "Find the total weight before and after, then divide by the new number of "
                 "people.",
         "explanation": "The total goes from 540 to 620 kg over 10 people: 62 kg. 70 kg averages "
                        "60 and 80 as if each counted once."},
        {"text": "A batsman's average over 10 innings is 40. How many runs must he score in the "
                 "11th innings to raise his average to 42?",
         "answer": "62", "options": ["62", "42", "44", "52"],
         "hint": "Work out the total he needs after the next innings and the total he has now.",
         "explanation": "He needs 11 x 42 = 462 in all and has 400, so 62. 42 forgets that the "
                        "earlier innings must be lifted too, and 52 lifts only ten of them."},
        {"text": "The average of A, B and C is 30. The average of A and B is 25. What is C?",
         "answer": "40", "options": ["40", "5", "35", "55"],
         "hint": "Turn both averages into totals before comparing them.",
         "explanation": "A + B + C = 90 and A + B = 50, so C = 40. 5 subtracts the averages "
                        "instead of the totals, and 55 adds them."},
        {"text": "A family's average monthly spending is Rs 12,000 for January to March and "
                 "Rs 15,000 for April and May. What is the average for the five months?",
         "answer": "Rs 13,200", "options": ["Rs 13,200", "Rs 13,500", "Rs 13,800", "Rs 27,000"],
         "hint": "Find the total spending for each period before averaging.",
         "explanation": "36,000 + 30,000 = 66,000 over 5 months: 13,200. Rs 13,500 averages the "
                        "two averages, though the first covers three months, and Rs 13,800 swaps "
                        "the number of months."},
        {"text": "The average of 6 numbers is 15. Each number is multiplied by 3 and then 2 is "
                 "added to it. What is the new average?",
         "answer": "47", "options": ["47", "45", "51", "17"],
         "hint": "Whatever is done to every number is done to the average.",
         "explanation": "15 x 3 + 2 = 47. 45 forgets the 2, 51 adds before multiplying, and 17 "
                        "forgets the multiplying."},
        {"text": "The average age of 30 students is 14. When the teacher's age is included, the "
                 "average becomes 15. How old is the teacher?",
         "answer": "45", "options": ["45", "15", "29", "44"],
         "hint": "Turn each average into a total age.",
         "explanation": "31 people x 15 = 465 against 30 x 14 = 420, so the teacher is 45. 15 is "
                        "the new average itself, and 44 multiplies the new average by 30 instead "
                        "of 31."},

        # Speed, distance and time
        {"text": "Two cars start at the same time from towns 300 km apart and drive towards each "
                 "other at 40 km/h and 60 km/h. After how long do they meet?",
         "answer": "3 hours", "options": ["3 hours", "15 hours", "5 hours", "6 hours"],
         "hint": "When two objects move towards each other, the gap closes at both speeds "
                 "together.",
         "explanation": "Together they close 40 + 60 = 100 km each hour, so 300 km takes 3 hours. "
                        "15 hours subtracts the speeds, which is for the same direction, and "
                        "5 hours uses the faster car alone."},
        {"text": "A train 240 m long passes a signal pole in 12 seconds. What is its speed in "
                 "km/h?",
         "answer": "72 km/h", "options": ["72 km/h", "20 km/h", "60 km/h", "80 km/h"],
         "hint": "Find the speed in metres per second, then convert.",
         "explanation": "240 / 12 = 20 m/s, and 20 x 18/5 = 72 km/h. 20 km/h forgets to convert "
                        "from metres per second."},
        {"text": "A train 150 m long runs at 54 km/h. How long does it take to cross a platform "
                 "300 m long?",
         "answer": "30 s", "options": ["30 s", "20 s", "10 s", "8 s"],
         "hint": "The train has to cover its own length as well as the platform's, in metres "
                 "per second.",
         "explanation": "It covers 450 m at 54 km/h = 15 m/s: 30 s. 20 s leaves out the train's "
                        "own length, 10 s counts only the train, and 8 s divides by 54 without "
                        "converting."},
        {"text": "Walking at 4 km/h, a man reaches the station in 45 minutes. How long would he "
                 "take at 6 km/h?",
         "answer": "30 minutes", "options": ["30 minutes", "40 minutes", "60 minutes", "20 minutes"],
         "hint": "Find how far the station is first.",
         "explanation": "Three quarters of an hour at 4 km/h is 3 km, and 3 km at 6 km/h takes "
                        "half an hour. 60 minutes scales the time up instead of down."},
        {"text": "A cyclist covers 36 km in 2 hours 15 minutes. What is his speed?",
         "answer": "16 km/h", "options": ["16 km/h", "18 km/h", "15 km/h", "12 km/h"],
         "hint": "Write the time as hours before dividing.",
         "explanation": "2 hours 15 minutes is 2.25 hours, and 36 / 2.25 = 16 km/h. 18 km/h "
                        "ignores the 15 minutes."},
        {"text": "A car covers a journey in 6 hours at 50 km/h. At what speed must it go to cover "
                 "the same journey in 5 hours?",
         "answer": "60 km/h", "options": ["60 km/h", "55 km/h", "70 km/h", "65 km/h"],
         "hint": "Find the length of the journey first.",
         "explanation": "The journey is 6 x 50 = 300 km, and 300 / 5 = 60 km/h. 55 km/h adds 5 "
                        "for the hour saved."},
        {"text": "A boat goes 24 km downstream in 2 hours. The stream flows at 2 km/h. What is "
                 "the boat's speed in still water?",
         "answer": "10 km/h", "options": ["10 km/h", "12 km/h", "14 km/h", "8 km/h"],
         "hint": "Find the downstream speed, then remember what it includes.",
         "explanation": "The downstream speed is 24 / 2 = 12 km/h, which includes the stream's 2, "
                        "so the boat does 10 km/h. 12 km/h forgets the stream, and 14 km/h adds "
                        "it instead of taking it off."},

        # Time and work
        {"text": "12 workers can build a wall in 10 days. How long would 15 workers take?",
         "answer": "8 days", "options": ["8 days", "13 days", "7 days", "15 days"],
         "hint": "Find the total work in worker-days first.",
         "explanation": "The wall takes 12 x 10 = 120 worker-days, and 120 / 15 = 8 days. 7 days "
                        "takes off one day per extra worker, and 13 days adds them."},
        {"text": "A can do a job in 15 days. He works on it for 6 days and then leaves. What "
                 "fraction of the job is left?",
         "answer": "3/5", "options": ["3/5", "2/5", "1/3", "1/2"],
         "hint": "Work out what part of the job one day covers, then the part done.",
         "explanation": "Each day does 1/15, so 6 days do 6/15 = 2/5 and 3/5 is left. 2/5 is the "
                        "part done."},
        {"text": "A takes 18 days to do a job. B works 50% faster than A. How long does B take "
                 "to do the job alone?",
         "answer": "12 days", "options": ["12 days", "27 days", "9 days", "15 days"],
         "hint": "Faster work means fewer days in the same proportion.",
         "explanation": "B does 1.5 times A's daily work, so B takes 18 / 1.5 = 12 days. 27 days "
                        "multiplies instead of dividing, and 9 days treats 50% faster as twice "
                        "as fast."},
        {"text": "8 people can finish a job in 12 days working 6 hours a day. How many days will "
                 "6 people take working 8 hours a day?",
         "answer": "12 days", "options": ["12 days", "16 days", "9 days", "8 days"],
         "hint": "Find the total work in person-hours first.",
         "explanation": "The job takes 8 x 12 x 6 = 576 person-hours, and 6 people x 8 hours give "
                        "48 a day: 12 days. 16 days forgets the longer working day, and 9 days "
                        "forgets the smaller team."},
        {"text": "A can finish a job in 12 days. He works for 4 days, and then B finishes the "
                 "rest in 10 days. How long would B take to do the whole job alone?",
         "answer": "15 days", "options": ["15 days", "10 days", "20 days", "30 days"],
         "hint": "Work out what part A did, then what part B did in the days given.",
         "explanation": "A's 4 days do 4/12 = 1/3, so B does 2/3 in 10 days and the whole in 15. "
                        "30 days divides by the part A did."},
        {"text": "5 machines make 400 bolts in 8 hours. How many bolts do 8 machines make in "
                 "5 hours?",
         "answer": "400", "options": ["400", "640", "250", "1,024"],
         "hint": "Find how many bolts one machine makes in one hour.",
         "explanation": "One machine makes 400 / (5 x 8) = 10 bolts an hour, and 8 machines for "
                        "5 hours make 10 x 40 = 400. 640 scales up for the extra machines but "
                        "forgets the shorter time, and 250 does the reverse."},
        {"text": "15 workers can finish a job in 12 days. After 4 days, 5 of them leave. How many "
                 "more days will the rest take to finish?",
         "answer": "12 days", "options": ["12 days", "8 days", "18 days", "10 days"],
         "hint": "Find the work left in worker-days after the first stretch.",
         "explanation": "After 4 days, 15 x 8 = 120 worker-days remain, and 10 workers need 12 "
                        "days for them. 8 days is what the full team still needed, and 18 days "
                        "gives the whole job to the 10 who stayed."},

        # Mixtures
        {"text": "40 litres of a mixture hold milk and water in the ratio 3:1. How much water "
                 "must be added to make the ratio 3:2?",
         "answer": "10 litres", "options": ["10 litres", "20 litres", "5 litres", "15 litres"],
         "hint": "Find how much milk and water there are now; the milk does not change.",
         "explanation": "There are 30 litres of milk and 10 of water. 3:2 needs 20 of water for "
                        "30 of milk, so add 10. 20 litres is the water needed in all, not the "
                        "amount to add."},
        {"text": "A 60-litre mixture is 20% alcohol. 15 litres of water are added. What "
                 "percentage of the new mixture is alcohol?",
         "answer": "16%", "options": ["16%", "12%", "5%", "20%"],
         "hint": "The amount of alcohol stays the same; only the total changes.",
         "explanation": "12 litres of alcohol in 75 litres is 16%. 5% takes the 15 litres off the "
                        "percentage, and 20% forgets the water was added."},
        {"text": "Rice at Rs 40 a kg and rice at Rs 60 a kg are mixed in the ratio 3:2. What is "
                 "the price of the mixture per kg?",
         "answer": "Rs 48", "options": ["Rs 48", "Rs 50", "Rs 52", "Rs 44"],
         "hint": "Find the cost of a batch made in the given ratio, then divide by its weight.",
         "explanation": "3 kg at 40 and 2 kg at 60 cost 240 for 5 kg: Rs 48 a kg. Rs 50 ignores "
                        "the ratio, and Rs 52 swaps it."},
        {"text": "60 litres of salt water are 10% salt. 20 litres of water evaporate. What "
                 "percentage of the remaining liquid is salt?",
         "answer": "15%", "options": ["15%", "10%", "20%", "30%"],
         "hint": "The salt stays behind when the water evaporates.",
         "explanation": "The 6 litres of salt now sit in 40 litres: 15%. 10% forgets that water "
                        "left, 30% divides the salt by the water that left, and 20% adds 10 "
                        "points."},
        {"text": "In what ratio must tea at Rs 120 a kg be mixed with tea at Rs 180 a kg to get "
                 "a blend worth Rs 160 a kg?",
         "answer": "1:2", "options": ["1:2", "2:1", "2:3", "3:4"],
         "hint": "Compare how far each price is from the blend's price.",
         "explanation": "(180 - 160) : (160 - 120) = 20 : 40 = 1 : 2, cheaper to dearer. 2:1 puts "
                        "the differences the wrong way round."},
        {"text": "A 25-litre can holds milk and water in the ratio 4:1. 5 litres of the mixture "
                 "are taken out and replaced with water. What is the ratio of milk to water "
                 "now?",
         "answer": "16:9", "options": ["16:9", "3:2", "4:1", "16:5"],
         "hint": "The mixture taken out holds milk and water in the same ratio as the can.",
         "explanation": "The 5 litres removed hold 4 of milk and 1 of water, leaving 16 and 4; "
                        "adding 5 of water makes 16:9. 3:2 takes all 5 litres out of the milk, "
                        "and 16:5 forgets the water added."},

        # Partnership
        {"text": "A invests Rs 20,000 for 12 months and B invests Rs 30,000 for 6 months. Out of "
                 "a profit of Rs 14,000, what is A's share?",
         "answer": "Rs 8,000", "options": ["Rs 8,000", "Rs 5,600", "Rs 6,000", "Rs 7,000"],
         "hint": "Shares follow money multiplied by the months it was invested.",
         "explanation": "20,000 x 12 against 30,000 x 6 is 4:3, so A gets 4/7 of 14,000 = 8,000. "
                        "Rs 5,600 shares by money alone and ignores the months."},
        {"text": "A starts a business with Rs 40,000. B joins 4 months later with Rs 60,000. At "
                 "the end of the year the profit is Rs 34,000. What is B's share?",
         "answer": "Rs 17,000", "options": ["Rs 17,000", "Rs 20,400", "Rs 13,600", "Rs 18,000"],
         "hint": "Multiply each person's money by the months it was in the business.",
         "explanation": "A's 40,000 for 12 months equals B's 60,000 for 8 months, so they share "
                        "equally: 17,000 each. Rs 20,400 shares by money alone."},
        {"text": "A invests Rs 15,000 for 8 months. How much must B invest for 6 months for the "
                 "two to share the profit equally?",
         "answer": "Rs 20,000", "options": ["Rs 20,000", "Rs 11,250", "Rs 15,000", "Rs 18,000"],
         "hint": "Equal shares need equal money multiplied by months.",
         "explanation": "15,000 x 8 = 120,000, so B needs 120,000 / 6 = 20,000. Rs 11,250 sets the "
                        "proportion upside down."},
        {"text": "A, B and C put Rs 2,000, Rs 3,000 and Rs 5,000 into a business for a year. C's "
                 "share of the profit is Rs 1,500. What is the total profit?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 7,500", "Rs 4,500", "Rs 6,000"],
         "hint": "Work out what fraction of all the money C put in.",
         "explanation": "C put in 5,000 of the 10,000, half, so his Rs 1,500 is half the profit: "
                        "Rs 3,000. Rs 7,500 multiplies by C's 5 parts instead of scaling to all "
                        "10."},
    ],
}
