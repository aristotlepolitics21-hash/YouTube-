"""One film set that a script fills in: visual = {"type": "scene", "set": "land"|"shore"|"sea"|"hall"|"room", ...}.

  light    day, cloud, late, dusk, smoke, grey or night
  camera   {"keys": [[t, position, target], ...], "lens", "shake"}
  build    [[piece, args...], ...]            see PIECES
  ships    [{"kind", "at", "turn", "knots", "flag", "cross", "fire", "guns", "side", "sink"}]
  dhows    [{"at", "turn", "knots", "fire"}]
  boats    [{"at", "turn", "v", "row", "crew": [[who, action, hold], ...]}]
  actors   [{"who", "at", "turn", "hold", "seat", "play": [[t, action, rate, [x, y]|null, heading|null], ...]}]
  crowds   [{"who", "do", "hold", "n"+"box" | "grid", "turn", "rate", "stop", "move"}]
  riders   [{"at", "turn", "v", "coat"}]
  fire     [[x, y, z, size, start], ...]
  guns     [[x, y, z, dx, dy, t, size], ...]
  volley   [{"x": [x0, x1], "y", "z", "dir", "t", "n"}]
  hits     [[x, y, t, size], ...]
  dust, haze_smoke   [[x, y, z, n, sx, sy, sz, size], ...]

Times t are fractions of the shot; fire starts at a fraction too (below 0: already burning). +Y is forward."""

from __future__ import annotations

import math
import random

import bmesh
import bpy
import mathutils
import numpy as np

from . import actors as A, clash, history as H, kit, realism as re3, sea
from .story import begin, block, bolts, camera, drift, fire_glow, fireball, gulls, haze_of, house, hut, rain, sack_open, wear

V, M = mathutils.Vector, mathutils.Matrix
R = math.radians
TICKS = A.TICKS
CROSS = clash.CROSS
BLACK = clash.BLACK

LIGHT = {   # sky, strength, turn, sun (direction, energy, colour), exposure
    "day": ("kloofendal_43d_clear_puresky", 0.75, 130, ((0.6, 0.45, -0.6), 3.9, (1, 0.88, 0.68)), 0.0),
    "cloud": ("kloofendal_48d_partly_cloudy_puresky", 0.75, 120, ((0.55, 0.6, -0.6), 3.9, (1, 0.86, 0.66)), 0.0),
    "late": ("qwantani_late_afternoon_puresky", 0.6, 60, ((0.55, 0.5, -0.42), 3.6, (1, 0.74, 0.48)), 0.12),
    "dusk": ("qwantani_sunset_puresky", 0.38, 0, ((-0.7, 0.35, -0.22), 2.2, (1, 0.5, 0.25)), 0.35),
    "smoke": ("kloppenheim_06_puresky", 0.55, 70, ((0.6, 0.3, -0.34), 3.2, (1, 0.64, 0.38)), 0.2),
    "grey": ("kloofendal_overcast_puresky", 0.40, 40, ((0.3, 0.4, -0.8), 1.4, (0.8, 0.88, 1)), 0.45),
    "night": ("kloofendal_overcast_puresky", 0.035, 40, ((0.5, 0.35, -0.5), 0.55, (0.5, 0.66, 1)), 0.6),
}

