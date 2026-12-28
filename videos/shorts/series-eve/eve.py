"""Extra shot factories for 'India on the Eve of British Conquest' (Eps 15-22), on top of the first series' kit."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series-europeans"))
from kit import *  # noqa: E402,F403

BOOK = {"title": "A Brief History of Modern India (Rajiv Ahir), chapter 4", "url": ""}


def melee(a, b, ah="sabre", bh="sabre", light="smoke", ground="soil", view=0, elephants=None, horses=0, build=None, n=26, guns=True, **kw):
    """Two armies run into each other. a comes from behind the camera, b comes toward it."""
    if elephants is None:  # in view 1 the camera stands where the near elephant would walk
        elephants = ((8, 34, 180),) if view else ((-7, -3, 0), (8, 34, 180))
    v = {"type": "scene", "set": "land", "ground": ground, "light": light, "build": build or [["palms", 6, -44, 44, 60, 90]],
         "crowds": [{"who": a, "do": "charge", "hold": ah, "n": n, "box": [-9, 9, -3, 9], "to": [0, 30], "pull": 0.2, "line": 16.4, "rate": 0.95, "gap": 1.15},
                    {"who": b, "do": "charge", "hold": bh, "n": n + 8, "box": [-12, 12, 21, 36], "to": [0, 0], "pull": 0.2, "line": 18.4, "rate": 0.95, "gap": 1.15}],
         "riders": [{"at": [x, y], "turn": t, "v": 1.2, "mount": "elephant"} for x, y, t in elephants] + [{"at": [(-1) ** i * (4.5 + 1.8 * i), 34 + 3 * i], "turn": 180, "v": 4.2} for i in range(horses)],
         "dust": [[0, 16, 0.2, 18, 14, 9, 0.9, 1.9]], "smoke": [[0, 34, 0.6, 7, 16, 4, 2, 2]],
         "camera": [cam([0, [3.4, -7.0, 2.6], [0, 17, 1.5]], [1, [1.4, 10.0, 2.0], [0, 18, 1.2]], lens=26, shake=0.09), cam([0, [-10, 6, 4.6], [1, 19, 1.0]], [1, [-7.5, 8, 3.6], [1, 18, 1.2]], lens=25, shake=0.08)][view], **kw}
    if guns:
        v["guns"] = [[-14, 42, 1.4, 0.2, -1, 0.10, 1.3], [13, 44, 1.4, -0.2, -1, 0.34, 1.3], [-9, 45, 1.4, 0.1, -1, 0.62, 1.2]]
    return v


def court(a, b, king=None, light="late", style="mughal", view="side", lords=("noble", "noble2", "noble3", "clerk"), **kw):
    """Two men face each other before the throne (empty unless king is given)."""
    v = {"type": "scene", "set": "hall", "style": style, "light": light,
         "actors": [act(a[0], -0.95, 4.4, -78, [0, a[1], 0.8], [0.5, a[2], 0.8]), act(b[0], 0.95, 4.4, 78, [0, b[1], 0.8], [0.5, b[2], 0.8])] + ([act(king, 0, 7.75, 180, [0, SIT], seat="throne")] if king else []),
         "crowds": [{"who": list(lords), "do": "idle", "rate": 0.4, "spots": [[-2.2, 5.8, -70], [-2.8, 4.4, -80], [-2.5, 3.1, -70], [2.2, 5.8, 70], [2.8, 4.4, 80], [2.5, 3.1, 70]]}],
         "camera": cam([0, [0.5, -1.4, 1.75], [0, 6.5, 1.7]], [1, [-0.2, 0.1, 1.7], [0, 6.5, 1.65]], lens=27), **kw}
    return v


def seized(king, guards="sowar", light="dusk", style="mughal", do="march_spear", hold="spear", **kw):
    """Soldiers lead a fallen ruler away from the throne, toward us and out of frame."""
    return {"type": "scene", "set": "hall", "style": style, "light": light,
            "actors": [act(king, -0.1, 6.0, 180, [0, "idle", 0.4], [0.15, "walk", 0.5, [0.1, 1.9]])],
            "crowds": [{"who": guards, "do": do, "hold": hold, "rate": 0.62, "start": 0.15, "spots": [[-1.15, 6.4, 180], [0.75, 7.0, 180], [-1.5, 5.0, 180], [-0.2, 7.6, 180]], "spread": 0},
                       {"who": ["noble", "noble2", "clerk", "noble3"], "do": "idle", "rate": 0.4, "spots": [[-2.9, 5.0, -70], [-3.1, 3.4, -80], [3.0, 5.0, 70], [3.1, 3.4, 80]]}],
            "camera": cam([0, [1.7, -1.6, 1.6], [-0.1, 6, 1.6]], [1, [2.0, -2.2, 1.55], [-0.3, 5, 1.5]], lens=27), **kw}


def exam(*lines_):
    """Closing recap: up to four short lines, the top one white."""
    ys = (0.88, 0.77, 0.67, 0.57)
    return [T(t, ys[i], 0.30 if i else 0.34, WHITE if i == 0 else GOLD, 0.05 + 0.15 * i) for i, t in enumerate(lines_)]
