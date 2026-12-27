"""Episode 18: the last Mughal emperors, 1748-1862. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-eve"))
from eve import *  # noqa: E402,F403

city = [["gate", 0, 34, 1.0, 0], ["town", -34, 36, 36, 4], ["town", 34, 36, 36, 4], ["trees", [-13, 24, 1.1]]]
deed = audience("emperor", "red_officer", "grant", "side", hold="charter", guard="sepoy_red")

SHOTS = [
    ("September, eighteen fifty-seven. British soldiers take an old man prisoner in Delhi. He is the last Mughal emperor. How did it come to this?", 0.5, seized("emperor_w", "redcoat57", do="march", hold="musket_up"), [T("THE LAST MUGHAL", 0.88, 0.42), T("1857", 0.76, 0.5, WHITE, 0.4)]),
    ("After Muhammad Shah came Ahmad Shah, in seventeen forty-eight. His wazir, Imad-ul-Mulk, had him blinded, and put Alamgir the Second on the throne.", 0.5, court(("noble2", "point", "talk"), ("noble3", "talk", "bow"), "emperor"), [T("AHMAD SHAH", 0.88, 0.42), T("1748-54", 0.77, 0.42, WHITE, 0.3)]),
    ("In Alamgir the Second's time, the English won Plassey, in seventeen fifty-seven. Then the same wazir had him murdered.", 0.5, lines("redcoat", ["sowar", "sowar2", "noble2"], officer="red_officer", light="smoke"), [T("ALAMGIR II", 0.88, 0.45), T("PLASSEY 1757", 0.77, 0.4, WHITE, 0.4)]),
    ("Next, Shah Alam the Second. In seventeen sixty-four, he joined Mir Qasim and the Nawab of Awadh against the Company, at Buxar. They lost.", 0.5, melee(["redcoat", "sepoy_red"], ["sowar", "sowar2", "noble"], ah="musket", horses=3, light="cloud"), [T("SHAH ALAM II", 0.88, 0.42), T("BUXAR 1764", 0.77, 0.42, WHITE, 0.4)]),
    ("Seventeen sixty-five, the Treaty of Allahabad. He signs away the Diwani, the right to collect the revenue of Bengal, Bihar and Orissa.", 0.6, deed, [T("DIWANI 1765", 0.88, 0.45), T("BENGAL BIHAR ORISSA", 0.77, 0.32, WHITE, 0.4)]),
    ("In seventeen seventy-two, the Marathas bring him home to Delhi.", 0.5, march(["maratha", "maratha2"], "spear", flag="maratha", officer="emperor", light="late", do="march_spear", riders=3, build=city), [T("DELHI 1772", 0.86, 0.45)]),
    ("In eighteen hundred and three, the English defeat Scindia and take Delhi. From now on, the emperor lives on a British pension.", 0.5, march(["redcoat19", "sepoy19"], "musket_up", flag="company", officer="red_officer19", light="cloud", build=city, view=1), [T("1803", 0.88, 0.6), T("A PENSIONER", 0.75, 0.4, WHITE, 0.5)]),
    ("Akbar the Second gave Ram Mohan Roy the title of Raja, and sent him to England to ask for a bigger pension.", 0.5, audience("emperor_w", "clerk", "grant", "low", hold="scroll"), [T("AKBAR II", 0.88, 0.45), T("RAJA RAM MOHAN ROY", 0.77, 0.32, WHITE, 0.4)]),
    ("In eighteen thirty-five, the Company took the Mughal emperor's name off its coins.", 0.5, council([("gentleman", "read", "scroll"), ("red_officer19", "talk", None), ("gentleman2", "point", None)], ["clerk"], view="close"), [T("COINS 1835", 0.86, 0.45)]),
    ("Then May, eighteen fifty-seven. Rebel sepoys reach Delhi, and proclaim old Bahadur Shah Zafar the Emperor of India.", 0.5, march(["sepoy19", "sowar", "sepoy19"], "musket_up", light="late", riders=3, build=city), [T("BAHADUR SHAH ZAFAR", 0.86, 0.34)]),
    ("Delhi fell in September. Zafar was exiled to Rangoon, and died there in eighteen sixty-two.", 0.6, rowing([("emperor_w", "idle", None), ("redcoat57", "idle", None)], "great", None, light="dusk", away=True, row="en_sailor", escort=(("redcoat57", "idle", None),)), [T("RANGOON", 0.88, 0.5), T("1862", 0.76, 0.45, WHITE, 0.4)]),
    ("For the exam. Alamgir the Second, Plassey. Shah Alam the Second, Panipat, Buxar and the Diwani. Akbar the Second, Ram Mohan Roy. Zafar, eighteen fifty-seven.", 1.8, march(["sowar", "sowar2"], "spear", light="dusk", do="march_spear", rows=15, riders=3, build=city), exam("ALAMGIR II: PLASSEY", "SHAH ALAM II: BUXAR", "AKBAR II: RAM MOHAN ROY", "ZAFAR: 1857")),
]
if __name__ == "__main__":
    episode(18, "ep18-last-mughals", "The Last Mughal Emperors: From Throne to Exile", "Ahmad Shah, Alamgir II, Shah Alam II, Akbar II and Bahadur Shah Zafar, matched to Plassey, Buxar, the Diwani, Ram Mohan Roy and 1857. For UPSC Prelims and Mains.", SHOTS,
            [BOOK, {"title": "Shah Alam II", "url": "https://en.wikipedia.org/wiki/Shah_Alam_II"}, {"title": "Bahadur Shah Zafar", "url": "https://en.wikipedia.org/wiki/Bahadur_Shah_Zafar"}], ["Bahadur Shah Zafar", "Shah Alam II", "Battle of Buxar", "Diwani of Bengal", "Later Mughals", "UPSC Prelims"])
