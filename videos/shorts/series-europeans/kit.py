"""Shot factories for the 'Advent of the Europeans' series. Each returns a visual for shorts3d's "scene" set (stagecraft.py)."""
import json
import random
from pathlib import Path

GOLD, WHITE = (1, 0.55, 0.06), (1, 1, 1)
SHORTS = Path(__file__).resolve().parents[1]


def T(text, y=0.80, size=0.40, color=GOLD, pop=0.15, x=0):
    """Title on screen; long lines are shrunk so that they stay inside the frame."""
    return {"text": text, "at": [x, y], "size": min(size, round(2.55 / max(5, len(text)), 3)), "color": color, "pop": pop}


def cam(*keys, lens=28, **kw):
    return {"keys": [list(k) for k in keys], "lens": lens, **kw}


def act(who, x, y, turn, *play, hold=None, seat=None, **kw):
    d = {"who": who, "at": [x, y], "turn": turn, "play": [list(p) for p in play] or [[0, "idle"]], **kw}
    if hold:
        d["hold"] = hold
    if seat is not None:
        d["seat"] = seat
    return d


SIT = "sit"
REFUSE = {"base": "sit", "arm": {"R": 96, "L": 24}, "elbow": {"R": 62, "L": 55}, "out": {"R": 34, "L": 8}, "roll": {"R": 0, "L": 14}, "grip": {"R": 2, "L": 60}, "look": -14}
GRANT = {"base": "sit", "arm": {"R": 44, "L": 26}, "elbow": {"R": 22, "L": 50}, "roll": {"R": 20, "L": 14}, "out": {"R": 34, "L": 8}, "grip": {"R": 6, "L": 30}, "bend": 7, "nod": 7}
ANGRY = {"base": "sit", "arm": {"R": 104, "L": 30}, "elbow": {"R": 12, "L": 60}, "out": {"R": 8, "L": 10}, "grip": {"R": 40, "L": 70}, "bend": 12, "nod": 4}


# ------------------------------------------------------------------ indoors
HALLCAM = {
    "wide": cam([0, [1.5, -3.4, 1.9], [0, 7, 1.8]], [1, [1.0, -1.2, 1.75], [0, 7, 1.6]], lens=27),
    "low": cam([0, [-1.9, -0.2, 1.15], [0.1, 7.6, 1.7]], [1, [-1.6, 1.0, 1.25], [0.1, 7.6, 1.65]], lens=28),
    "king": cam([0, [1.25, 3.3, 1.65], [0.0, 7.9, 1.62]], [1, [0.95, 4.1, 1.62], [0.0, 7.9, 1.62]], lens=33),
    "side": cam([0, [2.5, 2.3, 1.7], [-0.35, 6.5, 1.45]], [1, [2.1, 2.9, 1.65], [-0.35, 6.5, 1.45]], lens=27),
    "guest": cam([0, [1.75, 7.2, 2.0], [-0.35, 3.2, 1.25]], [1, [1.5, 6.9, 1.95], [-0.35, 3.2, 1.25]], lens=30),
}


