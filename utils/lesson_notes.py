"""Study notes for each lesson of Quantitative Aptitude and Logical Reasoning:
the idea, the method, and worked examples.

Each lesson teaches its own concepts rather than topic-wide rules, including
the related kinds of question the quizzes ask (profit and interest
are percentage questions; mixtures, partnership, ages and averages are
questions about parts of a total). The results and review pages point here
instead of repeating any of it.

Every worked example is recomputed in tests/test_lesson_notes.py. The examples
use numbers unlike the starting and check quizzes (backend/quiz/probe_sets.py),
and the reasoning notes avoid the kinds kept for those quizzes: relations
written as symbols, two people swapping places, a table where people sit
opposite, a walk that closes a 5-12-13 or 8-15-17 triangle, and codes whose
shift grows along the word.

Each reasoning section teaches one family of questions, in the order of
LR_LESSON_OF (backend/quiz/revision.py), and says how its drawn figures work.
"""

LESSON_NOTES = {
    "qa": [
        {   # Percentages
            "sections": [
                {
                    "title": "Percentages and percentage change",
                    "idea": "A percentage is a number out of 100. In every percentage question, "
                            "first decide which number counts as the 100: for a change, it is the "
                            "value you started from.",
                    "steps": [
                        "Turn each change into a multiplier: up 20% is x 1.2, down 15% is x 0.85.",
                        "For changes one after another, multiply the multipliers. Never add the "
                        "percentages.",
                        "Percentage change = change / starting value x 100.",
                    ],
                    "examples": [
                        {"q": "A phone costs Rs 15,000. Its price rises 10% and then falls 10%. "
                              "What does it cost now?",
                         "working": "15,000 x 1.1 = 16,500. Then 16,500 x 0.9 = 14,850. It ends "
                                    "Rs 150 below where it started, because the 10% fall is taken "
                                    "on the larger price."},
                        {"q": "A value goes from 450 to 540. What is the percentage increase?",
                         "working": "The increase is 90. Divide by the starting value: 90 / 450 "
                                    "= 0.2, so 20%. Dividing by 540 instead gives 16.7%, the "
                                    "usual mistake."},
                    ],
                },
                {
                    "title": "Profit, loss and discount",
                    "idea": "Profit and loss percentages are taken on the cost price. A discount "
                            "is taken on the marked price. Mixing up the two bases is where most "
                            "marks go.",
                    "steps": [
                        "Profit % = profit / cost price x 100.",
                        "Selling price = cost price x (1 + profit %), or x (1 - loss %).",
                        "To find the cost from the selling price, divide by that multiplier.",
                    ],
                    "examples": [
                        {"q": "An item bought for Rs 800 is sold for Rs 920. What is the profit "
                              "percentage?",
                         "working": "Profit = 920 - 800 = 120. 120 / 800 = 0.15, so 15%."},
                        {"q": "A bag is sold for Rs 1,380 at a 15% profit. What did it cost?",
                         "working": "Selling price = cost x 1.15, so cost = 1,380 / 1.15 = "
                                    "Rs 1,200. Taking 15% off 1,380 instead gives Rs 1,173, "
                                    "which is wrong because the 15% was on the cost."},
                        {"q": "A coat marked at Rs 2,500 is sold at a 12% discount. What is the "
                              "selling price?",
                         "working": "2,500 x 0.88 = Rs 2,200."},
                    ],
                },
                {
                    "title": "Simple interest",
                    "idea": "Simple interest adds the same amount every year, worked out on the "
                            "original sum only. Compound interest also earns interest on earlier "
                            "interest, so it grows faster.",
                    "steps": [
                        "Interest = principal x rate x years / 100.",
                        "Amount = principal + interest.",
                    ],
                    "examples": [
                        {"q": "Rs 6,000 is lent at 7% simple interest a year for 4 years. What "
                              "is the amount at the end?",
                         "working": "Interest = 6,000 x 7 x 4 / 100 = 1,680. Amount = 6,000 + "
                                    "1,680 = Rs 7,680."},
                        {"q": "At 10% a year for 2 years, how do simple and compound interest "
                              "on Rs 1,000 differ?",
                         "working": "Simple: 100 each year, so 200. Compound: 100 in year one, "
                                    "then 10% of 1,100 = 110 in year two, so 210. The extra 10 is "
                                    "interest on the first year's interest."},
                    ],
                },
            ],
            "mistakes": [
                "Dividing a change by the new value instead of the starting value.",
                "Adding successive percentages: up 20% then down 20% is not back to the start.",
                "Taking profit as a percentage of the selling price.",
            ],
        },
        {   # Ratio and Proportion
            "sections": [
                {
                    "title": "Ratios: work out one part",
                    "idea": "A ratio counts parts, not amounts. 5:7 means 12 equal parts in "
                            "total. Find what one part is worth, then everything else follows.",
                    "steps": [
                        "Add the parts. If you are given a difference, use the difference in "
                        "parts instead.",
                        "Divide the known amount by that number of parts to get one part.",
                        "Multiply one part by each share's number of parts.",
                    ],
                    "examples": [
                        {"q": "Rs 1,440 is shared in the ratio 5:7. What is the larger share?",
                         "working": "5 + 7 = 12 parts, so one part is 1,440 / 12 = 120. The "
                                    "larger share is 7 x 120 = Rs 840."},
                        {"q": "Two numbers are in the ratio 3:8, and the larger is 25 more than "
                              "the smaller. What is the smaller?",
                         "working": "The difference is 8 - 3 = 5 parts, so 5 parts = 25 and one "
                                    "part is 5. The smaller is 3 x 5 = 15."},
                    ],
                },
                {
                    "title": "Partnership",
                    "idea": "Profit is shared in the ratio of money put in multiplied by how "
                            "long it stayed in.",
                    "steps": [
                        "For each partner, multiply the amount by the months.",
                        "Simplify those products to a ratio, then share the profit by it.",
                    ],
                    "examples": [
                        {"q": "A puts in Rs 4,000 for 12 months and B puts in Rs 6,000 for 6 "
                              "months. How is a profit of Rs 3,500 shared?",
                         "working": "A: 4,000 x 12 = 48,000. B: 6,000 x 6 = 36,000. The ratio "
                                    "is 4:3, so 7 parts and one part is 500. A gets Rs 2,000 and "
                                    "B gets Rs 1,500."},
                    ],
                },
                {
                    "title": "Mixtures",
                    "idea": "The mixture's price lies between the two prices, closer to the one "
                            "there is more of. The quantities are in the ratio of the distances "
                            "from the mixture's price.",
                    "steps": [
                        "Cheaper : dearer = (dearer price - mixture price) : (mixture price - "
                        "cheaper price).",
                        "For a solution, track the amount of the pure substance, which does not "
                        "change when only water is added or removed.",
                    ],
                    "examples": [
                        {"q": "Tea at Rs 200 a kg and Rs 300 a kg is mixed to cost Rs 240 a kg. "
                              "In what ratio?",
                         "working": "(300 - 240) : (240 - 200) = 60 : 40 = 3:2, cheaper to "
                                    "dearer. Check: 3 kg x 200 + 2 kg x 300 = 1,200 for 5 kg, "
                                    "which is 240 a kg."},
                        {"q": "20 litres of a solution are 30% salt. 10 litres of water are "
                              "added. What percentage is salt now?",
                         "working": "Salt = 30% of 20 = 6 litres, and it stays 6. The new "
                                    "total is 30 litres, so 6 / 30 = 20%."},
                    ],
                },
                {
                    "title": "Ages and averages",
                    "idea": "The difference between two people's ages never changes, and both "
                            "get older by the same number of years. For averages, work with the "
                            "total, which is average x count.",
                    "steps": [
                        "Ages: write each age at the time the question talks about, then form "
                        "one equation.",
                        "Averages: total = average x count. Removing or adding a value changes "
                        "the total by exactly that value.",
                    ],
                    "examples": [
                        {"q": "A father is 30 years older than his son. In 5 years he will be 3 "
                              "times as old. How old is the son now?",
                         "working": "Son now = s, father = s + 30. In 5 years: s + 35 = 3(s + "
                                    "5), so s + 35 = 3s + 15 and s = 10. Check: 45 and 15."},
                        {"q": "Five numbers average 24. One is removed and the other four "
                              "average 21. What was removed?",
                         "working": "Total before = 5 x 24 = 120. Total after = 4 x 21 = 84. "
                                    "The removed number is 120 - 84 = 36."},
                    ],
                },
            ],
            "mistakes": [
                "Splitting by the number of people instead of the number of parts.",
                "In a partnership, using the money and forgetting the months.",
                "Averaging two group averages when the groups are different sizes.",
            ],
        },
        {   # Speed, Distance and Time
            "sections": [
                {
                    "title": "Speed, distance and time",
                    "idea": "Distance = speed x time. Most mistakes are units: put everything "
                            "in km and hours, or in metres and seconds, before dividing.",
                    "steps": [
                        "km/h to m/s: multiply by 5/18. m/s to km/h: multiply by 18/5.",
                        "Average speed = total distance / total time, never the average of the "
                        "speeds.",
                    ],
                    "examples": [
                        {"q": "A car covers 54 km in 1 hour 30 minutes. What is its speed in "
                              "metres per second?",
                         "working": "54 / 1.5 = 36 km/h. 36 x 5/18 = 10 m/s."},
                        {"q": "A bus goes 120 km at 40 km/h and comes back at 60 km/h. What is "
                              "its average speed?",
                         "working": "Time out = 3 hours, time back = 2 hours. 240 km / 5 hours "
                                    "= 48 km/h, not 50: more of the time is spent at the slower "
                                    "speed."},
                    ],
                },
                {
                    "title": "Trains, relative speed and boats",
                    "idea": "A train has to cover its own length as well. When two things move, "
                            "use their relative speed: subtract for the same direction, add for "
                            "opposite directions.",
                    "steps": [
                        "Passing a pole or a person: distance = the train's length.",
                        "Passing a platform or another train: add the two lengths.",
                        "Boats: downstream speed = boat + stream, upstream = boat - stream.",
                    ],
                    "examples": [
                        {"q": "A 200 m train at 72 km/h crosses a 100 m platform. How long does "
                              "it take?",
                         "working": "72 km/h = 20 m/s. Distance = 200 + 100 = 300 m. Time = "
                                    "300 / 20 = 15 seconds."},
                        {"q": "Trains 150 m and 100 m long run towards each other at 50 km/h and "
                              "40 km/h. How long do they take to pass each other?",
                         "working": "Relative speed = 50 + 40 = 90 km/h = 25 m/s. Distance = "
                                    "150 + 100 = 250 m. Time = 250 / 25 = 10 seconds."},
                        {"q": "A boat goes 10 km/h in still water and the stream flows at 2 "
                              "km/h. How long does 24 km downstream take?",
                         "working": "Downstream speed = 10 + 2 = 12 km/h. 24 / 12 = 2 hours."},
                    ],
                },
            ],
            "mistakes": [
                "Averaging two speeds when the times at each speed differ.",
                "Leaving out the train's own length.",
                "Dividing km by m/s, or metres by km/h.",
            ],
        },
        {   # Time and Work
            "sections": [
                {
                    "title": "Rates, not days",
                    "idea": "Turn every 'finishes in n days' into a rate: 1/n of the job each "
                            "day. Rates add when people work together; days never do.",
                    "steps": [
                        "Rate = 1 / days.",
                        "Add the rates of everyone working together.",
                        "Time = work left / combined rate. A whole job is 1.",
                    ],
                    "examples": [
                        {"q": "A finishes a job in 12 days and B in 24 days. How long together?",
                         "working": "1/12 + 1/24 = 2/24 + 1/24 = 3/24 = 1/8. So 8 days."},
                        {"q": "A and B together finish a job in 10 days, and A alone in 15. How "
                              "long does B take alone?",
                         "working": "B's rate = 1/10 - 1/15 = 3/30 - 2/30 = 1/30. So 30 days."},
                        {"q": "A takes 20 days and B 30 days. They work together for 6 days, "
                              "then B leaves. How long does A take to finish?",
                         "working": "Together: 1/20 + 1/30 = 1/12 a day, so 6 days do 6/12 = "
                                    "1/2 the job. A does the other 1/2 at 1/20 a day: 10 days."},
                    ],
                },
                {
                    "title": "Pipes and groups of workers",
                    "idea": "A pipe that empties is a negative rate. For groups, count "
                            "person-days: the total work stays the same however it is split.",
                    "steps": [
                        "Filling pipes add their rates; an emptying pipe or leak subtracts.",
                        "People x days = the same total, so more people take fewer days.",
                    ],
                    "examples": [
                        {"q": "One pipe fills a tank in 6 hours and another empties it in 9. "
                              "With both open, how long does the tank take to fill?",
                         "working": "1/6 - 1/9 = 3/18 - 2/18 = 1/18. So 18 hours."},
                        {"q": "8 people finish a job in 15 days. How long would 12 people take?",
                         "working": "8 x 15 = 120 person-days. 120 / 12 = 10 days."},
                    ],
                },
            ],
            "mistakes": [
                "Adding or averaging the days instead of the rates.",
                "Adding a leak's rate instead of subtracting it.",
                "Thinking more people means more days.",
            ],
        },
    ],
    "lr": [
        {   # Series and analogies
            "sections": [
                {
                    "title": "Number series",
                    "idea": "Every series has one rule that makes each term from the ones "
                            "before it. Look at the gaps between neighbouring terms first: most "
                            "rules show up there.",
                    "steps": [
                        "Write the gaps under the series. If they are equal, add the gap again. "
                        "If they change in a pattern, continue the gaps first.",
                        "If the gaps grow too fast, try multiplying: x 2, x 3, or x 2 then + 1.",
                        "If the terms go up and down, split them into the odd and the even "
                        "places and solve each half on its own.",
                        "In a figure (numbers in shapes or in a grid), the same rule works in "
                        "every complete panel, row or column. Find it in one, test it on a "
                        "second, then use it where the question mark is.",
                    ],
                    "examples": [
                        {"q": "Find the next term: 3, 4, 6, 10, 18, ?",
                         "working": "The gaps are 1, 2, 4, 8, each double the one before. The "
                                    "next gap is 16, so the next term is 18 + 16 = 34."},
                        {"q": "Find the next term: 2, 5, 11, 23, 47, ?",
                         "working": "The gaps 3, 6, 12, 24 double, but the rule is shorter as "
                                    "x 2 + 1: 2 x 2 + 1 = 5, 5 x 2 + 1 = 11, and so on. "
                                    "47 x 2 + 1 = 95."},
                        {"q": "Find the next term: 1, 20, 3, 17, 5, 14, ?",
                         "working": "The terms go up and down, so split them. Odd places: 1, 3, "
                                    "5. Even places: 20, 17, 14. The next term is in an odd "
                                    "place, so it is 7."},
                        {"q": "A grid has the rows 3, 4, 12 and 5, 2, 10 and 6, 3, ?. Which "
                              "number replaces the question mark?",
                         "working": "In each complete row the third number is the first times "
                                    "the second: 3 x 4 = 12 and 5 x 2 = 10. So 6 x 3 = 18."},
                    ],
                },
                {
                    "title": "Letter series",
                    "idea": "Turn letters into their places in the alphabet, A = 1 to Z = 26, "
                            "and it becomes a number series. After Z, count on from A again.",
                    "steps": [
                        "Remember EJOTY: E = 5, J = 10, O = 15, T = 20, Y = 25. Count from the "
                        "nearest one instead of from A.",
                        "Opposite letters add up to 27: A and Z, B and Y, M and N.",
                        "Write the gaps as numbers. For groups of letters, follow each place "
                        "in the group on its own.",
                        "On a letter wheel, start at the arrow and read round the circle in "
                        "the direction it says; the step between neighbours is the rule.",
                    ],
                    "examples": [
                        {"q": "Find the next letter: B, E, I, N, ?",
                         "working": "B = 2, E = 5, I = 9, N = 14. The gaps are 3, 4, 5, so the "
                                    "next is 6: 14 + 6 = 20, which is T."},
                        {"q": "Find the next group: AC, FH, KM, ?",
                         "working": "A = 1, F = 6, K = 11: the first letters go up by 5, and so "
                                    "do the second letters (C, H, M). The next group is PR."},
                        {"q": "Find the next letter: P, T, X, ?",
                         "working": "Each letter is 4 places after the one before. X = 24, and "
                                    "24 + 4 = 28 is past Z, so take away 26: 2, which is B."},
                    ],
                },
                {
                    "title": "Analogies",
                    "idea": "Find the rule that turns the first item into the second, then do "
                            "the same to the third. If two options fit, the rule is not exact "
                            "enough yet.",
                    "steps": [
                        "Numbers: try the square, the cube, times a fixed number, and the "
                        "square or cube plus or minus a little.",
                        "Words: say the link as a sentence (a doctor works in a hospital) and "
                        "test each option in the same sentence.",
                        "Figures: list every change from the first figure to the second (a "
                        "turn, a flip, shading moving, a side or a dot added), then make all "
                        "of them to the third.",
                    ],
                    "examples": [
                        {"q": "3 : 26 :: 5 : ?",
                         "working": "26 is one less than 27, the cube of 3. So the rule is "
                                    "cube minus 1, and 5 gives 125 - 1 = 124."},
                        {"q": "Doctor : Hospital :: Teacher : ?",
                         "working": "A doctor works in a hospital, so a teacher works in a "
                                    "school. The answer is School."},
                        {"q": "A square with its top half shaded becomes a square with its right "
                              "half shaded. What does a circle with its top half shaded become?",
                         "working": "The shading moved from the top to the right: a quarter "
                                    "turn clockwise. So the circle gets its right half shaded."},
                    ],
                },
                {
                    "title": "Odd one out",
                    "idea": "Three options share a property and one does not. Find a property "
                            "that splits them three to one, then make sure no other property "
                            "picks out a different option.",
                    "steps": [
                        "Numbers: prime or not, a square or a cube, even or odd, the sum of "
                        "the digits, divisible by the same number.",
                        "Letter groups: write the alphabet places and compare the gaps.",
                        "Words: the group they belong to, such as three fruits and a "
                        "vegetable.",
                        "Figures: count sides, lines, dots and shaded parts, and check which "
                        "way each figure points.",
                    ],
                    "examples": [
                        {"q": "Which is the odd one out: 121, 169, 225, 289?",
                         "working": "All four are squares: 11, 13, 15 and 17 squared. 11, 13 "
                                    "and 17 are prime, 15 is not, so 225 is the odd one out."},
                        {"q": "Which is the odd one out: Mercury, Venus, Moon, Mars?",
                         "working": "Mercury, Venus and Mars are planets. The Moon goes round "
                                    "the Earth, so it is the odd one out."},
                    ],
                },
            ],
            "mistakes": [
                "Using the first rule that fits two terms without checking it on all of them.",
                "Counting letters from A every time instead of using EJOTY.",
                "Choosing an odd one out by a property that also picks out another option.",
            ],
        },
        {   # Coding and decoding
            "sections": [
                {
                    "title": "Letter coding",
                    "idea": "Write the word above its code, letter by letter, and turn each "
                            "change into a number of places. The same rule then codes any word.",
                    "steps": [
                        "Find each letter's shift: +1, +3, -2. The shift may be the same for "
                        "every letter or follow a pattern along the word.",
                        "If the shifts make no sense, try opposite letters (A and Z, B and Y), "
                        "or compare the code with the word written backwards.",
                        "Use the same shift for the same place in the new word. To decode, "
                        "shift the other way.",
                        "In a letter grid, find each letter and read off its row and column "
                        "the way the question says.",
                    ],
                    "examples": [
                        {"q": "In a code, CAT is written as FDW. How is DOG written?",
                         "working": "C to F, A to D, T to W: every letter moves 3 places on. "
                                    "D, O, G become G, R, J, so DOG is GRJ."},
                        {"q": "In a code, GOLD is written as TLOW. How is SILK written?",
                         "working": "G (7) and T (20) add up to 27, and so do O and L, L and O, "
                                    "D and W: each letter becomes its opposite. S, I, L, K "
                                    "become H, R, O, P, so SILK is HROP."},
                    ],
                },
                {
                    "title": "Number coding",
                    "idea": "Most number codes use each letter's place in the alphabet, "
                            "sometimes changed in the same way for every letter, or added up for "
                            "the whole word.",
                    "steps": [
                        "Write each letter's place under it and compare with the code.",
                        "If every number is the place plus or times the same number, do the "
                        "same to the new word.",
                        "If the whole word has one number, try the sum of the places.",
                    ],
                    "examples": [
                        {"q": "If BAD is coded 3-2-5, how is CAGE coded?",
                         "working": "B, A, D are 2, 1, 4, and each code is one more. C, A, G, E "
                                    "are 3, 1, 7, 5, so CAGE is 4-2-8-6."},
                        {"q": "If ACE is coded 9, what is the code for BIG?",
                         "working": "A + C + E = 1 + 3 + 5 = 9, the sum of the places. B + I + "
                                    "G = 2 + 9 + 7 = 18."},
                    ],
                },
            ],
            "mistakes": [
                "Finding the shift from the first letter only, without checking the others.",
                "Going past Z without starting again from A.",
                "Shifting the wrong way when decoding a coded word back into the word.",
            ],
        },
        {   # Blood relations and directions
            "sections": [
                {
                    "title": "Blood relations",
                    "idea": "Draw the family as you read: each generation on its own level, a "
                            "line between husband and wife, and a person's gender marked only "
                            "when the words fix it.",
                    "steps": [
                        "Break a long phrase into links from the speaker outwards: 'my "
                        "mother's brother's son' is my mother's brother, then his son.",
                        "Answer from the person the question asks about, which is often not "
                        "the speaker.",
                        "Never take a gender from a name. Words such as he, she, son, sister "
                        "and wife fix it.",
                    ],
                    "examples": [
                        {"q": "Pointing to a man, a woman says, 'His mother is the only "
                              "daughter of my mother.' How is the man related to her?",
                         "working": "The only daughter of her mother is the woman herself. So "
                                    "she is his mother, and he is her son."},
                        {"q": "A is B's sister. C is B's mother. D is C's father. How is A "
                              "related to D?",
                         "working": "C is the mother of A and B, and D is C's father, so D is "
                                    "A's grandfather. A is a sister, so female: A is D's "
                                    "granddaughter."},
                    ],
                },
                {
                    "title": "Direction sense",
                    "idea": "Draw the walk with north at the top. A turn is right or left of "
                            "the way the person is facing at that moment, not of the page.",
                    "steps": [
                        "Right turns go clockwise: north, east, south, west. Left turns go the "
                        "other way.",
                        "Keep two totals: metres east (west counts as minus) and metres north "
                        "(south counts as minus).",
                        "The distance from the start is the straight line: if one total is "
                        "zero it is the other; if not, take the square root of the sum of "
                        "their squares.",
                        "Shadows: in the morning the sun is in the east, so shadows fall "
                        "west; in the evening they fall east.",
                    ],
                    "examples": [
                        {"q": "Meena walks 10 m south, turns left and walks 6 m, then turns left "
                              "and walks 18 m. How far is she from the start, and in which "
                              "direction?",
                         "working": "Facing south, a left turn faces east: 6 m east. Facing "
                                    "east, a left turn faces north: 18 m north. After 10 m "
                                    "south and 18 m north she is 8 m north and 6 m east of the "
                                    "start. The square root of 36 + 64 is 10: she is 10 m "
                                    "away, to the north-east."},
                        {"q": "Facing north, a man turns right, then right again, then left. "
                              "Which way does he face?",
                         "working": "Right from north is east. Right from east is south. Left "
                                    "from south is east. He faces east."},
                    ],
                },
            ],
            "mistakes": [
                "Turning as if the person always faced north.",
                "Taking a person's gender from their name.",
                "Adding up the lengths walked instead of finding the straight-line distance.",
            ],
        },
        {   # Seating and ranking arrangements
            "sections": [
                {
                    "title": "Ranking and order",
                    "idea": "A person counted from both ends is counted twice. So if someone "
                            "is p-th from one end and q-th from the other, the row has p + q - "
                            "1 people.",
                    "steps": [
                        "Total = rank from one end + rank from the other end - 1.",
                        "Rank from the other end = total - rank + 1.",
                        "People between two others: count both from the same end, take the "
                        "difference, and subtract 1.",
                        "For taller, heavier or older clues, write everyone in one chain from "
                        "most to least before answering.",
                    ],
                    "examples": [
                        {"q": "Ravi is 14th from the top of his class and 23rd from the bottom. "
                              "How many students are in the class?",
                         "working": "14 + 23 - 1 = 36. Ravi was counted in both numbers, so "
                                    "one is taken away."},
                        {"q": "In a row of 40 people, A is 12th from the left and B is 15th from "
                              "the right. How many people stand between them?",
                         "working": "B from the left: 40 - 15 + 1 = 26. Between the 12th and "
                                    "the 26th: 26 - 12 - 1 = 13 people."},
                        {"q": "P is taller than Q. R is shorter than Q. S is taller than P. Who "
                              "is the shortest?",
                         "working": "One chain from tallest: S, P, Q, R. R is the shortest."},
                    ],
                },
                {
                    "title": "Seating arrangement",
                    "idea": "Draw the seats first. Place the clue that fixes someone exactly, "
                            "build the others around it, and when a clue allows two places, "
                            "draw both until a later clue rules one out.",
                    "steps": [
                        "In a row facing north, a person's right is your right as you look at "
                        "the drawing. Facing south, it is the other way.",
                        "Around a table, facing the centre, a person's right is anticlockwise "
                        "on the drawing; facing outwards, it is clockwise.",
                        "'Immediately to the right' is the next seat; 'second to the right' "
                        "skips one.",
                        "Use fixed clues (an end seat, next to) first, and 'not next to' clues "
                        "last, to rule cases out.",
                    ],
                    "examples": [
                        {"q": "Five friends sit in a row facing north. B sits at the right end. "
                              "D sits immediately to the left of B. A sits in the middle. E is "
                              "not next to A. Who sits at the left end?",
                         "working": "Number the seats 1 to 5 from the left. B is 5, D is 4, A "
                                    "is 3. C and E take seats 1 and 2, and E cannot be next to "
                                    "A in seat 2, so E is in seat 1, at the left end."},
                    ],
                },
            ],
            "mistakes": [
                "Forgetting to take away 1 when adding ranks from both ends.",
                "Using your own left and right instead of the seated person's.",
                "Dropping a possible arrangement before a clue has ruled it out.",
            ],
        },
    ],
}
