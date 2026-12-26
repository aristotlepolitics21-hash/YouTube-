"""Episode 10 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

drill = {"type": "scene", "set": "land", "ground": "soil", "light": "day", "build": [["fort", 0, 30, 36, 5.5, "france", "white", 0, None, 2.6], ["palms", 7, -40, 40, 40, 66]],
         "actors": [act("dupleix", 1.9, 3.0, 40, [0, "point", 0.5], [0.5, "talk", 0.6]), act("fr_officer", 2.8, 4.4, 60, [0, "idle", 0.4], hold="sword")],
         "crowds": [{"who": "sepoy_blue", "do": "load", "hold": "musket", "grid": [7, 1, 1.0, 1, -1.2, 8.6], "turn": 90, "spread": 0, "rate": 0.5}, {"who": "whitecoat", "do": "march", "hold": "musket_up", "grid": [5, 3, 1.0, 1.4, -1, 15], "turn": 90, "spread": 0}],
         "camera": cam([0, [3.2, -1.8, 1.7], [-0.4, 9, 1.9]], [1, [2.4, -0.6, 1.7], [-0.4, 10, 2.0]], lens=26)}

SHOTS = [
    ("Sixteen sixty-four. Louis the Fourteenth's minister, Colbert, sets up a French company to trade with the East.", 0.5, council([("fr_officer", "present", "charter"), ("en_blue", "talk", None), ("euro", "idle", None)], [("dupleix", "talk", None)], style="white", arms="france"), [T("FRENCH COMPANY", 0.86, 0.32), T("1664", 0.73, 0.5, WHITE, 0.3)]),
    ("A few years later, Francois Caron opens its first Indian factory, at Surat.", 0.5, rowing([("en_blue", "point", None), ("euro3", "idle", None)], "great", "france", light="late"), [T("SURAT", 0.86, 0.5)]),
    ("Next, a factory at Masulipatnam.", 0.6, yard(("en_blue", "euro3"), ("noble2", "clerk"), flag="france", light="day"), [T("MASULIPATNAM 1669", 0.86, 0.3)]),
    ("In sixteen seventy-three, Sher Khan Lodi granted them a small village by the sea.", 0.5, audience("nawab", "en_blue", "grant", "side", hold="scroll", style="white", more=("euro",)), [T("SHER KHAN LODI", 0.86, 0.34)]),
    ("Francois Martin turned it into a fortified town. He called it Pondicherry.", 0.5, raising("france", ["marine2"], ("france", "white"), "en_blue", light="late"), [T("PONDICHERRY", 0.86, 0.38)]),
    ("In Bengal they got Chandernagore, on the Hooghly.", 0.4, shore([act("en_blue", 0.9, -8.2, 80, [0, "talk", 0.6]), act("noble3", -0.7, -8.2, -80, [0, "present", 0.4], [0.5, "talk", 0.6]), act("clerk", -1.7, -7.6, -70, [0, "read", 0.4], hold="charter")], light="cloud", ships_=[ship("carrack", -8, 34, 80, "france"), ship("great", 18, 52, 85, "france")]), [T("CHANDERNAGORE", 0.86, 0.34)]),
    ("Then the Dutch attacked. In sixteen ninety-three, they took Pondicherry.", 0.6, fight((["nl_guard"], "spear"), (["marine2"], "spear"), ("france", "white"), light="smoke"), [T("1693", 0.86, 0.6)]),
    ("Six years later, after a treaty, the town was French again.", 0.4, raising("france", ["whitecoat"], ("france", "white"), None, light="day", view=1), [T("BACK TO FRANCE", 0.86, 0.34)]),
    ("The company was nearly bankrupt. In seventeen twenty it was rebuilt, and trade took off. Mahe and Karaikal followed.", 0.4, sail("france", ("great", "galleon"), light="cloud"), [T("MAHE · KARAIKAL", 0.86, 0.32)]),
    ("Around seventeen forty-two, a new man took charge. Joseph Francois Dupleix.", 0.5, march(["whitecoat"], "musket_up", officer="dupleix", ground="paving", build=[["town", 0, 34, 70, 8], ["flag", "france", -3.4, 9, 6.5, 1.2]]), [T("DUPLEIX", 0.86, 0.55)]),
    ("He saw what others had missed. India's princes were fighting each other. A few hundred trained men could choose the winner.", 0.4, drill),
    ("The English saw it too. A war was coming.", 2.0, lines("redcoat", ["whitecoat"], far_do="aim", officer="red_officer", volleys=(), ground="grass", light="dusk", view=2), [T("COMPANY 1664", 0.86, 0.23), T("PONDICHERRY 1674", 0.73, 0.23, pop=0.3), T("DUPLEIX 1742", 0.60, 0.23, pop=0.45)]),
]
if __name__ == "__main__":
    episode(10, "ep10-french-dupleix", "Dupleix: The Man Who Saw It First", "The French East India Company from Colbert in 1664 to Surat, Pondicherry, Chandernagore and Governor Dupleix.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "French India", "url": "https://en.wikipedia.org/wiki/French_India"}, {"title": "Francois Martin", "url": "https://heritage.bnf.fr/france-southasia/en/francois-martin"}], ["Dupleix", "Pondicherry", "French East India Company", "Francois Martin", "Chandernagore"])