def audience(king, guest, do="arrive", view="wide", hold=None, more=(), style="mughal", light="late", lords=("noble", "noble2", "noble3", "clerk"), king_play=None, guest_at=None, guard="sowar", **kw):
    """A ruler on the throne and a visitor on the carpet."""
    kp = king_play or {"arrive": [[0, SIT], [0.6, GRANT]], "talk": [[0, SIT], [0.45, GRANT]], "refuse": [[0, SIT], [0.15, REFUSE], [0.42, {**REFUSE, "look": 14}], [0.7, {**REFUSE, "look": -6}]],
                       "grant": [[0, GRANT]], "angry": [[0, SIT], [0.18, ANGRY]], "please": [[0, SIT], [0.35, GRANT]]}[do]
    actors = [act(king, 0, 7.75, 180, *kp, seat="throne")]
    if guest:
        if do == "arrive":
            gp, at = [[0, "walk", 1.0, [-0.15, 4.4]], [0.42, "salaam", 0.4], [0.75, "talk", 0.6]], (-0.15, 0.6)
        elif do in ("refuse", "angry"):
            gp, at = [[0, "talk", 0.9], [0.34, "idle", 0.5], [0.55, "walk", 1.0, [-1.2, 0.6]]], (-0.2, 4.6)
        elif do == "grant":
            gp, at = [[0, "present", 0.4], [0.7, "salaam", 0.4]], (-0.15, 5.55)
        else:
            gp, at = [[0, "talk", 0.7], [0.55, "present", 0.5]], (-0.15, 4.9)
        if hold:                                      # hands are full: offer it, do not wave it about
            gp = [[t, "present" if a in ("talk", "salaam") else a, *r] for t, a, *r in gp]
        if view == "low" and do != "arrive":
            at = (0.75, at[1] - 0.2)
            gp = [[t, a, r[0], [1.7, 1.4]] if a == "walk" else [t, a, *r] for t, a, *r in gp]
        at = guest_at or at
        actors.append(act(guest, *at, 0, *gp, hold=hold))
    for i, m in enumerate(more):
        x, y = ((-1.0, -0.4), (0.8, -0.9), (-0.4, -1.8))[i] if do == "arrive" else ((1.7, 3.3), (2.3, 2.2), (1.2, 2.2))[i] if view == "low" else ((-1.1, 3.6), (0.85, 3.2), (-0.4, 2.4))[i]
        actors.append(act(m if isinstance(m, str) else m[0], x, y, 0, *([[0, "walk", 1.0, [x, y + 3.6]], [0.46, "salaam", 0.4], [0.8, "idle"]] if do == "arrive" else [[0, "idle", 0.4]]),
                          hold=None if isinstance(m, str) else m[1]))
    L = list(lords)
    spots = [[-2.7, 5.2, -62], [-3.0, 4.2, -68], [-2.75, 3.1, -74], [-3.1, 2.0, -78], [2.7, 5.2, 62], [3.0, 4.2, 68], [2.75, 3.1, 74], [3.1, 2.0, 78], [-2.8, 0.8, -82], [2.8, 0.8, 82]]
    eyes = [k[1] for k in HALLCAM[view]["keys"]]
    spots = [p for p in spots if all((p[0] - e[0]) ** 2 + (p[1] - e[1]) ** 2 > 2.4 for e in eyes)]
    crowds = [{"who": L, "do": "idle", "rate": 0.35, "spots": spots}, {"who": guard, "do": "march_spear", "hold": "spear", "still": 1, "spots": [[-1.75, 6.5, 180], [1.75, 6.5, 180]]}]
    return {"type": "scene", "set": "hall", "style": style, "light": light, "actors": actors, "crowds": crowds, "camera": HALLCAM[view], **kw}


ROOMCAM = {
    "wide": cam([0, [1.7, -3.0, 1.75], [-0.1, 4, 1.45]], [1, [1.2, -1.4, 1.7], [0, 4, 1.4]], lens=26),
    "close": cam([0, [-1.5, 0.6, 1.6], [0.35, 4.4, 1.35]], [1, [-1.1, 1.2, 1.6], [0.3, 4.4, 1.35]], lens=28),
    "over": cam([0, [2.6, 5.2, 1.85], [-0.4, 2.6, 1.15]], [1, [2.4, 4.7, 1.8], [-0.4, 2.6, 1.15]], lens=26),
}


def council(back, front=(), view="wide", style="oak", light="day", arms=None, extra=None, **kw):
    """Men round a table. back: behind it, facing us; front: on our side. Entries: who or (who, action, hold[, second action])."""
    actors = []
    norm = lambda q: (q, "idle", None) if isinstance(q, str) else q
    for i, q in enumerate(back):
        w, a, h, *b = norm(q)
        x = (i - (len(back) - 1) / 2) * 0.98
        actors.append(act(w, x, 4.35 + 0.12 * (i % 2), 180 + x * 12, [0, a, 0.5], *([[0.5, b[0], 0.6]] if b else []), hold=h))
    for i, q in enumerate(front):
        w, a, h, *b = norm(q)
        x = (-1.35, 1.35, 0.35)[i]
        actors.append(act(w, x, 1.95 - 0.2 * (i % 2), -x * 16, [0, a, 0.6], *([[0.5, b[0], 0.6]] if b else []), hold=h))
    v = {"type": "scene", "set": "room", "style": style, "light": light, "build": [["table", 0, 3.2, 0]], "actors": actors + (extra or []), "camera": ROOMCAM[view], **kw}
    if arms:
        v["arms"] = arms
    return v


# ------------------------------------------------------------------ at sea
def ship(kind, x, y, turn, flag=None, **kw):
    return {"kind": kind, "at": [x, y], "turn": turn, "flag": flag, **kw}


