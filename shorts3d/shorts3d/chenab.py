"""Props for a 'what dams do to a river' Short about the Chenab: a relief map of the river with its
cascade of dams popping in, a stacked megawatt column, mahseer blocked by a dam wall, a reservoir
silting up, muck tipped into the river (with an optional flood and rain), a forest being felled and
villagers protesting with placards.

Same contract as kit.py / hydro.py: fn(frames, **params) -> root; times are fractions of the shot.
`river_map`, `mw_bars`, `fish_run` and `silt_section` are diagram-scale (a few units across);
`muck_dump`, `forest` and `protest` are in metres. Registered into kit.PROPS by stage.py.
"""

from __future__ import annotations

import math
import random

import bpy
import mathutils
from mathutils import noise

from . import fx, props
from .disaster import SKIN_TONES, _rock_chunk, rock_mat, terrain_mat, worker
from .hydro import _prism_x, concrete_mat, water_mat
from .kit import box, curve_obj, cyl, draw_on, empty, key_frac, mat, sph

V = mathutils.Vector
R = math.radians

STATUS = {"op": (0.2, 0.9, 0.45), "uc": (1.0, 0.55, 0.08), "plan": (1.0, 0.15, 0.15)}

# the Chenab, north (Lahaul) at +Y to the Pakistan border at -Y, in map units
CHENAB = [(1.7, 7.4), (1.3, 6.2), (1.7, 5.1), (1.0, 4.0), (0.5, 3.0), (0.9, 2.0), (0.3, 1.0), (-0.4, 0.1),
          (-0.1, -1.0), (-0.8, -2.0), (-0.5, -3.1), (-1.2, -4.1), (-0.9, -5.2), (-1.5, -6.3), (-1.3, -7.4)]
MARUSUDAR = [(3.6, 3.9), (3.0, 3.1), (2.2, 2.6), (1.4, 2.25), (0.85, 1.95)]


def _catmull(pts, n=12):
    """Smooth a polyline with a Catmull-Rom spline, n samples per segment."""
    P = [V((*p, 0)) if len(p) == 2 else V(p) for p in pts]
    P = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return out


class _Path:
    def __init__(self, pts):
        self.p = pts
        self.L = [0.0]
        for i in range(1, len(pts)):
            self.L.append(self.L[-1] + (pts[i] - pts[i - 1]).length)

    def at(self, u):
        d = max(0.0, min(1.0, u)) * self.L[-1]
        for i in range(1, len(self.p)):
            if self.L[i] >= d:
                k = (d - self.L[i - 1]) / max(1e-6, self.L[i] - self.L[i - 1])
                return self.p[i - 1].lerp(self.p[i], k), (self.p[i] - self.p[i - 1]).normalized()
        return self.p[-1], (self.p[-1] - self.p[-2]).normalized()

    def dist(self, x, y):
        q = V((x, y, 0))
        return min((q - p).length for p in self.p[::2])


def _glow(name, color, emit):
    return mat(name, color, 0.35, emit=emit)


