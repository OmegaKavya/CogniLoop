"""Hand-written easy practice questions for Quantitative Aptitude.

An easy practice quiz on this topic is drawn from here instead of being
written by the model. The model ignores the list of things too easy to
write, producing one-step items the prompt forbids (a unit conversion, the
average of three numbers, 15% of a sum, distance from speed and time), and
rewrites earlier questions with new numbers, so a high score can be recall of
the feedback just read.

Easy here means two steps by the standard method, no trick: a learner who has
studied the topic gets it after a little thought. There are 200 questions,
20 in each of ten groups, enough for 25 eight-question quizzes before a learner
sees a repeat. Each wrong option is what a named slip produces, and the
explanation names at least two of them.

Only the experimental group is ever served easy practice (control practises
at medium), so none of these is a kind used in the starting and check
quizzes (backend/quiz/probe_sets.py): no discount followed by tax, no ratio
with its difference given, no rise followed by a fall, no round trip or
multi-leg average speed, no time for one worker from the pair's time, no
original value recovered from a value after a percentage change, no rigged
scale, no stops, no worker joining on set days, no train passing a moving
person or another train. Nothing outside the topic's areas either: geometry
questions (areas, tiling) were taken out.

Every answer is recomputed in tests/test_easy_pool.py, every hint names a
method and never the answer or working digits, and no option is a decimal or
an unreduced fraction/ratio, so the format never gives an answer away.
"""

