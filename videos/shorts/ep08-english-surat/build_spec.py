"""Episode 8 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

camp = {"type": "scene", "set": "land", "ground": "earth", "light": "late", "build": [["tents", [-8, 20, 1.3, 0], [7, 24, 1.5, 10], [-16, 30, 1.4, 0], [15, 34, 1.4, 0], [0, 36, 1.7, 0]], ["trees", [22, 28, 1.6], [-26, 36, 1.7]], ["flag", "mughal", -3.2, 13, 7, 1.3]],
        "actors": [act("en_red", 1.5, 2.6, 0, [0, "walk", 0.9, [0.9, 10]]), act("en_brown", 2.5, 1.8, 0, [0, "walk", 0.9, [2.1, 9]], hold="chest")],
        "riders": [{"at": [-1.8, 12], "turn": 180, "v": 0.7, "mount": "elephant"}, {"at": [5.0, 18], "turn": 180, "v": 0.7, "mount": "elephant"}, {"at": [-5, 17], "turn": 180, "v": 1.2}],
        "crowds": [{"who": ["sowar", "clerk", "noble3"], "do": "walk", "n": 9, "box": [-7, 7, 13, 28], "turn": 180, "gap": 1.4}], "camera": cam([0, [2.8, -2.4, 1.7], [0, 14, 2.4]], [1, [2.4, -0.2, 1.7], [0, 15, 2.4]], lens=26)}

SHOTS = [
    ("The last day of sixteen hundred. Queen Elizabeth grants a charter to a group of London merchants.", 0.5, council([("en_red", "present", "charter"), ("en_grey", "talk", None), ("en_brown", "idle", None)], [("en_blue", "talk", None), ("en_brown", "idle", None)], arms="england"), [T("31 DECEMBER 1600", 0.86, 0.32)]),
    ("For fifteen years, no other Englishman may trade with the East. This is the East India Company.", 0.5, sail("england", ("great", "galleon"), light="day"), [T("EAST INDIA", 0.86, 0.45), T("COMPANY", 0.72, 0.45, pop=0.3)]),
    ("In sixteen oh nine, Captain Hawkins asked Jahangir for a factory at Surat. The Portuguese made sure he failed.", 0.4, audience("emperor_w", "en_blue", "refuse", "wide", more=("pt_black",)), [T("SURAT REFUSED", 0.86, 0.34)]),
    ("So the English tried the other coast. In sixteen eleven, they began to trade at Masulipatnam.", 0.4, yard(("en_grey", "en_brown"), ("clerk", "noble"), flag="england", light="day"), [T("MASULIPATNAM 1611", 0.86, 0.3)]),
    ("Then, in sixteen twelve, Thomas Best beat a Portuguese fleet, as Mughal officers watched from the shore.", 0.6, seafight("england", "portugal", bcross=1, light="late", view=0), [T("THOMAS BEST 1612", 0.86, 0.32)]),
    ("Jahangir was impressed. In sixteen thirteen, the English got their factory at Surat.", 0.5, raising("england", ["en_guard"], None, "en_blue", light="late", build=[["shed", 0, 14, 16, 6, 3.4, 0, 1], ["bales", -4.6, 10.4, 4, 2, 0]]), [T("SURAT 1613", 0.86, 0.45)]),
    ("Two years later came a royal ambassador, Sir Thomas Roe.", 0.4, march(["en_guard"], "spear", do="march_spear", cols=2, rows=5, officer="en_red", ground="paving", build=[["gate", 0, 38, 1.0, 0], ["trees", [-14, 26, 1.5], [15, 28, 1.6]]]), [T("THOMAS ROE 1615", 0.86, 0.34)]),
    ("For three years he followed the emperor's moving court, tent by tent, asking for a treaty.", 0.4, camp),
    ("He never got the treaty. But he won factories at Agra, Ahmedabad and Broach.", 0.5, audience("emperor_w", "en_red", "grant", "side", hold="charter", more=("en_brown",)), [T("AGRA · AHMEDABAD", 0.86, 0.32), T("BROACH", 0.74, 0.32, pop=0.35)]),
    ("In the south, the Sultan of Golconda gave them the Golden Farman in sixteen thirty-two.", 0.4, audience("sultan", "en_grey", "talk", "king", hold="scroll", style="white"), [T("GOLDEN FARMAN", 0.86, 0.36), T("GOLCONDA 1632", 0.74, 0.3, WHITE, 0.35)]),
    ("Pay five hundred pagodas a year, and trade freely in all his ports.", 0.4, yard(("en_brown", "en_red"), ("noble2", "clerk"), light="late", ground="paving", view=1)),
    ("They had come as traders. Soon they would want walls and guns.", 2.0, sail("england", ("great", "galleon"), light="dusk", view=2), [T("CHARTER 1600", 0.86, 0.23), T("SURAT 1613", 0.73, 0.23, pop=0.3), T("ROE 1615 TO 1619", 0.60, 0.23, pop=0.45)]),
]
if __name__ == "__main__":
    episode(8, "ep08-english-surat", "How the English Got Into Surat", "The East India Company charter of 1600, Hawkins, Best, the Surat factory of 1613, Sir Thomas Roe and the Golden Farman of 1632.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Battle of Swally", "url": "https://en.wikipedia.org/wiki/Battle_of_Swally"}, {"title": "Thomas Roe", "url": "https://en.wikipedia.org/wiki/Thomas_Roe"}, {"title": "English factories in early colonial India", "url": "https://www.gktoday.in/english-factories-in-early-colonial-india/"}], ["East India Company", "Thomas Roe", "Surat factory", "Golden Farman", "Jahangir"])
