"""Open water, sailing ships and shore pieces for the history films. Models are Poly Haven CC0 scans."""

from __future__ import annotations

import math
import random

import bmesh
import bpy
import mathutils
import numpy as np

from . import kit, looks, realism as re3
from .actors import TICKS

V, M = mathutils.Vector, mathutils.Matrix
R = math.radians


def ocean(size=220, wave=1.6, wind=11, fps=12, speed=1.0, color=(0.006, 0.035, 0.05), foam=0.35, seed=3, res=14, haze=(0.5, 0.56, 0.6),
          far=(120, 900), heading=0.0, chop=1.1):
    """An animated sea around the origin, z = 0 at mean level, fading into haze at the horizon."""
    me = bpy.data.meshes.new("sea")
    me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("sea", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("ocean", "OCEAN")
    m.geometry_mode = "GENERATE"
    m.repeat_x = m.repeat_y = 5
    m.spatial_size, m.resolution, m.viewport_resolution = int(size / 5), res, res
    m.size = 1.0
    m.wave_scale, m.wind_velocity, m.choppiness, m.wave_scale_min = wave, wind, chop, 0.01
    m.wave_alignment, m.wave_direction, m.random_seed = 0.35, R(heading), seed
    m.use_normals = False
    m.use_foam, m.foam_coverage, m.foam_layer_name = True, foam, "foam"
    o.location = (-size / 2 + size / 10, -size / 2 + size / 10, 0)

    def tick(f):
        m.time = 4 + (f - 1) / fps * speed
    TICKS.append(tick)
    tick(1)
    mat = bpy.data.materials.new("water")
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value, p.inputs["IOR"].default_value = 0.09, 1.33
    at = n.new("ShaderNodeAttribute")
    at.attribute_name = "foam"
    tc, no = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.6, 8
    l.new(tc.outputs["Object"], no.inputs["Vector"])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    l.new(at.outputs["Fac"], mul.inputs[0])
    l.new(no.outputs[0], mul.inputs[1])
    ramp = n.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.12, 0.5
    l.new(mul.outputs[0], ramp.inputs["Value"])
    mixc = n.new("ShaderNodeMix")
    mixc.data_type = "RGBA"
    mixc.inputs[6].default_value, mixc.inputs[7].default_value = (*color, 1), (0.75, 0.8, 0.82, 1)
    l.new(ramp.outputs[0], mixc.inputs[0])
    l.new(mixc.outputs[2], p.inputs["Base Color"])
    rr = n.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 0.09, 0.7
    l.new(ramp.outputs[0], rr.inputs["Value"])
    l.new(rr.outputs[0], p.inputs["Roughness"])
    bump, fine = n.new("ShaderNodeBump"), n.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 3.0, 6
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.35, 0.12
    l.new(tc.outputs["Object"], fine.inputs["Vector"])
    l.new(fine.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs[0], p.inputs["Normal"])
    hazy(mat, haze, *far)
    me.materials.append(mat)
    # the flat sea beyond the simulated patch
    fl = bpy.data.meshes.new("far_sea")
    s2 = size / 2 * 0.97
    vs = [(x, y, -0.35) for x, y in ((-s2, -s2), (s2, -s2), (s2, s2), (-s2, s2))] + [(x * 40, y * 40, -0.35) for x, y in ((-s2, -s2), (s2, -s2), (s2, s2), (-s2, s2))]
    fl.from_pydata(vs, [], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
    fl.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("far_sea", fl))
    return o


def hazy(mat, color, near, far, most=0.95):
    """Aerial haze: the surface fades to `color` with distance from the camera."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    cd, mr, em, mx = n.new("ShaderNodeCameraData"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeEmission"), n.new("ShaderNodeMixShader")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Max"].default_value = near, far, most
    em.inputs["Color"].default_value = (*color, 1)
    l.new(cd.outputs["View Distance"], mr.inputs["Value"])
    l.new(mr.outputs[0], mx.inputs[0])
    l.new(src, mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs["Surface"])


def asset(name, at=(0, 0, 0), turn=0, scale=1.0, parent=None, keep=None):
    """A Poly Haven model under one empty; repeats share meshes. keep(name) filters its parts."""
    root = kit.empty(name)
    root.location, root.rotation_euler, root.scale = at, (0, 0, R(turn)), (scale,) * 3
    root.parent = parent
    tpl = bpy.data.collections.get("tpl_" + name)
    if tpl is None:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=re3.model(name))
        bpy.context.view_layer.update()
        tpl = bpy.data.collections.new("tpl_" + name)
        new = [o for o in bpy.data.objects if o not in before]
        for o in [o for o in new if o.type == "MESH"]:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
            for c in list(o.users_collection):
                c.objects.unlink(o)
            tpl.objects.link(o)
        for o in [o for o in new if o.type != "MESH"]:
            bpy.data.objects.remove(o)
        bpy.context.scene.collection.children.link(tpl)
        tpl.hide_render = True
        bpy.context.view_layer.update()
    for o in tpl.objects:
        if keep and not keep(o.name):
            continue
        c = bpy.data.objects.new(o.name, o.data)
        c.matrix_world = o.matrix_world
        c.parent = root
        bpy.context.scene.collection.objects.link(c)
    return root


SHIPS = {  # model, turn so the bow points to +Y, half length of the waterline, deck height
    "carrack": ("dutch_ship_medium", 90, 10.0), "galleon": ("dutch_ship_large_01", 90, 14.0), "great": ("ship_pinnace", 0, 17.0),
}


class Ship:
    """A ship under sail. root carries heading and position; body rocks on the waves, so parent crew to body."""

    def __init__(self, kind="carrack", at=(0, 0), turn=0, knots=0.0, rock=1.0, fps=12, cross=None, scale=1.0, seed=0.0, tint=None, wake=True):
        model, yaw, half = SHIPS[kind]
        self.root = kit.empty("ship")
        self.body = kit.empty("hull")
        self.body.parent = self.root
        self.model = asset(model, (0, 0, 0), yaw, scale, self.body)
        self.half = half * scale
        self.root.rotation_euler = (0, 0, R(turn))
        d = V((-math.sin(R(turn)), math.cos(R(turn)), 0)) * knots
        base = V((*at, 0))

        def tick(f):
            t = (f - 1) / fps + seed
            self.root.location = base + d * (t - seed)
            self.body.location.z = rock * (0.35 * math.sin(t * 1.05) + 0.15 * math.sin(t * 1.9 + 1))
            self.body.rotation_euler = (R(rock * (2.6 * math.sin(t * 1.05 + 1.1) + 0.8 * math.sin(t * 2.3))),
                                        R(rock * (3.4 * math.sin(t * 0.8 + 0.4) + 1.0 * math.sin(t * 1.7))), 0)
        TICKS.append(tick)
        tick(1)
        if cross:
            self.sail_cross(cross)
        if wake:
            self.wake(knots, fps)

    def sail_cross(self, color):
        """The red cross of the Order of Christ painted on every square sail."""
        sail = next(o for o in self.model.children if "sail" in o.name)
        key = "crossed_" + sail.data.name
        me = bpy.data.meshes.get(key)
        if me is None:
            me = sail.data.copy()
            me.name = key
            # find each sail (loose part) and store coordinates from its centre, so the shader can paint a cross
            bm = bmesh.new()
            bm.from_mesh(me)
            lay = bm.verts.layers.float_vector.new("sail")
            seen = set()
            mw = sail.matrix_basis
            for v in bm.verts:
                if v in seen:
                    continue
                part, st = [], [v]
                seen.add(v)
                while st:
                    x = st.pop()
                    part.append(x)
                    for e in x.link_edges:
                        y = e.other_vert(x)
                        if y not in seen:
                            seen.add(y)
                            st.append(y)
                P = np.array([mw @ x.co for x in part])
                lo, hi = P.min(0), P.max(0)
                wide, tall = hi[1] - lo[1], hi[2] - lo[2]
                ok = len(part) > 60 and wide > 3.0 and tall > 1.8 and wide > (hi[0] - lo[0]) * 0.9
                for x, q in zip(part, P):
                    s = min(wide, tall) / 2
                    x[lay] = ((q[1] - (lo[1] + hi[1]) / 2) / s, (q[2] - (lo[2] + hi[2]) / 2) / s, 1.0) if ok else (9, 9, 0)
            bm.to_mesh(me)
            bm.free()
            for i, m in enumerate(me.materials):
                m2 = m.copy()
                me.materials[i] = m2
                n, l = m2.node_tree.nodes, m2.node_tree.links
                p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
                at = n.new("ShaderNodeAttribute")
                at.attribute_name = "sail"
                sep = n.new("ShaderNodeSeparateXYZ")
                l.new(at.outputs["Vector"], sep.inputs[0])

                def op(kind, a, b=None):
                    x = n.new("ShaderNodeMath")
                    x.operation = kind
                    for i_, q in enumerate((a, b)):
                        if q is None:
                            continue
                        if isinstance(q, (int, float)):
                            x.inputs[i_].default_value = q
                        else:
                            l.new(q, x.inputs[i_])
                    return x.outputs[0]
                ax, ay = op("ABSOLUTE", sep.outputs[0]), op("ABSOLUTE", sep.outputs[1])
                w = lambda t: op("ADD", 0.13, op("MULTIPLY", op("POWER", t, 3.0), 0.28))   # arms flare at the ends
                arm = lambda a, b: op("MULTIPLY", op("LESS_THAN", a, w(b)), op("LESS_THAN", b, 0.74))
                mask = op("MAXIMUM", arm(ax, ay), arm(ay, ax))
                bc = p.inputs["Base Color"]
                mx = n.new("ShaderNodeMix")
                mx.data_type = "RGBA"
                mx.inputs[7].default_value = (*color, 1)
                if bc.links:
                    l.new(bc.links[0].from_socket, mx.inputs[6])
                l.new(op("MULTIPLY", mask, 0.9), mx.inputs[0])
                l.new(mx.outputs[2], bc)
        sail.data = me

    def wake(self, knots, fps):
        """Foam curling off the bow and trailing astern."""
        m = foam_mat()
        vs, fs = [], []
        L = self.half
        for sd in (-1, 1):
            b = len(vs)
            for i in range(40):
                t = i / 39
                y = L * 1.02 - t * L * 3.6
                x = sd * (0.3 + L * 0.21 * min(1, t * 4) ** 0.6 + max(0, t - 0.3) * L * 0.55)
                w = 0.35 + 1.5 * t
                vs += [(x, y, 0.0), (x + sd * w, y - 0.3, 0.0)]
            fs += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(39)]
        me = bpy.data.meshes.new("wake")
        me.from_pydata(vs, [], fs)
        me.materials.append(m)
        o = bpy.data.objects.new("wake", me)
        o.parent, o.location = self.root, (0, 0, 0.0)
        o.visible_shadow = False
        bpy.context.scene.collection.objects.link(o)
        sea = bpy.data.objects.get("sea")
        if sea:
            s = o.modifiers.new("fit", "SHRINKWRAP")
            s.target, s.wrap_method, s.offset = sea, "PROJECT", 0.07
            s.use_project_z, s.use_negative_direction, s.use_positive_direction = True, True, True


def foam_mat():
    m = bpy.data.materials.get("wake_foam")
    if m:
        return m
    m = bpy.data.materials.new("wake_foam")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.8, 0.84, 0.86, 1), 0.8
    tc, no, mr = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.1, 9
    geo = n.new("ShaderNodeNewGeometry")
    l.new(geo.outputs["Position"], no.inputs["Vector"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Max"].default_value = 0.5, 0.68, 0.85
    l.new(no.outputs[0], mr.inputs["Value"])
    l.new(mr.outputs[0], p.inputs["Alpha"])
    return m


# ------------------------------------------------------------------- shore
def longboat(at=(0, 0, 0), turn=0, wood=None, length=6.4, width=1.7):
    """An open rowing boat; returns its root. Thwarts are at z = 0.42, the gunwale at 0.62."""
    root = kit.empty("longboat")
    root.location, root.rotation_euler = at, (0, 0, R(turn))
    wood = wood or re3.pbr("boat_wood", "weathered_brown_planks", 0.6, bright=0.9)
    bm = bmesh.new()
    rows = []
    for i in range(29):
        t = i / 28 * 2 - 1
        w = width / 2 * (1 - abs(t) ** 2.6) ** 0.75 + 0.015
        sheer = 0.62 + 0.30 * t * t
        keel = -0.18 + 0.55 * max(0, abs(t) - 0.75) ** 1.3 * 3
        row = []
        for k in range(15):
            a = math.pi * k / 14
            x = -w * math.cos(a) * (0.55 + 0.45 * (1 - math.sin(a)) ** 0.4) if 0 < k < 14 else -w * math.cos(a)
            z = sheer - (sheer - keel) * math.sin(a) ** 0.75
            row.append(bm.verts.new((x, t * length / 2, z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(14):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k])).smooth = True
    me = bpy.data.meshes.new("longboat")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(wood)
    o = bpy.data.objects.new("longboat_hull", me)
    o.parent = root
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.05
    bpy.context.scene.collection.objects.link(o)
    for y in (-2.0, -0.9, 0.2, 1.3):
        beam = width * 0.88 * (1 - (abs(y) * 2 / length) ** 2.6) ** 0.75      # stop short of the planking
        kit.box("thwart", (0, y, 0.40), (beam, 0.24, 0.05), wood, 0.01, root)
    return root


def oar(parent, at, side, fps, rate, wood, seed=0.0):
    """An oar over the gunwale, pulling in time with the "row" action."""
    piv = kit.empty("oar")
    piv.parent, piv.location = parent, at
    kit.cyl("loom", (0, 0, 0.55), 0.028, 3.1, wood, parent=piv, verts=8)
    kit.box("blade", (0, 0, 2.35), (0.16, 0.03, 0.75), wood, 0.01, piv)

    def tick(f):
        w = 2 * math.pi * ((f - 1) / fps * rate + seed)
        dip = 104 + 9 * math.cos(w)       # blade in the water on the pull
        piv.rotation_euler = (0, 0, 0)
        piv.rotation_euler = mathutils.Euler((0, R(side * dip), R(side * 24 * math.sin(w)))).copy()
    TICKS.append(tick)
    return piv


def palm(at, height=8.0, lean=1.2, turn=0, seed=0, sway=1.0, fps=12, n=20):
    rng = random.Random(seed)
    root = kit.empty("palm")
    root.location, root.rotation_euler = at, (0, 0, R(turn))
    bark = bpy.data.materials.get("palm_bark") or re3.pbr("palm_bark", "palm_tree_bark", 1.0, bright=0.9)
    leaf = bpy.data.materials.get("palm_leaf")
    if leaf is None:
        leaf = re3.noisy("palm_leaf", (0.03, 0.075, 0.012), (0.09, 0.15, 0.025), 1.5, 0.5, bump=0.1)
    bm = bmesh.new()
    pts = [V((lean * (t ** 2), 0, height * t)) for t in np.linspace(0, 1, 18)]
    re3.tube(bm, pts, [0.20 - 0.09 * t + (0.08 if t < 0.06 else 0) for t in np.linspace(0, 1, 18)], 0, 12, False)
    me = bpy.data.meshes.new("trunk")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bark)
    o = bpy.data.objects.new("trunk", me)
    o.parent = root
    bpy.context.scene.collection.objects.link(o)
    crown = kit.empty("crown")
    crown.parent, crown.location = root, pts[-1]
    fr = bpy.data.meshes.get("frond")
    if fr is None:
        bm = bmesh.new()
        spine = [V((0, 2.9 * t, 0.95 * math.sin(t * 2.2) - 1.75 * t * t)) for t in np.linspace(0, 1, 34)]
        re3.tube(bm, spine, [0.03 * (1 - t * 0.85) for t in np.linspace(0, 1, 34)], 0, 6, False)
        for i in range(2, 33):
            t = i / 33
            ln = 0.75 * math.sin(math.pi * min(1, 0.18 + t * 0.85)) + 0.1
            for sd in (-1, 1):
                a = spine[i]
                d = V((sd * 0.9, 0.55, -0.45 - 0.2 * t)).normalized()
                side = V((0, 0.045, 0.012))
                mid, tip = a + d * ln * 0.55, a + d * ln + V((0, 0, -0.12 * ln))
                v = [bm.verts.new(q) for q in (a - side * 0.5, a + side * 0.5, mid + side, tip, mid - side)]
                bm.faces.new(v)
        fr = bpy.data.meshes.new("frond")
        bm.to_mesh(fr)
        bm.free()
        fr.materials.append(leaf)
    leaves = []
    for k in range(n):
        o = bpy.data.objects.new("frond", fr)
        o.parent = crown
        up = rng.uniform(-35, 38)
        o.rotation_euler, o.scale = (R(up), 0, k * 2.399 + rng.uniform(-0.2, 0.2)), (rng.uniform(0.85, 1.15),) * 3
        bpy.context.scene.collection.objects.link(o)
        leaves.append((o, R(up), rng.random() * 6))
    ph = rng.random() * 6

    def tick(f):
        t = (f - 1) / fps
        crown.rotation_euler = (R(2.0 * sway * math.sin(t * 1.3 + ph)), R(2.5 * sway * math.sin(t * 0.9 + ph)), 0)
        for o, u, q in leaves:
            o.rotation_euler.x = u + R(3.5 * sway * math.sin(t * 2.1 + q))
    TICKS.append(tick)
    return root


def beach(width=160, depth=60, slope=0.07, y0=0.0, fps=12):
    """Sand rising from the waterline at y = y0 toward +Y, with swash running up and back."""
    sand = re3.pbr("sand", "coast_sand_01", 0.25, (0.42, 0.31, 0.19), 0.5, res="2k")
    nx, ny = 160, 120
    vs = []
    nz = mathutils.noise.noise
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * width, j / ny * (depth + 14) - 14
            z = y * slope if y < 12 else 12 * slope + (y - 12) * 0.03
            z += 0.10 * nz(V((x * 0.18, y * 0.22, 0))) + 0.025 * nz(V((x * 1.3, y * 1.3, 4)))
            vs.append((x, y0 + y, z))
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new("beach")
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    me.materials.append(sand)
    o = bpy.data.objects.new("beach", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def spray(at, n, fps, seconds, spread=(1.5, 1.5), up=(2.5, 6.5), start=0.0, every=None, size=0.05, out=(0, 0)):
    """Droplets thrown up where a hull meets a wave; `every` repeats the burst."""
    rng = random.Random(n + at[0])
    m = kit.mat("drop", (0.85, 0.9, 0.93), 0.25)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    me = bpy.data.meshes.new("drop")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    drops = []
    for _ in range(n):
        o = bpy.data.objects.new("drop", me)
        bpy.context.scene.collection.objects.link(o)
        s = size * rng.uniform(0.4, 1.6)
        o.scale = (s, s, s * 1.7)
        drops.append((o, V((at[0] + rng.uniform(-1, 1) * spread[0], at[1] + rng.uniform(-1, 1) * spread[1], at[2])),
                      V((out[0] + rng.gauss(0, 0.9), out[1] + rng.gauss(0, 0.9), rng.uniform(*up))), rng.uniform(0, 0.35)))

    def tick(f):
        t = (f - 1) / fps - start
        if every:
            t = t % every if t > 0 else t
        for o, p, v, dl in drops:
            q = t - dl
            o.hide_render = not 0 <= q <= seconds
            o.location = p + v * q - V((0, 0, 4.9 * q * q))
    TICKS.append(tick)
    return drops
