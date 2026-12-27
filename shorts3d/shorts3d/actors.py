"""Moving people: period-dressed figures skinned to a skeleton, plus walk, run, row, talk and fight actions.

A figure is built once in a relaxed stance from the CC0 human base mesh, dressed according to an outfit and
cached. `Actor` is one posable copy. `Crowd` bakes a looping action into a few meshes and swaps them per
frame, so hundreds of walkers cost little more than one. Figures face +Y, stand on z = 0, in metres; their
right hand is on +X. Everything animated registers a function in TICKS, called with each frame number."""

from __future__ import annotations

import math
import random

import bmesh
import bpy
import mathutils
import numpy as np
from mathutils.kdtree import KDTree

from . import realism as re3, rig as rigmod

V, M, Q = mathutils.Vector, mathutils.Matrix, mathutils.Quaternion
R = math.radians
VERSION = "b0"
TICKS: list = []


def start_ticks(scene):
    TICKS.clear()
    bpy.app.handlers.frame_change_pre.clear()

    def run(sc, *_):
        for t in TICKS:
            t(sc.frame_current)
    bpy.app.handlers.frame_change_pre.append(run)


# ----------------------------------------------------------------- outfits
# skirt: length below the waist, flare, pleat depth. legs: hose, trouser or bare. feet: boot, shoe or bare.
OUTFITS = {
    # Portuguese, about 1490-1510
    "captain": dict(top="coat", skirt=(0.34, 0.09, 0.02), legs="hose", feet="boot", head="flatcap", beard="full", hair=True, cape=0.95,
                    chain=True, sash=True, trim="hem front cuff"),
    "sailor": dict(top="coat", skirt=(0.20, 0.05, 0.008), legs="trouser", feet="shoe", head="knitcap", beard="short", hair=True, sash=True),
    "marine": dict(top="coat", skirt=(0.24, 0.08, 0.03), legs="hose", feet="boot", head="morion", beard="short", hair=True, cuirass=True),
    "prince": dict(top="coat", skirt=(0.95, 0.20, 0.03), legs="hose", feet="shoe", head="chaperon", beard="", trim="hem front cuff", sash=True),
    "euro_merchant": dict(top="coat", skirt=(0.80, 0.16, 0.03), legs="hose", feet="shoe", head="flatcap", beard="short", hair=True,
                          trim="front cuff", sash=True, purse=True),
    # Ottomans and Arabs
    "ottoman": dict(top="coat", skirt=(0.62, 0.17, 0.03), legs="trouser", feet="boot", head="turban", beard="full", sash=True, trim="hem cuff"),
    "janissary": dict(top="coat", skirt=(0.60, 0.17, 0.03), legs="trouser", feet="boot", head="bork", beard="moustache", sash=True, trim="hem"),
    "arab": dict(top="coat", skirt=(0.86, 0.17, 0.035), legs="trouser", feet="shoe", head="turban", beard="full", sash=True),
    # Malabar
    "malabar": dict(top="bare", skirt=(0.72, 0.09, 0.02), legs="bare", feet="bare", head="topknot", beard="moustache", sash=True),
    "zamorin": dict(top="bare", skirt=(0.80, 0.11, 0.03), legs="bare", feet="bare", head="topknot", beard="moustache", sash=True, armband=True, trim="hem"),
    "nayar": dict(top="bare", skirt=(0.50, 0.10, 0.02), legs="bare", feet="bare", head="topknot", beard="moustache", sash=True, armband=True),
    # Mughals and Deccanis: the long flared jama, trousers, slippers and a wound turban
    "mughal": dict(top="coat", skirt=(0.74, 0.24, 0.04), legs="trouser", feet="shoe", head="turban", beard="moustache", sash=True, trim="hem cuff"),
    "emperor": dict(top="coat", skirt=(0.80, 0.26, 0.04), legs="trouser", feet="shoe", head="turban", beard="moustache", sash=True, chain=True, trim="hem cuff front"),
    "maratha": dict(top="coat", skirt=(0.44, 0.12, 0.03), legs="trouser", feet="shoe", head="turban", beard="moustache", sash=True),
    # Europe, about 1600-1690: doublet, breeches and a broad felt hat
    "cavalier": dict(top="coat", skirt=(0.26, 0.08, 0.02), legs="hose", feet="boot", head="broadhat", beard="short", hair=True, cape=0.75, sash=True, trim="cuff front"),
    "burgher": dict(top="coat", skirt=(0.32, 0.09, 0.02), legs="hose", feet="shoe", head="broadhat", beard="short", hair=True, sash=True, trim="cuff"),
    "jesuit": dict(top="coat", skirt=(0.98, 0.16, 0.03), legs="hose", feet="shoe", head="none", beard="short", hair=True, sash=True),
    # the eighteenth century: long coat, tricorne
    "officer": dict(top="coat", skirt=(0.52, 0.17, 0.03), legs="hose", feet="boot", head="tricorne", beard="", hair=True, sash=True, trim="front cuff hem"),
    "soldier": dict(top="coat", skirt=(0.46, 0.15, 0.03), legs="hose", feet="shoe", head="tricorne", beard="", hair=True, sash=True, trim="cuff"),
    # the nineteenth century: short coatee and trousers under a shako, a covered forage cap for the hot weather, a top hat for civilians
    "linesman": dict(top="coat", skirt=(0.13, 0.03, 0.008), legs="trouser", feet="shoe", head="shako", beard="", hair=True, sash=True, trim="front cuff"),
    "campaigner": dict(top="coat", skirt=(0.18, 0.04, 0.008), legs="trouser", feet="shoe", head="forage", beard="moustache", hair=True, sash=True, trim="cuff"),
    "sepoy19": dict(top="coat", skirt=(0.13, 0.03, 0.008), legs="trouser", feet="shoe", head="shako", beard="moustache", hair=True, sash=True, trim="front cuff"),
    "gentleman": dict(top="coat", skirt=(0.42, 0.10, 0.02), legs="trouser", feet="shoe", head="tophat", beard="", hair=True),
    "sepoy": dict(top="coat", skirt=(0.30, 0.09, 0.02), legs="bare", feet="bare", head="turban", beard="moustache", sash=True, trim="front"),
}


