"""Episode 15 of the series, first of 'India on the Eve of British Conquest'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-eve"))
from eve import *  # noqa: E402,F403

palace = [["gate", 0, 30, 1.0, 0], ["trees", [-15, 22, 1.2], [16, 24, 1.3]]]
SHOTS = [
    ("Seventeen oh seven. Aurangzeb is dead. And no Mughal law says who rules next.", 0.5, court(("sultan", "point", "talk"), ("nawab", "talk", "point")), [T("1707", 0.88, 0.6), T("WHO RULES NEXT?", 0.74, 0.34, WHITE, 0.4)]),
    ("So his sons go to war. At Jajau, Prince Muazzam kills his brother Azam, and becomes Bahadur Shah the First.", 0.6, melee(["sowar"], ["sowar2", "noble3"]), [T("BAHADUR SHAH I", 0.86, 0.36)]),
    ("He settles with the Rajputs, but fights Banda Bahadur's Sikhs. Khafi Khan calls him Shah-i-Bekhabar, the heedless king.", 0.5, audience("emperor_w", "maratha2", "please", "wide"), [T("SHAH-I-BEKHABAR", 0.86, 0.34)]),
    ("Seventeen twelve. Zulfiqar Khan crowns Jahandar Shah, and starts ijara. Tax rights go to the highest bidder.", 0.5, council([("noble", "talk", None, "point"), ("clerk", "read", "charter")], [("noble3", "present", "chest"), ("noble2", "present", "chest")], style="white"), [T("JAHANDAR SHAH", 0.88, 0.36), T("IJARA = TAX FARMING", 0.76, 0.3, WHITE, 0.45)]),
    ("Seventeen thirteen. Two Sayyid brothers, Abdullah Khan and Husain Ali, bring an army, and a new emperor.", 0.5, march(["sowar", "sowar2"], "spear", officer="noble2", light="smoke", do="march_spear", build=palace, riders=2), [T("SAYYID BROTHERS", 0.88, 0.36), T("THE KINGMAKERS", 0.76, 0.3, WHITE, 0.5)]),
    ("Their emperor is Farrukhsiyar. In seventeen seventeen, he lets the English trade in Bengal almost free of duty.", 0.5, audience("emperor", "en_red", "grant", "side", hold="scroll", more=("en_grey",)), [T("FARRUKHSIYAR", 0.88, 0.38), T("FARMAN OF 1717", 0.76, 0.32, WHITE, 0.45)]),
    ("Then he plots against the brothers. So Husain Ali marches on Delhi, with the Maratha Peshwa, Balaji Vishwanath.", 0.5, march(["maratha", "maratha2"], "spear", officer="noble2", light="late", do="march_spear", build=palace, riders=3, view=1), [T("BALAJI VISHWANATH", 0.86, 0.34)]),
    ("Seventeen nineteen. Farrukhsiyar is dragged out, blinded, and killed. The first Mughal emperor murdered by his own nobles.", 0.6, seized("emperor"), [T("1719", 0.86, 0.6)]),
    ("The brothers crown Rafi-ud-Darajat, then Rafi-ud-Daula. Both are dead within the year.", 0.5, audience("nawab", "noble2", "talk", "low", more=("noble3",)), [T("RAFI-UD-DARAJAT", 0.88, 0.32), T("RAFI-UD-DAULA", 0.77, 0.32, WHITE, 0.4)]),
    ("Next comes Muhammad Shah, called Rangila, the pleasure lover. But this puppet bites back.", 0.5, audience("sultan", "noble2", "angry", "king"), [T("MUHAMMAD SHAH", 0.88, 0.36), T("RANGILA", 0.76, 0.36, WHITE, 0.4)]),
    ("With Nizam-ul-Mulk and other nobles, he breaks the Sayyids by seventeen twenty.", 0.5, melee(["sowar", "noble"], ["sowar2"], view=1, light="late", elephants=((-7, -3, 0), (8, 34, 180))), [T("SAYYIDS FALL 1720", 0.86, 0.34)]),
    ("Remember the order. Bahadur, Jahandar, Farrukhsiyar, the two Rafis, then Muhammad Shah. Six emperors, in twelve years.", 1.8, march(["sowar", "sowar2", "noble"], "spear", light="dusk", do="march_spear", build=palace, riders=2), [T("UPSC: IN ORDER", 0.90, 0.32, WHITE, 0.05), T("1 BAHADUR SHAH I", 0.81, 0.23, pop=0.18), T("2 JAHANDAR SHAH", 0.74, 0.23, pop=0.26), T("3 FARRUKHSIYAR", 0.67, 0.23, pop=0.34), T("4-5 THE TWO RAFIS", 0.60, 0.23, pop=0.44), T("6 MUHAMMAD SHAH", 0.53, 0.23, pop=0.54)]),
]
if __name__ == "__main__":
    episode(15, "ep15-kingmakers", "6 Emperors in 12 Years: The Kingmakers", "The later Mughals from 1707 to 1720: Bahadur Shah I, Jahandar Shah and the ijara system, Farrukhsiyar's farman, the Sayyid brothers and Muhammad Shah Rangila. For UPSC Prelims.", SHOTS,
            [BOOK, {"title": "Sayyid brothers", "url": "https://en.wikipedia.org/wiki/Sayyid_brothers"}, {"title": "Battle of Jajau", "url": "https://en.wikipedia.org/wiki/Battle_of_Jajau"}], ["Later Mughals", "Sayyid brothers", "Farrukhsiyar", "Muhammad Shah Rangila", "Bahadur Shah I", "UPSC Prelims"])
