"""Episode 5 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

agra = [["gate", 0, 34, 1.0, 0], ["trees", [-15, 22, 1.4], [16, 24, 1.6], [-24, 30, 1.8]]]
arrive = {"type": "scene", "set": "land", "ground": "paving", "light": "late", "build": agra,
          "actors": [act("jesuit", -0.5, 2.0, 0, [0, "walk", 0.95, [-0.6, 14]], hold="scroll"), act("jesuit2", 0.7, 1.4, 0, [0, "walk", 0.95, [0.6, 14]])],
          "crowds": [{"who": ["noble", "clerk", "noble2", "sowar"], "do": "idle", "n": 10, "box": [-5.5, -2.2, 7, 20], "turn": -70, "spread": 40}, {"who": ["noble3", "clerk", "sowar2"], "do": "walk", "n": 6, "box": [2.6, 6, 9, 24], "turn": 180}],
          "camera": cam([0, [1.6, -2.2, 1.6], [0, 14, 3.4]], [1, [1.0, 1.6, 1.7], [0, 20, 3.6]], lens=26)}
debate = {"type": "scene", "set": "hall", "light": "late",
          "actors": [act("emperor", 0, 7.75, 180, [0, "sit"], [0.4, GRANT], [0.75, "sit"], seat="throne"), act("jesuit", -1.1, 4.6, -75, [0, "talk", 0.9], [0.5, "point", 0.5]), act("jesuit2", -1.9, 4.0, -60, [0, "read", 0.4], hold="charter"),
                     act("clerk", 1.1, 4.6, 75, [0, "idle", 0.4], [0.45, "talk", 1.0]), act("noble2", 1.9, 3.9, 60, [0, "talk", 0.6])],
          "crowds": [{"who": ["noble", "noble3", "clerk"], "do": "idle", "rate": 0.35, "spots": [[-2.9, 5.2, -65], [2.9, 5.3, 65], [-3.1, 2.4, -60], [3.2, 2.2, 60]]}],
          "camera": cam([0, [-0.9, -0.6, 1.75], [0.05, 6, 1.6]], [1, [0.8, 0.2, 1.7], [0, 6, 1.55]], lens=27)}
seize = {"type": "scene", "set": "sea", "light": "cloud", "wave": 0.8, "ships": [ship("galleon", -14, 32, 60, "portugal", cross=1, guns=[0.15, 0.5], knots=1.6, gz=3.2), ship("great", 17, 50, 100, "mughal", knots=0.8), ship("carrack", 34, 74, 80, "portugal", cross=1, knots=1)],
         "boats": [{"at": [2, 11], "turn": -30, "v": 1.3, "row": "sailor", "crew": [["pt_red", "point", "sword"], ["marine", "cheer", "spear"]]}], "camera": cam([0, [3.4, -3, 2.6], [0, 26, 5]], [1, [2.2, -1, 2.4], [1.5, 26, 5]], lens=25, shake=0.09)}
raid = {"type": "scene", "set": "land", "ground": "earth", "light": "smoke", "build": [["huts", [-6, 15, 10], [0.5, 19, -8], [7, 15.5, 20], [-13, 22, 0], [13, 23, 0]], ["palms", [-9, 21, 9], [5, 25, 10], [16, 20, 9], [-3, 28, 10]]],
        "fire": [[-6, 15, 2.6, 2.3, -1], [7, 15.5, 2.6, 2.2, 0.15], [0.5, 19, 2.8, 2.0, 0.5]],
        "crowds": [{"who": ["malabar", "malabar3", "malabar2"], "do": "run", "n": 13, "box": [-5, 5, 5, 14], "turn": 180, "spread": 22, "rate": 0.95, "gap": 1.1}, {"who": "marine", "do": "charge", "hold": "sword", "spots": [[-3, 17, 178], [2.6, 17.5, 184], [0.2, 16.4, 180], [4.8, 18.6, 186]], "rate": 0.8}],
        "camera": cam([0, [1.6, -3.4, 1.9], [0, 14, 2.6]], [1, [2.0, -4.2, 2.0], [0, 14, 2.6]], lens=26, shake=0.08)}

SHOTS = [
    ("Fifteen seventy-nine. The Mughal emperor Akbar writes to Goa. Send me two learned priests.", 0.5, audience("emperor", "clerk", "talk", "king", hold="scroll", king_play=[[0, "sit"], [0.3, {**GRANT, "look": 8}], [0.7, "sit"]]), [T("AKBAR", 0.86, 0.6), T("1579", 0.72, 0.4, WHITE, 0.35)]),
    ("In fifteen eighty, the Jesuits Aquaviva and Monserrate walked into his capital, Fatehpur Sikri.", 0.5, arrive, [T("FATEHPUR SIKRI 1580", 0.86, 0.3)]),
    ("Akbar loved to hear them argue with his Muslim scholars. But he never became a Christian.", 0.5, debate),
    ("Under Jahangir, a rival appeared. In sixteen oh eight, the English ship Hector reached Surat.", 0.5, rowing([("en_blue", "look_out", None), ("en_brown", "idle", None)], "great", "england", row="en_sailor", light="late"), [T("HECTOR", 0.86, 0.5), T("SURAT 1608", 0.73, 0.32, WHITE, 0.35)]),
    ("Its captain, William Hawkins, went to court, and spoke to Jahangir in Turki.", 0.4, audience("emperor_w", "en_blue", "arrive", "wide", more=("en_brown",)), [T("WILLIAM HAWKINS", 0.86, 0.32)]),
    ("The emperor made him a mansabdar of four hundred. The Portuguese schemed against him, and he left in sixteen eleven.", 0.4, audience("emperor_w", "en_blue", "please", "low", more=("pt_black",)), [T("MANSAB OF 400", 0.86, 0.34)]),
    ("Then the guns spoke. In sixteen twelve, Captain Best beat a Portuguese fleet near Surat.", 0.6, seafight("england", "portugal", bcross=1, light="cloud", view=2), [T("SWALLY 1612", 0.86, 0.42)]),
    ("The Portuguese made things worse. They seized Mughal ships, and Jahangir turned on them.", 0.4, seize, [T("1613", 0.86, 0.6)]),
    ("In Bengal, their men at Hooghly raided villages, and sold the people as slaves.", 0.5, raid, [T("HOOGHLY", 0.86, 0.45)]),
    ("So in sixteen thirty-two, Shah Jahan sent his governor, Qasim Khan, to throw them out.", 0.5, march(["sowar", "sowar2"], "spear", do="march_spear", riders=4, light="cloud", officer="noble2", build=[["flag", "mughal", -3.4, 9, 6.5, 1.2], ["palms", 10, -30, 30, 26, 60]]), [T("QASIM KHAN 1632", 0.86, 0.34)]),
    ("The siege lasted three months. Then Hooghly fell, and prisoners were marched to Agra.", 0.7, fight((["sowar", "sowar2", "noble2"], "sabre"), (["marine", "marine2"], "spear"), ("portugal", "brick"), light="smoke")),
    ("Akbar's honoured guests had become his grandson's enemies.", 1.8, {**arrive, "light": "dusk", "actors": [act("sowar", -0.4, 3.0, 0, [0, "walk", 0.8, [-0.4, 12]], hold="spear")], "crowds": []}, [T("JESUITS 1580", 0.86, 0.23), T("HAWKINS 1608", 0.73, 0.23, pop=0.3), T("HOOGHLY 1632", 0.60, 0.23, pop=0.45)]),
]
if __name__ == "__main__":
    episode(5, "ep05-portuguese-mughals", "Akbar's Guests, Shah Jahan's Enemies", "Jesuits at Akbar's court, Hawkins before Jahangir, the battle of Swally in 1612 and the fall of Portuguese Hooghly in 1632.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Battle of Swally", "url": "https://en.wikipedia.org/wiki/Battle_of_Swally"}, {"title": "William Hawkins", "url": "https://en.wikipedia.org/wiki/William_Hawkins_(fl._c._1600)"}, {"title": "Siege of Hooghly", "url": "https://en.wikipedia.org/wiki/Siege_of_Hooghly"}],
            ["Akbar", "Jahangir", "William Hawkins", "Battle of Swally", "Siege of Hooghly"])