def sail(flag, kinds=("great", "galleon", "carrack"), cross=0, light="day", view=0, wave=1.2, n=4, **kw):
    """A squadron under way toward the right of the camera."""
    spots = [(-3, 30, 118), (20, 58, 112), (-34, 66, 120), (48, 92, 110), (-14, 104, 116), (80, 120, 112)][:n]
    ships_ = [ship(kinds[i % len(kinds)], x, y, t, flag, cross=cross, knots=2.0, rock=1.1) for i, (x, y, t) in enumerate(spots)]
    c = [cam([0, [8, -8, 2.4], [3, 30, 8.5]], [1, [1, -4, 3.4], [-5, 30, 8.0]], lens=25, shake=0.1), cam([0, [27, 0, 11], [4, 36, 6]], [1, [19, -3, 8], [-3, 36, 6]], lens=26, shake=0.1),
         cam([0, [-15, -1, 1.8], [2, 34, 8]], [1, [-19, -3, 2.4], [-5, 34, 8]], lens=24, shake=0.12)][view]
    return {"type": "scene", "set": "sea", "light": light, "wave": wave, "ships": ships_, "gulls": [2, 16, 9], "camera": c, **kw}


def seafight(a, b, light="late", view=0, akind="great", bkind="galleon", across=0, bcross=0, sinks=True, guns=(0.05, 0.2, 0.36, 0.55, 0.74), burning=-1, dhows=(), **kw):
    """Side a (left, winning) trades broadsides with side b (right)."""
    s = [ship(akind, -13, 30, 4, a, cross=across, guns=guns, side=1, knots=0.8, gz=3.4), ship(bkind, 13, 36, 176, b, cross=bcross, guns=[g + 0.08 for g in guns[1:4]], side=1, knots=0.6, fire=burning, gz=3.2),
         ship("carrack", -36, 66, 12, a, cross=across, guns=[g + 0.05 for g in guns[::2]], side=1, knots=0.6), ship("carrack", 34, 72, 172, b, cross=bcross, guns=[g + 0.12 for g in guns[1::2]], side=1, knots=0.5, fire=0.35)]
    if sinks:
        s[1]["sink"] = 0.25
    c = [cam([0, [-3, -8, 3.6], [1, 32, 7]], [1, [0, -4, 3.0], [3, 32, 6.5]], lens=24, shake=0.12), cam([0, [-26, 2, 6], [6, 36, 6]], [1, [-22, 6, 5], [9, 36, 5.5]], lens=25, shake=0.12),
         cam([0, [24, 6, 3], [-4, 32, 7]], [1, [20, 2, 3.4], [-2, 32, 6.5]], lens=24, shake=0.12)][view]
    return {"type": "scene", "set": "sea", "light": light, "wave": 1.0, "ships": s, "dhows": list(dhows), "smoke": [[0, 44, 1, 14, 34, 14, 4, 4]], "camera": c, **kw}


def rowing(crew, target="great", flag=None, light="day", row="sailor", boats=2, away=False, cross=0, view=0, escort=(), **kw):
    """Boats pull from an anchored ship toward the shore side of the frame (or out to the ship when away)."""
    turn = 174 if not away else -8
    bs = [{"at": [-0.9, 11 if not away else 3], "turn": turn, "v": 0.85 if not away else 1.4, "row": row, "crew": [list(c) for c in crew], "flag": flag}]
    if boats > 1:
        bs.append({"at": [-5.5, 19 if not away else 9], "turn": turn - 6, "v": 0.85 if not away else 1.3, "row": row, "crew": [list(c) for c in (escort or (("sailor2", "idle", None),))]})
    c = cam([0, [2.4, 0.5, 2.0], [-1.0, 11, 2.2]], [1, [2.8, -1.5, 1.9], [-1.0, 9, 2.0]], lens=26, shake=0.07) if not away else cam([0, [1.6, -3.2, 2.5], [-1, 12, 3.6]], [1, [2.0, -1.0, 2.4], [-1.5, 16, 4.2]], lens=26, shake=0.07)
    return {"type": "scene", "set": "sea", "light": light, "wave": 0.55, "ships": [ship(target, 4, 44, 84, flag, cross=cross, rock=0.5), ship("carrack", -34, 76, 70, flag, cross=cross, rock=0.5)], "boats": bs, "gulls": [0, 14, 7], "camera": c, **kw}