CREAM, SAFFRON, CRIMSON = (0.62, 0.55, 0.40), (0.52, 0.20, 0.02), (0.26, 0.012, 0.014)
WARDROBE = {   # name: (outfit, coat, sash, turban, trouser, cap, skin)
    "pt_red": ("captain", (0.10, 0.008, 0.012), (0.02, 0.02, 0.025), None, BLACK, None, A.FAIR),
    "pt_green": ("captain", (0.03, 0.05, 0.035), (0.02, 0.02, 0.025), None, BLACK, None, A.FAIR),
    "pt_black": ("captain", (0.018, 0.018, 0.022), (0.25, 0.02, 0.015), None, BLACK, None, A.FAIR),
    "pt_blue": ("captain", (0.02, 0.035, 0.09), (0.02, 0.02, 0.025), None, BLACK, None, A.FAIR),
    "marine": ("marine", (0.16, 0.05, 0.03), (0.05, 0.05, 0.05), None, None, None, A.FAIR),
    "marine2": ("marine", (0.05, 0.07, 0.10), (0.2, 0.12, 0.04), None, None, None, A.FAIR),
    "sailor": ("sailor", (0.20, 0.16, 0.10), (0.18, 0.02, 0.015), None, (0.10, 0.08, 0.06), None, A.FAIR),
    "sailor2": ("sailor", (0.05, 0.09, 0.12), (0.2, 0.12, 0.04), None, (0.12, 0.10, 0.07), None, A.FAIR),
    "euro": ("euro_merchant", (0.05, 0.045, 0.05), (0.03, 0.03, 0.03), None, None, None, A.FAIR),
    "euro2": ("euro_merchant", (0.05, 0.02, 0.06), (0.03, 0.03, 0.03), None, None, None, A.FAIR),
    "euro3": ("euro_merchant", (0.10, 0.05, 0.015), (0.03, 0.03, 0.03), None, None, None, A.FAIR),
    "king": ("prince", (0.20, 0.012, 0.03), (0.45, 0.28, 0.07), None, None, (0.05, 0.01, 0.02), A.FAIR),
    "jesuit": ("jesuit", (0.012, 0.012, 0.014), (0.02, 0.02, 0.02), None, None, None, A.FAIR),
    "jesuit2": ("jesuit", (0.03, 0.026, 0.024), (0.05, 0.04, 0.03), None, None, None, A.FAIR),
    # Asia
    "arab": ("arab", (0.42, 0.36, 0.27), (0.12, 0.03, 0.02), (0.6, 0.55, 0.45), None, None, A.OLIVE),
    "arab2": ("arab", (0.05, 0.08, 0.10), (0.30, 0.12, 0.03), (0.6, 0.55, 0.45), None, None, A.OLIVE),
    "egypt": ("ottoman", (0.30, 0.18, 0.03), (0.10, 0.02, 0.02), (0.62, 0.58, 0.5), None, None, A.OLIVE),
    "egypt2": ("ottoman", (0.02, 0.07, 0.05), (0.25, 0.05, 0.02), (0.62, 0.58, 0.5), None, None, A.OLIVE),
    "malabar": ("malabar", (0.55, 0.50, 0.40), (0.35, 0.04, 0.02), None, None, None, A.BROWN),
    "malabar2": ("malabar", (0.36, 0.05, 0.03), (0.5, 0.42, 0.2), None, None, None, A.BROWN),
    "malabar3": ("malabar", (0.45, 0.30, 0.10), (0.3, 0.05, 0.02), None, None, None, A.BROWN),
    "raja": ("zamorin", (0.62, 0.52, 0.30), (0.42, 0.04, 0.03), None, None, None, A.BROWN),
    "nayar": ("nayar", (0.52, 0.47, 0.38), (0.40, 0.04, 0.02), None, None, None, A.BROWN),
    "emperor": ("emperor", (0.60, 0.42, 0.16), (0.30, 0.02, 0.02), (0.55, 0.06, 0.04), CREAM, None, (0.33, 0.17, 0.095)),
    "emperor_w": ("emperor", (0.66, 0.62, 0.52), (0.05, 0.22, 0.12), (0.50, 0.33, 0.06), (0.40, 0.05, 0.05), None, (0.33, 0.17, 0.095)),
    "sultan": ("emperor", (0.03, 0.14, 0.08), (0.50, 0.32, 0.06), (0.64, 0.58, 0.46), CREAM, None, A.OLIVE),
    "nawab": ("emperor", (0.10, 0.03, 0.12), (0.50, 0.32, 0.06), (0.64, 0.58, 0.46), CREAM, None, (0.30, 0.15, 0.085)),
    "noble": ("mughal", (0.52, 0.30, 0.05), (0.03, 0.10, 0.14), (0.62, 0.56, 0.44), CREAM, None, (0.30, 0.15, 0.085)),
    "noble2": ("mughal", (0.03, 0.12, 0.15), (0.45, 0.10, 0.02), (0.60, 0.40, 0.08), CREAM, None, (0.30, 0.15, 0.085)),
    "noble3": ("mughal", (0.24, 0.02, 0.02), (0.48, 0.36, 0.10), (0.64, 0.58, 0.46), CREAM, None, (0.30, 0.15, 0.085)),
    "clerk": ("mughal", (0.60, 0.55, 0.44), (0.30, 0.05, 0.03), (0.62, 0.56, 0.44), CREAM, None, (0.27, 0.135, 0.075)),
    "sowar": ("mughal", (0.02, 0.09, 0.13), (0.42, 0.13, 0.02), (0.62, 0.57, 0.47), CREAM, None, (0.27, 0.135, 0.075)),
    "sowar2": ("mughal", (0.42, 0.16, 0.03), (0.05, 0.06, 0.16), (0.62, 0.57, 0.47), CREAM, None, (0.27, 0.135, 0.075)),
    "maratha": ("maratha", (0.60, 0.52, 0.38), (0.50, 0.14, 0.02), (0.55, 0.12, 0.02), CREAM, None, (0.24, 0.12, 0.065)),
    "maratha2": ("maratha", (0.42, 0.10, 0.03), (0.50, 0.34, 0.08), (0.60, 0.30, 0.03), CREAM, None, (0.24, 0.12, 0.065)),
    "nadir": ("emperor", (0.05, 0.02, 0.018), (0.50, 0.34, 0.08), (0.40, 0.03, 0.02), CREAM, None, A.OLIVE),
    "persian": ("ottoman", (0.20, 0.03, 0.02), (0.05, 0.05, 0.06), (0.42, 0.05, 0.03), None, None, A.OLIVE),
    "persian2": ("ottoman", (0.10, 0.09, 0.07), (0.32, 0.05, 0.02), (0.42, 0.05, 0.03), None, None, A.OLIVE),
    "afghan": ("arab", (0.16, 0.10, 0.05), (0.05, 0.05, 0.05), (0.10, 0.10, 0.11), None, None, A.OLIVE),
    "afghan2": ("arab", (0.07, 0.08, 0.06), (0.30, 0.06, 0.03), (0.50, 0.45, 0.36), None, None, A.OLIVE),
    "sikh": ("arab", (0.03, 0.06, 0.17), (0.52, 0.30, 0.03), (0.04, 0.07, 0.20), None, None, (0.30, 0.15, 0.085)),
    "sikh2": ("arab", (0.58, 0.53, 0.42), (0.05, 0.08, 0.20), (0.50, 0.24, 0.02), None, None, (0.30, 0.15, 0.085)),
    "ranjit": ("arab", (0.56, 0.36, 0.06), (0.30, 0.02, 0.02), (0.52, 0.10, 0.03), None, None, (0.30, 0.15, 0.085)),
    "mysore": ("mughal", (0.10, 0.05, 0.16), (0.52, 0.36, 0.06), (0.45, 0.05, 0.03), CREAM, None, A.BROWN),
    "mysore2": ("mughal", (0.46, 0.28, 0.05), (0.10, 0.05, 0.16), (0.45, 0.05, 0.03), CREAM, None, A.BROWN),
    # Europe 1600-1690
    "en_blue": ("cavalier", (0.02, 0.035, 0.09), (0.03, 0.025, 0.03), CREAM, (0.10, 0.07, 0.05), (0.025, 0.02, 0.02), A.FAIR),
    "en_red": ("cavalier", (0.12, 0.008, 0.008), (0.04, 0.03, 0.03), CREAM, (0.10, 0.07, 0.05), (0.03, 0.02, 0.02), A.FAIR),
    "en_brown": ("burgher", (0.13, 0.07, 0.03), (0.05, 0.04, 0.03), CREAM, (0.06, 0.05, 0.04), (0.03, 0.025, 0.02), A.FAIR),
    "en_grey": ("burgher", (0.12, 0.12, 0.125), (0.04, 0.03, 0.03), CREAM, (0.06, 0.05, 0.04), (0.03, 0.025, 0.02), A.FAIR),
    "nl_black": ("burgher", (0.018, 0.018, 0.02), (0.55, 0.20, 0.02), CREAM, (0.03, 0.03, 0.03), (0.018, 0.018, 0.02), A.FAIR),
    "nl_orange": ("cavalier", (0.30, 0.09, 0.01), (0.03, 0.04, 0.12), CREAM, (0.08, 0.06, 0.05), (0.02, 0.02, 0.02), A.FAIR),
    "nl_blue": ("burgher", (0.03, 0.07, 0.13), (0.55, 0.20, 0.02), CREAM, (0.06, 0.05, 0.04), (0.02, 0.02, 0.02), A.FAIR),
    # the eighteenth century
    "redcoat": ("soldier", (0.17, 0.006, 0.005), (0.60, 0.55, 0.45), None, (0.55, 0.50, 0.40), (0.015, 0.015, 0.018), A.FAIR),
    "red_officer": ("officer", (0.15, 0.005, 0.005), (0.10, 0.01, 0.02), None, (0.60, 0.55, 0.45), (0.015, 0.015, 0.018), A.FAIR),
    "blue_officer": ("officer", (0.02, 0.035, 0.12), (0.60, 0.55, 0.45), None, (0.60, 0.55, 0.45), (0.015, 0.015, 0.018), A.FAIR),
    "whitecoat": ("soldier", (0.60, 0.57, 0.50), (0.03, 0.05, 0.16), None, (0.55, 0.50, 0.40), (0.015, 0.015, 0.018), A.FAIR),
    "fr_officer": ("officer", (0.60, 0.57, 0.50), (0.03, 0.05, 0.16), None, (0.30, 0.02, 0.02), (0.015, 0.015, 0.018), A.FAIR),
    "dupleix": ("officer", (0.16, 0.012, 0.03), (0.50, 0.34, 0.10), None, (0.50, 0.42, 0.30), (0.015, 0.015, 0.018), A.FAIR),
    "dutchcoat": ("soldier", (0.02, 0.035, 0.12), (0.45, 0.16, 0.02), None, (0.55, 0.50, 0.40), (0.015, 0.015, 0.018), A.FAIR),
    "nl_guard": ("marine", (0.30, 0.10, 0.012), (0.03, 0.04, 0.12), None, None, None, A.FAIR),
    "en_guard": ("marine", (0.12, 0.008, 0.008), (0.45, 0.34, 0.12), None, None, None, A.FAIR),
    "en_sailor": ("sailor", (0.42, 0.38, 0.30), (0.12, 0.01, 0.01), None, (0.03, 0.035, 0.07), None, A.FAIR),
    "sepoy_red": ("sepoy", (0.17, 0.006, 0.005), (0.03, 0.05, 0.16), (0.03, 0.05, 0.14), None, None, A.BROWN),
    # the nineteenth century: Company and Crown troops with shako and trousers, 1857 dress with a white cap cover, civilians
    "redcoat19": ("linesman", (0.17, 0.006, 0.005), (0.60, 0.55, 0.45), None, (0.55, 0.52, 0.46), (0.015, 0.015, 0.018), A.FAIR),
    "red_officer19": ("linesman", (0.20, 0.006, 0.006), (0.22, 0.01, 0.02), None, (0.16, 0.16, 0.17), (0.015, 0.015, 0.018), A.FAIR),
    "redcoat57": ("campaigner", (0.17, 0.006, 0.005), (0.03, 0.025, 0.02), None, (0.55, 0.52, 0.46), (0.62, 0.60, 0.55), A.FAIR),
    "sepoy19": ("sepoy19", (0.17, 0.006, 0.005), (0.60, 0.55, 0.45), None, (0.55, 0.52, 0.46), (0.015, 0.015, 0.018), A.BROWN),
    "gentleman": ("gentleman", (0.02, 0.022, 0.03), (0.03, 0.025, 0.02), None, (0.20, 0.19, 0.17), (0.012, 0.012, 0.014), A.FAIR),
    "gentleman2": ("gentleman", (0.05, 0.03, 0.02), (0.03, 0.025, 0.02), None, (0.26, 0.23, 0.18), (0.012, 0.012, 0.014), A.FAIR),
    "sepoy_blue": ("sepoy", (0.03, 0.06, 0.16), (0.30, 0.02, 0.02), (0.60, 0.55, 0.45), None, None, A.BROWN),
}


UNIFORM = {"redcoat19", "red_officer19", "redcoat57", "sepoy19", "redcoat", "red_officer", "blue_officer", "whitecoat", "fr_officer", "dupleix", "sepoy_red", "sepoy_blue", "jesuit", "emperor", "emperor_w", "sultan", "dutchcoat"}


def cloth(name):
    kind, coat, sash, turban, trouser, cap, skin = WARDROBE[name]
    re3.VARY, re3.DYE = 0.15 if name in UNIFORM else 0.6, 0.05
    w = wear(coat, sash, turban or (0.6, 0.55, 0.45), trouser or (0.12, 0.09, 0.06), cap or (0.03, 0.025, 0.03), skin)
    re3.VARY, re3.DYE = 0.25, 0.0
    return kind, w


