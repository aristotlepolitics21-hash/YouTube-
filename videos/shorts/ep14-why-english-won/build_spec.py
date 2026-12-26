"""Episode 14 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

SHOTS = [
    ("Sixteen twenty. The Danes arrive too, and build a fort at Tranquebar, near Tanjore.", 0.5, raising("danish", ["marine2"], ("danish", "laterite"), "en_red", light="day"), [T("TRANQUEBAR", 0.86, 0.4), T("1620", 0.73, 0.5, WHITE, 0.3)]),
    ("Their main base was Serampore, near Calcutta. They were better known as missionaries than as traders.", 0.4, {"type": "scene", "set": "land", "ground": "grass", "light": "late", "build": [["church", 1, 24, 0.9, 0], ["trees", [-9, 17, 1.2], [11, 19, 1.3]], ["flag", "danish", -3.0, 9, 6.5, 1.1]],
        "actors": [act("jesuit2", 0.1, 5.8, 180, [0, "read", 0.4], [0.5, "talk", 0.7], hold="charter")], "crowds": [{"who": ["malabar", "malabar2", "malabar3", "clerk"], "do": "idle", "spots": [[-1.5, 4.9, -50], [-2.2, 3.9, -40], [-1.35, 3.3, -25], [1.75, 5.0, 55], [2.4, 4.1, 45], [-2.9, 5.3, -65], [3.0, 5.6, 65]]}], "camera": cam([0, [1.8, -2.6, 2.1], [0, 8, 2.4]], [1, [1.0, -1.2, 1.9], [0, 8, 2.4]], lens=27)}, [T("SERAMPORE", 0.86, 0.42)]),
    ("In eighteen forty-five, they sold everything to the British, and went home.", 0.5, council([("blue_officer", "present", "charter"), ("red_officer", "talk", None)], [("en_grey", "talk", None), ("en_brown", "present", "chest")], arms="danish", view="wide"), [T("SOLD 1845", 0.86, 0.45)]),
    ("Portuguese, Dutch, Danes, French. So why did the English beat them all?", 0.5, sail("company", ("great", "galleon"), light="late"), [T("WHY ENGLAND?", 0.86, 0.38)]),
    ("One. It was a private company, run by elected directors. Its rivals waited for orders from their kings.", 0.4, council([("en_grey", "talk", None, "point"), ("red_officer", "idle", None), ("en_brown", "read", "scroll")], [("en_red", "talk", None), ("en_grey", "idle", None)], arms="company", view="wide"), [T("1  PRIVATE COMPANY", 0.86, 0.32)]),
    ("Two. The Royal Navy was the biggest and most advanced of its time.", 0.4, seafight("england", "france", light="cloud", view=2), [T("2  THE NAVY", 0.86, 0.38)]),
    ("Three. The Industrial Revolution came to England first, and made its goods cheap.", 0.4, yard(("en_grey", "red_officer"), ("clerk", "noble2"), flag="company", light="day", ground="paving", build=[["bales", -5.4, 7.6, 4, 3, 0], ["bales", 2.6, 7.4, 4, 3, 0]]), [T("3  FACTORIES", 0.86, 0.36)]),
    ("Four. Its soldiers were drilled, disciplined, and paid on time.", 0.4, march(["redcoat", "sepoy_red"], "musket_up", officer="red_officer", light="day", ground="grass", rows=8), [T("4  DISCIPLINE", 0.86, 0.36)]),
    ("Five. While other countries had upheaval after upheaval, Britain's government stayed steady.", 0.4, council([("en_red", "idle", None), ("red_officer", "talk", None), ("blue_officer", "idle", None)], [("en_grey", "read", "charter")], style="white", arms="england", view="wide"), [T("5  STABLE RULE", 0.86, 0.36)]),
    ("Six. It cared more about trade than about spreading its religion.", 0.4, yard(("en_brown", "en_grey"), ("noble3", "clerk"), light="late", view=1), [T("6  TRADE FIRST", 0.86, 0.36)]),
    ("Seven. It could borrow. The Bank of England raised money for war, while France went broke.", 0.5, council([("en_grey", "present", "chest"), ("en_brown", "read", "charter")], [("red_officer", "talk", None), ("en_red", "present", None)], view="close"), [T("7  BORROWED MONEY", 0.86, 0.32)]),
    ("And it held three great ports. Calcutta, Bombay, and Madras. France had only Pondicherry.", 0.5, raising("company", ["redcoat", "sepoy_red"], ("company", "white"), "red_officer", light="late"), [T("CALCUTTA", 0.88, 0.28), T("BOMBAY", 0.78, 0.28, pop=0.3), T("MADRAS", 0.68, 0.28, pop=0.45)]),
    ("The traders had beaten every rival from Europe. Now, they turned to India itself.", 2.0, march(["redcoat"], "musket_up", officer="red_officer", light="dusk", ground="earth", view=1, build=[["gate", 0, 40, 1.0, 0], ["trees", [-14, 28, 1.5], [15, 30, 1.6]]]), [T("NEXT: INDIA", 0.86, 0.42)]),
]
if __name__ == "__main__":
    episode(14, "ep14-why-english-won", "7 Reasons the English Won India", "The Danes at Tranquebar and Serampore, and seven reasons the English beat every other European power in India.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Tranquebar: the Danish era", "url": "https://en.natmus.dk/historical-knowledge/historical-knowledge-the-world/asia/india/tranquebar/danish-era-1620-1845"}], ["Why the English succeeded", "Tranquebar", "Serampore", "East India Company", "Bank of England"])