# ------------------------------------------------------------------ on land
def fight(attackers, defenders, fort=None, light="smoke", view=0, ground="soil", breach=False, wall=None, burn=True, n=40, ladder=False, **kw):
    """A crowd storms a wall or fort at y = 24; defenders stand on this side of the gap."""
    aw, ah = attackers
    v = {"type": "scene", "set": "land", "light": light, "ground": ground, "build": [["fort", 0, 25, 34, 5.5, *(fort or [None, "stone"])]] if not wall else [["wall", 0, 25, 60, 7, wall, 0, 1 if breach else 0]],
         "crowds": [{"who": aw, "do": "charge", "hold": ah, "n": n, "box": [-9, 9, -5, 11], "to": [0, 22], "line": 20.5, "rate": 1.05, "gap": 1.0}],
         "guns": [[-9, 23.6, 6.6, -0.1, -1, 0.08, 1.1], [9, 23.6, 6.6, 0.1, -1, 0.3, 1.1], [-5, 23.6, 6.6, 0, -1, 0.52, 1.1], [12, 23.6, 6.6, 0, -1, 0.72, 1.1]],
         "hits": [[-5.5, 6, 0.12, 1.1], [5.8, 9, 0.36, 1.2], [-3.0, 12, 0.58, 1.1], [6.5, 4, 0.78, 1.0]], "dust": [[0, 8, 0.2, 14, 11, 9, 0.8, 1.5]], "smoke": [[0, 22, 1, 10, 16, 4, 5, 3]],
         "camera": [cam([0, [2.4, -9.5, 2.9], [0, 20, 4.2]], [1, [1.0, -4.5, 2.3], [0, 20, 4.0]], lens=26, shake=0.09), cam([0, [-9, -2, 6.5], [1, 18, 2.5]], [1, [-7, 2, 5.5], [1, 20, 2.8]], lens=25, shake=0.08)][view], **kw}
    if defenders:
        dw, dh = defenders
        v["crowds"].append({"who": dw, "do": "charge", "hold": dh, "rate": 0.9, "move": 0, "spots": [[-3.2, 21.4, 180], [-1.6, 21.0, 176], [0, 21.4, 184], [1.7, 21.1, 180], [3.4, 21.5, 176]]})
    if burn:
        v["fire"] = [[-13, 34, 7.5, 3.4, -1], [11, 36, 7.5, 3.8, 0.2]]
    return v


def lines(near, far, light="smoke", view=0, volleys=(0.10, 0.45, 0.80), far_do="charge", far_hold="sabre", far_n=34, ground="earth", officer=None, sepoys=None, rows=2, cavalry=0, retreat=False, build=None, **kw):
    """A drilled line of musketeers (near, firing toward +Y) meets an army. far: outfit or list."""
    crowds = [{"who": near, "do": "aim", "hold": "musket", "rate": 0.4, "grid": [9, 1, 1.0, 1.2, -1.5, 4.0], "spread": 0},
              {"who": sepoys or near, "do": "kneel_aim", "hold": "musket", "rate": 0.4, "grid": [9, 1, 1.0, 1.2, -1.0, 5.0], "spread": 0}]
    if rows > 2:
        crowds.append({"who": near, "do": "load", "hold": "musket", "rate": 0.5, "grid": [9, 1, 1.0, 1.2, -1.2, 2.7], "spread": 0})
    if retreat:
        crowds.append({"who": far, "do": "run", "hold": far_hold, "n": far_n, "box": [-12, 12, 17, 34], "turn": 0, "spread": 16, "rate": 1.0})
    elif far_do == "aim":
        crowds += [{"who": far, "do": "aim", "hold": "musket", "rate": 0.4, "grid": [13, 2, 1.0, 1.2, 0, 26], "turn": 180, "spread": 0}]
    else:
        crowds.append({"who": far, "do": far_do, "hold": far_hold, "n": far_n, "box": [-13, 13, 20, 44], "to": [0, 8], "pull": 0.4, "line": 13, "rate": 0.95})
    v = {"type": "scene", "set": "land", "ground": ground, "light": light, "build": build or [["palms", 9, -46, 46, 48, 80]], "crowds": crowds,
         "volley": [{"x": [-5.5, 2.5], "y": 4.4, "t": t, "n": 5, "size": 0.5} for t in volleys], "dust": [[0, 24, 0.2, 14, 15, 8, 1.0, 2.0]], "smoke": [[0, 9, 0.6, 7, 10, 3, 1.2, 1.5]],
         "camera": [cam([0, [4.6, 0.4, 1.9], [-2.5, 13, 1.3]], [1, [4.1, 1.6, 1.8], [-2.0, 14, 1.3]], lens=27, shake=0.06), cam([0, [-7.4, 2.2, 1.7], [1.0, 7.0, 1.2]], [1, [-6.8, 3.2, 1.7], [1.6, 9.0, 1.2]], lens=26, shake=0.06),
                    cam([0, [0.5, -5.0, 5.2], [0, 18, 1.0]], [1, [0.2, -3.0, 4.6], [0, 19, 1.0]], lens=27, shake=0.07)][view], **kw}
    if far_do == "aim" and not retreat:
        v["volley"] += [{"x": [-6, 6], "y": 25.4, "dir": -1, "t": t + 0.12, "n": 6, "size": 0.5} for t in volleys[:2]]
    if officer:
        v["actors"] = [act(officer, 3.0, 5.4, 0, [0, "cheer", 0.7], [0.5, "point", 0.6], hold="sword")]
    if cavalry:
        rng = random.Random(4)
        v["riders"] = [{"at": [rng.uniform(-12, 12), 24 + 3.0 * i], "turn": 180, "v": 5.0} for i in range(cavalry)]
    return v