# ------------------------------------------------------------------ materials, made once per scene
def mat(name):
    got = bpy.data.materials.get("sc_" + name)
    if got:
        return got
    P = lambda *a, **k: re3.pbr("sc_" + name, *a, **k)
    N = lambda *a, **k: re3.noisy("sc_" + name, *a, **k)
    return {
        "laterite": lambda: P("coral_stone_wall", 0.35, (0.36, 0.17, 0.09), 0.55), "lime": lambda: P("clay_plaster", 0.3, (0.58, 0.48, 0.34), 0.5),
        "white": lambda: P("worn_plaster_wall", 0.3, (0.66, 0.60, 0.49), 0.6), "stone": lambda: P("large_sandstone_blocks_01", 0.35, (0.42, 0.33, 0.22), 0.45),
        "red_stone": lambda: P("large_sandstone_blocks_01", 0.3, (0.32, 0.10, 0.06), 0.7), "brick": lambda: P("byzantine_stone_wall", 0.2, (0.36, 0.16, 0.10), 0.55),
        "teak": lambda: P("dark_wooden_planks", 0.5, (0.13, 0.06, 0.03), 0.5), "oak": lambda: P("brown_planks_05", 0.6, (0.075, 0.035, 0.016), 0.85),
        "tile": lambda: P("red_sandstone_tiles", 0.8, (0.30, 0.09, 0.04), 0.6), "thatch": lambda: P("hessian_230", 1.6, (0.30, 0.20, 0.09), 0.5),
        "mud": lambda: P("clay_plaster", 0.5, (0.40, 0.26, 0.15), 0.45), "sack": lambda: P("hessian_230", 2.5, (0.36, 0.25, 0.13), 0.4),
        "canvas": lambda: P("denim_fabric", 1.0, (0.62, 0.56, 0.44), 0.9), "silk": lambda: P("denim_fabric", 1.5, (0.17, 0.008, 0.010), 0.97),
        "carpet": lambda: P("denim_fabric", 0.8, (0.09, 0.006, 0.010), 0.97), "marble": lambda: N((0.55, 0.52, 0.46), (0.74, 0.71, 0.64), 2.2, 0.32, bump=0.04),
        "gold": lambda: N((0.45, 0.26, 0.06), (0.7, 0.45, 0.13), 20, 0.3, 1.0, 0.1), "pepper": lambda: N((0.010, 0.007, 0.005), (0.055, 0.035, 0.022), 55, 0.8, bump=1.2),
        "ginger": lambda: N((0.35, 0.22, 0.10), (0.5, 0.34, 0.17), 30, 0.9, bump=0.8), "boat": lambda: P("weathered_brown_planks", 0.6, bright=0.8),
        "dark": lambda: kit.mat("sc_dark", (0.012, 0.009, 0.007), 0.9), "paper": lambda: kit.mat("sc_paper", (0.62, 0.54, 0.40), 0.9),
        "flame": lambda: kit.mat("sc_flame", (1, 0.55, 0.16), 1, emit=22), "glass": lambda: kit.mat("sc_glass", (0.75, 0.86, 1.0), 1, emit=3.2),
        "soil": lambda: P("dry_ground_01", 0.25, (0.26, 0.145, 0.075), 0.75, res="2k"), "earth": lambda: P("dry_mud_field_001", 0.22, (0.30, 0.20, 0.10), 0.8, res="2k"),
        "grass": lambda: P("dry_mud_field_001", 0.22, (0.10, 0.115, 0.035), 0.8, res="2k"), "paving": lambda: P("cobblestone_floor_04", 0.35, (0.25, 0.20, 0.14), 0.6),
        "tiles_red": lambda: P("red_sandstone_tiles", 0.4, (0.20, 0.05, 0.03), 0.6, -0.2),
    }[name]()


def link(name, me, parent=None, at=(0, 0, 0)):
    o = bpy.data.objects.new(name, me)
    o.parent, o.location = parent, at
    bpy.context.scene.collection.objects.link(o)
    return o


def group(name, x, y, z, turn=0):
    q = kit.empty(name)
    q.location, q.rotation_euler = (x, y, z), (0, 0, R(turn))
    return q


# ------------------------------------------------------------------ flags
FLAGS = {   # colours and a rule (u, v in 0..1) -> index
    "portugal": (((0.72, 0.68, 0.60), (0.45, 0.02, 0.015)), lambda u, v: int(_pattee(u, v))),
    "england": (((0.72, 0.70, 0.66), (0.48, 0.015, 0.02)), lambda u, v: int(abs(u - 0.5) < 0.07 or abs(v - 0.5) < 0.10)),
    "company": (((0.72, 0.70, 0.66), (0.48, 0.015, 0.02)), lambda u, v: int((abs(u - 0.2) < 0.03 or abs(v - 0.76) < 0.045)) if u < 0.4 and v > 0.52 else int(int(v * 11) % 2 == 0)),
    "dutch": (((0.50, 0.06, 0.02), (0.72, 0.70, 0.66), (0.02, 0.05, 0.22)), lambda u, v: 0 if v > 0.667 else 1 if v > 0.333 else 2),
    "france": (((0.74, 0.72, 0.66), (0.55, 0.36, 0.06)), lambda u, v: int(any((abs(u - a) / 0.05) ** 2 + (abs(v - b) / 0.09) ** 2 < 1 for a, b in ((0.25, 0.72), (0.5, 0.72), (0.75, 0.72), (0.37, 0.35), (0.63, 0.35))))),
    "danish": (((0.48, 0.015, 0.02), (0.72, 0.70, 0.66)), lambda u, v: int(abs(u - 0.38) < 0.06 or abs(v - 0.5) < 0.09)),
    "mughal": (((0.03, 0.16, 0.07), (0.60, 0.40, 0.08)), lambda u, v: int((u - 0.4) ** 2 / 0.028 + (v - 0.5) ** 2 / 0.06 < 1)),
    "bijapur": (((0.55, 0.36, 0.04), (0.03, 0.16, 0.07)), lambda u, v: int(v < 0.2 or v > 0.8)),
    "maratha": (((0.62, 0.20, 0.01),), lambda u, v: 0),
    "egypt": (((0.60, 0.42, 0.06), (0.35, 0.02, 0.02)), lambda u, v: int((u - 0.45) ** 2 / 0.03 + (v - 0.5) ** 2 / 0.07 < 1)),
    "red": (((0.42, 0.015, 0.012),), lambda u, v: 0),
}


def _pattee(u, v):
    cx, cz = abs(u - 0.5) * 3.87, abs(v - 0.5) * 2.58
    return (cx < 0.24 + 0.14 * cz ** 3 and cz < 1) or (cz < 0.24 + 0.14 * cx ** 3 and cx < 1)