# ------------------------------------------------------------------ the map
def river_map(frames, dams=None, draw=None, trib=True, places=True, border=True, seed=3, lakes=True, flow=True):
    """A relief map of the Chenab valley (x -3.6..3.6, y -7.5..7.5, heights up to ~0.9) seen from above.
    The river is a glowing blue line (draw=[t0, t1] draws it on from the north); the Marusudar joins
    from the east (trib=True). dams = [{"name", "mw", "status": op|uc|plan, "u": 0..1 along the river,
    "pop": t, "side": 1|-1, "trib": bool}]: each pops in as a white dam with a coloured pin, a label
    and (lakes=True) a small reservoir upstream."""
    rng = random.Random(seed)
    root = empty("river_map")
    main = _Path(_catmull(CHENAB))
    tri = _Path(_catmull(MARUSUDAR))
    # relief: mountains everywhere except the river valleys, higher to the north
    xs = [-3.8 + 0.08 * i for i in range(96)]
    ys = [-7.8 + 0.08 * j for j in range(196)]
    verts, faces = [], []
    for y in ys:
        for x in xs:
            d = main.dist(x, y)
            if trib:
                d = min(d, tri.dist(x, y))
            valley = 1 - math.exp(-(d / 0.42) ** 2)
            north = 0.55 + 0.45 * (y + 7.8) / 15.6
            ridge = 1 - abs(noise.noise(V((x * 0.55, y * 0.55, seed))))
            n = noise.fractal(V((x * 0.9 + seed, y * 0.9, 0.5)), 1.0, 2.0, 5)
            h = valley * north * (0.55 + 0.5 * ridge ** 2 + 0.25 * n)
            verts.append((x, y, max(0.0, h) - 0.03))
    w = len(xs)
    for j in range(len(ys) - 1):
        for i in range(w - 1):
            a = j * w + i
            faces.append((a, a + 1, a + w + 1, a + w))
    me = bpy.data.meshes.new("relief")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("relief", me)
    bpy.context.scene.collection.objects.link(o)
    for poly in me.polygons:
        poly.use_smooth = True
    o.data.materials.append(terrain_mat("map_terrain", snow_from=0.72, top=1.05))
    o.parent = root
    # a dark base slab so the map reads as a diorama
    box("map_base", (0, 0, -0.18), (7.7, 15.7, 0.3), mat("map_base", (0.06, 0.05, 0.045), 0.8), parent=root)
    water = _glow("map_river", (0.15, 0.55, 1.0), 2.2)
    rpts = [V((p.x, p.y, 0.02)) for p in main.p]
    river = curve_obj("map_chenab", rpts, 0.055, water, root)
    river.data.bevel_factor_mapping_end = "SPLINE"
    if draw:
        draw_on(river, frames, draw[0], draw[1])
    if trib:
        tp = [V((p.x, p.y, 0.02)) for p in tri.p]
        t = curve_obj("map_marusudar", tp, 0.035, water, root)
        t.data.bevel_factor_mapping_end = "SPLINE"
        if draw:
            draw_on(t, frames, draw[0] + (draw[1] - draw[0]) * 0.25, draw[0] + (draw[1] - draw[0]) * 0.45)
    if flow:  # bright pulses travelling downstream
        pm = _glow("map_pulse", (0.7, 0.9, 1.0), 6)
        t_start = draw[1] if draw else 0.0
        a = key_frac(frames, t_start)
        for k in range(10):
            s = sph("pulse", (0, 0, 0), 0.05, pm, parent=root)
            for f in range(1, frames + 1, 2):
                if f < a:
                    props.key(s, f, location=(0, 0, -1), scale=(0, 0, 0))
                    continue
                u = (k / 10 + 0.012 * (f - a)) % 1.0
                pos, _ = main.at(u)
                props.key(s, f, location=(pos.x, pos.y, 0.05), scale=(1, 1, 1))
    lab = mat("map_label", (1.0, 1.0, 1.0), 0.4, emit=2.0)
    sub = mat("map_sub", (1.0, 0.85, 0.35), 0.4, emit=2.0)
    if places:
        for txt, loc, size in (("LAHAUL", (2.4, 6.9, 1.2), 0.4), ("JAMMU & KASHMIR", (-2.0, -5.4, 1.2), 0.3)):
            o = fx.text(txt, lab, loc, size=size, depth=0.02, rotation=(R(20), 0, 0))
            o.parent, o.visible_shadow = root, False
    if border:
        bm = _glow("map_border", (1.0, 0.25, 0.2), 3)
        for k in range(14):
            x = -3.6 + k * 0.55
            box("border_dash", (x, -6.55 + 0.08 * math.sin(k), 0.55), (0.3, 0.05, 0.05), bm, parent=root)
        o = fx.text("PAKISTAN", lab, (0.4, -7.15, 1.0), size=0.4, depth=0.02, rotation=(R(20), 0, 0))
        o.parent, o.visible_shadow = root, False
    conc = mat("map_dam", (0.92, 0.92, 0.9), 0.5)
    lake_m = _glow("map_lake", (0.2, 0.6, 1.0), 1.4)
    for i, d in enumerate(dams or []):
        path = tri if d.get("trib") else main
        pos, tan = path.at(d["u"])
        ang = math.atan2(tan.y, tan.x)
        g = empty("dam_" + d["name"])
        g.parent, g.location = root, (pos.x, pos.y, 0.0)
        dm = box("map_dam", (0, 0, 0.08), (0.09, 0.42, 0.18), conc, parent=g)
        dm.rotation_euler = (0, 0, ang)
        if lakes:
            back = -tan * 0.32
            lk = sph("map_lake", (back.x, back.y, 0.035), 0.3, lake_m, (1.25, 0.42, 0.06), g)
            lk.rotation_euler = (0, 0, ang)
        col = STATUS[d.get("status", "op")]
        pin_m = _glow("pin_" + d["name"], col, 3.5)
        cyl("pin_pole", (0, 0, 0.55), 0.018, 1.0, mat("pin_pole", (0.9, 0.9, 0.9), 0.4), parent=g)
        sph("pin_head", (0, 0, 1.08), 0.11, pin_m, parent=g)
        side = d.get("side", 1 if i % 2 == 0 else -1)
        tx = side * 1.05
        nm = fx.text(d["name"].upper(), lab, (tx, 0.16, 1.35), size=0.34, depth=0.02, rotation=(R(20), 0, 0))
        nm.parent, nm.visible_shadow = g, False
        mw = fx.text(f"{d['mw']:,} MW", _glow("mw_" + d["name"], col, 2.5), (tx, -0.2, 1.35), size=0.21, depth=0.02,
                     rotation=(R(20), 0, 0))
        mw.parent, mw.visible_shadow = g, False
        fx.pop_in(g, key_frac(frames, d.get("pop", 0.0)), over=6)
    sl = bpy.data.lights.new("map_sun", "SUN")
    sl.energy, sl.color, sl.angle = 3.0, (1.0, 0.92, 0.8), R(3)
    so = bpy.data.objects.new("map_sun", sl)
    so.rotation_euler = (R(40), R(10), R(-30))
    bpy.context.scene.collection.objects.link(so)
    return root


