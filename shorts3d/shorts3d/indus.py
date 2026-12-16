"""Props for UPSC-style river-system Shorts: a relief map of a whole basin (here the Indus system) with
every main river and tributary as a glowing line that can be drawn on, highlighted, dimmed or tinted,
river and place labels, and dams that pop in as pins with a name and a fact.

Map coordinates come from real longitude/latitude through `proj`, which keeps the Indian part
(the Himalaya and Punjab) at full scale and squeezes the plains of Sindh so the map fits a vertical
frame. It is a schematic, not a survey map. Same contract as kit.py: fn(frames, **params) -> root.
"""

from __future__ import annotations

import math

import bpy
import mathutils
from mathutils import kdtree, noise

from . import fx, props
from .chenab import _catmull, _Path
from .disaster import terrain_mat
from .kit import box, curve_obj, cyl, draw_on, empty, key_frac, mat, sph

V = mathutils.Vector
R = math.radians


def proj(lon, lat):
    x = lon - 74.5 if lon >= 72 else -2.5 + (lon - 72) * 0.7
    y = (lat - 30.5) * 1.5 if lat >= 29 else -2.25 + (lat - 29) * 0.9
    return x, y


# (lon, lat) polylines, source to mouth; width in map units
RIVERS = {
    "Indus": (0.075, [(81.6, 31.25), (80.5, 31.9), (79.5, 32.6), (78.6, 33.25), (77.6, 34.12), (77.3, 34.2),
                      (76.6, 34.62), (75.95, 35.25), (75.4, 35.35), (74.65, 35.75), (74.1, 35.45), (73.1, 35.05),
                      (72.7, 34.2), (72.25, 33.9), (71.55, 32.95), (71.1, 31.9), (70.85, 30.6), (70.55, 29.3),
                      (70.4, 28.9), (69.6, 28.1), (68.85, 27.7), (68.35, 26.4), (68.35, 25.4), (67.9, 24.6),
                      (67.5, 24.0)]),
    "Zanskar": (0.04, [(76.75, 33.2), (76.95, 33.55), (77.15, 33.9), (77.3, 34.2)]),
    "Shyok": (0.045, [(77.55, 35.45), (78.05, 34.85), (77.7, 34.55), (77.0, 34.75), (76.4, 35.1), (75.95, 35.25)]),
    "Gilgit": (0.04, [(72.9, 36.35), (73.6, 36.05), (74.25, 35.9), (74.65, 35.75)]),
    "Kabul": (0.045, [(70.6, 34.45), (71.4, 34.1), (71.85, 34.0), (72.25, 33.9)]),
    "Jhelum": (0.055, [(75.25, 33.52), (75.05, 33.8), (74.8, 34.08), (74.6, 34.33), (74.35, 34.2), (74.05, 34.1),
                       (73.5, 34.35), (73.45, 34.0), (73.65, 33.2), (73.7, 32.9), (73.2, 32.2), (72.6, 31.6),
                       (72.15, 31.15)]),
    "Kishanganga": (0.035, [(75.2, 34.45), (74.85, 34.65), (74.3, 34.78), (73.85, 34.62), (73.5, 34.36)]),
    "Chandra": (0.035, [(77.6, 32.25), (77.3, 32.42), (77.0, 32.55)]),
    "Bhaga": (0.035, [(77.4, 32.85), (77.15, 32.66), (77.0, 32.55)]),
    "Chenab": (0.06, [(77.0, 32.55), (76.6, 32.75), (76.15, 33.05), (75.84, 33.33), (75.55, 33.3), (75.25, 33.2),
                      (74.95, 33.18), (74.8, 33.1), (74.72, 32.88), (74.3, 32.5), (73.6, 32.0), (72.9, 31.55),
                      (72.15, 31.15), (71.85, 30.6), (71.45, 29.95), (71.05, 29.35)]),
    "Ravi": (0.045, [(76.95, 32.3), (76.5, 32.45), (76.1, 32.55), (75.75, 32.42), (75.55, 32.2), (75.05, 31.85),
                     (74.35, 31.6), (73.4, 31.05), (72.5, 30.7), (71.85, 30.6)]),
    "Beas": (0.05, [(77.2, 32.38), (77.15, 32.05), (77.05, 31.85), (76.9, 31.7), (76.45, 31.85), (75.95, 31.97),
                    (75.55, 31.75), (75.2, 31.42), (74.98, 31.17)]),
    "Sutlej": (0.06, [(81.15, 30.75), (80.1, 31.2), (79.2, 31.55), (78.7, 31.82), (78.15, 31.6), (77.75, 31.5),
                      (77.2, 31.4), (76.75, 31.45), (76.43, 31.41), (76.4, 31.15), (76.0, 31.0), (75.45, 31.05),
                      (74.98, 31.17), (74.55, 30.92), (73.8, 30.3), (72.7, 29.75), (71.75, 29.4), (71.05, 29.35)]),
    "Panjnad": (0.06, [(71.05, 29.35), (70.75, 29.15), (70.4, 28.9)]),
}
CANAL = [(74.98, 31.17), (74.45, 30.3), (73.95, 29.4), (73.35, 28.4), (72.3, 27.5), (71.3, 26.95)]
MAIN = ("Indus", "Jhelum", "Chenab", "Ravi", "Beas", "Sutlej")