def flag(kind, at, height, fps, size=1.0, parent=None, pole=True, seed=0.0, start=None):
    """A waving flag on a pole. start: (lowered until, raised by) seconds, to hoist it during the shot."""
    root = kit.empty("flag")
    root.location, root.parent = at, parent
    if pole:
        kit.cyl("flagpole", (0, 0, height / 2), 0.045 * max(1, size * 0.8), height, mat("teak"), parent=root, verts=10)
    cols, rule = FLAGS[kind]
    nx, ny, w, h = 36, 24, 2.4 * size, 1.6 * size
    base = [(w * i / nx, h * j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    me = bpy.data.meshes.new("flag")
    me.from_pydata([(x, 0, z) for x, z in base], [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)])
    for k, c in enumerate(cols):
        me.materials.append(bpy.data.materials.get(f"fl_{kind}{k}") or re3.pbr(f"fl_{kind}{k}", "denim_fabric", 1.0, c, 0.95))
    for p in me.polygons:
        p.use_smooth, p.material_index = True, rule(p.center.x / w, p.center.z / h)
    o = link("flag", me, root, (0.05, 0, height - h - 0.08))

    def wave(f):
        t = (f - 1) / fps + seed
        for v, (x, z) in zip(me.vertices, base):
            q = x / size
            v.co = (x * 0.97, size * 0.16 * q * math.sin(q * 2.6 - t * 5.5 + z / size * 0.6), z - size * (0.05 * q * q - 0.03 * math.sin(q * 3 - t * 5)))
        me.update()
        if start:
            k = min(1, max(0, ((f - 1) / fps - start[0]) / (start[1] - start[0])))
            o.location.z = 1.0 + (height - h - 1.08) * k * k * (3 - 2 * k)
    TICKS.append(wave)
    return root


# ------------------------------------------------------------------ buildings
def arch_wall(w, h, ow, spring, thick, m, parent, at=(0, 0, 0), point=0.62):
    """A wall w wide and h high with a pointed arch opening ow wide, centred on x = 0."""
    n, half = 14, ow / 2
    curve = [(-half, 0.0), (-half, spring)]
    for k in range(1, n):
        a = k / n
        u = 1 - abs(2 * a - 1)
        curve.append((-half + ow * a, spring + ow * point * math.sin(u * math.pi / 2) ** 0.75))
    curve += [(half, spring), (half, 0.0)]
    outer = [(-w / 2 if x < 0 else w / 2, 0.0) if z == 0 else (x if abs(x) < half else math.copysign(w / 2, x), h) for x, z in curve]
    outer[1], outer[-2] = (-w / 2, h), (w / 2, h)
    bm = bmesh.new()
    fr = [[bm.verts.new((x, y, z)) for x, z in line] for y in (-thick / 2, thick / 2) for line in (curve, outer)]
    for i in range(len(curve) - 1):
        for a, b in ((fr[0], fr[1]), (fr[3], fr[2]), (fr[2], fr[0]), (fr[1], fr[3])):
            q = (a[i], a[i + 1], b[i + 1], b[i])
            try:
                bm.faces.new(q)
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("arch")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return link("arch", me, parent, at)


def p_fort(cx, a):
    """[x, y, width, height, flag, material, turn]: a gated curtain wall with corner bastions, cannon and a flag, facing -Y."""
    x, y, w, h, fl, m, turn = (*a, *(0, 40, 40, 6, None, "stone", 0)[len(a):])[:7]
    q = group("fort", x, y, cx.z(x, y) - 0.3, turn)
    st = mat(m)
    arch_wall(8, h + 1.6, 3.4, 2.6, 2.6, st, q)
    block("gate", (0, 0.6, 2.4), (3.4, 0.2, 4.8), mat("teak"), 0.02, q)
    for sd in (-1, 1):
        L = w / 2 - 4
        block("curtain", (sd * (4 + L / 2), 0.2, h / 2), (L, 2.2, h), st, 0.05, q)
        block("cornice", (sd * (4 + L / 2), -0.95, h - 1.15), (L, 0.24, 0.28), st, 0.04, q)
        for k in range(int(L / 1.9)):
            if k % 3 == 1 and L > 8:
                cx.K_cannon((sd * (4 + (k + 0.5) * 1.9), -0.4, h - 0.2), 180, 0.9, q)
            else:
                block("merlon", (sd * (4 + (k + 0.5) * 1.9), -0.5, h + 0.55), (1.15, 0.8, 1.1), st, 0.06, q)
        kit.cyl("bastion", (sd * (w / 2 + 1), -1.2, h / 2 + 0.5), 4.2, h + 1, st, parent=q, verts=10)
        for k in range(10):
            an = 2 * math.pi * (k + 0.5) / 10
            block("merlon", (sd * (w / 2 + 1) + 3.7 * math.cos(an), -1.2 + 3.7 * math.sin(an), h + 1.5), (0.8, 1.1, 1.0), st, 0.06, q).rotation_euler.z = an
        block("side", (sd * (w / 2 + 1), 16, h / 2), (2.2, 32, h), st, 0.05, q)
    rng = random.Random(int(w))
    for i in range(5):                          # barracks and stores behind the wall
        hh = h + rng.uniform(1.5, 4)
        block("inner", (-w / 2 + 5 + i * (w - 10) / 4, 12 + rng.uniform(0, 5), hh / 2), (w / 6, 7, hh), mat("white"), 0.05, q)
        r = block("roof", (-w / 2 + 5 + i * (w - 10) / 4, 12, hh + 0.5), (w / 6 + 1, 8, 1.0), mat("tile"), 0.3, q)
        r.scale.x = 1
    if fl:
        hoist = a[7] if len(a) > 7 else None
        flag(fl, (w / 2 + 1 if len(a) <= 8 else a[8], -1.2, h + 1), 9, cx.fps, 2.2, q, start=[t * cx.dur for t in hoist] if hoist else None)


def p_wall(cx, a):
    """[x, y, length, height, material, turn, breach]: a plain battlemented wall; breach leaves a heap of rubble in the middle."""
    x, y, w, h, m, turn, br = (*a, *(0, 30, 60, 7, "stone", 0, 0)[len(a):])
    q, st, rng = group("wall", x, y, cx.z(x, y) - 0.2, turn), mat(m), random.Random(3)
    gap = 3.6 if br else 0
    for sd in (-1, 1) if br else (0,):
        L = w / 2 - gap if br else w
        ox = sd * (gap + L / 2)
        block("wall", (ox, 0, h / 2), (L, 2.2, h), st, 0.05, q)
        for k in range(int(L / 1.7)):
            block("merlon", (ox - L / 2 + (k + 0.5) * 1.7, -0.7, h + 0.5), (1.0, 0.7, 1.0), st, 0.05, q)
    for k in range(60 if br else 0):
        r, d = rng.uniform(0.25, 1.0), rng.uniform(0, 1)
        o = block("rubble", (rng.uniform(-4, 4), -1.5 - d * 4 + rng.uniform(0, 4), max(0.1, (1 - d) * 1.6 * rng.random())), (r * 1.3, r, r * 0.8), st, 0.05, q)
        o.rotation_euler = [rng.uniform(0, 3) for _ in range(3)]
    for sd in (-1, 1):
        kit.cyl("tower", (sd * w / 2, 0, (h + 3) / 2), 3.0, h + 3, st, parent=q, verts=12)
        kit.cyl("cap", (sd * w / 2, 0, h + 3.2), 3.3, 0.5, st, parent=q, verts=12)


def p_shed(cx, a):
    """[x, y, width, depth, height, turn, sacks]: a warehouse with an open front on posts."""
    x, y, w, d, h, turn, sacks = (*a, *(0, 9, 14, 6, 3.3, 0, 1)[len(a):])
    q = group("shed", x, y, cx.z(x, y), turn)
    block("back", (0, d, h / 2), (w, 0.3, h), mat("lime"), 0.03, q)
    for sd in (-1, 1):
        block("side", (sd * w / 2, d / 2 + 0.6, h / 2), (0.3, d - 1.2, h), mat("lime"), 0.03, q)
        o = block("roof", (0, d / 2 + sd * (d / 4 + 0.35), h + 0.95), (w + 1.4, d / 2 + 1.5, 0.12), mat("tile"), 0.02, q)
        o.rotation_euler.x = R(-sd * 24)
        me = bpy.data.meshes.new("gable")
        me.from_pydata([(sd * w / 2, 0.1, h), (sd * w / 2, d, h), (sd * w / 2, d / 2, h + 1.35)], [], [(0, 1, 2)])
        me.materials.append(mat("lime"))
        link("gable", me, q)
    block("floor", (0, d / 2, 0.10), (w + 0.4, d + 0.6, 0.2), mat("laterite"), 0.03, q)
    n = max(3, int(w / 2.6))
    for i in range(n + 1):
        block("post", (-w / 2 + i * w / n, 0, h / 2), (0.2, 0.2, h), mat("teak"), 0.02, q)
    block("lintel", (0, 0, h), (w + 0.4, 0.26, 0.26), mat("teak"), 0.02, q)
    rng = random.Random(6)
    cols = int((w - 1.5) / 1.15)
    for i in range(cols * 3 if sacks else 0):
        r, c = divmod(i, cols)
        o = kit.sph("bale", (-w / 2 + 1.2 + c * 1.15 + (0.5 if r % 2 else 0), d * 0.55 + rng.uniform(-0.1, 0.1), 0.52 + r * 0.58), 1.0, mat("sack"), scale=(0.60, 0.44, 0.36))
        o.parent, o.rotation_euler = q, (0, 0, rng.uniform(-0.15, 0.15))


def p_town(cx, a):
    """[x, y, width, count, material]: a street of flat-roofed houses facing -Y."""
    x, y, w, n, m = (*a, *(0, 40, 80, 9, "white")[len(a):])
    rng = random.Random(n)
    for i in range(n):
        px, py = x - w / 2 + (i + 0.5) * w / n + rng.uniform(-1, 1), y + rng.uniform(0, 6)
        house((px, py, cx.z(px, py) - 0.1), (rng.uniform(0.7, 0.95) * w / n, 6, rng.uniform(4.6, 8)), mat(m), rng.uniform(-6, 6) + (180 if cx.set == "shore" else 0), i)


def p_huts(cx, a):
    for x, y, t in a:
        hut((x, y, cx.z(x, y) - 0.05), t, mat("thatch"), mat("mud"))


def p_palms(cx, a):
    """[[x, y, height], ...] or [n, x0, x1, y0, y1]."""
    if a and not isinstance(a[0], (list, tuple)):
        rng, (n, x0, x1, y0, y1) = random.Random(int(a[0])), a
        a = [(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(7.5, 11)) for _ in range(n)]
    for i, (x, y, h) in enumerate(a):
        sea.palm((x, y, cx.z(x, y) - 0.1), h, 1.4 + (i * 0.7) % 1.4, i * 77 % 360, i, 1.1, cx.fps)


def p_tents(cx, a):
    """[[x, y, size, turn], ...]: striped-canopy campaign tents."""
    for x, y, s, t in a:
        q = group("tent", x, y, cx.z(x, y), t)
        for i, (z0, z1, r0, r1, m) in enumerate(((0, 1.9, 2.3, 2.1, "canvas"), (1.9, 3.7, 2.5, 0.08, "silk" if int(x) % 2 else "canvas"))):
            bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r0 * s, radius2=r1 * s, depth=(z1 - z0) * s, location=(0, 0, (z0 + z1) / 2 * s))
            o = bpy.context.object
            o.parent = q
            o.data.materials.append(mat(m))
        block("flap", (0, -2.2 * s, 0.85 * s), (1.0 * s, 0.25 * s, 1.7 * s), mat("dark"), 0.02, q)
        kit.sph("finial", (0, 0, 3.75 * s), 0.10 * s, mat("gold")).parent = q


