"""Episode 21: Jats, Sikhs, Rajputs, Mysore and Travancore. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-eve"))
from eve import *  # noqa: E402,F403

MU, SI, MY = ["sowar", "sowar2"], ["sikh", "sikh2"], ["mysore", "mysore2"]
FARM = ["malabar", "malabar2", "malabar3"]
fort = [["fort", 0, 40, 40, 6, None, "laterite"], ["trees", [-13, 24, 1.1]]]
revolt = {"type": "scene", "set": "land", "ground": "soil", "light": "smoke", "build": [["huts", [-8, 25, 1.3], [0, 28, 1.4], [8, 25, 1.2]]],
          "crowds": [{"who": FARM + ["raja"], "do": "charge", "hold": "spear", "n": 32, "box": [-7, 7, 6, 22], "to": [0, 0], "pull": 0.2, "line": 3, "rate": 1.0, "gap": 1.1}],
          "dust": [[0, 14, 0.2, 14, 10, 8, 0.8, 1.5]], "smoke": [[-6, 30, 1, 7, 14, 4, 4, 3]], "camera": cam([0, [2.2, -3.5, 1.7], [0, 15, 1.6]], [1, [2.6, -4.2, 1.8], [0, 14, 1.6]], lens=27, shake=0.07)}

SHOTS = [
    ("Farmers with spears. Holy warriors on horseback. A soldier who stole a throne. As the Mughals fell, they built kingdoms.", 0.5, march(SI, "spear", light="late", do="march_spear", riders=5, officer="sikh2"), [T("REBELS WHO BUILT STATES", 0.86, 0.32)]),
    ("The Jats were farmers around Delhi, Mathura and Agra. They rose against Aurangzeb's harsh rule.", 0.5, revolt, [T("THE JATS", 0.88, 0.5)]),
    ("Churaman and Badan Singh founded the Jat state of Bharatpur. Under Suraj Mal, it reached its peak.", 0.5, audience("emperor_w", "raja", "talk", "low", lords=("maratha", "maratha2", "clerk"), guard="maratha"), [T("BHARATPUR", 0.88, 0.45), T("SURAJ MAL", 0.77, 0.4, WHITE, 0.5)]),
    ("But Suraj Mal died in seventeen sixty-three, and his state broke into pieces.", 0.5, melee(["maratha2", "raja"], ["afghan", "afghan2"], light="dusk", view=1, elephants=((8, 30, 180),)), [T("1763", 0.86, 0.55)]),
    ("The Sikhs. Guru Gobind Singh had made them a fighting people. From seventeen oh eight, Banda Bahadur led them against the Mughals. He was captured, and killed.", 0.5, melee(SI, MU, light="smoke", horses=3), [T("THE SIKHS", 0.88, 0.45), T("BANDA BAHADUR 1708", 0.77, 0.34, WHITE, 0.4)]),
    ("After the raids of Nadir Shah and Abdali, they came back, in twelve bands called misls.", 0.5, council([("sikh", "talk", None, "point"), ("sikh2", "point", None, "talk"), ("sikh", "talk", None)], ["sikh2", "sikh"], style="white", light="late"), [T("12 MISLS", 0.86, 0.5)]),
    ("Ranjit Singh, of the Sukarchakiya misl, united them. He took Lahore in seventeen ninety-nine, then Amritsar.", 0.5, march(SI, "musket_up", light="late", officer="ranjit", riders=4, build=[["gate", 0, 32, 0.9, 0], ["town", -32, 34, 36, 4], ["town", 32, 34, 36, 4]]), [T("RANJIT SINGH", 0.88, 0.42), T("LAHORE 1799", 0.77, 0.38, WHITE, 0.5)]),
    ("By the Treaty of Amritsar, in eighteen oh nine, he left the land south of the Sutlej to the British. His army was trained by Europeans.", 0.5, audience("ranjit", "red_officer19", "talk", "side", hold="charter", lords=("sikh", "sikh2"), guard="sikh"), [T("TREATY OF AMRITSAR", 0.88, 0.34), T("1809", 0.77, 0.42, WHITE, 0.4)]),
    ("Mysore. The Wodeyar kings lost control to their own general, Haidar Ali. He and his son, Tipu Sultan, fought the British again and again.", 0.5, lines(MY, "redcoat", far_do="aim", officer="sultan", light="smoke"), [T("MYSORE", 0.88, 0.5), T("HAIDAR ALI AND TIPU", 0.77, 0.34, WHITE, 0.5)]),
    ("In the far south, Martanda Varma built Travancore, from Kanyakumari to Cochin, and drilled his army in the Western way.", 0.5, march(["nayar", "nayar"], "musket_up", light="day", officer="raja", build=[["palms", 14, -26, 26, 18, 50]]), [T("TRAVANCORE", 0.88, 0.45), T("MARTANDA VARMA", 0.77, 0.36, WHITE, 0.4)]),
    ("The Rajputs, led by Ajit Singh and Jai Singh, tried to break free too. And Afghans carved out Rohilkhand and Farrukhabad.", 0.5, court(("noble3", "talk", "point"), ("noble", "point", "talk"), None, lords=("maratha", "maratha2", "clerk")), [T("RAJPUTS", 0.88, 0.45), T("ROHILKHAND", 0.77, 0.38, WHITE, 0.6)]),
    ("For the exam. Bharatpur, Suraj Mal. Punjab, Ranjit Singh. Mysore, Haidar Ali. Travancore, Martanda Varma.", 1.8, march(SI, "spear", light="dusk", do="march_spear", rows=11, riders=4), exam("BHARATPUR: SURAJ MAL", "PUNJAB: RANJIT SINGH", "MYSORE: HAIDAR ALI", "TRAVANCORE: M. VARMA")),
]
if __name__ == "__main__":
    episode(21, "ep21-new-kingdoms", "Jats, Sikhs, Mysore and Travancore: Rebels Who Built Kingdoms", "Suraj Mal and Bharatpur, Banda Bahadur, the twelve misls and Ranjit Singh, Haidar Ali's Mysore, Martanda Varma's Travancore, the Rajputs and the Rohillas. For UPSC Prelims and Mains.", SHOTS,
            [BOOK, {"title": "Suraj Mal", "url": "https://en.wikipedia.org/wiki/Suraj_Mal"}, {"title": "Ranjit Singh", "url": "https://en.wikipedia.org/wiki/Ranjit_Singh"}, {"title": "Marthanda Varma", "url": "https://en.wikipedia.org/wiki/Marthanda_Varma"}], ["Suraj Mal", "Ranjit Singh", "12 misls", "Haidar Ali", "Martanda Varma", "UPSC Prelims"])
