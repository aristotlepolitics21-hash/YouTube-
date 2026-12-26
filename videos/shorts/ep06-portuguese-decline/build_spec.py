"""Episode 6 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

lonely = {"type": "scene", "set": "land", "light": "grey", "ground": "earth", "build": [["wall", 0, 24, 54, 6, "laterite", 0, 1], ["flag", "portugal", 2.4, 13, 6.5, 1.1], ["cannon", [-3.6, 9, 20], [3.8, 8, -35]], ["palms", 8, -40, 40, 34, 60]],
          "actors": [act("marine", -1.9, 7.4, 20, [0, "idle", 0.3], [0.5, "look_out", 0.3], hold="spear"), act("sailor", 0.9, 8.4, 200, [0, "kneel", 0.3])], "crowds": [], "smoke": [[-6, 22, 1, 6, 8, 3, 3, 3]],
          "camera": cam([0, [-0.6, -2.0, 1.5], [0.4, 16, 3.6]], [1, [0.3, -0.4, 1.6], [0.6, 16, 3.8]], lens=26)}
forced = {"type": "scene", "set": "land", "ground": "paving", "light": "cloud", "build": [["church", 2, 27, 1.1, 0], ["town", -26, 30, 26, 3], ["town", 28, 34, 22, 3]],
          "actors": [act("jesuit", 0, 7.0, 180, [0, "point", 0.6], [0.5, "talk", 0.8], hold="charter"), act("jesuit2", -1.3, 7.6, 180, [0, "read", 0.4], hold="charter")],
          "crowds": [{"who": ["malabar", "malabar2", "malabar3"], "do": "kneel", "rate": 0.3, "n": 12, "box": [-3.4, 3.4, 1.6, 5.2], "turn": 0}, {"who": "marine", "do": "march_spear", "hold": "spear", "still": 1, "spots": [[-3.8, 4.4, -80], [3.8, 4.4, 80], [-3.9, 2.4, -80], [3.9, 2.4, 80], [1.6, 7.6, 180]]}],
          "camera": cam([0, [2.0, -3.4, 2.7], [0, 9, 3.0]], [1, [1.0, -1.8, 2.4], [0, 10, 3.2]], lens=27)}
rob = {"type": "scene", "set": "sea", "light": "late", "wave": 0.7, "ships": [ship("carrack", -16, 38, 60, "portugal", cross=1, guns=[0.1, 0.45], knots=1.5)], "dhows": [{"at": [6, 24], "turn": 96, "knots": 1.0, "fire": 0.45, "crew": [["arab", "cheer", None, 0, 1.0]]}, {"at": [24, 46], "turn": 80, "knots": 1.2}],
       "boats": [{"at": [0, 9], "turn": -25, "v": 1.2, "row": "sailor2", "crew": [["pt_green", "point", "sword"], ["marine2", "cheer", "spear"]]}], "camera": cam([0, [4.2, -2, 2.6], [1, 22, 4.6]], [1, [3.4, 0, 2.4], [1.4, 22, 4.4]], lens=25, shake=0.09)}
last = raising("portugal", ["marine", "marine2"], ("portugal", "laterite"), None, light="dusk", hoist=(0.0, 0.01), cheer=False, view=1)

SHOTS = [
    ("Portugal was the first to arrive. So why did its Indian empire fall apart?", 0.5, lonely, [T("WHY DID THEY", 0.86, 0.36), T("FALL?", 0.70, 0.6, pop=0.35)]),
    ("One. Strong powers rose in India. The Mughals in the north, and the Marathas right next door.", 0.4, march(["maratha", "maratha2"], "spear", do="march_spear", riders=5, light="day", ground="soil", build=[["flag", "maratha", -3.4, 8, 6.5, 1.2], ["trees", [-14, 26, 1.4], [15, 30, 1.6]]]), [T("1  STRONG RIVALS", 0.86, 0.32)]),
    ("Two. They pushed people to change their religion, and made enemies of Hindus and Muslims alike.", 0.4, forced, [T("2  RELIGION", 0.86, 0.36)]),
    ("Three. Piracy and dishonest trade. Their captains robbed ships that had done them no harm.", 0.4, rob, [T("3  PIRACY", 0.86, 0.4)]),
    ("Four. Portugal found Brazil, and its ships and settlers turned west.", 0.5, sail("portugal", ("galleon", "carrack"), cross=1, light="late", view=0), [T("4  BRAZIL", 0.86, 0.4)]),
    ("Five. In fifteen eighty, Spain's king took Portugal's crown, and dragged it into Spain's wars.", 0.4, audience("king", "pt_black", "talk", "wide", style="wood", guard="marine2", lords=("euro", "euro2", "pt_blue", "pt_green"), more=("jesuit",)), [T("5  SPAIN 1580", 0.86, 0.36)]),
    ("Six. The secret of the sea route was out. The Dutch and the English came, with stronger ships.", 0.5, sail("dutch", ("great", "galleon"), light="cloud", view=2), [T("6  DUTCH + ENGLISH", 0.86, 0.32)]),
    ("The Dutch broke them port by port. In sixteen sixty-three, Cochin fell.", 0.6, fight((["nl_guard", "nl_blue"], "spear"), (["marine", "marine2"], "spear"), ("portugal", "white"), light="smoke", view=1), [T("COCHIN 1663", 0.86, 0.42)]),
    ("Then the Marathas came. In seventeen thirty-nine, they took Salsette and Bassein.", 0.7, fight((["maratha", "maratha2"], "sabre"), (["marine", "marine2"], "spear"), None, wall="stone", breach=True, light="late", burn=True), [T("BASSEIN 1739", 0.86, 0.4)]),
    ("Only Goa, Daman and Diu were left.", 0.6, last, [T("GOA · DAMAN · DIU", 0.86, 0.32)]),
    ("Yet they had changed India's coast. They brought cannon on ships, drilled foot soldiers, and new crops from the Americas.", 1.8, yard(("euro3", "euro"), ("malabar2", "malabar3"), light="day", ground="soil"), [T("BRAZIL · SPAIN 1580", 0.86, 0.23), T("COCHIN 1663", 0.73, 0.23, pop=0.3), T("BASSEIN 1739", 0.60, 0.23, pop=0.45)]),
]
if __name__ == "__main__":
    episode(6, "ep06-portuguese-decline", "Why the Portuguese Lost India", "Six reasons for the Portuguese decline: Indian powers, religious policy, piracy, Brazil, union with Spain, and Dutch and English rivals.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Portuguese India", "url": "https://en.wikipedia.org/wiki/Portuguese_India"}], ["Portuguese decline", "Bassein 1739", "Cochin 1663", "Marathas"])
