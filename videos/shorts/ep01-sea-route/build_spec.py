"""Writes short.json for Episode 1, "The Sea Route to India" (motion film, 1453-1498)."""

import json
from pathlib import Path

GOLD, WHITE = [1.0, 0.55, 0.06], [1.0, 0.95, 0.86]


def T(text, y, size, color=GOLD, pop=None, x=0, until=1):
    return {"text": text, "at": [x, y], "size": size, "color": color, "pop": pop, **({"until": until} if until < 1 else {})}


def cam(*keys, lens=30, **k):
    return {"keys": [list(q) for q in keys], "lens": lens, **k}


CREW = [(-1.5, -1.0, 20, "haul"), (1.6, 0.4, -20, "haul"), (-1.2, 2.2, 10, "haul"), (1.3, 3.0, -10, "idle"), (0.2, -2.2, 0, "haul"), (-0.4, 4.4, 0, "idle")]

shots = [
    {"id": "s01", "line": "For a handful of pepper, men sailed into this.", "hold": 0.9,
     "sfx": [{"type": "thunder", "at": 0.2, "gain": 0.9}, {"type": "thunder", "at": 0.6, "gain": 0.8}, {"type": "rumble", "at": 0.0, "gain": 0.7}],
     "visual": {"type": "voyage", "mood": "storm", "wave": 4.4, "chop": 0.7, "flash": 0.35, "camera": cam((0, [-14, 27, 7.0], [0, 3, 6.0]), (1, [-9, 23, 6.2], [0, 3, 7.0]), lens=30, shake=0.25, roll=4, follow=True)}},
    {"id": "s02", "line": "1453. The Ottoman Turks storm Constantinople.", "hold": 0.9,
     "sfx": [{"type": "thunder", "at": 0.05, "gain": 0.8}, {"type": "thunder", "at": 0.29, "gain": 0.8}, {"type": "thunder", "at": 0.49, "gain": 0.7}, {"type": "rumble", "at": 0, "gain": 0.5}],
     "visual": {"type": "siege", "camera": cam((0, [-3.6, -9.5, 1.9], [0, 16, 4.0]), (1, [0.4, -5.5, 2.3], [1.5, 26, 4.6]), lens=27),
                "texts": [T("1453", 0.76, 0.5, GOLD, 0.1), T("CONSTANTINOPLE FALLS", 0.60, 0.2, WHITE, 0.5)]}},
    {"id": "s03", "line": "Now, the old roads to India run through Arab and Turkish hands.", "hold": 0.3,
     "visual": {"type": "caravan", "camera": cam((0, [14.2, 1.9, 1.25], [2.0, 6.0, 1.75]), (1, [16.0, 1.6, 1.5], [5.0, 6.0, 1.8]), lens=30)}},
    {"id": "s04", "line": "Every middleman adds his price. In Europe, the same pepper can cost ten times more.", "hold": 0.4,
     "sfx": [{"type": "pop", "at": 0.62}],
     "visual": {"type": "market", "camera": cam((0, [2.2, -2.7, 1.8], [0.0, 1.2, 1.2]), (0.50, [1.7, -2.4, 1.72], [0.0, 1.2, 1.25]), (0.503, [-1.5, 0.35, 1.62], [0.75, -0.55, 1.42]), (1, [-1.35, 0.55, 1.66], [0.72, -0.5, 1.45]), lens=30),
                "texts": [T("10x THE PRICE", 0.76, 0.3, GOLD, 0.62)]}},
    {"id": "s05", "line": "So Prince Henry of Portugal looks to the sea. Could a ship reach India directly? He dies before anyone finds the way.", "hold": 0.3,
     "visual": {"type": "cape", "dusk": 0.66, "camera": cam((0, [-2.6, -3.0, 26.0], [0.9, 5, 24.9]), (0.655, [-2.0, -1.9, 25.8], [1.1, 5, 24.9]), (0.6555, [-3.5, -6.5, 26.6], [0, 30, 23.2]), (1, [-2.5, -4.5, 26.3], [0, 30, 23.0]), lens=27),
                "texts": [T("HENRY THE NAVIGATOR", 0.78, 0.2, GOLD, 0.08, until=0.655)]}},
    {"id": "s06", "line": "In 1487, Bartholomew Dias sails out. A storm drives him around the tip of Africa.", "hold": 0.5,
     "sfx": [{"type": "thunder", "at": 0.33, "gain": 0.8}, {"type": "thunder", "at": 0.74, "gain": 0.9}, {"type": "rumble", "at": 0, "gain": 0.7}],
     "visual": {"type": "voyage", "mood": "storm", "seed": 9, "start": 3.0, "bolts": [0.33, 0.74],
                "camera": cam((0, [19, -10, 6.5], [0, 2, 6.0]), (1, [16, 16, 5.0], [0, 2, 6.5]), lens=29, shake=0.25, roll=-4, follow=True),
                "texts": [T("1487", 0.78, 0.44, GOLD, 0.08), T("BARTHOLOMEW DIAS", 0.64, 0.2, WHITE, 0.24)]}},
    {"id": "s07", "line": "The Cape of Good Hope! The way to India is open.", "hold": 0.2,
     "sfx": [{"type": "chime", "at": 0.05}],
     "visual": {"type": "deck", "who": "dias", "lead": [-1.7, 7.8], "lead_turn": -10, "lead_swing": -28, "sighted": 0.10, "crew": CREW, "land": [-60, -420], "turn": 180,
                "camera": cam((0, [-1.5, 11.4, 6.6], [-0.4, 5, 5.7]), (1, [-1.6, 10.7, 6.4], [-0.5, 5, 5.9]), lens=26)}},
    {"id": "s08", "line": "Ten years later, in 1497, Vasco da Gama follows with his fleet.", "hold": 0.5,
     "visual": {"type": "voyage", "mood": "fair", "camera": cam((0, [-19, 24, 2.2], [0, 6, 7.5]), (1, [-13, 26, 5.0], [2, 6, 8.5]), lens=29, shake=0.08, follow=True),
                "texts": [T("1497", 0.80, 0.44, GOLD, 0.2), T("VASCO DA GAMA", 0.66, 0.22, WHITE, 0.45)]}},
    {"id": "s09", "line": "Nearly eleven months at sea. And then... land!", "hold": 0.6,
     "sfx": [{"type": "chime", "at": 0.68}],
     "visual": {"type": "deck", "who": "gama", "lead": [-0.6, 8.0], "lead_turn": 0, "lookout": [0.3, 10.2], "sighted": 0.62, "crew": CREW, "turn": 180, "land": [0, 420],
                "camera": cam((0, [2.6, 13.6, 13.2], [0.3, 9.8, 12.3]), (0.60, [2.0, 12.9, 13.0], [0.3, 9.8, 12.4]), (0.603, [2.3, 7.9, 13.5], [-0.35, 12.5, 12.6]), (1, [2.1, 8.2, 13.5], [-0.3, 12.5, 12.7]), lens=26)}},
    {"id": "s10", "line": "May 1498. The Portuguese reach Calicut, on the coast of India.", "hold": 0.6,
     "visual": {"type": "landing", "camera": cam((0, [-0.5, -14.0, 3.0], [0.5, 10, 1.0]), (1, [0.1, -12.7, 2.6], [0.7, 10, 1.0]), lens=30),
                "texts": [T("CALICUT", 0.80, 0.4, GOLD, 0.35), T("MAY 1498", 0.66, 0.24, WHITE, 0.08)]}},
    {"id": "s11", "line": "Its ruler, the Zamorin, welcomes them. The Arab traders do not.", "hold": 0.6,
     "visual": {"type": "court", "camera": cam((0, [1.35, 1.6, 1.75], [0.0, 7.2, 1.3]), (0.56, [1.05, 3.0, 1.65], [0.0, 7.3, 1.3]), (0.563, [-0.9, 1.3, 1.6], [-2.8, -1.1, 1.45]), (1, [-1.15, 0.95, 1.6], [-2.8, -1.1, 1.48]), lens=28),
                "texts": [T("THE ZAMORIN", 0.80, 0.28, GOLD, 0.1, until=0.56)]}},
    {"id": "s12", "line": "The sea route is open. And India will never be the same.", "hold": 1.4,
     "visual": {"type": "voyage", "mood": "sunset", "camera": cam((0, [6, -34, 3.0], [-2, 10, 9]), (1, [2, -40, 7.0], [-4, 10, 10]), lens=30, shake=0.05),
                "texts": [T("1453 Constantinople", 0.84, 0.17, WHITE, 0.22), T("1488 Dias at the Cape", 0.74, 0.17, WHITE, 0.36), T("1498 Gama at Calicut", 0.64, 0.17, GOLD, 0.5)]}},
]
for s in shots:   # Speko: Azure en-IN Dhruv (MAI-Voice-2.1)
    s["audio"] = f"voice/{s['id']}.wav"

spec = {
    "title": "The Sea Route to India | Modern Indian History Ep. 1", "slug": "ep01-sea-route",
    "description": "How Europe found the sea route to India: the fall of Constantinople (1453), Prince Henry the Navigator, Bartholomew Dias, "
                   "and Vasco da Gama's landing at Calicut in May 1498. Dias set out in 1487 and rounded the Cape in early 1488. A dramatised 3D film.",
    "render": {"width": 540, "height": 960, "samples": 12, "fps": 12}, "output_fps": 24,
    "voice": {"piper_voice": "en_US-ryan-high", "length_scale": 1.0, "sentence_silence": 0.25, "pronunciations": {}},
    "music_mood": "epic", "shots": shots,
    "sources": ["https://www.britannica.com/event/Fall-of-Constantinople-1453", "https://www.britannica.com/biography/Bartolomeu-Dias",
                "https://www.britannica.com/biography/Vasco-da-Gama", "https://www.britannica.com/biography/Henry-the-Navigator"],
    "tags": ["Vasco da Gama", "sea route to India", "Portuguese in India", "Modern Indian History", "UPSC history", "SSC history", "Calicut 1498"],
}
Path(__file__).with_name("short.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
