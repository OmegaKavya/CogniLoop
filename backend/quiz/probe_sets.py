"""Hand-written starting and check quizzes for the pilot (Quantitative Aptitude).

Two forms, A and B, matched item by item: each pair tests the same idea at the
same level with different numbers. A participant gets one form as the starting
quiz and the other as the check quiz, and the forms are given first equally
often, so whatever difference is left between them cancels out across
participants. Neither form is ever served in practice.

Each form runs from easy to hard: 2 easy, 4 medium, 4 hard. Easy here means
two steps with no trick, not a single sum. Every medium item has a common
mistake whose answer is among the options, and every hard item has a twist
that defeats the usual method, so few participants will score full marks on
the starting quiz and the check quiz has room to show a gain. Each item fits
the 60-second limit for a strong student. These two quizzes show no hints.
Where an answer is a decimal, another option is a decimal too, so the format
cannot give it away.

`note` says how to solve each item and what the wrong options catch. It is for
the analysis, and is shown to the participant only after their check quiz, so
the starting quiz cannot teach the check quiz's matching item.
"""

PROBE_FORMS = {
    "qa": {
        "A": [
            {"level": "easy",
             "text": "A shirt marked at Rs 1,200 is sold at a 15% discount, and 10% tax is then "
                     "added to the discounted price. What does the customer pay?",
             "answer": "Rs 1,122", "options": ["Rs 1,122", "Rs 1,140", "Rs 1,020", "Rs 1,110"],
             "note": "1,200 x 0.85 = 1,020, then x 1.1 = 1,122. Rs 1,140 nets the two percentages "
                     "to 5% off; Rs 1,020 leaves out the tax."},
            {"level": "easy",
             "text": "The ratio of boys to girls in a class is 4:5, and there are 12 more girls than "
                     "boys. How many students are in the class?",
             "answer": "108", "options": ["108", "60", "48", "120"],
             "note": "The difference is one part, so one part is 12 and 9 parts make 108. 60 is the "
                     "girls only, 48 the boys only."},
            {"level": "medium",
             "text": "A price rises by 25% and then falls by 20%. Compared with the original, the "
                     "final price is:",
             "answer": "the same", "options": ["the same", "5% higher", "5% lower", "4% higher"],
             "note": "1.25 x 0.8 = 1. 5% higher subtracts the percentages instead of multiplying."},
            {"level": "medium",
             "text": "A car drives from P to Q at 30 km/h and returns by the same road at 60 km/h. "
                     "What is its average speed for the round trip?",
             "answer": "40 km/h", "options": ["40 km/h", "45 km/h", "42 km/h", "50 km/h"],
             "note": "Total distance over total time: 2 x 30 x 60 / 90 = 40. 45 km/h averages the "
                     "two speeds, but more time is spent at the slower one."},
            {"level": "medium",
             "text": "A and B together finish a job in 12 days. A alone takes 20 days. How long "
                     "would B take alone?",
             "answer": "30 days", "options": ["30 days", "8 days", "32 days", "24 days"],
             "note": "Subtract the daily rates: 1/12 - 1/20 = 1/30. 8 days subtracts the days."},
            {"level": "medium",
             "text": "A shopkeeper sells a lamp for Rs 1,500 at a 25% profit. What did the lamp "
                     "cost him?",
             "answer": "Rs 1,200", "options": ["Rs 1,200", "Rs 1,125", "Rs 1,250", "Rs 1,275"],
             "note": "1,500 / 1.25 = 1,200. Rs 1,125 takes 25% of the selling price, but profit "
                     "is a percentage of cost."},
            {"level": "hard",
             "text": "A shopkeeper's scale is rigged: when it shows 1 kg, the customer actually gets "
                     "900 g. He sells at 10% below the cost price. What is his profit or loss?",
             "answer": "No profit, no loss",
             "options": ["No profit, no loss", "10% loss", "1% loss", "10% profit"],
             "note": "He is paid 90% of the cost of 1 kg for goods that cost him 90% of it. 10% "
                     "profit counts only the scale, 10% loss only the discount, and 1% loss treats "
                     "the scale as a 10% gain and multiplies 1.1 by 0.9."},
            {"level": "hard",
             "text": "Two people start walking towards each other from points 60 km apart, at 4 "
                     "km/h and 6 km/h. At the same moment a dog starts running back and forth "
                     "between them at 15 km/h until they meet. How far does the dog run in total?",
             "answer": "90 km", "options": ["90 km", "60 km", "45 km", "75 km"],
             "note": "They meet after 60 / 10 = 6 hours, and the dog runs all that time: 6 x 15 = "
                     "90 km. Adding up the separate legs is the trap."},
            {"level": "hard",
             "text": "A, B and C can do a job in 20, 30 and 60 days. A works every day, and B and C "
                     "join him on every third day. In how many days is the job done?",
             "answer": "15 days", "options": ["15 days", "10 days", "12 days", "18 days"],
             "note": "Each 3-day cycle does 3/20 + 1/30 + 1/60 = 1/5, so 5 cycles. 10 days has all "
                     "three working every day."},
            {"level": "hard",
             "text": "A train passes a man walking at 6 km/h in the same direction in 18 seconds, "
                     "and a man walking at 6 km/h towards it in 12 seconds. What is the train's "
                     "speed?",
             "answer": "30 km/h", "options": ["30 km/h", "36 km/h", "24 km/h", "42 km/h"],
             "note": "The train's length is the same both times: 18(v - 6) = 12(v + 6), so v = 30. "
                     "The train is 120 m long."},
        ],
        "B": [
            {"level": "easy",
             "text": "A jacket marked at Rs 2,000 is sold at a 20% discount, and 5% tax is then "
                     "added to the discounted price. What does the customer pay?",
             "answer": "Rs 1,680", "options": ["Rs 1,680", "Rs 1,700", "Rs 1,600", "Rs 1,660"],
             "note": "2,000 x 0.8 = 1,600, then x 1.05 = 1,680. Rs 1,700 nets the two percentages "
                     "to 15% off; Rs 1,600 leaves out the tax."},
            {"level": "easy",
             "text": "The ratio of cats to dogs in a shelter is 3:7, and there are 28 more dogs "
                     "than cats. How many animals are in the shelter?",
             "answer": "70", "options": ["70", "49", "21", "98"],
             "note": "The difference is 4 parts, so one part is 7 and 10 parts make 70. 49 is the "
                     "dogs only, 21 the cats only."},
            {"level": "medium",
             "text": "A price rises by 50% and then falls by 30%. Compared with the original, the "
                     "final price is:",
             "answer": "5% higher", "options": ["5% higher", "20% higher", "the same", "5% lower"],
             "note": "1.5 x 0.7 = 1.05. 20% higher subtracts the percentages instead of "
                     "multiplying."},
            {"level": "medium",
             "text": "A cyclist rides to a village at 12 km/h and back by the same road at 24 km/h. "
                     "What is the average speed for the whole trip?",
             "answer": "16 km/h", "options": ["16 km/h", "18 km/h", "17 km/h", "15 km/h"],
             "note": "Total distance over total time: 2 x 12 x 24 / 36 = 16. 18 km/h averages the "
                     "two speeds, but more time is spent at the slower one."},
            {"level": "medium",
             "text": "Two pipes together fill a tank in 6 hours. One of them alone takes 10 hours. "
                     "How long does the other take alone?",
             "answer": "15 hours", "options": ["15 hours", "4 hours", "16 hours", "12 hours"],
             "note": "Subtract the hourly rates: 1/6 - 1/10 = 1/15. 4 hours subtracts the times."},
            {"level": "medium",
             "text": "A trader sells a chair for Rs 1,020 at a 15% loss. What did the chair cost "
                     "him?",
             "answer": "Rs 1,200", "options": ["Rs 1,200", "Rs 1,173", "Rs 1,150", "Rs 1,250"],
             "note": "1,020 / 0.85 = 1,200. Rs 1,173 adds 15% to the selling price, but loss is a "
                     "percentage of cost."},
            {"level": "hard",
             "text": "A trader's scale is rigged: when it shows 1 kg, the customer actually gets "
                     "800 g. He sells at 10% below the cost price. What is his profit or loss?",
             "answer": "12.5% profit",
             "options": ["12.5% profit", "10% profit", "2.5% profit", "20% profit"],
             "note": "He is paid 90% of the cost of 1 kg for goods that cost him 80% of it: "
                     "0.9 / 0.8 = 1.125. 10% profit nets 20% and 10%, and 20% profit leaves out "
                     "the discount."},
            {"level": "hard",
             "text": "Two cyclists start towards each other from towns 90 km apart, at 10 km/h and "
                     "20 km/h. At the same moment a bird starts flying back and forth between them "
                     "at 40 km/h until they meet. How far does the bird fly in total?",
             "answer": "120 km", "options": ["120 km", "90 km", "80 km", "160 km"],
             "note": "They meet after 90 / 30 = 3 hours, and the bird flies all that time: 3 x 40 "
                     "= 120 km. Adding up the separate legs is the trap."},
            {"level": "hard",
             "text": "A, B and C can do a job in 24, 36 and 72 days. A works every day, and B and C "
                     "join him on every third day. In how many days is the job done?",
             "answer": "18 days", "options": ["18 days", "12 days", "15 days", "20 days"],
             "note": "Each 3-day cycle does 3/24 + 1/36 + 1/72 = 1/6, so 6 cycles. 12 days has all "
                     "three working every day."},
            {"level": "hard",
             "text": "A train passes a cyclist riding at 9 km/h in the same direction in 20 "
                     "seconds, and a cyclist riding at 9 km/h towards it in 12 seconds. What is "
                     "the train's speed?",
             "answer": "36 km/h", "options": ["36 km/h", "45 km/h", "27 km/h", "30 km/h"],
             "note": "The train's length is the same both times: 20(v - 9) = 12(v + 9), so v = 36. "
                     "The train is 150 m long."},
        ],
    },
}


def probe_form(topic_id, form):
    """The questions of one form, or None when the topic has no written forms."""
    return (PROBE_FORMS.get(topic_id) or {}).get(form)


def probe_texts(topic_id):
    """Every question text in a topic's forms, so practice can avoid them."""
    forms = PROBE_FORMS.get(topic_id) or {}
    return [q["text"] for items in forms.values() for q in items]