EASY_POOL = {
    "qa": [
        # Simple interest (20)
        {"text": "A sum earns Rs 600 at 5% simple interest a year over 4 years. What is the sum?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 12,000", "Rs 2,400", "Rs 1,500"],
         "hint": "Find the interest for one year first, then the sum that earns it at this rate.",
         "explanation": "600 / 4 = 150 a year, and 150 is 5% of 3,000. Rs 12,000 divides by 5% "
                        "without first dividing by the 4 years, and Rs 2,400 multiplies 600 by 4."},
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
         "explanation": "1,200 / 5 = 240 a year, and 240 / 4,000 = 6%. 30% takes all five years' "
                        "interest as one year's rate, and 5% uses a 6-year divisor."},
        {"text": "Rs 2,500 is lent at 8% simple interest a year. In how many years will it earn "
                 "Rs 800 in interest?",
         "answer": "4 years", "options": ["4 years", "8 years", "2 years", "5 years"],
         "hint": "Work out one year's interest, then count how many years make up the total.",
         "explanation": "8% of 2,500 is 200 a year, and 800 / 200 = 4 years. 8 years assumes 4% "
                        "interest a year, and 2 years assumes Rs 400 a year."},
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
        {"text": "Rs 4,000 grows to Rs 5,000 in 5 years at simple interest. What is the annual "
                 "rate?",
         "answer": "5%", "options": ["5%", "25%", "4%", "20%"],
         "hint": "Subtract the principal from the final amount to find the interest earned first.",
         "explanation": "Interest over 5 years is 5,000 - 4,000 = 1,000, or 200 a year, which is "
                        "200 / 4,000 = 5%. 25% skips dividing by 5 years, and 4% divides 200 by "
                        "the final Rs 5,000."},
        {"text": "At 5% simple interest a year, in how many years will Rs 4,000 grow to Rs 4,800?",
         "answer": "4 years", "options": ["4 years", "24 years", "2 years", "5 years"],
         "hint": "Find how much interest must be earned in rupees, then divide by one year's "
                 "interest.",
         "explanation": "The interest needed is 4,800 - 4,000 = Rs 800, and 5% of 4,000 is Rs 200 "
                        "a year, so 800 / 200 = 4 years. 24 years divides the whole 4,800 by 200, "
                        "and 2 years uses 10%."},
        {"text": "Rs 12,000 is borrowed for 9 months at 8% simple interest a year. What is the "
                 "total amount payable at the end?",
         "answer": "Rs 12,720", "options": ["Rs 12,720", "Rs 12,960", "Rs 720", "Rs 12,640"],
         "hint": "Turn the months into a fraction of a year to find the interest, then add the "
                 "sum borrowed.",
         "explanation": "One year's interest is 960, so 9 months (3/4 year) adds 720 for Rs 12,720 "
                        "total. Rs 12,960 charges a full year's interest, and Rs 720 forgets the "
                        "principal."},
        {"text": "How much simple interest accrues on Rs 9,000 over 8 months at an annual rate of "
                 "10%?",
         "answer": "Rs 600", "options": ["Rs 600", "Rs 900", "Rs 720", "Rs 450"],
         "hint": "Find a full year's interest first, then scale it to the fraction of a year.",
         "explanation": "10% of 9,000 is 900 a year, so 8/12 = 2/3 of a year earns Rs 600. Rs 900 "
                        "uses a full year, Rs 720 treats 8 months as 0.8 year, and Rs 450 uses "
                        "half a year."},
        {"text": "An amount placed for 9 months at 8% annual simple interest earns Rs 540. "
                 "Find the amount invested.",
         "answer": "Rs 9,000", "options": ["Rs 9,000", "Rs 6,750", "Rs 6,000", "Rs 7,200"],
         "hint": "Scale the interest up to a full year before dividing by the annual rate.",
         "explanation": "9 months is 3/4 of a year, so a full year's interest is 540 x 4/3 = "
                        "720, and 720 / 8% = Rs 9,000. Rs 6,750 divides 540 by 8% directly, "
                        "and Rs 6,000 divides by 9% instead of 8%."},
        {"text": "Meera puts Rs 4,000 at 6% simple interest and Rs 3,000 at 5% a year. How much "
                 "total interest does she earn in 2 years?",
         "answer": "Rs 780", "options": ["Rs 780", "Rs 390", "Rs 840", "Rs 700"],
         "hint": "Find one year's interest from both deposits combined, then multiply by the years.",
         "explanation": "One year gives 240 + 150 = 390, so 2 years give Rs 780. Rs 390 counts only "
                        "1 year, Rs 840 uses 6% on both sums, and Rs 700 uses 5% on both."},
        {"text": "Bank P pays 8% simple interest a year and Bank Q pays 5%. Over 3 years on "
                 "Rs 5,000, how much extra interest does Bank P pay?",
         "answer": "Rs 450", "options": ["Rs 450", "Rs 150", "Rs 1,200", "Rs 750"],
         "hint": "Take the difference between the two annual rates over the full term.",
         "explanation": "Bank P pays 3% extra per year, 9% over 3 years: 9% of 5,000 = Rs 450. "
                        "Rs 150 is for 1 year only, Rs 1,200 is Bank P's whole interest, and "
                        "Rs 750 is Bank Q's."},
        {"text": "At 9% simple interest a year, how many months does Rs 4,000 take to earn Rs 270?",
         "answer": "9 months", "options": ["9 months", "6 months", "12 months", "8 months"],
         "hint": "Work out one full year's interest first, then find what fraction of it was "
                 "earned.",
         "explanation": "One full year earns 9% of 4,000 = Rs 360, so 270 is 270/360 = 3/4 year = "
                        "9 months. 12 months earns Rs 360, and 6 months earns Rs 180."},
        {"text": "Find the simple interest on Rs 7,500 at 9% a year for 1 year and 4 months.",
         "answer": "Rs 900", "options": ["Rs 900", "Rs 675", "Rs 945", "Rs 1,350"],
         "hint": "Convert the whole duration into years, then apply the annual interest.",
         "explanation": "1 year 4 months is 4/3 years; 9% of 7,500 is 675 a year, and 675 x 4/3 = "
                        "Rs 900. Rs 675 counts 1 year only, and Rs 945 treats 1 year 4 months as "
                        "1.4 years."},
        {"text": "A sum earns simple interest equal to half of itself in 10 years. What is "
                 "the annual rate of interest?",
         "answer": "5%", "options": ["5%", "50%", "10%", "2%"],
         "hint": "Divide the total percentage gained by the number of years.",
         "explanation": "Interest equal to half the sum is 50% over 10 years, so 5% a year. "
                        "50% forgets to divide by the 10 years, and 10% treats the sum as "
                        "doubling."},
        {"text": "A fixed deposit of Rs 12,000 pays Rs 1,080 in simple interest after 18 months. "
                 "Calculate the yearly interest rate.",
         "answer": "6%", "options": ["6%", "9%", "5%", "12%"],
         "hint": "Convert the months to years to get one year's interest before dividing by the "
                 "sum.",
         "explanation": "18 months is 1.5 years, so one year's interest is 1,080 / 1.5 = 720, and "
                        "720 / 12,000 = 6%. 9% treats 1,080 as 1 year's interest, and 5% reads 18 "
                        "months as 1.8 years."},
        {"text": "A shopkeeper borrows Rs 6,000 at 10% simple interest a year and clears the loan "
                 "after 2 years by paying Rs 5,000 in cash plus a bicycle. What is the bicycle "
                 "worth?",
         "answer": "Rs 2,200", "options": ["Rs 2,200", "Rs 1,600", "Rs 1,000", "Rs 1,200"],
         "hint": "Find the total due with interest first, then subtract the cash paid.",
         "explanation": "2 years' interest is 1,200, so total due is 7,200 and the bicycle covers "
                        "7,200 - 5,000 = Rs 2,200. Rs 1,600 counts 1 year's interest, Rs 1,000 "
                        "ignores interest, and Rs 1,200 is interest alone."},
        {"text": "Tara deposits Rs 4,500 at 8% simple interest a year for 2 years, then buys a "
                 "desk costing Rs 3,000 from the maturity amount. How much money does she have "
                 "left?",
         "answer": "Rs 2,220", "options": ["Rs 2,220", "Rs 1,860", "Rs 1,500", "Rs 2,580"],
         "hint": "Work out the maturity amount including both years' interest before subtracting "
                 "the purchase.",
         "explanation": "8% of 4,500 is 360 a year, or 720 over 2 years, giving 5,220 - 3,000 = "
                        "Rs 2,220. Rs 1,860 adds only 1 year's interest, and Rs 1,500 omits "
                        "interest."},

        # Percentages (20)
        {"text": "30% of a number is 54. What is 45% of the same number?",
         "answer": "81", "options": ["81", "69", "90", "63"],
         "hint": "Find the whole number from the part you know, then take the new percentage.",
         "explanation": "54 / 0.3 = 180, and 45% of 180 is 81. 69 adds 15 directly to 54 as if "
                        "percentage points were units, and 90 takes 50% of 180."},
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
        {"text": "What percentage of 4 hours is 36 minutes?",
         "answer": "15%", "options": ["15%", "9%", "36%", "20%"],
         "hint": "Convert both times into the same unit before finding the percentage.",
         "explanation": "4 hours is 240 minutes, and 36 / 240 = 15%. 9% treats each hour as "
                        "100 minutes (36 / 400), and 36% compares 36 minutes with 100 without"
                        " converting."},
        {"text": "What percentage of 5 kg is 350 g?",
         "answer": "7%", "options": ["7%", "70%", "35%", "14%"],
         "hint": "Turn the weight in kilograms into grams first, then form the percentage.",
         "explanation": "5 kg is 5,000 g, and 350 / 5,000 = 7%. 70% converts 1 kg as 100 g, and "
                        "35% uses 1,000 g instead of 5,000 g."},
        {"text": "What percentage of Rs 8 is 120 paise?",
         "answer": "15%", "options": ["15%", "12%", "20%", "8%"],
         "hint": "Convert rupees to paise before comparing the two amounts.",
         "explanation": "Rs 8 is 800 paise, so 120 / 800 = 15%. 12% divides by 10 instead of 8, "
                        "and 20% uses 600 paise."},
        {"text": "Monthly bus ridership dropped from 2,500 to 2,000 passengers. By what "
                 "percentage did ridership drop?",
         "answer": "20%", "options": ["20%", "25%", "16%", "30%"],
         "hint": "Divide the drop by the original number before the decline.",
         "explanation": "Ridership fell by 500 from the original 2,500: 500 / 2,500 = 20%. 25% "
                        "divides 500 by the new 2,000, and 16% uses 2,500 - 2,100."},
        {"text": "Ravi spends 25% of his pay on rent and 40% on food, saving the remaining Rs"
                 " 8,400. What is his monthly pay?",
         "answer": "Rs 24,000", "options": ["Rs 24,000", "Rs 33,600", "Rs 21,000", "Rs 15,600"],
         "hint": "Find what percentage of his pay is saved after subtracting both expenses.",
         "explanation": "Rent and food take 65%, so Rs 8,400 is the other 35% and his pay is "
                        "Rs 24,000. Rs 33,600 divides by rent's 25%, Rs 21,000 by food's 40%,"
                        " and Rs 15,600 is his total spending."},
        {"text": "In a college exam, 24 of 40 students passed in Section A and 48 of 60 passed "
                 "in Section B. What percentage of both sections combined passed?",
         "answer": "72%", "options": ["72%", "70%", "60%", "80%"],
         "hint": "Add the passing counts and total student counts across both sections first.",
         "explanation": "Total passes = 72 out of 100 students = 72%. 70% averages Section A's "
                        "60% and Section B's 80% without weighting the class sizes."},
        {"text": "An exam requires 30% to pass. Priya scores 165 marks and beats the pass "
                 "mark by 45 marks. What are the maximum marks?",
         "answer": "400", "options": ["400", "550", "700", "450"],
         "hint": "Subtract the extra marks above pass to find the pass mark first.",
         "explanation": "The pass mark is 165 - 45 = 120, which is 30% of 400. 550 treats 165"
                        " as the pass mark, and 700 adds the 45 instead of subtracting it."},
        {"text": "An exam has a maximum of 600 marks with a pass threshold of 45%. A student has "
                 "230 marks. How many extra marks does she need to reach the pass mark?",
         "answer": "40", "options": ["40", "270", "70", "45"],
         "hint": "Calculate the required pass mark from the maximum first, then compare with the "
                 "current score.",
         "explanation": "The pass mark is 45% of 600 = 270, so she needs 270 - 230 = 40 marks. "
                        "270 is the pass mark itself, and 70 uses 50% instead of 45%."},
        {"text": "A shop sold 240 shirts in March and 25% more in April. How many shirts did "
                 "it sell in March and April combined?",
         "answer": "540", "options": ["540", "300", "480", "600"],
         "hint": "Work out April's sales from March's, then add the two months.",
         "explanation": "April's sales are 240 x 1.25 = 300, so the two months total 540. 300"
                        " is April alone, and 480 counts March twice and forgets the "
                        "increase."},
        {"text": "In a school of 800 pupils, 25% are in the sports club, and 30% of the club "
                 "play chess. How many club members do not play chess?",
         "answer": "140", "options": ["140", "60", "560", "200"],
         "hint": "Find the club size first, then take the percentage that do not play chess.",
         "explanation": "25% of 800 is 200 club members; 70% of 200 = 140 do not play chess. "
                        "60 is the chess players, and 560 takes 70% of the whole school."},
        {"text": "A tank holds 450 litres. A leak drains 20% of the water, and then 60 litres"
                 " are added. How much water is in the tank now?",
         "answer": "420 litres", "options": ["420 litres", "360 litres", "490 litres", "300 litres"],
         "hint": "Work out the water lost as a share of the full tank, then account for what "
                 "is added.",
         "explanation": "20% of 450 is 90, leaving 360, and adding 60 makes 420. 360 litres "
                        "forgets the water added, 490 litres takes off 20 litres instead of "
                        "20%, and 300 litres subtracts the 60."},
        {"text": "A library collection grows from 1,200 books to 2,400 books. What is the "
                 "percentage growth?",
         "answer": "100%", "options": ["100%", "50%", "200%", "120%"],
         "hint": "Compare the added books with the size of the collection at the start.",
         "explanation": "The collection added 1,200 books on a start of 1,200, a growth of "
                        "100%. 50% divides by the final 2,400 books, and 200% compares the "
                        "final total with the start."},
        {"text": "A crate holds 250 apples. 12% are bruised and unusable, and 20% of the good "
                 "apples go to a bakery. How many apples go to the bakery?",
         "answer": "44", "options": ["44", "50", "30", "176"],
         "hint": "Remove the bruised apples first before taking the bakery's share.",
         "explanation": "12% of 250 = 30 bruised, leaving 220 good apples; 20% of 220 = 44. "
                        "50 takes 20% of all 250, and 30 is the bruised count."},

        # Profit and loss (20)
        {"text": "A shopkeeper buys 20 pens for Rs 200 and sells each pen for Rs 12. What is his "
                 "profit percentage?",
         "answer": "20%", "options": ["20%", "2%", "10%", "25%"],
         "hint": "Find the cost of one pen, then compare the profit on one pen with that cost.",
         "explanation": "Each pen costs 200 / 20 = Rs 10, so Rs 2 profit on Rs 10 is 20%. 2% "
                        "reads the Rs 2 profit as a percentage, and 10% divides Rs 2 by 20 pens."},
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
                        "is 25%. 20% takes the profit over the selling price, and 2% treats "
                        "Rs 2 profit as 2%."},
        {"text": "By selling a bag for Rs 1,000, a shopkeeper makes a profit of Rs 200. What is "
                 "his profit percentage?",
         "answer": "25%", "options": ["25%", "20%", "30%", "15%"],
         "hint": "Find the cost price first; profit is a percentage of it.",
         "explanation": "The cost is 1,000 - 200 = 800, and 200 on 800 is 25%. 20% takes the "
                        "profit over the selling price, and 15% guesses off-rate."},
        {"text": "A man buys a cycle for Rs 2,400 and sells it at a profit of 12.5%. For how "
                 "much does he sell it?",
         "answer": "Rs 2,700", "options": ["Rs 2,700", "Rs 300", "Rs 2,100", "Rs 2,640"],
         "hint": "Work out the profit in rupees, then add it to the cost.",
         "explanation": "12.5% is an eighth, so the profit is 2,400 / 8 = 300 and he sells at "
                        "2,700. Rs 300 is the profit alone, Rs 2,100 subtracts it, and Rs 2,640 "
                        "uses 10%."},
        {"text": "A vendor buys 12 dozen eggs at Rs 50 a dozen. Two dozen break, and he sells "
                 "the good 10 dozen at Rs 66 a dozen. What is his profit percentage?",
         "answer": "10%", "options": ["10%", "32%", "60%", "12%"],
         "hint": "Find total money spent and total money received across all eggs.",
         "explanation": "Total cost is 12 x 50 = Rs 600 and sales are 10 x 66 = Rs 660, so 60 / "
                        "600 = 10%. 32% compares 50 and 66 per dozen while ignoring broken eggs, "
                        "and 60% reads Rs 60 as a percentage."},
        {"text": "A trader buys 5 bottles for Rs 450 and sells each bottle for Rs 72. What is his "
                 "loss percentage?",
         "answer": "20%", "options": ["20%", "25%", "18%", "10%"],
         "hint": "Find the cost of one bottle first, then compare the loss per bottle to its cost.",
         "explanation": "Each bottle costs 450 / 5 = Rs 90 and sells for Rs 72, a loss of Rs 18 "
                        "on 90 = 20%. 25% divides 18 by the selling price 72, and 18% states "
                        "the rupee loss."},
        {"text": "A shopkeeper buys 40 notebooks for Rs 800. At what price must he sell each "
                 "notebook to earn a 15% profit?",
         "answer": "Rs 23", "options": ["Rs 23", "Rs 35", "Rs 17", "Rs 22"],
         "hint": "Find the cost of one notebook, then add the profit percentage to it.",
         "explanation": "Each notebook costs 800 / 40 = Rs 20, and 15% of 20 is Rs 3, giving "
                        "Rs 23. Rs 35 adds 15 rupees directly, and Rs 17 takes a 15% loss."},
        {"text": "A bike bought for Rs 10,000 needs Rs 2,000 in repairs and is then sold for "
                 "Rs 9,000. What is the loss percentage?",
         "answer": "25%", "options": ["25%", "10%", "30%", "20%"],
         "hint": "Add the repair expense to the purchase price before calculating the loss.",
         "explanation": "The total cost is 10,000 + 2,000 = 12,000, so selling at 9,000 loses"
                        " 3,000, which is 25% of 12,000. 10% leaves out the repairs, and 30% "
                        "takes the loss over the purchase price alone."},
        {"text": "By selling a watch for Rs 800, a trader suffers a loss of Rs 200. What is his "
                 "loss percentage?",
         "answer": "20%", "options": ["20%", "25%", "10%", "15%"],
         "hint": "Recover the original cost price first, then divide the loss by that cost.",
         "explanation": "The cost price was 800 + 200 = 1,000, so the loss is 200 / 1,000 = 20%. "
                        "25% divides 200 by the selling price 800, and 10% uses half the rate."},
        {"text": "A dealer buys a table for Rs 3,000 and a chair for Rs 2,000. He sells the "
                 "table at a 20% profit and the chair at a 10% profit. What is his total profit in "
                 "rupees?",
         "answer": "Rs 800", "options": ["Rs 800", "Rs 1,500", "Rs 700", "Rs 900"],
         "hint": "Compute each item's rupee profit separately and add them.",
         "explanation": "Profit is 20% of 3,000 = 600 plus 10% of 2,000 = 200, giving Rs 800. "
                        "Rs 1,500 adds the rates to 30% of 5,000, and Rs 700 swaps the rates."},
        {"text": "A dealer buys item A for Rs 400 and item B for Rs 600. He sells A for Rs 480 "
                 "and B for Rs 660. What is his overall profit percentage?",
         "answer": "14%", "options": ["14%", "15%", "30%", "10%"],
         "hint": "Combine total cost and total profit across both items before converting to a "
                 "percentage.",
         "explanation": "Total cost is 1,000 and total profit is 80 + 60 = 140, which is 14%. 15% "
                        "averages A's 20% and B's 10% equally, and 30% adds both percentages."},
        {"text": "A wall clock costing Rs 720 is sold at a profit of 25%. For how much is it sold?",
         "answer": "Rs 900", "options": ["Rs 900", "Rs 540", "Rs 745", "Rs 180"],
         "hint": "Find a quarter of the cost price as the profit, then add it to the cost.",
         "explanation": "25% of 720 is Rs 180 profit, so it sells for 720 + 180 = Rs 900. Rs 540 "
                        "subtracts the 25%, Rs 745 adds Rs 25 directly, and Rs 180 is the profit."},
        {"text": "A grocer mixes 10 kg of wheat bought at Rs 30 a kg with 10 kg bought at Rs 40 "
                 "a kg, and sells all 20 kg at Rs 42 a kg. What is his profit percentage?",
         "answer": "20%", "options": ["20%", "40%", "5%", "14%"],
         "hint": "Find total money spent and total money earned across the full batch.",
         "explanation": "Total cost is 300 + 400 = Rs 700 and sales are 20 x 42 = Rs 840, so gain "
                        "is 140 / 700 = 20%. 40% compares Rs 42 to Rs 30 alone, and 5% compares "
                        "it to Rs 40 alone."},
        {"text": "A stationer buys pencils at Rs 48 a dozen and sells them at Rs 5 each. What "
                 "is his profit percentage?",
         "answer": "25%", "options": ["25%", "20%", "12%", "4%"],
         "hint": "Find the cost of one pencil first, then compare with its selling price.",
         "explanation": "Each pencil costs 48 / 12 = Rs 4 and sells for Rs 5, a gain of 1/4 = "
                        "25%. 20% divides the Rs 1 profit by the selling price Rs 5, and 12% "
                        "reads a dozen as the rate."},
        {"text": "A craft stall buys a crate of 15 clay pots for Rs 300 and sells each pot "
                 "for Rs 16. Calculate the percentage loss.",
         "answer": "20%", "options": ["20%", "25%", "4%", "15%"],
         "hint": "Find the cost of a single pot and compare the loss with that cost.",
         "explanation": "Each pot costs 300 / 15 = Rs 20 and sells for Rs 16, losing 4 on 20 "
                        "= 20%. 25% divides 4 by the selling price 16, and 4% gives the rupee"
                        " loss."},
        {"text": "A carpenter spends Rs 1,200 on wood and Rs 300 on paint for a shelf, and wants "
                 "a 20% profit. For how much should he sell the shelf?",
         "answer": "Rs 1,800", "options": ["Rs 1,800", "Rs 1,440", "Rs 1,740", "Rs 300"],
         "hint": "Include both materials in the total cost before adding the profit percentage.",
         "explanation": "Total cost is 1,200 + 300 = Rs 1,500, and 20% profit adds Rs 300 for "
                        "Rs 1,800. Rs 1,440 applies 20% to the wood alone, and Rs 1,740 adds 20% "
                        "of 1,200 onto 1,500."},
        {"text": "A merchant sells a coat costing Rs 2,000 at a 15% profit and a hat costing "
                 "Rs 500 at a 20% loss. What is his net profit in rupees?",
         "answer": "Rs 200", "options": ["Rs 200", "Rs 400", "Rs 100", "Rs 300"],
         "hint": "Work out the profit on the coat and the loss on the hat separately, then take "
                 "the net result.",
         "explanation": "He gains 15% of 2,000 = Rs 300 on the coat and loses 20% of 500 = Rs 100 "
                        "on the hat, netting Rs 200. Rs 400 adds both amounts, and Rs 300 "
                        "ignores the hat loss."},
        {"text": "A baker buys muffins at 3 for Rs 24 and sells them at 2 for Rs 20. What is "
                 "his profit percentage?",
         "answer": "25%", "options": ["25%", "20%", "10%", "16%"],
         "hint": "Find the cost and selling price of a single muffin first.",
         "explanation": "Each muffin costs 24 / 3 = Rs 8 and sells for 20 / 2 = Rs 10: a gain of "
                        "Rs 2 on Rs 8 = 25%. 20% divides the Rs 2 gain by the selling price "
                        "Rs 10."},

        # Ratio and proportion (20)
        {"text": "Rs 1,800 is divided between A and B in the ratio 4:5. What is B's share?",
         "answer": "Rs 1,000", "options": ["Rs 1,000", "Rs 800", "Rs 360", "Rs 900"],
         "hint": "Find the value of one part from the total, then count B's parts.",
         "explanation": "9 parts make 1,800, so one part is 200 and B's 5 parts are 1,000. Rs 800 "
                        "is A's share, Rs 360 divides by 5 alone, and Rs 900 is an equal split."},
        {"text": "A:B = 2:3 and B:C = 4:5. What is A:C?",
         "answer": "8:15", "options": ["8:15", "2:5", "4:5", "3:4"],
         "hint": "Rewrite both ratios so that B has the same number of parts in each.",
         "explanation": "A:B = 8:12 and B:C = 12:15, so A:C = 8:15. 2:5 joins the outer terms "
                        "without matching B, and 3:4 reduces (2+4):(3+5)."},
        {"text": "If 6 kg of rice costs Rs 270, how much do 10 kg cost?",
         "answer": "Rs 450", "options": ["Rs 450", "Rs 162", "Rs 500", "Rs 315"],
         "hint": "Find the cost of one kilogram first.",
         "explanation": "One kg costs 270 / 6 = 45, so 10 kg cost 450. Rs 162 sets up the "
                        "proportion upside down, and Rs 315 adds the cost of one more "
                        "kilogram instead of four."},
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
                        "10 is his age now, and 20 adds 5 twice."},
        {"text": "The three angles of a triangle are in the ratio 2:3:4. How many degrees is the "
                 "largest angle?",
         "answer": "80 degrees",
         "options": ["80 degrees", "60 degrees", "40 degrees", "90 degrees"],
         "hint": "Use the total angle sum of any triangle and split it by the ratio parts.",
         "explanation": "The 9 parts add to 180 degrees, so one part is 20 and the largest angle "
                        "is 4 x 20 = 80 degrees. 60 degrees is the middle angle, and 40 degrees "
                        "the smallest."},
        {"text": "The length and width of a rectangle are in the ratio 3:2. Its width is 14 cm. "
                 "What is its perimeter?",
         "answer": "70 cm", "options": ["70 cm", "35 cm", "42 cm", "49 cm"],
         "hint": "Find the length from the ratio first, then add all four sides.",
         "explanation": "2 parts = 14 cm gives 1 part = 7 cm and length = 21 cm, so perimeter is "
                        "2 x (21 + 14) = 70 cm. 35 cm adds length and width once, and 42 cm "
                        "doubles the length."},
        {"text": "Rs 2,400 is shared among P, Q and R in the ratio 3:4:5. What is the difference "
                 "between R's share and P's share?",
         "answer": "Rs 400", "options": ["Rs 400", "Rs 1,000", "Rs 600", "Rs 200"],
         "hint": "Find the value of one ratio part from the total, then multiply by the part "
                 "difference.",
         "explanation": "12 parts equal 2,400, so one part is Rs 200 and R - P = 2 parts = "
                        "Rs 400. Rs 1,000 is R's share, Rs 600 is P's share, and Rs 200 is one "
                        "part."},
        {"text": "On a map with scale 1:25,000, what length in centimetres represents 5 km on the "
                 "ground?",
         "answer": "20 cm", "options": ["20 cm", "2 cm", "200 cm", "5 cm"],
         "hint": "Convert the real distance into centimetres first, then divide by the scale "
                 "factor.",
         "explanation": "5 km = 500,000 cm, and 500,000 / 25,000 = 20 cm. 2 cm and 200 cm miss a "
                        "power of ten in the unit conversion."},
        {"text": "In a school, the ratio of teachers to clerks is 3:4 and the ratio of clerks"
                 " to guards is 6:5. What is the ratio of teachers to guards?",
         "answer": "9:10", "options": ["9:10", "3:5", "10:9", "4:5"],
         "hint": "Scale both ratios so that the clerks take the same value in both, then "
                 "simplify.",
         "explanation": "Scaling gives teachers:clerks = 9:12 and clerks:guards = 12:10, so "
                        "teachers:guards = 9:10. 3:5 joins the outer terms without matching "
                        "the clerks, and 10:9 reverses the ratio."},
        {"text": "Two charities split a donation in the ratio 3:5. The smaller share is "
                 "Rs 1,500. What is the whole donation?",
         "answer": "Rs 4,000", "options": ["Rs 4,000", "Rs 2,500", "Rs 3,000", "Rs 500"],
         "hint": "Use the smaller share to find one part, then sum all parts.",
         "explanation": "3 parts = 1,500 gives 1 part = 500, so 8 parts = Rs 4,000. Rs 2,500 is "
                        "the larger share alone, and Rs 500 is one part."},
        {"text": "Squash is mixed from syrup and water in the ratio 1:6. How many litres of "
                 "syrup are needed to make 28 litres of drink?",
         "answer": "4 litres", "options": ["4 litres", "24 litres", "7 litres", "14 litres"],
         "hint": "Add the ratio parts for the whole drink before dividing the total volume.",
         "explanation": "The drink has 1 + 6 = 7 parts, so 1 part = 28 / 7 = 4 litres of syrup. "
                        "24 litres is the water needed, and 7 litres is the part count."},
        {"text": "A box holds red and blue marbles in the ratio 4:7. There are 44 red marbles. "
                 "How many marbles are in the box in all?",
         "answer": "121", "options": ["121", "77", "88", "63"],
         "hint": "Find the size of one part from the red marbles, then count all parts together.",
         "explanation": "4 parts = 44 gives 1 part = 11, so 11 parts total 11 x 11 = 121. 77 is "
                        "the blue marbles alone, and 88 doubles the red count."},
        {"text": "A car uses 15 litres of fuel to travel 240 km. At the same rate, how far can it "
                 "travel on 25 litres?",
         "answer": "400 km", "options": ["400 km", "144 km", "250 km", "360 km"],
         "hint": "Find the distance travelled per litre first, then scale to the new fuel amount.",
         "explanation": "240 / 15 = 16 km per litre, so 25 litres cover 25 x 16 = 400 km. "
                        "144 km sets the ratio upside down, and 250 km adds 10 directly to 240."},
        {"text": "There are 45 students in a club, with boys and girls in the ratio 4:5. If 5"
                 " boys join the club, what is the new ratio of boys to girls?",
         "answer": "1:1", "options": ["1:1", "4:5", "5:4", "9:5"],
         "hint": "Find how many boys and girls are in the club now, add the newcomers, and "
                 "simplify.",
         "explanation": "9 parts = 45 gives 20 boys and 25 girls; adding 5 boys makes 25:25 ="
                        " 1:1. 4:5 forgets the 5 new boys, and 5:4 flips the original ratio."},
        {"text": "A vertical pole 6 m tall casts a shadow 4 m long. At the same moment, how tall "
                 "is a tree whose shadow is 10 m long?",
         "answer": "15 m", "options": ["15 m", "12 m", "8 m", "24 m"],
         "hint": "Set up equal ratios of height to shadow length for both objects.",
         "explanation": "Height is 6/4 = 1.5 times the shadow, so 1.5 x 10 = 15 m. 12 m adds the "
                        "pole's 2 m excess onto 10 m, and 8 m subtracts it."},
        {"text": "On a trip, the ratio of petrol cost to toll cost is 7:2, and the tolls come"
                 " to Rs 360. What is the total cost of petrol and tolls?",
         "answer": "Rs 1,620", "options": ["Rs 1,620", "Rs 1,260", "Rs 2,520", "Rs 1,080"],
         "hint": "Find the value of one part from the tolls, then count all the parts.",
         "explanation": "2 parts are Rs 360, so one part is 180 and all 9 parts are 1,620. Rs"
                        " 1,260 is the petrol alone, and Rs 2,520 multiplies the toll by 7."},
        {"text": "Mortar mixes cement and sand in the ratio 2:5. If a builder uses 30 kg of "
                 "cement, what is the total weight of the mortar?",
         "answer": "105 kg", "options": ["105 kg", "75 kg", "12 kg", "42 kg"],
         "hint": "Find one part from the cement weight, then multiply by the total number of "
                 "parts.",
         "explanation": "2 parts = 30 kg gives 1 part = 15 kg, so 7 parts weigh 7 x 15 = 105 kg. "
                        "75 kg is the sand weight alone, and 42 kg adds 30 and 12."},
        {"text": "A printer prints 180 pages in 6 minutes. At the same speed, how many minutes "
                 "does it take to print 420 pages?",
         "answer": "14 minutes",
         "options": ["14 minutes", "8 minutes", "12 minutes", "18 minutes"],
         "hint": "Find how many pages are printed in one minute first.",
         "explanation": "180 / 6 = 30 pages a minute, so 420 pages take 420 / 30 = 14 minutes. "
                        "8 minutes counts only the extra 240 pages, and 12 minutes undercounts."},

        # Averages (20)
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
                        "60 and 80 equally, and 61 kg adds 1 instead of 2."},
        {"text": "A batsman's average over 10 innings is 40. How many runs must he score in "
                 "the 11th innings to raise his average to 42?",
         "answer": "62", "options": ["62", "42", "44", "52"],
         "hint": "Work out the total he needs after the next innings and the total he has "
                 "now.",
         "explanation": "He needs 11 x 42 = 462 in all and has 400, so 62. 42 forgets that "
                        "the earlier innings must be lifted too, and 52 adds only 1 run per "
                        "earlier innings instead of 2."},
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
        {"text": "The average age of 30 students is 14. When the teacher's age is included, "
                 "the average becomes 15. How old is the teacher?",
         "answer": "45", "options": ["45", "15", "29", "30"],
         "hint": "Turn each average into a total age.",
         "explanation": "31 people x 15 = 465 against 30 x 14 = 420, so the teacher is 45. 15"
                        " is the new average itself, 29 adds the two averages, and 30 "
                        "multiplies the new average by 30 people instead of 31."},
        {"text": "The average of 10 numbers was computed as 25, but one value that was actually "
                 "48 had been misread as 28. What is the correct average?",
         "answer": "27", "options": ["27", "23", "45", "29"],
         "hint": "Find how much the total changes from correcting that single value, then spread "
                 "it across all numbers.",
         "explanation": "The true total is 48 - 28 = 20 higher, adding 20 / 10 = 2 to the average: "
                        "27. 23 subtracts 2 instead of adding, and 45 adds all 20 to 25."},
        {"text": "The average weight of 6 parcels is 15 kg. A 12 kg parcel is removed and a "
                 "24 kg parcel replaces it. What is the new average weight?",
         "answer": "17 kg", "options": ["17 kg", "27 kg", "13 kg", "19 kg"],
         "hint": "Find how much the total weight changed and divide by the number of parcels.",
         "explanation": "Replacing 12 kg with 24 kg adds 12 kg to the total, raising the average "
                        "by 12 / 6 = 2 kg to 17 kg. 27 kg adds all 12 kg without dividing by 6, "
                        "and 13 kg subtracts 2 kg."},
        {"text": "The average of 8 test scores is 75, and the first 3 scores average 70. What is "
                 "the average of the remaining 5 scores?",
         "answer": "78", "options": ["78", "80", "72", "65"],
         "hint": "Find the sum of all scores and subtract the sum of the first three.",
         "explanation": "Total is 8 x 75 = 600 and first 3 total 3 x 70 = 210, leaving 390 over "
                        "5 scores = 78. 80 assumes equal weights for the two averages, and 72 "
                        "undercounts."},
        {"text": "Class A has 20 students averaging 65 marks, and Class B has 30 students "
                 "averaging 75 marks. What is the combined average?",
         "answer": "71", "options": ["71", "70", "69", "72"],
         "hint": "Find total marks for each class before dividing by the combined headcount.",
         "explanation": "20 x 65 + 30 x 75 = 1,300 + 2,250 = 3,550 over 50 students = 71. 70 "
                        "averages 65 and 75 equally, and 69 swaps the two class sizes."},
        {"text": "The average of 4 numbers is 18. Two new numbers, 21 and 27, are added to the "
                 "group. What is the new average?",
         "answer": "20", "options": ["20", "22", "30", "24"],
         "hint": "Compute the original sum, add the two new numbers, then divide by the new count.",
         "explanation": "Total is 4 x 18 + 21 + 27 = 72 + 48 = 120 over 6 numbers = 20. 22 "
                        "averages 18, 21 and 27 equally, and 30 divides 120 by the old count 4."},
        {"text": "Five consecutive odd numbers add up to 135. What is the smallest of the five?",
         "answer": "23", "options": ["23", "25", "27", "31"],
         "hint": "The average equals the middle odd number; step down by twos from there.",
         "explanation": "The middle number is 135 / 5 = 27, so the numbers are 23, 25, 27, 29, 31 "
                        "and the smallest is 23. 27 stops at the middle, 25 steps by ones, and "
                        "31 is the largest."},
        {"text": "The average age of 5 friends is 22 years. Two newcomers join, raising the "
                 "average to 24 years. What is the average age of the two newcomers?",
         "answer": "29 years", "options": ["29 years", "58 years", "26 years", "24 years"],
         "hint": "Compare the new total age with the old total age, then divide by two.",
         "explanation": "7 x 24 - 5 x 22 = 168 - 110 = 58 combined age, so their average is "
                        "29 years. 58 years is their combined sum, and 24 years is the overall "
                        "average."},
        {"text": "Average daily rainfall was 12 mm for the first 4 days of a week and 26 mm for "
                 "the last 3 days. What was the daily average for the whole 7-day week?",
         "answer": "18 mm", "options": ["18 mm", "19 mm", "20 mm", "22 mm"],
         "hint": "Compute total rainfall in each stretch before dividing by seven.",
         "explanation": "4 x 12 + 3 x 26 = 48 + 78 = 126 mm over 7 days = 18 mm. 19 mm averages "
                        "12 and 26 equally, and 20 mm swaps the 3-day and 4-day weights."},
        {"text": "Three years ago, the average age of a couple was 27 years. Today they also "
                 "have a 3-year-old child. What is the average age of all three today?",
         "answer": "21 years", "options": ["21 years", "19 years", "27 years", "30 years"],
         "hint": "Move both parents' ages forward to today, add the child's age, then divide by "
                 "three.",
         "explanation": "The couple totalled 54 three years ago, so 60 today plus 3 for the child "
                        "= 63 over 3 = 21 years. 19 years forgets adding 3 per parent, and "
                        "30 adds 3 directly to 27."},
        {"text": "A salesperson averages 38 sales a week over 5 weeks and wants an average of"
                 " 42 over 8 weeks. How many sales are needed across the remaining 3 weeks?",
         "answer": "146", "options": ["146", "126", "114", "134"],
         "hint": "Compare the total needed after all eight weeks with the sales already made.",
         "explanation": "The target total is 8 x 42 = 336 against 5 x 38 = 190 made, leaving "
                        "146. 126 is 3 x 42, and 114 is 3 x 38."},
        {"text": "A shop's daily sales averaged Rs 4,200 from Monday to Friday and Rs 4,500 from "
                 "Monday to Saturday. What were Saturday's sales?",
         "answer": "Rs 6,000", "options": ["Rs 6,000", "Rs 4,500", "Rs 5,700", "Rs 300"],
         "hint": "Subtract the five-day total from the six-day total.",
         "explanation": "6 x 4,500 - 5 x 4,200 = 27,000 - 21,000 = Rs 6,000. Rs 4,500 echoes the "
                        "6-day average, Rs 5,700 uses 5 and 4 days, and Rs 300 subtracts the "
                        "averages."},
        {"text": "Priya scores 74, 82 and 78 on three weekly tests. What must she score on "
                 "the fourth test to average 80 across all four?",
         "answer": "86", "options": ["86", "80", "78", "84"],
         "hint": "Find the four-test total needed for the target average and subtract the "
                 "first three scores.",
         "explanation": "4 x 80 = 320 is needed in all, and the first three tests give 74 + "
                        "82 + 78 = 234, so 86. 80 uses the target average itself, and 78 is "
                        "the average of the first three tests."},
        {"text": "The average of three numbers is 24. Two of them are 18 and 20. What is the "
                 "third number?",
         "answer": "34", "options": ["34", "24", "38", "19"],
         "hint": "Turn the average into a total, then take away the numbers you know.",
         "explanation": "The three numbers total 3 x 24 = 72, and 72 - 18 - 20 = 34. 24 is "
                        "the average itself, 38 is the sum of the two given numbers, and 19 "
                        "is their average."},

        # Speed, distance and time (20)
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
                        "from metres per second, and 60 km/h multiplies by 3."},
        {"text": "A train 150 m long runs at 54 km/h. How long does it take to cross a "
                 "platform 300 m long?",
         "answer": "30 s", "options": ["30 s", "20 s", "10 s", "45 s"],
         "hint": "The train has to cover its own length as well as the platform's, in metres "
                 "per second.",
         "explanation": "It covers 450 m at 54 km/h = 15 m/s: 30 s. 20 s leaves out the "
                        "train's own length, and 10 s counts only the train."},
        {"text": "Walking at 4 km/h, a man reaches the station in 45 minutes. How long would "
                 "he take at 6 km/h?",
         "answer": "30 minutes", "options": ["30 minutes", "18 minutes", "90 minutes", "40 minutes"],
         "hint": "Find how far the station is first.",
         "explanation": "Three quarters of an hour at 4 km/h is 3 km, and 3 km at 6 km/h "
                        "takes 30 minutes. 18 minutes reads 45 minutes as 0.45 of an hour, "
                        "and 90 minutes divides the 3 km by the 2 km/h gain in speed."},
        {"text": "A cyclist covers 36 km in 2 hours 15 minutes. What is his speed?",
         "answer": "16 km/h", "options": ["16 km/h", "18 km/h", "15 km/h", "12 km/h"],
         "hint": "Write the time as hours before dividing.",
         "explanation": "2 hours 15 minutes is 2.25 hours, and 36 / 2.25 = 16 km/h. 18 km/h "
                        "ignores the 15 minutes, and 12 km/h rounds up to 3 hours."},
        {"text": "A car covers a journey in 6 hours at 60 km/h. At what speed must it go to "
                 "cover the same journey in 4 hours?",
         "answer": "90 km/h", "options": ["90 km/h", "40 km/h", "45 km/h", "120 km/h"],
         "hint": "Find the length of the journey first.",
         "explanation": "The journey is 6 x 60 = 360 km, and 360 / 4 = 90 km/h. 40 km/h "
                        "scales the speed down instead of up, and 45 km/h divides by 8 hours,"
                        " adding the 2 hours saved instead of taking them off."},
        {"text": "A boat goes 24 km downstream in 2 hours. The stream flows at 2 km/h. What is "
                 "the boat's speed in still water?",
         "answer": "10 km/h", "options": ["10 km/h", "12 km/h", "14 km/h", "8 km/h"],
         "hint": "Find the downstream speed, then remember what it includes.",
         "explanation": "The downstream speed is 24 / 2 = 12 km/h, which includes the stream's 2, "
                        "so the boat does 10 km/h. 12 km/h forgets the stream, and 14 km/h adds "
                        "it instead of taking it off."},
        {"text": "A boat covers 36 km upstream in 3 hours. Its speed in still water is 15 km/h. "
                 "What is the speed of the stream?",
         "answer": "3 km/h", "options": ["3 km/h", "27 km/h", "12 km/h", "6 km/h"],
         "hint": "Find the upstream speed first, then compare it with still-water speed.",
         "explanation": "Upstream speed is 36 / 3 = 12 km/h, so the stream slows it by 15 - 12 "
                        "= 3 km/h. 27 km/h adds instead of subtracting, and 12 km/h is the "
                        "upstream speed."},
        {"text": "In still water a boat moves at 15 km/h and the river flows at 5 km/h. How long "
                 "does it take to travel 40 km upstream?",
         "answer": "4 hours", "options": ["4 hours", "2 hours", "8 hours", "3 hours"],
         "hint": "Subtract the river speed to get upstream speed before dividing the distance.",
         "explanation": "Upstream speed is 15 - 5 = 10 km/h, so 40 / 10 = 4 hours. 2 hours adds "
                        "the stream (20 km/h), and 8 hours uses the stream speed alone."},
        {"text": "A bus cruises steadily at 54 km/h. How many metres does it cover in 25 seconds?",
         "answer": "375 m", "options": ["375 m", "1,350 m", "450 m", "300 m"],
         "hint": "Convert the speed to metres per second before multiplying by the time.",
         "explanation": "54 km/h = 15 m/s, so in 25 seconds it covers 15 x 25 = 375 m. 1,350 m "
                        "multiplies 54 by 25 without converting, and 450 m uses 30 seconds."},
        {"text": "A train moving at 90 km/h passes a telegraph post in 8 seconds. How long is the "
                 "train?",
         "answer": "200 m", "options": ["200 m", "720 m", "100 m", "250 m"],
         "hint": "Convert the train's speed into metres per second, then multiply by the time.",
         "explanation": "90 km/h = 25 m/s, and passing a post covers the train's length: 25 x 8 "
                        "= 200 m. 720 m forgets converting from km/h, and 100 m halves it."},
        {"text": "A train 100 m long crosses a bridge 300 m long in 20 seconds. What is its "
                 "speed in km/h?",
         "answer": "72 km/h", "options": ["72 km/h", "54 km/h", "20 km/h", "18 km/h"],
         "hint": "The train must cover its own length and the bridge's; then convert the "
                 "speed.",
         "explanation": "It covers 100 + 300 = 400 m in 20 s, which is 20 m/s or 72 km/h. 54 "
                        "km/h leaves out the train's own length, 20 km/h forgets to convert "
                        "from metres per second, and 18 km/h counts only the train."},
        {"text": "A cyclist sets off at 10 km/h. Three hours later a scooterist follows at "
                 "15 km/h along the same route. How many hours does the scooterist take to catch "
                 "up?",
         "answer": "6 hours", "options": ["6 hours", "2 hours", "3 hours", "5 hours"],
         "hint": "Find the cyclist's lead distance first, then divide by the difference in "
                 "speeds.",
         "explanation": "The cyclist is 3 x 10 = 30 km ahead, and the gap shrinks by 15 - 10 = "
                        "5 km/h, taking 30 / 5 = 6 hours. 2 hours divides 30 by 15, and 3 hours "
                        "echoes the head start."},
        {"text": "A runner covers 4 km in 20 minutes. At the same speed, how long will 10 km "
                 "take?",
         "answer": "50 minutes", "options": ["50 minutes", "8 minutes", "26 minutes", "40 minutes"],
         "hint": "Find the time for one kilometre first.",
         "explanation": "Each kilometre takes 20 / 4 = 5 minutes, so 10 km take 50 minutes. 8"
                        " minutes sets up the proportion upside down, and 26 minutes adds one"
                        " minute for each extra kilometre."},
        {"text": "Running at 18 km/h, how many metres does an athlete cover in 40 seconds?",
         "answer": "200 m", "options": ["200 m", "720 m", "180 m", "400 m"],
         "hint": "Convert the speed into metres per second first.",
         "explanation": "18 km/h = 5 m/s, so 40 seconds cover 5 x 40 = 200 m. 720 m multiplies "
                        "18 by 40 without converting, and 400 m uses 10 m/s."},
        {"text": "A train 180 m long runs at 72 km/h and crosses a bridge in 24 seconds. How "
                 "long is the bridge?",
         "answer": "300 m", "options": ["300 m", "480 m", "660 m", "240 m"],
         "hint": "Find total distance covered in those seconds first, then remove the train's "
                 "length.",
         "explanation": "72 km/h = 20 m/s, covering 20 x 24 = 480 m total; subtracting the 180 m "
                        "train leaves 300 m. 480 m omits subtracting the train, and 660 m adds it."},
        {"text": "A bus normally finishes a route in 4 hours at 45 km/h. At what speed must it "
                 "travel to finish 1 hour earlier?",
         "answer": "60 km/h", "options": ["60 km/h", "36 km/h", "46 km/h", "55 km/h"],
         "hint": "Calculate the route distance first, then divide by the shorter target time.",
         "explanation": "The route is 4 x 45 = 180 km; finishing in 3 hours takes 180 / 3 = "
                        "60 km/h. 36 km/h adds an hour (5 hours) instead of subtracting, and "
                        "46 km/h adds 1 to the speed."},
        {"text": "A drone flies at 15 m/s. How many kilometres does it cover in 20 minutes?",
         "answer": "18 km", "options": ["18 km", "300 km", "54 km", "180 km"],
         "hint": "Convert either the time to seconds or the speed to km/h before finding "
                 "distance.",
         "explanation": "20 minutes = 1,200 seconds, and 15 x 1,200 = 18,000 m = 18 km. 300 km "
                        "multiplies 15 by 20 directly, and 54 km is a full hour at 54 km/h."},
        {"text": "A car has 360 km to cover. It travels 120 km in the first 2 hours. At the same "
                 "speed, how many hours are left for the rest of the drive?",
         "answer": "4 hours", "options": ["4 hours", "6 hours", "2 hours", "3 hours"],
         "hint": "Find the car's speed from the first stretch and divide only the remaining "
                 "distance.",
         "explanation": "Speed is 120 / 2 = 60 km/h, and 240 km remain, taking 240 / 60 = 4 hours. "
                        "6 hours covers the full 360 km, and 2 hours echoes the first stretch."},
        {"text": "Two joggers start from one spot and run in opposite directions at 6 km/h and "
                 "8 km/h. In how many minutes will they be 7 km apart?",
         "answer": "30 minutes", "options": ["30 minutes", "210 minutes", "60 minutes", "45 minutes"],
         "hint": "Add both speeds to get how fast the gap grows, then turn hours into minutes.",
         "explanation": "They separate at 6 + 8 = 14 km/h, so 7 km takes 7/14 = half an hour = "
                        "30 minutes. 210 minutes subtracts speeds (2 km/h -> 3.5 hours), and "
                        "60 minutes omits halving the hour."},

        # Time and work (20)
        {"text": "12 workers can build a wall in 10 days. How long would 15 workers take?",
         "answer": "8 days", "options": ["8 days", "13 days", "7 days", "15 days"],
         "hint": "Find the total work in worker-days first.",
         "explanation": "The wall takes 12 x 10 = 120 worker-days, and 120 / 15 = 8 days. 7 days "
                        "takes off one day per extra worker, and 13 days adds them."},
        {"text": "A can do a job in 15 days. He works on it for 6 days and then leaves. What "
                 "fraction of the job is left?",
         "answer": "3/5", "options": ["3/5", "2/5", "1/3", "2/3"],
         "hint": "Work out what part of the job one day covers, then the part done.",
         "explanation": "Each day does 1/15, so 6 days do 6/15 = 2/5 and 3/5 is left. 2/5 is "
                        "the part already done, and 2/3 compares the 6 days worked with the 9"
                        " days left."},
        {"text": "A takes 18 days to do a job. B works 50% faster than A. How long does B take "
                 "to do the job solo?",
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
        {"text": "A carpenter builds a table in 20 hours, works for 8 hours, and passes the "
                 "remainder to an apprentice who finishes in 18 hours. How many hours would the "
                 "apprentice take for a whole table solo?",
         "answer": "30 hours", "options": ["30 hours", "45 hours", "12 hours", "28 hours"],
         "hint": "Find what fraction was left after the first stretch, then scale the "
                 "apprentice's hours to a full table.",
         "explanation": "8/20 = 2/5 was done, leaving 3/5 done by the apprentice in 18 hours, so "
                        "whole time is 18 x 5/3 = 30 hours. 45 hours uses the done fraction 2/5, "
                        "and 12 hours subtracts 8 from 20."},
        {"text": "5 machines make 360 bolts in 6 hours. How many bolts do 8 machines make in "
                 "5 hours?",
         "answer": "480", "options": ["480", "576", "300", "640"],
         "hint": "Find how many bolts one machine makes in one hour first.",
         "explanation": "One machine makes 360 / (5 x 6) = 12 bolts an hour, so 8 machines for "
                        "5 hours make 12 x 40 = 480. 576 ignores the shorter 5-hour run, and "
                        "300 ignores the extra machines."},
        {"text": "15 workers can finish a job in 12 days. After 4 days, 5 of them leave. How many "
                 "days will the rest take to finish?",
         "answer": "12 days", "options": ["12 days", "8 days", "18 days", "10 days"],
         "hint": "Find the work left in worker-days after the first stretch.",
         "explanation": "After 4 days, 15 x 8 = 120 worker-days remain, and 10 workers need 12 "
                        "days for them. 8 days is what the full team still needed, and 18 days "
                        "gives the whole job to the 10 who stayed."},
        {"text": "10 masons can pave a courtyard in 18 days. How many extra masons must be added "
                 "to finish the paving in 12 days?",
         "answer": "5", "options": ["5", "15", "6", "3"],
         "hint": "Find the total masons needed for the shorter deadline, then subtract those "
                 "already working.",
         "explanation": "Work is 10 x 18 = 180 mason-days, needing 180 / 12 = 15 masons, so 15 - "
                        "10 = 5 extra. 15 is total masons needed, and 6 subtracts the day counts."},
        {"text": "One crew paves 1/4 of a lane in May and another paves 2/5 of it in June. "
                 "What fraction of the lane remains unpaved?",
         "answer": "7/20", "options": ["7/20", "13/20", "2/3", "3/20"],
         "hint": "Add the two paved fractions with a common denominator, then subtract from "
                 "one whole.",
         "explanation": "1/4 + 2/5 = 5/20 + 8/20 = 13/20 paved, leaving 7/20. 13/20 is the "
                        "fraction already paved, and 2/3 adds tops and bottoms (3/9 paved) "
                        "before taking it from one."},
        {"text": "A takes 15 days to paint a house. B works 40% slower, doing three-fifths of A's "
                 "daily output. How many days does B take solo?",
         "answer": "25 days", "options": ["25 days", "21 days", "9 days", "18 days"],
         "hint": "Invert B's relative speed to find the multiplier on A's days.",
         "explanation": "At 3/5 of A's rate, B needs 15 x 5/3 = 25 days. 21 days adds 40% of 15 "
                        "(6 days) directly to 15, and 9 days takes 3/5 of 15."},
        {"text": "12 workers can dig a trench in 15 days. After 5 days, 3 new workers join them. "
                 "How many days from that point do all 15 take to finish?",
         "answer": "8 days", "options": ["8 days", "10 days", "12 days", "7 days"],
         "hint": "Calculate the remaining worker-days after five days, then divide by the larger "
                 "team.",
         "explanation": "After 5 days, 12 x 10 = 120 worker-days remain for 15 workers: 120 / 15 "
                        "= 8 days. 10 days forgets the 3 new workers, and 12 days uses the whole "
                        "180 worker-days."},
        {"text": "A tap pours 18 litres a minute into a 360-litre tank while a drain lets 6 litres "
                 "a minute out. Starting empty, how many minutes does the tank take to fill?",
         "answer": "30 minutes",
         "options": ["30 minutes", "20 minutes", "15 minutes", "60 minutes"],
         "hint": "Find the net litres gained each minute before dividing the tank volume.",
         "explanation": "Net gain is 18 - 6 = 12 litres a minute, so 360 / 12 = 30 minutes. "
                        "20 minutes ignores the drain, and 15 minutes adds 18 and 6."},
        {"text": "A pipe fills a 480-litre tank at 20 litres a minute, and an outlet drains "
                 "8 litres a minute. If the tank starts half full, how many minutes are needed to "
                 "fill the rest?",
         "answer": "20 minutes",
         "options": ["20 minutes", "40 minutes", "12 minutes", "24 minutes"],
         "hint": "Find both the volume still needed and the net fill rate per minute.",
         "explanation": "240 litres remain at net 20 - 8 = 12 litres/min, taking 20 minutes. "
                        "40 minutes fills all 480 litres from empty, and 12 minutes ignores the "
                        "outlet."},
        {"text": "6 printers print 900 brochures in 3 hours. How many brochures do 4 printers "
                 "print in 5 hours?",
         "answer": "1,000", "options": ["1,000", "600", "1,500", "800"],
         "hint": "Compute one printer's hourly rate first.",
         "explanation": "One printer outputs 900 / (6 x 3) = 50 brochures an hour, so 4 printers "
                        "in 5 hours make 50 x 20 = 1,000. 600 scales only the printer count, and "
                        "1,500 scales only the hours."},
        {"text": "10 labourers clear a field in 16 days working 6 hours a day. How many days do "
                 "8 labourers need working 8 hours a day?",
         "answer": "15 days", "options": ["15 days", "20 days", "12 days", "14 days"],
         "hint": "Convert the whole job into total labour-hours, then divide by the new daily "
                 "output.",
         "explanation": "The job is 10 x 16 x 6 = 960 labour-hours; 8 workers x 8 hours = 64 a "
                        "day, taking 960 / 64 = 15 days. 20 days keeps 6-hour days, and 12 days "
                        "keeps 10 workers."},
        {"text": "Ravi can paint a fence in 10 days. He works for 4 days and is paid Rs 1,200 "
                 "for the work completed. What is the pay for the whole fence?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 4,800", "Rs 12,000", "Rs 2,000"],
         "hint": "Use the fraction of the job completed to scale the partial pay up to the whole.",
         "explanation": "4 days is 4/10 = 2/5 of the job, so full pay is 1,200 x 5/2 = Rs 3,000. "
                        "Rs 4,800 multiplies by 4, and Rs 12,000 multiplies by 10 without dividing "
                        "by 4."},
        {"text": "A cistern is 3/5 full and holds 240 litres. How many additional litres of water "
                 "are needed to fill it completely?",
         "answer": "160 litres",
         "options": ["160 litres", "400 litres", "144 litres", "96 litres"],
         "hint": "Find the cistern's full capacity first, then subtract what is already inside.",
         "explanation": "3/5 = 240 gives full capacity 400 litres, so 400 - 240 = 160 litres are "
                        "needed. 400 litres is the full capacity, and 144 litres takes 3/5 of 240."},
        {"text": "4 pumps drain 2,400 litres in 5 hours. How many hours will 6 pumps take to "
                 "drain 5,760 litres?",
         "answer": "8 hours", "options": ["8 hours", "12 hours", "10 hours", "6 hours"],
         "hint": "Find how many litres one pump drains in an hour before dividing the new volume.",
         "explanation": "One pump drains 2,400 / (4 x 5) = 120 litres/hour, so 6 pumps drain 720 "
                        "an hour: 5,760 / 720 = 8 hours. 12 hours uses only 4 pumps, and 10 hours "
                        "doubles the 5-hour time without scaling pumps."},
        {"text": "A baker decorates 1/3 of a cake order in 4 hours. At the same rate, how many "
                 "hours are needed to decorate the rest of the order?",
         "answer": "8 hours", "options": ["8 hours", "12 hours", "6 hours", "4 hours"],
         "hint": "Find what fraction of the order remains and compare it with the third already "
                 "finished.",
         "explanation": "Remaining work is 2/3, twice the 1/3 already done, so 2 x 4 = 8 hours. "
                        "12 hours is the time for the whole order, and 4 hours ignores the rest "
                        "being twice as big."},
        {"text": "2 helpers earn Rs 3,600 for 4 days of equal work. At the same daily wage per "
                 "helper, how much will 5 helpers earn in 3 days?",
         "answer": "Rs 6,750", "options": ["Rs 6,750", "Rs 9,000", "Rs 2,700", "Rs 5,400"],
         "hint": "Find one helper's pay for one day first, then scale by helpers and days.",
         "explanation": "One helper earns 3,600 / (2 x 4) = Rs 450 a day, so 5 helpers in 3 days "
                        "earn 15 x 450 = Rs 6,750. Rs 9,000 keeps 4 days, and Rs 2,700 keeps "
                        "2 helpers."},

        # Mixtures (20)
        {"text": "40 litres of a mixture hold milk and water in the ratio 3:1. How much water "
                 "must be added to make the ratio 3:2?",
         "answer": "10 litres", "options": ["10 litres", "20 litres", "5 litres", "15 litres"],
         "hint": "Find how much milk and water there are now; the milk does not change.",
         "explanation": "There are 30 litres of milk and 10 of water. 3:2 needs 20 of water for "
                        "30 of milk, so add 10. 20 litres is the water needed in all, and 5 litres "
                        "adds only half enough."},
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
        {"text": "35 litres of a mixture hold milk and water in the ratio 4:3. 5 litres of pure "
                 "milk are added. What is the new ratio of milk to water?",
         "answer": "5:3", "options": ["5:3", "1:1", "5:4", "4:3"],
         "hint": "Split the mixture into milk and water first, add to the milk, then simplify.",
         "explanation": "Originally there are 20 litres of milk and 15 of water. Adding 5 litres "
                        "of milk gives 25:15 = 5:3. 1:1 adds 5 to water instead, and 5:4 adds 5 to "
                        "both."},
        {"text": "50 litres of juice mix contain syrup and water in the ratio 2:3. How many "
                 "litres of syrup must be added to make the ratio 4:3?",
         "answer": "20 litres", "options": ["20 litres", "40 litres", "10 litres", "30 litres"],
         "hint": "Find the current syrup and water volumes; match the new syrup parts to the "
                 "unchanged water.",
         "explanation": "There are 20 litres syrup and 30 water; 4:3 against 30 water needs 40 "
                        "syrup, so add 20 litres. 40 litres is total syrup needed, and 30 litres "
                        "is the water volume."},
        {"text": "40 kg of sugar syrup is 25% sugar. 10 kg of sugar is dissolved into it. "
                 "What percentage of the new syrup is sugar?",
         "answer": "40%", "options": ["40%", "35%", "50%", "20%"],
         "hint": "Add the added sugar to both the sugar weight and the total syrup.",
         "explanation": "The sugar grows from 10 to 20 kg while the syrup grows from 40 to 50"
                        " kg: 20 / 50 = 40%. 50% forgets the total became 50, and 35% adds 10"
                        " points directly to 25%."},
        {"text": "80 litres of brine are 15% salt. 40 litres of fresh water are poured in. What "
                 "percentage of the new brine is salt?",
         "answer": "10%", "options": ["10%", "30%", "15%", "25%"],
         "hint": "Find the salt amount first; it spreads over the larger total volume.",
         "explanation": "15% of 80 is 12 litres of salt, now in 120 litres: 12 / 120 = 10%. "
                        "30% divides 12 by the added 40 litres, and 15% ignores the added water."},
        {"text": "Jar X holds 20 litres of milk and water in the ratio 3:1, and Jar Y holds "
                 "30 litres in the ratio 2:3. Both jars are emptied into one tub. What is the ratio "
                 "of milk to water in the tub?",
         "answer": "27:23", "options": ["27:23", "5:4", "1:1", "23:27"],
         "hint": "Work out actual litres of milk and water in each jar separately, then add.",
         "explanation": "Jar X gives 15 milk and 5 water; Jar Y gives 12 milk and 18 water, "
                        "making 27:23. 5:4 adds the ratios without volumes, and 23:27 reverses "
                        "milk and water."},
        {"text": "20 litres of a 10% acid mix are combined with 30 litres of a 20% acid mix. "
                 "What percentage of the 50-litre mix is acid?",
         "answer": "16%", "options": ["16%", "15%", "14%", "30%"],
         "hint": "Add the pure acid in each part before dividing by the combined volume.",
         "explanation": "Acid is 2 + 6 = 8 litres in 50 litres = 16%. 15% averages 10% and 20% "
                        "equally, and 14% swaps the two volumes."},
        {"text": "A grain blend mixes 2 kg at Rs 30 a kg, 4 kg at Rs 45 a kg and 4 kg at Rs 60 "
                 "a kg. What is the price of the blend per kg?",
         "answer": "Rs 48", "options": ["Rs 48", "Rs 45", "Rs 42", "Rs 50"],
         "hint": "Find the total cost of the batch before dividing by total weight.",
         "explanation": "Total cost is 60 + 180 + 240 = 480 for 10 kg = Rs 48 a kg. Rs 45 averages "
                        "the three prices equally, and Rs 42 reverses the weights 4, 4, 2."},
        {"text": "A spice mix blends pepper at Rs 200 a kg and cloves at Rs 500 a kg in the "
                 "ratio 2:1 to make 15 kg. What is the total cost of the 15 kg batch?",
         "answer": "Rs 4,500", "options": ["Rs 4,500", "Rs 6,000", "Rs 5,250", "Rs 3,500"],
         "hint": "Split the batch into pepper and cloves first, then price each.",
         "explanation": "2:1 of 15 kg is 10 kg pepper (Rs 2,000) and 5 kg cloves (Rs 2,500) = "
                        "Rs 4,500. Rs 6,000 swaps the 10 kg and 5 kg, and Rs 5,250 splits evenly."},
        {"text": "50 litres of sugar solution hold sugar and water in the ratio 1:4. 10 litres of "
                 "water evaporate. What is the new ratio of sugar to water?",
         "answer": "1:3", "options": ["1:3", "1:4", "1:5", "1:2"],
         "hint": "Find how much sugar and water there are at first, then subtract the evaporated "
                 "water.",
         "explanation": "Initially 10 litres sugar and 40 water; subtracting 10 litres of water "
                        "leaves 10:30 = 1:3. 1:4 forgets evaporation, and 1:5 adds 10 instead."},
        {"text": "A 48-litre jug holds juice and water in the ratio 5:3. If 16 litres of the "
                 "mixed drink are poured out, how many litres of pure juice remain in the jug?",
         "answer": "20 litres", "options": ["20 litres", "14 litres", "30 litres", "12 litres"],
         "hint": "Pouring out keeps the same ratio inside the jug: use the remaining volume.",
         "explanation": "32 litres remain still in ratio 5:3, holding 32 x 5/8 = 20 litres of "
                        "juice. 14 litres takes all 16 out of the 30 litres of juice, and "
                        "12 litres is the remaining water."},
        {"text": "3 kg of coffee at Rs 160 a kg are blended with 2 kg at Rs 210 a kg. At what "
                 "price per kg does the blend cover its exact cost?",
         "answer": "Rs 180", "options": ["Rs 180", "Rs 185", "Rs 190", "Rs 170"],
         "hint": "Compute total cost of both coffees and divide by the combined weight.",
         "explanation": "3 x 160 + 2 x 210 = 480 + 420 = 900 for 5 kg: Rs 180 a kg. Rs 185 "
                        "averages 160 and 210 equally, and Rs 190 swaps the weights."},
        {"text": "Milk and water sit in the ratio 3:2 in a 45-litre can, and 5 litres of pure "
                 "milk are added. What percentage of the final mixture is water?",
         "answer": "36%", "options": ["36%", "40%", "64%", "30%"],
         "hint": "Find the unchanged litres of water and divide by the new total volume.",
         "explanation": "Water is 45 x 2/5 = 18 litres inside 45 + 5 = 50 litres total: 18 / 50 = "
                        "36%. 40% ignores the 5 added litres (2/5), and 64% is the milk share."},
        {"text": "Jar A has 20 litres of a 40% acid solution and Jar B has 30 litres of pure "
                 "water. Both are poured into one vat. What percentage of the vat is acid?",
         "answer": "16%", "options": ["16%", "40%", "20%", "24%"],
         "hint": "Find total pure acid from Jar A and spread it over the combined volume.",
         "explanation": "Acid is 40% of 20 = 8 litres out of 20 + 30 = 50 litres total: 16%. 40% "
                        "ignores Jar B, 20% averages 40% and 0%, and 24% swaps the jar sizes."},
        {"text": "A 45-litre drum of 20% vinegar solution receives 5 litres of pure vinegar. "
                 "What percentage of the new solution is vinegar?",
         "answer": "28%", "options": ["28%", "25%", "18%", "30%"],
         "hint": "Add the extra vinegar to both the vinegar amount and total volume.",
         "explanation": "Vinegar rises from 9 to 14 litres while total rises from 45 to 50 "
                        "litres: 14 / 50 = 28%. 25% adds 5 directly to 20%, and 18% forgets the "
                        "added 5 in the numerator."},
        {"text": "A baker blends 8 kg of almonds at Rs 600 a kg with 12 kg of raisins at Rs 200 "
                 "a kg. What is the cost of 1 kg of the trail mix?",
         "answer": "Rs 360", "options": ["Rs 360", "Rs 400", "Rs 440", "Rs 300"],
         "hint": "Compute total ingredient cost and divide by total trail-mix weight.",
         "explanation": "8 x 600 + 12 x 200 = 4,800 + 2,400 = 7,200 over 20 kg: Rs 360 a kg. "
                        "Rs 400 averages 600 and 200 equally, and Rs 440 swaps the two weights."},
        {"text": "50 litres of a mix hold milk and water in the ratio 4:1. How many litres of "
                 "water must be added to change the ratio to 2:1?",
         "answer": "10 litres", "options": ["10 litres", "20 litres", "5 litres", "25 litres"],
         "hint": "Keep the milk unchanged and see how much water is needed for half of that milk.",
         "explanation": "There are 40 litres milk and 10 water; 2:1 requires 20 litres water, so "
                        "add 10 litres. 20 litres is the final water total, and 25 litres adds "
                        "half the tank."},

        # Partnership (20)
        {"text": "A invests Rs 20,000 for 12 months and B invests Rs 30,000 for 6 months. Out of "
                 "a profit of Rs 14,000, what is A's share?",
         "answer": "Rs 8,000", "options": ["Rs 8,000", "Rs 5,600", "Rs 6,000", "Rs 7,000"],
         "hint": "Shares follow money multiplied by the months it was invested.",
         "explanation": "20,000 x 12 against 30,000 x 6 is 4:3, so A gets 4/7 of 14,000 = 8,000. "
                        "Rs 5,600 shares by money alone, and Rs 6,000 is B's share."},
        {"text": "Leela puts Rs 40,000 into a bakery for 9 months while Omar puts Rs 30,000 "
                 "in for a full 12-month year. They divide a Rs 28,000 profit proportionally. "
                 "How much does Omar get?",
         "answer": "Rs 14,000", "options": ["Rs 14,000", "Rs 12,000", "Rs 16,000", "Rs 10,000"],
         "hint": "Multiply each person's capital by the months it was invested before dividing.",
         "explanation": "40,000 x 9 = 30,000 x 12, so shares are 1:1 and Omar gets Rs 14,000. "
                        "Rs 12,000 shares by capital alone (3:4), and Rs 16,000 by months alone."},
        {"text": "A invests Rs 15,000 for 8 months. How much must B invest for 6 months for the "
                 "two to share the profit equally?",
         "answer": "Rs 20,000", "options": ["Rs 20,000", "Rs 11,250", "Rs 15,000", "Rs 18,000"],
         "hint": "Equal shares need equal money multiplied by months.",
         "explanation": "15,000 x 8 = 120,000, so B needs 120,000 / 6 = 20,000. Rs 11,250 sets the "
                        "proportion upside down, and Rs 15,000 keeps A's capital without scaling "
                        "for the fewer months."},
        {"text": "A, B and C put Rs 2,000, Rs 3,000 and Rs 5,000 into a business for a year. C's "
                 "share of the profit is Rs 1,500. What is the total profit?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 7,500", "Rs 4,500", "Rs 6,000"],
         "hint": "Work out what fraction of all the money C put in.",
         "explanation": "C put in 5,000 of the 10,000, half, so Rs 1,500 is half the profit: "
                        "Rs 3,000. Rs 7,500 multiplies by C's 5 parts without scaling to 10, and "
                        "Rs 4,500 multiplies by the three partners."},
        {"text": "X, Y and Z invest Rs 10,000, Rs 15,000 and Rs 25,000 for a year, earning "
                 "Rs 10,000 in profit. What is the difference between Z's share and X's share?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 5,000", "Rs 2,000", "Rs 1,000"],
         "hint": "Find the profit ratio across all three and scale the gap between Z and X.",
         "explanation": "Capital ratio is 2:3:5 (10 parts = Rs 10,000, so 1 part = 1,000); Z - X "
                        "is 3 parts = Rs 3,000. Rs 5,000 is Z's share, and Rs 2,000 is X's share."},
        {"text": "Rohan invests Rs 20,000 for 6 months. For how many months must Sita invest "
                 "Rs 30,000 so that they share the profit equally?",
         "answer": "4 months", "options": ["4 months", "9 months", "6 months", "10 months"],
         "hint": "Set Sita's money times months equal to Rohan's money times months.",
         "explanation": "20,000 x 6 = 120,000, so Sita needs 120,000 / 30,000 = 4 months. "
                        "9 months flips the capital ratio (30/20 x 6), and 6 months copies "
                        "Rohan's time."},
        {"text": "Anil invests Rs 12,000 for 10 months. How much must Binu invest for 5 months "
                 "so that Binu receives twice Anil's share of the profit?",
         "answer": "Rs 48,000", "options": ["Rs 48,000", "Rs 24,000", "Rs 12,000", "Rs 6,000"],
         "hint": "Make Binu's money times months twice Anil's, then divide by Binu's months.",
         "explanation": "Anil's product is 120,000, so Binu needs 240,000 / 5 = Rs 48,000. "
                        "Rs 24,000 gives an equal share instead of double, and Rs 12,000 matches "
                        "Anil's capital."},
        {"text": "P and Q invest Rs 18,000 and Rs 24,000 for the same period. If P receives "
                 "Rs 4,500 as profit, what does Q receive?",
         "answer": "Rs 6,000", "options": ["Rs 6,000", "Rs 3,375", "Rs 4,500", "Rs 10,500"],
         "hint": "Use the ratio of P's and Q's investments to scale P's profit share.",
         "explanation": "P:Q = 3:4, so 3 parts = 4,500 gives 1 part = 1,500 and Q gets Rs 6,000. "
                        "Rs 3,375 scales upside down (3/4), and Rs 10,500 is the combined profit."},
        {"text": "Meera invests Rs 25,000 for 6 months and Nita invests Rs 20,000 for 10 months. "
                 "If Meera receives Rs 6,000 as profit, what is the total profit?",
         "answer": "Rs 14,000", "options": ["Rs 14,000", "Rs 8,000", "Rs 12,000", "Rs 10,800"],
         "hint": "Find the ratio of capital-months first, then scale Meera's share to the sum "
                 "of parts.",
         "explanation": "Products are 150,000 : 200,000 = 3:4; 3 parts = 6,000 makes 7 parts = "
                        "Rs 14,000. Rs 8,000 is Nita's share alone, and Rs 10,800 ignores months."},
        {"text": "Three partners A, B and C fund a startup for 4, 6 and 8 months respectively "
                 "with Rs 12,000, Rs 16,000 and Rs 12,000. From a Rs 15,000 surplus, how much "
                 "goes to A?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 4,500", "Rs 5,000", "Rs 6,000"],
         "hint": "Weigh each partner's investment by its months before dividing the profit.",
         "explanation": "Capital-months are 48, 96 and 96 (ratio 1:2:2), so A gets 1/5 of 15,000 "
                        "= Rs 3,000. Rs 4,500 ignores months (3:4:3), and Rs 5,000 splits equally."},
        {"text": "Dev and Esha each invest Rs 50,000. Dev keeps his money in for 5 months and "
                 "Esha for 7 months. If Esha earns Rs 3,500, what is Dev's share?",
         "answer": "Rs 2,500", "options": ["Rs 2,500", "Rs 4,900", "Rs 3,500", "Rs 6,000"],
         "hint": "With equal capitals, profit follows only the duration each partner stayed.",
         "explanation": "Ratio is 5:7, and 7 parts = 3,500 gives 1 part = 500, so Dev gets "
                        "Rs 2,500. Rs 4,900 puts the ratio upside down, and Rs 6,000 is total."},
        {"text": "A supplies two-fifths of a shop's capital and B supplies the rest, both for one "
                 "year. Out of a Rs 25,000 profit, what is B's share?",
         "answer": "Rs 15,000", "options": ["Rs 15,000", "Rs 10,000", "Rs 12,500", "Rs 5,000"],
         "hint": "Find B's fraction of the total capital first, then multiply by total profit.",
         "explanation": "B supplies 1 - 2/5 = 3/5 of the capital, so 3/5 of 25,000 = Rs 15,000. "
                        "Rs 10,000 is A's share, and Rs 12,500 splits the profit in half."},
        {"text": "Arun contributes Rs 16,000 for 12 months and Bala contributes Rs 24,000 for "
                 "4 months to a food stall. From the Rs 15,000 gain, how much does Bala take?",
         "answer": "Rs 5,000", "options": ["Rs 5,000", "Rs 9,000", "Rs 10,000", "Rs 7,500"],
         "hint": "Compare each partner's capital multiplied by months before dividing the profit.",
         "explanation": "16,000 x 12 against 24,000 x 4 is 2:1, so Bala gets 1/3 of 15,000 = "
                        "Rs 5,000. Rs 9,000 ignores months (24/40), and Rs 10,000 is Arun's "
                        "share."},
        {"text": "A, B and C invest Rs 20,000, Rs 30,000 and an unknown amount for a year. Out "
                 "of a Rs 20,000 profit, C receives Rs 10,000. How much did C invest?",
         "answer": "Rs 50,000", "options": ["Rs 50,000", "Rs 25,000", "Rs 40,000", "Rs 10,000"],
         "hint": "Find what share of the profit C got; C's capital is that same share of all "
                 "capital.",
         "explanation": "C took 10,000 / 20,000 = half the profit, so C's investment equals A + B "
                        "= Rs 50,000. Rs 25,000 takes half of A + B, and Rs 10,000 echoes C's "
                        "profit."},
        {"text": "Ritu invests Rs 24,000 for 9 months. For how many months must Sara invest "
                 "Rs 18,000 so that profit splits in the ratio 3:2 (Ritu to Sara)?",
         "answer": "8 months", "options": ["8 months", "12 months", "9 months", "6 months"],
         "hint": "Scale Ritu's capital-months down to two-thirds to match Sara's target share.",
         "explanation": "Ritu's product is 216,000, so Sara needs 2/3 x 216,000 = 144,000, which "
                        "at 18,000 is 8 months. 12 months tries an equal split, and 9 months "
                        "copies Ritu's time."},
        {"text": "A, B and C invest Rs 12,000, Rs 18,000 and Rs 30,000 for a year. If A gets "
                 "Rs 2,400 from the profit, what does C get?",
         "answer": "Rs 6,000", "options": ["Rs 6,000", "Rs 3,600", "Rs 12,000", "Rs 960"],
         "hint": "Simplify the capital ratio first, then scale up from A's share.",
         "explanation": "Capitals are in the ratio 2:3:5; 2 parts = 2,400 makes 1 part = 1,200, "
                        "so C's 5 parts = Rs 6,000. Rs 3,600 is B's share, and Rs 960 flips 2/5."},
        {"text": "Suresh and Ramesh are partners in a shop. Suresh invests for 12 months and "
                 "earns Rs 9,000, while Ramesh invests Rs 40,000 for 9 months and earns Rs "
                 "4,500. How much did Suresh invest?",
         "answer": "Rs 60,000", "options": ["Rs 60,000", "Rs 80,000", "Rs 30,000", "Rs 45,000"],
         "hint": "Compare their profits to match capital-months, then divide by Suresh's "
                 "months.",
         "explanation": "Suresh earns twice Ramesh, so his capital-months is 2 x 40,000 x 9 ="
                        " 720,000, giving 720,000 / 12 = Rs 60,000. Rs 80,000 doubles "
                        "Ramesh's capital without adjusting for months, and Rs 30,000 forgets"
                        " the 2:1 profit factor."},
        {"text": "P invests Rs 24,000 for 10 months and Q invests Rs 30,000 for 6 months. Out of "
                 "a profit of Rs 21,000, what is the difference between their shares?",
         "answer": "Rs 3,000", "options": ["Rs 3,000", "Rs 12,000", "Rs 9,000", "Rs 6,000"],
         "hint": "Simplify the ratio of capital-months first, then find the value of the part "
                 "gap.",
         "explanation": "Products are 240,000 : 180,000 = 4:3 (7 parts = 21,000, 1 part = 3,000), "
                        "so their gap is 1 part = Rs 3,000. Rs 12,000 is P's share, and Rs 9,000 "
                        "is Q's share."},
        {"text": "In a 1-year venture, X puts in Rs 36,000 and Y puts in Rs 24,000. Out of a "
                 "Rs 15,000 profit, how much goes to X?",
         "answer": "Rs 9,000", "options": ["Rs 9,000", "Rs 6,000", "Rs 7,500", "Rs 3,000"],
         "hint": "Divide total profit in the ratio of the two capitals.",
         "explanation": "Capitals simplify to 3:2, so X gets 3/5 of 15,000 = Rs 9,000. Rs 6,000 "
                        "is Y's share, and Rs 7,500 divides equally."},
        {"text": "Tariq puts Rs 14,000 into a bookstore for 10 months, whereas Uma puts Rs "
                 "35,000 in for 6 months. When Rs 8,400 in earnings is divided, how much does"
                 " Tariq receive?",
         "answer": "Rs 3,360", "options": ["Rs 3,360", "Rs 2,400", "Rs 5,250", "Rs 4,200"],
         "hint": "Multiply each capital by its months before sharing the profit.",
         "explanation": "Capital times months is 140,000 against 210,000, or 2:3, so Tariq "
                        "gets 2/5 of 8,400 = Rs 3,360. Rs 2,400 shares by capital alone "
                        "(2:5), and Rs 5,250 by months alone (10:6)."},

        # Ages and number shares (20)
        {"text": "The sum of the present ages of a mother and daughter is 48 years, and their "
                 "ages are in the ratio 5:3. How old is the daughter now?",
         "answer": "18 years", "options": ["18 years", "30 years", "6 years", "24 years"],
         "hint": "Split the age sum across the total ratio parts first.",
         "explanation": "8 parts = 48 gives 1 part = 6 years, so the daughter's 3 parts = 18 "
                        "years. 30 years is the mother's age, and 6 years is one part."},
        {"text": "Ravi is twice as old as his sister Maya. Six years ago, Maya was 7 years old. "
                 "How old is Ravi now?",
         "answer": "26 years", "options": ["26 years", "13 years", "20 years", "14 years"],
         "hint": "Find Maya's present age first, then double it.",
         "explanation": "Maya is 7 + 6 = 13 now, so Ravi is 2 x 13 = 26. 13 years stops at Maya's "
                        "age, and 20 doubles 7 first and then adds 6."},
        {"text": "Five years ago, the sum of the ages of A and B was 30 years. Today A is 25 "
                 "years old. How old is B today?",
         "answer": "15 years", "options": ["15 years", "5 years", "10 years", "20 years"],
         "hint": "Bring the combined age of both people forward to today before subtracting A's "
                 "age.",
         "explanation": "Each aged 5 years, so today's sum is 30 + 10 = 40 and B is 40 - 25 = "
                        "15 years. 5 years forgets to move either age forward, and 10 adds 5 only "
                        "once."},
        {"text": "Arjun is 10 years old and his father is 36 years old. After how many years "
                 "will the father be twice as old as Arjun?",
         "answer": "16 years", "options": ["16 years", "13 years", "18 years", "10 years"],
         "hint": "Remember the age gap stays fixed: the father will be twice Arjun when Arjun's "
                 "age matches that gap.",
         "explanation": "Their age gap is 36 - 10 = 26, so the father is twice as old when Arjun "
                        "reaches 26, which is 16 years from now. 13 years halves the 26-year gap "
                        "without subtracting 10, and 18 years halves 36."},
        {"text": "The sum of the present ages of 3 cousins is 33 years. What will the sum of "
                 "their ages be 4 years from now?",
         "answer": "45 years", "options": ["45 years", "37 years", "21 years", "49 years"],
         "hint": "Add the years elapsed for every one of the cousins.",
         "explanation": "All 3 gain 4 years each, adding 12 to 33 = 45 years. 37 years adds 4 "
                        "only once, and 21 years subtracts 12."},
        {"text": "The ages of P and Q are in the ratio 3:4 and add up to 42 years. How old will "
                 "Q be in 6 years?",
         "answer": "30 years", "options": ["30 years", "24 years", "18 years", "36 years"],
         "hint": "Find Q's age today from the ratio sum first, then add the future years.",
         "explanation": "7 parts = 42 gives Q = 4 x 6 = 24 today, and 24 + 6 = 30 years in 6 years. "
                        "24 years is Q's age now, and 18 years is P's age now."},
        {"text": "A grandfather's age is 4 times his grandson's age, and their ages add up to "
                 "60 years. How old is the grandfather?",
         "answer": "48 years", "options": ["48 years", "12 years", "15 years", "45 years"],
         "hint": "Add the grandson's one part to the grandfather's four parts before dividing "
                 "the total.",
         "explanation": "5 parts = 60 gives grandson 12 and grandfather 48. 12 years is the "
                        "grandson's age, and 15 divides 60 by 4 instead of 5."},
        {"text": "Mohan is 26 years old and Sohan is 32 years old. What was the ratio of Mohan's "
                 "age to Sohan's age 8 years ago?",
         "answer": "3:4", "options": ["3:4", "13:16", "2:3", "4:3"],
         "hint": "Subtract the years from both ages before simplifying the ratio.",
         "explanation": "8 years ago they were 18 and 24, giving 18:24 = 3:4. 13:16 skips "
                        "subtracting the 8 years, and 4:3 flips the ratio."},
        {"text": "Six years ago, Neetu was 23 and her husband was 27. What is the sum of their "
                 "ages today?",
         "answer": "62 years", "options": ["62 years", "50 years", "56 years", "58 years"],
         "hint": "Move both ages forward to today, then add.",
         "explanation": "Today Neetu is 29 and her husband is 33, summing to 62. 50 skips the "
                        "6 years elapsed, and 56 adds 6 only once."},
        {"text": "Reena is half as old as Meena, and Seema is 12 years old, which is one-third "
                 "of Meena's age. How old is Reena?",
         "answer": "18 years", "options": ["18 years", "36 years", "6 years", "24 years"],
         "hint": "Find Meena's age from Seema's first, then halve it.",
         "explanation": "Meena is 3 x 12 = 36, so Reena is 36 / 2 = 18. 36 is Meena's age, and "
                        "6 halves Seema's 12 directly."},
        {"text": "Ravi is 12 years old and his father is 3 times his age. How old will his "
                 "father be when Ravi is 20?",
         "answer": "44", "options": ["44", "60", "36", "52"],
         "hint": "Find the gap between their ages now; it never changes.",
         "explanation": "The father is 36 now, 24 years older than Ravi, so when Ravi is 20 "
                        "the father is 44. 60 keeps the 3 times ratio, which does not last, "
                        "and 36 is the father's age now."},
        {"text": "15 is added to a number and the result is doubled, giving 70. What is the "
                 "number?",
         "answer": "20", "options": ["20", "35", "55", "40"],
         "hint": "Undo the steps in reverse order.",
         "explanation": "Undo the doubling first: 70 / 2 = 35, then 35 - 15 = 20. 35 stops "
                        "before taking off the 15, and 55 takes off the 15 without halving."},
        {"text": "A pouch holds 35 coins made of 1-rupee and 2-rupee coins in the ratio 3:2. What "
                 "is the total value of the coins?",
         "answer": "Rs 49", "options": ["Rs 49", "Rs 56", "Rs 35", "Rs 70"],
         "hint": "Count how many coins of each value are in the pouch first, then find their "
                 "value.",
         "explanation": "5 parts = 35 gives 21 one-rupee coins (Rs 21) and 14 two-rupee coins "
                        "(Rs 28), total Rs 49. Rs 56 swaps the counts, and Rs 35 counts all as "
                        "1-rupee coins."},
        {"text": "The sum of three consecutive even numbers is 84. What is the largest of the "
                 "three?",
         "answer": "30", "options": ["30", "28", "26", "29"],
         "hint": "Find the middle even number from the sum, then step up by two.",
         "explanation": "The middle even number is 84 / 3 = 28, so the three are 26, 28 and 30. "
                        "28 is the middle number, 26 the smallest, and 29 adds 1 instead of 2."},
        {"text": "Vikram spends 1/4 of his money on a book and 2/5 on a bag, leaving Rs 140 "
                 "unspent. How much money did he have at first?",
         "answer": "Rs 400", "options": ["Rs 400", "Rs 210", "Rs 260", "Rs 280"],
         "hint": "Add the spent fractions over a common denominator, then take them from the whole.",
         "explanation": "He spent 1/4 + 2/5 = 13/20, leaving 7/20 = Rs 140, so he started with "
                        "140 x 20/7 = Rs 400. Rs 210 adds fractions wrongly as 3/9 = 1/3, and "
                        "Rs 260 is what he spent."},
        {"text": "A purse holds 20 coins, all Rs 2 or Rs 5, worth Rs 64 in all. How many Rs 5"
                 " coins are there?",
         "answer": "8", "options": ["8", "12", "13", "10"],
         "hint": "Suppose every coin were the smaller kind, then see what the difference must"
                 " come from.",
         "explanation": "Twenty Rs 2 coins would make Rs 40; each Rs 5 coin adds Rs 3, and "
                        "the extra Rs 24 needs 8 of them. 12 is the number of Rs 2 coins, and"
                        " 13 rounds 64 / 5 as if every coin were Rs 5."},
        {"text": "A student reads 3/8 of a book on Monday and 1/4 on Tuesday, leaving 60 pages "
                 "unread. How many pages are in the book?",
         "answer": "160 pages",
         "options": ["160 pages", "100 pages", "96 pages", "240 pages"],
         "hint": "Find the total fraction read so far, then match the leftover fraction to the "
                 "unread pages.",
         "explanation": "Read fraction is 3/8 + 2/8 = 5/8, leaving 3/8 = 60 pages, so full book "
                        "is 160 pages. 100 pages is pages read, and 96 uses 5/8 instead of 3/8."},
        {"text": "A group of 8 friends plans to share a Rs 1,200 cab fare equally, but 2 "
                 "friends drop out. How much extra does each remaining friend pay?",
         "answer": "Rs 50", "options": ["Rs 50", "Rs 200", "Rs 150", "Rs 100"],
         "hint": "Compare what each pays among the remaining group with the original share.",
         "explanation": "Originally 1,200 / 8 = Rs 150; now 1,200 / 6 = Rs 200, an extra Rs 50. "
                        "Rs 200 is the full new share, and Rs 150 is the original share."},
        {"text": "In a class of 40 students, 3/8 walk to school and 1/5 of the rest cycle. "
                 "How many students cycle?",
         "answer": "5", "options": ["5", "8", "25", "23"],
         "hint": "Find how many walk, then take the fraction of those who are left.",
         "explanation": "3/8 of 40 is 15, leaving 25, and 1/5 of 25 is 5. 8 takes 1/5 of the "
                        "whole class, 25 is everyone who does not walk, and 23 adds the "
                        "walkers to 8."},
        {"text": "Two-thirds of a number exceeds half of the same number by 14. What is the "
                 "number?",
         "answer": "84", "options": ["84", "28", "42", "70"],
         "hint": "Subtract the two fractions to find what part of the number equals the "
                 "difference.",
         "explanation": "2/3 - 1/2 = 1/6 of the number is 14, so the number is 6 x 14 = 84. "
                        "28 doubles 14, and 42 triples 14."},
    ],
}

# The pool is written in blocks of 20, one family each, in this order.
FAMILIES = ["Simple interest", "Percentages", "Profit and loss", "Ratio and proportion", "Averages",
            "Speed, distance and time", "Time and work", "Mixtures", "Partnership",
            "Ages and number shares"]
for _i, _question in enumerate(EASY_POOL["qa"]):
    _question["family"] = FAMILIES[_i // 20]

from backend.quiz.pool_notes import attach_notes  # noqa: E402

attach_notes(EASY_POOL["qa"])

# Questions drafted for the medium pool but rated easy against the rubric.
from backend.quiz.medium_pool import MOVED_TO_EASY  # noqa: E402

EASY_POOL["qa"].extend(dict(q) for q in MOVED_TO_EASY)

# Logical Reasoning's written questions (backend/quiz/lr_pools.py).
from backend.quiz.lr_pools import LR_EASY  # noqa: E402

EASY_POOL["lr"] = [dict(q) for q in LR_EASY]
