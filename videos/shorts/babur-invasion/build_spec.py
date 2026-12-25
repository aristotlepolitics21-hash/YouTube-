"""Writes short.json for "Babur's invasion of India" (exam-revision Short)."""

import json
from pathlib import Path

GOLD, WHITE = [1.0, 0.55, 0.06], [1.0, 0.95, 0.86]
TEAL, RED, BLUE = [0.05, 0.7, 0.85], [0.9, 0.06, 0.03], [0.02, 0.45, 0.55]
KABUL, LAHORE, PANIPAT = [69.17, 34.53], [74.35, 31.55], [76.97, 29.39]
FERGANA, SAMARKAND = [71.8, 40.4], [66.97, 39.65]
KHYBER = [71.1, 34.1]


def T(text, y, size, color=GOLD, pop=None, x=0):
    return {"text": text, "at": [x, y], "size": size, "color": color, "pop": pop}


def slab(z, year, name, foe, pop):
    return {"z": z, "h": 0.92, "pop": pop, "text": [
        {"t": year, "x": -1.12, "size": 0.5, "color": GOLD},
        {"t": name, "x": -0.38, "z": 0.14, "size": 0.38, "align": "LEFT"},
        {"t": foe, "x": -0.38, "z": -0.23, "size": 0.25, "align": "LEFT", "color": [1, 0.8, 0.55]}]}


HOST = [{"kind": "elephant", "at": [0, 27], "cols": 7, "rows": 1, "gap": 5.0, "move": [[1, 0, -2.5, 0]]},
        {"kind": "foot", "at": [0, 35], "cols": 34, "rows": 7, "gap": 1.25, "flags": 7, "flag_h": 5.5, "move": [[1, 0, -2, 0]]},
        {"kind": "horse", "at": [0, 48], "cols": 22, "rows": 3, "gap": 2.2, "flags": 5, "flag_h": 7}]

