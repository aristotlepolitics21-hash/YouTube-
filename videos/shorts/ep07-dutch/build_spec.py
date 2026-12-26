"""Episode 7 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

amboyna = {"type": "scene", "set": "land", "ground": "earth", "light": "grey", "build": [["fort", 0, 24, 32, 5.5, "dutch", "white", 0, None, 2.6], ["palms", 9, -38, 38, 32, 60]],
           "actors": [act("nl_black", 1.7, 5.4, 120, [0, "read", 0.4], [0.55, "point", 0.5], hold="charter")],
           "crowds": [{"who": ["en_brown", "en_grey", "en_sailor"], "do": "walk", "rate": 0.55, "grid": [1, 5, 1, 1.5, -0.4, 11], "turn": 180, "spread": 3}, {"who": "nl_guard", "do": "march_spear", "hold": "spear", "rate": 0.55, "spots": [[-1.7, 10.4, 180], [0.9, 10.0, 180], [-1.7, 7.2, 180], [0.9, 7.0, 180]]}],
           "camera": cam([0, [1.8, -1.6, 1.6], [-0.2, 12, 2.4]], [1, [2.0, -2.0, 1.6], [-0.3, 11, 2.3]], lens=26)}
isles = shore([act("nl_orange", -0.5, -8.4, -60, [0, "talk", 0.6], [0.55, "point", 0.6]), act("malabar2", 0.9, -8.3, 70, [0, "present", 0.4]), act("nl_guard", -1.6, -7.8, -80, [0, "idle", 0.3], hold="spear")], light="day", ships_=[ship("great", -9, 34, 80, "dutch"), ship("galleon", 18, 48, 85, "dutch")],
              build=[["sacks", [0.2, -9.6, 0.34], [1.3, -9.5, 0.32, "ginger"]]], crowds=[{"who": ["malabar", "malabar3"], "do": "walk", "hold": "sack", "spots": [[2.6, -7, 10], [3.4, -8.6, 8], [-3.4, -8.0, -8]]}])

SHOTS = [
    ("Sixteen oh two. Dutch merchants pool their money, and form one giant company.", 0.5, council([("nl_black", "read", "scroll"), ("nl_orange", "talk", None, "point"), ("nl_blue", "idle", None)], [("nl_black", "talk", None), ("nl_blue", "idle", None)], arms="dutch"), [T("DUTCH COMPANY", 0.86, 0.32), T("1602", 0.73, 0.5, WHITE, 0.3)]),
    ("It could make war, sign treaties, and build forts, like a country of its own.", 0.4, march(["nl_guard"], "spear", do="march_spear", officer="nl_orange", ground="paving", light="day", build=[["town", 0, 36, 70, 8, "brick"], ["flag", "dutch", -3.4, 9, 6.5, 1.2]])),
    ("In sixteen oh five, the Dutch opened their first Indian factory, at Masulipatnam.", 0.5, yard(("nl_black", "nl_blue"), ("clerk", "noble"), flag="dutch", light="late"), [T("MASULIPATNAM", 0.86, 0.36), T("1605", 0.73, 0.5, WHITE, 0.3)]),
    ("Then came Pulicat, Surat, Nagapatam, and Cochin, which they took from the Portuguese.", 0.5, raising("dutch", ["nl_guard"], ("dutch", "white"), "nl_orange", light="day"), [T("PULICAT · SURAT", 0.86, 0.32), T("COCHIN 1663", 0.74, 0.32, WHITE, 0.4)]),
    ("They bought cotton, indigo, silk, saltpetre and opium. And they made huge profits.", 0.4, yard(("nl_blue", "nl_black"), ("malabar", "malabar2"), light="day", ground="paving", view=1, build=[["bales", -3.6, 8.2, 4, 3, 0]])),
    ("But their hearts were in Indonesia, the islands where the spices grew.", 0.5, isles, [T("SPICE ISLANDS", 0.86, 0.36)]),
    ("There they wanted no rivals. In sixteen twenty-three, at Amboyna, they put ten Englishmen to death.", 0.7, amboyna, [T("AMBOYNA 1623", 0.86, 0.36)]),
    ("Years of fighting followed, on sea and on land.", 0.4, seafight("dutch", "england", light="cloud", view=1)),
    ("In sixteen sixty-seven, they struck a deal. Indonesia for the Dutch. India for the English.", 0.5, council([("nl_black", "present", "charter"), ("nl_orange", "talk", None)], [("en_red", "talk", None, "present"), ("en_grey", "read", "charter")], view="close"), [T("DEAL OF 1667", 0.86, 0.38)]),
    ("But in seventeen fifty-nine, Dutch warships sailed up the Hooghly to challenge the English in Bengal.", 0.4, sail("dutch", ("great", "galleon"), light="grey", wave=0.4, view=1), [T("BENGAL 1759", 0.86, 0.4)]),
    ("At Bidara, English muskets cut them down.", 0.7, lines("redcoat", ["dutchcoat"], far_do="aim", officer="red_officer", sepoys="sepoy_red", ground="grass", light="grey"), [T("BIDARA 1759", 0.86, 0.4)]),
    ("Dutch power in India was finished.", 2.2, {**raising("dutch", ["nl_guard"], None, None, light="dusk", hoist=(0.0, 0.01), cheer=False, build=[["shed", 0, 14, 15, 6, 3.3, 0, 0], ["goods", ["crate", -2.6, 7.4, 20], ["barrels", 3.0, 8.4, 0]]]), "crowds": []}, [T("MASULIPATNAM 1605", 0.86, 0.23), T("AMBOYNA 1623", 0.73, 0.23, pop=0.3), T("BIDARA 1759", 0.60, 0.23, pop=0.45)]),
]
if __name__ == "__main__":
    episode(7, "ep07-dutch", "The Dutch Who Chose Spices Over India", "The Dutch East India Company in India: Masulipatnam, Pulicat, Cochin, Amboyna in 1623, and defeat at Bidara in 1759.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Battle of Chinsurah", "url": "https://en.wikipedia.org/wiki/Battle_of_Chinsurah"}, {"title": "Dutch India", "url": "https://en.wikipedia.org/wiki/Dutch_India"}], ["Dutch East India Company", "VOC", "Amboyna", "Battle of Bidara", "Pulicat"])
