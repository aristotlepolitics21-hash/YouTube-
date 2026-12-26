"""Fighting and trading scenes for the history films: burning harbours, a stormed trading post, quays and meetings.

Same conventions as story.py: +Y is forward for people and ships, times are fractions of the shot unless named seconds."""

from __future__ import annotations

import math
import random

import bmesh
import bpy
import mathutils
import numpy as np

from . import actors as A, history as H, kit, realism as re3, sea
from .story import FOLD, begin, block, camera, drift, fire_glow, fireball, gulls, haze_of, house, hut, sack_open, wear

V, M = mathutils.Vector, mathutils.Matrix
R = math.radians
TICKS = A.TICKS
CROSS = (0.42, 0.015, 0.01)
BLACK = (0.022, 0.026, 0.045)


# ------------------------------------------------------------------ fire
def flame_mat():
    """A licking tongue of fire for camera-facing cards (x, y in -1..1), animated through the noise."""
    m = bpy.data.materials.get("flames")
    if m:
        return m
    m = bpy.data.materials.new("flames")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    n, l = nt.nodes, nt.links

    def op(kind, a, b=0.0, clamp=False):
        x = n.new("ShaderNodeMath")
        x.operation, x.use_clamp = kind, clamp
        for i, q in enumerate((a, b)):
            if isinstance(q, (int, float)):
                x.inputs[i].default_value = q
            else:
                l.new(q, x.inputs[i])
        return x.outputs[0]
    tc, oi, sp, cb, ns = (n.new("ShaderNode" + k) for k in ("TexCoord", "ObjectInfo", "SeparateXYZ", "CombineXYZ", "TexNoise"))
    time = n.new("ShaderNodeValue")
    time.name = "time"
    l.new(tc.outputs["Object"], sp.inputs[0])
    x, y = sp.outputs[0], sp.outputs[1]
    l.new(op("MULTIPLY", x, 1.5), cb.inputs[0])
    l.new(op("SUBTRACT", op("MULTIPLY", y, 0.8), time.outputs[0]), cb.inputs[1])
    l.new(op("MULTIPLY", oi.outputs["Random"], 60.0), cb.inputs[2])
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 1.7, 5
    l.new(cb.outputs[0], ns.inputs["Vector"])
    up = op("MULTIPLY", op("ADD", y, 1.0), 0.5)                                       # 0 at the root, 1 at the tip
    sway = op("MULTIPLY", op("SUBTRACT", ns.outputs[0], 0.5), op("MULTIPLY", up, 1.5))
    half = op("MULTIPLY", op("POWER", op("SUBTRACT", 1.0, up, True), 0.75), 0.72)
    d = op("SUBTRACT", half, op("ABSOLUTE", op("ADD", x, sway)))
    body = op("ADD", op("MULTIPLY", d, 2.0), op("MULTIPLY", op("SUBTRACT", ns.outputs[0], 0.52), 2.2))
    root = op("MULTIPLY", up, 7.0, True)
    a = op("MULTIPLY", op("MULTIPLY", body, 1.6, True), root)
    cr = n.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].color, e[1].color = (0.75, 0.035, 0.001, 1), (1, 0.36, 0.045, 1)
    e[1].position = 0.85
    l.new(body, cr.inputs[0])
    em, tr, mx, out = (n.new("ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
    em.inputs["Strength"].default_value = 2.3
    l.new(cr.outputs[0], em.inputs[0])
    l.new(op("MULTIPLY", a, 0.85), mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs[0])
    return m


def blaze(at, size, fps, scene, n=7, spread=1.0, seed=0, start=0.0, glow=1.0, parent=None, smoke=True, wind=(0.9, 0, 1.6), dark=0.05):
    """A fire that takes hold at `start` seconds: flames, light and a dark column of smoke."""
    m, rng = flame_mat(), random.Random(seed)
    for i in range(n):
        p = V(at) + V((rng.uniform(-1, 1), rng.uniform(-0.6, 0.6), 0)) * size * 0.55 * spread
        s = size * rng.uniform(0.55, 1.1)
        o = H._puff("flame", p, m, (s * 0.55, s, 1))
        o.parent = parent
        ph = rng.uniform(0, 9)

        def tick(f, o=o, p=p, s=s, ph=ph):
            t = (f - 1) / fps
            m.node_tree.nodes["time"].outputs[0].default_value = t * 1.6
            k = min(1, max(0, (t - start) / 1.1)) * (0.88 + 0.16 * math.sin(t * 7 + ph))
            o.hide_render = k <= 0.02
            o.scale = (s * 0.55 * k, s * k, 1)
            o.location = p + V((0, 0, s * k * 0.86))
        TICKS.append(tick)
    if glow:
        l = bpy.data.lights.new("blaze", "POINT")
        l.color, l.shadow_soft_size = (1, 0.40, 0.11), size * 0.4
        lo = bpy.data.objects.new("blaze", l)
        lo.location, lo.parent = V(at) + V((0, 0, size)), parent
        scene.collection.objects.link(lo)
        TICKS.append(lambda f: setattr(l, "energy", 260 * glow * size ** 2 * min(1, max(0, ((f - 1) / fps - start) / 1.1)) * (0.85 + 0.15 * math.sin(f * 2.1) + 0.12 * math.sin(f * 3.7 + 1))))
    if smoke:
        sm = bpy.data.materials.get("soot") or H._smoke_mat((dark, dark * 0.9, dark * 0.85), 0.62)
        sm.name = "soot"
        life, k0 = 6.0, 22
        for i in range(k0):
            o = H._puff("soot", at, sm)
            o.parent = parent
            r, dx = rng.uniform(0.7, 1.25), V((rng.uniform(-0.35, 0.35), rng.uniform(-0.3, 0.3), 0)) * size
            off = i / k0 * life

            def tick(f, o=o, r=r, dx=dx, off=off):
                t = (f - 1) / fps
                q = (t + off) % life                       # a steady column: puffs are reborn in the flames
                k = min(1, max(0, (t - start) / 1.5)) if q > t else (1 if t - q >= start else 0)
                w = V(wind) * size * 0.42
                o.location = V(at) + dx + V((w.x * q * (0.4 + 0.16 * q), w.y * q, size * 0.8 + w.z * q))
                g = size * r * (0.42 + 0.34 * q) * k
                o.scale = (g, g, 1)
                o.hide_render = k <= 0
            TICKS.append(tick)


def gunfire(at, d, t, frames, smoke, flash, seed=0, size=1.0):
    """One cannon firing from `at` along d: a tongue of fire, a light, and smoke that hangs."""
    rng, d = random.Random(seed), V(d).normalized()
    f0 = kit.key_frac(frames, t)
    fl = kit.sph("muzzle", at, 1.0, flash)
    fl.rotation_mode, fl.rotation_quaternion = "QUATERNION", d.to_track_quat("Y", "Z")
    l = bpy.data.lights.new("muzzle", "POINT")
    l.color, l.shadow_soft_size = (1, 0.6, 0.25), 0.4
    lo = bpy.data.objects.new("muzzle_light", l)
    lo.location = V(at) + d * size
    bpy.context.scene.collection.objects.link(lo)
    side = d.cross(V((0, 0, 1)))
    puffs = []
    for _ in range(11):
        o = H._puff("puff", at, smoke)
        puffs.append((o, d * rng.uniform(0.6, 5.0) + side * rng.uniform(-0.9, 0.9) + V((0, 0, rng.uniform(-0.2, 1.0))), rng.uniform(0.7, 1.35)))

    def tick(f):
        k = f - f0
        s = {0: 0.95, 1: 0.7, 2: 0.35}.get(k, 0) * size
        fl.hide_render, fl.scale = s == 0, (s * 0.6, s * 1.9, s * 0.6)
        fl.location = V(at) + d * s * 1.4
        l.energy = {0: 5200, 1: 2600, 2: 700}.get(k, 0) * size * size
        for o, v, r in puffs:
            o.hide_render = k < 0
            e = 1 - math.exp(-max(0, k) * 0.35)
            o.location = V(at) + v * size * e + V((0.02 * k, 0, 0.022 * k)) * size
            g = r * size * (0.35 + 0.75 * e + 0.012 * max(0, k))
            o.scale = (g, g, 1)
    TICKS.append(tick)


def strike(at, t, frames, fps, dust, flash, clod, seed=0, size=1.0, shell=False):
    """A cannonball landing: a burst of sand and flying clods. Solid shot does not explode; shell=True adds a fire flash."""
    rng, f0 = random.Random(seed), kit.key_frac(frames, t)
    bits = []
    me = bpy.data.meshes.get("clod_" + clod.name)
    if me is None:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
        me = bpy.data.meshes.new("clod_" + clod.name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(clod)
    for _ in range(70):
        o = bpy.data.objects.new("clod", me)
        bpy.context.scene.collection.objects.link(o)
        s = rng.uniform(0.012, 0.055) * size
        o.scale = (s, s * rng.uniform(0.6, 1.6), s)
        a = rng.uniform(0, 6.28)
        sp = rng.uniform(0.3, 3.4) * size
        bits.append((o, V((sp * math.cos(a), sp * math.sin(a), rng.uniform(4, 10) * size ** 0.5))))
    puffs = []
    for _ in range(12):
        o = H._puff("burst", at, dust)
        puffs.append((o, V((rng.uniform(-1.4, 1.4), rng.uniform(-0.8, 0.8), rng.uniform(0.2, 3.4))) * size, rng.uniform(0.6, 1.2) * size))
    fl = None if not shell else kit.sph("burst_fire", at, 1.0, flash)

    def tick(f):
        k = f - f0
        q = k / fps
        for o, v in bits:
            p = V(at) + v * max(0, q) - V((0, 0, 4.9 * q * q if q > 0 else 0))
            o.hide_render = k < 0 or p.z < at[2] - 0.2
            o.location = p
        e = 1 - math.exp(-max(0, k) * 0.45)
        for o, v, r in puffs:
            o.hide_render = k < 0
            o.location = V(at) + v * e + V((0.03 * k, 0, 0))
            g = r * (0.3 + 0.95 * e + 0.015 * max(0, k))
            o.scale = (g, g, 1)
        if fl:
            s = {0: 0.8, 1: 1.0, 2: 0.5}.get(k, 0) * size
            fl.hide_render, fl.scale = s == 0, (s, s, s)
    TICKS.append(tick)


# ------------------------------------------------------------------ the dhow
class Dhow:
    """An Arab trading dhow: long raked bow, high stern, two lateen sails. Bow points to +Y; root, body and half as in sea.Ship."""

    def __init__(self, at=(0, 0), turn=0, knots=0.0, rock=1.0, fps=12, seed=0.0, sails=True, scale=1.0, wake=False):
        self.root, self.body = kit.empty("dhow"), kit.empty("dhow_body")
        self.body.parent, self.body.scale, self.half = self.root, (scale,) * 3, 9.0 * scale
        self.root.rotation_euler = (0, 0, R(turn))
        wood = bpy.data.materials.get("dhow_wood") or re3.pbr("dhow_wood", "weathered_brown_planks", 0.35, (0.17, 0.085, 0.035), 0.45)
        spar = bpy.data.materials.get("dhow_spar") or re3.pbr("dhow_spar", "dark_wooden_planks", 0.5, (0.12, 0.06, 0.03), 0.4)
        cloth = bpy.data.materials.get("dhow_sail") or re3.pbr("dhow_sail", "hessian_230", 0.9, (0.40, 0.31, 0.20), 0.8)
        N, K = 44, 16
        bm, rows = bmesh.new(), []
        for i in range(N + 1):
            u = i / N * 2 - 1                              # -1 stern, 1 bow
            w = 2.6 * (1 - max(0, u) ** 2.3) ** 0.8 * (1 - 0.42 * max(0, -u) ** 2.4) + 0.04
            sheer = 1.75 + 1.7 * max(0, -u) ** 2.6 + 1.25 * max(0, u) ** 2.4
            keel = -1.5 + 1.2 * max(0, -u - 0.75) * 4 * 0.3 + 2.7 * max(0, u - 0.45) ** 1.5 * 1.5
            row = []
            for k in range(K + 1):
                a = math.pi * k / K
                c, s = math.cos(a), math.sin(a)
                z = sheer - (sheer - keel) * s ** 0.8
                rake = 3.6 * max(0, u) ** 2 * (z + 1.5) / 4.5 - 0.9 * max(0, -u) ** 3 * (z + 1.5) / 5
                row.append(bm.verts.new((-w * c * (0.62 + 0.38 * (1 - s) ** 0.35), u * 7.4 + rake, z)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for k in range(K):
                bm.faces.new((a[k], a[k + 1], b[k + 1], b[k])).smooth = True
        bm.faces.new(rows[0])
        deck = [(rows[i][0].co.copy(), rows[i][K].co.copy()) for i in range(1, N)]
        ds = [[bm.verts.new((p.x * 0.97, p.y, 1.05 + (1.5 if j < 9 else 0) + 0.5 * max(0, (j - 32) / 12))) for p in pr] for j, pr in enumerate(deck)]
        for a, b in zip(ds, ds[1:]):
            bm.faces.new((a[0], a[1], b[1], b[0]))
        self._mesh("dhow_hull", bm, wood)
        bm = bmesh.new()                                   # rubbing strakes and the stem post
        for kk, r in ((0, 0.085), (K, 0.085), (2, 0.05), (K - 2, 0.05)):
            re3.tube(bm, [rows_co for rows_co in self._line(kk, N, K)], r, 0, 6, False)
        re3.tube(bm, [V((0, 7.4, -0.6)), V((0, 9.3, 1.2)), V((0, 11.2, 3.5))], [0.16, 0.13, 0.10], 0, 8, False)
        self._mesh("dhow_trim", bm, spar)
        for (y, h, L, up) in ((1.6, 9.5, 15.0, 0.55), (-4.3, 7.4, 9.5, 0.62)):
            bm = bmesh.new()
            top = V((0, y + 1.4, h + 0.6))
            re3.tube(bm, [V((0, y, 0.6)), top], [0.17, 0.10], 0, 10, False)
            d = V((0.12, -math.cos(up), math.sin(up)))     # the long yard slants up toward the stern
            a, b = top - d * L * 0.42 + V((0.22, 0, -0.5)), top + d * L * 0.58 + V((0.22, 0, -0.5))
            re3.tube(bm, [a.lerp(b, t) + V((0, 0, 0.5 * math.sin(t * 3.14))) for t in np.linspace(0, 1, 9)], [0.05 + 0.07 * math.sin(3.14 * t) for t in np.linspace(0, 1, 9)], 0, 8, False)
            for x, yy in ((-2.0, y - 1.0), (2.0, y - 1.0), (-1.9, y - 2.2), (1.9, y - 2.2)):
                re3.tube(bm, [top - V((0, 0, 0.4)), V((x, yy, 1.8))], 0.018, 0, 4, False)
            self._mesh("dhow_mast", bm, spar)
            if sails:
                clew = V((1.1, b.y + 0.9, 2.5 if y > 0 else 4.0))
                bm, nn = bmesh.new(), 18
                g = []
                for i in range(nn + 1):
                    s = i / nn
                    e = a.lerp(b, 0.03 + 0.94 * s) + V((0, 0, 0.5 * math.sin(s * 3.14) - 0.1))
                    foot = a.lerp(clew, 0.03 + 0.97 * s)
                    g.append([bm.verts.new(e.lerp(foot, j / nn) + V((1.5 * math.sin(3.14 * s) ** 0.8 * math.sin(3.14 * min(1, j / nn * 0.92 + 0.02)), 0, 0))) for j in range(nn + 1)])
                for p, q in zip(g, g[1:]):
                    for j in range(nn):
                        bm.faces.new((p[j], q[j], q[j + 1], p[j + 1])).smooth = True
                self._mesh("dhow_canvas", bm, cloth)
        for x, yy, zz, s in ((-0.8, -0.8, 1.3, 0.75), (0.7, -1.7, 1.3, 0.8), (0.2, 3.6, 1.3, 0.7)):
            kit.box("cargo", (x, yy, zz), (s, s * 1.2, s * 0.8), spar, 0.04, self.body)
        v = V((-math.sin(R(turn)), math.cos(R(turn)), 0)) * knots
        base = V((*at, 0))

        def tick(f):
            t = (f - 1) / fps
            q = t + seed
            self.root.location = base + v * t
            self.body.location.z = rock * (0.22 * math.sin(q * 1.2) + 0.08 * math.sin(q * 2.2 + 1))
            self.body.rotation_euler = (R(rock * 1.8 * math.sin(q * 1.2 + 1)), R(rock * (3.0 * math.sin(q * 0.95 + 0.4) + 0.8 * math.sin(q * 2.0))), 0)
        TICKS.append(tick)
        tick(1)
        if wake:
            sea.Ship.wake(self, knots, fps)

    @staticmethod
    def _line(k, N, K):
        out = []
        for i in range(0, N + 1, 2):
            u = i / N * 2 - 1
            w = 2.6 * (1 - max(0, u) ** 2.3) ** 0.8 * (1 - 0.42 * max(0, -u) ** 2.4) + 0.04
            sheer = 1.75 + 1.7 * max(0, -u) ** 2.6 + 1.25 * max(0, u) ** 2.4
            keel = -1.5 + 1.2 * max(0, -u - 0.75) * 4 * 0.3 + 2.7 * max(0, u - 0.45) ** 1.5 * 1.5
            a = math.pi * k / K
            c, s = math.cos(a), max(0.0, math.sin(a))
            z = sheer - (sheer - keel) * s ** 0.8
            rake = 3.6 * max(0, u) ** 2 * (z + 1.5) / 4.5 - 0.9 * max(0, -u) ** 3 * (z + 1.5) / 5
            out.append(V((-w * c * (0.62 + 0.38 * (1 - s) ** 0.35) * 1.02, u * 7.4 + rake, z + (0.03 if s < 0.01 else 0))))
        return out

    def _mesh(self, name, bm, mat):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if name == "dhow_hull" else None
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        o.parent = self.body
        bpy.context.scene.collection.objects.link(o)
        return o


# ------------------------------------------------------------ the harbour burns
def build_harbour(spec, frames, ctx):
    """Cabral's ships among the Arab dhows: boarding boats, broadsides, then the dhows on fire."""
    fps, B = ctx["fps"], ctx["bundle"]
    sky = spec.get("sky", "qwantani_late_afternoon_puresky")
    st = spec.get("light", 0.6)
    sc = begin(frames, ctx, sky, st, spec.get("turn", 60), ((0.55, 0.5, -0.42), 3.4, (1, 0.74, 0.48)), 0.25)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 30), cam.get("shake", 0.06))
    hz = haze_of(sky, st)
    sea.ocean(size=240, wave=0.8, wind=8, fps=fps, color=(0.010, 0.06, 0.07), foam=0.12, haze=hz, far=(140, 900))
    smoke, flash = H._smoke_mat((0.62, 0.59, 0.55), 0.38), fireball()
    dur = frames / fps
    for i, (x, y, t) in enumerate(((-24, 30, 78), (26, 46, 96))):
        s = sea.Ship("carrack", (x, y), t, 0.4, rock=0.8, fps=fps, cross=CROSS, seed=i * 2.4, wake=False)
        face = V((0, -1, 0)) if i == 0 else V((-0.35, -1, 0))
        for k, tt in enumerate(spec.get("guns", (0.05, 0.13, 0.40, 0.47, 0.78))):
            if k % 2 == i or i == 0:
                gunfire((x - 4 + 2.3 * k, y - 3.3, 3.0), face, min(0.98, tt + 0.05 * i), frames, smoke, flash, k + 9 * i, 1.5)
    burn = spec.get("burn", (0.35, 0.1, 0.5))
    for i, (x, y, t) in enumerate(spec.get("dhows", ((2, 12, 62), (-17, 58, 100), (15, 27, 118)))):
        d = Dhow((x, y), t, 0, 1.0, fps, seed=i * 1.7)
        s0 = burn[i % len(burn)] * dur if burn[i % len(burn)] > 0 else -9
        blaze((0.3, 0.5, 1.2), 3.2, fps, sc, 9, 1.0, i, s0, 1.0, d.body, wind=(1.1, -0.3, 1.7))
        blaze((0.2, -4.6, 2.6), 2.5, fps, sc, 7, 0.8, i + 20, s0 + 0.5, 0.6, d.body, wind=(1.1, -0.3, 1.7))
        blaze((0.3, 0.6, 6.4), 2.0, fps, sc, 5, 1.2, i + 40, s0 + 0.9, 0.5, d.body, smoke=False)
    wood = re3.pbr("boat_wood", "weathered_brown_planks", 0.6, bright=0.8)
    rate, v = 0.6, 2.0
    row = [A.Crowd("sailor", B, wear(*c), "row") for c in (((0.20, 0.16, 0.10), (0.18, 0.02, 0.015)), ((0.05, 0.09, 0.12), (0.2, 0.12, 0.04)))]
    for bi, (x, y, t) in enumerate(spec.get("boats", ((-5.5, 0.5, -36), (-11, 5.5, -44)))):
        boat = sea.longboat((x, y, 0), t, wood)
        d = V((-math.sin(R(t)), math.cos(R(t)), 0))

        def tick(f, boat=boat, x=x, y=y, t=t, d=d, ph=bi * 0.3):
            q = (f - 1) / fps
            boat.location = V((x, y, 0.05 + 0.08 * math.sin(q * 1.7 + ph * 9))) + d * v * q
            boat.rotation_euler = (R(2 * math.sin(q * 1.6 + ph * 7)), R(2.5 * math.sin(q * 1.2 + ph * 5)), R(t))
        TICKS.append(tick)
        for k, yy in enumerate((-2.0, -0.9, 0.2)):
            for sd in (-1, 1):
                row[(k + sd + bi) % 2].add((sd * 0.36, yy, 0.45 - 0.89), 180, rate, 0, boat, 1.0, bi * 0.3, fps)
                sea.oar(boat, (sd * 0.80, yy - 0.55, 0.72), sd, fps, rate, wood, bi * 0.3)
        for k, (yy, act, h) in enumerate(((2.1, "point" if bi == 0 else "cheer", "sword"), (1.25, "cheer", "spear"))):
            m = A.Actor("captain" if k == 0 and bi == 0 else "marine", B, wear(((0.03, 0.05, 0.035), (0.16, 0.05, 0.03))[k], (0.05, 0.05, 0.05), trouser=BLACK), (0, yy, 0.12), 0, boat, h)
            m.play([(0, act, 0.8, None, 0)], fps, k * 0.4 + bi)
    drift((0, 40, 0.5), 16, smoke, (2.5, 6), (34, 14, 3), (0.8, 0, 0.12), fps, 6, 0.05)
    return sc


def build_bombard(spec, frames, ctx):
    """Calicut under fire. The town lies on the beach toward -Y, the ships at sea toward +Y.
    view "beach": people flee past the camera; "sea": the burning shore seen past a firing ship."""
    fps, B = ctx["fps"], ctx["bundle"]
    from_sea = spec.get("view", "beach") == "sea"
    sky = spec.get("sky", "qwantani_sunset_puresky" if from_sea else "qwantani_late_afternoon_puresky")
    st = spec.get("light", 0.55)
    sun = ((-0.7, 0.35, -0.22), 2.0, (1, 0.5, 0.25)) if from_sea else ((-0.6, -0.5, -0.45), 3.4, (1, 0.76, 0.5))
    sc = begin(frames, ctx, sky, st, spec.get("turn", 0), sun, 0.3)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 28), cam.get("shake", 0.08))
    hz = haze_of(sky, st)
    sea.ocean(size=280, wave=0.7, wind=8, fps=fps, color=(0.010, 0.06, 0.065), foam=0.12, haze=hz, far=(160, 1000))
    bch = sea.beach(220, 80, 0.075, -3.0)
    bch.rotation_euler.z = R(180)
    bvh = mathutils.bvhtree.BVHTree.FromPolygons([V((-v.co.x, -v.co.y, v.co.z)) for v in bch.data.vertices], [tuple(p.vertices) for p in bch.data.polygons])
    z = lambda x, y: (bvh.ray_cast(V((x, y, 30)), V((0, 0, -1)))[0] or V((x, y, 1))).z
    smoke, flash, dust = H._smoke_mat((0.62, 0.59, 0.55), 0.4), fireball(), H.dust_mat()
    thatch = re3.pbr("thatch", "hessian_230", 1.6, (0.30, 0.20, 0.09), 0.5)
    wall = re3.pbr("mud", "clay_plaster", 0.5, (0.40, 0.26, 0.15), 0.45)
    stone = re3.pbr("town", "worn_plaster_wall", 0.3, (0.50, 0.40, 0.28), 0.5)
    clod = re3.noisy("clod", (0.09, 0.06, 0.035), (0.20, 0.14, 0.08), 6, 0.95)
    dur = frames / fps
    huts = ((-6.6, -12.5, 200), (6.4, -11.0, 158), (-13, -17, 190), (13.5, -16, 170), (-21, -13, 185), (22, -13, 176), (-31, -15, 180), (33, -15, 184), (-42, -13, 182), (44, -14, 178))
    for x, y, t in huts:
        hut((x, y, z(x, y) - 0.05), t, thatch, wall)
    rng = random.Random(4)
    for i in range(13):
        x = -60 + i * 10 + rng.uniform(-2, 2)
        if from_sea or abs(x) > 14:
            h = rng.uniform(4.6, 8)
            house((x, -34 - rng.uniform(0, 7), z(x, -34) - 0.1), (rng.uniform(6, 9), 6, h), stone, 180 + rng.uniform(-8, 8), i)
    for i in range(20):
        x, y = rng.uniform(-58, 58), rng.uniform(-29, -9)
        if abs(x) > (4.5 if from_sea else 13):
            sea.palm((x, y, z(x, y) - 0.1), rng.uniform(7.5, 11), rng.uniform(1.3, 2.8), rng.uniform(0, 360), i, 1.3, fps)
    fires = spec.get("fires", ((-6.6, -12.5, 2.3, -9), (13.5, -16, 2.4, -9), (-21, -13, 2.6, 0.2), (33, -15, 2.8, -9), (-42, -13, 2.8, -9), (6.4, -11.0, 2.2, 0.42), (-24, -36, 5, -9), (18, -37, 5, -9)))
    for i, (x, y, s, t0) in enumerate(fires):
        blaze((x, y, z(x, y) + (1.7 if s < 4 else 4.5)), s, fps, sc, 8, 1.2, i, t0 * dur if t0 > 0 else -9, 1.0, wind=(0.8, -0.3, 1.5))
    guns = spec.get("guns", (0.04, 0.16, 0.30, 0.44, 0.58, 0.72, 0.84))
    fleet = spec.get("fleet", ((-3, 42, 86), (30, 58, 97), (-38, 62, 80)))
    for i, (x, y, t) in enumerate(fleet):
        sea.Ship("carrack", (x, y), t, 0.5, rock=0.7, fps=fps, cross=CROSS, seed=i * 2.1, wake=False)
        for k, tt in enumerate(guns):
            if (k + i) % 2 == 0 or i == 0:
                gunfire((x - 5 + 2.1 * (k % 5), y - 3.2, 3.0), (0.05 * (k - 3), -1, 0.05), min(0.97, tt + 0.03 * i), frames, smoke, flash, k + i * 11, 1.6)
    for i, (x, y, t, s) in enumerate(spec.get("hits", ((2.8, -6.0, 0.10, 1.0), (-4.2, -9.0, 0.26, 1.2), (4.6, -11.0, 0.42, 1.3), (-2.2, -4.5, 0.60, 1.0), (1.0, -10.5, 0.78, 1.1)))):
        strike((x, y, z(x, y)), t, frames, fps, dust, flash, clod, i, s)
    if not from_sea:
        looks_ = [("malabar", wear((0.55, 0.50, 0.40), (0.35, 0.04, 0.02), skin=A.BROWN)), ("malabar", wear((0.36, 0.05, 0.03), (0.5, 0.42, 0.2), skin=A.BROWN)),
                  ("arab", wear((0.42, 0.36, 0.27), (0.12, 0.03, 0.02), skin=A.OLIVE)), ("malabar", wear((0.45, 0.30, 0.10), (0.3, 0.05, 0.02), skin=A.BROWN))]
        folk = [A.Crowd(k, B, w, "run") for k, w in looks_]
        for i, (x, y, t) in enumerate(((-0.9, -6.5, 176), (1.6, -8.0, 187), (-2.6, -8.5, 170), (3.4, -5.2, 190), (0.4, -3.6, 181), (-4.4, -5.0, 166), (5.6, -8.4, 196), (-1.7, -2.8, 178), (2.3, -2.4, 184), (-6.5, -7.6, 172), (7.4, -5.6, 190), (1.9, -11.0, 186), (-2.4, -12.0, 173), (3.1, -12.4, 188), (-1.6, -9.4, 175), (4.3, -9.8, 192), (-3.6, -10.8, 170))):
            folk[i % 4].add((x, y, z(x, y - 5) + 0.02), t, 1.05 + 0.05 * (i % 5), fps=fps, move=2.7 + 0.2 * (i % 4))
    else:
        d = Dhow((17, 12), 70, 0, 1.0, fps, seed=1.0)
        blaze((0.3, 0.5, 1.2), 3.0, fps, sc, 8, 1.0, 71, -9, 0.8, d.body)
        blaze((0.2, -4.6, 2.6), 2.4, fps, sc, 6, 0.8, 72, -9, 0.5, d.body)
    return sc


# ------------------------------------------------------------ the trading post
def build_factory(spec, frames, ctx):
    """The Portuguese trading post at Calicut. mode "trade": pepper is weighed and stored; "attack": a crowd storms it."""
    fps, B = ctx["fps"], ctx["bundle"]
    attack = spec.get("mode", "trade") == "attack"
    sky = "qwantani_late_afternoon_puresky" if not attack else "kloppenheim_06_puresky"
    sc = begin(frames, ctx, sky, 0.6 if not attack else 0.5, 70, ((0.55, 0.5, -0.6), 4.0, (1, 0.8, 0.55)) if not attack else ((0.6, -0.3, -0.28), 3.0, (1, 0.60, 0.34)), 0.35)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 28), 0.03 if not attack else 0.07)
    H.props.floor(re3.pbr("yard_soil", "dry_ground_01", 0.25, (0.36, 0.20, 0.11), 0.6, res="2k"), size=140)
    later = re3.pbr("laterite", "coral_stone_wall", 0.35, (0.36, 0.17, 0.09), 0.55)
    lime = re3.pbr("limewash", "clay_plaster", 0.3, (0.58, 0.48, 0.34), 0.5)
    wood = re3.pbr("teak", "dark_wooden_planks", 0.5, (0.13, 0.06, 0.03), 0.5)
    tile = re3.pbr("rooftile", "red_sandstone_tiles", 0.8, (0.30, 0.09, 0.04), 0.6)
    dark = kit.mat("opening", (0.012, 0.009, 0.007), 0.9)

    def shed(x, y, w, d, h, turn=0):
        """A long warehouse with an open front on wooden posts and a pitched tile roof."""
        q = kit.empty("shed")
        q.location, q.rotation_euler = (x, y, 0), (0, 0, R(turn))
        block("back", (0, d, h / 2), (w, 0.3, h), lime, 0.03, q)
        for sd in (-1, 1):
            block("side", (sd * w / 2, d / 2 + 0.6, h / 2), (0.3, d - 1.2, h), lime, 0.03, q)
        block("floor", (0, d / 2, 0.10), (w + 0.4, d + 0.6, 0.2), later, 0.03, q)
        n = max(3, int(w / 2.6))
        for i in range(n + 1):
            block("post", (-w / 2 + i * w / n, 0, h / 2), (0.2, 0.2, h), wood, 0.02, q)
        block("lintel", (0, 0, h), (w + 0.4, 0.26, 0.26), wood, 0.02, q)
        for sd in (-1, 1):
            o = block("roof", (0, d / 2 + sd * (d / 4 + 0.35), h + 0.95), (w + 1.4, d / 2 + 1.5, 0.12), tile, 0.02, q)
            o.rotation_euler.x = R(-sd * 24)
        for sd in (-1, 1):
            me = bpy.data.meshes.new("gable")
            me.from_pydata([(sd * w / 2, 0.1, h), (sd * w / 2, d, h), (sd * w / 2, d / 2, h + 1.35)], [], [(0, 1, 2)])
            me.materials.append(lime)
            o = bpy.data.objects.new("gable", me)
            o.parent = q
            sc.collection.objects.link(o)
        return q
    shed(0, 9, 14, 6, 3.3)
    shed(-11.5, 1.0, 10, 5, 3.0, 78)
    # the compound wall with its gate, to the right and behind the camera's view
    for (x, y), (w, d) in (((11, 3.2), (0.5, 9)), ((11, 15), (0.5, 8)), ((0, 17.5), (30, 0.5)), ((-15, 10), (0.5, 16))):
        block("wall", (x, y, 1.35), (w, d, 2.7), later, 0.04)
        block("cap", (x, y, 2.76), (w + 0.2, d + 0.2, 0.16), lime, 0.03)
    for y in (7.8, 10.9):
        block("gatepost", (11, y, 1.7), (0.8, 0.8, 3.4), later, 0.05)
    cloth = re3.pbr("sackcloth", "hessian_230", 2.5, (0.36, 0.25, 0.13), 0.4)
    pepper = re3.noisy("pepper", (0.010, 0.007, 0.005), (0.055, 0.035, 0.022), 55, 0.8, bump=1.2)
    spice2 = re3.noisy("ginger", (0.35, 0.22, 0.10), (0.5, 0.34, 0.17), 30, 0.9, bump=0.8)
    rng = random.Random(6)
    for i in range(30):                                    # full sacks stacked in the warehouse
        r, c = divmod(i, 10)
        o = kit.sph("bale", (-5.6 + c * 1.15 + (0.5 if r % 2 else 0), 12.4 + rng.uniform(-0.1, 0.1), 0.52 + r * 0.58), 1.0, cloth, scale=(0.60, 0.44, 0.36))
        o.rotation_euler = (0, 0, rng.uniform(-0.15, 0.15))
    for i, (x, y, r, s) in enumerate(((-2.6, 5.2, 0.36, 0), (-1.75, 5.6, 0.32, 1), (-3.3, 5.9, 0.34, 0), (2.9, 5.4, 0.36, 0), (3.6, 6.1, 0.32, 1), (4.3, 5.2, 0.30, 0))):
        sack_open((x, y, 0), r, (pepper, spice2)[s], cloth, i)
    for i, (x, y, t) in enumerate(((5.6, 7.2, 10), (6.5, 6.5, 40), (-5.8, 7.0, 80), (6.0, 6.9, 25))):
        sea.asset("wooden_crate_01", (x, y, 0.0 if i < 3 else 0.62), t, 1.1)
    for x, y in ((-6.6, 6.0), (-7.3, 6.7)):
        sea.asset("wooden_barrels_01", (x, y, 0), 0, 1.0)
    for i, (x, y, h) in enumerate(((13.5, 13, 10), (15, 6, 9), (-17, 16, 11), (-6, 20, 11), (5, 21, 10), (18, 18, 12), (12.8, -1, 9))):
        sea.palm((x, y, 0), h, 1.8, i * 70, i, 1, fps)
    mast = kit.cyl("flagpole", (-4.6, 4.6, 3.4), 0.06, 6.8, wood, verts=10)       # the cross of the Order of Christ
    white, red = re3.pbr("flag_white", "denim_fabric", 1.0, (0.72, 0.68, 0.60), 0.95), re3.pbr("flag_red", "denim_fabric", 1.0, (0.45, 0.02, 0.015), 0.95)
    me = bpy.data.meshes.new("flag")
    nx, ny = 30, 20
    base = [(2.4 * i / nx, 1.6 * j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    me.from_pydata([(x, 0, z) for x, z in base], [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)])
    me.materials.append(white)
    me.materials.append(red)
    for p in me.polygons:
        cx, cz = abs(p.center.x - 1.2) / 0.62, abs(p.center.z - 0.8) / 0.62
        p.use_smooth, p.material_index = True, int((cx < 0.24 + 0.14 * cz ** 3 and cz < 1) or (cz < 0.24 + 0.14 * cx ** 3 and cx < 1))
    fo = bpy.data.objects.new("flag", me)
    fo.location = (-4.54, 4.6, 5.1)
    sc.collection.objects.link(fo)

    def wave(f):
        t = (f - 1) / fps
        for v, (x, zz) in zip(me.vertices, base):
            v.co = (x * 0.97, 0.16 * x * math.sin(x * 2.6 - t * 5.5 + zz * 0.6), zz - 0.05 * x * x + 0.03 * math.sin(x * 3 - t * 5))
        me.update()
    TICKS.append(wave)
    dur = frames / fps
    sail = lambda *c: wear(*c, trouser=(0.10, 0.08, 0.06))
    if not attack:
        table = sea.asset("WoodenTable_01", (0.6, 4.6, 0), 0, 1.45)
        brass = re3.noisy("brass_s", (0.4, 0.24, 0.07), (0.62, 0.4, 0.13), 20, 0.3, 1.0, 0.1)
        paper = kit.mat("paper", (0.62, 0.54, 0.40), 0.9)
        kit.box("ledger", (0.75, 4.45, 0.83), (0.42, 0.30, 0.05), paper, 0.01)
        sea.asset("brass_pot_01", (0.05, 4.7, 0.80), 20, 1.0)
        for k in range(9):
            kit.cyl("coin", (1.15 + 0.05 * (k % 3), 4.55 + 0.05 * (k // 3), 0.815 + 0.006 * (k % 4)), 0.022, 0.006, brass, verts=16)
        clerk = A.Actor("euro_merchant", B, wear((0.05, 0.045, 0.05), (0.03, 0.03, 0.03)), (0.7, 5.6, 0), 180)
        clerk.play([(0, {**A.ACTIONS["idle"](0), "arm": {"R": 48, "L": 40}, "elbow": {"R": 58, "L": 60}, "bend": 14, "nod": 24}, 0.4, None, 180), (dur * 0.45, "talk", 0.6, None, 172)], fps)
        seller = A.Actor("malabar", B, wear((0.55, 0.50, 0.40), (0.35, 0.04, 0.02), skin=A.BROWN), (-0.75, 4.0, 0), -48)
        seller.play([(0, "talk", 0.6, None, -48), (dur * 0.5, "idle", 0.4, None, -48)], fps, 0.5)
        cap = A.Actor("captain", B, wear((0.03, 0.05, 0.035), (0.02, 0.02, 0.025), trouser=BLACK), (2.3, 3.6, 0), 30)
        cap.play([(0, "idle", 0.4, None, 30), (dur * 0.35, "point", 0.5, None, 8), (dur * 0.75, "talk", 0.6, None, 40)], fps)
        porters = [A.Crowd("malabar", B, wear(c, s, skin=A.BROWN), "walk", "sack") for c, s in (((0.50, 0.46, 0.38), (0.35, 0.04, 0.02)), ((0.30, 0.12, 0.05), (0.5, 0.42, 0.2)))]
        for i, (x, y, t) in enumerate(((-7.2, 4.6, -62), (-9.6, 3.3, -62), (9.6, 8.6, 95), (7.2, 8.4, 92), (-4.9, 5.8, -62))):
            porters[i % 2].add((x, y, 0), t, 0.85 + 0.04 * i, fps=fps)
        sailors = A.Crowd("sailor", B, sail((0.20, 0.16, 0.10), (0.18, 0.02, 0.015)), "haul")
        sailors.add((4.6, 6.4, 0), -20, 0.5, fps=fps)
        guard = A.Crowd("marine", B, wear((0.16, 0.05, 0.03), (0.05, 0.05, 0.05)), "idle", "spear")
        for x, y, t in ((6.9, 4.6, 120), (-6.3, 8.4, 200), (10.2, 7.6, 100)):
            guard.add((x, y, 0), t, 0.3, fps=fps)
        return sc
    # ---- the attack: the crowd pours in through the gate and over the yard, toward the few defenders at the shed
    smoke, dust = H._smoke_mat((0.4, 0.37, 0.34), 0.35), H.dust_mat()
    blaze((-3.5, 11.0, 4.1), 2.3, fps, sc, 9, 1.4, 1, 0.0, 1.2, wind=(1.0, -0.2, 1.5))
    blaze((3.0, 11.2, 4.1), 2.1, fps, sc, 8, 1.3, 2, dur * 0.30, 1.0, wind=(1.0, -0.2, 1.5))
    blaze((-11.6, 4.0, 3.6), 2.2, fps, sc, 8, 1.2, 3, dur * 0.12, 1.0, wind=(1.0, -0.2, 1.5))
    fire_glow((-1.0, 10.2, 3.0), sc, fps, 420, 0.8)        # firelight on the defenders
    kinds = [A.Crowd("nayar", B, wear((0.52, 0.47, 0.38), (0.40, 0.04, 0.02), skin=A.BROWN), "charge", "sabre"),
             A.Crowd("arab", B, wear((0.42, 0.36, 0.27), (0.12, 0.03, 0.02), skin=A.OLIVE), "charge", "sabre"),
             A.Crowd("malabar", B, wear((0.36, 0.05, 0.03), (0.5, 0.42, 0.2), skin=A.BROWN), "charge", "spear"),
             A.Crowd("arab", B, wear((0.05, 0.08, 0.10), (0.30, 0.12, 0.03), skin=A.OLIVE), "run", "sabre")]
    rng = random.Random(12)
    for i in range(spec.get("men", 46)):                  # they come from -Y, running toward the shed
        x, y = rng.uniform(-7.5, 7.5), rng.uniform(-24, 0.5)
        kinds[i % 4].add((x, y, 0), math.degrees(math.atan2(x * 0.7, 9 - y)) + rng.uniform(-4, 4), rng.uniform(0.95, 1.2), fps=fps, scale=rng.uniform(0.95, 1.05), stop=max(0.8, (5.6 - y) / 2.9 - 0.3))
    fight = [A.ACTIONS["charge"](q) for q in (0.0, 0.25, 0.5, 0.75)]
    steel = [wear((0.16, 0.05, 0.03), (0.05, 0.05, 0.05)), wear((0.05, 0.07, 0.10), (0.2, 0.12, 0.04))]
    guard_hi = dict(arm={"R": 128, "L": 62}, elbow={"R": 62, "L": 70}, bend=2, leg={"R": -16, "L": 20}, knee={"R": 6, "L": 24}, grip=85)
    cut = dict(arm={"R": 52, "L": 30}, elbow={"R": 14, "L": 85}, bend=16, twist=-14, leg={"R": 24, "L": -18}, knee={"R": 26, "L": 6}, grip=85)
    thrust = dict(arm={"R": 74, "L": 66}, elbow={"R": 30, "L": 44}, bend=12, leg={"R": -18, "L": 26}, knee={"R": 6, "L": 30}, grip=85)
    for i, (x, h) in enumerate(((-4.0, "spear"), (-2.2, "sword"), (-0.5, "sword"), (1.4, "spear"), (3.0, "sword"), (4.7, "spear"))):
        m = A.Actor("captain" if i == 2 else "marine", B, steel[i % 2] if i != 2 else wear((0.03, 0.05, 0.035), (0.02, 0.02, 0.025), trouser=BLACK), (x, 7.4 - 0.25 * (i % 2), 0), 180, None, h)
        beats, t = [], -0.1 * i
        while t < dur:
            beats += [(max(0, t), guard_hi, 0.5, None, 180 + 8 * (i % 3 - 1)), (max(0, t + 0.42), cut if h == "sword" else thrust, 0.5, None, 180 + 8 * (i % 3 - 1))]
            t += 0.95 + 0.07 * i
        m.play(beats, fps)
    drift((0, 0, 0.2), 16, dust, (0.9, 1.9), (10, 9, 0.8), (0.3, 0.5, 0.06), fps, 2)
    drift((0, 9, 1.5), 8, smoke, (1.4, 2.6), (9, 3, 2.5), (0.7, 0, 0.25), fps, 3)
    return sc


# ------------------------------------------------------------ Lisbon
def build_quay(spec, frames, ctx):
    """Vasco da Gama's ship is unloaded at Lisbon; merchants crowd round the pepper."""
    fps, B = ctx["fps"], ctx["bundle"]
    sky = "kloofendal_48d_partly_cloudy_puresky"
    sc = begin(frames, ctx, sky, 0.75, spec.get("turn", 120), ((0.55, 0.6, -0.6), 3.9, (1, 0.86, 0.66)), 0.2)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 28), 0.03)
    sea.ocean(size=240, wave=0.45, wind=7, fps=fps, color=(0.012, 0.045, 0.055), foam=0.08, haze=haze_of(sky, 0.75), far=(140, 900)).location.z = -1.7
    top = re3.pbr("quay_top", "cobblestone_floor_04", 0.35, (0.36, 0.29, 0.20), 0.45)
    stone = re3.pbr("quay_stone", "large_sandstone_blocks_01", 0.35, (0.42, 0.34, 0.24), 0.4)
    block("quay", (0, -20, -1.55), (120, 48, 3.1), stone, 0.05)
    me = bpy.data.meshes.new("paving")
    me.from_pydata([(-60, -44, 0.03), (60, -44, 0.03), (60, 3.6, 0.03), (-60, 3.6, 0.03)], [], [(0, 1, 2, 3)])
    me.materials.append(top)
    sc.collection.objects.link(bpy.data.objects.new("paving", me))
    ship = sea.Ship("carrack", (1.0, 9.3), 90, 0, rock=0.35, fps=fps, cross=CROSS, seed=1.0, wake=False)
    TICKS.append(lambda f: setattr(ship.root.location, "z", -1.7))
    for i, (x, y, t) in enumerate(((-34, 30, 70), (30, 44, 110))):
        s = sea.Ship("carrack", (x, y), t, 0, rock=0.4, fps=fps, cross=CROSS, seed=i * 3.0, wake=False)
        TICKS.append(lambda f, s=s: setattr(s.root.location, "z", -1.7))
    wood = re3.pbr("plank", "weathered_brown_planks", 0.6, bright=0.8)
    plank = block("gangway", (-3.0, 4.4, 0.75), (1.0, 5.0, 0.08), wood, 0.01)
    plank.rotation_euler = (R(20), 0, R(52))
    for x in (-9, -4.5, 4.5, 9):
        kit.cyl("bollard", (x, 3.3, 0.3), 0.17, 0.6, kit.mat("iron", (0.03, 0.03, 0.032), 0.5), verts=16)
    cloth = re3.pbr("sackcloth", "hessian_230", 2.5, (0.36, 0.25, 0.13), 0.4)
    pepper = re3.noisy("pepper", (0.010, 0.007, 0.005), (0.055, 0.035, 0.022), 55, 0.8, bump=1.2)
    cinn = re3.noisy("cinnamon", (0.13, 0.045, 0.015), (0.25, 0.09, 0.03), 45, 0.9, bump=0.9)
    for i, (x, y, r, s) in enumerate(((0.9, -2.2, 0.40, 0), (1.75, -1.7, 0.36, 1), (2.5, -2.4, 0.38, 0), (0.2, -1.5, 0.34, 0), (3.2, -1.5, 0.34, 1))):
        sack_open((x, y, 0.03), r, (pepper, cinn)[s], cloth, i)
    rng = random.Random(3)
    for i in range(14):
        r, c = divmod(i, 6)
        o = kit.sph("bale", (3.9 + c * 1.1 + 0.5 * (r % 2), 1.6 + rng.uniform(-0.1, 0.1), 0.36 + r * 0.58), 1.0, cloth, scale=(0.6, 0.44, 0.36))
        o.rotation_euler = (0, 0, rng.uniform(-0.2, 0.2))
    for x, y, t in ((-3.8, 0.6, 12), (-4.7, 1.2, 50)):
        sea.asset("wooden_crate_01", (x, y, 0.03), t, 1.2)
    sea.asset("wooden_barrels_01", (-5.8, 0.4, 0.03), 0, 1.0)
    dur = frames / fps
    gama = A.Actor("captain", B, wear((0.10, 0.008, 0.012), (0.02, 0.02, 0.025), trouser=BLACK), (-0.55, -2.5, 0.03), -78)
    gama.play([(0, "talk", 0.5, None, -72), (dur * 0.5, {**A.ACTIONS["idle"](0), "arm": {"R": 62, "L": 20}, "elbow": {"R": 30, "L": 60}, "roll": {"R": 60, "L": 0}, "out": {"R": 18, "L": 8}, "nod": 6}, 0.4, None, -84)], fps)
    coats = ((0.05, 0.02, 0.06), (0.015, 0.05, 0.06), (0.10, 0.05, 0.015))
    for i, (x, y, t, a, b) in enumerate(((2.0, -3.5, 24, "talk", "cheer"), (3.6, -2.9, 62, "idle", "talk"), (1.5, -0.5, 170, "talk", "point"))):
        m = A.Actor("euro_merchant", B, wear(coats[i], (0.03, 0.03, 0.03)), (x, y, 0.03), t)
        m.play([(0, a, 0.6, None, t), (dur * (0.42 + 0.12 * i), b, 0.8, None, t)], fps, i * 0.4)
    men = [A.Crowd("sailor", B, wear(*c), "walk", "sack") for c in (((0.20, 0.16, 0.10), (0.18, 0.02, 0.015)), ((0.05, 0.09, 0.12), (0.2, 0.12, 0.04)))]
    for i, (x, y, t) in enumerate(((-1.6, 1.8, 158), (-3.4, 1.4, 200), (-6.0, -1.2, 80), (7.5, -0.6, 100), (-8.5, -3.4, 95))):
        men[i % 2].add((x, y, 0.03), t, 0.85 + 0.04 * i, fps=fps, move=1.2)
    gulls(9, (3, 9, 8), fps)
    return sc


# ------------------------------------------------------------ new allies
def build_meet(spec, frames, ctx):
    """On a palm shore the ruler of Cochin greets Cabral; ships ride at anchor behind them."""
    fps, B = ctx["fps"], ctx["bundle"]
    sky = "kloofendal_43d_clear_puresky"
    sc = begin(frames, ctx, sky, 0.75, 130, ((0.6, 0.45, -0.6), 3.9, (1, 0.88, 0.68)), 0.2)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 30), 0.02)
    sea.ocean(size=240, wave=0.5, wind=7, fps=fps, color=(0.012, 0.085, 0.085), foam=0.1, haze=haze_of(sky, 0.75))
    bch = sea.beach(170, 60, 0.075, -3.0)
    bch.rotation_euler.z = R(180)
    bvh = mathutils.bvhtree.BVHTree.FromPolygons([V((-v.co.x, -v.co.y, v.co.z)) for v in bch.data.vertices], [tuple(p.vertices) for p in bch.data.polygons])
    z = lambda x, y: (bvh.ray_cast(V((x, y, 30)), V((0, 0, -1)))[0] or V((x, y, 0))).z
    for i, (x, y, t) in enumerate(((-16, 62, 70), (12, 78, 82), (38, 70, 60))):
        sea.Ship("carrack", (x, y), t, 0, rock=0.6, fps=fps, cross=CROSS, seed=i * 2.1, wake=False)
    wood = re3.pbr("boat_wood", "weathered_brown_planks", 0.6, bright=0.8)
    sea.longboat((-5.2, -3.6, z(-5.2, -3.6) + 0.12), 172, wood)
    G = lambda x, y: (x, y, z(x, y))
    silk = re3.pbr("silk", "denim_fabric", 1.5, (0.20, 0.008, 0.008), 0.95)
    gold = re3.noisy("gilt", (0.45, 0.26, 0.06), (0.7, 0.45, 0.13), 20, 0.3, 1.0, 0.1)
    base = z(0.6, -10)
    # the ruler's state umbrella
    ux, uy = 1.75, -9.7
    uz = z(ux, uy)
    kit.cyl("umbrella_pole", (ux, uy, uz + 1.35), 0.025, 2.7, gold, verts=10)
    bm, nn = bmesh.new(), 40
    rows = [[bm.verts.new((r * math.cos(6.2832 * k / nn), r * math.sin(6.2832 * k / nn), h + (0.03 * math.cos(k * math.pi) if h < 0.1 else 0))) for k in range(nn)] for r, h in ((0.02, 0.62), (0.5, 0.50), (0.95, 0.27), (1.15, 0.06), (1.16, -0.14))]
    for a, b in zip(rows, rows[1:]):
        for k in range(nn):
            bm.faces.new((a[k], a[(k + 1) % nn], b[(k + 1) % nn], b[k])).smooth = True
    me = bpy.data.meshes.new("umbrella")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(silk)
    um = bpy.data.objects.new("umbrella", me)
    um.location = (ux, uy, uz + 2.45)
    sc.collection.objects.link(um)
    kit.sph("finial", (ux, uy, uz + 3.14), 0.07, gold)
    TICKS.append(lambda f: setattr(um, "rotation_euler", (R(2 * math.sin(f / fps * 1.6)), R(2 * math.cos(f / fps * 1.3)), 0)))
    dur = frames / fps
    offer = dict(arm={"R": 52, "L": 48}, elbow={"R": 42, "L": 46}, roll=62, out=6, bend=8, nod=6, grip=20, leg={"R": 8, "L": -6}, knee=5)
    ruler = A.Actor("zamorin", B, wear((0.60, 0.55, 0.42), (0.05, 0.22, 0.09), skin=A.BROWN), G(1.25, -10.0), 84)
    ruler.play([(0, "idle", 0.4, None, 84), (dur * 0.30, offer, 0.5, None, 84), (dur * 0.72, "talk", 0.5, None, 80)], fps)
    cab = A.Actor("captain", B, wear((0.03, 0.05, 0.035), (0.02, 0.02, 0.025), trouser=BLACK), G(-1.9, -9.6), -90)
    cab.play([(0, "walk", 0.95, (-0.1, -9.9), None), (dur * 0.33, "bow", 0.5, None, -92), (dur * 0.62, offer, 0.5, None, -92)], fps)
    cloth = re3.pbr("sackcloth", "hessian_230", 2.5, (0.36, 0.25, 0.13), 0.4)
    pepper = re3.noisy("pepper", (0.010, 0.007, 0.005), (0.055, 0.035, 0.022), 55, 0.8, bump=1.2)
    for i, (x, y, r) in enumerate(((0.45, -8.6, 0.34), (1.15, -8.2, 0.30), (-0.35, -8.3, 0.30))):
        sack_open(G(x, y), r, pepper, cloth, i)
    for i, (x, y) in enumerate(((-2.6, -8.4), (-3.3, -9.6), (-3.1, -7.4))):
        m = A.Actor("marine", B, wear((0.16, 0.05, 0.03), (0.05, 0.05, 0.05)), G(x, y), -80, None, ("flag", "spear", "spear")[i])
        m.play([(0, {**A.ACTIONS["march_spear"](0), "leg": 2, "knee": 2, "twist": 0}, 0.3, None, -85 + 6 * i)], fps, i)
    guard = A.Crowd("nayar", B, wear((0.52, 0.47, 0.38), (0.05, 0.20, 0.08), skin=A.BROWN), "march_spear", "spear", 1)
    for x, y, t in ((2.7, -8.2, 100), (3.3, -9.2, 95), (3.4, -10.4, 88)):
        guard.add(G(x, y), t, 0, 0, phase=0, fps=fps)
    folk = [A.Crowd("malabar", B, wear(c, s, skin=A.BROWN), a) for c, s, a in (((0.55, 0.50, 0.40), (0.05, 0.2, 0.08), "talk"), ((0.45, 0.30, 0.10), (0.3, 0.05, 0.02), "cheer"))]
    for i, (x, y, t) in enumerate(((4.4, -7.6, 80), (4.9, -8.7, 84), (4.2, -6.4, 100), (5.6, -7.4, 90))):
        folk[i % 2].add(G(x, y), t, 0.5 + 0.1 * i, fps=fps)
    porter = A.Crowd("malabar", B, wear((0.30, 0.12, 0.05), (0.5, 0.42, 0.2), skin=A.BROWN), "walk", "sack")
    for x, y in ((3.0, -5.6), (5.4, -5.5)):
        porter.add(G(x, y), 88, 0.85, fps=fps)
    for i, (x, y, h, l, t) in enumerate(((-8.5, -10, 9.5, 2.2, 20), (-12, -8, 8, 2.6, 60), (8.0, -8.5, 10, 2.4, 160), (11.5, -9, 8, 2.8, 120), (16, -7.5, 9, 2.2, 100), (-18, -8, 9, 2, 40))):
        sea.palm((x, y, z(x, y) - 0.1), h, l, t, i, 1, fps)
    gulls(6, (4, 16, 10), fps)
    return sc


BUILDERS = {"harbour": build_harbour, "bombard": build_bombard, "factory": build_factory, "quay": build_quay, "meet": build_meet}