# dams: (lon, lat, river it sits on, fact line, status)
DAMS = {
    "Nimoo Bazgo": (77.3, 34.2, "Indus", "Indus · Ladakh", "op"),
    "Kishanganga": (74.8, 34.64, "Kishanganga", "330 MW · J&K", "op"),
    "Uri": (74.05, 34.1, "Jhelum", "480 MW · J&K", "op"),
    "Dul Hasti": (75.84, 33.33, "Chenab", "390 MW", "op"),
    "Baglihar": (75.25, 33.2, "Chenab", "900 MW", "op"),
    "Salal": (74.8, 33.1, "Chenab", "690 MW", "op"),
    "Ranjit Sagar": (75.75, 32.42, "Ravi", "Thein dam · Punjab", "op"),
    "Pong": (75.95, 31.97, "Beas", "Maharana Pratap Sagar", "op"),
    "Nathpa Jhakri": (77.75, 31.5, "Sutlej", "1,500 MW · HP", "op"),
    "Bhakra": (76.43, 31.41, "Sutlej", "Gobind Sagar lake", "op"),
    "Tarbela": (72.7, 34.2, "Indus", "Pakistan", "pak"),
    "Mangla": (73.65, 33.2, "Jhelum", "Pakistan", "pak"),
}
STATUS = {"op": (0.25, 0.95, 0.45), "uc": (1.0, 0.55, 0.08), "pak": (0.75, 0.75, 0.8)}

PLACES = {  # label, (lon, lat), size
    "TIBET": ((80.6, 32.9), 0.5), "LADAKH": ((78.2, 35.2), 0.42), "J&K": ((75.6, 34.2), 0.4),
    "HIMACHAL": ((78.4, 32.2), 0.34), "PUNJAB": ((76.0, 30.4), 0.38), "PAKISTAN": ((69.2, 29.9), 0.5),
    "ARABIAN SEA": ((65.4, 23.4), 0.4),
}

FRONT = [(69.5, 34.3), (71.0, 34.0), (72.6, 33.75), (73.6, 33.2), (74.7, 32.75), (75.6, 32.25), (76.4, 31.4),
         (77.5, 30.55), (78.5, 29.95), (80.0, 29.2), (82.5, 28.4)]


def _coast(x, y):
    """>0 in the sea (south-west corner)."""
    ax, ay = proj(66.6, 25.6)
    bx, by = proj(68.6, 23.4)
    return (x - ax) * (by - ay) - (y - ay) * (bx - ax)


def _front_side(x, y, F):
    """signed distance to the Himalayan front, positive on the mountain (north-east) side."""
    best, sgn = 1e9, 1.0
    for (ax, ay), (bx, by) in zip(F, F[1:]):
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
        px, py = ax + t * dx, ay + t * dy
        d = math.hypot(x - px, y - py)
        if d < best:
            best = d
            sgn = 1.0 if (dx * (y - ay) - dy * (x - ax)) > 0 else -1.0
    return best * sgn


