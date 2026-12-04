"""Study notes for each Quantitative Aptitude lesson: the idea, the method, and
worked examples.

Testers on 4 Dec 2026 found the notes template-driven: every lesson showed the
same topic-wide rules, mistakes and drills, one of them about compound
interest, which no lesson taught. Each lesson now teaches its own concepts,
including the related kinds of question the quizzes ask (profit and interest
are percentage questions; mixtures, partnership, ages and averages are
questions about parts of a total). The results and review pages point here
instead of repeating any of it.

Every worked example is recomputed in tests/test_lesson_notes.py. The examples
use numbers unlike the starting and check quizzes (backend/quiz/probe_sets.py).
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
}
