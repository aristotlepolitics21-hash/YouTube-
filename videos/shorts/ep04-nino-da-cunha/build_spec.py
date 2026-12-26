"""Episode 4: Nino da Cunha and how the Portuguese ruled. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

goa = [["church", 9, 46, 1, 0], ["town", -16, 32, 34, 4], ["town", 30, 38, 26, 3], ["palms", [-7, 27, 9], [16, 27, 10], [-26, 24, 9]]]
quarrel = {"type": "scene", "set": "land", "light": "late", "ground": "soil", "build": [["fort", 2, 26, 36, 5, "portugal", "stone"], ["bales", 3.0, 7.5, 4, 2, 10], ["goods", ["crate", -4, 7.6, 15]], ["palms", 6, -40, 40, 44, 70]],
           "actors": [act("pt_red", 0.85, 4.0, 85, [0, "talk", 0.9], [0.45, "point", 0.7]), act("noble3", -0.8, 4.0, -85, [0, "point", 0.7], [0.4, "talk", 1.0], [0.75, "walk", 1.0, [-3.6, 2.4]])],
           "crowds": [{"who": "marine", "do": "march_spear", "hold": "spear", "still": 1, "spots": [[2.2, 5.0, 95], [2.9, 4.0, 90], [2.4, 6.2, 100]]}, {"who": ["sowar", "sowar2"], "do": "march_spear", "hold": "spear", "still": 1, "spots": [[-2.2, 5.0, -95], [-2.9, 4.2, -90], [-2.4, 6.2, -100]]},
                      {"who": ["malabar", "malabar3"], "do": "walk", "hold": "sack", "spots": [[-8, 13, -85], [-12, 13.5, -85], [9, 14, 95]]}],
           "camera": cam([0, [0.6, -2.4, 1.8], [0, 6, 1.9]], [1, [0.2, -1.0, 1.7], [0, 6, 1.8]], lens=27)}
trap = rowing([("sultan", "idle", None), ("noble3", "idle", None)], "galleon", "portugal", light="grey", cross=1, away=True, row="malabar", escort=(("noble2", "idle", None),))
trap["boats"][0].pop("flag"); trap["boats"][1].pop("flag", None)
lastfort = {"type": "scene", "set": "land", "light": "dusk", "ground": "earth", "build": [["fort", 0, 24, 34, 5.5, "portugal", "laterite", 0, None, 2.6], ["cannon", [-4.4, 6, 10], [4.2, 6.4, -12]], ["palms", 9, -40, 40, 36, 70]],
            "actors": [act("marine", -1.6, 8.0, 180, [0, "walk", 0.6, [1.9, 8.2]], hold="spear")],
            "camera": cam([0, [-1.4, -1.5, 1.5], [1.5, 20, 6]], [1, [-1.2, 1.4, 1.6], [2.2, 20, 7]], lens=25)}

SHOTS = [
    ("Fifteen twenty-nine. A new Portuguese governor reaches India. His name is Nino da Cunha.", 0.5, rowing([("pt_blue", "look_out", None), ("euro", "idle", None)], "galleon", "portugal", cross=1), [T("NINO DA CUNHA", 0.86, 0.4), T("1529", 0.73, 0.5, WHITE, 0.3)]),
    ("The next year, he moves the capital from Cochin to Goa.", 0.5, march(["marine", "marine2"], "spear", do="march_spear", officer="pt_blue", ground="paving", build=goa), [T("CAPITAL MOVES", 0.86, 0.34), T("COCHIN TO GOA, 1530", 0.74, 0.3, WHITE, 0.4)]),
    ("Up in Gujarat, Sultan Bahadur Shah was in danger. The Mughal emperor Humayun was marching on him.", 0.5,
     march(["sowar", "sowar2"], "spear", do="march_spear", riders=5, light="smoke", build=[["flag", "mughal", -3.4, 8, 6.5, 1.2], ["tents", [-9, 24, 1.2, 0], [-16, 28, 1.2, 20], [10, 30, 1.2, 0]], ["trees", [16, 34, 1.4], [-22, 40, 1.5]]]), [T("HUMAYUN ATTACKS", 0.86, 0.32)]),
    ("So the sultan bought Portuguese help. The price was Bassein, its islands, and its revenue.", 0.5, audience("sultan", "pt_blue", "talk", "side", hold="charter", more=("euro",)), [T("BASSEIN 1534", 0.86, 0.4)]),
    ("They were also allowed a fort at Diu. But once Humayun left, the allies fell out.", 0.4, quarrel, [T("DIU 1535", 0.86, 0.45)]),
    ("In fifteen thirty-seven, Bahadur Shah was rowed out to a Portuguese ship for talks.", 0.4, trap, [T("1537", 0.86, 0.6)]),
    ("A fight broke out. The sultan never came back alive.", 0.8, seafight("portugal", "bijapur", across=1, bkind="carrack", light="grey", sinks=False, dhows=[{"at": [2, 48], "turn": 95, "knots": 0.8, "fire": 0.2}], view=0)),
    ("Da Cunha looked east too. Under him, more Portuguese settled in Bengal, with Hooghly as their base.", 0.4, yard(("euro2", "euro3"), ("clerk", "noble"), flag="portugal", light="day", view=1), [T("HOOGHLY", 0.86, 0.45), T("BENGAL", 0.73, 0.32, WHITE, 0.4)]),
    ("In Goa a viceroy ruled for three years, with a council beside him.", 0.4, council([("euro", "read", "scroll"), ("pt_blue", "talk", None, "point"), ("jesuit", "idle", None)], [("pt_red", "talk", None)], style="white", arms="portugal"), [T("VICEROY: 3 YEARS", 0.86, 0.32)]),
    ("The Vedor da Fazenda handled revenue and cargo. Captains held the forts.", 0.4, yard(("pt_green", "euro"), ("malabar2", "malabar"), flag="portugal", light="late", ground="paving", build=[["bales", 2.6, 6.8, 4, 3, 0]]), [T("VEDOR DA FAZENDA", 0.86, 0.32), T("revenue and cargo", 0.75, 0.24, WHITE, 0.35)]),
    ("Goa stayed Portuguese for four hundred and fifty years, until India took it back in nineteen sixty-one.", 1.8, lastfort, [T("CAPITAL GOA 1530", 0.86, 0.23), T("BASSEIN 1534", 0.73, 0.23, pop=0.3), T("GOA FREED 1961", 0.60, 0.23, pop=0.6)]),
]

if __name__ == "__main__":
    episode(4, "ep04-nino-da-cunha", "The Sultan Who Trusted Portugal",
            "Nino da Cunha moves the capital to Goa, wins Bassein and Diu from Bahadur Shah of Gujarat, and the Portuguese settle at Hooghly.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Nuno da Cunha", "url": "https://en.wikipedia.org/wiki/Nuno_da_Cunha"}],
            ["Nino da Cunha", "Bahadur Shah of Gujarat", "Bassein", "Diu", "Portuguese in India"])