def _smooth(e0, e1, v):
    t = max(0.0, min(1.0, (v - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def _hex(c):
    return "".join(f"{max(0, min(255, int(round(v * 255)))):02X}" for v in c[:3])


def _lab(body, color, loc, size, parent, kind="note", sub=None, subcolor=None, align="center", **_):
    """A map label drawn later as a crisp 2D overlay (see render_shot / make_short), anchored at loc."""
    e = empty("lab_" + body)
    e.parent, e.location = parent, loc
    e["ovl_text"], e["ovl_color"], e["ovl_size"], e["ovl_kind"], e["ovl_align"] = \
        body, _hex(color), float(size), kind, align
    if sub:
        e["ovl_sub"], e["ovl_subcolor"] = sub, _hex(subcolor or color)
    return e


def basin_map(frames, show=None, draw=None, focus=None, tint=None, dams=None, river_labels=None, places=True,
              notes=None, flow=True, seed=5, lakes=True, pools=None, canal=None):
    """Relief map of the Indus basin (x ~ -6.5..7.5, y ~ -7.3..8.9, heights up to ~1.1), north at +Y.

    show: river names to include (default all). draw: {name: [t0, t1]} draws a river on from its source.
    focus: names drawn bright; every other shown river is dimmed. tint: {name: rgb} recolours a river.
    dams: [{"name": key of DAMS, "pop": t, "side": 1|-1}]. river_labels: [{"name", "at": (lon, lat), "pop"}].
    notes: free 3D captions [{"text", "at": (x, y, z), "size", "color", "pop"}] in map units."""
    root = empty("basin_map")
    show = list(show or RIVERS.keys())
    draw, tint, focus = draw or {}, tint or {}, focus
    paths = {n: _Path(_catmull([proj(*p) for p in RIVERS[n][1]], n=10)) for n in RIVERS}
    allp = [p for n in RIVERS for p in paths[n].p]
    kd = kdtree.KDTree(len(allp))
    for i, p in enumerate(allp):
        kd.insert((p.x, p.y, 0), i)
    kd.balance()
    F = [proj(*p) for p in FRONT]
    # ---- relief
    xs = [-6.7 + 0.1 * i for i in range(144)]
    ys = [-7.5 + 0.1 * j for j in range(166)]
    verts = []
    for y in ys:
        for x in xs:
            _, _, d = kd.find((x, y, 0))
            s = _front_side(x, y, F)
            mount = _smooth(-0.1, 1.4, s)
            ridge = 1 - abs(noise.noise(V((x * 0.6, y * 0.6, seed))))
            n = noise.fractal(V((x * 0.8 + seed, y * 0.8, 0.5)), 1.0, 2.0, 5)
            north = 0.55 + 0.45 * _smooth(1.0, 8.0, y)
            valley = 1 - math.exp(-(d / 0.32) ** 2)
            h = mount * north * valley * (0.55 + 0.55 * ridge ** 2 + 0.25 * n)
            plains = 0.015 + 0.01 * n
            h = max(h, plains)
            if _coast(x, y) > 0:
                h = -0.08
            verts.append((x, y, h - 0.03))
    w = len(xs)
    faces = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i)
             for j in range(len(ys) - 1) for i in range(w - 1)]
    me = bpy.data.meshes.new("relief")
    me.from_pydata(verts, [], faces)
    for poly in me.polygons:
        poly.use_smooth = True
    o = bpy.data.objects.new("relief", me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(terrain_mat("basin_terrain", snow_from=0.74, top=1.15))
    o.parent = root
    box("map_base", (xs[0] + (xs[-1] - xs[0]) / 2, ys[0] + (ys[-1] - ys[0]) / 2, -0.2),
        (xs[-1] - xs[0] + 0.1, ys[-1] - ys[0] + 0.1, 0.3), mat("map_base", (0.06, 0.05, 0.045), 0.8), parent=root)
    sea = mat("map_sea", (0.05, 0.25, 0.5), 0.2, emit=0.5)
    sx0, sy0 = xs[0], ys[0]
    box("sea", (sx0 + 1.4, sy0 + 1.7, -0.06), (2.8, 3.4, 0.02), sea, parent=root)
    # ---- rivers
    for name in show:
        width, _ = RIVERS[name]
        col = tint.get(name, (0.15, 0.55, 1.0))
        dim = focus is not None and name not in focus
        m = mat(f"riv_{name}", tuple(c * (0.45 if dim else 1.0) for c in col), 0.35, emit=0.5 if dim else 2.4)
        pts = [V((p.x, p.y, 0.02)) for p in paths[name].p]
        c = curve_obj("river_" + name, pts, width * (0.8 if dim else 1.0), m, root)
        c.data.bevel_factor_mapping_end = "SPLINE"
        if name in draw:
            draw_on(c, frames, *draw[name])
    if canal:
        cm = mat("map_canal", (0.3, 1.0, 0.8), 0.35, emit=2.6)
        c = curve_obj("canal", [V((*proj(*p), 0.03)) for p in CANAL], 0.035, cm, root)
        c.data.bevel_factor_mapping_end = "SPLINE"
        draw_on(c, frames, *canal)
    for i, pl in enumerate(pools or []):
        x, y = proj(*pl["at"])
        r = pl.get("r", 0.22)
        sph(f"pool{i}", (x, y, 0.03), r, mat("map_pool", (0.2, 0.65, 1.0), 0.3, emit=2.0), (1.3, 0.8, 0.08), root)
    if flow:
        pm = mat("map_pulse", (0.75, 0.92, 1.0), 0.3, emit=6)
        for name in show:
            if focus is not None and name not in focus:
                continue
            if name not in MAIN:
                continue
            path = paths[name]
            a = key_frac(frames, draw[name][1]) if name in draw else 1
            npulse = max(3, int(path.L[-1] / 1.6))
            for k in range(npulse):
                s = sph("pulse", (0, 0, -1), 0.055, pm, parent=root)
                for f in range(1, frames + 1, 2):
                    if f < a:
                        props.key(s, f, location=(0, 0, -1), scale=(0, 0, 0))
                        continue
                    u = (k / npulse + (0.18 / path.L[-1]) * (f - a)) % 1.0
                    pos, _ = path.at(u)
                    props.key(s, f, location=(pos.x, pos.y, 0.05), scale=(1, 1, 1))
    # ---- labels
    grey = (0.88, 0.9, 0.94)
    if places:
        for txt, (ll, size) in PLACES.items():
            x, y = proj(*ll)
            m = _smooth(-0.1, 1.4, _front_side(x, y, F))
            _lab(txt, grey, (x, y, 0.35 + 0.95 * m), size * (0.75 + 0.25 * m), root, kind="place")
    for rl in river_labels or []:
        x, y = proj(*rl["at"])
        col = tint.get(rl["name"], (0.55, 0.85, 1.0))
        g = empty("rl_" + rl["name"])
        g.parent, g.location = root, (x, y, 0.95)
        _lab(rl.get("text", rl["name"].upper()), tuple(min(1, 0.35 + c) for c in col), (0, 0, 0),
             rl.get("size", 0.36), g, kind="river")
        fx.pop_in(g, key_frac(frames, rl.get("pop", 0.0)), over=6)
    for i, nt in enumerate(notes or []):
        g = empty(f"note{i}")
        g.parent, g.location = root, tuple(nt["at"])
        _lab(nt["text"], tuple(nt.get("color", (1, 1, 1))), (0, 0, 0), nt.get("size", 0.5), g, kind="note")
        fx.pop_in(g, key_frac(frames, nt.get("pop", 0.0)), over=6)
    # ---- dams
    conc = mat("map_dam", (0.92, 0.92, 0.9), 0.5)
    lake_m = mat("map_lake", (0.2, 0.6, 1.0), 0.35, emit=1.4)
    pole = mat("pin_pole", (0.9, 0.9, 0.9), 0.4)
    for i, d in enumerate(dams or []):
        lon, lat, river, fact, status = DAMS[d["name"]]
        x, y = proj(lon, lat)
        path = paths[river]
        best = min(range(len(path.p)), key=lambda k: (path.p[k].x - x) ** 2 + (path.p[k].y - y) ** 2)
        pos = path.p[best]
        tan = (path.p[min(best + 1, len(path.p) - 1)] - path.p[max(best - 1, 0)]).normalized()
        ang = math.atan2(tan.y, tan.x)
        g = empty("dam_" + d["name"])
        g.parent, g.location = root, (pos.x, pos.y, 0.0)
        dm = box("map_dam", (0, 0, 0.08), (0.08, 0.36, 0.16), conc, parent=g)
        dm.rotation_euler = (0, 0, ang)
        if lakes:
            back = -tan * 0.26
            lk = sph("map_lake", (back.x, back.y, 0.035), 0.24, lake_m, (1.25, 0.42, 0.06), g)
            lk.rotation_euler = (0, 0, ang)
        col = STATUS[status]
        cyl("pin_pole", (0, 0, 0.5), 0.016, 0.9, pole, parent=g)
        sph("pin_head", (0, 0, 0.98), 0.1, mat("pin_" + d["name"], col, 0.35, emit=3.5), parent=g)
        side = d.get("side", 1)
        _lab(d["name"].upper(), (1, 1, 1), (0, 0, 0.98 + d.get("lift", 0.0)), 0.27, g, kind="dam",
             sub=fact, subcolor=tuple(min(1, 0.3 + c) for c in col), align="left" if side > 0 else "right")
        fx.pop_in(g, key_frac(frames, d.get("pop", 0.0)), over=6)
    sl = bpy.data.lights.new("map_sun", "SUN")
    sl.energy, sl.color, sl.angle = 3.0, (1.0, 0.92, 0.8), R(3)
    so = bpy.data.objects.new("map_sun", sl)
    so.rotation_euler = (R(40), R(10), R(-30))
    bpy.context.scene.collection.objects.link(so)
    return root


PROPS = {"basin_map": basin_map}
