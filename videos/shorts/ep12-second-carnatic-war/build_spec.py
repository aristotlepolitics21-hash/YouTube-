"""Episode 12 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

quarrel = {"type": "scene", "set": "hall", "style": "white", "light": "late", "jali": False,
           "actors": [act("nawab", -0.95, 4.6, -85, [0, "talk", 1.0], [0.45, "point", 0.8]), act("sultan", 0.95, 4.6, 85, [0, "point", 0.8], [0.4, "talk", 1.0])],
           "crowds": [{"who": ["noble", "noble3", "clerk"], "do": "idle", "rate": 0.4, "spots": [[-2.0, 5.6, -70], [-2.6, 4.4, -80], [-2.3, 3.2, -70]]}, {"who": ["noble2", "clerk", "noble"], "do": "idle", "rate": 0.4, "spots": [[2.0, 5.6, 70], [2.6, 4.4, 80], [2.3, 3.2, 70]]}],
           "camera": cam([0, [0.5, -1.4, 1.75], [0, 6.5, 1.7]], [1, [-0.2, -0.2, 1.7], [0, 6.5, 1.65]], lens=27)}
storm = march(["redcoat", "sepoy_red"], "musket_up", officer="red_officer", light="grey", rows=8, build=[["wall", 0, 34, 50, 7, "stone", 0, 0], ["palms", 6, -30, 30, 24, 32]],
              dust=[], exposure=-1.1, rain=[0, 15.5], bolt={"at": 0.45})
siege = {"type": "scene", "set": "land", "ground": "soil", "light": "smoke", "build": [["fort", 0, 25, 34, 6, "company", "stone"]],
         "riders": [{"at": [-1.6, 2.0], "turn": 0, "v": 1.7, "mount": "elephant"}, {"at": [3.4, 0.4], "turn": 0, "v": 1.7, "mount": "elephant"}, {"at": [-6.5, -0.5], "turn": 0, "v": 1.7, "mount": "elephant"}],
         "crowds": [{"who": ["sowar", "sowar2", "noble2"], "do": "charge", "hold": "sabre", "n": 26, "box": [-10, 10, -4, 9], "to": [0, 22], "line": 20.5, "gap": 1.2, "rate": 0.95}],
         "volley": [{"x": [-13, -4], "y": 24.6, "z": 7.4, "dir": -1, "t": t, "n": 5, "size": 0.7} for t in (0.1, 0.5, 0.82)] + [{"x": [4, 13], "y": 24.6, "z": 7.4, "dir": -1, "t": t, "n": 5, "size": 0.7} for t in (0.28, 0.66)],
         "dust": [[0, 8, 0.2, 14, 11, 9, 0.8, 1.6]], "smoke": [[0, 22, 1, 8, 16, 4, 5, 3]], "camera": cam([0, [2.4, -10.5, 3.2], [0, 18, 3.8]], [1, [1.2, -6.0, 2.8], [0, 19, 3.8]], lens=26, shake=0.09)}
captive = {"type": "scene", "set": "land", "ground": "earth", "light": "dusk", "build": [["tents", [-7, 17, 1.2, 0], [7, 20, 1.3, 0]], ["palms", 7, -34, 34, 28, 50]],
           "actors": [act("nawab", -0.2, 12, 180, [0, "walk", 0.6, [-0.2, 5]])], "crowds": [{"who": ["maratha", "maratha2"], "do": "walk", "hold": "sabre", "rate": 0.6, "spots": [[-1.3, 12.4, 180], [0.9, 12.4, 180], [-1.2, 10.6, 180], [0.9, 10.6, 180], [-0.2, 14, 180]], "spread": 0}],
           "camera": cam([0, [1.7, -1.0, 1.55], [-0.2, 10, 1.7]], [1, [1.9, -1.4, 1.55], [-0.2, 9, 1.7]], lens=27)}

SHOTS = [
    ("Seventeen forty-eight. The Nizam of Hyderabad dies, and his family fights over the throne.", 0.5, quarrel, [T("SECOND", 0.88, 0.45), T("CARNATIC WAR", 0.75, 0.4, pop=0.3)]),
    ("Dupleix sees his chance. He backs Muzaffar Jang for Hyderabad, and Chanda Sahib for the Carnatic.", 0.4, council([("dupleix", "talk", None, "point"), ("fr_officer", "idle", None)], [("sultan", "present", None), ("nawab", "talk", None)], style="white", arms="france"), [T("MUZAFFAR JANG", 0.88, 0.32), T("CHANDA SAHIB", 0.77, 0.32, WHITE, 0.4)]),
    ("The English back their rivals, Nasir Jang and Muhammad Ali.", 0.4, council([("red_officer", "talk", None, "point"), ("en_grey", "read", "charter")], [("noble2", "present", None), ("noble", "talk", None)], arms="company", view="close"), [T("NASIR JANG", 0.88, 0.32), T("MUHAMMAD ALI", 0.77, 0.32, WHITE, 0.4)]),
    ("In August seventeen forty-nine, at Ambur, the French side wins. The old Nawab, Anwar-ud-din, is killed.", 0.7, {**lines("whitecoat", ["sowar", "sowar2", "noble2"], officer="fr_officer", sepoys="sepoy_blue", light="smoke"), "riders": [{"at": [1.5, 25], "turn": 180, "v": 1.2, "mount": "elephant"}, {"at": [-7, 30], "turn": 180, "v": 1.2, "mount": "elephant"}]}, [T("AMBUR 1749", 0.86, 0.42)]),
    ("Chanda Sahib takes the Carnatic, and rewards the French with land.", 0.4, audience("nawab", "dupleix", "grant", "wide", hold="scroll", style="white", more=("fr_officer",))),
    ("Muhammad Ali is trapped in Trichinopoly. He is running out of time.", 0.5, fight((["whitecoat", "sepoy_blue"], "musket_up"), (["sowar", "sowar2"], "spear"), (None, "stone"), light="late", view=1), [T("TRICHINOPOLY", 0.86, 0.38)]),
    ("Then Robert Clive has a daring idea. Don't save Trichinopoly. Attack the enemy's capital, Arcot.", 0.4, council([("red_officer", "point", None, "talk"), ("blue_officer", "idle", None), ("en_grey", "idle", None)], [("en_red", "talk", None)], view="wide"), [T("ROBERT CLIVE", 0.86, 0.38)]),
    ("With two hundred Europeans and three hundred sepoys, he marches through a storm, and takes it.", 0.5, storm, [T("ARCOT 1751", 0.86, 0.42)]),
    ("Chanda Sahib's son comes back with thousands. The siege lasts fifty-three days.", 0.5, fight((["sowar", "sowar2", "whitecoat"], "sabre"), (["redcoat", "sepoy_red"], "musket_up"), ("company", "stone"), light="late"), [T("53 DAYS", 0.86, 0.55)]),
    ("At last, war elephants charge the gates. Muskets drive them back. Clive has won.", 0.7, siege),
    ("In seventeen fifty-two, Chanda Sahib was captured and killed.", 0.6, captive, [T("1752", 0.86, 0.6)]),
    ("France blamed Dupleix, and called him home in seventeen fifty-four. Godeheu took his place, and made peace.", 1.8, rowing([("dupleix", "idle", None), ("euro", "idle", None)], "great", "france", light="dusk", away=True), [T("AMBUR 1749", 0.86, 0.23), T("ARCOT 1751", 0.73, 0.23, pop=0.3), T("DUPLEIX OUT 1754", 0.60, 0.23, pop=0.45)]),
]
if __name__ == "__main__":
    episode(12, "ep12-second-carnatic-war", "Clive's 53-Day Siege of Arcot", "The Second Carnatic War: Dupleix, Chanda Sahib, Muzaffar Jang, the battle of Ambur and Clive's defence of Arcot in 1751.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Siege of Arcot", "url": "https://en.wikipedia.org/wiki/Siege_of_Arcot"}, {"title": "Battle of Ambur", "url": "https://en.wikipedia.org/wiki/Battle_of_Ambur"}], ["Second Carnatic War", "Siege of Arcot", "Robert Clive", "Dupleix", "Chanda Sahib"])