def p_church(cx, a):
    x, y, s, turn = (*a, *(0, 40, 1, 0)[len(a):])
    q = group("church", x, y, cx.z(x, y), turn)
    w, h = 11 * s, 9 * s
    block("nave", (0, 9 * s, h / 2), (w, 18 * s, h), mat("white"), 0.05, q)
    me = bpy.data.meshes.new("gable")
    me.from_pydata([(-w / 2, -0.1, h), (w / 2, -0.1, h), (0, -0.1, h + 4 * s), (-w / 2, 18 * s, h), (w / 2, 18 * s, h), (0, 18 * s, h + 4 * s)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)])
    me.materials.append(mat("white"))
    link("gable", me, q)
    for sd in (-1, 1):
        block("tower", (sd * w * 0.52, 1.5 * s, h * 0.7), (3 * s, 3 * s, h * 1.4), mat("white"), 0.05, q)
        block("belfry", (sd * w * 0.52, -0.02, h * 1.18), (1.1 * s, 0.1, 2 * s), mat("dark"), 0.02, q)
        kit.sph("dome", (sd * w * 0.52, 1.5 * s, h * 1.4), 1.6 * s, mat("lime")).parent = q
    block("door", (0, -0.03, 1.7 * s), (2 * s, 0.12, 3.4 * s), mat("teak"), 0.02, q)
    kit.cyl("rose", (0, -0.03, 6.4 * s), 0.9 * s, 0.1, mat("dark"), parent=q, verts=24).rotation_euler.x = R(90)
    block("cross", (0, 0, h + 5.2 * s), (0.22 * s, 0.22 * s, 2.4 * s), mat("gold"), 0.02, q)
    block("cross", (0, 0, h + 5.6 * s), (1.3 * s, 0.22 * s, 0.22 * s), mat("gold"), 0.02, q)


def p_gate(cx, a):
    """[x, y, scale, turn]: a Mughal gateway of red sandstone and marble with domed kiosks."""
    x, y, s, turn = (*a, *(0, 40, 1, 0)[len(a):])
    q = group("gate", x, y, cx.z(x, y), turn)
    arch_wall(13 * s, 13 * s, 6.4 * s, 5.2 * s, 3 * s, mat("red_stone"), q)
    block("dark", (0, 1.7 * s, 5 * s), (7 * s, 0.2, 10 * s), mat("dark"), 0.02, q)
    block("band", (0, -1.55 * s, 11.6 * s), (12.6 * s, 0.14, 0.5 * s), mat("marble"), 0.02, q)
    for sd in (-1, 1):
        block("wing", (sd * 13 * s, 0.6 * s, 4.4 * s), (13 * s, 2.4 * s, 8.8 * s), mat("red_stone"), 0.05, q)
        for k in range(2):
            block("niche", (sd * (9.8 + 6 * k) * s, -0.64 * s, 3.4 * s), (3 * s, 0.1, 5 * s), mat("dark"), 0.3, q)
        block("strip", (sd * 6.0 * s, -1.55 * s, 6 * s), (0.4 * s, 0.14, 11 * s), mat("marble"), 0.02, q)
        for px in (5.6, 19):
            h0 = 13 * s if px < 8 else 8.8 * s
            for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                kit.cyl("post", (sd * px * s + u * 0.7 * s, v * 0.7 * s, h0 + 0.9 * s), 0.11 * s, 1.8 * s, mat("red_stone"), parent=q, verts=10)
            block("eave", (sd * px * s, 0, h0 + 1.9 * s), (2.6 * s, 2.6 * s, 0.16 * s), mat("red_stone"), 0.02, q)
            o = kit.sph("chhatri", (sd * px * s, 0, h0 + 2.1 * s), 1.0 * s, mat("marble"), scale=(1, 1, 0.95))
            o.parent = q
            kit.cyl("spire", (sd * px * s, 0, h0 + 3.3 * s), 0.05 * s, 0.9 * s, mat("gold"), parent=q, verts=8)


def p_cannon(cx, a):
    for x, y, t, *s in a:
        cx.K_cannon((x, y, cx.z(x, y)), t, s[0] if s else 1.3)


def p_flag(cx, a):
    """[kind, x, y, height, size, [lowered until, raised by]]"""
    kind, x, y, h, s, st = (*a, *("red", 0, 0, 7, 1, None)[len(a):])
    flag(kind, (x, y, cx.z(x, y)), h, cx.fps, s, start=[t * cx.dur for t in st] if st else None)


def p_sacks(cx, a):
    for i, (x, y, r, *k) in enumerate(a):
        sack_open((x, y, cx.z(x, y)), r, mat(k[0] if k else "pepper"), mat("sack"), i)


def p_bales(cx, a):
    """[x, y, columns, rows, turn]: stacked cloth or spice bales."""
    x, y, n, m, t = (*a, *(0, 0, 5, 2, 0)[len(a):])
    q, rng = group("bales", x, y, cx.z(x, y), t), random.Random(n)
    for r in range(m):
        for c in range(n - r):
            o = kit.sph("bale", ((c + r * 0.5) * 1.12, rng.uniform(-0.1, 0.1), 0.36 + r * 0.58), 1.0, mat("sack"), scale=(0.6, 0.44, 0.36))
            o.parent, o.rotation_euler = q, (0, 0, rng.uniform(-0.2, 0.2))


def p_goods(cx, a):
    """[[asset, x, y, turn, scale, z], ...] from Poly Haven."""
    for n, x, y, *r in a:
        t, s, z = (*r, *(0, 1.1, 0)[len(r):])
        sea.asset({"crate": "wooden_crate_01", "barrels": "wooden_barrels_01", "table": "WoodenTable_01", "pot": "brass_pot_01"}.get(n, n), (x, y, cx.z(x, y) + z), t, s)


def p_table(cx, a):
    """[x, y, turn, dressing]: a table with papers, inkpot and candles."""
    x, y, t = (*a, *(0, 4.6, 0)[len(a):])[:3]
    q = group("table", x, y, cx.z(x, y), t)
    block("top", (0, 0, 0.80), (2.3, 1.05, 0.07), mat("oak"), 0.02, q)
    block("cloth", (0, 0, 0.80), (2.36, 0.7, 0.085), mat("silk"), 0.02, q)
    for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        kit.cyl("leg", (u * 1.0, v * 0.42, 0.4), 0.05, 0.8, mat("oak"), parent=q, verts=12)
    for px, py, w, h, an in ((0.1, -0.1, 0.42, 0.55, 8), (-0.55, 0.12, 0.3, 0.42, -14), (0.6, 0.1, 0.26, 0.36, 30)):
        block("paper", (px, py, 0.850), (w, h, 0.008), mat("paper"), 0.002, q).rotation_euler.z = R(an)
    kit.cyl("inkpot", (0.45, -0.25, 0.88), 0.035, 0.07, mat("dark"), parent=q, verts=14)
    for px in (-0.95, 0.95):
        kit.cyl("stick", (px, 0.3, 0.96), 0.02, 0.24, mat("gold"), parent=q, verts=10)
        kit.cyl("candle", (px, 0.3, 1.13), 0.014, 0.14, mat("paper"), parent=q, verts=10)
        kit.sph("flame", (px, 0.3, 1.225), 0.012, mat("flame"), scale=(1, 1, 2.6)).parent = q
    fire_glow((x, y, cx.z(x, y) + 1.5), cx.sc, cx.fps, 22, 0.12)


def p_umbrella(cx, a):
    x, y, h = (*a, 2.45)[:3]
    z = cx.z(x, y)
    kit.cyl("umbrella_pole", (x, y, z + h * 0.55), 0.025, h * 1.1, mat("gold"), verts=10)
    bm, nn = bmesh.new(), 40
    rows = [[bm.verts.new((r * math.cos(6.2832 * k / nn), r * math.sin(6.2832 * k / nn), hh)) for k in range(nn)] for r, hh in ((0.02, 0.62), (0.5, 0.50), (0.95, 0.27), (1.15, 0.06), (1.16, -0.14))]
    for p, q in zip(rows, rows[1:]):
        for k in range(nn):
            bm.faces.new((p[k], p[(k + 1) % nn], q[(k + 1) % nn], q[k])).smooth = True
    me = bpy.data.meshes.new("umbrella")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat("silk"))
    um = link("umbrella", me, None, (x, y, z + h))
    kit.sph("finial", (x, y, z + h + 0.69), 0.07, mat("gold"))
    TICKS.append(lambda f: setattr(um, "rotation_euler", (R(2 * math.sin(f / cx.fps * 1.6)), R(2 * math.cos(f / cx.fps * 1.3)), 0)))


def p_trees(cx, a):
    """[[x, y, size], ...]: leafy shade trees made of clustered crowns."""
    leaf = bpy.data.materials.get("sc_leaf") or re3.noisy("sc_leaf", (0.012, 0.03, 0.008), (0.05, 0.095, 0.022), 5, 0.8, bump=1.0)
    for i, (x, y, s) in enumerate(a):
        rng, z = random.Random(i), cx.z(x, y)
        kit.cyl("trunk", (x, y, z + 1.6 * s), 0.28 * s, 3.4 * s, mat("teak"), verts=12)
        tex = bpy.data.textures.get("crown") or bpy.data.textures.new("crown", "CLOUDS")
        tex.noise_scale = 0.5
        for k in range(9):
            r = rng.uniform(1.0, 1.7) * s
            o = kit.sph("crown", (x + rng.uniform(-1.9, 1.9) * s, y + rng.uniform(-1.9, 1.9) * s, z + (4.0 + rng.uniform(-0.6, 1.5)) * s), r, leaf, scale=(1, 1, 0.75))
            d = o.modifiers.new("d", "DISPLACE")
            d.texture, d.strength, d.texture_coords = tex, 0.9 * s, "GLOBAL"


