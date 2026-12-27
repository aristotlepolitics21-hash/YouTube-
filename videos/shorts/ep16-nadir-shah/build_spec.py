"""Episode 16: Nadir Shah's invasion of 1739. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-eve"))
from eve import *  # noqa: E402,F403

city = [["gate", 0, 34, 1.0, 0], ["town", -34, 36, 36, 4], ["town", 34, 36, 36, 4], ["trees", [-13, 24, 1.1]]]
sack = {"type": "scene", "set": "land", "ground": "soil", "light": "smoke", "build": [["town", 0, 26, 60, 7], ["goods", ["crate", 3.2, 7, 20], ["barrels", -3.6, 9, 0]]],
        "crowds": [{"who": ["persian", "persian2"], "do": "charge", "hold": "sabre", "n": 24, "box": [-8, 8, -2, 9], "to": [0, 24], "line": 20, "rate": 0.95, "gap": 1.1}, {"who": ["clerk", "noble3", "malabar2"], "do": "run", "n": 16, "box": [-9, 9, 12, 19], "turn": 0, "spread": 24, "rate": 1.0}],
        "fire": [[-9, 27, 6, 3.6, -1], [8, 28, 6.5, 4.0, -1], [0, 31, 7, 3.4, 0.3]], "smoke": [[0, 24, 1, 9, 18, 4, 5, 3]], "dust": [[0, 10, 0.2, 10, 10, 8, 0.8, 1.5]],
        "camera": cam([0, [2.6, -6.5, 2.4], [0, 18, 3.0]], [1, [1.0, -1.0, 2.0], [0, 19, 3.0]], lens=26, shake=0.09)}
loot = {"type": "scene", "set": "land", "ground": "earth", "light": "dusk", "build": city,
        "crowds": [{"who": ["malabar", "malabar2", "malabar3"], "do": "walk", "hold": "chest", "rate": 0.85, "grid": [2, 7, 1.5, -1.9, -1.4, 8]  , "turn": 180, "spread": 0}, {"who": ["persian", "persian2"], "do": "march_spear", "hold": "spear", "grid": [1, 7, 1, -1.9, 0.9, 8.6], "turn": 180, "spread": 0, "rate": 0.85}],
        "riders": [{"at": [4.6, 14 + 5 * i], "turn": 180, "v": 1.1, "mount": "elephant"} for i in range(3)], "dust": [[0, 14, 0.1, 12, 6, 10, 0.5, 1.0]],
        "camera": cam([0, [2.4, -0.6, 1.6], [-0.5, 10, 1.6]], [1, [2.7, -1.2, 1.7], [-0.5, 9, 1.6]], lens=28)}

SHOTS = [
    ("Seventeen thirty-nine. One battle, three hours, and the Mughal Empire is broken. This is Nadir Shah of Persia.", 0.5, march(["persian", "persian2"], "spear", officer="nadir", light="smoke", do="march_spear", riders=4), [T("NADIR SHAH", 0.88, 0.5), T("1739", 0.74, 0.5, WHITE, 0.4)]),
    ("His excuse? The Mughals had sheltered his Afghan enemies, and ignored his envoys.", 0.5, audience("sultan", "persian", "refuse", "wide"), [T("THE EXCUSE", 0.86, 0.4)]),
    ("The north-west frontier was badly guarded. Kandahar, Kabul and Lahore fell, one after another.", 0.5, fight((["persian", "persian2"], "sabre"), (["sowar", "sowar2"], "spear"), (None, "stone"), light="late", view=1), [T("KANDAHAR", 0.90, 0.3), T("KABUL", 0.81, 0.3, pop=0.4), T("LAHORE", 0.72, 0.3, pop=0.6)]),
    ("February seventeen thirty-nine. The Mughal army meets him at Karnal, north of Delhi.", 0.5, melee(["persian", "persian2"], ["sowar", "sowar2", "noble"], horses=4, light="cloud"), [T("KARNAL 1739", 0.86, 0.42)]),
    ("His musketeers cut down the Mughal elephants and cavalry. It is over in about three hours.", 0.6, {**lines("persian", ["sowar", "sowar2", "noble2"], officer="nadir", light="smoke"), "riders": [{"at": [1.5, 24], "turn": 180, "v": 1.2, "mount": "elephant"}, {"at": [-7, 29], "turn": 180, "v": 1.2, "mount": "elephant"}]}),
    ("Muhammad Shah has to walk into the enemy camp, and hand over his crown.", 0.5, {"type": "scene", "set": "land", "ground": "earth", "light": "late", "build": [["tents", [0, 19, 1.7, 0], [-8, 22, 1.2, 0], [9, 21, 1.3, 0]], ["umbrella", 1.15, 8.9, 2.6]],
        "actors": [act("nadir", 1.15, 8.6, 160, [0, "idle", 0.4], [0.55, "point", 0.6]), act("sultan", -1.3, 2.8, -20, [0, "walk", 0.7, [-0.55, 6.7]], [0.5, "salaam", 0.4], [0.75, "present", 0.4])],
        "crowds": [{"who": ["persian", "persian2"], "do": "march_spear", "hold": "spear", "still": 1, "spots": [[-1.9, 9.0, 200], [-2.3, 7.4, 230], [-2.6, 5.8, 250], [3.1, 9.0, 160], [3.4, 7.4, 130], [3.7, 5.8, 110]]}],
        "camera": cam([0, [1.5, -0.6, 1.8], [0.2, 9, 1.5]], [1, [1.3, 1.6, 1.75], [0.3, 9, 1.4]], lens=28)}, [T("MUHAMMAD SHAH", 0.88, 0.36), T("SURRENDERS", 0.76, 0.34, WHITE, 0.45)]),
    ("In Delhi, a rumour spreads that Nadir is dead. A mob kills some of his men. In revenge, he orders a massacre.", 0.6, sack, [T("DELHI", 0.86, 0.6)]),
    ("Then he takes everything. Seventy crore rupees. The Peacock Throne. And the Kohinoor.", 0.6, loot, [T("PEACOCK THRONE", 0.88, 0.34), T("KOHINOOR", 0.77, 0.34, WHITE, 0.5)]),
    ("He leaves the crown to Muhammad Shah, but takes Kabul, and all the land west of the Indus.", 0.5, audience("nadir", "sultan", "grant", "side", hold="scroll", lords=("persian", "persian2", "noble"), guard="persian"), [T("WEST OF THE INDUS", 0.86, 0.34)]),
    ("Fifty-seven days changed India. The frontier lay open, the treasury was empty, and governors stopped obeying Delhi.", 0.5, march(["persian", "persian2"], "spear", light="dusk", do="march_spear", build=city, riders=3, view=1), [T("57 DAYS", 0.86, 0.55)]),
    ("For the exam. Karnal, seventeen thirty-nine, was Nadir Shah against Muhammad Shah. Do not mix it up with Panipat, seventeen sixty-one. That was Ahmad Shah Abdali, once Nadir's own commander.", 1.8, march(["afghan", "afghan2"], "spear", officer="afghan2", light="grey", do="march_spear", riders=4), exam("UPSC: DO NOT MIX", "1739 KARNAL", "NADIR SHAH", "1761 PANIPAT: ABDALI")),
]
if __name__ == "__main__":
    episode(16, "ep16-nadir-shah", "57 Days That Broke the Mughals: Nadir Shah", "Nadir Shah's invasion of 1739: the battle of Karnal, the sack of Delhi, the Peacock Throne and the Kohinoor, and what it did to the Mughal Empire. For UPSC Prelims and Mains.", SHOTS,
            [BOOK, {"title": "Battle of Karnal", "url": "https://en.wikipedia.org/wiki/Battle_of_Karnal"}, {"title": "Nader Shah's invasion of India", "url": "https://en.wikipedia.org/wiki/Nader_Shah%27s_invasion_of_India"}], ["Nadir Shah", "Battle of Karnal", "Peacock Throne", "Kohinoor", "Muhammad Shah", "UPSC Prelims"])
