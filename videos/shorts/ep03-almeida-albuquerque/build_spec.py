"""Episode 3: Almeida and Albuquerque. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

PT = ("galleon", "carrack")
hunt = {"type": "scene", "set": "sea", "light": "cloud", "wave": 0.9, "ships": [ship("galleon", -15, 34, 40, "portugal", cross=1, guns=[0.12, 0.3, 0.5], knots=2.0, gz=3.2), ship("carrack", -34, 70, 50, "portugal", cross=1, knots=2)],
        "dhows": [{"at": [6, 24], "turn": 100, "knots": 1.2, "fire": 0.25, "crew": [["arab", "cheer", None, 0, 1.5], ["arab2", "look_out", None, 0.3, -1.5]]}],
        "camera": cam([0, [10, 4, 2.4], [-1, 27, 4.5]], [1, [8, 6, 2.2], [0, 27, 4.2]], lens=25, shake=0.1)}
revenge = shore([act("pt_black", 0, -8.4, -25, [0, "idle", 0.4], [0.2, "point", 0.6], [0.7, {"base": "idle", "arm": {"R": 110, "L": 0}, "elbow": {"R": 40, "L": 12}, "grip": 80}], hold="sword"),
                 act("pt_red", -1.3, -8.9, -70, [0, "idle", 0.4], [0.5, "cheer", 0.6]), act("marine", 1.3, -7.6, 30, [0, "idle", 0.4], [0.55, "cheer", 0.7], hold="spear")],
                light="late", ships_=[ship("galleon", -10, 32, 70, "portugal", cross=1), ship("carrack", 17, 44, 80, "portugal", cross=1), ship("galleon", 2, 74, 75, "portugal", cross=1)],
                crowds=[{"who": ["marine", "marine2", "sailor"], "do": "cheer", "hold": "spear", "spots": [[-3.2, -5.6, 0], [-2.2, -4.8, 0], [2.9, -5.4, 0], [3.8, -4.6, 0], [0.8, -4.2, 0], [-4.4, -4.6, 0]]}])
decree = {"type": "scene", "set": "land", "ground": "paving", "light": "late", "build": [["church", 7, 44, 0.9, 0], ["town", -14, 30, 30, 4], ["town", 26, 34, 22, 3], ["flag", "portugal", -2.3, 7.2, 7, 1.2], ["palms", [-6, 24, 9], [15, 24, 10]]],
          "actors": [act("pt_green", 0.2, 6.2, 180, [0, "read", 0.5], [0.45, "point", 0.5], hold="charter"), act("marine", -1.4, 6.8, 180, [0, "idle", 0.3], hold="spear"), act("marine2", 1.8, 6.8, 180, [0, "idle", 0.3], hold="spear")],
          "crowds": [{"who": ["malabar", "malabar2", "malabar3", "sailor2"], "do": "idle", "n": 17, "box": [-4.2, 4.2, 0.4, 4.2], "to": [0.2, 7], "pull": 1.0}],
          "camera": cam([0, [2.6, -3.6, 2.9], [0, 7, 1.7]], [1, [1.6, -2.4, 2.6], [0, 7, 1.7]], lens=27)}
landing = rowing([("pt_green", "point", "sword"), ("marine", "idle", "spear")], "galleon", "portugal", light="late", cross=1, escort=(("marine2", "cheer", "spear"),))

SHOTS = [
    ("Fifteen oh five. Portugal sends Francisco de Almeida east, as its first viceroy in India.", 0.5, sail("portugal", PT, cross=1), [T("1505", 0.86, 0.6), T("FIRST VICEROY", 0.71, pop=0.5, color=WHITE)]),
    ("His orders were to build forts, and break the Arab hold on the spice trade.", 0.4, raising("portugal", ["marine", "marine2"], ("portugal", "laterite"), "pt_black"), [T("ALMEIDA", 0.86, 0.45)]),
    ("Any merchant ship now had to buy a Portuguese pass, the cartaz.", 0.4, yard(("pt_red", "euro"), ("arab", "arab2"), flag="portugal"), [T("CARTAZ", 0.86, 0.45), T("a paid sea pass", 0.74, 0.24, WHITE, 0.4)]),
    ("Sail without one, and you could lose your ship, your cargo, and your life.", 0.5, hunt),
    ("Rule the sea, and leave the land alone. This was the Blue Water policy.", 0.4, sail("portugal", ("galleon", "carrack"), cross=1, light="late", view=2), [T("BLUE WATER", 0.86, 0.45), T("POLICY", 0.72, 0.45, pop=0.3)]),
    ("Egypt sent a war fleet to stop him. Off Chaul, it killed Almeida's own son.", 0.6, seafight("egypt", "portugal", bcross=1, akind="carrack", bkind="carrack", view=1), [T("CHAUL 1508", 0.86, 0.45)]),
    ("The viceroy wanted revenge. He gathered every ship he had.", 0.4, revenge),
    ("In February fifteen oh nine, off Diu, his guns smashed the fleets of Egypt, Gujarat and Calicut.", 0.7,
     seafight("portugal", "egypt", across=1, akind="galleon", bkind="carrack", dhows=[{"at": [1, 50], "turn": 100, "knots": 0.6, "fire": 0.05}, {"at": [21, 25], "turn": 70, "knots": 0.6, "fire": -1}]), [T("BATTLE OF DIU", 0.86, 0.45), T("1509", 0.72, 0.5, WHITE, 0.3)]),
    ("But the next governor, Afonso de Albuquerque, wanted land as well.", 0.4, landing, [T("ALBUQUERQUE", 0.86, 0.45), T("1509 to 1515", 0.74, 0.28, WHITE, 0.4)]),
    ("In fifteen ten he took Goa from Bijapur, lost it, and stormed it again that same year.", 0.8, fight((["marine", "marine2"], "spear"), (["sowar", "noble2"], "sabre"), ("bijapur", "laterite")), [T("GOA 1510", 0.86, 0.5)]),
    ("There he banned sati, and urged his men to marry and settle. But he was harsh to Muslims.", 0.4, decree, [T("SATI BANNED IN GOA", 0.86, 0.3)]),
    ("Malacca and Hormuz fell next. He now held the gates of the eastern sea.", 0.5, raising("portugal", ["marine", "marine2"], ("portugal", "stone"), "pt_green", light="cloud", view=1, ground="earth"), [T("MALACCA 1511", 0.86, 0.32), T("HORMUZ 1515", 0.74, 0.32, pop=0.4)]),
    ("Almeida won the ocean. Albuquerque built an empire on it.", 1.8, sail("portugal", PT, cross=1, light="dusk", view=1), [T("CHAUL 1508", 0.86, 0.23), T("DIU 1509", 0.73, 0.23, pop=0.3), T("GOA 1510", 0.60, 0.23, pop=0.45)]),
]

if __name__ == "__main__":
    episode(3, "ep03-almeida-albuquerque", "How Portugal Seized the Sea and Goa",
            "Almeida, the Blue Water policy, the cartaz pass, the battles of Chaul and Diu, and Albuquerque's capture of Goa in 1510.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Francisco de Almeida", "url": "https://en.wikipedia.org/wiki/Francisco_de_Almeida"},
             {"title": "Battle of Diu", "url": "https://en.wikipedia.org/wiki/Battle_of_Diu"}, {"title": "Portuguese conquest of Goa", "url": "https://en.wikipedia.org/wiki/Portuguese_conquest_of_Goa"}],
            ["Almeida", "Albuquerque", "Blue Water Policy", "Goa 1510", "Battle of Diu"])
