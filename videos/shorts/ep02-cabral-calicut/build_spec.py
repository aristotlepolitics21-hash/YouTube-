"""Writes short.json for Episode 2: Vasco da Gama's return, Cabral at Calicut and da Gama's second voyage."""
import json
from pathlib import Path

GOLD, WHITE = (1, 0.55, 0.06), (1, 1, 1)


def T(text, y, size, color=GOLD, pop=None, x=0, until=1):
    return {"text": text, "at": [x, y], "size": size, "color": color, "pop": pop, **({"until": until} if until < 1 else {})}


def cam(*keys, **kw):
    return {"keys": [list(k) for k in keys], **kw}


BIG = [[-42, -46], [52, -52], [-20, -78], [30, -92], [-66, -92], [74, -26], [-60, -10], [4, -118]]
shots = [
    {"id": "s01", "line": "Two years after welcoming the Portuguese, Calicut is on fire.", "hold": 0.6,
     "sfx": [{"type": "thunder", "at": 0.04, "gain": 0.9}, {"type": "thunder", "at": 0.30, "gain": 0.8}, {"type": "thunder", "at": 0.58, "gain": 0.8}, {"type": "rumble", "at": 0, "gain": 0.6}],
     "visual": {"type": "bombard", "view": "sea", "light": 0.32, "fleet": [[-3, 21, 86], [34, 60, 97], [-44, 64, 80]], "camera": cam((0, [12, 72, 9.0], [2, 0, 6.5]), (1, [9, 62, 8.0], [1, 0, 7.0]), lens=31)}},
    {"id": "s02", "line": "Vasco da Gama goes home with a cargo of pepper, and sells it at a huge profit.", "hold": 0.2,
     "sfx": [{"type": "pop", "at": 0.70}],
     "visual": {"type": "quay", "camera": cam((0, [-1.6, -7.4, 1.75], [0.9, 0.5, 1.95]), (1, [0.2, -6.9, 1.7], [1.1, 0.5, 1.8]), lens=30),
                "texts": [T("HUGE PROFIT", 0.78, 0.34, GOLD, 0.68)]}},
    {"id": "s03", "line": "So, in 1500, Pedro Alvares Cabral sails for India, with a much bigger fleet.", "hold": 0.4,
     "visual": {"type": "voyage", "mood": "fair", "fleet": BIG, "camera": cam((0, [-24, 30, 3.0], [2, -6, 7]), (1, [-20, 34, 13.0], [4, -14, 6.5]), lens=27, shake=0.08, follow=True),
                "texts": [T("1500", 0.80, 0.44, GOLD, 0.12), T("PEDRO ALVARES CABRAL", 0.66, 0.2, WHITE, 0.34)]}},
    {"id": "s04", "line": "In September, he reaches Calicut. The Zamorin lets him open a factory.", "hold": 0.3,
     "visual": {"type": "court", "who": "cabral", "camera": cam((0, [-1.9, 2.6, 1.7], [0.1, 6.6, 1.35]), (1, [-1.45, 3.9, 1.6], [0.1, 7.4, 1.4]), lens=27)}},
    {"id": "s05", "line": "Nothing is made here. In those days, a factory means a trading post, with a warehouse.", "hold": 0.3,
     "visual": {"type": "factory", "mode": "trade", "camera": cam((0, [-2.6, -1.4, 1.55], [0.2, 6.5, 2.0]), (1, [-1.2, 0.3, 1.55], [0.9, 6.5, 1.8]), lens=31),
                "texts": [T("FACTORY =", 0.82, 0.3, WHITE, 0.40), T("TRADING POST", 0.70, 0.32, GOLD, 0.55)]}},
    {"id": "s06", "line": "The Arab traders see a rival. In December, a crowd storms the factory. Dozens of Portuguese are killed.", "hold": 0.4,
     "sfx": [{"type": "rumble", "at": 0, "gain": 0.6}, {"type": "thud", "at": 0.45, "gain": 0.6}],
     "visual": {"type": "factory", "mode": "attack", "camera": cam((0, [2.6, -11.0, 2.7], [0.0, 8, 1.6]), (0.547, [1.6, -7.0, 2.4], [0.0, 9, 1.8]), (0.550, [-3.0, 10.5, 2.35], [0.7, 3.0, 1.35]), (1, [-2.9, 10.0, 2.25], [0.7, 3.0, 1.35]), lens=27),
                "texts": [T("DECEMBER 1500", 0.80, 0.26, GOLD, 0.30)]}},
    {"id": "s07", "line": "Cabral takes revenge. He seizes Arab ships in the harbour, kills hundreds of their crew, and burns the ships.", "hold": 0.4,
     "sfx": [{"type": "thunder", "at": 0.05, "gain": 0.8}, {"type": "thunder", "at": 0.40, "gain": 0.7}, {"type": "thunder", "at": 0.78, "gain": 0.8}, {"type": "rumble", "at": 0, "gain": 0.6}],
     "visual": {"type": "harbour", "camera": cam((0, [-9.5, -9.0, 2.6], [0, 12, 3.6]), (0.52, [-10.5, -6.0, 2.8], [0, 12, 3.8]), (0.523, [13, -7, 3.4], [-1, 18, 5.6]), (1, [9, -10, 4.2], [-1, 18, 6.2]), lens=27)}},
    {"id": "s08", "line": "Then, he turns his cannon on Calicut itself.", "hold": 1.2,
     "sfx": [{"type": "thunder", "at": 0.05, "gain": 0.9}, {"type": "thunder", "at": 0.26, "gain": 0.9}, {"type": "thunder", "at": 0.42, "gain": 0.9}, {"type": "thunder", "at": 0.60, "gain": 0.8}, {"type": "thunder", "at": 0.78, "gain": 0.9}],
     "visual": {"type": "bombard", "view": "beach", "camera": cam((0, [0.4, -21.0, 2.7], [0.2, 10, 4.2]), (1, [-0.2, -22.0, 2.7], [0.0, 10, 4.3]), lens=27)}},
    {"id": "s09", "line": "He finds new allies instead: the rulers of Cochin and Cannanore.", "hold": 0.4,
     "visual": {"type": "meet", "camera": cam((0, [-0.6, -15.4, 2.2], [0.45, -8, 2.6]), (1, [0.5, -14.4, 2.15], [0.65, -8, 2.5]), lens=30),
                "texts": [T("COCHIN", 0.82, 0.32, GOLD, 0.62), T("CANNANORE", 0.70, 0.32, GOLD, 0.80)]}},
    {"id": "s10", "line": "In 1502, Vasco da Gama returns, with warships.", "hold": 0.2,
     "visual": {"type": "voyage", "mood": "fair", "turn": 60, "fleet": BIG[:5], "camera": cam((0, [15, 30, 2.6], [0, 4, 8]), (1, [9, 27, 2.2], [0, 4, 8.5]), lens=28, shake=0.08, follow=True),
                "texts": [T("1502", 0.80, 0.44, GOLD, 0.12)]}},
    {"id": "s11", "line": "He wants the Arab merchants thrown out.", "hold": 0.2,
     "visual": {"type": "court", "act": "demand", "camera": cam((0, [1.7, 7.0, 1.75], [-0.9, 2.6, 1.35]), (1, [1.45, 6.9, 1.7], [-1.0, 2.6, 1.35]), lens=30)}},
    {"id": "s12", "line": "The Zamorin refuses. Now, it is war at sea.", "hold": 0.4,
     "sfx": [{"type": "thud", "at": 0.14, "gain": 0.7}],
     "visual": {"type": "court", "act": "refuse", "camera": cam((0, [0.95, 3.5, 1.65], [0.0, 7.4, 1.4]), (0.45, [0.95, 3.2, 1.65], [0.0, 7.4, 1.4]), (1, [1.1, 1.2, 1.6], [0.1, 7.2, 1.4]), lens=30)}},
    {"id": "s13", "line": "The Portuguese came to trade. Now, they want to rule the sea.", "hold": 1.6,
     "visual": {"type": "voyage", "mood": "sunset", "wreck": [-16, 58], "camera": cam((0, [10, -32, 3.0], [-3, 12, 9]), (1, [4, -38, 6.0], [-5, 12, 10]), lens=30, shake=0.05),
                "texts": [T("1498 Gama at Calicut", 0.84, 0.17, WHITE, 0.20), T("1500 Cabral at Calicut", 0.74, 0.17, WHITE, 0.34), T("1502 Gama returns", 0.64, 0.17, GOLD, 0.48)]}},
]
for s in shots:   # Speko: Azure en-IN Dhruv (MAI-Voice-2.1)
    s["audio"] = f"voice/{s['id']}.wav"

