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

from backend.quiz.figures import seen_key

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
             "text": "A price rises by 20% and then falls by 15%. Compared with the original, the "
                     "final price is:",
             "answer": "2% higher", "options": ["2% higher", "5% higher", "3% lower", "the same"],
             "note": "1.20 x 0.85 = 1.02 (2% higher). 5% higher subtracts the percentages (20 - 15), "
                     "3% lower multiplies 20% by 15%, and 'the same' assumes they balance out."},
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
             "note": "Subtract the daily rates: 1/12 - 1/20 = 1/30. 8 days subtracts the days, "
                     "and 32 days adds 12 and 20."},
            {"level": "medium",
             "text": "A shopkeeper sells a lamp for Rs 1,500 at a 25% profit. What did the lamp "
                     "cost him?",
             "answer": "Rs 1,200", "options": ["Rs 1,200", "Rs 1,125", "Rs 1,250", "Rs 1,275"],
             "note": "1,500 / 1.25 = 1,200. Rs 1,125 takes 25% of the selling price, but profit "
                     "is a percentage of cost."},
            {"level": "hard",
             "text": "A shopkeeper's scale is rigged: when it shows 1 kg, the customer actually gets "
                     "900 g. He prices his goods 10% below his cost price per kg. What is his profit "
                     "or loss?",
             "answer": "No profit, no loss",
             "options": ["No profit, no loss", "10% loss", "1% loss", "10% profit"],
             "note": "He is paid 90% of the cost of 1 kg for goods that cost him 90% of it. 10% "
                     "profit counts only the scale, 10% loss only the discount, and 1% loss treats "
                     "the scale as a 10% gain and multiplies 1.1 by 0.9."},
            {"level": "hard",
             "text": "A bus travels at 50 km/h when it makes no stops, and 40 km/h overall "
                     "including stops. For how many minutes does it stop per hour?",
             "answer": "12 minutes", "options": ["12 minutes", "15 minutes", "10 minutes", "48 minutes"],
             "note": "At 50 km/h it loses 10 km in an hour due to stops, which takes 10 / 50 = "
                     "1/5 hour = 12 minutes. 15 minutes divides 10 by 40 km/h, 10 minutes treats "
                     "the km/h drop as minutes, and 48 minutes is the moving time."},
            {"level": "hard",
             "text": "A, B and C can do a job in 20, 30 and 60 days. A works every day, and B and C "
                     "join him on every third day. In how many days is the job done?",
             "answer": "15 days", "options": ["15 days", "10 days", "12 days", "18 days"],
             "note": "Each 3-day cycle does 3/20 + 1/30 + 1/60 = 1/5, so 5 cycles. 10 days has all "
                     "three working every day, and 12 days leaves C out of the daily rate."},
            {"level": "hard",
             "text": "A train passes a man walking at 6 km/h in the same direction in 18 seconds, "
                     "and a man walking at 6 km/h towards it in 12 seconds. What is the length of "
                     "the train?",
             "answer": "120 m", "options": ["120 m", "150 m", "180 m", "100 m"],
             "note": "Equal length gives 18(v - 6) = 12(v + 6), so v = 30 km/h. In the same "
                     "direction relative speed is 24 km/h, giving 18 x 24 x 5/18 = 120 m. 150 m "
                     "uses 30 km/h over 18 s without subtracting 6, 180 m adds 6 instead, and "
                     "100 m uses 30 km/h over 12 s."},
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
             "answer": "5% higher", "options": ["5% higher", "20% higher", "15% lower", "the same"],
             "note": "1.50 x 0.70 = 1.05 (5% higher). 20% higher subtracts 30% from 50%, 15% lower "
                     "multiplies 50% by 30%, and 'the same' assumes they offset."},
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
             "note": "Subtract the hourly rates: 1/6 - 1/10 = 1/15. 4 hours subtracts the times, "
                     "and 16 hours adds 6 and 10."},
            {"level": "medium",
             "text": "A trader sells a chair for Rs 1,020 at a 15% loss. What did the chair cost "
                     "him?",
             "answer": "Rs 1,200", "options": ["Rs 1,200", "Rs 1,173", "Rs 1,150", "Rs 1,250"],
             "note": "1,020 / 0.85 = 1,200. Rs 1,173 adds 15% to the selling price, but loss is a "
                     "percentage of cost."},
            {"level": "hard",
             "text": "A trader's scale is rigged: when it shows 1 kg, the customer actually gets "
                     "750 g. He prices his goods 10% below his cost price per kg. What is his profit "
                     "or loss?",
             "answer": "20% profit",
             "options": ["20% profit", "15% profit", "25% profit", "10% loss"],
             "note": "He is paid 90% of the cost of 1 kg for goods that cost him 75% of it: "
                     "0.90 / 0.75 = 1.20 (20% profit). 15% profit treats the scale as a 25% gain "
                     "(250 g / 1,000 g) and subtracts 10%, 25% profit ignores the discount, and "
                     "10% loss counts only the discount."},
            {"level": "hard",
             "text": "A train travels at 72 km/h when it makes no stops, and 54 km/h overall "
                     "including stops. For how many minutes does it stop per hour?",
             "answer": "15 minutes", "options": ["15 minutes", "20 minutes", "18 minutes", "45 minutes"],
             "note": "At 72 km/h it loses 18 km in an hour due to stops, which takes 18 / 72 = "
                     "1/4 hour = 15 minutes. 20 minutes divides 18 by 54 km/h, 18 minutes treats "
                     "the km/h drop as minutes, and 45 minutes is the moving time."},
            {"level": "hard",
             "text": "A, B and C can do a job in 24, 36 and 72 days. A works every day, and B and C "
                     "join him on every third day. In how many days is the job done?",
             "answer": "18 days", "options": ["18 days", "12 days", "15 days", "20 days"],
             "note": "Each 3-day cycle does 3/24 + 1/36 + 1/72 = 1/6, so 6 cycles. 12 days has all "
                     "three working every day."},
            {"level": "hard",
             "text": "A train passes a cyclist riding at 9 km/h in the same direction in 20 "
                     "seconds, and a cyclist riding at 9 km/h towards it in 12 seconds. What is "
                     "the length of the train?",
             "answer": "150 m", "options": ["150 m", "200 m", "250 m", "120 m"],
             "note": "Equal length gives 20(v - 9) = 12(v + 9), so v = 36 km/h. In the same "
                     "direction relative speed is 27 km/h = 7.5 m/s, giving 20 x 7.5 = 150 m. "
                     "200 m uses 36 km/h over 20 s without subtracting 9, 250 m adds 9 instead, "
                     "and 120 m uses 36 km/h over 12 s."},
        ],
    },
}

# Logical Reasoning's two forms, matched item by item in the same way: 2 easy,
# 4 medium, 4 hard, each item one of the kinds the practice pools leave out
# (backend/quiz/lr_pools.py).
from backend.quiz.lr_pools import LR_FORMS  # noqa: E402

PROBE_FORMS["lr"] = LR_FORMS


def probe_form(topic_id, form):
    """The questions of one form, or None when the topic has no written forms."""
    return (PROBE_FORMS.get(topic_id) or {}).get(form)


def probe_texts(topic_id):
    """The seen_key of every question in a topic's forms, so practice can
    avoid them: its text, plus its figure if it has one."""
    forms = PROBE_FORMS.get(topic_id) or {}
    return [seen_key(q) for items in forms.values() for q in items]