def p_yantra(cx, a):
    """[x, y, scale, turn]: a great masonry sundial, a stair-backed wall between two marble quadrants."""
    x, y, s, turn = (*a, *(0, 22, 1, 0)[len(a):])
    q = group("yantra", x, y, cx.z(x, y), turn)
    me = bpy.data.meshes.new("gnomon")
    w, n, h = 0.9 * s, 12 * s, 9.5 * s
    me.from_pydata([(sd * w, py, pz) for sd in (-1, 1) for py, pz in ((0, 0), (n, 0), (n, h))], [], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (0, 3, 5, 2)])
    me.materials.append(mat("tiles_red"))
    link("gnomon", me, q)
    for k in range(22):                                # the stair runs up the slope
        block("step", (0, (k + 0.6) / 22 * n, (k + 0.6) / 22 * h + 0.05 * s), (1.0 * s, n / 24, 0.32 * s), mat("lime"), 0.01, q)
    kit.cyl("kiosk", (0, n * 0.95, h + 0.9 * s), 0.8 * s, 1.8 * s, mat("lime"), parent=q, verts=8)
    kit.sph("dome", (0, n * 0.95, h + 1.8 * s), 0.95 * s, mat("lime")).parent = q
    for sd in (-1, 1):                                 # quarter circles that catch the shadow
        for k in range(16):
            t = R(3 + 87 * k / 15)
            o = block("quadrant", (sd * (w + 5.4 * s * math.sin(t)), n * 0.45, 5.7 * s - 5.4 * s * math.cos(t)), (0.72 * s, 2.0 * s, 0.35 * s), mat("marble"), 0.01, q)
            o.rotation_euler.y = -sd * t
        block("pier", (sd * (w + 5.5 * s), n * 0.45, 2.7 * s), (0.7 * s, 1.6 * s, 5.4 * s), mat("tiles_red"), 0.03, q)


def p_loom(cx, a):
    """[[x, y, turn], ...]: a handloom with a white warp and a roll of finished cloth."""
    for x, y, t in a:
        q = group("loom", x, y, cx.z(x, y), t)
        for u in (-0.75, 0.75):
            for v, hh in ((-0.7, 0.75), (0.9, 1.9)):
                block("post", (u, v, hh / 2), (0.09, 0.09, hh), mat("teak"), 0.01, q)
            block("side", (u, 0.1, 0.62), (0.07, 1.7, 0.08), mat("teak"), 0.01, q)
        for v, zz in ((-0.7, 0.70), (0.9, 1.85), (0.9, 0.66)):
            kit.cyl("beam", (0, v, zz), 0.06, 1.6, mat("teak"), parent=q, verts=12).rotation_euler.y = R(90)
        block("warp", (0, 0.1, 0.70), (1.25, 1.6, 0.012), mat("canvas"), 0.002, q)
        kit.cyl("roll", (0, -0.7, 0.66), 0.13, 1.28, mat("canvas"), parent=q, verts=18).rotation_euler.y = R(90)
        reed = kit.empty("reed")                       # the swinging comb that beats the weft home
        reed.parent = q
        for zz in (-0.16, 0.22):
            block("rail", (0, 0, zz), (1.4, 0.05, 0.06), mat("teak"), 0.01, reed)
        for k in range(20):
            block("dent", ((k - 9.5) * 0.068, 0, 0.03), (0.012, 0.02, 0.36), mat("teak"), 0.001, reed)
        TICKS.append(lambda f, o=reed, ph=x: setattr(o, "location", (0, 0.10 + 0.24 * math.sin(f / cx.fps * 5 + ph), 0.86)))


PIECES = {k[2:]: v for k, v in list(globals().items()) if k.startswith("p_")}


# ------------------------------------------------------------------ interiors
def hall(cx, s):
    """A Mughal audience hall: red sandstone arches, a raised marble throne and carpets. Throne at y = 8."""
    rich = s.get("style", "mughal")
    col, trimc = (mat("red_stone"), mat("marble")) if rich == "mughal" else (mat("white"), mat("gold")) if rich == "white" else (mat("teak"), mat("gold"))
    H.props.floor(mat("tiles_red") if rich != "white" else mat("marble"), size=70)
    block("carpet", (0, 1.8, 0.012), (2.3, 9.6, 0.02), mat("carpet"), 0.005)
    for sd in (-1, 1):
        block("border", (sd * 1.05, 1.8, 0.016), (0.12, 9.6, 0.02), mat("gold"), 0.004)
        for k in range(4):                    # arcades left and right
            arch_wall(3.6, 5.2, 2.6, 2.3, 0.42, col, None, (sd * 4.4, -4.4 + 3.6 * k + 1.8, 0)).rotation_euler.z = R(90)
        block("beam", (sd * 4.4, 2.8, 5.35), (0.7, 15, 0.35), trimc, 0.03)
        for k in range(5):
            y = -4.4 + 3.6 * k
            for r, z, h in ((0.34, 0.18, 0.36), (0.27, 2.2, 0.12), (0.22, 1.2, 2.2)):
                kit.cyl("pillar", (sd * 4.4, y, z), r, h, trimc if h < 1 else col, verts=12)
        fire_glow((sd * 2.2, 6.0, 1.7), cx.sc, cx.fps, 45, 0.15)
        kit.cyl("stem", (sd * 2.2, 6.0, 0.7), 0.03, 1.4, mat("gold"), verts=12)
        kit.cyl("tray", (sd * 2.2, 6.0, 1.4), 0.15, 0.04, mat("gold"), verts=24)
        kit.sph("flame", (sd * 2.2, 6.0, 1.48), 0.03, mat("flame"), scale=(1, 1, 2.4))
    arch_wall(9.2, 5.4, 3.4, 2.5, 0.4, col, None, (0, 9.6, 0))
    block("back", (0, 9.95, 2.7), (9.2, 0.2, 5.4), trimc, 0.02)
    if s.get("roof", True):
        block("ceiling", (0, 2.6, 5.7), (9.8, 15.5, 0.2), mat("teak"))
        for y in np.arange(-4, 9.6, 1.3):
            block("rafter", (0, y, 5.52), (9.2, 0.16, 0.2), mat("teak"))
    block("dais", (0, 7.9, 0.24), (4.0, 2.7, 0.48), mat("marble"), 0.03)
    block("step", (0, 6.35, 0.12), (2.4, 0.5, 0.24), mat("marble"), 0.03)
    block("throne", (0, 8.1, 0.70), (1.7, 1.1, 0.44), mat("gold"), 0.05)
    block("cushion", (0, 8.1, 0.94), (1.6, 1.0, 0.12), mat("silk"), 0.06)
    block("bolster", (0, 8.62, 1.25), (1.55, 0.22, 0.75), mat("silk"), 0.1)
    for u in (-1, 1):
        for v in (7.4, 8.8):
            kit.cyl("post", (u * 1.3, v, 1.9), 0.045, 2.9, mat("gold"), verts=12)
    block("canopy", (0, 8.1, 3.38), (3.0, 1.9, 0.08), mat("silk"), 0.02)
    for x in np.arange(-1.45, 1.46, 0.18):
        kit.sph("tassel", (x, 7.16, 3.26), 0.045, mat("gold"), scale=(1, 1, 1.8))
    if s.get("jali", True):
        for x, y, h, l, t in ((-9, 3, 8, 1.4, 30), (9.5, 0, 8, 1.8, 80), (-10, -5, 7, 1.0, 10), (10, 8, 8, 1, 200)):
            sea.palm((x, y, 0), h, l, t, int(h + x), 1, cx.fps)
        for sd in (-1, 1):
            block("garden_wall", (sd * 14, 2, 2.2), (0.6, 30, 4.4), mat("red_stone"), 0.05)
    area((0.4, 1.0, 4.6), (-0.4, 5.5, -3.4), 160, 2.2, (1, 0.82, 0.62), cx.sc)


def room(cx, s):
    """A panelled European chamber with tall windows on the left and a long table. The far wall is at y = 7."""
    H.props.floor(mat("oak"), size=40)
    pan = mat("oak") if s.get("style", "oak") == "oak" else mat("white")
    block("far", (0, 7.1, 2.3), (9, 0.2, 4.6), pan, 0.02)
    block("right", (4.4, 1, 2.3), (0.2, 13, 4.6), pan, 0.02)
    for x in np.arange(-3.9, 4, 1.3):
        block("panel", (x, 6.97, 0.95), (1.06, 0.06, 1.3), pan, 0.05)
        block("panel", (x, 6.97, 2.95), (1.06, 0.06, 2.2), pan, 0.05)
    for y in np.arange(-4.5, 7, 1.3):
        block("panel", (4.28, y, 0.95), (0.06, 1.06, 1.3), pan, 0.05)
        block("panel", (4.28, y, 2.95), (0.06, 1.06, 2.2), pan, 0.05)
    for y in (-3.2, 0.2, 3.6):                              # window bays: light falls in from the left
        block("glass", (-4.5, y, 2.35), (0.05, 1.7, 2.9), mat("glass"), 0.01).visible_shadow = False
        for v in (-0.85, -0.28, 0.28, 0.85):
            block("mullion", (-4.4, y + v, 2.35), (0.08, 0.06, 2.9), mat("oak"), 0.01)
        for zz in (0.95, 1.65, 2.35, 3.05, 3.8):
            block("mullion", (-4.4, y, zz), (0.08, 1.75, 0.05), mat("oak"), 0.01)
        area((-4.1, y, 2.4), (3.2, 0.3, -1.3), 170, 1.7, (0.86, 0.93, 1.0) if s.get("cool") else (1, 0.92, 0.78), cx.sc)
    for y in (-5.0, -1.5, 1.9, 5.4, 6.6):
        block("pier", (-4.45, y, 2.3), (0.26, 1.7 if y not in (5.4, 6.6) else 1.9, 4.6), pan, 0.02)
    block("sill", (-4.45, 1, 0.45), (0.26, 13, 0.95), pan, 0.02)
    block("ceiling", (0, 1, 4.65), (9.2, 13, 0.12), mat("white"))
    for y in np.arange(-4, 7, 1.7):
        block("beam", (0, y, 4.5), (9, 0.24, 0.26), mat("oak"), 0.02)
    block("rug", (0, 2.6, 0.012), (4.2, 5.4, 0.02), mat("carpet"), 0.01)
    if s.get("arms"):                                       # a banner on the far wall
        flag(s["arms"], (-1.2, 6.45, 0.2), 4.3, cx.fps, 1.0, pole=False)


