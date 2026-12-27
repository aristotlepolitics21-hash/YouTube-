"""Episode 17: the Third Battle of Panipat, 1761. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-eve"))
from eve import *  # noqa: E402,F403

AF, MA = ["afghan", "afghan2"], ["maratha", "maratha2"]
city = [["gate", 0, 34, 1.0, 0], ["town", -34, 36, 36, 4], ["town", 34, 36, 36, 4], ["trees", [-13, 24, 1.1]]]
camp = [["tents", [0, 21, 1.5, 0], [-7, 24, 1.2, 0], [8, 23, 1.2, 0], [15, 27, 1.1, 0], [-15, 28, 1.1, 0]]]
hungry = {"type": "scene", "set": "land", "ground": "earth", "light": "grey", "build": camp,
          "actors": [act("maratha2", 0.9, 5.6, 150, [0, "kneel", 0.3]), act("maratha", -1.0, 6.4, 200, [0, "kneel", 0.3]), act("maratha", -2.2, 4.0, 20, [0, "walk", 0.55, [-1.4, 11.5]])],
          "crowds": [{"who": MA, "do": "kneel", "rate": 0.3, "spots": [[-3.2, 8.6, 160], [2.6, 8.2, 200], [3.8, 10.4, 190], [-4.4, 11.4, 170], [0.4, 10.6, 180]]}, {"who": MA, "do": "walk", "hold": "spear", "n": 10, "box": [-9, 9, 13, 18], "turn": 90, "spread": 12, "rate": 0.6}],
          "camera": cam([0, [2.4, 0.2, 1.7], [-0.2, 9, 1.0]], [1, [1.5, 1.2, 1.6], [-0.2, 9, 1.0]], lens=27)}
flight = {"type": "scene", "set": "land", "ground": "soil", "light": "dusk", "build": [["palms", 6, -44, 44, 60, 90]],
          "crowds": [{"who": MA, "do": "run", "n": 28, "box": [-5, 5, 5, 20], "turn": 180, "spread": 14, "rate": 1.0}, {"who": AF, "do": "charge", "hold": "sabre", "n": 18, "box": [-8, 8, 22, 32], "turn": 180, "spread": 8, "rate": 1.0}],
          "riders": [{"at": [-5, 33], "turn": 180, "v": 4.4}, {"at": [5.5, 35], "turn": 180, "v": 4.4}, {"at": [9, 38], "turn": 180, "v": 4.4}],
          "dust": [[0, 20, 0.2, 18, 14, 9, 0.9, 1.9]], "smoke": [[0, 40, 0.6, 9, 16, 4, 3, 2]], "camera": cam([0, [2.6, -3.5, 1.9], [0, 16, 1.4]], [1, [3.4, -4.5, 2.1], [0, 15, 1.4]], lens=27, shake=0.05)}

SHOTS = [
    ("Fourteenth January, seventeen sixty-one. Panipat, for the third time. In one day, the Marathas lose an army.", 0.5, melee(MA, AF, horses=4, elephants=()), [T("PANIPAT", 0.88, 0.55), T("14 JANUARY 1761", 0.75, 0.36, WHITE, 0.4)]),
    ("Four years earlier, the Afghan king Ahmad Shah Abdali had taken Delhi. He left Najib-ud-Daula, the Rohilla chief, as his agent.", 0.5, audience("afghan2", "noble2", "grant", "side", lords=("afghan", "afghan2", "noble"), guard="afghan"), [T("ABDALI", 0.88, 0.5), T("DELHI 1757", 0.76, 0.36, WHITE, 0.4)]),
    ("In seventeen fifty-eight, the Maratha chief Raghunath Rao threw Najib out, and took Punjab as well.", 0.5, march(MA, "spear", flag="maratha", officer="maratha2", light="late", do="march_spear", riders=3, build=city), [T("RAGHUNATH RAO", 0.88, 0.4), T("1758", 0.77, 0.42, WHITE, 0.4)]),
    ("So Abdali came back, for revenge. The Peshwa sent a huge army north, under his cousin, Sadashivrao Bhau.", 0.5, march(AF, "spear", officer="afghan2", light="smoke", do="march_spear", riders=5, view=1), [T("ABDALI RETURNS", 0.88, 0.4), T("v SADASHIVRAO BHAU", 0.76, 0.3, WHITE, 0.72)]),
    ("Abdali found friends: Najib, and Shuja-ud-Daula, the Nawab of Awadh.", 0.5, council([("nawab", "talk", None), ("afghan2", "point", None), ("noble3", "talk", None)], ["afghan"], style="white", light="late"), [T("ROHILLAS + AWADH", 0.86, 0.36)]),
    ("The Marathas had almost none. Rajputs, Jats and Sikhs all stayed away, tired of Maratha taxes and raids.", 0.5, audience("raja", "maratha2", "refuse", "wide", lords=("raja", "noble2", "noble3")), [T("NO ALLIES", 0.86, 0.5)]),
    ("For more than two months, the Afghans cut their supplies. The Maratha camp began to starve.", 0.6, hungry, [T("NO FOOD", 0.86, 0.5)]),
    ("At last they had to fight. Ibrahim Khan Gardi's trained gunners tore into the Afghan line.", 0.5, lines("maratha2", AF, light="smoke", officer="maratha", build=[["palms", 6, -44, 44, 60, 90]]), [T("IBRAHIM GARDI", 0.88, 0.4)]),
    ("Then the Peshwa's young son, Vishwasrao, was shot dead. Abdali threw in his reserves.", 0.5, melee(AF, MA, horses=3, light="dusk", view=1, elephants=()), [T("VISHWASRAO FALLS", 0.86, 0.36)]),
    ("The army broke and ran. Tens of thousands died, Bhau among them. The Peshwa, Balaji Baji Rao, died within months.", 0.6, flight, []),
    ("But Abdali went home. So who won? With both rivals weakened, the road was clearer for the English Company.", 0.5, march("redcoat", "musket_up", flag="company", officer="red_officer", light="late", build=[["palms", 6, -44, 44, 60, 90]]), [T("WHO GAINED?", 0.88, 0.45), T("THE COMPANY", 0.76, 0.4, WHITE, 0.5)]),
    ("For the exam. First Panipat, fifteen twenty-six: Babur beat Ibrahim Lodi. Second, fifteen fifty-six: Akbar beat Hemu. Third, seventeen sixty-one: Abdali beat the Marathas.", 1.8, march(AF, "spear", officer="afghan2", light="grey", do="march_spear", rows=15, riders=4), exam("UPSC: PANIPAT", "1526 BABUR v LODI", "1556 AKBAR v HEMU", "1761 ABDALI v MARATHAS")),
]
if __name__ == "__main__":
    episode(17, "ep17-panipat-1761", "Why the Marathas Lost at Panipat, 1761", "The Third Battle of Panipat: Ahmad Shah Abdali against Sadashivrao Bhau, why the Marathas stood alone, and who really gained. For UPSC Prelims and Mains.", SHOTS,
            [BOOK, {"title": "Third Battle of Panipat", "url": "https://en.wikipedia.org/wiki/Third_Battle_of_Panipat"}], ["Third Battle of Panipat", "Ahmad Shah Abdali", "Sadashivrao Bhau", "Marathas", "Vishwasrao", "UPSC Prelims"])
