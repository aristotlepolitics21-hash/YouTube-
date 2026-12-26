"""Episode 9 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

sutanuti = shore([act("en_brown", -0.2, -7.0, 180, [0, "walk", 0.8, [-0.1, -10.0]], [0.62, "point", 0.5]), act("en_grey", 1.1, -6.4, 180, [0, "walk", 0.8, [1.2, -9.4]], [0.62, "idle", 0.4]), act("en_guard", -1.4, -6.2, 180, [0, "walk", 0.8, [-1.5, -9.2]], [0.62, "idle", 0.4], hold="spear")], light="grey", ships_=[ship("galleon", -8, 34, 80, "england"), ship("carrack", 17, 52, 80, "england")],
                 crowds=[{"who": "en_sailor", "do": "walk", "hold": "sack", "rate": 0.6, "spots": [[2.6, -5, 178], [-3.0, -5.2, 182]]}])
villages = {"type": "scene", "set": "land", "ground": "earth", "light": "day", "build": [["huts", [-7, 15, 10], [1, 20, -8], [8, 16, 20], [-15, 24, 0], [15, 25, 0]], ["palms", [-10, 21, 9], [5, 25, 10], [17, 20, 9], [-3, 29, 10], [11, 28, 9]]],
            "actors": [act("en_grey", 0.9, 4.0, 85, [0, "present", 0.4], [0.5, "talk", 0.6], hold="chest"), act("noble3", -0.7, 4.0, -85, [0, "talk", 0.7], [0.5, "present", 0.5]), act("clerk", -1.7, 4.6, -75, [0, "read", 0.4], hold="charter"), act("en_brown", 1.9, 4.8, 100, [0, "idle", 0.4])],
            "crowds": [{"who": ["malabar", "malabar3"], "do": "walk", "n": 6, "box": [-8, 8, 9, 14], "turn": 90, "spread": 20}], "camera": cam([0, [0.6, -2.6, 1.8], [0, 7, 1.9]], [1, [0.1, -1.0, 1.7], [0, 7, 1.8]], lens=27)}

SHOTS = [
    ("Sixteen thirty-nine. A local ruler gives Francis Day of the Company a strip of beach.", 0.5, shore([act("en_brown", 0.95, -8.2, 80, [0, "talk", 0.6], [0.5, "present", 0.5]), act("raja", -0.75, -8.2, -80, [0, "present", 0.5], [0.45, "talk", 0.6]), act("nayar", -1.8, -7.6, -90, [0, "idle", 0.3], hold="spear")], light="day", ships_=[ship("great", -8, 36, 80, "england"), ship("carrack", 18, 52, 85, "england")]), [T("MADRAS 1639", 0.86, 0.42)]),
    ("There the English built Fort Saint George, their base in the south.", 0.4, raising("england", ["en_guard"], ("england", "white"), "en_blue", light="late"), [T("FORT ST GEORGE", 0.86, 0.34)]),
    ("Bombay was a wedding gift, from Portugal to King Charles the Second.", 0.4, rowing([("en_red", "look_out", None), ("pt_black", "idle", None)], "great", "england", light="late", row="en_sailor"), [T("BOMBAY 1661", 0.86, 0.42)]),
    ("In sixteen sixty-eight, he rented it to the Company, for just ten pounds a year.", 0.5, council([("en_red", "talk", None, "present"), ("en_grey", "read", "charter")], [("en_brown", "present", "chest"), ("en_blue", "idle", None)], view="close"), [T("10 POUNDS A YEAR", 0.86, 0.32)]),
    ("Bengal was the richest prize. In sixteen fifty-one, Prince Shah Shuja let them trade there for three thousand rupees a year.", 0.4, audience("nawab", "en_grey", "please", "side", hold="chest", style="white"), [T("BENGAL 1651", 0.86, 0.42)]),
    ("They wanted more. In sixteen eighty-six they fought the Mughals, and lost badly.", 0.6, lines("en_guard", ["sowar", "sowar2", "noble2"], volleys=(0.08, 0.4), light="smoke", cavalry=6, far_hold="sabre", ground="grass"), [T("WAR 1686", 0.86, 0.45)]),
    ("They had to beg the emperor Aurangzeb for pardon.", 0.5, audience("emperor_w", "en_brown", "angry", "low", more=("en_grey",)), [T("AURANGZEB", 0.86, 0.42)]),
    ("In August sixteen ninety, Job Charnock stepped ashore at a muddy village called Sutanuti.", 0.5, sutanuti, [T("JOB CHARNOCK 1690", 0.86, 0.32)]),
    ("Eight years on, the Company bought the rights to three villages. Together, they became Calcutta.", 0.5, villages, [T("SUTANUTI", 0.88, 0.28), T("GOBINDAPUR", 0.78, 0.28, pop=0.3), T("KALIKATA", 0.68, 0.28, pop=0.45)]),
    ("By seventeen hundred, Fort William stood on the Hooghly.", 0.4, raising("company", ["en_guard"], ("company", "brick"), "en_red", light="day", view=1, ground="grass"), [T("FORT WILLIAM", 0.86, 0.38)]),
    ("Then came the jackpot. In seventeen seventeen, the emperor Farrukhsiyar signed three farmans.", 0.5, audience("emperor", "en_red", "grant", "wide", hold="charter", more=("en_grey", "en_brown")), [T("FARMAN OF 1717", 0.86, 0.36)]),
    ("Free trade in Bengal for three thousand rupees a year, with passes called dastaks. It was the Company's Magna Carta.", 1.8, yard(("en_grey", "en_red"), ("clerk", "noble3"), flag="company", light="late", ground="paving"), [T("MADRAS 1639", 0.86, 0.23), T("CALCUTTA 1690", 0.73, 0.23, pop=0.3), T("FARMAN 1717", 0.60, 0.23, pop=0.45)]),
]
if __name__ == "__main__":
    episode(9, "ep09-madras-bombay-calcutta", "Three Villages That Became Calcutta", "Madras 1639, Bombay for ten pounds a year, Job Charnock at Sutanuti, Fort William, and Farrukhsiyar's farman of 1717.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Job Charnock", "url": "https://en.wikipedia.org/wiki/Job_Charnock"}, {"title": "East India Company and the foundation of Calcutta", "url": "https://www.gktoday.in/east-india-company-and-the-foundation-of-calcutta"}], ["Job Charnock", "Fort St George", "Fort William", "Farrukhsiyar farman", "Dastak"])