def march(who, hold="musket_up", flag=None, light="late", ground="earth", cols=4, rows=7, officer=None, riders=0, build=None, view=0, do="march", drummer=None, **kw):
    """A column comes toward the camera and past it."""
    v = {"type": "scene", "set": "land", "ground": ground, "light": light, "build": build or [["palms", 10, -30, 30, 26, 60]],
         "crowds": [{"who": who, "do": do, "hold": hold, "grid": [cols, rows, 1.0, -1.45, -0.6, 7.5], "turn": 180, "spread": 0}],
         "dust": [[0, 14, 0.1, 12, 6, 10, 0.5, 1.0]], "actors": [],
         "camera": [cam([0, [2.5, -1.8, 1.35], [-0.7, 10, 1.6]], [1, [2.7, -2.4, 1.45], [-0.9, 9, 1.5]], lens=26), cam([0, [-4.2, 1.5, 3.4], [0, 13, 1.2]], [1, [-4.6, 0.6, 3.1], [0, 12, 1.2]], lens=26)][view], **kw}
    if officer:
        v["actors"].append(act(officer, 0.9, 5.6, 180, [0, "walk", 1.0, [0.9, -1.4]], hold="sword"))
    if riders:
        v["riders"] = [{"at": [3.4 + 1.7 * (i % 2), 15 + 3.4 * i], "turn": 180, "v": 1.3} for i in range(riders)]
    return v


def yard(traders, locals_, light="late", shed=True, flag=None, build=(), view=0, ground="soil", extra=(), **kw):
    """A trading post: a deal over open sacks, porters behind."""
    a, b = traders, locals_
    actors = [act(a[0], 0.95, 3.4, 78, [0, "talk", 0.6], [0.5, "present", 0.5]), act(b[0], -0.75, 3.5, -82, [0, "present", 0.4], [0.45, "talk", 0.7])]
    if len(a) > 1:
        actors.append(act(a[1], 1.9, 4.4, 110, [0, "read", 0.4], hold="charter"))
    if len(b) > 1:
        actors.append(act(b[1], -1.7, 4.6, -70, [0, "idle", 0.4], [0.6, "talk", 0.6]))
    bl = [["sacks", [-0.35, 2.3, 0.36], [0.5, 2.05, 0.33, "ginger"], [1.3, 2.35, 0.34]], ["palms", [-12, 20, 10], [12, 22, 11], [-18, 26, 9], [17, 17, 9], [6, 28, 10]], ["goods", ["crate", 3.4, 6.2, 20], ["barrels", -4.0, 6.4, 0]]]
    if shed:
        bl += [["shed", 0, 10, 15, 6, 3.3, 0, 1]]
    if flag and view == 0:
        bl += [["flag", flag, -3.2, 7.2, 6.4, 1.0]]
    v = {"type": "scene", "set": "land", "ground": ground, "light": light, "build": bl + list(build), "actors": actors + list(extra),
         "crowds": [{"who": ["malabar", "malabar2", "malabar3"], "do": "walk", "hold": "sack", "rate": 0.9, "spots": [[-6, 7.6, -82], [-9, 7.2, -84], [-3, 8.2, -80], [7, 8.8, 96], [4, 8.6, 92]]}],
         "camera": [cam([0, [0.5, -2.4, 1.75], [0.0, 5, 1.55]], [1, [0.2, -0.9, 1.65], [0.05, 5, 1.5]], lens=27), cam([0, [-3.4, 0.4, 1.7], [0.6, 5.2, 1.3]], [1, [-2.9, 0.9, 1.65], [0.6, 5.2, 1.3]], lens=26)][view], **kw}
    return v