shots = [
    {"id": "s01", "line": "In 1526, about twelve thousand men faced an army said to be a hundred thousand strong. The smaller army won.",
     "sfx": [{"type": "rumble", "at": 0.0, "gain": 0.4}],
     "visual": {"type": "battle", "babur": [{"kind": "foot", "at": [0, -1.2], "cols": 9, "rows": 2, "gap": 1.25, "flags": 2}],
                "lodi": HOST, "dust": [{"at": [0, 24], "spread": [16, 3], "n": 14}],
                "camera": {"from": [2.6, -10.5, 4.6], "to": [-1.2, -7.5, 5.4], "target": [0, 14, 2.6], "lens": 32},
                "texts": [T("12,000", 0.72, 0.42, TEAL, 0.14), T("vs 100,000", 0.52, 0.34, RED, 0.45)]}},
    {"id": "s02", "line": "Babur was a prince from Fergana. He lost Samarkand, then captured Kabul in 1504.",
     "visual": {"type": "map", "realms": {"babur": {"at": 0.62, "color": BLUE}},
                "places": [{"name": "FERGANA", "at": FERGANA, "size": 0.62, "pop": 0.12, "color": TEAL},
                           {"name": "SAMARKAND", "at": SAMARKAND, "size": 0.55, "pop": 0.38, "off": [0.3, 0]},
                           {"name": "KABUL 1504", "at": KABUL, "size": 0.68, "pop": 0.62, "color": GOLD}],
                "routes": [{"via": [FERGANA, SAMARKAND], "draw": [0.2, 0.38], "color": TEAL},
                           {"via": [SAMARKAND, [67.2, 37.0], [68.6, 35.7], KABUL], "draw": [0.45, 0.66]}],
                "camera": {"from": [70.5, 27.0, 11.5], "to": [70.0, 25.6, 11.0], "target": [69.6, 37.2], "target_to": [69.6, 35.6], "lens": 42}}},
    {"id": "s03", "line": "Daulat Khan Lodi, governor of Punjab, invited him to attack Ibrahim Lodi, the Sultan of Delhi.",
     "visual": {"type": "map", "realms": {"babur": {"color": BLUE}, "lodi": {"at": 0.05, "color": [0.6, 0.05, 0.03]}},
                "places": [{"name": "KABUL", "at": KABUL, "size": 0.6, "color": TEAL},
                           {"name": "LAHORE", "at": LAHORE, "size": 0.55, "pop": 0.15},
                           {"name": "PANIPAT", "at": PANIPAT, "size": 0.66, "pop": 0.75, "color": GOLD}],
                "routes": [{"via": [KABUL, KHYBER, [73.0, 33.0], LAHORE, [75.8, 30.8], PANIPAT], "draw": [0.3, 0.78]}],
                "camera": {"from": [73.2, 17.8, 15.2], "to": [73.3, 17.6, 14.6], "target": [73.3, 30.4], "target_to": [73.4, 29.9], "lens": 42}}},
    {"id": "s04", "line": "They met on 21 April 1526, in the First Battle of Panipat.",
     "sfx": [{"type": "thud", "at": 0.3}],
     "visual": {"type": "battle", "carts": {"n": 7, "gap": 4.6, "y": 0},
                "babur": [{"kind": "horse", "at": [-11, -7], "cols": 4, "rows": 3, "gap": 2.4, "flags": 1},
                          {"kind": "horse", "at": [11, -7], "cols": 4, "rows": 3, "gap": 2.4, "flags": 1},
                          {"kind": "foot", "at": [0, -6.5], "cols": 9, "rows": 3, "gap": 1.3, "flags": 2}],
                "lodi": HOST, "dust": [{"at": [0, 22], "spread": [16, 3], "n": 12}],
                "camera": {"from": [-17, -20, 15], "to": [-11, -22, 13], "target": [0, 12, 0], "lens": 33},
                "texts": [T("PANIPAT", 0.74, 0.44, GOLD, 0.3), T("21 APRIL 1526", 0.57, 0.25, WHITE, 0.42)]}},
    {"id": "s05", "line": "Babur tied carts together to shield his guns. This is the Araba tactic.",
     "sfx": [{"type": "pop", "at": 0.6}],
     "visual": {"type": "battle", "carts": {"n": 5, "gap": 4.6, "y": 0},
                "lodi": [{"kind": "elephant", "at": [6, 30], "cols": 8, "rows": 1, "gap": 5},
                         {"kind": "foot", "at": [8, 37], "cols": 34, "rows": 4, "gap": 1.4, "flags": 5, "flag_h": 5.5}],
                "camera": {"from": [-5.6, -6.8, 3.7], "to": [-3.4, -6.6, 3.3], "target": [0.6, 0.6, 1.5], "lens": 28},
                "texts": [T("ARABA", 0.74, 0.5, GOLD, 0.6), T("CARTS + CANNON", 0.57, 0.23, WHITE, 0.68)]}},
    {"id": "s06", "line": "Then his cavalry swung around both flanks. This is the Tulughma.",
     "sfx": [{"type": "rumble", "at": 0.05, "gain": 0.4}],
     "visual": {"type": "battle", "sun": [0.55, 0.3, -0.7], "grass": 0, "carts": {"n": 5, "gap": 4.6, "y": 0},
                "babur": [{"kind": "foot", "at": [0, -5], "cols": 12, "rows": 3, "gap": 1.4}],
                "lodi": [{"kind": "elephant", "at": [0, 11], "cols": 4, "rows": 1, "gap": 4.2},
                         {"kind": "foot", "at": [0, 17], "cols": 13, "rows": 5, "gap": 1.4}],
                "sweeps": [{"path": [[-9, -14], [-14.5, -4], [-16, 10], [-13, 23], [-5, 25]], "n": 14},
                           {"path": [[9, -14], [14.5, -4], [16, 10], [13, 23], [5, 25]], "n": 14}],
                "camera": {"from": [0, -22, 56], "to": [0, -17, 60], "target": [0, 4.5, 0], "lens": 34},
                "texts": [T("TULUGHMA", 0.84, 0.36, GOLD, 0.55), T("FLANK ATTACK", 0.72, 0.22, WHITE, 0.63)]}},
    {"id": "s07", "line": "Cannon fire broke the charge. Ibrahim Lodi was killed, and Mughal rule began in India.",
     "sfx": [{"type": "thunder", "at": 0.08, "gain": 0.7}, {"type": "thunder", "at": 0.3, "gain": 0.7}, {"type": "thud", "at": 0.16}],
     "visual": {"type": "battle", "carts": {"n": 5, "gap": 4.6, "y": 0, "fire": [0.3, 0.08, 0.16, 0.36]},
                "lodi": [{"kind": "elephant", "at": [-5, 15], "cols": 1, "rows": 1, "move": [[0.15, 0, -1, 0], [0.45, -1, 0, 80], [1, -7, 6, 110]]},
                         {"kind": "elephant", "at": [1.5, 14], "cols": 1, "rows": 1, "move": [[0.12, 0, -1, 0], [0.5, 1, 0.5, -90], [1, 6, 7, -130]]},
                         {"kind": "elephant", "at": [8, 17], "cols": 1, "rows": 1, "move": [[0.3, 0, -1.5, 0], [0.6, 1, 0, -90], [1, 6, 5, -120]]},
                         {"kind": "foot", "at": [0, 27], "cols": 22, "rows": 5, "gap": 1.4, "flags": 5, "flag_h": 5.5}],
                "dust": [{"at": [0, 15], "spread": [9, 3], "n": 10}],
                "camera": {"from": [5.6, -6.8, 4.3], "to": [3.6, -8.0, 5.2], "target": [0, 6, 1.6], "lens": 30},
                "texts": [T("MUGHAL RULE", 0.74, 0.32, GOLD, 0.68), T("BEGINS", 0.6, 0.32, GOLD, 0.72)]}},
    {"id": "s08", "line": "Three more victories followed. Khanwa in 1527, against Rana Sanga. Chanderi in 1528, against Medini Rai. "
                          "And Ghaghra in 1529, against the Afghans.",
     "sfx": [{"type": "pop", "at": 0.16}, {"type": "pop", "at": 0.44}, {"type": "pop", "at": 0.71}],
     "visual": {"type": "map", "realms": {"lodi": {"color": BLUE}},
                "places": [{"name": "PANIPAT 1526", "at": PANIPAT, "size": 0.48, "color": WHITE},
                           {"name": "KHANWA 1527", "at": [77.54, 27.03], "size": 0.52, "pop": 0.16, "color": GOLD, "off": [-0.5, 0]},
                           {"name": "CHANDERI 1528", "at": [78.13, 24.71], "size": 0.52, "pop": 0.44, "color": GOLD},
                           {"name": "GHAGHRA 1529", "at": [84.3, 26.0], "size": 0.52, "pop": 0.71, "color": GOLD, "off": [-0.5, 0.2]}],
                "camera": {"from": [80.3, 13.6, 14.6], "to": [80.7, 14.0, 14.0], "target": [80.4, 25.6], "lens": 42}}},
    {"id": "s09", "line": "Remember the order. Panipat. Khanwa. Chanderi. Ghaghra.",
     "sfx": [{"type": "pop", "at": a} for a in (0.25, 0.44, 0.63, 0.84)],
     "visual": {"type": "slabs", "texts": [T("BABUR'S 4 BATTLES", 0.8, 0.2, WHITE)],
                "slabs": [slab(2.55, "1526", "PANIPAT", "vs Ibrahim Lodi", 0.24), slab(1.5, "1527", "KHANWA", "vs Rana Sanga", 0.43),
                          slab(0.45, "1528", "CHANDERI", "vs Medini Rai", 0.62), slab(-0.6, "1529", "GHAGHRA", "vs Afghans", 0.83)]}},
    {"id": "s10", "line": "Quick question. In which language did Babur write his memoirs? The answer: Chagatai Turkish.",
     "hold": 0.8, "sfx": [{"type": "chime", "at": 0.7}],
     "visual": {"type": "slabs", "slab_color": [0.03, 0.09, 0.10], "texts": [T("EXAM QUESTION", 0.8, 0.24, GOLD)],
                "slabs": [{"z": 2.0, "h": 1.5, "pop": 0.05, "text": [{"t": "BABURNAMA", "z": 0.3, "size": 0.5}, {"t": "Original language?", "z": -0.3, "size": 0.3, "color": [1, 0.8, 0.55]}]},
                          {"z": 0.2, "h": 1.3, "pop": 0.7, "text": [{"t": "CHAGATAI", "z": 0.24, "size": 0.46, "color": GOLD}, {"t": "TURKISH", "z": -0.26, "size": 0.46, "color": GOLD}]}]}},
]