def area(at, d, energy, size, color, scene):
    l = bpy.data.lights.new("area", "AREA")
    l.energy, l.size, l.color = energy, size, color
    o = bpy.data.objects.new("area", l)
    o.location, o.rotation_euler = at, V(d).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    scene.collection.objects.link(o)


# ------------------------------------------------------------------ the scene
class Context:
    def __init__(self, spec, frames, ctx):
        self.spec, self.frames, self.fps, self.B = spec, frames, ctx["fps"], ctx["bundle"]
        self.dur, self.set, self.ground = frames / ctx["fps"], spec.get("set", "land"), None
        self._gun = None

    def z(self, x, y):
        if self.ground is None:
            return 0.0
        return (self.ground.ray_cast(V((x, y, 30)), V((0, 0, -1)))[0] or V((x, y, 0))).z

    def K_cannon(self, at, turn, scale, parent=None):
        if self._gun is None:
            self._gun = H.Kit.cannon(None)
        o = link("cannon", self._gun, parent, at)
        o.rotation_euler, o.scale = (0, 0, R(turn)), (scale,) * 3


def build_scene(spec, frames, ctx):
    re3.VARY = 0.25
    cx = Context(spec, frames, ctx)
    fps, B, dur, kind = cx.fps, cx.B, cx.dur, cx.set
    indoor = kind in ("hall", "room")
    sky, st, turn, sun, ex = LIGHT[spec.get("light", "late" if indoor else "day")]
    if kind == "hall":
        sun = ((0.8, 0.35, -0.42), sun[1] * 1.15, sun[2])
        ex += 0.3
    if kind == "room":
        sun, st, ex = None, st * 0.5, 0.55
    sc = cx.sc = begin(frames, ctx, sky, st, spec.get("sky_turn", turn), sun if not spec.get("sun") else (spec["sun"], sun[1], sun[2]), ex + spec.get("exposure", 0))
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 30), cam.get("shake", 0.015 if indoor else 0.04), cam.get("roll", 0))
    dark = spec.get("light") in ("night",)
    if kind in ("sea", "shore"):
        hz = haze_of(sky, st)
        rough = spec.get("wave", 0.8 if kind == "sea" else 0.6)
        sea.ocean(size=260, wave=rough, wind=8 + 2 * rough, fps=fps, color=(0.010, 0.05, 0.06) if not dark else (0.004, 0.01, 0.018), foam=0.12, haze=hz, far=(150, 950))
    if kind == "shore":
        b = sea.beach(220, 80, 0.075, -3.0)
        b.rotation_euler.z = R(180)
        cx.ground = mathutils.bvhtree.BVHTree.FromPolygons([V((-v.co.x, -v.co.y, v.co.z)) for v in b.data.vertices], [tuple(p.vertices) for p in b.data.polygons])
    elif kind == "land":
        g = spec.get("ground", "soil")
        if g == "field":
            H._ground((0, 0), 200)
        else:
            m = mat(g)
            sea.hazy(m, haze_of(sky, st), 60, 500, 0.9)
            H.props.floor(m, size=1600)
    elif kind == "hall":
        hall(cx, spec)
    elif kind == "room":
        room(cx, spec)
    for piece, *a in spec.get("build", ()):
        PIECES[piece](cx, a)

    smoke = H._smoke_mat((0.62, 0.59, 0.55), 0.38)
    flash, dust = fireball(), H.dust_mat()
    for i, s in enumerate(spec.get("ships", ())):
        ships(cx, s, i, smoke, flash)
    for i, s in enumerate(spec.get("dhows", ())):
        d = clash.Dhow(s["at"], s.get("turn", 0), s.get("knots", 0), 1.0, fps, seed=i * 1.7, wake=s.get("knots", 0) > 1)
        burn(cx, d, s, i, ((0.3, 0.5, 1.2, 3.2), (0.2, -4.6, 2.6, 2.4)))
        if s.get("flag"):
            flag(s["flag"], (0, -7.2, 3.0), 4.5, fps, 1.1, d.body, seed=i)
        sink(cx, d, s)
        for who, act, hold, x, y in s.get("crew", ()):
            k, w = cloth(who)
            A.Actor(k, B, w, (x, y, 1.0), s.get("face", 0), d.body, hold).play([(0, act, 0.8, None, s.get("face", 0))], fps, y)
    for i, s in enumerate(spec.get("boats", ())):
        boat(cx, s, i)

    for i, a in enumerate(spec.get("actors", ())):
        k, w = cloth(a["who"])
        x, y = a["at"]
        z = a.get("z", 0) + cx.z(x, y)
        if a.get("seat"):
            z += {"throne": 1.0 - 0.89 + 0.02}.get(a["seat"], a["seat"] if not isinstance(a["seat"], str) else 0)
        m = A.Actor(k, B, w, (x, y, z), a.get("turn", 0), None, a.get("hold"), a.get("scale", 1.0))
        beats = []
        for b in a.get("play", [[0, "idle"]]):
            t, act, rate, to, face = (*b, *(None,) * (5 - len(b)))
            if isinstance(act, dict):
                act = {**A.ACTIONS[act.get("base", "idle")](0), **{q: v for q, v in act.items() if q != "base"}}
            beats.append((t * dur, act, rate or (0.95 if act == "walk" else 0.5), tuple(to) if to else None, face if face is not None else (None if to else a.get("turn", 0))))
        for j in range(1, len(beats)):         # once a walk ends, keep facing the way it went unless told otherwise
            if beats[j][3] is None and len(a["play"][j]) < 5 and beats[j - 1][3]:
                prev = next((q[3] for q in beats[j - 2::-1] if q[3]), (x, y)) if j > 1 else (x, y)
                dx, dy = beats[j - 1][3][0] - prev[0], beats[j - 1][3][1] - prev[1]
                beats[j] = (*beats[j][:4], math.degrees(math.atan2(-dx, dy)))
        m.play(beats, fps, i * 0.37, sink=not a.get("seat"))

    cache, rng = {}, random.Random(spec.get("seed", 5))
    for c in spec.get("crowds", ()):
        for who in (c["who"] if isinstance(c["who"], list) else [c["who"]]):
            key = (who, c.get("do", "idle"), c.get("hold"))
            if key not in cache:
                k, w = cloth(who)
                static = key[1] == "march_spear" and c.get("still")
                cache[key] = A.Crowd(k, B, w, key[1], c.get("hold"), 1 if static else 12)
        keys = [(w, c.get("do", "idle"), c.get("hold")) for w in (c["who"] if isinstance(c["who"], list) else [c["who"]])]
        if "grid" in c:                       # columns, rows, spacing x, spacing y, centre x, front y
            n, m, dx, dy, x0, y0 = c["grid"]
            spots = [(x0 + (i - (n - 1) / 2) * dx, y0 - j * dy) for j in range(m) for i in range(n)]
            jit = c.get("jit", 0.06)
        elif "spots" in c:
            spots, jit = [tuple(p) for p in c["spots"]], 0
        else:
            (x0, x1, y0, y1), jit = c["box"], 0
            spots = []
            for _ in range(c["n"] * 30):      # nobody stands inside somebody else
                p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
                if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > c.get("gap", 0.8) ** 2 for q in spots):
                    spots.append(p)
                if len(spots) == c["n"]:
                    break
        drill = c.get("do") in ("march", "march_spear") and "grid" in c
        for i, p in enumerate(spots):
            x, y = p[0] + rng.uniform(-jit, jit), p[1] + rng.uniform(-jit, jit)
            t = p[2] if len(p) > 2 else c.get("turn", 0)
            if c.get("to"):                   # everybody heads for one point
                t = math.degrees(math.atan2(-(c["to"][0] - x) * c.get("pull", 0.7), c["to"][1] - y))
            t += 0 if drill else rng.uniform(-1, 1) * c.get("spread", 4)
            still = c.get("still")
            rate = 0 if still else c.get("rate", 1.0 if A.SPEED.get(c.get("do")) else 0.5) * (1 if drill else rng.uniform(0.92, 1.1))
            stop = c.get("stop")
            if c.get("line") is not None:     # stop on reaching this y
                sp = A.SPEED.get(c.get("do"), 1.4) * max(rate, 0.1) * max(0.2, abs(math.cos(R(t))))
                stop = max(0.3, abs(c["line"] - y) / sp + rng.uniform(-0.2, 0.2))
            elif stop is not None:
                stop = stop * dur
            cache[keys[i % len(keys)]].add((x, y, cx.z(x, y) + c.get("z", 0)), t, rate, c.get("move"), phase=0 if (still or drill) else None, fps=fps, start=c.get("start", 0) * dur, stop=stop,
                                           scale=1 if drill else rng.uniform(0.96, 1.04))

    if spec.get("riders"):
        kits = {}
        for i, r in enumerate(spec["riders"]):
            side = r.get("side", "mughal")
            if side not in kits:
                kits[side] = H.Kit(B, side, *((H.TEAL, (0.42, 0.13, 0.02), (0.62, 0.57, 0.47), (0.02, 0.09, 0.13), (0.25, 0.02, 0.015)) if side == "mughal" else
                                              ((0.42, 0.14, 0.03), (0.5, 0.36, 0.1), (0.55, 0.12, 0.02), (0.30, 0.04, 0.02), (0.2, 0.05, 0.02))))
            x, y = r["at"]
            q = group("rider", x, y, cx.z(x, y), r.get("turn", 0))
            (kits[side].elephant((0, 0, 0), 0, 1.0, q) if r.get("mount") == "elephant" else kits[side].mounted(H.COATS[i % 4], (0, 0, 0), 0, q))
            d, v = V((-math.sin(R(r.get("turn", 0))), math.cos(R(r.get("turn", 0))), 0)), r.get("v", 0)
            slow = r.get("mount") == "elephant"

            def tick(f, q=q, d=d, v=v, b=V((x, y, cx.z(x, y))), ph=i * 1.3, slow=slow):
                t = (f - 1) / fps
                g = t * (5.0 if slow else 13) + ph
                q.location = b + d * v * t + V((0, 0, (0.03 if slow else 0.10) * abs(math.sin(g)) * min(1, v)))
                q.rotation_euler.x = R((1 if slow else 4) * math.sin(g + 0.6) * min(1, v))
            TICKS.append(tick)

    for i, (x, y, z, s, t0) in enumerate(spec.get("fire", ())):
        clash.blaze((x, y, z + cx.z(x, y)), s, fps, sc, 8, 1.2, i, t0 * dur if t0 >= 0 else -9, 1.0, wind=(0.9, -0.2, 1.5))
    for i, (x, y, z, dx, dy, t, s) in enumerate(spec.get("guns", ())):
        clash.gunfire((x, y, z + cx.z(x, y)), (dx, dy, 0.04), t, frames, smoke, flash, i, s)
    for j, v in enumerate(spec.get("volley", ())):
        n, r2, d = v.get("n", 6), random.Random(j), v.get("dir", 1)
        for i in range(n):
            x = v["x"][0] + (v["x"][1] - v["x"][0]) * (i + 0.5) / n
            clash.gunfire((x, v["y"] + 1.25 * d, v.get("z", 1.42) + cx.z(x, v["y"])), (r2.uniform(-0.05, 0.05), d, 0.02), min(0.98, v["t"] + r2.uniform(0, 0.03)), frames, smoke, flash, i + 20 * j, v.get("size", 0.42))
    if spec.get("hits"):
        clod = re3.noisy("clod", (0.09, 0.06, 0.035), (0.20, 0.14, 0.08), 6, 0.95)
        for i, (x, y, t, s) in enumerate(spec["hits"]):
            clash.strike((x, y, cx.z(x, y)), t, frames, fps, dust, flash, clod, i, s)
    for i, (x, y, z, n, sx, sy, sz, s) in enumerate(spec.get("dust", ())):
        drift((x, y, z + cx.z(x, y)), n, dust, (s * 0.6, s * 1.4), (sx, sy, sz), (0.5, 0.2, 0.08), fps, i)
    for i, (x, y, z, n, sx, sy, sz, s) in enumerate(spec.get("smoke", ())):
        drift((x, y, z), n, smoke, (s * 0.6, s * 1.4), (sx, sy, sz), (0.7, 0, 0.15), fps, 40 + i, 0.06)
    if spec.get("gulls"):
        gulls(8, tuple(spec["gulls"]), fps)
    if spec.get("rain"):                      # "rain": [centre x, centre y]
        c = bpy.data.objects.new("rain_centre", None)
        c.location = (*spec["rain"], 0)
        sc.collection.objects.link(c)
        rain(frames, fps, c, 1500, (9, 13, 11))
    if spec.get("bolt"):                      # "bolt": {"at": 0..1}, thunder is added with the sound
        bolts(sc, frames, fps, [spec["bolt"]["at"]], spec.get("flash", 0.5))
    return sc