def raising(flag, garrison, fort=(None, "white"), leader=None, light="late", ground="soil", hoist=(0.1, 0.7), view=0, build=(), fort_y=26, cheer=True, **kw):
    """A flag goes up in front of a fort while the garrison cheers."""
    v = {"type": "scene", "set": "land", "ground": ground, "light": light, "build": ([["fort", 0, fort_y, 34, 5.5, *fort]] if fort else []) + [["flag", flag, 0.9, 6.2, 7.6, 1.45, list(hoist)], ["palms", 6, -40, 40, 44, 70], *build],
         "crowds": [{"who": garrison, "do": "cheer" if cheer else "idle", "hold": "musket_up" if "coat" in str(garrison) or "sepoy" in str(garrison) else "spear", "rate": 0.6,
                     "spots": [[-3.6, 5.0, -50], [-3.0, 6.4, -70], [-4.3, 7.4, -80], [-2.6, 8.2, -110], [3.6, 5.2, 55], [3.2, 6.8, 80], [4.4, 7.6, 90], [2.9, 8.8, 120], [-4.8, 5.8, -60], [4.9, 6.1, 64]]}],
         "actors": [act(leader, -0.2, 4.3, -20, [0, "point", 0.5], [0.55, "cheer", 0.6], hold="sword")] if leader else [],
         "camera": [cam([0, [-0.6, -2.4, 1.3], [0.5, 8, 3.3]], [1, [-0.4, -1.6, 1.35], [0.6, 8, 4.0]], lens=25), cam([0, [-4.8, -0.6, 1.8], [1.0, 9, 3.0]], [1, [-4.0, -0.2, 1.8], [1.0, 9, 3.6]], lens=25)][view], **kw}
    return v


def shore(actors, light="day", ships_=(), build=(), crowds=(), view=0, boats=(), **kw):
    """People meet on a beach, land behind the camera, ships at anchor."""
    v = {"type": "scene", "set": "shore", "light": light, "ships": [dict(s) for s in ships_], "build": [["palms", [-9, -9, 9], [-13, -7, 8], [9.5, -8, 10], [13, -9, 8.5], [18, -7, 9]], *build], "actors": actors, "crowds": list(crowds), "gulls": [2, 14, 8],
         "camera": [cam([0, [-0.7, -15.2, 2.3], [0.35, -8, 2.4]], [1, [0.5, -14.2, 2.2], [0.45, -8, 2.35]], lens=28), cam([0, [4.4, -13.6, 2.4], [-0.6, -7.5, 2.0]], [1, [3.6, -13.2, 2.3], [-0.4, -7.5, 2.0]], lens=27)][view], **kw}
    return v


# ------------------------------------------------------------------ writing an episode
def noises(v):
    out, end = [], []
    for g in [x[5] for x in v.get("guns", ())] + [t for s in v.get("ships", ()) for t in (s.get("guns") or ())] + [x["t"] for x in v.get("volley", ())]:
        if all(abs(g - e) > 0.09 for e in end) and g < 0.95:
            end.append(g)
            out.append({"type": "thunder", "at": round(g, 3), "gain": 0.75})
    if out or v.get("riders") or any(c.get("do") in ("charge", "run") for c in v.get("crowds", ())):
        out.append({"type": "rumble", "at": 0, "gain": 0.5})
    return out


def episode(num, slug, title, description, shots, sources, tags):
    """shots: [(line, hold, visual, [titles])]"""
    rows = []
    for i, (line, hold, v, *rest) in enumerate(shots, 1):
        v = {**v}
        if rest and rest[0]:
            v["texts"] = rest[0]
        s = {"id": f"s{i:02d}", "line": line, "hold": hold, "visual": v, "audio": f"voice/s{i:02d}.wav"}
        if noises(v):
            s["sfx"] = noises(v)
        rows.append(s)
    spec = {"title": f"{title} | Modern Indian History Ep. {num}", "slug": slug, "description": description + " A dramatised 3D film.",
            "render": {"width": 540, "height": 960, "samples": 6, "fps": 12}, "output_fps": 24,
            "voice": {"piper_voice": "en_US-ryan-high", "length_scale": 1.0, "sentence_silence": 0.25, "pronunciations": {}},
            "music_mood": "epic", "shots": rows, "sources": sources, "tags": [*tags, "Modern Indian History", "UPSC history", "SSC history"]}
    d = SHORTS / slug
    (d / "voice").mkdir(parents=True, exist_ok=True)
    (d / "short.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
    return spec
