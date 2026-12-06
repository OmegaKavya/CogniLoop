"""The method, the catch, and the mistake behind each wrong option, for the
written easy and hard questions, keyed by question text.

Each note was checked by recomputing the mistake it describes. Wrong options
with no single mistake behind them have no note; the review page shows the
catch for those instead.
"""

NOTES = {
    "10 labourers clear a field in 16 days working 6 hours a day. How many days do 8 labourers need working 8 hours a day?": {
        "method": "New days = (old workers x old days x old hours) / (new workers x new hours)",
        "catch": "20 days adjusts for 8 labourers while keeping 6-hour days instead of 8-hour days.",
        "wrong_options": {
            "12 days": "scaling only for 8 hours while ignoring the drop to 8 workers",
            "20 days": "scaling only for 8 workers while ignoring the longer 8-hour day",
        },
    },
    "10 masons can pave a courtyard in 18 days. How many extra masons must be added to finish the paving in 12 days?": {
        "method": "Extra workers = (old workers x old days / new days) - old workers",
        "catch": "15 gives total masons required rather than subtracting the 10 masons already on site.",
        "wrong_options": {
            "15": "reporting total masons needed without subtracting the 10 existing masons",
            "6": "subtracting 12 days from 18 days instead of finding mason count",
        },
    },
    "12 workers can build a wall in 10 days. How long would 15 workers take?": {
        "method": "New days = (old workers x old days) / new workers",
        "catch": "13 days adds the 3 extra workers directly onto 10 days instead of scaling inversely.",
        "wrong_options": {
            "13 days": "adding the 3 extra workers directly onto 10 days",
            "15 days": "reporting the new worker count directly as days",
            "7 days": "subtracting 1 day per extra worker directly from 10 days",
        },
    },
    "12 workers can dig a trench in 15 days. After 5 days, 3 new workers join them. How many days from that point do all 15 take to finish?": {
        "method": "Remaining days = initial workers x (total days - days elapsed) / new team size",
        "catch": "10 days forgets that 3 new workers joined to raise the team from 12 to 15.",
        "wrong_options": {
            "10 days": "subtracting 5 days from 15 days while forgetting 3 new workers joined",
            "12 days": "dividing the full 180 worker-days by 15 without subtracting 5 days worked",
        },
    },
    "15 is added to a number and the result is doubled, giving 70. What is the number?": {
        "method": "Original number = (final result / multiplier) - added number",
        "catch": "35 halves 70 but forgets to subtract 15 afterwards.",
        "wrong_options": {
            "35": "halving 70 without subtracting 15",
            "55": "subtracting 15 from 70 without halving",
        },
    },
    "15 workers can finish a job in 12 days. After 4 days, 5 of them leave. How many days will the rest take to finish?": {
        "method": "Remaining days = initial workers x (total days - days elapsed) / remaining workers",
        "catch": "18 days assigns the entire 180 worker-day job to the 10 remaining workers without deducting the first 4 days.",
        "wrong_options": {
            "18 days": "dividing the full 180 worker-day job by 10 without deducting 4 days worked",
            "8 days": "subtracting 4 days from 12 days while forgetting 5 workers left",
        },
    },
    "2 helpers earn Rs 3,600 for 4 days of equal work. At the same daily wage per helper, how much will 5 helpers earn in 3 days?": {
        "method": "New wage = (old wage / (old helpers x old days)) x new helpers x new days",
        "catch": "Rs 9,000 keeps 4 days instead of 3 days when scaling up to 5 helpers.",
        "wrong_options": {
            "Rs 2,700": "scaling days to 3 while keeping 2 helpers instead of 5 helpers",
            "Rs 9,000": "scaling helpers to 5 while keeping 4 days instead of 3 days",
        },
    },
    "2 men or 3 women can do a job in 12 days. How long will 4 men and 6 women take together?": {
        "method": "Convert all workers to one type, then divide total worker-days by combined team size",
        "catch": "6 days computes the time for 4 men (or 6 women) alone without combining both groups.",
        "wrong_options": {
            "6 days": "timing only half the team (4 men or 6 women alone) instead of combining both",
        },
    },
    "20 litres of a 10% acid mix are combined with 30 litres of a 20% acid mix. What percentage of the 50-litre mix is acid?": {
        "method": "Combined % = (vol 1 x % 1 + vol 2 x % 2) / (vol 1 + vol 2)",
        "catch": "15% averages 10% and 20% equally instead of weighting by 20 litres and 30 litres.",
        "wrong_options": {
            "14%": "swapping the 20-litre and 30-litre volumes between the two strengths",
            "15%": "averaging 10% and 20% equally without weighting by jar volumes",
            "30%": "adding both percentages directly together",
        },
    },
    "3 kg of coffee at Rs 160 a kg are blended with 2 kg at Rs 210 a kg. At what price per kg does the blend cover its exact cost?": {
        "method": "Cost per kg = (wt 1 x price 1 + wt 2 x price 2) / (wt 1 + wt 2)",
        "catch": "Rs 185 averages Rs 160 and Rs 210 equally without weighting 3 kg against 2 kg.",
        "wrong_options": {
            "Rs 185": "averaging Rs 160 and Rs 210 equally instead of weighting 3 vs 2 kg",
            "Rs 190": "swapping the 3 kg and 2 kg weights between the two coffees",
        },
    },
    "30% of a number is 54. What is 45% of the same number?": {
        "method": "New share = (known value / known %) x new %",
        "catch": "69 adds the 15 percentage-point gap directly to 54 instead of finding the whole number first.",
        "wrong_options": {
            "69": "adding the 15 percentage-point difference directly to 54",
            "90": "taking 50% of the whole number 180 instead of 45%",
        },
    },
    "35 litres of a mixture hold milk and water in the ratio 4:3. 5 litres of pure milk are added. What is the new ratio of milk to water?": {
        "method": "Find initial parts in litres, add extra milk to milk only, then simplify ratio",
        "catch": "5:4 adds 5 litres to both milk and water instead of only adding to milk.",
        "wrong_options": {
            "1:1": "adding the 5 litres of milk to water instead of milk",
            "4:3": "keeping the original ratio while omitting the 5 added litres",
            "5:4": "adding 5 litres to both milk and water",
        },
    },
    "4 men and 6 women finish a job in 8 days, while 3 men and 7 women finish it in 10 days. How long would 10 women take?": {
        "method": "Equate total work expressions to solve man-to-woman ratio, then divide total work by target team",
        "catch": "50 days reports the first team's size in women, 4 x 11 + 6 = 50, instead of the days 10 women need.",
        "wrong_options": {
            "50 days": "reporting the first team's size in women, 4 x 11 + 6, instead of the days 10 women need",
        },
    },
    "4 men or 6 boys can finish a job in 20 days. How long will 6 men and 11 boys take together?": {
        "method": "Express men in boy-equivalents, then divide boy-days by total equivalent boys",
        "catch": "8 days flips the 4:6 equivalence so 6 men become 4 boys instead of 9 boys.",
        "wrong_options": {
            "8 days": "inverting 4:6 so 6 men become 4 boys instead of 9 boys",
        },
    },
    "4 pumps drain 2,400 litres in 5 hours. How many hours will 6 pumps take to drain 5,760 litres?": {
        "method": "New hours = new volume / (new pumps x (old volume / (old pumps x old hours)))",
        "catch": "12 hours divides the new 5,760 litres by 4 pumps' hourly output instead of 6 pumps.",
        "wrong_options": {
            "12 hours": "keeping 4 pumps instead of 6 pumps when dividing 5,760 litres",
        },
    },
    "40 kg of sugar syrup is 25% sugar. 10 kg of sugar is dissolved into it. What percentage of the new syrup is sugar?": {
        "method": "New % = (initial ingredient + added pure) / (initial total + added pure) x 100",
        "catch": "50% divides the new 20 kg sugar by the old 40 kg total instead of 50 kg.",
        "wrong_options": {
            "20%": "dividing only the original 10 kg sugar by the new 50 kg total",
            "35%": "adding 10 kg directly as 10 percentage points onto 25%",
            "50%": "dividing the new 20 kg sugar by the old 40 kg syrup instead of 50 kg",
        },
    },
    "40 litres of a mixture hold milk and water in the ratio 3:1. How much water must be added to make the ratio 3:2?": {
        "method": "Keep unchanged component fixed, scale to target ratio, subtract current water",
        "catch": "20 litres gives the total final water volume rather than the water to add.",
        "wrong_options": {
            "20 litres": "reporting total final water needed instead of subtracting existing 10 litres",
        },
    },
    "5 machines make 360 bolts in 6 hours. How many bolts do 8 machines make in 5 hours?": {
        "method": "New output = (old output / (old machines x old hours)) x new machines x new hours",
        "catch": "576 scales machines up from 5 to 8 while forgetting running time dropped from 6 to 5 hours.",
        "wrong_options": {
            "300": "scaling hours down to 5 while omitting the rise from 5 to 8 machines",
            "576": "scaling machines up to 8 while omitting the drop from 6 to 5 hours",
        },
    },
    "50 litres of a mix hold milk and water in the ratio 4:1. How many litres of water must be added to change the ratio to 2:1?": {
        "method": "Keep milk fixed, find final water from target ratio, subtract existing water",
        "catch": "20 litres gives the final total water rather than the 10 litres to add.",
        "wrong_options": {
            "20 litres": "reporting the total final water needed instead of subtracting existing 10 litres",
            "25 litres": "halving the 50-litre mix instead of finding added water",
        },
    },
    "50 litres of juice mix contain syrup and water in the ratio 2:3. How many litres of syrup must be added to make the ratio 4:3?": {
        "method": "Keep water fixed, scale target syrup from unchanged water, subtract current syrup",
        "catch": "40 litres gives the total syrup required in the final mix instead of the syrup added.",
        "wrong_options": {
            "30 litres": "reporting the unchanged 30 litres of water instead of added syrup",
            "40 litres": "reporting total final syrup needed instead of subtracting existing 20 litres",
        },
    },
    "50 litres of sugar solution hold sugar and water in the ratio 1:4. 10 litres of water evaporate. What is the new ratio of sugar to water?": {
        "method": "Find initial sugar and water litres, subtract evaporated water from water, simplify ratio",
        "catch": "1:5 adds the 10 evaporated litres to water instead of subtracting them.",
        "wrong_options": {
            "1:4": "keeping the original ratio while omitting water evaporation",
            "1:5": "adding the 10 litres to water instead of subtracting them",
        },
    },
    "6 men and 8 boys can do a job in 10 days, and 26 men and 48 boys can do it in 2 days. How long will 15 men and 10 boys take?": {
        "method": "Equate total boy-work of both crews to find man:boy ratio, then divide total work by target crew",
        "catch": "4 days scales 10 days by 6/15 directly as if boys also scaled to 20 instead of 10.",
        "wrong_options": {
            "4 days": "scaling 10 days by 6/15 men alone while ignoring the smaller boy count",
        },
    },
    "6 printers print 900 brochures in 3 hours. How many brochures do 4 printers print in 5 hours?": {
        "method": "New output = (old output / (old machines x old hours)) x new machines x new hours",
        "catch": "600 scales printers down to 4 while forgetting hours rose from 3 to 5.",
        "wrong_options": {
            "1,500": "scaling only the hours while ignoring the smaller 4-printer count",
            "600": "scaling only the printer count while ignoring the longer 5-hour run",
        },
    },
    "60 litres of salt water are 10% salt. 20 litres of water evaporate. What percentage of the remaining liquid is salt?": {
        "method": "New salt % = (initial volume x salt % / 100) / (initial - evaporated) x 100",
        "catch": "30% divides the 6 litres of salt by the 20 evaporated litres instead of the 40 remaining litres.",
        "wrong_options": {
            "10%": "keeping the starting 10% while forgetting 20 litres evaporated",
            "30%": "dividing the 6 litres of salt by the 20 evaporated litres instead of 40 remaining",
        },
    },
    "60% of a town's voters are men. 70% of the men and 50% of the women voted. What percentage of all the voters voted?": {
        "method": "Weighted turnout = sum of (group population share x group turnout)",
        "catch": "60% averages 70% and 50% equally instead of weighting by the 60% men and 40% women shares.",
        "wrong_options": {
            "58%": "swapping the population weights to 40% men and 60% women",
            "60%": "taking an unweighted average of 70% and 50% turnouts",
        },
    },
    "8 people can finish a job in 12 days working 6 hours a day. How many days will 6 people take working 8 hours a day?": {
        "method": "New days = (old workers x old days x old hours) / (new workers x new hours)",
        "catch": "16 days adjusts for 6 workers instead of 8 while forgetting the workday lengthened from 6 to 8 hours.",
        "wrong_options": {
            "16 days": "scaling only for 6 workers while ignoring the longer 8-hour day",
            "9 days": "scaling only for 8 hours while ignoring the smaller 6-person team",
        },
    },
    "80 litres of brine are 15% salt. 40 litres of fresh water are poured in. What percentage of the new brine is salt?": {
        "method": "New % = (initial volume x initial % / 100) / (initial + added water) x 100",
        "catch": "30% divides the 12 litres of salt by only the 40 litres of water added instead of 120 litres.",
        "wrong_options": {
            "15%": "keeping 15% while omitting the 40 added litres of fresh water",
            "30%": "dividing 12 litres of salt by only the 40 added litres instead of 120 litres",
        },
    },
    "A 10% drop in the price of oil lets a buyer get 2 litres more for Rs 1,800. What was the price per litre before the drop?": {
        "method": "New price = (percent drop x spend) / extra units; old price = new price / (1 - drop)",
        "catch": "Rs 90 stops at the discounted new price instead of dividing by 0.9 to recover the old price.",
        "wrong_options": {
            "Rs 90": "stopping at the reduced new price instead of dividing out the drop",
        },
    },
    "A 20% drop in the price of sugar lets a buyer get 5 kg more for Rs 800. What is the new price per kg?": {
        "method": "New price = (percent change x fixed spend) / extra units bought",
        "catch": "Rs 40 recovers the old price before the 20% drop instead of stopping at the new price.",
        "wrong_options": {
            "Rs 40": "computing the old price instead of the asked new price",
        },
    },
    "A 25% rise in the price of rice means a buyer gets 4 kg less for Rs 1,200. What was the price per kg before the rise?": {
        "method": "New price = (percent rise x spend) / fewer units; old price = new price / (1 + rise)",
        "catch": "Rs 75 stops at the increased new price instead of dividing out the 25% rise.",
        "wrong_options": {
            "Rs 75": "stopping at the new price instead of recovering the old price",
        },
    },
    "A 40-litre can is full of milk. 4 litres are taken out and replaced with water, and this is done once more. How much milk is left?": {
        "method": "Milk left = capacity x (1 - draw / capacity) raised to rounds",
        "catch": "32 litres subtracts 4 litres twice directly instead of scaling the diluted milk each round.",
        "wrong_options": {
            "32 litres": "subtracting 4 litres twice linearly without accounting for dilution",
        },
    },
    "A 45-litre drum of 20% vinegar solution receives 5 litres of pure vinegar. What percentage of the new solution is vinegar?": {
        "method": "New % = (initial vinegar + added pure vinegar) / (initial total + added pure) x 100",
        "catch": "25% adds 5 litres directly as 5 percentage points onto 20%.",
        "wrong_options": {
            "18%": "forgetting to add 5 litres to the vinegar numerator while updating total to 50 litres",
            "25%": "adding 5 litres directly as 5 percentage points onto 20%",
        },
    },
    "A 48-litre jug holds juice and water in the ratio 5:3. If 16 litres of the mixed drink are poured out, how many litres of pure juice remain in the jug?": {
        "method": "Remaining component = (total - poured out) x (component parts / sum of parts)",
        "catch": "14 litres subtracts all 16 poured litres from the 30 litres of juice alone.",
        "wrong_options": {
            "12 litres": "reporting the remaining water instead of remaining juice",
            "14 litres": "subtracting all 16 poured litres from the 30 litres of juice alone",
            "30 litres": "reporting the starting juice volume without subtracting the poured portion",
        },
    },
    "A 50-litre vessel is full of juice. 5 litres are removed and replaced with water, three times in all. How much juice is left?": {
        "method": "Juice left = capacity x (1 - draw / capacity) raised to rounds",
        "catch": "35 litres removes 5 litres of pure juice three times instead of multiplying by 0.9 three times.",
        "wrong_options": {
            "35 litres": "subtracting 5 litres three times linearly instead of compounding 0.9 cubed",
        },
    },
    "A 60-litre mixture is 20% alcohol. 15 litres of water are added. What percentage of the new mixture is alcohol?": {
        "method": "New % = (initial volume x initial % / 100) / (initial + added water) x 100",
        "catch": "5% subtracts the 15 added litres directly from the 20% strength.",
        "wrong_options": {
            "12%": "reporting the 12 litres of pure alcohol directly as 12%",
            "20%": "keeping the original 20% while ignoring the 15 added litres",
            "5%": "subtracting 15 litres directly from 20%",
        },
    },
    "A 60-litre mixture of milk and water is 20% water. How much milk must be added to make the water 15% of the mixture?": {
        "method": "Keep water constant, divide by target water fraction for new total, then subtract old total",
        "catch": "3 litres takes 5% of 60 litres while forgetting that adding milk grows the total beyond 60 litres.",
        "wrong_options": {
            "12 litres": "reporting the fixed 12 litres of water instead of added milk",
            "3 litres": "taking (20% - 15%) of 60 litres while ignoring total volume growth",
        },
    },
    "A 60-litre vessel holds milk and water in the ratio 2:1. How many litres of water must be added to reverse the ratio to 1:2?": {
        "method": "Keep unchanged component fixed, double it for the flipped 1:2 target water, then subtract old water",
        "catch": "20 litres adds only the initial 20 litres of water to reach 1:1 instead of reversing to 1:2.",
        "wrong_options": {
            "20 litres": "adding 20 litres to reach a 1:1 balance instead of reversing to 1:2",
            "40 litres": "reporting the 40 litres of fixed milk instead of added water",
        },
    },
    "A and B can do a job in 12 and 15 days. With C's help they finish it in 5 days and are paid Rs 4,500 in all. What is C's share?": {
        "method": "Subtract helper fractions done by others from 1, then multiply total wage by C's fraction",
        "catch": "Rs 1,500 divides Rs 4,500 equally among the three workers instead of weighting by work done.",
        "wrong_options": {
            "Rs 1,500": "splitting Rs 4,500 equally instead of paying by work done",
        },
    },
    "A and B can do a job in 6 and 12 days. They work together for 2 days, after which B is replaced by C, who works twice as fast as B. How many days does the job take in all?": {
        "method": "Subtract work done before the swap from 1, then divide remainder by the new team's rate",
        "catch": "4 days keeps B on the team throughout instead of replacing B with faster C after 2 days.",
        "wrong_options": {
            "3 days": "putting C on the team from day 1 instead of after 2 days",
            "4 days": "keeping B throughout instead of bringing C in after 2 days",
        },
    },
    "A and B can finish a job in 12 and 18 days. They start together, but A leaves 3 days before the job is done. How many days does the job take in all?": {
        "method": "Add missed solo work of the early leaver to 1, then divide by combined daily rate",
        "catch": "10.2 days adds the 3 absent days onto the 7.2-day together time instead of adding A's missed work.",
        "wrong_options": {
            "10.2 days": "adding 3 days directly onto the 7.2-day together time",
            "7.2 days": "computing the combined time while ignoring A leaving 3 days early",
        },
    },
    "A and B earn in the ratio 4:3. A spends 75% of his income and B spends 80% of his. If B saves Rs 3,000, how much does A save?": {
        "method": "Find B's income from B's savings rate, scale to A's income, then apply A's savings rate",
        "catch": "Rs 4,000 scales B's Rs 3,000 savings directly by 4:3 instead of converting incomes and savings rates.",
        "wrong_options": {
            "Rs 3,750": "applying A's 25% savings rate to B's Rs 15,000 income instead of A's",
            "Rs 4,000": "scaling B's savings by 4:3 directly while ignoring their different savings rates",
        },
    },
    "A and B invest Rs 20,000 and Rs 30,000. After 6 months A puts in Rs 10,000 more. Out of a year-end profit of Rs 22,000, what is A's share?": {
        "method": "Sum capital x months across each phase before taking A's fraction of total profit",
        "catch": "Rs 8,800 splits profit by the initial 2:3 capitals without counting A's added Rs 10,000.",
        "wrong_options": {
            "Rs 11,000": "splitting profit equally as if A's later Rs 30,000 applied all year",
            "Rs 12,000": "reporting B's 6-part share instead of A's 5-part share",
            "Rs 8,800": "sharing profit by initial 2:3 capitals while ignoring A's added capital",
        },
    },
    "A and B run round a 400 m circular track at 6 m/s and 4 m/s in the same direction, starting together. How many times does A overtake B in the first 11 minutes?": {
        "method": "Overtakes = whole number part of (time x relative speed / track length)",
        "catch": "6 counts B's own laps, 660 x 4 / 400 = 6.6, instead of the laps A gains on B.",
        "wrong_options": {
            "6": "counting B's own laps, 660 x 4 / 400, instead of the laps A gains on B",
        },
    },
    "A and B run round a 600 m circular track at 5 m/s and 3 m/s, starting together from the same point in the same direction. After how many seconds do they first meet again?": {
        "method": "First meeting time (same direction) = track length / speed difference",
        "catch": "75 s adds both speeds (5 + 3) as if running in opposite directions instead of the same way.",
        "wrong_options": {
            "120 s": "dividing track length by A's 5 m/s speed alone",
            "200 s": "dividing track length by B's 3 m/s speed alone",
            "75 s": "adding speeds (5 + 3) for opposite directions instead of subtracting",
        },
    },
    "A and B start together from the same point of a circular track and run the same way, A completing a lap in 30 s and B in 50 s. After how many seconds are they next together at the starting point?": {
        "method": "Next meeting at the start = LCM of individual lap times",
        "catch": "75 s gives the first meeting anywhere on the track rather than back at the starting point.",
        "wrong_options": {
            "75 s": "finding the first meeting anywhere on the track instead of at the start",
            "80 s": "adding both lap times 30 + 50 instead of taking their LCM",
        },
    },
    "A bag has 1-rupee, 2-rupee and 5-rupee coins in the ratio 5:3:2, worth Rs 210 in all. How many 2-rupee coins are there?": {
        "method": "Value one ratio group of coins, divide total money by group value, then scale coin ratio",
        "catch": "63 splits Rs 210 in the 5:3:2 ratio as rupees instead of counting 2-rupee coins.",
        "wrong_options": {
            "21": "stopping at the Rs 21 value of one coin group",
            "60": "reporting the Rs 60 value of the 2-rupee coins instead of their coin count",
            "63": "splitting Rs 210 directly by 5:3:2 instead of valuing coin groups",
        },
    },
    "A bag holds Rs 90 in 50-paise, 25-paise and 10-paise coins. There are twice as many 25-paise coins as 50-paise coins, and five times as many 10-paise coins as 50-paise coins. How many 25-paise coins are there?": {
        "method": "Express relative counts as one base coin group, value it in rupees, then scale by total rupees",
        "catch": "300 reports the count of 10-paise coins instead of the 25-paise coins.",
        "wrong_options": {
            "300": "reporting the count of 10-paise coins instead of 25-paise coins",
            "60": "reporting the count of 50-paise coins (or groups) instead of 25-paise coins",
        },
    },
    "A baker blends 8 kg of almonds at Rs 600 a kg with 12 kg of raisins at Rs 200 a kg. What is the cost of 1 kg of the trail mix?": {
        "method": "Cost per kg = (wt 1 x price 1 + wt 2 x price 2) / (wt 1 + wt 2)",
        "catch": "Rs 400 averages Rs 600 and Rs 200 equally without weighting 8 kg against 12 kg.",
        "wrong_options": {
            "Rs 400": "averaging Rs 600 and Rs 200 equally instead of weighting 8 vs 12 kg",
            "Rs 440": "swapping the 8 kg and 12 kg weights between almonds and raisins",
        },
    },
    "A baker buys muffins at 3 for Rs 24 and sells them at 2 for Rs 20. What is his profit percentage?": {
        "method": "Profit % = (unit selling price - unit cost) / unit cost x 100",
        "catch": "20% divides the Rs 2 profit per muffin by the Rs 10 selling price instead of the Rs 8 cost price.",
        "wrong_options": {
            "20%": "dividing the Rs 2 profit by the Rs 10 selling price instead of Rs 8 cost",
        },
    },
    "A baker decorates 1/3 of a cake order in 4 hours. At the same rate, how many hours are needed to decorate the rest of the order?": {
        "method": "Remaining time = elapsed time x (remaining fraction / completed fraction)",
        "catch": "12 hours gives the time for the whole cake order instead of the remaining 2/3.",
        "wrong_options": {
            "12 hours": "reporting total hours for the whole order instead of the rest",
            "4 hours": "echoing the 4 hours spent on 1/3 instead of doubling for 2/3",
        },
    },
    "A batsman's average over 10 innings is 40. How many runs must he score in the 11th innings to raise his average to 42?": {
        "method": "Needed score = (new count x new average) - (old count x old average)",
        "catch": "52 adds only 1 run per earlier innings onto 42 instead of 2 runs across all 10 earlier innings.",
        "wrong_options": {
            "42": "reporting the target average without lifting the 10 earlier innings",
            "52": "adding 1 run per earlier innings to 42 instead of 2 runs",
        },
    },
    "A bike bought for Rs 10,000 needs Rs 2,000 in repairs and is then sold for Rs 9,000. What is the loss percentage?": {
        "method": "Loss % = (total cost - selling price) / total cost x 100",
        "catch": "30% divides the Rs 3,000 loss by the Rs 10,000 purchase price instead of the Rs 12,000 total cost.",
        "wrong_options": {
            "10%": "omitting the Rs 2,000 repairs from both loss and cost",
            "30%": "dividing the Rs 3,000 loss by Rs 10,000 instead of total cost Rs 12,000",
        },
    },
    "A boat covers 36 km upstream in 3 hours. Its speed in still water is 15 km/h. What is the speed of the stream?": {
        "method": "Stream speed = still-water speed - (upstream distance / time)",
        "catch": "27 km/h adds the 12 km/h upstream speed to 15 km/h instead of subtracting it.",
        "wrong_options": {
            "12 km/h": "reporting the upstream speed instead of subtracting it from 15 km/h",
            "27 km/h": "adding the 12 km/h upstream speed to 15 km/h instead of subtracting",
        },
    },
    "A boat goes 24 km downstream in 2 hours. The stream flows at 2 km/h. What is the boat's speed in still water?": {
        "method": "Still-water speed = (downstream distance / time) - stream speed",
        "catch": "14 km/h adds the 2 km/h stream speed to the downstream speed instead of subtracting it.",
        "wrong_options": {
            "12 km/h": "reporting the downstream speed without subtracting the 2 km/h stream",
            "14 km/h": "adding the 2 km/h stream speed instead of subtracting it",
            "8 km/h": "subtracting the 2 km/h stream speed twice instead of once",
        },
    },
    "A boat goes 30 km downstream and comes back upstream in 8 hours in all. It covers 5 km downstream in the time it covers 3 km upstream. What is the speed of the stream?": {
        "method": "Express speeds in ratio parts, solve for total round-trip time, then halve their gap",
        "catch": "4 km/h takes downstream minus upstream (10 - 6) without dividing by 2 for the stream speed.",
        "wrong_options": {
            "1 km/h": "halving the raw 5 - 3 distance difference without scaling by the factor 2",
            "4 km/h": "subtracting 6 km/h upstream from 10 km/h downstream without dividing by 2",
        },
    },
    "A boat takes twice as long to row upstream as to row downstream over the same distance. If the stream flows at 3 km/h, what is the boat's speed in still water?": {
        "method": "Solve (boat + stream) / (boat - stream) = time ratio for still-water speed",
        "catch": "6 km/h doubles the 3 km/h stream speed by comparing upstream speed to still water instead of downstream.",
        "wrong_options": {
            "12 km/h": "reporting the 12 km/h downstream speed instead of still-water speed",
            "3 km/h": "solving (boat + 3) = 2 x boat by ignoring the stream on the upstream leg",
            "6 km/h": "solving boat = 2 x (boat - 3) instead of (boat + 3) = 2 x (boat - 3)",
        },
    },
    "A box holds red and blue marbles in the ratio 4:7. There are 44 red marbles. How many marbles are in the box in all?": {
        "method": "Total items = (given count / given parts) x sum of all parts",
        "catch": "77 counts only the blue marbles (7 parts) instead of all 11 parts.",
        "wrong_options": {
            "77": "reporting only the 77 blue marbles instead of all marbles",
            "88": "doubling the 44 red marbles instead of scaling from 4 parts to 11 parts",
        },
    },
    "A bus cruises steadily at 54 km/h. How many metres does it cover in 25 seconds?": {
        "method": "Distance in metres = (speed in km/h x 5/18) x seconds",
        "catch": "1,350 m multiplies 54 km/h directly by 25 seconds without converting km/h to m/s.",
        "wrong_options": {
            "1,350 m": "multiplying 54 km/h directly by 25 seconds without converting to m/s",
        },
    },
    "A bus normally finishes a route in 4 hours at 45 km/h. At what speed must it travel to finish 1 hour earlier?": {
        "method": "New speed = (old speed x old time) / (old time - hours earlier)",
        "catch": "36 km/h adds 1 hour (5 hours) instead of subtracting 1 hour (3 hours) from 4 hours.",
        "wrong_options": {
            "36 km/h": "adding the 1-hour difference to 4 hours instead of subtracting it",
            "46 km/h": "adding 1 directly to the 45 km/h speed",
        },
    },
    "A camp of 150 soldiers has food for 40 days. After 10 days, 50 soldiers leave. How many days in all does the food last from the start?": {
        "method": "Total days = elapsed days + (initial headcount x remaining days) / new headcount",
        "catch": "45 days stops at the extra days after day 10 without adding back the first 10 days.",
        "wrong_options": {
            "45 days": "reporting only the remaining days without adding the first 10 days",
            "60 days": "redistributing all 40 days without subtracting the 10 days eaten",
        },
    },
    "A is 25% more efficient than B, and C is 20% less efficient than B. C needs 30 days to finish a job. How many days does A need for the same job?": {
        "method": "Give B a round daily rate, derive C's and A's from it, then days = total work / A's rate",
        "catch": "20 days treats 'C is 20% less efficient than B' as 'B is 20% more efficient than C'; the two are not the same.",
        "wrong_options": {
            "20 days": "reading C as 20% less than B as if B were 20% more than C",
            "24 days": "stopping at B's time instead of going on to A",
            "37.5 days": "multiplying C's days by 1.25 instead of dividing by the faster rate",
        },
    },
    "Working 8 hours a day, A finishes a job in 15 days. B does in 4 hours what A does in 5. How many days does B need for the same job, working 6 hours a day?": {
        "method": "Total hours = days x hours a day; B's hours = A's hours x 4/5; days = B's hours / 6",
        "catch": "25 days multiplies A's hours by 5/4, but B is the faster worker and needs fewer hours.",
        "wrong_options": {
            "25 days": "scaling A's hours by 5/4 as if B were the slower worker",
            "20 days": "converting the hours but leaving out B's greater speed",
            "12 days": "scaling 15 days by 4/5 and leaving out the shorter working day",
        },
    },
    "A can do 2/3 of a job in 10 days, and B can do 3/5 of it in 6 days. How long do they take together for the whole job?": {
        "method": "Convert each partial time into full-job time (time / fraction), then invert summed daily rates",
        "catch": "8 days averages the two given times, (10 + 6) / 2, instead of finding each person's time for the whole job.",
        "wrong_options": {
            "4 days": "subtracting the two given times, 10 - 6, instead of adding the daily rates",
            "8 days": "averaging the two given times, (10 + 6) / 2, instead of finding each full-job time",
        },
    },
    "A can do a job in 12 days. He works on it for 4 days and leaves, and B finishes it in 12 more days. How long would they have taken working together from the start?": {
        "method": "Compute A's completed fraction, scale B's finishing time to full-job time, then combine rates",
        "catch": "6 days treats B's 12 finishing days as B's full-job time and combines 1/12 + 1/12.",
        "wrong_options": {
            "6 days": "using B's 12 partial days directly as B's full-job time",
            "7.5 days": "averaging A's 12 and B's 18 days to 15 and halving by 2",
        },
    },
    "A can do a job in 15 days. He works on it for 6 days and then leaves. What fraction of the job is left?": {
        "method": "Remaining fraction = 1 - (days worked / total solo days)",
        "catch": "2/5 gives the fraction of the job already finished instead of what remains.",
        "wrong_options": {
            "2/3": "comparing the 6 days worked against the 9 days left instead of 15 days total",
            "2/5": "reporting the fraction already finished instead of the fraction left",
        },
    },
    "A can do a job in 20 days and B in 30 days. A works alone for the first 5 days, then B joins him. How many days does the whole job take?": {
        "method": "Total days = solo days + remaining work / combined daily rate",
        "catch": "9 days reports only the days A and B worked together without adding A's first 5 solo days.",
        "wrong_options": {
            "12 days": "having both start together from day 1 without A's 5 solo days",
            "17 days": "adding A's 5 solo days to the full 12-day combined time instead of 9 days",
            "9 days": "reporting only the 9 days together without adding A's 5 solo days",
        },
    },
    "A can run 1 km in 3 minutes 10 seconds and B in 3 minutes 20 seconds. By how many metres does A beat B in a 1 km race?": {
        "method": "Lead = B speed x time difference between A and B",
        "catch": "10 m treats the 10-second time difference directly as 10 metres instead of multiplying by B's 5 m/s speed.",
        "wrong_options": {
            "10 m": "using the 10-second gap directly as metres instead of multiplying by B's speed",
        },
    },
    "A candidate needs 40% of the maximum marks to pass. He scores 180 and fails by 20 marks. What are the maximum marks?": {
        "method": "Maximum marks = (score + shortfall) / (pass % / 100)",
        "catch": "450 divides the 180 scored marks directly by 40% without adding the 20 failed marks first.",
        "wrong_options": {
            "400": "subtracting the 20-mark shortfall from 180 instead of adding it",
            "450": "dividing the 180 marks by 40% without adding the 20-mark shortfall",
        },
    },
    "A car covers a fixed route. Going 10 km/h faster would save 1 hour, while going 10 km/h slower would take 1.5 hours longer. How long is the route?": {
        "method": "Equate distance from speed-change time gaps to solve usual speed and time, then multiply",
        "catch": "250 km multiplies the usual 50 km/h speed by the 5-hour fast time instead of 6 hours.",
        "wrong_options": {
            "250 km": "pairing the usual 50 km/h speed with the 5-hour faster time instead of 6 hours",
        },
    },
    "A car covers a journey in 6 hours at 60 km/h. At what speed must it go to cover the same journey in 4 hours?": {
        "method": "New speed = (old speed x old time) / new time",
        "catch": "40 km/h scales speed down by 4/6 instead of up by 6/4 when time drops.",
        "wrong_options": {
            "40 km/h": "multiplying 60 km/h by 4/6 instead of dividing by 4 and multiplying by 6",
            "45 km/h": "adding the 2 saved hours to 6 hours and dividing 360 km by 8",
        },
    },
    "A car has 360 km to cover. It travels 120 km in the first 2 hours. At the same speed, how many hours are left for the rest of the drive?": {
        "method": "Remaining time = (total distance - covered distance) / (covered distance / elapsed hours)",
        "catch": "6 hours calculates the time for the entire 360 km journey instead of the remaining 240 km.",
        "wrong_options": {
            "2 hours": "reporting the elapsed 2 hours instead of the hours remaining",
            "6 hours": "dividing all 360 km by the speed instead of only the remaining 240 km",
        },
    },
    "A car uses 15 litres of fuel to travel 240 km. At the same rate, how far can it travel on 25 litres?": {
        "method": "New distance = (old distance / old fuel) x new fuel",
        "catch": "144 km inverts the proportion by multiplying 240 km by 15/25 instead of 25/15.",
        "wrong_options": {
            "144 km": "inverting the ratio to multiply 240 km by 15/25 instead of 25/15",
            "250 km": "adding the 10 extra litres directly to 240 km",
        },
    },
    "A carpenter builds a table in 20 hours, works for 8 hours, and passes the remainder to an apprentice who finishes in 18 hours. How many hours would the apprentice take for a whole table solo?": {
        "method": "Apprentice solo time = hours worked by apprentice / remaining fraction",
        "catch": "45 hours divides 18 hours by the 2/5 completed share instead of the 3/5 remaining share.",
        "wrong_options": {
            "12 hours": "subtracting the 8 hours worked from 20 hours total",
            "45 hours": "dividing 18 hours by the completed 2/5 fraction instead of remaining 3/5",
        },
    },
    "A carpenter spends Rs 1,200 on wood and Rs 300 on paint for a shelf, and wants a 20% profit. For how much should he sell the shelf?": {
        "method": "Selling price = (material cost 1 + material cost 2) x (1 + profit % / 100)",
        "catch": "Rs 1,740 takes 20% of the Rs 1,200 wood alone instead of 20% of the Rs 1,500 combined cost.",
        "wrong_options": {
            "Rs 1,440": "taking 120% of the Rs 1,200 wood while omitting the Rs 300 paint",
            "Rs 1,740": "adding 20% of the Rs 1,200 wood onto Rs 1,500 instead of 20% of Rs 1,500",
            "Rs 300": "reporting only the Rs 300 profit without adding the Rs 1,500 cost",
        },
    },
    "A cistern is 3/5 full and holds 240 litres. How many additional litres of water are needed to fill it completely?": {
        "method": "Needed water = (current volume / current fraction) - current volume",
        "catch": "400 litres finds the full capacity without subtracting the 240 litres already inside.",
        "wrong_options": {
            "144 litres": "multiplying 240 litres by 3/5 instead of dividing by 3/5 first",
            "400 litres": "reporting full capacity without subtracting the 240 litres inside",
            "96 litres": "taking 2/5 of 240 litres instead of 2/5 of full 400-litre capacity",
        },
    },
    "A craft stall buys a crate of 15 clay pots for Rs 300 and sells each pot for Rs 16. Calculate the percentage loss.": {
        "method": "Loss % = (unit cost - unit selling price) / unit cost x 100",
        "catch": "25% divides the Rs 4 loss per pot by the Rs 16 selling price instead of the Rs 20 cost price.",
        "wrong_options": {
            "25%": "dividing the Rs 4 loss by the Rs 16 selling price instead of Rs 20 cost",
            "4%": "reporting the Rs 4 rupee loss per pot directly as 4%",
        },
    },
    "A crate holds 250 apples. 12% are bruised and unusable, and 20% of the good apples go to a bakery. How many apples go to the bakery?": {
        "method": "Target count = total x ((100 - bruised %) / 100) x (bakery % / 100)",
        "catch": "50 takes 20% of all 250 apples without first removing the 30 bruised apples.",
        "wrong_options": {
            "176": "counting the remaining 80% of good apples instead of the 20% sent to the bakery",
            "30": "stopping at the 30 bruised apples instead of finding the bakery's share",
            "50": "taking 20% of all 250 apples instead of the 220 good apples",
        },
    },
    "A cyclist covers 36 km in 2 hours 15 minutes. What is his speed?": {
        "method": "Speed = distance / total time in hours",
        "catch": "18 km/h divides 36 km by 2 hours while ignoring the extra 15 minutes.",
        "wrong_options": {
            "12 km/h": "rounding 2 hours 15 minutes up to 3 full hours",
            "18 km/h": "dividing 36 km by 2 hours while dropping the 15 minutes",
        },
    },
    "A cyclist sets off at 10 km/h. Three hours later a scooterist follows at 15 km/h along the same route. How many hours does the scooterist take to catch up?": {
        "method": "Catch-up time = (first speed x head-start hours) / (chaser speed - first speed)",
        "catch": "2 hours divides the 30 km head start by the scooterist's full 15 km/h instead of the 5 km/h relative speed.",
        "wrong_options": {
            "2 hours": "dividing the 30 km lead by 15 km/h instead of the 5 km/h speed gap",
            "3 hours": "reporting the 3-hour head start directly instead of solving catch-up time",
        },
    },
    "A dealer buys a table for Rs 3,000 and a chair for Rs 2,000. He sells the table at a 20% profit and the chair at a 10% profit. What is his total profit in rupees?": {
        "method": "Total profit = (cost 1 x profit % 1 + cost 2 x profit % 2) / 100",
        "catch": "Rs 1,500 adds 20% and 10% into 30% on the combined Rs 5,000 cost instead of computing separately.",
        "wrong_options": {
            "Rs 1,500": "adding the 20% and 10% rates to take 30% of the Rs 5,000 total",
            "Rs 700": "swapping the 20% and 10% profit rates between table and chair",
        },
    },
    "A dealer buys item A for Rs 400 and item B for Rs 600. He sells A for Rs 480 and B for Rs 660. What is his overall profit percentage?": {
        "method": "Overall profit % = total profit / total cost x 100",
        "catch": "15% averages item A's 20% and item B's 10% equally without weighting by their Rs 400 and Rs 600 costs.",
        "wrong_options": {
            "10%": "reporting only item B's 10% profit percentage",
            "15%": "averaging 20% and 10% equally instead of weighting by Rs 400 and Rs 600 costs",
            "30%": "adding the 20% and 10% profit percentages directly",
        },
    },
    "A drone flies at 15 m/s. How many kilometres does it cover in 20 minutes?": {
        "method": "Distance in km = (speed in m/s x minutes x 60) / 1000",
        "catch": "300 km multiplies 15 m/s directly by 20 minutes without converting units to km.",
        "wrong_options": {
            "180 km": "dividing 18,000 m by 100 instead of 1,000 when converting to km",
            "300 km": "multiplying 15 m/s directly by 20 minutes without unit conversions",
            "54 km": "converting 15 m/s to 54 km/h for 1 hour instead of 20 minutes",
        },
    },
    "A family spends 80% of its income. When its income rises by 25% and its spending by 15%, by what percentage do its savings rise?": {
        "method": "Set initial income to 100, compute initial and new savings, then divide change by initial savings",
        "catch": "10% subtracts the 15% spending rise from the 25% income rise instead of comparing actual savings.",
        "wrong_options": {
            "10%": "subtracting the 15% spending rise from the 25% income rise directly",
            "25%": "assuming savings grow at income's 25% rate despite slower 15% spending growth",
            "40%": "adding the 25% income rise and 15% spending rise",
        },
    },
    "A family's average monthly spending is Rs 12,000 for January to March and Rs 15,000 for April and May. What is the average for the five months?": {
        "method": "Weighted average = (months 1 x avg 1 + months 2 x avg 2) / total months",
        "catch": "Rs 13,500 averages Rs 12,000 and Rs 15,000 equally instead of weighting by 3 months and 2 months.",
        "wrong_options": {
            "Rs 13,500": "averaging both monthly averages equally instead of weighting 3 vs 2 months",
            "Rs 13,800": "swapping the 3-month and 2-month weights between the two periods",
            "Rs 27,000": "adding both monthly averages directly without weighting or dividing",
        },
    },
    "A father is 3 times as old as his son now. Four years ago he was 4 times as old as his son. What will the sum of their ages be 5 years from now?": {
        "method": "Solve present ages from the past ratio, then add 2 x future shift for the future sum",
        "catch": "48 reports the sum of their present ages without adding 5 years for each person.",
        "wrong_options": {
            "48": "reporting their present sum without adding 5 years each",
            "53": "adding 5 years once to the 48-year present sum instead of twice",
        },
    },
    "A finishes 1/3 of a job in 4 days and B finishes 1/4 of it in 6 days. Together they finish the whole job and are paid Rs 3,600. What is A's share?": {
        "method": "Convert partial-work times into full-job times, then split wages by inverse days",
        "catch": "Rs 1,440 splits Rs 3,600 in the ratio 4:6 of the given days, but those days cover only part of the job, and more days means less work.",
        "wrong_options": {
            "Rs 1,200": "reporting B's 1-part share instead of A's 2-part share",
            "Rs 1,440": "splitting Rs 3,600 in the ratio 4:6 of the given days instead of by each full-job rate",
            "Rs 1,800": "splitting Rs 3,600 equally instead of weighting by 2:1 work rates",
        },
    },
    "A fixed deposit of Rs 12,000 pays Rs 1,080 in simple interest after 18 months. Calculate the yearly interest rate.": {
        "method": "Rate % = (interest / time in years) / principal x 100",
        "catch": "9% divides Rs 1,080 by Rs 12,000 directly without converting 18 months to 1.5 years first.",
        "wrong_options": {
            "5%": "treating 18 months as 1.8 years instead of 1.5 years",
            "9%": "treating 18 months' interest as 1 year's interest without dividing by 1.5 years",
        },
    },
    "A fruit seller buys mangoes at 5 for Rs 40 and sells them at 4 for Rs 40. What is his profit percentage?": {
        "method": "Profit % = (unit selling price - unit cost) / unit cost x 100",
        "catch": "20% divides the Rs 2 profit per mango by the Rs 10 selling price instead of the Rs 8 cost.",
        "wrong_options": {
            "2%": "reading the Rs 2 profit per mango directly as 2%",
            "20%": "dividing the Rs 2 profit by the Rs 10 selling price instead of Rs 8 cost",
        },
    },
    "A grain blend mixes 2 kg at Rs 30 a kg, 4 kg at Rs 45 a kg and 4 kg at Rs 60 a kg. What is the price of the blend per kg?": {
        "method": "Blend price = total cost of all components / total weight",
        "catch": "Rs 45 averages the three prices equally without weighting by 2 kg, 4 kg and 4 kg.",
        "wrong_options": {
            "Rs 42": "reversing the weights 2, 4, 4 to 4, 4, 2",
            "Rs 45": "averaging the three prices equally instead of weighting by kilogram amounts",
        },
    },
    "A grandfather's age is 4 times his grandson's age, and their ages add up to 60 years. How old is the grandfather?": {
        "method": "Grandfather age = sum x (multiple / (multiple + 1))",
        "catch": "15 years divides 60 by 4 parts instead of all 5 parts.",
        "wrong_options": {
            "12 years": "reporting the grandson's age instead of the grandfather's age",
            "15 years": "dividing the 60 sum by 4 instead of 5 total parts",
            "45 years": "subtracting 60 / 4 = 15 from 60 instead of dividing by 5",
        },
    },
    "A grocer mixes 10 kg of wheat bought at Rs 30 a kg with 10 kg bought at Rs 40 a kg, and sells all 20 kg at Rs 42 a kg. What is his profit percentage?": {
        "method": "Profit % = (total revenue - total cost) / total cost x 100",
        "catch": "40% compares the Rs 42 selling price against Rs 30 alone instead of the Rs 35 blended cost.",
        "wrong_options": {
            "40%": "comparing Rs 42 per kg against the Rs 30 cost batch alone",
            "5%": "comparing Rs 42 per kg against the Rs 40 cost batch alone",
        },
    },
    "A group of 8 friends plans to share a Rs 1,200 cab fare equally, but 2 friends drop out. How much extra does each remaining friend pay?": {
        "method": "Extra paid = (fare / remaining friends) - (fare / initial friends)",
        "catch": "Rs 200 reports the new Rs 200 share without subtracting the original Rs 150 share.",
        "wrong_options": {
            "Rs 150": "reporting the original share instead of the extra amount paid",
            "Rs 200": "reporting the full new share without subtracting the original Rs 150 share",
        },
    },
    "A invests Rs 15,000 for 8 months. How much must B invest for 6 months for the two to share the profit equally?": {
        "method": "Required capital = (other capital x other months) / own months",
        "catch": "Rs 11,250 multiplies Rs 15,000 by 6/8 instead of 8/6.",
        "wrong_options": {
            "Rs 11,250": "inverting the time ratio by multiplying Rs 15,000 by 6/8 instead of 8/6",
            "Rs 15,000": "matching A's capital without scaling up for 6 vs 8 months",
        },
    },
    "A invests Rs 20,000 for 12 months and B invests Rs 30,000 for 6 months. Out of a profit of Rs 14,000, what is A's share?": {
        "method": "Target share = profit x (target capital x months) / sum of (capital x months)",
        "catch": "Rs 5,600 divides profit by capital ratio 2:3 alone without multiplying by months.",
        "wrong_options": {
            "Rs 5,600": "sharing profit by capital ratio 2:3 alone while ignoring months",
            "Rs 6,000": "reporting B's 3-part share instead of A's 4-part share",
            "Rs 7,000": "splitting the Rs 14,000 profit equally instead of using capital-months",
        },
    },
    "A invests Rs 40,000 and B invests Rs 60,000 in a business. A takes 20% of a Rs 15,000 profit for managing it, and the rest is split by capital. What is A's total share?": {
        "method": "Deduct management fee first, split remaining profit by capital ratio, then add fee back",
        "catch": "Rs 9,000 adds A's Rs 3,000 fee onto 2/5 of all Rs 15,000 instead of 2/5 of the remaining Rs 12,000.",
        "wrong_options": {
            "Rs 6,000": "splitting all Rs 15,000 by capital without giving A the 20% fee",
            "Rs 7,500": "splitting the Rs 15,000 profit equally without applying fee or ratio",
            "Rs 9,000": "taking 2/5 of the full Rs 15,000 on top of the Rs 3,000 fee",
        },
    },
    "A is twice as efficient as B and finishes a job in 12 days less than B. Working together, how long do they take?": {
        "method": "Use efficiency ratio to get solo times from the day gap, then invert summed daily rates",
        "catch": "12 days gives A's solo time instead of the combined time of A and B working together.",
        "wrong_options": {
            "12 days": "reporting A's solo time instead of A and B working together",
            "6 days": "halving A's 12-day time directly instead of combining rates 1/12 + 1/24",
        },
    },
    "A library collection grows from 1,200 books to 2,400 books. What is the percentage growth?": {
        "method": "Growth % = (final - start) / start x 100",
        "catch": "50% divides the 1,200 added books by the final 2,400 count instead of the starting 1,200.",
        "wrong_options": {
            "200%": "dividing the final 2,400 books by 1,200 without subtracting 100%",
            "50%": "dividing the 1,200 added books by the final 2,400 instead of the starting 1,200",
        },
    },
    "A man buys a cycle for Rs 2,400 and sells it at a profit of 12.5%. For how much does he sell it?": {
        "method": "Selling price = cost price x (1 + profit % / 100)",
        "catch": "Rs 300 reports the rupee profit alone without adding it back to the Rs 2,400 cost price.",
        "wrong_options": {
            "Rs 2,100": "subtracting the 12.5% profit instead of adding it",
            "Rs 2,640": "taking 10% profit instead of 12.5% profit",
            "Rs 300": "reporting only the profit without adding the cost price",
        },
    },
    "A man invests Rs 12,000 at 5% and another sum at 8% simple interest a year. After one year his total interest is 7% of all the money invested. What is the second sum?": {
        "method": "Use alligation between the two rates and overall rate to get the investment ratio, then scale",
        "catch": "Rs 6,000 inverts the 1:2 alligation ratio to 2:1, giving half of Rs 12,000.",
        "wrong_options": {
            "Rs 12,000": "assuming equal sums even though 7% sits closer to 8% than 5%",
            "Rs 6,000": "inverting the 1:2 alligation ratio to take half of Rs 12,000",
        },
    },
    "A man invests Rs 20,000, part at 5% and the rest at 8% simple interest a year. Had he swapped the two rates, he would have earned Rs 120 more in a year. How much did he invest at 8%?": {
        "method": "Difference of parts = extra interest / rate gap; solve both parts knowing swaps favor larger sum",
        "catch": "Rs 12,000 gives the larger part initially at 5% instead of the smaller part at 8%.",
        "wrong_options": {
            "Rs 10,000": "splitting Rs 20,000 equally instead of applying the Rs 4,000 gap",
            "Rs 12,000": "reporting the larger 5% part instead of the smaller 8% part",
            "Rs 4,000": "stopping at the Rs 4,000 difference between parts instead of solving the 8% part",
        },
    },
    "A man rows 24 km upstream in 6 hours and the same distance downstream in 4 hours. How long would he take to row 15 km in still water?": {
        "method": "Average upstream and downstream speeds for still-water speed, then divide distance by it",
        "catch": "3.75 hours divides 15 km by the 4 km/h upstream speed instead of the 5 km/h still-water speed.",
        "wrong_options": {
            "2.5 hours": "dividing 15 km by the 6 km/h downstream speed instead of still-water speed",
            "3.75 hours": "dividing 15 km by the 4 km/h upstream speed instead of still-water speed",
        },
    },
    "A man spends 70% of his monthly income and saves Rs 6,000 a month. What is his monthly income?": {
        "method": "Income = savings / ((100 - spent %) / 100)",
        "catch": "Rs 14,000 reports the 70% monthly spending instead of the total Rs 20,000 income.",
        "wrong_options": {
            "Rs 10,200": "increasing the Rs 6,000 savings by 70% instead of dividing by 30%",
            "Rs 14,000": "reporting the 70% spent amount instead of total income",
        },
    },
    "A man's income rises by 20% and his spending by 10%, and his savings rise by 50%. What percentage of his income did he save before?": {
        "method": "Set new income minus new spending equal to scaled savings, solve spending ratio, then subtract from 1",
        "catch": "30% adds the 20% income rise and 10% spending rise directly instead of forming a savings equation.",
        "wrong_options": {
            "20%": "dividing (20% - 10%) by 50% without weighting income and spending separately",
            "30%": "adding the 20% income rise and 10% spending rise directly",
        },
    },
    "A man, a woman and a boy can do a job in 3, 4 and 12 days. How many boys must help 1 man and 1 woman to finish it in 1 day?": {
        "method": "Subtract 1-day fractions of helpers from 1, then divide remainder by one boy's daily fraction",
        "catch": "7 counts the 7 boy-equivalents already done by the man and woman instead of subtracting from 12.",
        "wrong_options": {
            "7": "reporting the 7 boy-equivalents covered by the man and woman instead of subtracting from 12",
        },
    },
    "A merchant sells a coat costing Rs 2,000 at a 15% profit and a hat costing Rs 500 at a 20% loss. What is his net profit in rupees?": {
        "method": "Net profit = gain on item 1 - loss on item 2",
        "catch": "Rs 400 adds the Rs 100 hat loss to the Rs 300 coat profit instead of subtracting it.",
        "wrong_options": {
            "Rs 100": "reporting only the Rs 100 loss on the hat",
            "Rs 300": "reporting only the Rs 300 coat profit while ignoring the hat loss",
            "Rs 400": "adding the Rs 100 loss to the Rs 300 profit instead of subtracting it",
        },
    },
    "A moving walkway carries a standing person along it in 45 seconds. Walking on it, the person takes 18 seconds. How long would walking the same length on the ground take?": {
        "method": "Ground-walk rate = moving-walkway rate - standing rate; invert for time",
        "catch": "27 s subtracts 18 s from 45 s directly instead of inverting 1/18 - 1/45.",
        "wrong_options": {
            "27 s": "subtracting 45 - 18 directly instead of subtracting per-second rates",
            "63 s": "adding 45 + 18 directly instead of computing rates",
        },
    },
    "A pipe fills a 480-litre tank at 20 litres a minute, and an outlet drains 8 litres a minute. If the tank starts half full, how many minutes are needed to fill the rest?": {
        "method": "Time = remaining tank volume / (inflow rate - drain rate)",
        "catch": "40 minutes fills the whole 480-litre tank from empty instead of starting half full.",
        "wrong_options": {
            "12 minutes": "dividing the remaining 240 litres by 20 L/min while ignoring the drain",
            "24 minutes": "dividing all 480 litres by 20 L/min while ignoring both the drain and half-full start",
            "40 minutes": "computing time to fill all 480 litres instead of the remaining 240 litres",
        },
    },
    "A plane delayed by 30 minutes flew 100 km/h faster than planned to arrive on time after a 1,500 km flight. What was its planned speed?": {
        "method": "Set distance/v - distance/(v + boost) = delay hours, then solve for planned speed v",
        "catch": "600 km/h reports the faster speed actually flown instead of the planned speed.",
        "wrong_options": {
            "600 km/h": "reporting the increased flown speed instead of the planned speed",
        },
    },
    "A pouch holds 35 coins made of 1-rupee and 2-rupee coins in the ratio 3:2. What is the total value of the coins?": {
        "method": "Total value = sum of (coin count x coin denomination) from ratio parts",
        "catch": "Rs 56 swaps the counts so there are 21 two-rupee coins instead of 14.",
        "wrong_options": {
            "Rs 35": "valuing all 35 coins at 1 rupee each",
            "Rs 56": "swapping the coin counts between 1-rupee and 2-rupee coins",
            "Rs 70": "valuing all 35 coins at 2 rupees each",
        },
    },
    "A printer prints 180 pages in 6 minutes. At the same speed, how many minutes does it take to print 420 pages?": {
        "method": "Time = target pages / (initial pages / initial minutes)",
        "catch": "8 minutes calculates the time for only the extra 240 pages instead of all 420 pages.",
        "wrong_options": {
            "8 minutes": "dividing only the extra 240 pages by the rate instead of all 420 pages",
        },
    },
    "A purse holds 20 coins, all Rs 2 or Rs 5, worth Rs 64 in all. How many Rs 5 coins are there?": {
        "method": "Higher coin count = (total value - total coins x lower value) / value gap",
        "catch": "12 gives the count of Rs 2 coins instead of the 8 Rs 5 coins.",
        "wrong_options": {
            "12": "reporting the count of Rs 2 coins instead of Rs 5 coins",
            "13": "dividing Rs 64 by Rs 5 and rounding as if all coins were Rs 5",
        },
    },
    "A recipe uses flour and sugar in the ratio 5:2. How much sugar goes with 750 g of flour?": {
        "method": "Second ingredient = first quantity x (second parts / first parts)",
        "catch": "1,875 g inverts the 5:2 ratio by multiplying 750 g by 5/2 instead of 2/5.",
        "wrong_options": {
            "1,875 g": "inverting the ratio to multiply 750 g by 5/2 instead of 2/5",
            "150 g": "stopping at 1 ratio part without multiplying by 2 for sugar",
        },
    },
    "A runner covers 4 km in 20 minutes. At the same speed, how long will 10 km take?": {
        "method": "Time = (old time / old distance) x new distance",
        "catch": "8 minutes inverts the proportion by multiplying 20 minutes by 4/10 instead of 10/4.",
        "wrong_options": {
            "26 minutes": "adding the 6 extra kilometres directly in minutes onto 20 minutes",
            "8 minutes": "inverting the proportion to multiply 20 minutes by 4/10 instead of 10/4",
        },
    },
    "A runs 25% faster than B. How much of a start can A give B in a 1 km race so that they finish together?": {
        "method": "Find B distance = race / (speed ratio), then start = race - B distance",
        "catch": "250 m takes 25% of 1,000 m as if B were 25% slower than A rather than A 25% faster than B.",
        "wrong_options": {
            "250 m": "taking 25% of 1,000 m instead of dividing 1,000 m by 1.25",
        },
    },
    "A salesperson averages 38 sales a week over 5 weeks and wants an average of 42 over 8 weeks. How many sales are needed across the remaining 3 weeks?": {
        "method": "Remaining total = (total weeks x target avg) - (past weeks x past avg)",
        "catch": "126 multiplies 3 weeks by 42 while ignoring the shortfall built up over the first 5 weeks.",
        "wrong_options": {
            "114": "multiplying the 3 remaining weeks by the old average 38",
            "126": "multiplying the 3 remaining weeks by 42 without making up the earlier shortfall",
        },
    },
    "A shop sold 240 shirts in March and 25% more in April. How many shirts did it sell in March and April combined?": {
        "method": "Total = month 1 + month 1 x (1 + growth % / 100)",
        "catch": "300 reports April's sales alone instead of adding March and April together.",
        "wrong_options": {
            "300": "reporting April's sales alone without adding March's 240",
            "480": "doubling March's 240 sales and omitting the 25% increase",
            "600": "doubling April's 300 sales instead of adding 240 and 300",
        },
    },
    "A shop's daily sales averaged Rs 4,200 from Monday to Friday and Rs 4,500 from Monday to Saturday. What were Saturday's sales?": {
        "method": "Final day value = (new count x new average) - (old count x old average)",
        "catch": "Rs 5,700 uses 5 and 4 days instead of 6 and 5 days when finding the difference.",
        "wrong_options": {
            "Rs 300": "subtracting the two averages without multiplying by days",
            "Rs 4,500": "reporting the 6-day average directly instead of Saturday's sales",
            "Rs 5,700": "multiplying by 5 and 4 days instead of 6 and 5 days",
        },
    },
    "A shopkeeper borrows Rs 6,000 at 10% simple interest a year and clears the loan after 2 years by paying Rs 5,000 in cash plus a bicycle. What is the bicycle worth?": {
        "method": "Item value = principal + (principal x rate x time / 100) - cash paid",
        "catch": "Rs 1,600 adds only 1 year's Rs 600 interest instead of 2 years' Rs 1,200 before subtracting Rs 5,000.",
        "wrong_options": {
            "Rs 1,000": "subtracting the Rs 5,000 cash paid from Rs 6,000 while ignoring interest",
            "Rs 1,200": "reporting only the 2-year interest without adding principal and subtracting cash",
            "Rs 1,600": "adding only 1 year of interest before subtracting the Rs 5,000 cash paid",
        },
    },
    "A shopkeeper buys 20 pens for Rs 200 and sells each pen for Rs 12. What is his profit percentage?": {
        "method": "Profit % = (selling price - cost per unit) / cost per unit x 100",
        "catch": "10% divides the Rs 2 profit per pen by the 20 pens instead of the Rs 10 cost price.",
        "wrong_options": {
            "10%": "dividing the Rs 2 profit per pen by 20 pens instead of Rs 10 cost",
            "2%": "reading the Rs 2 profit per pen directly as 2%",
        },
    },
    "A shopkeeper buys 40 notebooks for Rs 800. At what price must he sell each notebook to earn a 15% profit?": {
        "method": "Selling price per unit = (total cost / units) x (1 + profit % / 100)",
        "catch": "Rs 35 adds Rs 15 directly onto the Rs 20 unit cost instead of adding 15% of Rs 20.",
        "wrong_options": {
            "Rs 17": "applying a 15% loss instead of a 15% profit",
            "Rs 22": "taking a 10% profit instead of 15%",
            "Rs 35": "adding Rs 15 directly instead of 15% of Rs 20",
        },
    },
    "A shopkeeper buys oranges at 6 for Rs 10 and sells them at 4 for Rs 10. What is his profit percentage?": {
        "method": "Equalize quantity first (LCM), compare total selling price vs total cost, then divide gain by cost",
        "catch": "33.33% divides the profit by the selling price (or bought count 6) instead of cost price.",
        "wrong_options": {
            "33.33%": "measuring profit against selling price (or 6 bought) instead of cost",
        },
    },
    "A shopkeeper sells 20 pens for the price he paid for 25. What is his profit percentage?": {
        "method": "Profit% = (cost articles - sold articles) / sold articles x 100",
        "catch": "20% divides the 5-pen gain by 25 cost pens instead of the 20 pens actually sold.",
        "wrong_options": {
            "20%": "dividing the 5-pen profit by 25 instead of the 20 pens sold",
            "5%": "treating the 5-pen difference directly as 5% without dividing by 20",
        },
    },
    "A spice mix blends pepper at Rs 200 a kg and cloves at Rs 500 a kg in the ratio 2:1 to make 15 kg. What is the total cost of the 15 kg batch?": {
        "method": "Batch cost = total weight x (price 1 x part 1 + price 2 x part 2) / sum of parts",
        "catch": "Rs 6,000 swaps the 10 kg and 5 kg weights so cloves take the 2 parts instead of 1 part.",
        "wrong_options": {
            "Rs 5,250": "splitting 15 kg evenly instead of in the 2:1 ratio",
            "Rs 6,000": "swapping the 10 kg and 5 kg amounts between pepper and cloves",
        },
    },
    "A starts a business with Rs 30,000. B joins 4 months later with Rs 40,000. Out of a year-end profit of Rs 17,000, what is B's share?": {
        "method": "Weight each capital by active months, then multiply profit by target capital-month share",
        "catch": "Rs 9,714 splits profit by the 3:4 capital ratio alone without adjusting for B joining 4 months late.",
        "wrong_options": {
            "Rs 9,000": "reporting A's 9-part share instead of B's 8-part share",
            "Rs 9,714": "sharing profit by 3:4 capitals alone while ignoring B's 8-month duration",
        },
    },
    "A stationer buys pencils at Rs 48 a dozen and sells them at Rs 5 each. What is his profit percentage?": {
        "method": "Profit % = (unit selling price - cost per unit) / cost per unit x 100",
        "catch": "20% divides the Rs 1 profit per pencil by the Rs 5 selling price instead of the Rs 4 cost price.",
        "wrong_options": {
            "20%": "dividing the Rs 1 profit by the Rs 5 selling price instead of Rs 4 cost",
        },
    },
    "A student reads 3/8 of a book on Monday and 1/4 on Tuesday, leaving 60 pages unread. How many pages are in the book?": {
        "method": "Total pages = unread pages / (1 - (fraction 1 + fraction 2))",
        "catch": "96 pages divides 60 unread pages by the 5/8 fraction read instead of the 3/8 unread.",
        "wrong_options": {
            "100 pages": "reporting only the 100 pages read instead of all pages in the book",
            "96 pages": "dividing the 60 unread pages by 5/8 read instead of 3/8 unread",
        },
    },
    "A student scores 36 out of 50 in one paper and 54 out of 100 in another. What is her overall percentage?": {
        "method": "Overall % = (marks 1 + marks 2) / (max 1 + max 2) x 100",
        "catch": "63% averages the 72% and 54% paper scores equally without weighting by 50 and 100 maximum marks.",
        "wrong_options": {
            "54%": "reporting only the second paper's percentage",
            "63%": "averaging the two paper percentages equally instead of weighting by maximum marks",
            "72%": "reporting only the first paper's percentage",
        },
    },
    "A sum earns Rs 600 at 5% simple interest a year over 4 years. What is the sum?": {
        "method": "Principal = total interest x 100 / (rate x time)",
        "catch": "Rs 12,000 divides by the 5% rate without first dividing by the 4 years.",
        "wrong_options": {
            "Rs 1,500": "taking 10% instead of 5% as the rate after dividing by 4 years",
            "Rs 12,000": "dividing the 4-year interest by the 5% rate without dividing by 4 years",
        },
    },
    "A sum earns simple interest equal to half of itself in 10 years. What is the annual rate of interest?": {
        "method": "Rate % = (interest / principal x 100) / years",
        "catch": "50% gives the total 10-year percentage earned without dividing by 10 years.",
        "wrong_options": {
            "10%": "treating the sum as doubling in 10 years instead of growing by half",
            "50%": "forgetting to divide the 50% total interest by 10 years",
        },
    },
    "A sum invested at compound interest amounts to Rs 4,840 in 2 years and Rs 5,324 in 3 years. What is the annual rate of interest?": {
        "method": "Annual rate = (later amount - earlier amount) / earlier amount x 100",
        "catch": "9% divides the Rs 484 growth by the final Rs 5,324 instead of Rs 4,840 and rounds.",
        "wrong_options": {
            "9%": "dividing the Rs 484 growth by final Rs 5,324 instead of Rs 4,840 and rounding",
        },
    },
    "A sum put at simple interest for 4 years would have fetched Rs 360 more had it been invested at a 3% higher annual rate. What is the sum?": {
        "method": "Principal = extra interest / (rate gap x years / 100)",
        "catch": "Rs 12,000 ignores the 4-year period and divides Rs 360 by 3% alone.",
        "wrong_options": {
            "Rs 12,000": "forgetting the 4 years and dividing Rs 360 by 3% alone",
        },
    },
    "A supplies two-fifths of a shop's capital and B supplies the rest, both for one year. Out of a Rs 25,000 profit, what is B's share?": {
        "method": "Partner share = profit x (1 - other partner's capital fraction)",
        "catch": "Rs 10,000 calculates A's 2/5 share instead of B's 3/5 share.",
        "wrong_options": {
            "Rs 10,000": "reporting A's 2/5 share instead of B's 3/5 share",
            "Rs 12,500": "splitting the Rs 25,000 profit in half instead of 2:3",
            "Rs 5,000": "taking 1/5 of profit instead of B's 3/5 share",
        },
    },
    "A takes 15 days to paint a house. B works 40% slower, doing three-fifths of A's daily output. How many days does B take solo?": {
        "method": "Slower time = faster time / speed fraction",
        "catch": "21 days adds 40% of 15 days (6 days) directly onto 15 instead of dividing 15 by 3/5.",
        "wrong_options": {
            "21 days": "adding 40% of 15 days directly to 15 instead of dividing by 3/5",
            "9 days": "multiplying 15 days by 3/5 instead of inverting to 5/3",
        },
    },
    "A takes 18 days to do a job. B works 50% faster than A. How long does B take to do the job solo?": {
        "method": "Faster time = base time / (1 + speed increase % / 100)",
        "catch": "27 days multiplies 18 days by 1.5 instead of dividing by 1.5.",
        "wrong_options": {
            "27 days": "multiplying 18 days by 1.5 instead of dividing",
            "9 days": "treating 50% faster as twice as fast instead of 1.5 times as fast",
        },
    },
    "A tank has two inlets that fill it in 12 and 15 hours, and an outlet that empties it in 10 hours. All three are opened when the tank is half full. How long does it take to fill?": {
        "method": "Net rate = sum of inlet rates - outlet rate; time = unfilled fraction / net rate",
        "catch": "20 hours calculates the time to fill a full tank instead of starting half full.",
        "wrong_options": {
            "20 hours": "computing the fill time from empty instead of starting half full",
        },
    },
    "A tank holds 450 litres. A leak drains 20% of the water, and then 60 litres are added. How much water is in the tank now?": {
        "method": "New volume = initial x (1 - loss % / 100) + added volume",
        "catch": "490 litres subtracts 20 litres instead of 20% before adding 60 litres.",
        "wrong_options": {
            "300 litres": "subtracting the 60 added litres instead of adding them",
            "360 litres": "stopping after the 20% drain without adding the 60 litres",
            "490 litres": "subtracting 20 litres directly instead of 20% of 450 litres",
        },
    },
    "A tank holds 80 litres of pure acid. 20 litres are drawn off and replaced with water, and this is done once more. What is the ratio of acid to water now?": {
        "method": "Find final acid = total x retained fraction squared, subtract from total for water, then simplify",
        "catch": "1:1 subtracts 20 litres twice directly to get 40:40 instead of scaling acid by (3/4) squared.",
        "wrong_options": {
            "1:1": "subtracting 20 litres linearly each round to get 40:40 instead of 45:35",
            "3:1": "stopping after 1 replacement round instead of 2 rounds",
            "7:9": "reversing water-to-acid instead of acid-to-water",
        },
    },
    "A tap pours 18 litres a minute into a 360-litre tank while a drain lets 6 litres a minute out. Starting empty, how many minutes does the tank take to fill?": {
        "method": "Fill time = tank volume / (inflow rate - drain rate)",
        "catch": "20 minutes divides 360 litres by 18 litres a minute while ignoring the drain.",
        "wrong_options": {
            "15 minutes": "adding the 6 L/min drain rate to 18 L/min instead of subtracting",
            "20 minutes": "ignoring the 6 L/min drain and dividing by 18 L/min alone",
            "60 minutes": "dividing 360 litres by the 6 L/min drain rate alone",
        },
    },
    "A town has 12,000 people. 45% of them are men, and 40% of the men are employed. How many employed men are there?": {
        "method": "Subgroup count = total x (group % / 100) x (subgroup % / 100)",
        "catch": "4,800 takes 40% of all 12,000 residents instead of taking 40% of the 5,400 men.",
        "wrong_options": {
            "3,240": "finding the 60% unemployed men instead of the 40% employed men",
            "4,800": "taking 40% of all 12,000 people instead of 40% of the men",
            "5,400": "stopping at the total count of men without taking the 40% employed",
        },
    },
    "A trader buys 5 bottles for Rs 450 and sells each bottle for Rs 72. What is his loss percentage?": {
        "method": "Loss % = (unit cost - unit selling price) / unit cost x 100",
        "catch": "25% divides the Rs 18 loss per bottle by the Rs 72 selling price instead of the Rs 90 cost price.",
        "wrong_options": {
            "18%": "reporting the Rs 18 rupee loss per bottle directly as 18%",
            "25%": "dividing the Rs 18 loss by the Rs 72 selling price instead of Rs 90 cost",
        },
    },
    "A trader buys an old scooter for Rs 8,000, spends Rs 2,000 on repairs and sells it for Rs 12,000. What is his profit percentage?": {
        "method": "Profit % = (selling price - total cost) / total cost x 100",
        "catch": "50% excludes the Rs 2,000 repairs from total cost when finding both profit and base.",
        "wrong_options": {
            "25%": "dividing the Rs 2,000 profit by the Rs 8,000 purchase price instead of Rs 10,000",
            "40%": "omitting the Rs 2,000 repairs from profit while dividing by Rs 10,000",
            "50%": "omitting the Rs 2,000 repairs from both profit and cost price",
        },
    },
    "A train 100 m long crosses a bridge 300 m long in 20 seconds. What is its speed in km/h?": {
        "method": "Speed in km/h = ((train length + bridge length) / seconds) x 18/5",
        "catch": "54 km/h omits the 100 m train length and divides only the 300 m bridge.",
        "wrong_options": {
            "18 km/h": "dividing only the 100 m train length while omitting the 300 m bridge",
            "20 km/h": "reporting the 20 m/s speed directly without converting to km/h",
            "54 km/h": "dividing only the 300 m bridge length while omitting the 100 m train",
        },
    },
    "A train 150 m long runs at 54 km/h. How long does it take to cross a platform 300 m long?": {
        "method": "Time in seconds = (train length + platform length) / (speed km/h x 5/18)",
        "catch": "20 s divides only the 300 m platform length without adding the 150 m train.",
        "wrong_options": {
            "10 s": "using only the train's 150 m length instead of train plus platform",
            "20 s": "omitting the train's 150 m length and using only the 300 m platform",
        },
    },
    "A train 180 m long runs at 72 km/h and crosses a bridge in 24 seconds. How long is the bridge?": {
        "method": "Bridge length = (speed in km/h x 5/18 x seconds) - train length",
        "catch": "480 m gives the total distance travelled without subtracting the 180 m train length.",
        "wrong_options": {
            "480 m": "reporting total distance travelled without subtracting the 180 m train",
            "660 m": "adding the 180 m train length to 480 m instead of subtracting it",
        },
    },
    "A train 240 m long passes a signal pole in 12 seconds. What is its speed in km/h?": {
        "method": "Speed in km/h = (length in m / seconds) x 18/5",
        "catch": "20 km/h reports the metres per second speed without multiplying by 18/5.",
        "wrong_options": {
            "20 km/h": "forgetting to convert 20 m/s into km/h by multiplying by 18/5",
            "60 km/h": "multiplying 20 m/s by 3 instead of 18/5",
        },
    },
    "A train covers 360 km at a uniform speed. Delayed by 1 hour at departure, it runs 12 km/h faster to arrive on time. What is the ratio of its usual speed to the increased speed?": {
        "method": "Solve (distance / v) - (distance / (v + boost)) = delay, then simplify v : (v + boost)",
        "catch": "The ratio has to come from the actual speeds: solve 360/v - 360/(v + 12) = 1 for the usual speed first, not pick a ratio that looks close.",
    },
    "A train moving at 90 km/h passes a telegraph post in 8 seconds. How long is the train?": {
        "method": "Train length in m = (speed in km/h x 5/18) x crossing seconds",
        "catch": "720 m multiplies 90 km/h directly by 8 seconds without converting km/h to m/s.",
        "wrong_options": {
            "720 m": "multiplying 90 km/h directly by 8 seconds without converting to m/s",
        },
    },
    "A vendor buys 12 dozen eggs at Rs 50 a dozen. Two dozen break, and he sells the good 10 dozen at Rs 66 a dozen. What is his profit percentage?": {
        "method": "Profit % = (total revenue - total cost) / total cost x 100",
        "catch": "32% compares Rs 66 against Rs 50 per dozen while ignoring the 2 broken dozens.",
        "wrong_options": {
            "12%": "dividing the Rs 60 profit by the cost of 10 dozens instead of 12 dozens",
            "32%": "comparing per-dozen prices without accounting for the 2 broken dozens",
            "60%": "reading the Rs 60 total profit directly as 60%",
        },
    },
    "A vendor loses 20% by selling 24 oranges for Rs 100. How many should he sell for Rs 100 to gain 20%?": {
        "method": "Target count = old count x (old selling percent / new target selling percent)",
        "catch": "20 applies the 20% gain ratio (24 / 1.2) without removing the original 20% loss first.",
        "wrong_options": {
            "20": "dividing 24 by 1.2 while ignoring the starting 20% loss",
        },
    },
    "A vertical pole 6 m tall casts a shadow 4 m long. At the same moment, how tall is a tree whose shadow is 10 m long?": {
        "method": "Tree height = tree shadow x (pole height / pole shadow)",
        "catch": "12 m adds the pole's 2 m height excess directly onto the tree's 10 m shadow.",
        "wrong_options": {
            "12 m": "adding the 2 m height-shadow difference onto 10 m instead of scaling proportionally",
            "8 m": "subtracting the 2 m height-shadow difference from 10 m instead of scaling",
        },
    },
    "A wall clock costing Rs 720 is sold at a profit of 25%. For how much is it sold?": {
        "method": "Selling price = cost price x (1 + profit % / 100)",
        "catch": "Rs 540 subtracts the 25% profit from Rs 720 instead of adding it.",
        "wrong_options": {
            "Rs 180": "reporting only the Rs 180 profit without adding cost",
            "Rs 540": "subtracting 25% of Rs 720 instead of adding it",
            "Rs 745": "adding Rs 25 directly instead of 25% of Rs 720",
        },
    },
    "A, B and C can do a job in 10, 12 and 15 days. They do it together and are paid Rs 7,500. What is C's share?": {
        "method": "Turn solo days into daily rates, normalize them, then pay C's fraction of total rate",
        "catch": "Rs 2,500 splits Rs 7,500 equally (or reports B's middle share) instead of C's 4/15 share.",
        "wrong_options": {
            "Rs 2,500": "reporting B's 5-part share (or splitting pay equally) instead of C's 4-part share",
            "Rs 3,000": "reporting A's 6-part share instead of C's 4-part share",
        },
    },
    "A, B and C invest Rs 12,000, Rs 18,000 and Rs 30,000 for a year. If A gets Rs 2,400 from the profit, what does C get?": {
        "method": "Target share = known share x (target capital / known capital)",
        "catch": "Rs 12,000 multiplies A's Rs 2,400 share by C's 5 parts without dividing by A's 2 parts.",
        "wrong_options": {
            "Rs 12,000": "multiplying Rs 2,400 by 5 without dividing by A's 2 parts first",
            "Rs 3,600": "reporting B's 3-part share instead of C's 5-part share",
            "Rs 960": "multiplying Rs 2,400 by 2/5 instead of 5/2",
        },
    },
    "A, B and C invest Rs 20,000, Rs 30,000 and an unknown amount for a year. Out of a Rs 20,000 profit, C receives Rs 10,000. How much did C invest?": {
        "method": "Unknown capital = (other capitals) x (partner profit / remaining profit)",
        "catch": "Rs 25,000 halves A + B's Rs 50,000 capital instead of matching C's equal half share.",
        "wrong_options": {
            "Rs 10,000": "echoing C's Rs 10,000 profit share directly as C's capital",
            "Rs 25,000": "halving A + B's Rs 50,000 capital instead of matching it",
        },
    },
    "A, B and C put Rs 2,000, Rs 3,000 and Rs 5,000 into a business for a year. C's share of the profit is Rs 1,500. What is the total profit?": {
        "method": "Total profit = known share x (sum of capitals / known partner's capital)",
        "catch": "Rs 7,500 multiplies C's Rs 1,500 share by C's 5 parts instead of scaling 10/5.",
        "wrong_options": {
            "Rs 4,500": "multiplying Rs 1,500 by the 3 partners instead of dividing by C's half share",
            "Rs 7,500": "multiplying Rs 1,500 by C's 5 capital parts instead of dividing by 5/10",
        },
    },
    "A:B = 2:3 and B:C = 4:5. What is A:C?": {
        "method": "Scale both ratios so the common middle term matches, then form A:C",
        "catch": "2:5 joins the outer terms directly without scaling both ratios to give B the same parts.",
        "wrong_options": {
            "2:5": "combining outer terms directly without matching the middle term B",
            "3:4": "adding corresponding ratio terms together instead of scaling B to a common multiple",
            "4:5": "reporting B:C directly instead of finding A:C",
        },
    },
    "After allowing a 20% discount on the marked price, a trader still earns a 20% profit. By what percentage did he mark up his goods above cost?": {
        "method": "Marked ratio = (1 + profit fraction) / (1 - discount fraction); subtract 1 for markup%",
        "catch": "40% adds the 20% discount and 20% profit directly instead of dividing 1.2 by 0.8.",
        "wrong_options": {
            "25%": "reversing only the 20% discount (1 / 0.8 - 1) without the 20% profit",
            "40%": "adding the 20% discount and 20% profit directly",
            "44%": "compounding two 20% increases instead of dividing 1.2 by 0.8",
        },
    },
    "An amount placed for 9 months at 8% annual simple interest earns Rs 540. Find the amount invested.": {
        "method": "Principal = annualised interest x 100 / annual rate",
        "catch": "Rs 6,750 divides the 9-month Rs 540 interest directly by 8% without annualising it to Rs 720 first.",
        "wrong_options": {
            "Rs 6,000": "dividing the 9-month interest by 9% instead of scaling to a year and dividing by 8%",
            "Rs 6,750": "dividing the 9-month interest directly by 8% without scaling to a full year",
            "Rs 7,200": "dividing the annualised interest by 10% instead of 8%",
        },
    },
    "An article costing Rs 640 is sold at a loss of 15%. For how much is it sold?": {
        "method": "Selling price = cost price x (1 - loss % / 100)",
        "catch": "Rs 736 adds the 15% loss onto Rs 640 instead of subtracting it.",
        "wrong_options": {
            "Rs 625": "subtracting Rs 15 directly instead of 15% of Rs 640",
            "Rs 736": "adding the 15% loss to Rs 640 instead of subtracting it",
            "Rs 96": "reporting only the Rs 96 rupee loss without subtracting from cost",
        },
    },
    "An escalator has 60 steps visible. Taking 1 step a second up the moving stairs, a man reaches the top in 20 seconds. How long would he take standing still?": {
        "method": "Escalator speed = (total steps - walker steps) / elapsed time; time = total steps / speed",
        "catch": "60 s divides the 60 visible steps by the man's 1 step/s instead of the escalator's 2 steps/s.",
        "wrong_options": {
            "40 s": "reporting the 40 steps moved by the escalator instead of dividing 60 by 2",
            "60 s": "dividing 60 steps by the man's 1 step/s instead of the escalator speed",
        },
    },
    "An exam has a maximum of 600 marks with a pass threshold of 45%. A student has 230 marks. How many extra marks does she need to reach the pass mark?": {
        "method": "Extra marks needed = (maximum x pass % / 100) - current score",
        "catch": "270 stops at the pass mark itself without subtracting the student's 230 marks.",
        "wrong_options": {
            "270": "stopping after finding the pass mark without subtracting 230",
            "45": "reporting the 45% threshold percentage directly as marks needed",
            "70": "taking 50% instead of 45% as the pass percentage",
        },
    },
    "An exam requires 30% to pass. Priya scores 165 marks and beats the pass mark by 45 marks. What are the maximum marks?": {
        "method": "Maximum marks = (score - surplus) / (pass % / 100)",
        "catch": "550 divides Priya's 165 marks by 30% without subtracting the 45 surplus marks first.",
        "wrong_options": {
            "550": "dividing Priya's 165 score by 30% without subtracting the 45 surplus",
            "700": "adding the 45 surplus to 165 instead of subtracting it",
        },
    },
    "Anil invests Rs 12,000 for 10 months. How much must Binu invest for 5 months so that Binu receives twice Anil's share of the profit?": {
        "method": "Required capital = (target factor x other capital x other months) / own months",
        "catch": "Rs 24,000 gives equal profit shares rather than twice Anil's share for Binu.",
        "wrong_options": {
            "Rs 12,000": "matching Anil's capital directly without adjusting for 5 months or double share",
            "Rs 24,000": "matching Anil's capital-months for an equal share instead of doubling it",
        },
    },
    "Arjun is 10 years old and his father is 36 years old. After how many years will the father be twice as old as Arjun?": {
        "method": "Years ahead = (father age - son age) - son age",
        "catch": "13 years halves the 26-year age gap directly without subtracting Arjun's current 10 years.",
        "wrong_options": {
            "13 years": "halving the 26-year age gap without subtracting Arjun's 10 years",
            "18 years": "halving the father's 36 age directly",
        },
    },
    "Arun contributes Rs 16,000 for 12 months and Bala contributes Rs 24,000 for 4 months to a food stall. From the Rs 15,000 gain, how much does Bala take?": {
        "method": "Share = profit x (capital x months) / sum of (capital x months)",
        "catch": "Rs 9,000 divides the Rs 15,000 profit by capitals 16:24 alone while ignoring months.",
        "wrong_options": {
            "Rs 10,000": "reporting Arun's 2-part share instead of Bala's 1-part share",
            "Rs 7,500": "splitting Rs 15,000 equally between both partners",
            "Rs 9,000": "dividing profit by capital ratio 2:3 alone while ignoring months",
        },
    },
    "At 10% a year, compound interest on a sum over 3 years exceeds simple interest by Rs 930. What is the sum?": {
        "method": "For 3 years, principal = difference / ((1 + rate)^3 - 1 - 3 x rate)",
        "catch": "Rs 93,000 divides by the 2-year 1% gap instead of the 3-year 3.1% compound gap.",
        "wrong_options": {
            "Rs 31,000": "using 3% by omitting the cubed-rate 0.1% term from 3.1%",
            "Rs 93,000": "using the 2-year 1% gap instead of the 3-year 3.1% gap",
        },
    },
    "At 5% simple interest a year, in how many years will Rs 4,000 grow to Rs 4,800?": {
        "method": "Time = (final amount - principal) / (principal x rate / 100)",
        "catch": "24 years divides the whole Rs 4,800 final amount by 1 year's interest instead of only the Rs 800 interest.",
        "wrong_options": {
            "2 years": "using 10% instead of 5% for the annual interest rate",
            "24 years": "dividing the full Rs 4,800 amount by 1 year's interest instead of subtracting the principal",
        },
    },
    "At 9% simple interest a year, how many months does Rs 4,000 take to earn Rs 270?": {
        "method": "Years = target interest / (principal x rate / 100), then convert to months",
        "catch": "The 9% is a yearly rate: Rs 270 is 3/4 of a year's Rs 360 interest, so the time is 3/4 of 12 months.",
    },
    "At simple interest a sum amounts to Rs 1,120 in 4 years and Rs 1,200 in 5 years. What is the principal?": {
        "method": "Annual interest = amount gap / year gap; principal = earlier amount - its interest",
        "catch": "Rs 1,040 subtracts only 1 year of interest from the 4-year amount instead of all 4 years.",
        "wrong_options": {
            "Rs 1,040": "subtracting only 1 year of interest from the 4-year amount",
            "Rs 720": "subtracting 5 years of interest from the 4-year amount",
            "Rs 880": "subtracting 4 years of interest from the 5-year amount instead of the 4-year amount",
        },
    },
    "At simple interest a sum doubles in 8 years. In how many years does it become 4 times itself?": {
        "method": "Target time = doubling time x (target multiple - 1)",
        "catch": "16 years compounds two doublings across 8-year periods instead of adding three simple interest shares.",
        "wrong_options": {
            "16 years": "applying compound doubling twice over 8 years instead of simple interest",
            "32 years": "multiplying 8 years directly by 4 instead of (4 - 1) interest parts",
        },
    },
    "At the same walking pace, walking down a moving escalator takes 15 seconds and walking up the same escalator against its motion takes 60 seconds. How long would standing on it take to ride down?": {
        "method": "Escalator rate = (with-motion rate - against-motion rate) / 2; invert for time",
        "catch": "24 s solves for the walker's still-stairs time (adding rates) instead of the escalator's standing time.",
        "wrong_options": {
            "24 s": "solving for the walker's still time (adding rates) instead of the escalator time",
            "45 s": "subtracting 60 - 15 directly instead of subtracting per-second rates",
        },
    },
    "Average daily rainfall was 12 mm for the first 4 days of a week and 26 mm for the last 3 days. What was the daily average for the whole 7-day week?": {
        "method": "Weekly average = (days 1 x avg 1 + days 2 x avg 2) / total days",
        "catch": "19 mm averages 12 mm and 26 mm equally without weighting 4 days against 3 days.",
        "wrong_options": {
            "19 mm": "averaging 12 mm and 26 mm equally instead of weighting 4 vs 3 days",
            "20 mm": "swapping the 4-day and 3-day weights between the two periods",
        },
    },
    "B is 60% as efficient as A and takes 8 days longer than A to finish a job. How long does A take?": {
        "method": "Invert efficiency fraction to get time ratio, match excess fraction to day gap for A's time",
        "catch": "20 days reports B's slower time (A + 8 days) instead of A's time.",
        "wrong_options": {
            "20 days": "reporting B's slower solo time instead of A's faster solo time",
        },
    },
    "Bank P pays 8% simple interest a year and Bank Q pays 5%. Over 3 years on Rs 5,000, how much extra interest does Bank P pay?": {
        "method": "Extra interest = principal x (rate 1 - rate 2) / 100 x years",
        "catch": "Rs 150 calculates the 3% rate difference for 1 year only instead of multiplying across 3 years.",
        "wrong_options": {
            "Rs 1,200": "reporting Bank P's total 3-year interest instead of the difference",
            "Rs 150": "calculating the extra interest for 1 year instead of 3 years",
            "Rs 750": "reporting Bank Q's total 3-year interest instead of the difference",
        },
    },
    "By selling 33 metres of cloth, a trader gains the selling price of 11 metres. What is his gain percentage?": {
        "method": "Express cost = sold - gain (all in selling price units), then gain% = gain / cost x 100",
        "catch": "33.33% divides the 11-metre gain by 33 selling price instead of 22 cost equivalent.",
        "wrong_options": {
            "25%": "adding 33 + 11 for the base (11 / 44) instead of subtracting 33 - 11",
            "33.33%": "dividing gain by selling price (11 / 33) instead of cost (11 / 22)",
        },
    },
    "By selling a bag for Rs 1,000, a shopkeeper makes a profit of Rs 200. What is his profit percentage?": {
        "method": "Profit % = profit / (selling price - profit) x 100",
        "catch": "20% divides the Rs 200 profit by the Rs 1,000 selling price instead of the Rs 800 cost price.",
        "wrong_options": {
            "20%": "dividing the Rs 200 profit by the Rs 1,000 selling price instead of Rs 800 cost",
        },
    },
    "By selling a watch for Rs 800, a trader suffers a loss of Rs 200. What is his loss percentage?": {
        "method": "Loss % = loss / (selling price + loss) x 100",
        "catch": "25% divides the Rs 200 loss by the Rs 800 selling price instead of the Rs 1,000 cost price.",
        "wrong_options": {
            "25%": "dividing the Rs 200 loss by the Rs 800 selling price instead of Rs 1,000 cost",
        },
    },
    "Class A has 20 students averaging 65 marks, and Class B has 30 students averaging 75 marks. What is the combined average?": {
        "method": "Combined average = (count A x avg A + count B x avg B) / (count A + count B)",
        "catch": "70 averages 65 and 75 equally instead of weighting by 20 and 30 students.",
        "wrong_options": {
            "69": "swapping the 20 and 30 student counts between the two classes",
            "70": "averaging 65 and 75 equally instead of weighting by 20 and 30 students",
        },
    },
    "Dev and Esha each invest Rs 50,000. Dev keeps his money in for 5 months and Esha for 7 months. If Esha earns Rs 3,500, what is Dev's share?": {
        "method": "Other share = known share x (other months / known months)",
        "catch": "Rs 4,900 flips the 5:7 duration ratio by multiplying Rs 3,500 by 7/5 instead of 5/7.",
        "wrong_options": {
            "Rs 3,500": "matching Esha's profit because both invested Rs 50,000",
            "Rs 4,900": "multiplying Rs 3,500 by 7/5 instead of 5/7",
            "Rs 6,000": "reporting total combined profit instead of Dev's share",
        },
    },
    "Find the simple interest on Rs 7,500 at 9% a year for 1 year and 4 months.": {
        "method": "Simple interest = principal x rate / 100 x time in years",
        "catch": "Rs 945 converts 1 year 4 months into 1.4 years instead of 4/3 years.",
        "wrong_options": {
            "Rs 1,350": "rounding 1 year 4 months up to 2 full years",
            "Rs 675": "calculating interest for 1 year only and dropping the 4 months",
            "Rs 945": "treating 1 year 4 months as 1.4 years instead of 4/3 years",
        },
    },
    "Five consecutive odd numbers add up to 135. What is the smallest of the five?": {
        "method": "Smallest of consecutive odd numbers = (sum / count) - (count - 1)",
        "catch": "25 steps down by 1s instead of 2s from the middle odd number 27.",
        "wrong_options": {
            "25": "stepping down by 1s from the middle number 27 instead of 2s",
            "27": "stopping at the middle number instead of stepping down to the smallest",
            "31": "reporting the largest of the five odd numbers instead of the smallest",
        },
    },
    "Five years ago A was three times as old as B. Ten years from now A will be twice as old as B. What is the sum of their ages now?": {
        "method": "Write present ages from two time shifts, solve both, then add present ages",
        "catch": "60 reports the sum of their ages 5 years ago instead of shifting both forward to today.",
        "wrong_options": {
            "50": "reporting A's present age alone instead of the sum of both",
            "60": "reporting the sum of their ages 5 years ago instead of today",
            "65": "adding the 5 elapsed years only once to their 5-years-ago sum of 60",
        },
    },
    "Five years ago, the sum of the ages of A and B was 30 years. Today A is 25 years old. How old is B today?": {
        "method": "Present B age = (past sum + 2 x years ago) - present A age",
        "catch": "10 years adds the 5 years elapsed only once to the past sum instead of once per person.",
        "wrong_options": {
            "10 years": "adding 5 years once instead of twice to the past 30 sum",
            "5 years": "subtracting A's 25 from the past 30 sum without moving ages forward",
        },
    },
    "From a 25-litre container of milk, 5 litres are removed and replaced with water, again and again. How many times in all must this be done before less than half the container is milk?": {
        "method": "Raise retained fraction to successive powers until below half",
        "catch": "3 assumes 5 litres of pure milk leave each round so 15 litres gone beats half.",
        "wrong_options": {
            "3": "subtracting 5 litres linearly per round without compounding dilution",
        },
    },
    "From a 60-litre jar of wine, 6 litres are drawn and replaced with water, twice in all. What percentage of the jar is now wine?": {
        "method": "Remaining percent = (1 - draw / capacity) raised to rounds x 100",
        "catch": "80% subtracts 10% twice directly instead of compounding 0.9 x 0.9.",
        "wrong_options": {
            "80%": "subtracting 10% twice linearly instead of multiplying retained fractions",
            "90%": "stopping after 1 replacement round instead of 2 rounds",
        },
    },
    "How many litres of water must be added to 30 litres of a 40% acid solution to make it 25% acid?": {
        "method": "Keep solute fixed, divide by target concentration for new total, then subtract initial volume",
        "catch": "12 litres stops at the 12 litres of acid inside instead of computing the added water.",
        "wrong_options": {
            "12 litres": "reporting the 12 litres of acid instead of water added",
        },
    },
    "How much pure alcohol must be added to 40 litres of a 20% alcohol solution to make it 50% alcohol?": {
        "method": "Keep the non-added liquid constant, find new total from its complement%, then subtract old volume",
        "catch": "12 litres takes 30% of 40 litres while ignoring that adding alcohol also raises total volume.",
        "wrong_options": {
            "12 litres": "taking (50% - 20%) of 40 litres while forgetting the total grows",
        },
    },
    "How much simple interest accrues on Rs 9,000 over 8 months at an annual rate of 10%?": {
        "method": "Simple interest = principal x (rate / 100) x time in years",
        "catch": "Rs 720 treats 8 months as 0.8 of a year instead of 8/12 of a year.",
        "wrong_options": {
            "Rs 450": "calculating interest for half a year instead of 8/12 of a year",
            "Rs 720": "treating 8 months as 0.8 of a year instead of 8/12",
            "Rs 900": "calculating interest for a full year instead of 8 months",
        },
    },
    "If 6 kg of rice costs Rs 270, how much do 10 kg cost?": {
        "method": "New cost = (old cost / old quantity) x new quantity",
        "catch": "Rs 162 sets up the ratio upside down by multiplying by 6/10 instead of 10/6.",
        "wrong_options": {
            "Rs 162": "multiplying Rs 270 by 6/10 instead of 10/6",
            "Rs 315": "adding the cost of 1 extra kg instead of 4 extra kg",
        },
    },
    "In a 1 km race A beats B by 40 m, or by 8 seconds. How long does A take to run the race?": {
        "method": "Loser speed = distance gap / time gap; loser time = race / loser speed; winner = loser time - gap",
        "catch": "200 s reports loser B's time instead of subtracting 8 s for winner A.",
        "wrong_options": {
            "200 s": "reporting B's finish time without subtracting 8 s for A",
            "208 s": "adding 8 s to B's 200 s time instead of subtracting 8 s",
        },
    },
    "In a 1-year venture, X puts in Rs 36,000 and Y puts in Rs 24,000. Out of a Rs 15,000 profit, how much goes to X?": {
        "method": "Partner share = profit x (partner capital / sum of capitals)",
        "catch": "Rs 6,000 reports Y's 2-part share instead of X's 3-part share.",
        "wrong_options": {
            "Rs 3,000": "stopping at 1 ratio part instead of multiplying by X's 3 parts",
            "Rs 6,000": "reporting Y's 2-part share instead of X's 3-part share",
            "Rs 7,500": "splitting the Rs 15,000 profit equally instead of 3:2",
        },
    },
    "In a 100 m race A beats B by 20 m, and in the same race A beats C by 28 m. In a 100 m race, by how many metres does B beat C?": {
        "method": "Scale C's covered distance proportionally from B's partial distance to full race distance",
        "catch": "8 m subtracts 20 m from 28 m directly instead of scaling C's pace over a full 100 m.",
        "wrong_options": {
            "8 m": "subtracting 28 m minus 20 m directly without scaling from 80 m to 100 m",
        },
    },
    "In a 200 m race A beats B by 20 m, and in a 200 m race B beats C by 25 m. By how many metres does A beat C in a 200 m race?": {
        "method": "Scale C's finished fraction by B's position when A finishes, then subtract from race length",
        "catch": "45 m adds the 20 m and 25 m margins directly without scaling C's pace to B's 180 m.",
        "wrong_options": {
            "45 m": "adding both 20 m and 25 m gaps directly without scaling C against B's 180 m",
        },
    },
    "In a class of 40 students, 3/8 walk to school and 1/5 of the rest cycle. How many students cycle?": {
        "method": "Target count = total x (1 - first fraction) x second fraction of remainder",
        "catch": "8 takes 1/5 of all 40 students instead of 1/5 of the 25 non-walkers.",
        "wrong_options": {
            "23": "adding the 15 walkers to 1/5 of the whole class",
            "25": "reporting all 25 non-walkers without taking 1/5 who cycle",
            "8": "taking 1/5 of all 40 students instead of 1/5 of the remaining 25",
        },
    },
    "In a college exam, 24 of 40 students passed in Section A and 48 of 60 passed in Section B. What percentage of both sections combined passed?": {
        "method": "Combined pass % = total passing / total students x 100",
        "catch": "70% takes the simple average of 60% and 80% instead of weighting by 40 and 60 students.",
        "wrong_options": {
            "60%": "reporting only Section A's pass percentage",
            "70%": "averaging 60% and 80% equally instead of weighting by section sizes",
            "80%": "reporting only Section B's pass percentage",
        },
    },
    "In a library, 60% of the books are fiction and the other 180 are non-fiction. How many books does the library have?": {
        "method": "Total = known remainder count / ((100 - first %) / 100)",
        "catch": "300 divides the 180 non-fiction books by fiction's 60% instead of non-fiction's 40%.",
        "wrong_options": {
            "108": "multiplying 180 by 60% instead of dividing by 40%",
            "270": "reporting only the fiction book count instead of the library total",
            "300": "dividing the 180 non-fiction books by the 60% fiction share instead of 40%",
        },
    },
    "In a school of 800 pupils, 25% are in the sports club, and 30% of the club play chess. How many club members do not play chess?": {
        "method": "Remaining count = total x (group % / 100) x ((100 - sub %) / 100)",
        "catch": "60 counts the club members who play chess instead of the 70% who do not.",
        "wrong_options": {
            "200": "stopping at the total club membership without excluding chess players",
            "560": "taking 70% of the entire 800 school instead of the 200 club members",
            "60": "counting the 30% who play chess instead of the 70% who do not",
        },
    },
    "In a school, the ratio of teachers to clerks is 3:4 and the ratio of clerks to guards is 6:5. What is the ratio of teachers to guards?": {
        "method": "Match the middle clerk parts across both ratios, then simplify teachers:guards",
        "catch": "3:5 joins the outer terms directly without scaling the clerk parts to match.",
        "wrong_options": {
            "10:9": "reversing the final ratio as guards to teachers",
            "3:5": "joining the outer terms directly without matching the clerk terms",
        },
    },
    "In an election between two candidates, 10% of the votes cast were invalid. The winner got 60% of the valid votes and won by 900 votes. How many votes were cast?": {
        "method": "Valid votes = margin / winner-minus-loser share; cast votes = valid / (1 - invalid fraction)",
        "catch": "4,500 stops at valid votes without dividing by 0.9 for invalid votes.",
        "wrong_options": {
            "4,050": "multiplying 4,500 valid votes by 0.9 instead of dividing by 0.9",
            "4,500": "stopping at valid votes while ignoring the 10% invalid votes",
        },
    },
    "In an election between two candidates, 20% of the voters on the roll did not vote and 10% of the votes cast were invalid. The winner got 55% of the valid votes and won by 360 votes. How many voters were on the roll?": {
        "method": "Work backward from valid votes to cast votes, then divide by voter-turnout fraction",
        "catch": "4,000 stops at votes cast without dividing by 0.8 for the total roll.",
        "wrong_options": {
            "3,600": "stopping at valid votes without reversing invalid or non-voting shares",
            "4,000": "stopping at votes cast without accounting for 20% non-voters",
            "4,500": "skipping the 10% invalid adjustment and dividing valid votes directly by 0.8",
        },
    },
    "In an election between two candidates, the winner got 54% of all the votes cast, 2% of the votes cast were invalid, and the winner won by 400 votes. How many votes were cast?": {
        "method": "Find loser share of cast votes = 100 - winner% - invalid%, then divide margin by gap",
        "catch": "5,000 forgets the 2% invalid votes and gives the loser 46% instead of 44%.",
        "wrong_options": {
            "3,920": "reporting the 98% valid votes instead of all cast votes",
            "5,000": "giving the loser 46% by omitting the 2% invalid votes",
        },
    },
    "In an exam, the boys average 72 and the girls average 80, while the class as a whole averages 75. If there are 15 boys, how many girls took the exam?": {
        "method": "Use alligation between group averages and class average for headcount ratio, then scale",
        "catch": "25 reverses the 5:3 boys-to-girls ratio when scaling from 15 boys.",
        "wrong_options": {
            "25": "inverting the 5:3 alligation ratio to 3:5 when scaling 15 boys",
        },
    },
    "In still water a boat moves at 15 km/h and the river flows at 5 km/h. How long does it take to travel 40 km upstream?": {
        "method": "Upstream time = distance / (still-water speed - stream speed)",
        "catch": "2 hours adds the stream speed (20 km/h) instead of subtracting it for upstream travel.",
        "wrong_options": {
            "2 hours": "adding the 5 km/h stream speed instead of subtracting it",
            "8 hours": "dividing 40 km by the 5 km/h stream speed alone",
        },
    },
    "Increasing her speed by 25% saves a cyclist 12 minutes on her usual route. What is her usual time?": {
        "method": "Invert speed ratio to get new-to-usual time ratio, then match saved fraction to minutes saved",
        "catch": "48 minutes takes 25% of usual time as 12 (or stops at the reduced time) instead of 20%.",
        "wrong_options": {
            "48 minutes": "treating 12 minutes saved as 25% of usual time instead of 20% (also the new time)",
        },
    },
    "Jar A has 20 litres of a 40% acid solution and Jar B has 30 litres of pure water. Both are poured into one vat. What percentage of the vat is acid?": {
        "method": "Combined % = (vol 1 x % 1) / (vol 1 + vol 2)",
        "catch": "20% averages 40% and 0% equally instead of weighting by 20 litres and 30 litres.",
        "wrong_options": {
            "20%": "averaging 40% and 0% equally instead of weighting 20 vs 30 litres",
            "24%": "swapping the 20-litre and 30-litre volumes between Jar A and Jar B",
            "40%": "keeping Jar A's concentration while ignoring Jar B's 30 litres",
        },
    },
    "Jar X holds 20 litres of milk and water in the ratio 3:1, and Jar Y holds 30 litres in the ratio 2:3. Both jars are emptied into one tub. What is the ratio of milk to water in the tub?": {
        "method": "Convert both jars into litres of milk and water, add across jars, then form ratio",
        "catch": "5:4 adds the ratio numbers directly without scaling by the 20-litre and 30-litre volumes.",
        "wrong_options": {
            "23:27": "reversing the final milk-to-water ratio as water to milk",
            "5:4": "adding the given ratio terms directly without using jar volumes",
        },
    },
    "Leela puts Rs 40,000 into a bakery for 9 months while Omar puts Rs 30,000 in for a full 12-month year. They divide a Rs 28,000 profit proportionally. How much does Omar get?": {
        "method": "Share = profit x (capital x months) / sum of (capital x months)",
        "catch": "Rs 12,000 divides the Rs 28,000 profit by capitals (4:3) while forgetting months (9:12).",
        "wrong_options": {
            "Rs 12,000": "dividing by capitals 40:30 alone while ignoring months",
            "Rs 16,000": "dividing by months 9:12 alone while ignoring capitals",
        },
    },
    "Meera invests Rs 25,000 for 6 months and Nita invests Rs 20,000 for 10 months. If Meera receives Rs 6,000 as profit, what is the total profit?": {
        "method": "Total profit = known share x sum of capital-months / own capital-months",
        "catch": "Rs 8,000 calculates Nita's share alone instead of the Rs 14,000 combined profit.",
        "wrong_options": {
            "Rs 10,800": "ignoring months and scaling by the 25:20 capital ratio alone",
            "Rs 12,000": "doubling Meera's share as if profit split equally",
            "Rs 8,000": "reporting only Nita's profit share instead of total profit",
        },
    },
    "Meera puts Rs 4,000 at 6% simple interest and Rs 3,000 at 5% a year. How much total interest does she earn in 2 years?": {
        "method": "Total interest = (P1 x R1 + P2 x R2) / 100 x years",
        "catch": "Rs 390 finds the combined interest for 1 year only without multiplying by 2 years.",
        "wrong_options": {
            "Rs 390": "calculating combined interest for 1 year instead of 2 years",
            "Rs 700": "applying the 5% rate to both deposits instead of 6% and 5%",
            "Rs 840": "applying the 6% rate to both deposits instead of 6% and 5%",
        },
    },
    "Milk and water sit in the ratio 3:2 in a 45-litre can, and 5 litres of pure milk are added. What percentage of the final mixture is water?": {
        "method": "Water % = unchanged water volume / (initial total + added milk) x 100",
        "catch": "40% keeps the original 45-litre total while forgetting the 5 litres of added milk.",
        "wrong_options": {
            "40%": "ignoring the 5 added litres of milk and keeping 2/5 as water",
            "64%": "reporting the final milk percentage instead of the water percentage",
        },
    },
    "Mohan is 26 years old and Sohan is 32 years old. What was the ratio of Mohan's age to Sohan's age 8 years ago?": {
        "method": "Subtract elapsed years from both ages first, then simplify ratio",
        "catch": "13:16 simplifies their present 26:32 ages without subtracting 8 years from each.",
        "wrong_options": {
            "13:16": "taking the present ratio 26:32 without subtracting 8 years",
            "4:3": "reversing Sohan to Mohan instead of Mohan to Sohan",
        },
    },
    "Monthly bus ridership dropped from 2,500 to 2,000 passengers. By what percentage did ridership drop?": {
        "method": "Percentage drop = (old value - new value) / old value x 100",
        "catch": "25% divides the 500 drop by the new count 2,000 instead of the original 2,500.",
        "wrong_options": {
            "25%": "dividing the 500 passenger drop by the new 2,000 count instead of 2,500",
        },
    },
    "Mortar mixes cement and sand in the ratio 2:5. If a builder uses 30 kg of cement, what is the total weight of the mortar?": {
        "method": "Total weight = (cement / cement parts) x sum of cement and sand parts",
        "catch": "75 kg gives the sand weight alone without adding the 30 kg of cement.",
        "wrong_options": {
            "12 kg": "multiplying 30 kg by 2/5 to invert the ratio",
            "42 kg": "finding sand as 30 x 2/5 = 12 kg and adding the 30 kg cement",
            "75 kg": "reporting only the 5 parts of sand without adding the 30 kg cement",
        },
    },
    "On a certain sum, compound interest for 2 years at 10% a year is Rs 50 more than simple interest. What is the sum?": {
        "method": "For 2 years, principal = CI-SI difference / (rate / 100) squared",
        "catch": "Rs 500 divides Rs 50 by 10% once instead of dividing by 10% squared (1%).",
        "wrong_options": {
            "Rs 2,500": "multiplying the 1% squared-rate gap by 2 years before dividing Rs 50",
            "Rs 500": "dividing Rs 50 by 10% once instead of by 10% squared",
        },
    },
    "On a circular track, A completes a lap in 6 minutes and B in 9 minutes, running the same way from the same point. How many times does A pass B in 1 hour?": {
        "method": "Overtake period = 1 / (faster lap rate - slower lap rate); passes = floor(total time / period)",
        "catch": "4 rounds 60 / 18 = 3.33 up to 4 (or counts the start at minute 0 as a pass).",
        "wrong_options": {
            "10": "counting all 10 of A's total laps instead of passes over B",
            "4": "rounding 3.33 overtakes up to 4 (or counting t = 0 start as a pass)",
        },
    },
    "On a map drawn to a scale of 1:50,000, two towns are 6 cm apart. How far apart are they on the ground?": {
        "method": "Real distance in km = (map cm x scale factor) / 100000",
        "catch": "30 km drops a zero when converting centimetres into kilometres.",
        "wrong_options": {
            "30 km": "dividing centimetres by 10,000 instead of 100,000 when converting to kilometres",
            "300 km": "dividing centimetres by 1,000 instead of 100,000 when converting to kilometres",
        },
    },
    "On a map with scale 1:25,000, what length in centimetres represents 5 km on the ground?": {
        "method": "Map length in cm = (real km x 100000) / scale factor",
        "catch": "2 cm converts 1 km using 10,000 cm instead of 100,000 cm.",
        "wrong_options": {
            "2 cm": "converting each kilometre as 10,000 cm instead of 100,000 cm",
            "200 cm": "converting each kilometre as 1,000,000 cm instead of 100,000 cm",
            "5 cm": "reporting the 5 km distance directly in centimetres without scaling",
        },
    },
    "On a trip, the ratio of petrol cost to toll cost is 7:2, and the tolls come to Rs 360. What is the total cost of petrol and tolls?": {
        "method": "Total cost = (toll / toll parts) x sum of petrol and toll parts",
        "catch": "Rs 1,260 finds the petrol cost alone without adding the Rs 360 tolls.",
        "wrong_options": {
            "Rs 1,260": "reporting only the petrol cost without adding the Rs 360 tolls",
            "Rs 2,520": "multiplying the 2-part toll by 7 without dividing by 2 first",
        },
    },
    "One crew paves 1/4 of a lane in May and another paves 2/5 of it in June. What fraction of the lane remains unpaved?": {
        "method": "Unpaved fraction = 1 - (fraction 1 + fraction 2)",
        "catch": "13/20 gives the fraction already paved rather than subtracting from 1.",
        "wrong_options": {
            "13/20": "reporting the paved fraction instead of subtracting from 1",
            "2/3": "adding numerators and denominators directly (3/9) before subtracting from 1",
            "3/20": "subtracting the two given fractions instead of subtracting their sum from 1",
        },
    },
    "P and Q invest Rs 18,000 and Rs 24,000 for the same period. If P receives Rs 4,500 as profit, what does Q receive?": {
        "method": "Q share = P share x (Q capital / P capital)",
        "catch": "Rs 3,375 inverts the 3:4 capital ratio by multiplying Rs 4,500 by 3/4 instead of 4/3.",
        "wrong_options": {
            "Rs 10,500": "reporting P and Q's combined profit instead of Q's share",
            "Rs 3,375": "multiplying P's Rs 4,500 share by 3/4 instead of 4/3",
            "Rs 4,500": "assuming equal profit shares despite unequal capitals",
        },
    },
    "P invests Rs 24,000 for 10 months and Q invests Rs 30,000 for 6 months. Out of a profit of Rs 21,000, what is the difference between their shares?": {
        "method": "Gap = profit x (difference of capital-months) / (sum of capital-months)",
        "catch": "Rs 12,000 reports P's entire share instead of subtracting Q's Rs 9,000 share.",
        "wrong_options": {
            "Rs 12,000": "reporting P's full share instead of P minus Q",
            "Rs 9,000": "reporting Q's full share instead of P minus Q",
        },
    },
    "Pipe A fills a tank in 20 minutes and pipe B in 30 minutes. Both are opened together, but A is turned off before the tank is full and B finishes the job, so the tank fills in 18 minutes in all. For how many minutes was A open?": {
        "method": "Compute staying pipe's full-time share, then time the shut pipe on the remaining fraction",
        "catch": "12 minutes multiplies A's remaining 2/5 share by B's 30-minute time instead of A's 20-minute time.",
        "wrong_options": {
            "10 minutes": "reporting the 10 minutes B ran alone after A shut instead of A's open time",
            "12 minutes": "multiplying A's 2/5 share by B's 30-minute time instead of A's 20-minute time",
        },
    },
    "Pipes A and B fill a tank in 10 and 15 hours. Both are opened together, but a leak empties a thirtieth of the tank every hour until it is found and fixed after 4 hours. How long does the tank take to fill in all?": {
        "method": "Find work done with the leak before repair, then divide remaining work by combined inlet rate",
        "catch": "7.5 hours assumes the leak stays open the entire time instead of being fixed after 4 hours.",
        "wrong_options": {
            "6 hours": "ignoring the leak altogether and computing combined inlet time",
            "7.5 hours": "keeping the leak open throughout instead of fixing it after 4 hours",
        },
    },
    "Priya scores 74, 82 and 78 on three weekly tests. What must she score on the fourth test to average 80 across all four?": {
        "method": "Needed score = (total tests x target avg) - sum of earlier scores",
        "catch": "80 aims for the target average on the last test without making up the earlier shortfall.",
        "wrong_options": {
            "78": "reporting the average of the first three tests",
            "80": "reporting the 80 target average without covering the earlier shortfall",
        },
    },
    "Ravi can paint a fence in 10 days. He works for 4 days and is paid Rs 1,200 for the work completed. What is the pay for the whole fence?": {
        "method": "Total pay = partial pay x (total days / days worked)",
        "catch": "Rs 12,000 multiplies Rs 1,200 by all 10 days without dividing by the 4 days worked.",
        "wrong_options": {
            "Rs 12,000": "multiplying Rs 1,200 by 10 days without dividing by 4 days",
            "Rs 4,800": "multiplying Rs 1,200 by the 4 days worked instead of scaling 10/4",
        },
    },
    "Ravi is 12 years old and his father is 3 times his age. How old will his father be when Ravi is 20?": {
        "method": "Future father age = target son age + (initial father age - initial son age)",
        "catch": "60 triples Ravi's future age 20 instead of preserving the constant 24-year age gap.",
        "wrong_options": {
            "36": "reporting the father's present age without adding the 8 years",
            "60": "multiplying Ravi's future age 20 by 3 instead of adding the constant 24-year gap",
        },
    },
    "Ravi is twice as old as his sister Maya. Six years ago, Maya was 7 years old. How old is Ravi now?": {
        "method": "Present age = multiplier x (past age + years elapsed)",
        "catch": "20 years doubles Maya's past age (14) first and adds 6 afterwards instead of adding 6 first.",
        "wrong_options": {
            "13 years": "stopping at Maya's present age without doubling for Ravi",
            "14 years": "doubling Maya's past age 7 while forgetting to add 6 years",
            "20 years": "doubling Maya's past age 7 first and then adding 6 years",
        },
    },
    "Ravi spends 25% of his pay on rent and 40% on food, saving the remaining Rs 8,400. What is his monthly pay?": {
        "method": "Income = savings / ((100 - sum of expense %) / 100)",
        "catch": "Rs 33,600 divides savings by rent's 25% share instead of the remaining 35% saved.",
        "wrong_options": {
            "Rs 15,600": "reporting the 65% total spent instead of monthly pay",
            "Rs 21,000": "dividing savings by the 40% food share instead of 35% saved",
            "Rs 33,600": "dividing savings by the 25% rent share instead of 35% saved",
        },
    },
    "Reena is half as old as Meena, and Seema is 12 years old, which is one-third of Meena's age. How old is Reena?": {
        "method": "Find Meena's age by scaling Seema's age by 3, then halve for Reena",
        "catch": "36 years stops at Meena's age instead of halving it to find Reena's age.",
        "wrong_options": {
            "36 years": "stopping at Meena's age without halving for Reena",
            "6 years": "halving Seema's 12 years directly instead of scaling up to Meena first",
        },
    },
    "Rice at Rs 40 a kg and rice at Rs 60 a kg are mixed in the ratio 3:2. What is the price of the mixture per kg?": {
        "method": "Blend price = (part 1 x price 1 + part 2 x price 2) / (part 1 + part 2)",
        "catch": "Rs 50 averages Rs 40 and Rs 60 equally without using the 3:2 ratio.",
        "wrong_options": {
            "Rs 50": "averaging Rs 40 and Rs 60 equally while ignoring the 3:2 ratio",
            "Rs 52": "swapping the 3 and 2 weights between the Rs 40 and Rs 60 rice",
        },
    },
    "Ritu invests Rs 24,000 for 9 months. For how many months must Sara invest Rs 18,000 so that profit splits in the ratio 3:2 (Ritu to Sara)?": {
        "method": "Sara months = (target fraction x Ritu capital x Ritu months) / Sara capital",
        "catch": "12 months makes capital-months equal (1:1) instead of giving Sara 2/3 of Ritu's share.",
        "wrong_options": {
            "12 months": "setting capital-months equal for a 1:1 split instead of 3:2",
            "6 months": "scaling 9 months by 2/3 while forgetting their capitals differ",
            "9 months": "copying Ritu's 9 months without adjusting for capital or ratio",
        },
    },
    "Rohan invests Rs 20,000 for 6 months. For how many months must Sita invest Rs 30,000 so that they share the profit equally?": {
        "method": "Required months = (other capital x other months) / own capital",
        "catch": "9 months flips the capital ratio by scaling 6 months up by 30/20 instead of 20/30.",
        "wrong_options": {
            "6 months": "copying Rohan's 6 months without adjusting for capital",
            "9 months": "inverting the capital ratio to multiply 6 months by 30/20 instead of 20/30",
        },
    },
    "Rs 1,500 is lent at 4% simple interest a year and Rs 2,000 at 5%. What is the total interest on the two loans for one year?": {
        "method": "Total interest = (principal 1 x rate 1 + principal 2 x rate 2) / 100",
        "catch": "Rs 315 applies the combined 9% rate to the combined Rs 3,500 total instead of weighting each loan separately.",
        "wrong_options": {
            "Rs 155": "swapping the 4% and 5% rates between the two principals",
            "Rs 175": "applying the 5% rate to both loans combined",
            "Rs 315": "applying the summed 9% rate to the entire Rs 3,500 combined principal",
        },
    },
    "Rs 1,800 is divided between A and B in the ratio 4:5. What is B's share?": {
        "method": "Target share = total x (target parts / sum of ratio parts)",
        "catch": "Rs 800 reports A's 4-part share instead of B's 5-part share.",
        "wrong_options": {
            "Rs 360": "dividing the total by B's 5 parts instead of all 9 parts",
            "Rs 800": "reporting A's 4-part share instead of B's 5-part share",
            "Rs 900": "dividing the Rs 1,800 total equally between A and B",
        },
    },
    "Rs 10,000 is lent in two parts, one at 8% and the other at 10% simple interest a year. The total interest after one year is Rs 920. How much was lent at 8%?": {
        "method": "Find average rate = interest / total, then apply alligation between the two rates",
        "catch": "Rs 6,000 gives the sum lent at 10% instead of the sum lent at 8%.",
        "wrong_options": {
            "Rs 5,000": "splitting Rs 10,000 equally without matching the 9.2% average rate",
            "Rs 6,000": "reporting the larger Rs 6,000 share at 10% instead of at 8%",
        },
    },
    "Rs 11,000 is split into two parts so that the simple interest on the first at 5% a year for 4 years equals the simple interest on the second at 8% a year for 3 years. What is the first part?": {
        "method": "Compute rate x years percent for each part, invert that ratio for principal parts, then split sum",
        "catch": "Rs 5,000 reports the second part (20-part weight) instead of the first part.",
        "wrong_options": {
            "Rs 5,000": "reporting the second part instead of the first part",
        },
    },
    "Rs 12,000 is borrowed for 9 months at 8% simple interest a year. What is the total amount payable at the end?": {
        "method": "Amount = principal + (principal x rate x time in years / 100)",
        "catch": "Rs 12,960 adds a full year's 8% interest instead of scaling to 9/12 of a year.",
        "wrong_options": {
            "Rs 12,640": "calculating interest for 8 months instead of 9 months",
            "Rs 12,960": "adding a full year's interest instead of scaling for 9 months",
            "Rs 720": "reporting only the 9-month interest without adding the Rs 12,000 principal",
        },
    },
    "Rs 12,000 is lent partly at 10% and partly at 15% simple interest. The interest after one year is 12% of the whole sum. How much was lent at 15%?": {
        "method": "Alligate individual rates against overall average rate to split principal",
        "catch": "Rs 7,200 reports the sum lent at 10% instead of the sum lent at 15%.",
        "wrong_options": {
            "Rs 6,000": "splitting Rs 12,000 equally despite the 12% average rate",
            "Rs 7,200": "reporting the Rs 7,200 share at 10% instead of at 15%",
        },
    },
    "Rs 2,400 is divided among A, B and C so that A gets one-third of what B and C get together, and B gets one-fourth of what A and C get together. How much does C get?": {
        "method": "Turn 'a/b of the others' into a / (a + b) of total, then subtract A and B from total",
        "catch": "Rs 1,000 takes 1/3 and 1/4 of Rs 2,400 directly instead of 1/4 and 1/5.",
        "wrong_options": {
            "Rs 1,000": "taking 1/3 and 1/4 of all Rs 2,400 instead of 1/4 and 1/5",
            "Rs 1,080": "reporting A + B's combined Rs 1,080 instead of subtracting for C",
        },
    },
    "Rs 2,400 is shared among P, Q and R in the ratio 3:4:5. What is the difference between R's share and P's share?": {
        "method": "Share difference = total x (part difference / sum of all parts)",
        "catch": "Rs 1,000 gives R's full share instead of subtracting P's share from it.",
        "wrong_options": {
            "Rs 1,000": "reporting R's full share instead of the difference R minus P",
            "Rs 200": "stopping at 1 ratio part instead of multiplying by 2 parts",
            "Rs 600": "reporting P's share instead of the difference R minus P",
        },
    },
    "Rs 2,500 is lent at 8% simple interest a year. In how many years will it earn Rs 800 in interest?": {
        "method": "Time = target interest / (principal x rate / 100)",
        "catch": "8 years computes the time using half the rate (4%) instead of 8%.",
        "wrong_options": {
            "2 years": "doubling one year's Rs 200 interest to Rs 400",
            "8 years": "using 4% annual interest instead of 8% when dividing Rs 800",
        },
    },
    "Rs 4,000 earns Rs 1,200 in simple interest over 5 years. What is the annual rate?": {
        "method": "Rate % = (total interest / years) / principal x 100",
        "catch": "30% divides all 5 years of interest by the principal without dividing by 5 years first.",
        "wrong_options": {
            "30%": "dividing the 5-year interest by the principal without dividing by 5 years",
            "5%": "dividing the total interest by 6 years instead of 5 years",
        },
    },
    "Rs 4,000 grows to Rs 5,000 in 5 years at simple interest. What is the annual rate?": {
        "method": "Rate % = ((final amount - principal) / years) / principal x 100",
        "catch": "25% finds the 5-year total interest as a percentage of the principal without dividing by 5 years.",
        "wrong_options": {
            "20%": "dividing the 5-year interest by the Rs 5,000 final amount without dividing by 5 years",
            "25%": "dividing the 5-year interest by the principal without dividing by 5 years",
            "4%": "dividing 1 year's interest by the Rs 5,000 final amount instead of Rs 4,000",
        },
    },
    "Rs 5,000 is invested at 6% simple interest a year. What does it amount to after 3 years?": {
        "method": "Amount = principal + (principal x rate x time / 100)",
        "catch": "Rs 900 reports the 3-year interest alone without adding it back to the Rs 5,000 principal.",
        "wrong_options": {
            "Rs 5,300": "adding only 1 year of interest to the principal instead of 3 years",
            "Rs 5,600": "adding only 2 years of interest to the principal instead of 3 years",
            "Rs 900": "reporting the 3-year interest alone without adding the principal",
        },
    },
    "Running at 18 km/h, how many metres does an athlete cover in 40 seconds?": {
        "method": "Distance in metres = speed converted to m/s x seconds",
        "catch": "720 m multiplies 18 km/h directly by 40 seconds without converting km/h to m/s.",
        "wrong_options": {
            "720 m": "multiplying 18 km/h directly by 40 seconds without converting to m/s",
        },
    },
    "Six years ago, Neetu was 23 and her husband was 27. What is the sum of their ages today?": {
        "method": "Present sum = past age 1 + past age 2 + (2 x years elapsed)",
        "catch": "56 years adds the 6 elapsed years only once instead of once for each person.",
        "wrong_options": {
            "50 years": "adding their past ages without adding 6 years per person",
            "56 years": "adding 6 years only once instead of twice",
        },
    },
    "Squash is mixed from syrup and water in the ratio 1:6. How many litres of syrup are needed to make 28 litres of drink?": {
        "method": "Component = total volume x (component parts / sum of parts)",
        "catch": "24 litres finds the water volume (6 parts) instead of the syrup volume (1 part).",
        "wrong_options": {
            "14 litres": "halving the 28-litre drink instead of dividing by 7 parts",
            "24 litres": "reporting the 6 parts of water instead of 1 part of syrup",
            "7 litres": "reporting the sum of ratio parts instead of dividing 28 by 7",
        },
    },
    "Sugar at Rs 30 and Rs 45 a kg is mixed and sold at Rs 44 a kg for a 10% profit. In what ratio were the cheaper and dearer sugars mixed?": {
        "method": "Find blend cost = selling price / (1 + profit fraction), then apply alligation",
        "catch": "1:14 puts the Rs 44 selling price directly into alligation instead of removing the 10% profit first.",
        "wrong_options": {
            "1:14": "using the Rs 44 selling price directly in alligation instead of Rs 40 cost",
            "2:1": "reversing the alligation ratio to dearer:cheaper instead of cheaper:dearer",
        },
    },
    "Suresh and Ramesh are partners in a shop. Suresh invests for 12 months and earns Rs 9,000, while Ramesh invests Rs 40,000 for 9 months and earns Rs 4,500. How much did Suresh invest?": {
        "method": "Suresh capital = (Suresh profit / Ramesh profit) x (Ramesh capital x months) / Suresh months",
        "catch": "Rs 80,000 doubles Ramesh's Rs 40,000 capital while forgetting Suresh stayed 12 months instead of 9.",
        "wrong_options": {
            "Rs 30,000": "adjusting for 12 vs 9 months while forgetting the 2:1 profit factor",
            "Rs 80,000": "doubling Ramesh's capital without adjusting for 12 vs 9 months",
        },
    },
    "Taking 2 steps a second up a moving escalator, a man reaches the top in 10 seconds; taking 3 steps a second, he takes 8 seconds. How many steps are visible on the escalator?": {
        "method": "Equate (walker steps + time x esc speed) across both walks to find esc speed and total steps",
        "catch": "20 counts only the steps walked in the first trip while omitting the steps moved by the stairs.",
        "wrong_options": {
            "20": "counting only the 20 walked steps on the first trip without escalator motion",
            "24": "counting only the 24 walked steps on the second trip without escalator motion",
        },
    },
    "Tara deposits Rs 4,500 at 8% simple interest a year for 2 years, then buys a desk costing Rs 3,000 from the maturity amount. How much money does she have left?": {
        "method": "Balance = principal + (principal x rate x time / 100) - purchase cost",
        "catch": "Rs 1,860 adds only 1 year of interest instead of 2 years before subtracting the Rs 3,000 desk.",
        "wrong_options": {
            "Rs 1,500": "subtracting Rs 3,000 from the principal while omitting interest completely",
            "Rs 1,860": "adding only 1 year of interest instead of 2 years before subtracting Rs 3,000",
            "Rs 2,580": "counting 3 years of interest instead of 2 years before subtracting Rs 3,000",
        },
    },
    "Tariq puts Rs 14,000 into a bookstore for 10 months, whereas Uma puts Rs 35,000 in for 6 months. When Rs 8,400 in earnings is divided, how much does Tariq receive?": {
        "method": "Share = profit x (capital x months) / sum of (capital x months)",
        "catch": "Rs 2,400 divides earnings by capitals 14:35 (2:5) while ignoring months.",
        "wrong_options": {
            "Rs 2,400": "sharing earnings by capital 2:5 alone while ignoring months",
            "Rs 4,200": "splitting Rs 8,400 equally instead of weighting by capital-months",
            "Rs 5,250": "sharing earnings by months 10:6 alone while ignoring capitals",
        },
    },
    "Tea at Rs 120 and Rs 180 a kg is blended and sold at Rs 168 a kg for a 20% profit. In what ratio were the cheaper and dearer teas blended?": {
        "method": "Find blend cost = selling price / (1 + profit fraction), then apply alligation",
        "catch": "1:4 applies alligation directly to the Rs 168 selling price without dividing out the 20% profit.",
        "wrong_options": {
            "1:2": "reversing the alligation ratio from cheaper:dearer to dearer:cheaper",
            "1:4": "using the Rs 168 selling price directly in alligation instead of Rs 140 cost",
        },
    },
    "The ages of P and Q are in the ratio 3:4 and add up to 42 years. How old will Q be in 6 years?": {
        "method": "Future age = sum x (target parts / total parts) + years ahead",
        "catch": "24 years reports Q's present age without adding 6 years.",
        "wrong_options": {
            "18 years": "reporting P's present age instead of Q's future age",
            "24 years": "reporting Q's present age without adding 6 years",
            "36 years": "adding 6 years twice onto Q's present age",
        },
    },
    "The ages of a father and his son are in the ratio 7:2. The father is 35. How old will the son be in 5 years?": {
        "method": "Son's future age = (father's age / father parts) x son parts + years ahead",
        "catch": "10 reports the son's present age without adding the 5 years.",
        "wrong_options": {
            "10": "reporting the son's present age without adding 5 years",
            "20": "adding the 5 years twice onto the son's present age",
        },
    },
    "The average age of 30 students is 14. When the teacher's age is included, the average becomes 15. How old is the teacher?": {
        "method": "New member age = (new count x new average) - (old count x old average)",
        "catch": "30 multiplies the new average by 30 students instead of all 31 people including the teacher.",
        "wrong_options": {
            "15": "reporting the new average directly instead of calculating the teacher's age",
            "29": "adding the old and new averages together directly",
            "30": "multiplying the new average by 30 people instead of 31 people",
        },
    },
    "The average age of 5 friends is 22 years. Two newcomers join, raising the average to 24 years. What is the average age of the two newcomers?": {
        "method": "Newcomer average = (new total sum - old total sum) / newcomer count",
        "catch": "58 years gives the combined age of both newcomers instead of dividing by 2.",
        "wrong_options": {
            "24 years": "reporting the new overall group average instead of the newcomers' average",
            "58 years": "reporting the combined age of both newcomers without dividing by 2",
        },
    },
    "The average of 10 numbers was computed as 25, but one value that was actually 48 had been misread as 28. What is the correct average?": {
        "method": "Correct average = old average + (true value - misread value) / count",
        "catch": "45 adds the full 20-unit difference onto 25 without dividing by 10 numbers.",
        "wrong_options": {
            "23": "subtracting the 2-unit average correction instead of adding it",
            "45": "adding the full 20-unit error without dividing by 10 numbers",
        },
    },
    "The average of 11 results is 50. The first 6 average 49 and the last 6 average 52. What is the sixth result?": {
        "method": "Overlapping value = first-group sum + last-group sum - full-list sum",
        "catch": "52 merely repeats the last 6 average instead of computing the overlapping total.",
        "wrong_options": {
            "51": "adding 49 + 52 - 50 directly without multiplying by group counts",
            "52": "echoing the last group's average instead of computing group totals",
        },
    },
    "The average of 4 numbers is 18. Two new numbers, 21 and 27, are added to the group. What is the new average?": {
        "method": "New average = (old count x old average + sum of new numbers) / new count",
        "catch": "22 takes the simple average of 18, 21 and 27 instead of weighting 18 by 4 numbers.",
        "wrong_options": {
            "22": "averaging 18, 21 and 27 equally without weighting 18 by 4 numbers",
            "24": "reporting only the average of the two added numbers",
            "30": "dividing the new 120 sum by the old count 4 instead of 6",
        },
    },
    "The average of 5 numbers is 24. One number is removed and the average of the other four is 22. What number was removed?": {
        "method": "Removed value = (old count x old average) - (new count x new average)",
        "catch": "46 adds the two averages instead of taking the difference of the two totals.",
        "wrong_options": {
            "2": "reporting only the difference between the two averages",
            "22": "reporting the new average instead of the removed number",
            "46": "adding the old and new averages instead of subtracting totals",
        },
    },
    "The average of 6 numbers is 15. Each number is multiplied by 3 and then 2 is added to it. What is the new average?": {
        "method": "New average = (old average x multiplier) + added constant",
        "catch": "51 adds 2 before multiplying by 3 instead of multiplying by 3 first.",
        "wrong_options": {
            "17": "adding 2 while forgetting to multiply by 3",
            "45": "multiplying the average by 3 while forgetting to add 2",
            "51": "adding 2 before multiplying by 3 instead of after",
        },
    },
    "The average of 8 test scores is 75, and the first 3 scores average 70. What is the average of the remaining 5 scores?": {
        "method": "Remaining average = (total sum - known subset sum) / remaining count",
        "catch": "80 averages symmetrically around 75 without accounting for 3 scores versus 5 scores.",
        "wrong_options": {
            "80": "assuming equal subgroup sizes so both averages sit symmetrically around 75",
        },
    },
    "The average of A, B and C is 30. The average of A and B is 25. What is C?": {
        "method": "Third value = (three-item count x overall average) - (pair count x pair average)",
        "catch": "5 subtracts the two averages directly without multiplying by 3 and 2 first.",
        "wrong_options": {
            "35": "adding the 5-point gap to 30 once instead of twice for A and B",
            "5": "subtracting the two averages without multiplying by the item counts",
            "55": "adding the two averages instead of subtracting the weighted totals",
        },
    },
    "The average of three numbers is 24. Two of them are 18 and 20. What is the third number?": {
        "method": "Missing value = (count x overall average) - sum of known values",
        "catch": "38 adds the two known numbers 18 and 20 without subtracting from 72.",
        "wrong_options": {
            "19": "averaging the two given numbers 18 and 20",
            "24": "reporting the overall average instead of the third number",
            "38": "adding 18 and 20 without subtracting from the three-number total 72",
        },
    },
    "The average weight of 6 parcels is 15 kg. A 12 kg parcel is removed and a 24 kg parcel replaces it. What is the new average weight?": {
        "method": "New average = old average + (new item - removed item) / count",
        "catch": "27 kg adds the full 12 kg weight increase onto 15 kg without dividing by 6 parcels.",
        "wrong_options": {
            "13 kg": "subtracting the 2 kg average change instead of adding it",
            "27 kg": "adding the full 12 kg difference without dividing by 6 parcels",
        },
    },
    "The average weight of 9 people is 60 kg. A person weighing 80 kg joins them. What is the new average weight?": {
        "method": "New average = (old count x old average + new weight) / new count",
        "catch": "70 kg takes the unweighted midpoint of 60 kg and 80 kg without weighting 9 people against 1.",
        "wrong_options": {
            "70 kg": "averaging 60 kg and 80 kg equally instead of weighting by 9 people and 1 person",
        },
    },
    "The cost price of 21 chairs equals the selling price of 18 chairs. What is the profit percentage?": {
        "method": "Profit% = (cost count - sold count) / sold count x 100",
        "catch": "14.29% divides the 3-chair profit by 21 cost chairs instead of 18 sold chairs.",
        "wrong_options": {
            "14.29%": "dividing the 3-chair profit by 21 instead of 18 sold chairs",
        },
    },
    "The incomes of A and B are in the ratio 3:2 and their spending in the ratio 5:3. If each saves Rs 2,000, what is A's income?": {
        "method": "Solve equal savings equations from income and spending ratios, then scale A's parts",
        "catch": "Rs 8,000 gives B's income instead of A's, and Rs 10,000 gives A's spending.",
        "wrong_options": {
            "Rs 10,000": "reporting A's spending instead of A's income",
            "Rs 6,000": "reporting B's spending (or scaling 3 parts by Rs 2,000 savings)",
            "Rs 8,000": "reporting B's income instead of A's income",
        },
    },
    "The length and width of a rectangle are in the ratio 3:2. Its width is 14 cm. What is its perimeter?": {
        "method": "Perimeter = 2 x (width + width x length part / width part)",
        "catch": "35 cm adds length and width once instead of doubling for all four sides.",
        "wrong_options": {
            "35 cm": "adding length and width once without doubling for the full perimeter",
            "42 cm": "doubling only the 21 cm length while ignoring the two widths",
            "49 cm": "doubling the 14 cm width while counting the 21 cm length only once",
        },
    },
    "The price of sugar goes up from Rs 40 to Rs 50 a kg. By what percentage has the price gone up?": {
        "method": "Percentage increase = (new price - old price) / old price x 100",
        "catch": "20% divides the Rs 10 price rise by the new Rs 50 price instead of the original Rs 40 price.",
        "wrong_options": {
            "10%": "reporting the Rs 10 rupee increase directly as 10%",
            "20%": "dividing the Rs 10 increase by the new Rs 50 price instead of Rs 40",
            "80%": "expressing the old Rs 40 price as a percentage of the new Rs 50 price",
        },
    },
    "The ratio of A's age to B's is 3:5. Eight years ago it was 1:3. What is the difference between their ages?": {
        "method": "Scale both ratios to the same difference in parts; the drop in one person's parts equals the years passed",
        "catch": "12 reports A's present age (3 parts) instead of the 2-part difference.",
        "wrong_options": {
            "12": "reporting A's present age instead of the age difference",
            "16": "treating 1 ratio part as 8 years instead of dividing 8 years by 2",
            "4": "stopping at 1 ratio part instead of multiplying by the 2-part gap",
        },
    },
    "The simple interest on Rs 8,000 for 3 years is Rs 1,920. At the same rate, what is the interest for 5 years?": {
        "method": "New interest = (given interest / old years) x new years",
        "catch": "Rs 9,600 multiplies the 3-year interest directly by 5 without first dividing by 3.",
        "wrong_options": {
            "Rs 2,560": "multiplying 1 year's interest by 4 years instead of 5 years",
            "Rs 3,840": "multiplying 1 year's interest by 6 years instead of 5 years",
            "Rs 9,600": "multiplying the 3-year interest by 5 without dividing by 3 first",
        },
    },
    "The sum of the present ages of 3 cousins is 33 years. What will the sum of their ages be 4 years from now?": {
        "method": "Future sum = present sum + (number of people x years ahead)",
        "catch": "37 years adds 4 years only once instead of for all 3 cousins.",
        "wrong_options": {
            "21 years": "subtracting 12 years instead of adding 12 years",
            "37 years": "adding 4 years once instead of for all 3 cousins",
            "49 years": "adding 4 x 4 = 16 years instead of 3 x 4 = 12 years",
        },
    },
    "The sum of the present ages of a mother and daughter is 48 years, and their ages are in the ratio 5:3. How old is the daughter now?": {
        "method": "Daughter's age = age sum x (daughter parts / sum of parts)",
        "catch": "30 years gives the mother's age (5 parts) instead of the daughter's age (3 parts).",
        "wrong_options": {
            "24 years": "splitting the 48-year sum equally instead of in 5:3",
            "30 years": "reporting the mother's 5-part age instead of the daughter's 3-part age",
            "6 years": "stopping at 1 ratio part without multiplying by 3",
        },
    },
    "The sum of three consecutive even numbers is 84. What is the largest of the three?": {
        "method": "Largest consecutive even number = (sum / count) + (count - 1)",
        "catch": "29 adds 1 to the middle number 28 instead of stepping up by 2.",
        "wrong_options": {
            "26": "reporting the smallest even number instead of the largest",
            "28": "stopping at the middle number instead of stepping up by 2",
            "29": "adding 1 instead of 2 to the middle even number",
        },
    },
    "The three angles of a triangle are in the ratio 2:3:4. How many degrees is the largest angle?": {
        "method": "Largest angle = triangle angle sum x (largest part / sum of parts)",
        "catch": "60 degrees reports the middle angle instead of the largest 4-part angle.",
        "wrong_options": {
            "40 degrees": "reporting the smallest 2-part angle instead of the largest angle",
            "60 degrees": "reporting the middle 3-part angle instead of the largest 4-part angle",
        },
    },
    "The values of the 1-rupee, 2-rupee and 5-rupee coins in a box are in the ratio 1:2:5, and the box holds Rs 400. How many coins are there in all?": {
        "method": "Split total value in the given value ratio, then divide each rupee share by its coin face value",
        "catch": "The ratio is of the coins' values, not their numbers: split Rs 400 into 50, 100 and 250 first, then divide each by its coin's value.",
    },
    "There are 45 students in a club, with boys and girls in the ratio 4:5. If 5 boys join the club, what is the new ratio of boys to girls?": {
        "method": "Find counts from total and initial ratio, add newcomers, then simplify",
        "catch": "9:5 adds 5 directly to the 4 ratio term instead of converting to actual student counts first.",
        "wrong_options": {
            "4:5": "keeping the original ratio while omitting the 5 new boys",
            "5:4": "flipping the original 4:5 ratio",
            "9:5": "adding 5 directly to the ratio term 4 instead of adding to the 20-boy count",
        },
    },
    "Three candidates got valid votes in the ratio 2:3:5, and the winner beat the runner-up by 1,800 votes. 10% of the votes cast were invalid. How many votes were cast?": {
        "method": "Valid votes = margin / (winner ratio fraction - runner-up fraction); cast = valid / valid rate",
        "catch": "9,000 computes valid votes accurately but omits dividing by 0.9 for votes cast.",
        "wrong_options": {
            "9,000": "stopping at valid votes without adding back the 10% invalid votes",
        },
    },
    "Three partners A, B and C fund a startup for 4, 6 and 8 months respectively with Rs 12,000, Rs 16,000 and Rs 12,000. From a Rs 15,000 surplus, how much goes to A?": {
        "method": "Share = profit x (A capital x months) / sum of (capital x months)",
        "catch": "Rs 4,500 divides profit by capital ratio 3:4:3 alone without multiplying by months.",
        "wrong_options": {
            "Rs 4,500": "dividing profit by capital 3:4:3 alone while ignoring months",
            "Rs 5,000": "splitting Rs 15,000 equally among the 3 partners",
            "Rs 6,000": "reporting B's or C's 2-part share instead of A's 1-part share",
        },
    },
    "Three years ago, the average age of a couple was 27 years. Today they also have a 3-year-old child. What is the average age of all three today?": {
        "method": "Present group average = (couple sum then + 2 x years + child age) / 3",
        "catch": "19 years omits adding 3 years to each parent before dividing the three-person sum by 3.",
        "wrong_options": {
            "19 years": "forgetting to add 3 years to each parent before adding the child",
            "27 years": "reporting the couple's past average without adding elapsed years and dividing",
            "30 years": "adding the 3-year shift directly to 27 instead of updating all three people",
        },
    },
    "Two cars start at the same time from towns 300 km apart and drive towards each other at 40 km/h and 60 km/h. After how long do they meet?": {
        "method": "Meeting time = initial distance / (speed 1 + speed 2)",
        "catch": "15 hours subtracts the speeds (same-direction formula) instead of adding them for opposite directions.",
        "wrong_options": {
            "15 hours": "subtracting the two speeds instead of adding them for opposite directions",
            "5 hours": "dividing the 300 km gap by the faster 60 km/h car alone",
            "6 hours": "dividing the 300 km gap by the 50 km/h average speed instead of 100 km/h",
        },
    },
    "Two charities split a donation in the ratio 3:5. The smaller share is Rs 1,500. What is the whole donation?": {
        "method": "Total = (smaller share / smaller part) x sum of all parts",
        "catch": "Rs 2,500 calculates only the larger 5-part share instead of all 8 parts combined.",
        "wrong_options": {
            "Rs 2,500": "reporting only the larger 5-part share instead of the whole donation",
            "Rs 3,000": "doubling the smaller Rs 1,500 share as if both parts were equal",
            "Rs 500": "stopping at the value of 1 part without multiplying by 8 parts",
        },
    },
    "Two equal glasses are respectively 1/3 and 1/4 full of milk, then filled up with water and poured into one jug. What is the ratio of milk to water in the jug?": {
        "method": "Sum milk fractions across 2 full glasses, subtract from 2 for water, then express as ratio",
        "catch": "7:12 treats the 7/12 milk sum as a 7:12 ratio instead of subtracting 7/12 from 2 glasses.",
        "wrong_options": {
            "7:12": "writing the 7/12 single-glass milk sum directly as ratio 7:12",
        },
    },
    "Two joggers start from one spot and run in opposite directions at 6 km/h and 8 km/h. In how many minutes will they be 7 km apart?": {
        "method": "Separation minutes = (target gap / (speed 1 + speed 2)) x 60",
        "catch": "210 minutes subtracts the two speeds (2 km/h) instead of adding them for opposite directions.",
        "wrong_options": {
            "210 minutes": "subtracting the two speeds instead of adding them for opposite directions",
        },
    },
    "Two numbers are in the ratio 3:5. When 9 is subtracted from each, the ratio becomes 12:23. What is the smaller number?": {
        "method": "Scale both ratios to the same gap; each term's drop in parts equals the amount subtracted",
        "catch": "24 reports the smaller number after subtracting 9 instead of the original number.",
        "wrong_options": {
            "24": "reporting the smaller number after subtracting 9 instead of before",
            "27": "multiplying the smaller ratio part directly by 9",
            "55": "reporting the larger number instead of the smaller number",
        },
    },
    "Two runners start together from the same point and run in the same direction round a circular track with speeds in the ratio 7:3. At how many distinct points on the track do they meet?": {
        "method": "Distinct meeting points (same direction) = difference of coprime speed parts",
        "catch": "10 adds 7 + 3, which applies to opposite directions rather than the same direction.",
        "wrong_options": {
            "10": "adding 7 + 3 for opposite directions instead of subtracting 7 - 3",
            "3": "reporting the slower runner's 3-lap count instead of the 7 - 3 difference",
            "7": "reporting the faster runner's 7-lap count instead of the 7 - 3 difference",
        },
    },
    "Two-thirds of a number exceeds half of the same number by 14. What is the number?": {
        "method": "Number = difference / (larger fraction - smaller fraction)",
        "catch": "42 multiplies 14 by 3 instead of finding 2/3 - 1/2 = 1/6 and multiplying by 6.",
        "wrong_options": {
            "28": "multiplying 14 by 2 instead of dividing by 1/6",
            "42": "multiplying 14 by 3 instead of dividing by 1/6",
        },
    },
    "Vessel P holds milk and water in the ratio 3:1, and vessel Q in the ratio 5:3. In what ratio must P and Q be mixed to get milk and water in the ratio 2:1?": {
        "method": "Convert ratios to milk fractions first, then apply alligation against the target fraction",
        "catch": "2:1 swaps the two alligation differences to give Q:P instead of P:Q.",
        "wrong_options": {
            "1:1": "assuming equal 1:1 parts because adding raw parts gives (3 + 5) : (1 + 3) = 2:1",
            "2:1": "reversing the alligation differences from P:Q to Q:P",
        },
    },
    "Vikram spends 1/4 of his money on a book and 2/5 on a bag, leaving Rs 140 unspent. How much money did he have at first?": {
        "method": "Initial amount = remaining money / (1 - (fraction 1 + fraction 2))",
        "catch": "Rs 210 adds fractions as (1 + 2)/(4 + 5) = 1/3 spent instead of over denominator 20.",
        "wrong_options": {
            "Rs 210": "adding numerators and denominators directly as 3/9 spent",
            "Rs 260": "reporting the Rs 260 spent instead of the starting total",
        },
    },
    "Walking at 4 km/h a man reaches his office 10 minutes late, and at 5 km/h 5 minutes early. How far is his office?": {
        "method": "Distance = arrival time gap / (1 / slow speed - 1 / fast speed)",
        "catch": "10 km takes the arrival gap as 30 minutes, but 10 minutes late and 5 minutes early is a gap of 15 minutes.",
        "wrong_options": {
            "10 km": "taking the arrival gap as 30 minutes instead of 10 + 5 = 15 minutes",
        },
    },
    "Walking at 4 km/h, a man reaches the station in 45 minutes. How long would he take at 6 km/h?": {
        "method": "New time = (old speed x old time) / new speed",
        "catch": "18 minutes converts 45 minutes into 0.45 of an hour instead of 45/60.",
        "wrong_options": {
            "18 minutes": "treating 45 minutes as 0.45 of an hour instead of 0.75",
            "90 minutes": "dividing the 3 km distance by the 2 km/h gain in speed instead of 6 km/h",
        },
    },
    "Walking up a moving escalator takes 20 seconds, and standing still on it takes 30 seconds. How long would walking up take if it were switched off?": {
        "method": "Still-walk rate = moving-walk rate - standing rate; invert for time",
        "catch": "10 s subtracts the times 30 - 20 directly instead of subtracting 1/20 - 1/30.",
        "wrong_options": {
            "10 s": "subtracting times 30 - 20 directly instead of subtracting rates",
            "25 s": "averaging 20 s and 30 s directly instead of working with rates",
            "50 s": "adding times 30 + 20 directly instead of combining rates",
        },
    },
    "What is the simple interest on Rs 10,000 at 7% a year for 2 years and 6 months?": {
        "method": "Simple interest = principal x rate x total years / 100",
        "catch": "Rs 1,820 converts 2 years 6 months into 2.6 years instead of 2.5 years.",
        "wrong_options": {
            "Rs 1,400": "dropping the 6 months and calculating interest for 2 years only",
            "Rs 1,820": "converting 2 years 6 months to 2.6 years instead of 2.5 years",
            "Rs 2,100": "rounding 2 years 6 months up to 3 full years",
        },
    },
    "What percentage of 4 hours is 36 minutes?": {
        "method": "Percentage = part / (whole in matching units) x 100",
        "catch": "9% converts 1 hour as 100 minutes (400 total) instead of 60 minutes (240 total).",
        "wrong_options": {
            "36%": "reading 36 minutes directly as 36% without dividing by 240 minutes",
            "9%": "converting each hour as 100 minutes instead of 60 minutes",
        },
    },
    "What percentage of 5 kg is 350 g?": {
        "method": "Percentage = grams / (kilograms x 1000) x 100",
        "catch": "35% divides 350 g by 1,000 g (1 kg) instead of 5,000 g (5 kg).",
        "wrong_options": {
            "35%": "dividing 350 g by 1,000 g instead of 5,000 g",
            "70%": "converting 1 kg as 100 g instead of 1,000 g",
        },
    },
    "What percentage of Rs 8 is 120 paise?": {
        "method": "Percentage = paise / (rupees x 100) x 100",
        "catch": "12% divides 120 paise by 1,000 paise (Rs 10) instead of 800 paise (Rs 8).",
        "wrong_options": {
            "12%": "dividing 120 paise by 1,000 paise instead of 800 paise",
        },
    },
    "When a 74 kg player joins an 11-member squad, the average weight rises by 2 kg. What was the original average weight?": {
        "method": "Original average = new value - (new team count x average rise)",
        "catch": "52 kg multiplies the 2 kg rise by the 11 old members instead of all 12, giving the new average.",
        "wrong_options": {
            "48 kg": "treating the original average as the new average and subtracting 2 kg a second time",
            "52 kg": "multiplying the 2 kg rise by 11 instead of 12 (the new average)",
            "72 kg": "subtracting 2 kg once from 74 kg instead of 12 times",
        },
    },
    "X, Y and Z invest Rs 10,000, Rs 15,000 and Rs 25,000 for a year, earning Rs 10,000 in profit. What is the difference between Z's share and X's share?": {
        "method": "Difference = profit x (capital difference / sum of capitals)",
        "catch": "Rs 5,000 gives Z's entire share instead of subtracting X's Rs 2,000 share.",
        "wrong_options": {
            "Rs 1,000": "stopping at 1 ratio part instead of multiplying by 3 parts",
            "Rs 2,000": "reporting X's share instead of Z minus X",
            "Rs 5,000": "reporting Z's full share instead of Z minus X",
        },
    },
}


def attach_notes(questions):
    """Add each question's notes to it, in place."""
    for question in questions:
        question.update(NOTES.get(question["text"], {}))
