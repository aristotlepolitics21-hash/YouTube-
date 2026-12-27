"""Episode 20: Hyderabad, Bengal and Awadh, the successor states. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-eve"))
from eve import *  # noqa: E402,F403

MU, PE = ["sowar", "sowar2"], ["persian", "persian2"]
city = [["gate", 0, 34, 1.0, 0], ["town", -34, 36, 36, 4], ["town", 34, 36, 36, 4], ["trees", [-13, 24, 1.1]]]

SHOTS = [
    ("Three governors. Sent by the Mughals to collect taxes. They stayed, and became kings in all but name.", 0.5, march(MU + ["noble"], "spear", flag="mughal", officer="nawab", light="late", do="march_spear", riders=4, build=city), [T("GOVERNORS TO KINGS", 0.86, 0.36)]),
    ("First, learn the three kinds of new states. Successor states: Hyderabad, Bengal and Awadh. These were Mughal provinces that broke away.", 0.5, council([("noble", "talk", None, "point"), ("noble2", "read", "scroll"), ("noble3", "talk", None)], ["clerk"], style="white", light="late"), [T("SUCCESSOR STATES", 0.88, 0.36), T("HYDERABAD BENGAL AWADH", 0.77, 0.3, WHITE, 0.4)]),
    ("Independent kingdoms: Mysore, Kerala and the Rajput states. And new states, built by rebels: the Marathas, the Sikhs and the Jats.", 0.5, melee(["maratha", "maratha2"], MU, light="cloud", view=1), [T("INDEPENDENT KINGDOMS", 0.88, 0.32, pop=0.08), T("NEW STATES: REBELS", 0.77, 0.32, WHITE, 0.5)]),
    ("Hyderabad. Its founder was Kilich Khan, better known as Nizam-ul-Mulk. He walked out on a weak court in Delhi, and went south.", 0.5, audience("emperor", "noble2", "angry", "wide"), [T("HYDERABAD", 0.88, 0.45), T("NIZAM-UL-MULK", 0.77, 0.36, WHITE, 0.4)]),
    ("The emperor sent Mubariz Khan to replace him. In seventeen twenty-four, at Shakr-Kheda, the Nizam beat him, and killed him.", 0.5, melee(MU, ["noble2", "noble3", "sowar"], light="smoke", horses=4), [T("SHAKR-KHEDA 1724", 0.86, 0.38)]),
    ("A year later he was viceroy of the Deccan, with a new title: Asaf Jah.", 0.5, audience("nawab", "noble", "please", "king"), [T("ASAF JAH", 0.88, 0.5), T("1725", 0.76, 0.42, WHITE, 0.4)]),
    ("Bengal. Murshid Quli Khan became governor in seventeen seventeen. He raised the revenue, and made Bengal the richest province of all.", 0.5, yard(["clerk", "noble3"], ["malabar", "malabar2"], light="late"), [T("BENGAL 1717", 0.88, 0.45), T("MURSHID QULI KHAN", 0.77, 0.34, WHITE, 0.3)]),
    ("In seventeen forty, Alivardi Khan, the deputy governor of Bihar, killed the new Nawab, Sarfaraz Khan, at Gheria, and took Bengal for himself.", 0.5, melee(["sowar", "noble"], ["sowar2", "noble3"], light="dusk", horses=2, elephants=((-7, -3, 0), (4, 27, 180))), [T("GHERIA 1740", 0.88, 0.42), T("ALIVARDI KHAN", 0.77, 0.36, WHITE, 0.4)]),
    ("Awadh. Saadat Khan, also called Burhan-ul-Mulk, was made its governor in seventeen twenty-two.", 0.5, court(("noble3", "talk", "salaam"), ("noble", "point", "talk"), "sultan"), [T("AWADH 1722", 0.88, 0.45), T("SAADAT KHAN", 0.77, 0.38, WHITE, 0.4)]),
    ("Then came Nadir Shah, demanding a huge payment. Saadat Khan killed himself in seventeen thirty-nine. Safdar Jang followed him.", 0.5, audience("nadir", "noble3", "angry", "low", lords=("persian", "persian2"), guard="persian"), [T("1739", 0.88, 0.5), T("SAFDAR JANG", 0.76, 0.38, WHITE, 0.6)]),
    ("But not one of them threw off the emperor's name. They sent him gifts, used his titles, and obeyed nobody. And none could unite India.", 0.5, audience("emperor_w", "noble", "grant", "side", hold="scroll"), [T("LOYAL IN NAME ONLY", 0.86, 0.36)]),
    ("For the exam. Bengal, seventeen seventeen, Murshid Quli Khan. Awadh, seventeen twenty-two, Saadat Khan. Hyderabad, seventeen twenty-four, Nizam-ul-Mulk.", 1.8, march(MU, "spear", flag="mughal", light="dusk", do="march_spear", rows=14, riders=3, build=city), exam("SUCCESSOR STATES", "1717 BENGAL: MURSHID QULI", "1722 AWADH: SAADAT KHAN", "1724 HYDERABAD: NIZAM")),
]
if __name__ == "__main__":
    episode(20, "ep20-regional-states", "Hyderabad, Bengal and Awadh: Governors Who Became Kings", "The three kinds of eighteenth-century states, and how Nizam-ul-Mulk, Murshid Quli Khan and Saadat Khan founded Hyderabad, Bengal and Awadh. For UPSC Prelims and Mains.", SHOTS,
            [BOOK, {"title": "Nizam-ul-Mulk, Asaf Jah I", "url": "https://en.wikipedia.org/wiki/Nizam-ul-Mulk,_Asaf_Jah_I"}, {"title": "Murshid Quli Khan", "url": "https://en.wikipedia.org/wiki/Murshid_Quli_Khan"}, {"title": "Saadat Ali Khan I", "url": "https://en.wikipedia.org/wiki/Saadat_Ali_Khan_I"}], ["Successor states", "Nizam-ul-Mulk", "Murshid Quli Khan", "Saadat Khan", "Awadh", "UPSC Prelims"])