def ships(cx, s, i, smoke, flash):
    (x, y), t, kn = s["at"], s.get("turn", 0), s.get("knots", 0)
    ship = sea.Ship(s.get("kind", "carrack"), (x, y), t, kn, rock=s.get("rock", 0.8), fps=cx.fps, cross=CROSS if s.get("cross") else None, seed=i * 2.1, wake=kn > 1)
    if s.get("flag"):
        flag(s["flag"], (0, -ship.half * 0.96, s.get("stern", 4.4)), 5.2, cx.fps, 1.7, ship.body, seed=i)
    fw, rt = V((-math.sin(R(t)), math.cos(R(t)), 0)), V((math.cos(R(t)), math.sin(R(t)), 0))
    side = s.get("side", 1)
    for k, tt in enumerate(s.get("guns", ())):
        p = V((x, y, s.get("gz", 3.0))) + fw * (kn * tt * cx.dur + (-0.45 + 0.2 * (k * 2 % 5)) * ship.half) + rt * side * 3.0
        clash.gunfire(p, rt * side + V((0, 0, 0.05)), min(0.98, tt), cx.frames, smoke, flash, k + 11 * i, s.get("gs", 1.4))
    burn(cx, ship, s, i, ((0, 0.5, 4.2, 3.4), (0, -5.0, 5.2, 2.8), (0, 5.0, 4.6, 2.4)))
    sink(cx, ship, s)
    for who, act, hold, px, py, pz, face in s.get("crew", ()):
        k, w = cloth(who)
        A.Actor(k, cx.B, w, (px, py, pz), face, ship.body, hold).play([(0, act, 0.7, None, face)], cx.fps, py)
    return ship


def burn(cx, ship, s, i, spots):
    if s.get("fire") is None:
        return
    t0 = s["fire"] * cx.dur if s["fire"] >= 0 else -9
    for k, (x, y, z, r) in enumerate(spots):
        clash.blaze((x, y, z), r, cx.fps, cx.sc, 8, 1.0, 10 * i + k, t0 + 0.5 * k if t0 >= 0 else t0, 0.9 if k == 0 else 0.5, ship.body, wind=(1.1, -0.3, 1.7))


def sink(cx, ship, s):
    if s.get("sink") is None:
        return
    a, body = s["sink"] * cx.dur, ship.body

    def tick(f):
        k = max(0, (f - 1) / cx.fps - a)
        body.location.z -= 0.55 * k ** 1.25
        body.rotation_euler.y += R(min(34, 7 * k))
        body.rotation_euler.x += R(min(16, 3 * k))
    TICKS.append(tick)


def boat(cx, s, i):
    (x, y), t, v = s["at"], s.get("turn", 0), s.get("v", 1.6)
    fps, B, wood = cx.fps, cx.B, mat("boat")
    b = sea.longboat((x, y, 0), t, wood)
    d = V((-math.sin(R(t)), math.cos(R(t)), 0))

    def tick(f):
        q = (f - 1) / fps
        b.location = V((x, y, -0.16 + 0.08 * math.sin(q * 1.7 + i * 2.7))) + d * v * q
        b.rotation_euler = (R(2 * math.sin(q * 1.6 + i)), R(2.5 * math.sin(q * 1.2 + i)), R(t))
    TICKS.append(tick)
    k, w = cloth(s.get("row", "sailor"))
    row = A.Crowd(k, B, w, "row")
    for yy in (-1.05, -0.15, 0.75):
        for sd in (-1, 1):
            row.add((sd * 0.31, yy, 0.60 - 0.89), 180, 0.6, 0, b, 1.0, i * 0.3, fps)
            sea.oar(b, (sd * 0.80, yy - 0.55, 0.72), sd, fps, 0.6, wood, i * 0.3)
    for j, (who, act, hold) in enumerate(s.get("crew", ())):
        k, w = cloth(who)
        A.Actor(k, B, w, (0, 2.1 - 0.85 * j, 0.12), s.get("face", 0), b, hold).play([(0, act, 0.7, None, s.get("face", 0))], fps, j * 0.4 + i)
    if s.get("flag"):
        flag(s["flag"], (0, -2.9, 0.6), 2.6, fps, 0.55, b, seed=i)


BUILDERS = {"scene": build_scene}