for s in shots:  # Speko: Azure en-IN Dhruv (MAI-Voice-2.1)
    s["audio"] = f"voice/{s['id']}.wav"

spec = {
    "title": "Babur's Invasion of India in 60 Seconds | First Battle of Panipat 1526", "slug": "babur-invasion",
    "description": "Quick exam revision: how Babur won the First Battle of Panipat, the Araba and Tulughma tactics, and his four battles in order. "
                   "Map borders are approximate. Army sizes are traditional estimates and sources differ.",
    "render": {"width": 540, "height": 960, "samples": 12, "fps": 12}, "output_fps": 24,
    "voice": {"piper_voice": "en_US-ryan-high", "length_scale": 1.0, "sentence_silence": 0.25,
              "pronunciations": {"Babur": "Bahbur", "Araba": "Uh-rah-bah", "Tulughma": "[[tʊlˈʊɡmə]]", "Khanwa": "[[kˈɑːnwə]]",
                                 "Ghaghra": "[[ɡˈɑːɡɹə]]", "Chanderi": "[[tʃəndˈɛɹi]]", "Chagatai": "Chah-guh-tie", "Daulat": "Dow-lut",
                                 "Panipat": "Pah-nee-put", "1504": "fifteen oh four", "1526": "fifteen twenty-six",
                                 "1527": "fifteen twenty-seven", "1528": "fifteen twenty-eight", "1529": "fifteen twenty-nine"}},
    "music_mood": "reflective", "shots": shots,
    "sources": ["https://digital.nios.ac.in/content/375en/7.pdf", "https://en.wikipedia.org/wiki/First_Battle_of_Panipat",
                "https://en.wikipedia.org/wiki/Battle_of_Khanwa", "https://en.wikipedia.org/wiki/Battle_of_Ghaghra",
                "https://en.wikipedia.org/wiki/Baburnama"],
    "tags": ["Babur", "First Battle of Panipat", "Mughal Empire", "UPSC history", "SSC history", "medieval Indian history"],
}
Path(__file__).with_name("short.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