# ------------------------------------------------------------------ megawatts
def mw_bars(frames, values=(1980, 3014, 1856), colors=None, grow=None, unit=0.00042, radius=0.55):
    """One column built of stacked coloured segments (e.g. operating / under construction / planned),
    each growing in turn over grow=[[t0, t1], ...]."""
    root = empty("mw_bars")
    colors = colors or [STATUS["op"], STATUS["uc"], STATUS["plan"]]
    grow = grow or [[0.1 + 0.25 * i, 0.3 + 0.25 * i] for i in range(len(values))]
    z = 0.0
    for i, (v, c, g) in enumerate(zip(values, colors, grow)):
        h = v * unit
        bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=1.0, vertices=64, location=(0, 0, z))
        o = bpy.context.active_object
        o.name = f"mw{i}"
        for vert in o.data.vertices:
            vert.co.z += 0.5
        o.data.materials.append(mat(f"mw{i}", c, 0.3, 0.1, emit=0.6))
        o.parent = root
        bpy.ops.object.shade_smooth()
        props.key(o, 1, scale=(0, 0, 0))
        props.key(o, key_frac(frames, g[0]), scale=(0, 0, 0))
        props.key(o, key_frac(frames, g[0]) + 1, scale=(1, 1, 0.001))
        props.key(o, key_frac(frames, g[1]), scale=(1, 1, h))
        z += h + 0.03
    return root


# ------------------------------------------------------------------ fish
def _fish(name, material, fin_m, parent, size=1.0):
    g = empty(name)
    g.parent = parent
    sph("fish_body", (0, 0, 0), 0.26 * size, material, (1.0, 0.33, 0.38), g)
    tail = box("fish_tail", (-0.3 * size, 0, 0), (0.12 * size, 0.02 * size, 0.2 * size), fin_m, parent=g)
    tail.rotation_euler = (0, R(45), 0)
    box("fish_fin", (0.02 * size, 0, 0.1 * size), (0.14 * size, 0.015 * size, 0.08 * size), fin_m, parent=g)
    eye = mat("fish_eye", (0.02, 0.02, 0.02), 0.2)
    for s in (-1, 1):
        sph("fish_eye", (0.17 * size, s * 0.07 * size, 0.03 * size), 0.025 * size, eye, parent=g)
    return g


