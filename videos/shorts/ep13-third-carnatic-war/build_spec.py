"""Episode 13 of 'Advent of the Europeans'. Run to write short.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

cart = lines("redcoat", ["whitecoat"], far_do="aim", officer="red_officer", sepoys="sepoy_red", ground="earth", light="smoke", volleys=(0.05, 0.75), build=[["goods", ["barrels", -1.2, 25.5, 0], ["crate", 0.6, 26, 20]], ["palms", 9, -46, 46, 48, 80]])
cart["guns"] = [[-0.6, 24.5, 1.5, 0.02, -0.3, 0.3, 3.6], [-0.4, 25, 2.5, 0.4, 0.2, 0.33, 3.4], [-1.4, 25, 1.6, -0.8, -0.2, 0.36, 3.0]]
cart["fire"] = [[-0.8, 25.5, 0.6, 3.0, 0.31], [1.6, 26.5, 0.4, 2.0, 0.4]]
taken = {"type": "scene", "set": "land", "ground": "earth", "light": "late", "build": [["cannon", [-3.6, 9, 40], [4.4, 10, -60]], ["palms", 8, -36, 36, 34, 60]], "smoke": [[0, 14, 0.6, 9, 11, 4, 1.4, 2]], "fire": [[5.5, 17, 0.4, 1.8, -1]],
         "actors": [act("fr_officer", -0.65, 4.4, -80, [0, "idle", 0.4], [0.3, "present", 0.4], [0.7, "bow", 0.4], hold="sword"), act("red_officer", 0.85, 4.4, 80, [0, "talk", 0.6], [0.5, "present", 0.5])],
         "crowds": [{"who": "redcoat", "do": "idle", "hold": "musket_up", "spots": [[-2.0, 5.6, -100], [-1.2, 6.6, 175], [0.5, 6.7, 180], [1.8, 6.1, 130], [2.7, 5.0, 100], [-2.7, 4.6, -85]]}], "camera": cam([0, [0.7, -1.2, 1.7], [0, 6, 1.5]], [1, [0.2, -0.1, 1.65], [0, 6, 1.45]], lens=28)}
trial = {"type": "scene", "set": "room", "style": "oak", "light": "day", "arms": "france", "build": [["table", 0, 5.2, 0]],
         "actors": [act("jesuit2", -0.9, 6.1, 180, [0, "read", 0.4], hold="charter"), act("dupleix", 0.1, 6.2, 180, [0, "point", 0.6], [0.6, "idle", 0.4]), act("blue_officer", 1.1, 6.1, 180, [0, "idle", 0.4]), act("fr_officer", 0.0, 2.4, 0, [0, "talk", 0.7], [0.55, "idle", 0.4]),
                    act("whitecoat", -1.3, 2.2, 0, [0, "idle", 0.2], hold="musket_up"), act("whitecoat", 1.3, 2.2, 0, [0, "idle", 0.2], hold="musket_up")], "camera": cam([0, [1.0, -2.6, 1.8], [0, 5, 1.5]], [1, [0.5, -1.2, 1.7], [0, 5, 1.45]], lens=26)}

SHOTS = [
    ("Seventeen fifty-six. The Seven Years' War begins, and it soon reaches India.", 0.5, sail("england", ("great", "galleon"), light="grey", view=2), [T("THIRD", 0.88, 0.45), T("CARNATIC WAR", 0.75, 0.4, pop=0.3)]),
    ("The English move first. In seventeen fifty-seven, they capture Chandernagore, the French base in Bengal.", 0.5, fight((["redcoat", "sepoy_red"], "musket_up"), (["whitecoat"], "musket_up"), ("france", "brick"), light="cloud", view=1), [T("CHANDERNAGORE 1757", 0.86, 0.3)]),
    ("In seventeen fifty-eight, a new French commander lands. Count de Lally.", 0.5, shore([act("fr_officer", 0, -7.2, 180, [0, "walk", 0.8, [0, -10.2]], [0.62, "point", 0.5], hold="sword"), act("blue_officer", 1.2, -6.4, 180, [0, "walk", 0.8, [1.2, -9.2]], [0.62, "idle", 0.4])], light="day", ships_=[ship("great", -8, 36, 80, "france"), ship("great", 18, 54, 85, "france")],
        crowds=[{"who": "whitecoat", "do": "idle", "hold": "musket_up", "spots": [[-2.2, -6.6, 180], [-3.1, -6.2, 180], [-1.4, -5.6, 180], [2.5, -6.0, 180], [3.4, -5.6, 180]]}]), [T("COUNT DE LALLY", 0.86, 0.34)]),
    ("He quickly captures Fort Saint David from the English.", 0.5, fight((["whitecoat", "sepoy_blue"], "musket_up"), (["redcoat"], "musket_up"), None, wall="lime", breach=True, light="late"), [T("FORT ST DAVID", 0.86, 0.36)]),
    ("Then he makes a mistake. He calls Bussy, his best general, away from Hyderabad, and loses French power there.", 0.4, march(["sepoy_blue", "whitecoat"], "musket_up", officer="fr_officer", riders=3, light="dusk", view=1)),
    ("At sea, the English navy wears the French fleet down, until it sails away for good.", 0.5, seafight("england", "france", light="cloud", view=0)),
    ("January the twenty-second, seventeen sixty. At Wandiwash, Eyre Coote's redcoats face Lally.", 0.5, lines("redcoat", ["whitecoat"], far_do="aim", volleys=(), officer="red_officer", sepoys="sepoy_red", ground="earth", light="day", rows=3, view=1), [T("WANDIWASH", 0.86, 0.42), T("22 JANUARY 1760", 0.73, 0.32, WHITE, 0.35)]),
    ("An English shot hits a French powder cart. It explodes, and the line is torn open.", 0.7, cart),
    ("Coote charges. The French are broken, and Bussy is taken prisoner.", 0.5, taken),
    ("Next, the English surround Pondicherry. In January seventeen sixty-one, starving, it surrenders.", 0.5, raising("company", ["redcoat", "sepoy_red"], ("company", "white"), "red_officer", light="late"), [T("PONDICHERRY 1761", 0.86, 0.32)]),
    ("In France, Lally was blamed for it all. He was put on trial, and beheaded.", 0.5, trial, [T("LALLY 1766", 0.86, 0.4)]),
    ("The peace of seventeen sixty-three gave France its towns back. But never its army, or its dream.", 1.8, {**raising("france", ["sailor2"], None, None, light="dusk", hoist=(0.0, 0.01), cheer=False, build=[["shed", 0, 14, 15, 6, 3.3, 0, 1]]), "crowds": []}, [T("WANDIWASH 1760", 0.86, 0.23), T("PONDICHERRY 1761", 0.73, 0.23, pop=0.3), T("PEACE OF PARIS 1763", 0.60, 0.23, pop=0.45)]),
]
if __name__ == "__main__":
    episode(13, "ep13-third-carnatic-war", "Wandiwash: The Day France Lost India", "The Third Carnatic War: Lally, Bussy, Eyre Coote, the battle of Wandiwash in 1760 and the fall of Pondicherry in 1761.", SHOTS,
            [{"title": "A Brief History of Modern India (Rajiv Ahir), chapter 3", "url": ""}, {"title": "Battle of Wandiwash", "url": "https://en.wikipedia.org/wiki/Battle_of_Wandiwash"}, {"title": "Comte de Lally", "url": "https://en.wikipedia.org/wiki/Thomas_Arthur,_comte_de_Lally"}], ["Third Carnatic War", "Battle of Wandiwash", "Eyre Coote", "Count de Lally", "Pondicherry"])