spec = {
    "title": "How Trade Turned to War at Calicut | Modern Indian History Ep. 2", "slug": "ep02-cabral-calicut",
    "description": "Vasco da Gama's rich cargo, Pedro Alvares Cabral's fleet of 1500, the factory at Calicut and the attack on it, the bombardment of Calicut, "
                   "the alliances with Cochin and Cannanore, and da Gama's return. Da Gama's second voyage sailed from Lisbon in 1502; some textbooks give 1501. "
                   "Accounts differ on the number killed on both sides. A dramatised 3D film.",
    "render": {"width": 540, "height": 960, "samples": 12, "fps": 12}, "output_fps": 24,
    "voice": {"piper_voice": "en_US-ryan-high", "length_scale": 1.0, "sentence_silence": 0.25, "pronunciations": {}},
    "music_mood": "epic", "shots": shots,
    "sources": ["https://en.wikipedia.org/wiki/2nd_Portuguese_India_Armada", "https://en.wikipedia.org/wiki/4th_Portuguese_India_Armada_(Gama,_1502)",
                "https://www.worldhistory.org/article/2025/the-portuguese-conquest-of-india/"],
    "tags": ["Pedro Alvares Cabral", "Vasco da Gama", "Zamorin of Calicut", "Portuguese in India", "Modern Indian History", "UPSC history", "SSC history"],
}
Path(__file__).with_name("short.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
