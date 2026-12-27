"""Episode 19: why the Mughal Empire fell, built like a Mains answer. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-eve"))
from eve import *  # noqa: E402,F403

MU, MA = ["sowar", "sowar2"], ["maratha", "maratha2"]
city = [["gate", 0, 34, 1.0, 0], ["town", -34, 36, 36, 4], ["town", 34, 36, 36, 4], ["trees", [-13, 24, 1.1]]]
FARM = ["malabar", "malabar2", "malabar3"]
squeeze = {"type": "scene", "set": "land", "ground": "soil", "light": "late", "build": [["huts", [-6, 17, 1.2], [1, 20, 1.3], [7.5, 17, 1.1]], ["sacks", [1.6, 7.3, 0.32], [2.1, 7.9, 0.34], [1.2, 8.1, 0.3]], ["trees", [-13, 24, 1.1]]],
           "actors": [act("noble2", 0.95, 5.6, 60, [0, "point", 0.7], [0.5, "talk", 0.9]), act("malabar", -0.75, 5.7, -70, [0, "salaam", 0.4], [0.4, "kneel", 0.4])],
           "crowds": [{"who": MU, "do": "march_spear", "hold": "spear", "still": 1, "spots": [[2.5, 6.6, 110], [2.9, 5.2, 90], [3.3, 8.2, 130]]}, {"who": FARM, "do": "idle", "rate": 0.4, "spots": [[-2.0, 6.8, -110], [-2.6, 5.6, -90], [-1.7, 8.2, -130], [-3.2, 7.6, -110]]},
                      {"who": FARM, "do": "walk", "hold": "sack", "rate": 0.7, "n": 4, "box": [-4, 0, 10, 13], "turn": -90, "spread": 0}],
           "camera": cam([0, [0.9, 0.2, 1.75], [-0.1, 6.4, 1.25]], [1, [0.4, 1.2, 1.65], [0.0, 6.4, 1.2]], lens=26)}
revolt = {"type": "scene", "set": "land", "ground": "soil", "light": "smoke", "build": [["huts", [-8, 25, 1.3], [0, 28, 1.4], [8, 25, 1.2]]],
          "crowds": [{"who": FARM + ["raja"], "do": "charge", "hold": "spear", "n": 32, "box": [-7, 7, 6, 22], "to": [0, 0], "pull": 0.2, "line": 3, "rate": 1.0, "gap": 1.1}],
          "fire": [[-8, 25, 2.6, 3.0, -1]], "smoke": [[-6, 27, 1, 7, 14, 4, 4, 3]], "dust": [[0, 14, 0.2, 14, 10, 8, 0.8, 1.5]], "camera": cam([0, [2.2, -3.5, 1.7], [0, 15, 1.6]], [1, [2.6, -4.2, 1.8], [0, 14, 1.6]], lens=27, shake=0.07)}

SHOTS = [
    ("Seventeen oh seven. The Mughals rule almost all of India. Fifty years later, they can barely hold Delhi. What went wrong?", 0.5, march(MU + ["noble"], "spear", officer="emperor", light="late", do="march_spear", riders=4, build=city), [T("WHY DID IT FALL?", 0.88, 0.42)]),
    ("Reason one, the Deccan. Aurangzeb spent his last twenty-five years at war there. It emptied the treasury, and the Marathas were still not beaten.", 0.5, melee(MU, MA, light="cloud", view=1), [T("1 DECCAN WARS", 0.86, 0.42)]),
    ("Two, his policies. In sixteen seventy-nine he brought back jizya. Rajputs, Jats, Sikhs and Marathas all rose against him.", 0.5, audience("emperor_w", "raja", "angry", "wide"), [T("2 POLICIES", 0.88, 0.45), T("JIZYA 1679", 0.77, 0.38, WHITE, 0.3)]),
    ("Three, no law of succession. Every death meant a war between princes, and the winner was often weak.", 0.5, court(("sultan", "point", "talk"), ("nawab", "talk", "point")), [T("3 SUCCESSION WARS", 0.86, 0.36)]),
    ("Four, the nobles. Irani, Turani, Afghan and Hindustani groups fought each other, not the enemy.", 0.5, council([("noble", "talk", None, "point"), ("noble2", "point", None, "talk"), ("noble3", "talk", None)], ["sowar2", "clerk"], style="white", light="late"), [T("4 COURT FACTIONS", 0.86, 0.38)]),
    ("Five, the jagirdari crisis. Too many nobles, and too little land to pay them with.", 0.5, audience("emperor", "noble2", "refuse", "low", more=("noble3", "noble")), [T("5 JAGIRDARI CRISIS", 0.86, 0.36)]),
    ("So the jagirdars squeezed the peasants, for as much as they could get, as fast as they could.", 0.5, squeeze, [T("PEASANTS SQUEEZED", 0.86, 0.36)]),
    ("Peasants and zamindars fought back. The revenue fell, and with it, the army.", 0.5, revolt, [T("6 AGRARIAN REVOLTS", 0.86, 0.36)]),
    ("Seven, a weak army. Slow, old-fashioned, and loyal to its own commanders. Nadir Shah and Abdali broke it open.", 0.5, lines("persian", MU + ["noble2"], officer="nadir", light="smoke"), [T("7 OUTDATED ARMY", 0.88, 0.38), T("8 INVASIONS", 0.77, 0.38, WHITE, 0.6)]),
    ("Then the governors stopped sending money. Bengal, Awadh and Hyderabad became kingdoms in all but name.", 0.5, audience("nawab", "clerk", "refuse", "side", hold="scroll"), [T("9 PROVINCES BREAK AWAY", 0.86, 0.34)]),
    ("Now name the historians. Irfan Habib, agrarian crisis. Satish Chandra, jagirdari crisis. Jadunath Sarkar, Aurangzeb's policies and a rotting society. William Irvine, military weakness.", 0.8, council([("noble3", "read", "scroll"), ("clerk", "talk", None), ("noble", "read", "scroll")], ["clerk"], view="close", style="white", light="late"), [T("HABIB: AGRARIAN", 0.90, 0.3, pop=0.12), T("CHANDRA: JAGIRDARI", 0.81, 0.3, pop=0.32), T("SARKAR: POLICIES", 0.72, 0.3, pop=0.52), T("IRVINE: ARMY", 0.63, 0.3, pop=0.78)]),
    ("In a Mains answer, group them. Political, economic, military and external. Then conclude: it was a system failing, not just one bad emperor.", 1.8, march(MU, "spear", light="dusk", do="march_spear", rows=11, riders=2, build=city), exam("MAINS: GROUP THEM", "POLITICAL + ECONOMIC", "MILITARY + EXTERNAL", "NOT JUST ONE EMPEROR")),
]
if __name__ == "__main__":
    episode(19, "ep19-why-mughals-fell", "Why the Mughal Empire Fell: A Mains Answer", "Deccan wars, succession wars, court factions, the jagirdari and agrarian crises, a weak army and invasions, with the views of Irfan Habib, Satish Chandra, Jadunath Sarkar and William Irvine. For UPSC Mains.", SHOTS,
            [BOOK, {"title": "Decline of the Mughal Empire", "url": "https://en.wikipedia.org/wiki/Mughal_Empire#Decline"}], ["Decline of Mughal Empire", "Jagirdari crisis", "Irfan Habib", "Satish Chandra", "UPSC Mains", "GS1 history"])