def fish_run(frames, n=9, seed=4, block=0.45, wall=True):
    """Underwater side view (XZ plane, facing -Y): golden mahseer swim upstream (+X) toward a concrete
    dam wall at x=2.2, mill against it from `block` on, and turn back."""
    rng = random.Random(seed)
    root = empty("fish_run")
    bed = rock_mat("fish_bed", (0.25, 0.22, 0.17), (0.42, 0.38, 0.3), scale=2.0, bump=0.2)
    box("bed", (0, 0.6, -1.6), (9, 3.0, 0.4), bed, parent=root)
    for k in range(40):
        _rock_chunk("pebble", (rng.uniform(-4, 2.1), rng.uniform(-0.6, 1.6), -1.38), rng.uniform(0.05, 0.16), bed,
                    seed + k, root)
    back = mat("fish_back", (0.02, 0.12, 0.16), 0.9, emit=0.0)
    box("backdrop", (0, 2.2, 0.4), (12, 0.1, 6), back, parent=root)
    if wall:
        conc = concrete_mat("fish_wall")
        box("dam_wall", (2.7, 0.6, 0.6), (1.0, 3.2, 4.4), conc, parent=root)
    body_m = mat("mahseer", (0.85, 0.6, 0.2), 0.3, 0.6)
    fin_m = mat("mahseer_fin", (0.75, 0.3, 0.15), 0.5)
    b = key_frac(frames, block)
    for i in range(n):
        g = _fish(f"fish{i}", body_m, fin_m, root, size=rng.uniform(0.8, 1.15))
        z0, y0 = rng.uniform(-1.0, 1.4), rng.uniform(-0.4, 1.2)
        x0 = rng.uniform(-6.5, -3.0)
        speed = rng.uniform(0.07, 0.11)
        ph = rng.uniform(0, 6.28)
        x, turned, tf = x0, False, None
        stop = rng.uniform(1.2, 1.8)
        for f in range(1, frames + 1, 2):
            if not turned:
                x = min(stop, x + speed * 2)
                if x >= stop and f >= b:
                    turned, tf = True, f
            else:
                x -= speed * 1.2 * 2 * min(1.0, (f - tf) / 12)
            z = z0 + 0.12 * math.sin(ph + f * 0.25)
            yaw = 0 if not turned else min(math.pi, (f - tf) / 10 * math.pi)
            if not turned and x >= stop:  # milling against the wall before turning
                z += 0.15 * math.sin(f * 0.5 + ph)
                yaw = R(15) * math.sin(f * 0.6 + ph)
            props.key(g, f, location=(x, y0, z), rotation_euler=(0, 0, yaw + R(6) * math.sin(ph + f * 0.9)))
    # light shafts and bubbles
    ray = mat("light_ray", (0.6, 0.85, 1.0), 0.5, emit=0.6, alpha=0.06)
    for k in range(5):
        r = box("ray", (-3 + k * 1.4, 1.5, 0.8), (0.35, 0.02, 6), ray, parent=root)
        r.rotation_euler = (0, R(-18), 0)
    bub = mat("bubble", (0.85, 0.95, 1.0), 0.1, emit=1.5, alpha=0.5)
    for k in range(18):
        s = sph("bubble", (0, 0, 0), rng.uniform(0.02, 0.05), bub, parent=root)
        x, y, z0 = rng.uniform(-4, 2), rng.uniform(-0.5, 1.5), rng.uniform(-1.4, 0)
        props.key(s, 1, location=(x, y, z0))
        props.key(s, frames, location=(x + 0.2, y, z0 + rng.uniform(2.5, 4)))
        fx._linear(s)
    li = bpy.data.lights.new("fish_sun", "SUN")
    li.energy, li.color = 4.0, (0.7, 0.9, 1.0)
    lo = bpy.data.objects.new("fish_sun", li)
    lo.rotation_euler = (R(20), R(-20), 0)
    bpy.context.scene.collection.objects.link(lo)
    return root


