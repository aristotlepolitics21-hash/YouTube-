"""Episode 11 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

escape = {"type": "scene", "set": "land", "ground": "paving", "light": "night", "build": [["fort", 0, 17, 32, 5.5, "france", "white", 0, None, 2.8], ["palms", [-8, 13, 9], [9, 12, 10]], ["goods", ["barrels", 3.6, 7.2, 0], ["crate", 2.7, 8.2, 30]]],
          "actors": [act("malabar", -0.6, 13.5, 180, [0, "walk", 1.0, [0.4, 7.6]], [0.75, "look_out", 0.6]), act("malabar3", 0.4, 15.0, 180, [0, "walk", 1.0, [1.3, 9.0]], [0.8, "idle", 0.5]), act("whitecoat", -4.6, 9.0, 80, [0, "walk", 0.6, [-2.4, 9.2]], [0.6, "idle", 0.3, None, 100], hold="musket_up")],
          "fire": [[-3.8, 12.5, 1.0, 0.7, -1]], "camera": cam([0, [1.6, 0.4, 1.5], [0, 12, 2.0]], [1, [1.9, 1.4, 1.5], [0.2, 11, 1.8]], lens=27)}

SHOTS = [
    ("The seventeen forties. In Europe, Britain and France are at war.", 0.5, lines("redcoat", ["whitecoat"], far_do="aim", officer="red_officer", ground="grass", light="cloud", rows=3), [T("FIRST", 0.88, 0.45), T("CARNATIC WAR", 0.75, 0.4, pop=0.3)]),
    ("In India, their trading posts sit on the same coast. English Madras, and French Pondicherry.", 0.4, raising("france", ["whitecoat"], ("france", "white"), "fr_officer", light="day"), [T("MADRAS", 0.88, 0.32), T("PONDICHERRY", 0.77, 0.32, WHITE, 0.4)]),
    ("In seventeen forty-five, the English navy strikes first, against French ships.", 0.5, seafight("england", "france", light="late", view=1), [T("1745", 0.86, 0.6)]),
    ("Dupleix calls for help. La Bourdonnais sails in from Mauritius with a fleet.", 0.4, sail("france", ("great", "galleon"), light="day", view=0), [T("LA BOURDONNAIS", 0.86, 0.34)]),
    ("In September seventeen forty-six, the French shell Madras until it gives up.", 0.6, fight((["whitecoat"], "musket_up"), (["redcoat"], "musket_up"), ("company", "white"), light="smoke"), [T("MADRAS FALLS", 0.86, 0.36), T("1746", 0.73, 0.45, WHITE, 0.35)]),
    ("That night... no, a few nights later, a young English clerk slips out in disguise. His name is Robert Clive.", 0.5, escape, [T("ROBERT CLIVE", 0.86, 0.38)]),
    ("Anwar-ud-din, the Nawab of the Carnatic, is furious. This war is on his land.", 0.4, audience("nawab", "fr_officer", "angry", "low", style="white"), [T("ANWAR-UD-DIN", 0.86, 0.36)]),
    ("He sends his son Mahfuz Khan, with ten thousand men.", 0.4, march(["sowar", "sowar2"], "spear", do="march_spear", riders=6, light="late", officer="noble2", rows=9, build=[["flag", "mughal", -3.4, 9, 6.5, 1.2], ["palms", 10, -30, 30, 26, 60]]), [T("10,000 MEN", 0.86, 0.45)]),
    ("By the Adyar river, at Saint Thome, about a thousand men face him. A few hundred French, the rest Indian sepoys.", 0.5, lines("whitecoat", ["sowar", "sowar2", "noble2"], volleys=(), far_do="march_spear", far_hold="spear", officer="fr_officer", sepoys="sepoy_blue", light="day", view=1), [T("ADYAR 1746", 0.86, 0.42)]),
    ("Fire. Load. Fire again. The great army breaks, and runs.", 0.7, lines("whitecoat", ["sowar", "sowar2", "noble2"], volleys=(0.03, 0.35, 0.66), officer="fr_officer", sepoys="sepoy_blue", light="smoke", retreat=True, rows=3)),
    ("Every European in India learnt the lesson. A small, drilled force could beat a huge army.", 0.4, march(["sepoy_blue"], "musket_up", officer="fr_officer", light="late", ground="soil")),
    ("Peace in Europe, in seventeen forty-eight, gave Madras back to the English. But nobody forgot.", 1.8, raising("company", ["redcoat"], ("company", "white"), "red_officer", light="dusk", view=1), [T("MADRAS 1746", 0.86, 0.23), T("ADYAR 1746", 0.73, 0.23, pop=0.3), T("PEACE 1748", 0.60, 0.23, pop=0.45)]),
]
SHOTS[5] = ("One night, a young English clerk slips out of the city in disguise. His name is Robert Clive.", *SHOTS[5][1:])
if __name__ == "__main__":
    episode(11, "ep11-first-carnatic-war", "1,000 Men Beat 10,000 at Adyar", "The First Carnatic War: the French take Madras in 1746, Clive escapes, and the battle of Adyar changes Indian warfare.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Battle of Adyar", "url": "https://en.wikipedia.org/wiki/Battle_of_Adyar"}, {"title": "Battle of Madras", "url": "https://en.wikipedia.org/wiki/Battle_of_Madras"}], ["First Carnatic War", "Battle of Adyar", "Dupleix", "Robert Clive", "La Bourdonnais"])
