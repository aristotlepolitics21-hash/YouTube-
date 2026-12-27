"""Episode 22: economy, society and culture in eighteenth-century India. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-eve"))
from eve import *  # noqa: E402,F403

MU, FARM = ["sowar", "sowar2"], ["malabar", "malabar2", "malabar3"]
city = [["gate", 0, 34, 1.0, 0], ["town", -34, 36, 36, 4], ["town", 34, 36, 36, 4], ["trees", [-13, 24, 1.1]]]
weave = {"type": "scene", "set": "land", "ground": "soil", "light": "late", "build": [["loom", [0.35, 4.6, 194], [-2.5, 7.2, 172], [2.9, 7.8, 200]], ["shed", 0, 12, 15, 6, 3.3, 0, 1], ["bales", -4.6, 9.2, 4, 2, 10], ["palms", [-12, 22, 10], [12, 24, 11]]],
         "actors": [act("malabar", 0.05, 5.85, 194, [0, "present", 0.9]), act("malabar3", -2.65, 8.45, 172, [0, "present", 0.8]), act("malabar2", 2.45, 9.05, 200, [0, "present", 1.0]), act("euro", -1.35, 5.3, -130, [0, "read", 0.4], [0.5, "talk", 0.6])],
         "crowds": [{"who": FARM, "do": "walk", "hold": "sack", "rate": 0.8, "spots": [[-7, 9.6, -84], [7, 10.2, 94], [4, 10.6, 92]], "spread": 0}],
         "camera": cam([0, [2.3, 0.4, 1.9], [-0.2, 5.4, 0.95]], [1, [1.7, 1.0, 1.75], [-0.2, 5.4, 0.95]], lens=27)}
squeeze = {"type": "scene", "set": "land", "ground": "soil", "light": "late", "build": [["huts", [-6, 17, 1.2], [1, 20, 1.3], [7.5, 17, 1.1]], ["sacks", [1.6, 7.3, 0.32], [2.1, 7.9, 0.34], [1.2, 8.1, 0.3]], ["trees", [-13, 24, 1.1]]],
           "actors": [act("noble", 0.95, 5.6, 60, [0, "point", 0.7], [0.5, "talk", 0.9]), act("malabar3", -0.75, 5.7, -70, [0, "present", 0.4], [0.5, "salaam", 0.4])],
           "crowds": [{"who": MU, "do": "march_spear", "hold": "spear", "still": 1, "spots": [[2.5, 6.6, 110], [2.9, 5.2, 90]]}, {"who": FARM, "do": "walk", "hold": "sack", "rate": 0.7, "n": 6, "box": [-6, 2, 9, 14], "turn": -90, "spread": 0}],
           "camera": cam([0, [0.9, 0.2, 1.75], [-0.1, 6.4, 1.25]], [1, [0.4, 1.2, 1.65], [0.0, 6.4, 1.2]], lens=26)}
school = {"type": "scene", "set": "land", "ground": "earth", "light": "day", "build": [["trees", [0.6, 9.5, 1.25], [-14, 24, 1.2], [13, 26, 1.1]], ["huts", [-8, 19, 1.2], [8, 20, 1.3]]],
          "actors": [act("clerk", 0.5, 6.6, 180, [0, "talk", 0.6], [0.5, "point", 0.6]), act("raja", -1.1, 7.0, 170, [0, "read", 0.4], hold="scroll")],
          "crowds": [{"who": FARM, "do": "kneel", "rate": 0.4, "spots": [[-1.5, 4.3, 0], [-0.4, 4.0, 0], [0.8, 4.2, 0], [1.9, 4.5, 10], [-2.1, 5.3, -20], [2.6, 5.5, 25]], "spread": 0}],
          "camera": cam([0, [-1.9, 0.0, 2.0], [0.3, 6.2, 1.2]], [1, [-1.3, 0.8, 1.9], [0.3, 6.2, 1.2]], lens=26)}
sky = {"type": "scene", "set": "land", "ground": "paving", "light": "late", "build": [["yantra", 0.5, 17, 1.0, 28], ["trees", [-16, 34, 1.2], [17, 36, 1.2]]],
       "actors": [act("emperor_w", 0.55, 5.4, 10, [0, "point", 0.5], [0.55, "talk", 0.6]), act("clerk", -0.75, 5.8, -30, [0, "read", 0.4], hold="scroll"), act("noble3", 1.75, 6.2, 30, [0, "talk", 0.5], [0.5, "point", 0.5])],
       "camera": cam([0, [-1.6, 0.2, 1.5], [0.5, 12, 3.6]], [1, [-0.6, 0.9, 1.5], [0.6, 12, 4.2]], lens=25)}

SHOTS = [
    ("The world's gold and silver flowed into India. And the farmer who fed it all went hungry. This is India on the eve of British rule.", 0.5, march(MU + ["noble"], "spear", officer="emperor", light="late", do="march_spear", riders=3, build=city), [T("RICH LAND, POOR FARMER", 0.86, 0.34)]),
    ("Start with farming. The tools were old, the work was hard. The state, the zamindar, the jagirdar and the revenue farmer all took their share first.", 0.5, squeeze, [T("AGRICULTURE", 0.88, 0.42), T("4 SHARES TAKEN", 0.77, 0.36, WHITE, 0.5)]),
    ("But the crafts were the finest in the world. Dacca, Murshidabad, Surat, Ahmedabad and Masulipatnam lived by cloth.", 0.5, weave, [T("TEXTILES", 0.88, 0.45), T("DACCA SURAT AHMEDABAD", 0.77, 0.3, WHITE, 0.4)]),
    ("India sold cotton, silk, indigo, saltpetre and spices. It needed little in return. So buyers paid in silver and gold, and India was called a sink of precious metals.", 0.5, yard(["euro2", "euro"], ["noble", "clerk"], light="late"), [T("SINK OF PRECIOUS METALS", 0.86, 0.3)]),
    ("It built ships too, in Maharashtra, Andhra and Bengal. Even the European companies bought them.", 0.5, sail(None, ("galleon", "great", "carrack"), light="day", view=1), [T("SHIPBUILDING", 0.88, 0.42)]),
    ("Now schools. For Hindus, the pathshala. For Muslims, the maktab. They taught reading, writing and counting.", 0.5, school, [T("PATHSHALA", 0.88, 0.42), T("MAKTAB", 0.77, 0.42, WHITE, 0.4)]),
    ("Higher learning was in tols, or chatuspathis, and in madrasas. Law, logic and literature, but no modern science. That was the weak point.", 0.5, council([("clerk", "read", "scroll"), ("noble3", "talk", None), ("clerk", "read", "scroll")], ["clerk"], view="close", style="white", light="day"), [T("TOLS AND MADRASAS", 0.88, 0.36), T("NO MODERN SCIENCE", 0.77, 0.34, WHITE, 0.6)]),
    ("Society was divided. By caste among Hindus, by race and rank among Muslims. Women faced purdah, sati, child marriage and dowry.", 0.5, court(("noble2", "point", "talk"), ("raja", "talk", "salaam"), None), [T("CASTE AND RANK", 0.88, 0.4)]),
    ("Sawai Jai Singh of Amber tried to bring in widow remarriage, and failed. But he built Jaipur, and five observatories: Delhi, Jaipur, Benares, Mathura and Ujjain.", 0.5, sky, [T("SAWAI JAI SINGH", 0.88, 0.38), T("5 OBSERVATORIES", 0.77, 0.36, WHITE, 0.5)]),
    ("In Lucknow, Asaf-ud-Daula built the Bada Imambara, in seventeen eighty-four. Artists left Delhi for the new courts, and the Kangra and Rajput schools of painting bloomed.", 0.5, audience("nawab", "clerk", "please", "wide", hold="scroll"), [T("BADA IMAMBARA 1784", 0.88, 0.34), T("KANGRA PAINTING", 0.77, 0.36, WHITE, 0.6)]),
    ("Urdu poetry had Mir and Sauda. Punjabi had Waris Shah's Heer Ranjha. Sindhi had Shah Abdul Latif's Risalo.", 0.5, audience("sultan", "noble3", "talk", "low"), [T("MIR AND SAUDA", 0.90, 0.36, pop=0.1), T("WARIS SHAH: HEER", 0.81, 0.32, WHITE, 0.4), T("SHAH LATIF: RISALO", 0.72, 0.32, WHITE, 0.7)]),
    ("For the exam. Strong trade and crafts. Poor farmers. Schools, but no science. Great art, in regional courts. A rich country, with no one to defend it.", 1.8, march(MU, "spear", light="dusk", do="march_spear", rows=14, riders=3, build=city), exam("TRADE: STRONG", "PEASANTS: SQUEEZED", "SCIENCE: MISSING", "ART: REGIONAL COURTS")),
]
if __name__ == "__main__":
    episode(22, "ep22-society-1700s", "India Before British Rule: Economy, Society and Culture", "Farming, textiles, trade, shipbuilding, education, caste, women, Sawai Jai Singh's observatories, the Bada Imambara, painting and poetry in eighteenth-century India. For UPSC Prelims and Mains.", SHOTS,
            [BOOK, {"title": "Jantar Mantar", "url": "https://en.wikipedia.org/wiki/Jantar_Mantar"}, {"title": "Bara Imambara", "url": "https://en.wikipedia.org/wiki/Bara_Imambara"}], ["18th century India", "Jantar Mantar", "Sawai Jai Singh", "Bada Imambara", "Indian textiles", "UPSC Mains"])