# ------------------------------------------------------------------ silt
def silt_section(frames, fill=(0.15, 0.85), level=1.35, seed=2, labels=True):
    """Long-section of a reservoir (XZ plane, facing -Y, x -3.3..2.6): the river bed slopes down to a
    dam at x=1.8; water stands behind it; brown sediment builds up from the bed toward `level` over
    `fill`, while specks of silt drift in and settle."""
    rng = random.Random(seed)
    root = empty("silt_section")

    def bed(x):
        return 0.0 + max(0.0, (1.8 - x)) * 0.32 + 0.03 * noise.noise(V((x * 3, 0, seed)))

    rock = mat("ss_rock", (0.3, 0.24, 0.17), 0.9)
    pts = [(-3.4, -0.8)] + [(-3.4 + 5.2 * i / 60, bed(-3.4 + 5.2 * i / 60)) for i in range(61)] + [(1.8, -0.8)]
    cu = bpy.data.curves.new("ss_ground", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", 0.3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, z) in zip(sp.points, pts):
        p.co = (x, z, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new("ss_ground", cu)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler, o.location, o.parent = (R(90), 0, 0), (0, 0.3, 0), root
    o.data.materials.append(rock)
    box("ss_below", (2.6, 0, -0.45), (1.8, 0.6, 0.7), rock, parent=root)
    conc = mat("ss_dam", (0.8, 0.8, 0.78), 0.6)
    _prism_x("ss_dam", [(-0.3, -0.1), (0.3, -0.1), (0.3, 2.05), (-0.3, 2.05)], 1.8, 2.25, conc, root)
    box("ss_river_out", (2.9, -0.05, -0.08), (1.3, 0.3, 0.06), _glow("ss_out", (0.15, 0.5, 0.9), 1.0), parent=root)
    water = mat("ss_water", (0.15, 0.5, 0.9), 0.1, emit=0.5, alpha=0.55)
    wpts = [(x, bed(x)) for x in [-3.3 + 5.1 * i / 50 for i in range(51)] if bed(x) < 1.9]
    wpts = [(wpts[0][0], 1.9)] + wpts + [(1.8, 1.9)]
    wc = bpy.data.curves.new("ss_water", "CURVE")
    wc.dimensions, wc.fill_mode, wc.extrude = "2D", "BOTH", 0.16
    sp = wc.splines.new("POLY")
    sp.points.add(len(wpts) - 1)
    for p, (x, z) in zip(sp.points, wpts):
        p.co = (x, z, 0, 1)
    sp.use_cyclic_u = True
    wo = bpy.data.objects.new("ss_water", wc)
    bpy.context.scene.collection.objects.link(wo)
    wo.rotation_euler, wo.location, wo.parent = (R(90), 0, 0), (0, -0.05, 0), root
    wo.data.materials.append(water)
    silt = mat("ss_silt", (0.45, 0.3, 0.15), 0.95, emit=0.1)
    t0, t1 = key_frac(frames, fill[0]), key_frac(frames, fill[1])
    n = 52
    for i in range(n):
        x = -3.35 + 5.1 * (i + 0.5) / n
        zb = bed(x)
        w = 5.1 / n + 0.01
        # deposits arrive from upstream: the left end fills first and highest, the delta creeps toward the dam
        lag = (1 - (i / n)) * 0.0
        top = min(level - 0.15 * (i / n), 1.95)
        hmax = max(0.0, top - zb)
        if hmax <= 0.001:
            continue
        c = box(f"silt{i}", (x, -0.3, zb), (w, 0.3, 1.0), silt, parent=root)
        for v in c.data.vertices:
            v.co.z += 0.5
        start = t0 + int((t1 - t0) * 0.45 * (i / n))
        props.key(c, 1, scale=(w, 0.3, 0.0001))
        props.key(c, start + lag, scale=(w, 0.3, 0.0001))
        props.key(c, t1, scale=(w, 0.3, hmax))
    sm = mat("ss_speck", (0.6, 0.42, 0.22), 0.9, emit=0.4)
    for k in range(40):
        s = sph("speck", (0, 0, 0), rng.uniform(0.02, 0.04), sm, parent=root)
        x0, z0 = rng.uniform(-3.3, -1.5), rng.uniform(0.6, 1.8)
        x1 = x0 + rng.uniform(1.0, 3.0)
        props.key(s, 1, location=(x0, -0.45, z0))
        props.key(s, frames, location=(min(x1, 1.6), -0.45, max(bed(min(x1, 1.6)) + 0.05, z0 - rng.uniform(0.4, 1.2))))
    if labels:
        lm = mat("ss_label", (1.0, 1.0, 1.0), 0.4, emit=1.6)
        for txt, loc, size in (("DAM", (2.05, -0.25, 2.3), 0.2), ("RESERVOIR", (-0.9, -0.25, 2.2), 0.22)):
            fx.text(txt, lm, loc, size=size, depth=0.01).parent = root
        st = fx.text("SILT", mat("ss_silt_label", (1.0, 0.75, 0.4), 0.4, emit=2.0), (-0.6, -0.5, 0.75), size=0.26,
                     depth=0.01)
        st.parent = root
        fx.pop_in(st, key_frac(frames, fill[0] + (fill[1] - fill[0]) * 0.5))
    return root


# ------------------------------------------------------------------ muck
def _truck(name, parent, frames, tip=None):
    g = empty(name)
    g.parent = parent
    yel = mat("truck_yellow", (0.95, 0.65, 0.05), 0.45)
    dark = mat("truck_dark", (0.06, 0.06, 0.07), 0.6)
    glass = mat("truck_glass", (0.2, 0.3, 0.4), 0.1, 0.5)
    box("chassis", (0, 0, 0.9), (7.5, 2.3, 0.4), dark, parent=g)
    box("cab", (-2.9, 0, 2.1), (1.8, 2.4, 2.0), yel, 0.08, g)
    box("windscreen", (-3.82, 0, 2.5), (0.05, 2.0, 0.9), glass, parent=g)
    for x in (-2.8, 0.9, 2.5):
        for s in (-1, 1):
            cyl("wheel", (x, s * 1.15, 0.55), 0.55, 0.45, dark, rot=(R(90), 0, 0), parent=g)
    pivot = empty("bed_pivot")
    pivot.parent, pivot.location = g, (3.6, 0, 1.2)
    bed_m = mat("truck_bed", (0.85, 0.55, 0.05), 0.5)
    box("bed_floor", (-2.6, 0, 0.1), (5.2, 2.4, 0.15), bed_m, parent=pivot)
    for s in (-1, 1):
        box("bed_side", (-2.6, s * 1.15, 0.8), (5.2, 0.12, 1.4), bed_m, parent=pivot)
    box("bed_front", (-5.15, 0, 0.9), (0.12, 2.4, 1.6), bed_m, parent=pivot)
    load = _rock_chunk("load", (-2.4, 0, 1.0), 1.4, rock_mat("load_rock", (0.32, 0.3, 0.28), (0.5, 0.48, 0.45)), 9, pivot)
    load.scale = (1.8, 0.8, 0.5)
    if tip:
        a, b = key_frac(frames, tip[0]), key_frac(frames, tip[1])
        props.key(pivot, 1, rotation_euler=(0, 0, 0))
        props.key(pivot, a, rotation_euler=(0, 0, 0))
        props.key(pivot, b, rotation_euler=(0, R(-50), 0))
        props.key(load, 1, scale=(1.8, 0.8, 0.5))
        props.key(load, a + (b - a) // 2, scale=(1.8, 0.8, 0.5))
        props.key(load, b, scale=(0.4, 0.3, 0.1))
    return g


def muck_dump(frames, dump=(0.1, 0.75), flood=None, rain=False, seed=7, truck=True):
    """A river (along Y, flowing -Y) between rocky banks. On the left bank road a dump truck backs up
    and tips tunnel muck down the slope; a grey heap grows into the channel. flood=[t0, t1]: the river
    turns brown and rises over the heap; rain=True adds rain."""
    rng = random.Random(seed)
    root = empty("muck_dump")
    bank = rock_mat("bank_rock", (0.33, 0.28, 0.2), (0.5, 0.44, 0.33), scale=0.3, bump=0.3)
    grass = mat("bank_grass", (0.16, 0.24, 0.08), 0.95)
    # left bank: road at z 5 from x -40 to -9, slope down to the water's edge at x -3
    _prism_x("lbank", [(-60, -2), (60, -2), (60, 5), (-60, 5)], -40, -9, grass, root)
    lb = _prism_x("lslope", [(-60, -2), (60, -2), (60, 5), (-60, 5)], -9, -3, bank, root)
    for v in lb.data.vertices:
        if v.co.x > -4:
            v.co.z = min(v.co.z, 0.0)
    # right bank: a steep rocky slope from the water (x 3.5) up to a forested shelf at z 12 (x 11)
    _prism_x("rbank", [(-60, -2), (60, -2), (60, 12), (-60, 12)], 11, 45, grass, root)
    rs = _prism_x("rslope", [(-60, -2), (60, -2), (60, 12), (-60, 12)], 3.5, 11, bank, root)
    for v in rs.data.vertices:
        if v.co.x < 4:
            v.co.z = min(v.co.z, 0.0)
    box("riverbed", (0, 0, -1.6), (8, 120, 0.4), rock_mat("bed_rock", (0.2, 0.18, 0.15), (0.32, 0.3, 0.25)), parent=root)
    box("road", (-14, 0, 5.05), (9, 120, 0.1), mat("road", (0.18, 0.17, 0.16), 0.9), parent=root)
    pine = mat("muck_pine", (0.05, 0.12, 0.05), 0.9)
    for k in range(40):
        x, y = rng.uniform(12, 40), rng.uniform(-55, 55)
        s = rng.uniform(0.8, 1.5)
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.6 * s, radius2=0, depth=6 * s, location=(x, y, 12 + 3 * s))
        c = bpy.context.active_object
        c.data.materials.append(pine)
        c.parent = root
    if flood:
        col_deep, col_foam = (0.36, 0.25, 0.13), (0.75, 0.62, 0.45)
    else:
        col_deep, col_foam = (0.03, 0.14, 0.13), (0.7, 0.8, 0.78)
    river = water_mat("muck_river", col_deep, col_foam, flow=(0, -40 if flood else -15), frames=frames, scale=0.15)
    wp = box("water", (0.5, 0, 0.0), (7.5, 120, 0.05), river, parent=root)
    if flood:
        a, b = key_frac(frames, flood[0]), key_frac(frames, flood[1])
        props.key(wp, 1, location=(0.5, 0, 0.0), scale=(7.5, 120, 0.05))
        props.key(wp, a, location=(0.5, 0, 0.0), scale=(7.5, 120, 0.05))
        props.key(wp, b, location=(0.5, 0, 1.4), scale=(11.0, 120, 0.05))
    # the muck heap on the slope and spilling into the channel
    grey = rock_mat("muck", (0.35, 0.33, 0.31), (0.55, 0.53, 0.5), scale=1.2, bump=0.4)
    heap = _rock_chunk("heap", (-3.8, 0, -0.4), 1.0, grey, seed, root)
    a, b = key_frac(frames, dump[0]), key_frac(frames, dump[1])
    props.key(heap, 1, scale=(0.6, 1.6, 0.4))
    props.key(heap, a + (b - a) // 3, scale=(0.6, 1.6, 0.4))
    props.key(heap, b, scale=(4.2, 5.5, 1.5))
    if truck:
        tr = _truck("truck", root, frames, tip=(dump[0] + (dump[1] - dump[0]) * 0.1, dump[0] + (dump[1] - dump[0]) * 0.45))
        tr.location, tr.rotation_euler = (-14.5, 0, 5.1), (0, 0, 0)
    for k in range(26):
        ch = _rock_chunk("muck_chunk", (0, 0, 0), rng.uniform(0.25, 0.6), grey, seed * 31 + k, root)
        t_go = a + (b - a) * (0.25 + 0.6 * k / 26)
        y = rng.uniform(-1.8, 1.8)
        x_end = rng.uniform(-3.2, 1.5)
        props.key(ch, 1, location=(-9.5, y, 6.0), scale=(0, 0, 0))
        props.key(ch, int(t_go), location=(-9.5, y, 6.0), scale=(1, 1, 1))
        props.key(ch, int(t_go) + 6, location=(-6.0, y, 2.5), rotation_euler=(R(90), R(40), 0))
        props.key(ch, int(t_go) + 12, location=(x_end, y + rng.uniform(-0.5, 0.5), 0.25), rotation_euler=(R(200), R(80), 0))
    if rain:
        fx.rain(frames, 12, centre=(-4, -6, 0), count=2600, speed=22, spread=(36, 40)).parent = root
    sl = bpy.data.lights.new("muck_sun", "SUN")
    sl.energy, sl.color = (2.4, (0.75, 0.8, 0.9)) if rain else (3.5, (1.0, 0.9, 0.75))
    so = bpy.data.objects.new("muck_sun", sl)
    so.rotation_euler = (R(50), 0, R(-40))
    bpy.context.scene.collection.objects.link(so)
    return root


# ------------------------------------------------------------------ forest
def forest(frames, rows=8, cols=7, spacing=3.2, fell=(0.15, 0.85), seed=5):
    """Rows of deodar-like pines on a hillside (centred on the origin, rows along +Y). Over fell=[t0, t1]
    they topple one by one, sweeping from the front row back, leaving stumps."""
    rng = random.Random(seed)
    root = empty("forest")
    ground = mat("forest_ground", (0.18, 0.2, 0.08), 0.95)
    box("ground", (0, (rows - 1) * spacing / 2, -0.1), (cols * spacing + 30, rows * spacing + 30, 0.2), ground,
        parent=root)
    needles = mat("deodar", (0.05, 0.16, 0.08), 0.85)
    bark = mat("bark", (0.25, 0.15, 0.08), 0.9)
    stump_m = mat("stump", (0.75, 0.6, 0.38), 0.8)
    a, b = key_frac(frames, fell[0]), key_frac(frames, fell[1])
    total = rows * cols
    order = 0
    for r in range(rows):
        for c in range(cols):
            x = (c - (cols - 1) / 2) * spacing + rng.uniform(-0.6, 0.6)
            y = r * spacing + rng.uniform(-0.6, 0.6)
            s = rng.uniform(0.85, 1.2)
            cyl("stump", (x, y, 0.2), 0.28 * s, 0.4, stump_m, parent=root)
            tree = empty("tree")
            tree.parent, tree.location = root, (x, y, 0.4)
            cyl("trunk", (0, 0, 2.5 * s), 0.25 * s, 5 * s, bark, parent=tree)
            for k in range(4):
                bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=(2.0 - 0.4 * k) * s, radius2=0,
                                                depth=3.2 * s, location=(0, 0, (3 + 1.6 * k) * s))
                cn = bpy.context.active_object
                cn.data.materials.append(needles)
                cn.parent = tree
            f0 = a + int((b - a) * order / total * 0.95)
            fall = rng.choice((-1, 1))
            props.key(tree, 1, rotation_euler=(0, 0, 0))
            props.key(tree, f0, rotation_euler=(0, 0, 0))
            props.key(tree, f0 + 4, rotation_euler=(R(25), R(8 * fall), 0))
            props.key(tree, f0 + 9, rotation_euler=(R(86), R(14 * fall), 0))
            order += 1
    sl = bpy.data.lights.new("forest_sun", "SUN")
    sl.energy, sl.color = 3.5, (1.0, 0.9, 0.75)
    so = bpy.data.objects.new("forest_sun", sl)
    so.rotation_euler = (R(45), 0, R(-30))
    bpy.context.scene.collection.objects.link(so)
    return root


# ------------------------------------------------------------------ protest
SIGNS = ("SAVE\nCHENAB", "NO MORE\nDAMS", "SAVE\nLAHAUL", "LET THE\nRIVER FLOW")


def protest(frames, n=14, seed=8, raise_at=0.15, signs=SIGNS):
    """Villagers in Himachali caps and shawls, facing -Y, holding placards on poles that they pump."""
    rng = random.Random(seed)
    root = empty("protest")
    shawls = [(0.55, 0.08, 0.12), (0.2, 0.25, 0.5), (0.85, 0.8, 0.7), (0.35, 0.2, 0.15), (0.6, 0.35, 0.1)]
    cap_m = [mat("cap_" + str(i), c, 0.7) for i, c in enumerate([(0.1, 0.35, 0.15), (0.55, 0.05, 0.1),
                                                                 (0.05, 0.1, 0.3)])]
    band = mat("cap_band", (0.9, 0.7, 0.1), 0.5, emit=0.3)
    board = mat("placard", (0.97, 0.96, 0.9), 0.6)
    ink = mat("placard_ink", (0.75, 0.05, 0.05), 0.5)
    pole_m = mat("pole", (0.45, 0.3, 0.15), 0.8)
    placed = []
    for i in range(n):
        for _ in range(40):
            x, y = rng.uniform(-3.2, 3.2), rng.uniform(-1.2, 1.6)
            if all((x - p) ** 2 + (y - q) ** 2 > 0.55 for p, q in placed):
                break
        placed.append((x, y))
        w = worker(frames, shirt=rng.choice(shawls), hat=(0.1, 0.1, 0.1), skin=rng.choice(SKIN_TONES), vest=False,
                   sway=2.0, seed=seed * 50 + i, cheer=None)
        w.parent, w.location = root, (x, y, 0)
        for ch in list(w.children_recursive):
            if ch.name.startswith("hat_"):
                bpy.data.objects.remove(ch)
        body = [c for c in w.children if c.name.startswith("worker_body")][0]
        cyl("cap", (0, 0, 1.7), 0.11, 0.1, rng.choice(cap_m), parent=body)
        cyl("cap_band", (0, -0.005, 1.67), 0.112, 0.035, band, parent=body)
        if i % 2 == 0:
            sg = empty("sign")
            sg.parent, sg.location = w, (0.3, -0.1, 1.1)
            cyl("pole", (0, 0, 0.75), 0.025, 1.5, pole_m, parent=sg)
            box("board", (0, -0.03, 1.55), (0.95, 0.04, 0.6), board, parent=sg)
            t = fx.text(signs[(i // 2) % len(signs)], ink, (0, -0.06, 1.55), size=0.15, depth=0.01)
            t.parent = sg
            ph = rng.uniform(0, 6.28)
            f0 = key_frac(frames, raise_at)
            props.key(sg, 1, location=(0.3, -0.1, 0.5))
            props.key(sg, f0, location=(0.3, -0.1, 0.5))
            for k in range(f0 + 4, frames + 1, 4):
                props.key(sg, k, location=(0.3, -0.1, 1.1 + 0.12 * math.sin(ph + k * 0.55)))
    return root


PROPS = {name: fn for name, fn in globals().items()
         if callable(fn) and not name.startswith("_") and getattr(fn, "__module__", None) == __name__}