def outfit_colors(coat, sash=(0.3, 0.05, 0.02), turban=(0.6, 0.55, 0.45), trouser=(0.3, 0.24, 0.16), kulah=(0.05, 0.04, 0.04),
                  skin=None, hair=None, plain=True):
    """Materials for one group of people, in realism.SLOTS order."""
    mats = re3.people_materials(coat, sash, turban, kulah)
    if plain:
        mats[1] = re3.pbr("coat_plain", "denim_fabric", 3.0, coat, 0.95, 0.05)
    mats[2] = re3.pbr("trouser", "denim_fabric", 3.0, trouser, 0.95, 0.05)
    if skin:
        mats[0] = re3.noisy("skin", tuple(c * 0.8 for c in skin), skin, 9, 0.5, sss=0.12, bump=0.12)
    if hair:
        mats[9] = re3.noisy("hair", tuple(c * 0.6 for c in hair), hair, 60, 0.55, bump=0.6)
    return mats


FAIR, BROWN, OLIVE = (0.52, 0.29, 0.19), (0.20, 0.095, 0.05), (0.36, 0.19, 0.11)


# ---------------------------------------------------------------- building
def _build(key, bundle):
    o = OUTFITS[key]
    rng = random.Random(key)
    ch = rigmod.load_character(bundle, name="a_" + key)
    rg, body = ch["rig"], ch["body"]
    for s in ch["skel_objs"]:
        s.hide_viewport = True
    rigmod.rest(rg, 1)
    rigmod.body_pose(rg, 1, raise_arm={"L": 14, "R": 14}, elbow={"L": 6, "R": 6}, curl={"L": -28, "R": -28})
    bpy.context.view_layer.update()
    turn = M.Rotation(math.pi, 4, "Z")
    me = re3.evaluated(body)
    me.transform(turn @ body.matrix_world)
    gnames = {g.index: g.name for g in body.vertex_groups}
    bones = [b.name for b in rg.data.bones]
    bi = {b: i for i, b in enumerate(bones)}
    W = np.zeros((len(me.vertices), len(bones)), np.float32)
    for v in me.vertices:
        for g in v.groups:
            n = gnames.get(g.group)
            if n in bi:
                W[v.index, bi[n]] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
    dom = [bones[i] for i in W.argmax(1)]
    top_z = max(v.co.z for v in me.vertices)
    chin_z = top_z - 0.225
    for i, b in enumerate(dom):
        if b in ("head", "neck"):
            dom[i] = "head" if me.vertices[i].co.z > chin_z - 0.012 else "neck"
    bone = lambda b, end="head": turn @ rg.matrix_world @ getattr(rg.pose.bones[b], end)
    kd = KDTree(len(me.vertices))
    for v in me.vertices:
        kd.insert(v.co, v.index)
    kd.balance()

    def part(test, inflate=0.0):
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        keep = [test(dom[v.index], v.co) for v in bm.verts]
        for v in bm.verts:
            v.co += v.normal * (inflate(v.co) if callable(inflate) else inflate)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(keep[v.index] for v in f.verts)], context="FACES")
        return bm

    def to_mesh(bm):
        out = bpy.data.meshes.new("p")
        bm.to_mesh(out)
        bm.free()
        return out

    hips = bone("hips")
    waist_z = hips.z + 0.13
    arms = {s: (bone(f"upper_arm.{s}"), bone(f"forearm.{s}"), bone(f"hand.{s}")) for s in "LR"}
    foot = {s: bone(f"foot.{s}") for s in "LR"}
    knee_z = bone("shin.L").z
    bare = o["top"] == "bare"
    length, flare, pleat = o["skirt"]
    spine = lambda b: b.startswith(("spine", "shoulder", "upper_arm", "forearm"))
    torso = lambda b, c: (spine(b) or b.startswith("hips")) and c.z > hips.z - 0.05 or (b == "neck" and c.z < chin_z - 0.04)

    # skirt or coat tails: a pleated bell from the waist
    def bell(bm, r0=0.0):
        nseg, rows, ph = 72, [], [rng.uniform(0, 6.28) for _ in range(2)]
        for i in range(17):
            t = i / 16
            row = []
            for k in range(nseg):
                a = 2 * math.pi * k / nseg
                fold = (0.55 * math.sin(9 * a + ph[0]) + 0.45 * math.sin(14 * a + ph[1] + t)) * pleat * t ** 0.8
                rad = 0.165 + r0 + flare * t ** 0.85 + fold + 0.02 * math.sin(math.pi * min(1, t * length / 0.3))
                row.append(bm.verts.new((hips.x + 1.1 * rad * math.cos(a), hips.y + 0.95 * rad * math.sin(a), waist_z + 0.04 - t * length)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for k in range(nseg):
                bm.faces.new((a[k], a[(k + 1) % nseg], b[(k + 1) % nseg], b[k]))
        bm.faces.new(rows[0][::-1])
        bm.faces.new(rows[-1])

    cbm = bmesh.new() if bare else part(torso, 0.02)
    bell(cbm)
    bmesh.ops.holes_fill(cbm, edges=[e for e in cbm.edges if e.is_boundary], sides=0)
    coat = re3.remeshed(to_mesh(cbm), 0.014, 5)
    n = len(coat.vertices)
    co, no = np.empty(n * 3), np.empty(n * 3)
    coat.vertices.foreach_get("co", co)
    coat.vertices.foreach_get("normal", no)
    co, no = co.reshape(-1, 3), no.reshape(-1, 3)
    nz = mathutils.noise.noise
    co += no * np.array([nz(V((p[0] * 9, p[1] * 9, p[2] * 24))) + 0.5 * nz(V((p[0] * 24, p[1] * 24, p[2] * 40))) for p in co])[:, None] * 0.009
    coat.vertices.foreach_set("co", co.reshape(-1))
    hem = co[:, 2].min()

    head = [me.vertices[i].co for i, b in enumerate(dom) if b == "head"]
    crown = [c for c in head if c.z > top_z - 0.10]
    lo = [min(c[i] for c in crown) for i in range(2)]
    hi = [max(c[i] for c in crown) for i in range(2)]
    hc = V(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, top_z - 0.075))
    rx, ry = (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2
    hx = sum(c.x for c in head) / len(head)
    front = max(c.y for c in head)
    chin = V((hx, 0, chin_z))
    trim = o.get("trim", "")

    def trimmed(c):
        if "hem" in trim and c.z < hem + 0.04:
            return True
        if "cuff" in trim and any((c - a[2]).length < 0.07 for a in arms.values()):
            return True
        return "front" in trim and c.y > hips.y and abs(c.x - hips.x) < 0.016 and c.z < chin_z - 0.06

    bm = bmesh.new()
    spans = []   # (first vertex, end, rule)

    def add(rule, fn):
        a = len(bm.verts)
        fn()
        bm.verts.ensure_lookup_table()
        spans.append((a, len(bm.verts), rule))

    skin_test = lambda b, c: bare and not b.startswith("hips") and (spine(b)) or b.startswith(
        ("head", "neck", "hand", "thumb", "index", "middle", "ring", "little")) or c.z > chin_z - 0.16 and b.startswith("spine") or (
        b.startswith("forearm") and min((c - a[2]).length for a in arms.values()) < 0.12) or (
        o["feet"] == "bare" and b.startswith("foot")) or (o["legs"] == "bare" and b.startswith(("shin", "thigh")))
    add("body", lambda: re3.append_mesh(bm, to_mesh(part(skin_test)), 0))
    add("skirt", lambda: re3.append_mesh(bm, coat, 1))
    for f in bm.faces:
        if f.material_index == 1 and trimmed(f.calc_center_median()):
            f.material_index = 12
    if o["legs"] != "bare":
        puff = 0.008 if o["legs"] == "hose" else 0.03
        add("body", lambda: re3.append_mesh(bm, to_mesh(part(lambda b, c: b.startswith(("thigh", "shin", "hips")) and c.z < waist_z, puff)), 2))
    if o["feet"] != "bare":
        rise = 0.36 if o["feet"] == "boot" else 0.07
        add("body", lambda: re3.append_mesh(bm, to_mesh(part(
            lambda b, c: b.startswith("foot") or b.startswith("shin") and c.z < foot["L"].z + rise, 0.018 if rise < 0.1 else 0.03)), 3))
    if o.get("cuirass"):
        vb = part(lambda b, c: b.startswith(("spine", "shoulder")) and waist_z - 0.06 < c.z < chin_z - 0.09, 0.066)
        bmesh.ops.holes_fill(vb, edges=[e for e in vb.edges if e.is_boundary], sides=0)
        add("body", lambda: re3.append_mesh(bm, re3.remeshed(to_mesh(vb), 0.012, 8), 6))
    for e in ch["eyes"]:
        em = re3.evaluated(e)
        em.transform(turn @ e.matrix_world)
        add("head", lambda em=em: re3.append_mesh(bm, em, 10))

    # hair on the face and head
    kind = o.get("beard", "")

    def zone(bn, c):
        if bn != "head" or c.y < hc.y - ry * 0.1:
            return False
        lip = abs(c.x - hx) < 0.024 and chin.z + 0.036 < c.z < chin.z + 0.058
        return c.z < chin.z + 0.068 + max(0.0, hc.y + ry * 0.75 - c.y) * 0.45 and not lip
    if kind in ("full", "short"):
        def beard():
            b = part(zone, 0.006 if kind == "full" else 0.0055)
            for v in b.verts:
                v.co += v.normal * nz(v.co * 90) * 0.006
                if kind == "full" and v.co.z < chin.z + 0.02 and v.co.y > hc.y + ry * 0.4:
                    v.co.z -= 0.035 * (1 - min(1, abs(v.co.x - hx) / 0.05))
            re3.append_mesh(bm, to_mesh(b), 9)
        add("head", beard)
    if kind:
        def moustache():
            for sd in (-1, 1):
                re3.tube(bm, [(hx + sd * 0.003, front - 0.020, chin.z + 0.062), (hx + sd * 0.024, front - 0.026, chin.z + 0.058),
                              (hx + sd * 0.043, front - 0.042, chin.z + 0.046)], [0.006, 0.0055, 0.0015], 9, 8, False)
        add("head", moustache)
    scalp = lambda low: (lambda bn, c: bn == "head" and c.z > low + max(0.0, c.y - hc.y + 0.02) * 1.5)
    if o.get("hair") or o["head"] == "topknot":
        def hair():
            low = hc.z - (0.13 if o.get("hair") else 0.05)
            b = part(scalp(low), 0.010)
            for v in b.verts:
                v.co += v.normal * nz(v.co * 60) * 0.008
            re3.append_mesh(bm, to_mesh(b), 9)
        add("head", hair)

    def lathe(prof, mi, z0, squash=1.0, wave=None, nn=40):
        rows = [[bm.verts.new((hc.x + rx * q * math.cos(a), hc.y + ry * q * squash * math.sin(a), z0 + h + (wave(a, q) if wave else 0)))
                 for a in (2 * math.pi * k / nn for k in range(nn))] for q, h in prof]
        for a, b in zip(rows, rows[1:]):
            for k in range(nn):
                f = bm.faces.new((a[k], a[(k + 1) % nn], b[(k + 1) % nn], b[k]))
                f.smooth, f.material_index = True, mi

    def hat():
        h = o["head"]
        if h == "flatcap":
            lathe([(1.12, 0), (1.2, 0.03), (1.72, 0.045), (1.75, 0.065), (1.25, 0.10), (0.6, 0.12), (0.01, 0.122)], 13, hc.z - 0.005,
                  wave=lambda a, q: 0.02 * math.sin(a * 2 + 1) * q)
            re3.tube(bm, re3.ring((hc.x, hc.y, hc.z + 0.012), rx * 1.17, ry * 1.17), 0.012, 12, 8)
            tip = V((hc.x + rx * 1.3, hc.y - 0.02, hc.z + 0.05))
            re3.tube(bm, [tip, tip + V((0.03, -0.06, 0.08)), tip + V((0.03, -0.16, 0.09)), tip + V((0.02, -0.24, 0.03))], [0.008, 0.022, 0.026, 0.004], 4, 8, False, 0.35)
        elif h == "knitcap":
            lathe([(1.12, 0), (1.17, 0.02), (1.12, 0.05), (1.10, 0.09), (0.85, 0.14), (0.45, 0.165), (0.01, 0.17)], 13, hc.z - 0.02)
        elif h == "morion":
            lathe([(1.75, 0.0), (1.72, 0.008), (1.2, 0.035), (1.18, 0.07), (1.05, 0.12), (0.7, 0.165), (0.3, 0.19), (0.01, 0.195)], 6, hc.z - 0.02,
                  wave=lambda a, q: 0.06 * (math.sin(a) ** 2) * max(0, q - 1.1) / 0.6)
            re3.tube(bm, [(hc.x, hc.y + ry * 1.05 * math.cos(a), hc.z + 0.075 + 0.145 * math.sin(a)) for a in np.linspace(0.25, math.pi - 0.25, 14)],
                     [0.004] + [0.016] * 12 + [0.004], 6, 8, False, 0.9)
        elif h == "chaperon":
            lathe([(1.0, 0.04), (1.3, 0.09), (0.9, 0.17), (0.4, 0.2), (0.01, 0.205)], 13, hc.z)
            re3.tube(bm, re3.ring((hc.x, hc.y, hc.z + 0.045), rx * 1.32, ry * 1.32, 40, lambda a: 0.01 * math.sin(3 * a)), 0.045, 13, 12)
            re3.tube(bm, [(hc.x + rx * 1.4, hc.y, hc.z + 0.05), (hc.x + rx * 1.75, hc.y, hc.z - 0.04), (hc.x + rx * 1.7, hc.y - 0.02, hc.z - 0.18),
                          (hc.x + rx * 1.8, hc.y - 0.02, hc.z - 0.3)], [0.03, 0.045, 0.05, 0.055], 13, 10, False, 0.35)
        elif h == "bork":     # the tall white felt cap of the janissaries, folding back
            lathe([(1.14, 0), (1.18, 0.05), (1.12, 0.05)], 12, hc.z - 0.01)
            pts = [(hc.x, hc.y, hc.z + 0.03), (hc.x, hc.y - 0.005, hc.z + 0.16), (hc.x, hc.y - 0.05, hc.z + 0.26), (hc.x, hc.y - 0.15, hc.z + 0.24),
                   (hc.x, hc.y - 0.2, hc.z + 0.05), (hc.x, hc.y - 0.2, hc.z - 0.1)]
            re3.tube(bm, re3.rounded(pts), list(np.interp(np.linspace(0, 5, 26), range(6), [rx * 1.15, rx * 1.05, rx * 0.95, rx * 0.8, rx * 0.75, rx * 0.8])), 4, 16, False, 0.55)
        elif h == "turban":
            re3.ell(bm, (hc.x, hc.y, hc.z + 0.05), (rx * 1.0, ry * 1.0, 0.09), mi=13)
            for k in range(7):
                t = k / 6
                tilt = 14 * (1 if k % 2 else -1) + rng.uniform(-4, 4)
                rr = 1.08 + 0.20 * math.sin(math.pi * (0.2 + 0.7 * t)) - 0.42 * max(0, t - 0.55)
                mx = M.Translation((hc.x, hc.y - 0.004, hc.z + 0.004 + 0.082 * t)) @ mathutils.Euler((R(tilt * 0.6), R(tilt), 0)).to_matrix().to_4x4()
                re3.tube(bm, [mx @ p for p in re3.ring((0, 0, 0), rx * rr, ry * rr, 40, lambda a: 0.004 * math.sin(5 * a + k))], 0.023, 4, 10, True, 0.62)
            re3.ell(bm, (hc.x, hc.y, hc.z + 0.02), (rx * 1.05, ry * 1.05, 0.075), mi=4)
        elif h == "broadhat":
            lathe([(1.12, 0), (1.2, 0.01), (2.15, 0.02), (2.2, 0.032), (1.2, 0.035), (1.14, 0.06), (1.05, 0.13), (0.7, 0.16), (0.01, 0.162)], 13, hc.z - 0.005,
                  wave=lambda a, q: 0.05 * max(0, q - 1.2) * (0.6 + math.sin(a + 0.6)))
            re3.tube(bm, re3.ring((hc.x, hc.y, hc.z + 0.045), rx * 1.17, ry * 1.17), 0.013, 12, 8)
            tip = V((hc.x - rx * 1.2, hc.y, hc.z + 0.06))
            re3.tube(bm, [tip, tip + V((-0.03, -0.05, 0.07)), tip + V((-0.04, -0.15, 0.07)), tip + V((-0.03, -0.25, 0.0))], [0.008, 0.024, 0.028, 0.004], 4, 8, False, 0.35)
        elif h == "tricorne":      # the brim is turned up on three sides, one point to the front
            def brim(a, q):
                up = 0.5 - 0.5 * math.cos(3 * (a - math.pi / 2))
                return 0.085 * up * max(0, q - 1.15) / 0.75
            lathe([(1.12, 0), (1.18, 0.01), (1.9, 0.02), (1.92, 0.032), (1.18, 0.03), (1.10, 0.05), (1.0, 0.10), (0.6, 0.125), (0.01, 0.128)], 13, hc.z - 0.005, wave=brim, nn=60)
            re3.tube(bm, [(hc.x + rx * 1.93 * math.cos(a), hc.y + ry * 1.93 * math.sin(a), hc.z + 0.022 + brim(a, 1.93)) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], 0.007, 12, 6)
        elif h in ("shako", "forage"):   # stiff cap, a little wider at the top; the forage cap is low; both have a peak
            prof = [(1.12, 0), (1.15, 0.03), (1.13, 0.10), (1.20, 0.165), (1.18, 0.175), (0.01, 0.178)] if h == "shako" else \
                [(1.12, 0), (1.16, 0.03), (1.17, 0.07), (1.02, 0.095), (0.6, 0.105), (0.01, 0.107)]
            lathe(prof, 13, hc.z - 0.005)
            rows = [[bm.verts.new((hc.x + rx * q * math.cos(t), hc.y + ry * q * math.sin(t), hc.z + z)) for t in np.linspace(R(28), R(152), 20)]
                    for q, z in ((1.10, 0.012), (1.62, -0.018), (1.62, -0.024), (1.10, 0.004))]
            for r0, r1 in zip(rows, rows[1:]):
                for k in range(19):
                    f = bm.faces.new((r0[k], r0[k + 1], r1[k + 1], r1[k]))
                    f.smooth, f.material_index = True, 13
            if h == "shako":             # brass plate on the front
                re3.ell(bm, (hc.x, hc.y + ry * 1.14, hc.z + 0.085), (0.026, 0.008, 0.034), mi=12)
        elif h == "tophat":
            lathe([(1.12, 0), (1.18, 0.005), (1.72, 0.012), (1.74, 0.02), (1.17, 0.018), (1.10, 0.05), (1.10, 0.15), (1.16, 0.19), (1.12, 0.198), (0.01, 0.20)], 13, hc.z - 0.005,
                  wave=lambda a, q: 0.02 * abs(math.cos(a)) * max(0, q - 1.2))
        elif h == "topknot":  # hair tied in a knot to one side of the front, as Malabar travellers described
            re3.ell(bm, (hc.x + 0.03, hc.y + ry * 0.45, hc.z + 0.085), (0.035, 0.035, 0.03), mi=9)
    add("head", hat)
    if o.get("sash"):
        add("bone:spine1", lambda: [re3.tube(bm, re3.ring((hips.x, hips.y, waist_z - 0.03 + 0.02 * k), 0.186, 0.15, 40,
                                                         lambda a, k=k: 0.009 * math.sin(a + k * 1.4)), 0.02, 5, 8, True, 0.6) for k in range(4)])
    if o.get("purse"):
        add("bone:hips", lambda: re3.ell(bm, (hips.x + 0.21, hips.y + 0.06, waist_z - 0.12), (0.05, 0.05, 0.08), mi=3))
    if o.get("chain") or bare:
        def chain():
            tr = mathutils.bvhtree.BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
            out = []
            for a in np.linspace(0, 2 * math.pi, 48, endpoint=False):
                f_ = (1 + math.cos(a)) / 2
                p = V((hips.x + 0.088 * math.sin(a), 0, chin_z - 0.065 - (0.17 if not bare else 0.12) * f_ ** 1.6))
                sg = 1 if f_ > 0.42 else -1
                hit = tr.ray_cast(V((p.x, hips.y + sg, p.z)), V((0, -sg, 0)))[0]
                if hit:
                    out.append(hit + V((0, sg * (0.008 if bare else 0.032), 0)))
            re3.tube(bm, out, 0.007 if not bare else 0.005, 11, 8, True)
        add("body", chain)
    if o.get("armband"):
        def bands():
            for sh, el, _ in arms.values():
                re3.limb(bm, sh.lerp(el, 0.5), sh.lerp(el, 0.6), 0.062, 0.060, 11, 20)
        add("body", bands)
    if o.get("cape"):
        def cape():
            rows, nn = [], 25
            for i in range(19):
                t = i / 18
                z = chin_z - 0.085 - t * o["cape"]
                rows.append([bm.verts.new((hips.x + (0.17 + 0.17 * t) * u + 0.012 * math.sin(u * 9) * t,
                                           hips.y - (0.10 + 0.13 * min(1, t * 5) + 0.06 * t) + 0.10 * u * u * (1 - 0.3 * t) + 0.03 * math.sin(u * 11 + 1) * t, z))
                             for u in np.linspace(-1, 1, nn)])
            for a, b in zip(rows, rows[1:]):
                for k in range(nn - 1):
                    f = bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
                    f.smooth, f.material_index = True, 5
        add("cape", cape)

    out = bpy.data.meshes.new("figure_" + key)
    bm.to_mesh(out)
    bm.free()
    nv = len(out.vertices)
    P = np.empty(nv * 3)
    out.vertices.foreach_get("co", P)
    P = P.reshape(-1, 3)
    FW = np.zeros((nv, len(bones)), np.float32)
    arm_ix = [i for i, b in enumerate(bones) if b.startswith(("forearm", "hand", "thumb", "index", "middle", "ring", "little"))]
    for a, b, rule in spans:
        for i in range(a, b):
            if rule == "head":
                FW[i, bi["head"]] = 1
            elif rule.startswith("bone:"):
                FW[i, bi[rule[5:]]] = 1
            else:
                near = kd.find_n(P[i], 4)
                ws = np.array([1 / (d + 1e-4) for _, _, d in near])
                FW[i] = (W[[j for _, j, _ in near]] * ws[:, None]).sum(0) / ws.sum()
                drop = waist_z - P[i][2]
                sleeve = any(_seg(P[i], a_[1], a_[2] + (a_[2] - a_[1]) * 0.4) < 0.125 or _seg(P[i], a_[0], a_[1]) < 0.10 for a_ in arms.values())
                if rule == "skirt" and not sleeve:   # cloth on the trunk must not follow a hand that hangs beside it
                    FW[i, arm_ix] = 0
                    if FW[i].sum() < 1e-3:
                        FW[i, bi["hips"]] = 1
                    FW[i] /= FW[i].sum()
                if rule == "skirt" and drop > -0.04 and not sleeve:
                    k = min(1, max(0, (drop + 0.04) / 0.25))
                    side = 0.5 + 0.5 * math.tanh((P[i][0] - hips.x) / 0.07)   # right side is +X
                    leg = 0.62 * min(1, max(0, drop - 0.05) / 0.35)
                    low = min(1, max(0, (knee_z + 0.05 - P[i][2]) / 0.3)) * 0.35
                    s = np.zeros(len(bones), np.float32)
                    s[bi["hips"]] = 1 - leg
                    for sd, w in (("R", side), ("L", 1 - side)):
                        s[bi[f"thigh.{sd}"]] = leg * w * (1 - low)
                        s[bi[f"shin.{sd}"]] = leg * w * low
                    FW[i] = FW[i] * (1 - k) + s * k
                if rule == "cape":
                    t = min(1, max(0, (chin_z - 0.085 - P[i][2]) / 0.35))
                    FW[i] = 0
                    FW[i, bi["spine2"]], FW[i, bi["hips"]] = 1 - 0.5 * t, 0.5 * t

    # the relaxed stance becomes the rest pose
    bpy.context.view_layer.objects.active = rg
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    rg.animation_data_clear()
    rg.data.transform(turn @ rg.matrix_world)
    rg.matrix_world = M()
    obj = bpy.data.objects.new("figure_" + key, out)
    for i, b in enumerate(bones):
        g = obj.vertex_groups.new(name=b)
        for j in np.nonzero(FW[:, i] > 0.004)[0]:
            g.add([int(j)], float(FW[j, i]), "REPLACE")
    for q in range(len(re3.SLOTS)):
        out.materials.append(bpy.data.materials.new(f"slot{q}"))
    rg.name = "rig_" + key
    for s in [*ch["body_objs"], *ch["skel_objs"]]:
        bpy.data.objects.remove(s)
    return obj, rg


def _seg(p, a, b):
    p, d = V(p) - a, b - a
    return (p - d * max(0.0, min(1.0, p.dot(d) / d.length_squared))).length


def figure(key, bundle):
    path = re3.CACHE / f"actor_{key}_{VERSION}.blend"
    if not path.exists():
        obj, rg = _build(key, bundle)
        tmp = path.with_suffix(f".{random.random()}.tmp.blend")
        bpy.data.libraries.write(str(tmp), {obj, rg}, fake_user=True)
        tmp.replace(path)
        for x in (obj, rg):
            bpy.data.objects.remove(x)
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = list(src.objects)
    obj = next(x for x in dst.objects if x.type == "MESH")
    return obj, next(x for x in dst.objects if x.type == "ARMATURE")


# ------------------------------------------------------------------ posing
SIDES = (("R", 1), ("L", -1))


def apply(rg, p):
    """p: plain-language pose. Per-side keys take {"R": deg, "L": deg} or one number for both sides:
    arm (forward), out (sideways), roll (forearm inward), elbow, wrist, leg (forward), spread, knee, ankle, grip.
    Whole-body keys: bend (forward), twist, lean, nod, look."""
    g = lambda k, s: (p.get(k, 0).get(s, 0) if isinstance(p.get(k, 0), dict) else p.get(k, 0))
    rot = {}
    for s, k in SIDES:
        rot[f"upper_arm.{s}"] = [("z", k * g("roll", s)), ("y", -k * (g("out", s) + 7 - 43)), ("x", g("arm", s))]
        rot[f"forearm.{s}"] = [("x", g("elbow", s))]
        rot[f"hand.{s}"] = [("x", g("wrist", s))]
        rot[f"thigh.{s}"] = [("y", -k * g("spread", s)), ("x", g("leg", s))]
        rot[f"shin.{s}"] = [("x", -g("knee", s))]
        rot[f"foot.{s}"] = [("x", g("ankle", s))]
    rot["spine1"] = [("x", -p.get("bend", 0) * 0.5), ("z", p.get("twist", 0) * 0.4), ("y", p.get("lean", 0) * 0.5)]
    rot["spine2"] = [("x", -p.get("bend", 0) * 0.5), ("z", p.get("twist", 0) * 0.6), ("y", p.get("lean", 0) * 0.5)]
    rot["head"] = [("z", p.get("look", 0)), ("x", -p.get("nod", 0))]
    b = rg.data.bones
    for name, turns in rot.items():
        pb = rg.pose.bones[name]
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = rigmod.world_rotation(rg, name, turns)
    for s, k in SIDES:
        a = g("grip", s)
        ax = (b[f"index1.{s}"].head_local - b[f"little1.{s}"].head_local).normalized() * k
        for f in rigmod.FINGERS:
            for i, share in ((1, 0.9), (2, 1.0), (3, 0.7)):
                m = b[f"{f}{i}.{s}"].matrix_local.to_quaternion()
                pb = rg.pose.bones[f"{f}{i}.{s}"]
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = m.inverted() @ Q(ax, R(a * share)) @ m


THIGH, SHIN = 0.43, 0.42


def drop(p):
    """How far the hips sink so the lower foot stays on the ground."""
    g = lambda k, s: (p.get(k, 0).get(s, 0) if isinstance(p.get(k, 0), dict) else p.get(k, 0))
    reach = max(THIGH * math.cos(R(g("leg", s))) + SHIN * math.cos(R(g("leg", s) - g("knee", s))) for s in "RL")
    return reach - THIGH - SHIN


def mix(a, b, t):
    out = {}
    for k in {*a, *b}:
        x, y = a.get(k, 0), b.get(k, 0)
        if isinstance(x, dict) or isinstance(y, dict):
            x = x if isinstance(x, dict) else {"R": x, "L": x}
            y = y if isinstance(y, dict) else {"R": y, "L": y}
            out[k] = {s: x.get(s, 0) * (1 - t) + y.get(s, 0) * t for s in "RL"}
        else:
            out[k] = x * (1 - t) + y * t
    return out


def _gait(u, stride, lift, swing, elbow, bend):
    w = 2 * math.pi * u
    s, c = math.sin(w), math.cos(w)
    return dict(leg={"R": stride * s + 2, "L": -stride * s + 2}, knee={"R": 6 + lift * max(0, c) ** 1.3, "L": 6 + lift * max(0, -c) ** 1.3},
                ankle={"R": 8 * s, "L": -8 * s}, arm={"R": -swing * s, "L": swing * s}, elbow=elbow, twist=5 * s, bend=bend, grip=25)


# action(u, seed): u counts cycles; returns a pose
ACTIONS = {
    "walk": lambda u, q=0: _gait(u, 25, 46, 20, 16, 3),
    "run": lambda u, q=0: _gait(u, 40, 85, 38, 80, 13),
    "idle": lambda u, q=0: dict(arm={"R": 4 + 2 * math.sin(2 * math.pi * u), "L": 3}, elbow={"R": 14, "L": 18}, bend=2 + math.sin(2 * math.pi * u),
                                look=10 * math.sin(2 * math.pi * u * 0.5 + q), leg={"R": 4, "L": -4}, knee=3, grip=20),
    "march_spear": lambda u, q=0: {**_gait(u, 25, 46, 20, 16, 3), "arm": {"R": 28, "L": 20 * math.sin(2 * math.pi * u)}, "elbow": {"R": 95, "L": 30},
                                   "grip": {"R": 85, "L": 50}},
    "march": lambda u, q=0: {**_gait(u, 25, 46, 20, 16, 1), "arm": {"R": 28, "L": 20 * math.sin(2 * math.pi * u)}, "elbow": {"R": 95, "L": 12},
                             "grip": {"R": 85, "L": 40}},
    "charge": lambda u, q=0: {**_gait(u, 40, 85, 38, 80, 16), "arm": {"R": 120 + 14 * math.sin(2 * math.pi * u), "L": 40}, "elbow": {"R": 45, "L": 80},
                              "grip": 85},
    "talk": lambda u, q=0: dict(arm={"R": 34 + 16 * math.sin(2 * math.pi * u + q), "L": 12}, elbow={"R": 72 + 26 * math.sin(2 * math.pi * u * 2 + q), "L": 40},
                                out={"R": 14, "L": 6}, nod=5 * math.sin(4 * math.pi * u), look=7 * math.sin(2 * math.pi * u), bend=4, grip={"R": 12, "L": 35},
                                leg={"R": 5, "L": -5}, knee=4),
    "cheer": lambda u, q=0: dict(arm={"R": 155 + 18 * math.sin(2 * math.pi * u), "L": 20}, elbow={"R": 25 + 20 * math.sin(2 * math.pi * u + 1), "L": 40},
                                 out={"R": 10, "L": 10}, grip=70, knee=6 + 6 * abs(math.sin(2 * math.pi * u)), leg=3),
    "point": lambda u, q=0: dict(arm={"R": 88 + 2 * math.sin(2 * math.pi * u), "L": 5}, elbow={"R": 4, "L": 40}, out={"R": 6, "L": 12}, grip={"R": 25, "L": 40},
                                 bend=2, leg={"R": 12, "L": -8}, knee={"R": 8, "L": 2}),
    "bow": lambda u, q=0: dict(bend=34, nod=14, arm={"R": 40, "L": 10}, elbow={"R": 80, "L": 20}, roll={"R": 50, "L": 0}, knee=8, leg=6, grip=20),
    "row": lambda u, q=0: dict(leg=80, knee=42, spread=4, bend=20 + 20 * math.sin(2 * math.pi * u), arm=62 + 8 * math.sin(2 * math.pi * u),
                               elbow=38 - 32 * math.sin(2 * math.pi * u), grip=80, nod=-8),
    "sit": lambda u, q=0: dict(leg=82, knee=84, spread=9, bend=4 + math.sin(2 * math.pi * u), arm=28, elbow=48, roll=14, grip=30, look=8 * math.sin(math.pi * u + q)),
    "haul": lambda u, q=0: dict(leg={"R": 24, "L": -16}, knee={"R": 26, "L": 12}, bend=6 - 12 * math.sin(2 * math.pi * u), arm=78 + 22 * math.sin(2 * math.pi * u),
                                elbow=50 - 30 * math.sin(2 * math.pi * u), grip=80),
    "steer": lambda u, q=0: dict(arm=66 + 8 * math.sin(2 * math.pi * u), elbow=42 + 10 * math.cos(2 * math.pi * u), out=14, grip=80, leg={"R": 14, "L": -12}, knee=10,
                                 bend=6, lean=6 * math.sin(2 * math.pi * u)),
    "aim": lambda u, q=0: dict(arm={"R": 24, "L": 58}, elbow={"R": 100, "L": 26}, roll={"R": 14, "L": 38}, out={"R": 16, "L": 0}, leg={"R": -14, "L": 18}, knee={"R": 4, "L": 14},
                               bend=5 + 0.8 * math.sin(2 * math.pi * u), nod=6, grip=75),
    "kneel_aim": lambda u, q=0: dict(arm={"R": 24, "L": 58}, elbow={"R": 100, "L": 26}, roll={"R": 14, "L": 38}, out={"R": 16, "L": 0}, leg={"R": -5, "L": 85}, knee={"R": 95, "L": 85},
                                     ankle={"R": -35, "L": 0}, bend=6 + math.sin(2 * math.pi * u), nod=6, grip=75),
    "load": lambda u, q=0: dict(arm={"R": 58 + 18 * math.sin(2 * math.pi * u), "L": 34}, elbow={"R": 96 - 22 * math.sin(2 * math.pi * u), "L": 70}, roll={"R": 20, "L": 25},
                                bend=8, nod=22, leg={"R": 8, "L": -8}, knee=5, grip=75),
    "present": lambda u, q=0: dict(arm={"R": 34, "L": 32}, elbow={"R": 50, "L": 52}, roll=50, out=4, bend=12 + 2 * math.sin(2 * math.pi * u), nod=10, grip=20, leg={"R": 8, "L": -6}, knee=6),
    "salaam": lambda u, q=0: dict(bend=26 + 3 * math.sin(2 * math.pi * u), nod=14, arm={"R": 62, "L": 6}, elbow={"R": 112, "L": 14}, roll={"R": 30, "L": 0}, knee=6, leg=4, grip=10),
    "read": lambda u, q=0: dict(arm=16, elbow=56, roll=38, nod=26, bend=4, look=6 * math.sin(2 * math.pi * u), leg={"R": 5, "L": -5}, knee=4, grip=55),
    "kneel": lambda u, q=0: dict(leg={"R": -5, "L": 85}, knee={"R": 95, "L": 85}, ankle={"R": -35, "L": 0}, bend=16, nod=22, arm=30, elbow=60, roll=30, grip=30),
    "look_out": lambda u, q=0: dict(arm={"R": 72, "L": 20}, elbow={"R": 118, "L": 60}, roll={"R": 40, "L": 0}, leg={"R": 18, "L": -10}, knee={"R": 14, "L": 2}, bend=5,
                                    look=9 * math.sin(math.pi * u), grip={"R": 10, "L": 60}),
}
SPEED = {"walk": 1.42, "march_spear": 1.42, "march": 1.42, "run": 2.7, "charge": 2.7}   # metres per cycle


def held(kind, mats):
    """Something for the right hand; the grip is at the origin and +Z is up when the arm hangs."""
    L, bm = re3.limb, bmesh.new()
    if kind == "spear":
        L(bm, (0, 0, -1.0), (0, 0, 1.45), 0.016, 0.013, 7, 8)
        L(bm, (0, 0, 1.45), (0, 0, 1.72), 0.03, 0.001, 6, 6, False)
    elif kind == "sword":
        L(bm, (0, 0, -0.08), (0, 0, 0.07), 0.013, 0.013, 3, 8)
        re3.cube(bm, (0, 0, 0.08), (0.02, 0.2, 0.018), 11)
        re3.cube(bm, (0, 0, 0.5), (0.007, 0.042, 0.84), 6)
    elif kind == "sabre":
        pts = [V((0, 0.10 * (k / 9) ** 2 * 1.6, 0.05 + 0.085 * k)) for k in range(10)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            L(bm, a, b, 0.019 * (1 - i / 11), 0.018 * (1 - i / 11), 6, 4)
        L(bm, (0, 0, -0.08), (0, 0, 0.05), 0.013, 0.013, 11, 8)
    elif kind in ("musket", "musket_up"):      # "musket" is held to aim, "musket_up" rides on the shoulder
        d = V((0, 0, 1))
        L(bm, d * -0.34, d * 0.02, 0.036, 0.024, 7, 8)
        L(bm, d * 0.0, d * 0.72, 0.022, 0.017, 7, 8)
        L(bm, d * 0.05, d * 1.08, 0.013, 0.011, 6, 8)
        L(bm, d * 1.02, d * 1.42, 0.007, 0.002, 6, 5)
    elif kind == "scroll":
        L(bm, (-0.16, 0.02, 0.0), (0.16, 0.02, 0.0), 0.024, 0.024, 12, 12)
    elif kind == "charter":
        re3.cube(bm, (0.05, 0.16, 0.02), (0.30, 0.40, 0.006), 12)
        re3.ell(bm, (0.05, 0.34, 0.0), (0.035, 0.035, 0.012), mi=5)
    elif kind == "chest":
        re3.cube(bm, (0.12, 0.10, -0.02), (0.42, 0.28, 0.22), 7)
        re3.cube(bm, (0.12, 0.10, 0.09), (0.44, 0.30, 0.03), 11)
    elif kind == "sack":
        re3.ell(bm, (0, 0.03, -0.08), (0.085, 0.085, 0.10), mi=2)
        L(bm, (0, 0.03, 0.0), (0, 0.03, 0.06), 0.02, 0.05, 2, 12)
    elif kind == "flag":
        L(bm, (0, 0, -1.0), (0, 0, 2.4), 0.018, 0.013, 7, 8)
        n = 22
        rows = [[bm.verts.new((0.12 * math.sin(i * 0.55) * i / n, -0.02 - 1.15 * i / n, 2.32 - j * 0.24 - 0.1 * i / n)) for j in range(4)] for i in range(n + 1)]
        for a, b in zip(rows, rows[1:]):
            for j in range(3):
                f = bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
                f.smooth, f.material_index = True, 5
    me = bpy.data.meshes.new("held_" + kind)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


class Actor:
    def __init__(self, key, bundle, mats, at=(0, 0, 0), turn=0, parent=None, hold=None, scale=1.0):
        self.obj, self.rig = figure(key, bundle)
        sc = bpy.context.scene.collection
        sc.objects.link(self.rig)
        sc.objects.link(self.obj)
        self.rig.hide_render = True
        for i, m in enumerate(mats):   # clear() would reset every face to slot 0
            self.obj.data.materials[i] = m
        self.obj.parent = self.rig
        self.obj.modifiers.new("skin", "ARMATURE").object = self.rig
        self.rig.parent = parent
        self.rig.scale = (scale,) * 3
        self.place(at, turn)
        if hold:
            self.hold(hold, mats)

    def hold(self, kind, mats, tilt=0):
        h = bpy.data.objects.new("held", held(kind, mats))
        bpy.context.scene.collection.objects.link(h)
        b = self.rig.data.bones["hand.R"]
        h.parent, h.parent_type, h.parent_bone = self.rig, "BONE", "hand.R"
        # parented to the bone tail: undo the bone's rest orientation so the prop starts upright in the fist
        rest = b.matrix_local @ M.Translation((0, b.length, 0))
        grip = b.head_local.lerp(b.tail_local, 0.85) + V((-0.03, 0.0, -0.01))
        h.matrix_basis = rest.inverted() @ M.Translation(grip) @ M.Rotation(R(-90 + tilt), 4, "X")
        if kind == "musket":           # set in the hand so that it points straight ahead when aimed
            apply(self.rig, ACTIONS["aim"](0))
            bpy.context.view_layer.update()
            now = self.rig.pose.bones["hand.R"].matrix @ M.Translation((0, b.length, 0))
            h.matrix_basis = now.inverted() @ M.Translation((now @ rest.inverted()) @ grip) @ M.Rotation(R(-88), 4, "X") @ M.Rotation(R(-4), 4, "Y")
        self.prop = h
        return h

    def place(self, at, turn):
        self.at, self.turn = V(at), turn
        self.rig.location, self.rig.rotation_euler = self.at, (0, 0, R(turn))

    def pose(self, p, sink=True):
        apply(self.rig, p)
        self.rig.location.z = self.at.z + (drop(p) if sink else p.get("up", 0))

    def play(self, beats, fps, seed=0.0, sink=True):
        """beats: [(start second, action or pose, cycles per second, path point (x, y) reached at the next beat, heading)].
        Walks between points, blending actions over a third of a second."""
        beats = [(*b, *([None] * (5 - len(b)))) for b in beats]

        def tick(f):
            t = (f - 1) / fps
            i = max(k for k, b in enumerate(beats) if b[0] <= t or k == 0)
            pose = self._at(beats[i], t, seed)
            since = t - beats[i][0]
            if i and since < 0.35:
                pose = mix(self._at(beats[i - 1], t, seed), pose, since / 0.35)
            to, frm = beats[i][3], next((b[3] for b in beats[i - 1::-1] if b[3]), None) if i else None
            end = beats[i + 1][0] if i + 1 < len(beats) else None
            if to is not None:
                a = V((*(frm or (self.at.x, self.at.y)), self.at.z))
                k = min(1, since / ((end or beats[i][0] + 3) - beats[i][0]))
                p = a.lerp(V((*to, self.at.z)), k)
                d = V((*to, self.at.z)) - a
                self.rig.location = p
                if beats[i][4] is None and d.length > 0.05:
                    self.rig.rotation_euler.z = math.atan2(-d.x, d.y)
            elif frm:
                self.rig.location = V((*frm, self.at.z))
            if beats[i][4] is not None:
                self.rig.rotation_euler.z = R(beats[i][4])
            base = self.rig.location.z = self.at.z
            apply(self.rig, pose)
            self.rig.location.z = base + (drop(pose) if sink else 0)
        TICKS.append(tick)
        return self

    @staticmethod
    def _at(b, t, seed):
        a = b[1]
        return a if isinstance(a, dict) else ACTIONS[a]((t * (b[2] or 0.5)) + seed, seed)


class Crowd:
    """Many copies of one figure looping an action, optionally moving along their heading."""

    def __init__(self, key, bundle, mats, action, hold=None, phases=12):
        a = Actor(key, bundle, mats, hold=hold)
        self.action, self.frames, self.people = action, [], []
        dg = bpy.context.evaluated_depsgraph_get
        for i in range(phases):
            a.pose(ACTIONS[action](i / phases), sink=action != "row")  # rowers sit on a thwart, not the ground
            bpy.context.view_layer.update()
            bm = bmesh.new()
            for o in (a.obj, *([a.prop] if hold else [])):
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg()))
                me.transform(o.matrix_world)
                bm.from_mesh(me)
            out = bpy.data.meshes.new(f"{key}_{action}_{i}")
            bm.to_mesh(out)
            bm.free()
            for m in mats:
                out.materials.append(m)
            self.frames.append(out)
        for o in (a.obj, a.rig, *([a.prop] if hold else [])):
            bpy.data.objects.remove(o)

    def add(self, at, turn=0, rate=1.0, move=None, parent=None, scale=1.0, phase=None, fps=12, start=0.0, stop=None):
        """rate: cycles per second. move: metres per second along the heading (None: match the gait)."""
        ph = random.random() if phase is None else phase
        o = bpy.data.objects.new(self.frames[0].name, self.frames[0])
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler, o.scale, o.parent = at, (0, 0, R(turn)), (scale,) * 3, parent
        speed = SPEED.get(self.action, 0) * rate if move is None else move
        d = V((-math.sin(R(turn)), math.cos(R(turn)), 0)) * speed
        base, n = V(at), len(self.frames)

        def tick(f):
            t = max(0.0, (f - 1) / fps - start)
            if stop is not None:
                t = min(t, stop - start)
            o.data = self.frames[int((t * rate + ph) * n) % n]
            o.location = base + d * t
        TICKS.append(tick)
        self.people.append(o)
        return o
