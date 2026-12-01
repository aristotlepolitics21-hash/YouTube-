"""Props for 'real disaster explained' Shorts: Himalayan mountains with a tunnel portal, a tunnel
interior that can cave in, rubble, an auger boring machine, a cut-away rescue pipe with diggers,
a cross-section diagram, simple hard-hat workers, ambulances, a stretcher and diyas.

Same contract as kit.py: each prop is fn(frames, **params) -> root object; times are fractions of
the shot. Units are metres (people are ~1.7 m), except `section`, a ~10-unit-wide diagram.
Registered into kit.PROPS by stage.py.
"""

from __future__ import annotations

import math
import random

import bpy
import mathutils
from mathutils import noise

from . import fx, props
from .kit import box, curve_obj, cyl, empty, key_frac, lathe, mat, sph

V = mathutils.Vector
R = math.radians

SKIN_TONES = [(0.42, 0.26, 0.16), (0.5, 0.32, 0.2), (0.36, 0.22, 0.14), (0.55, 0.36, 0.24)]
HAT_COLORS = [(0.95, 0.75, 0.05), (0.95, 0.95, 0.92), (0.95, 0.45, 0.08), (0.95, 0.75, 0.05)]
SHIRT_COLORS = [(0.95, 0.42, 0.08), (0.12, 0.25, 0.55), (0.95, 0.42, 0.08), (0.35, 0.38, 0.42), (0.85, 0.75, 0.1)]


# ------------------------------------------------------------------ materials
def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def rock_mat(name, c1=(0.22, 0.2, 0.18), c2=(0.42, 0.38, 0.33), scale=1.5, bump=0.5, rough=0.92):
    """Mottled rock / shotcrete: noise-driven colour plus bump."""
    m, nt, p = _nodes(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 10
    nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.7
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = bump
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = rough
    return m


def mud_mat(name="mud"):
    """Wet tunnel floor: brown with glossy puddles."""
    m, nt, p = _nodes(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.35
    nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    col = nt.nodes.new("ShaderNodeValToRGB")
    col.color_ramp.elements[0].color = (0.06, 0.045, 0.03, 1)
    col.color_ramp.elements[1].color = (0.16, 0.12, 0.08, 1)
    nt.links.new(nz.outputs["Fac"], col.inputs["Fac"])
    nt.links.new(col.outputs["Color"], p.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].position, rr.color_ramp.elements[1].position = 0.45, 0.55
    rr.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1)
    rr.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1)
    nt.links.new(nz.outputs["Fac"], rr.inputs["Fac"])
    nt.links.new(rr.outputs["Color"], p.inputs["Roughness"])
    return m


def terrain_mat(name="himalaya", snow_from=0.62, top=240.0):
    """Forest green low, grey rock higher, snow on top; noise breaks up the bands; far terrain hazes blue."""
    m, nt, p = _nodes(name)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, top
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.03
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], sub.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.35
    nt.links.new(sub.outputs[0], mul.inputs[0])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(mr.outputs["Result"], add.inputs[0])
    nt.links.new(mul.outputs[0], add.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.07, 0.13, 0.05, 1)
    cr.elements[1].position, cr.elements[1].color = snow_from + 0.04, (0.93, 0.95, 1.0, 1)
    e = cr.elements.new(0.3)
    e.color = (0.12, 0.17, 0.08, 1)
    e = cr.elements.new(0.42)
    e.color = (0.32, 0.29, 0.26, 1)
    e = cr.elements.new(snow_from - 0.02)
    e.color = (0.45, 0.43, 0.41, 1)
    nt.links.new(add.outputs[0], ramp.inputs["Fac"])
    # aerial haze by distance from camera
    cam = nt.nodes.new("ShaderNodeCameraData")
    hz = nt.nodes.new("ShaderNodeMapRange")
    hz.inputs["From Min"].default_value, hz.inputs["From Max"].default_value = 60.0, 700.0
    hz.inputs["To Max"].default_value = 0.75
    nt.links.new(cam.outputs["View Distance"], hz.inputs["Value"])
    mix = _mix_rgb(nt, hz.outputs["Result"], ramp.outputs["Color"], (0.62, 0.72, 0.85))
    nt.links.new(mix, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.95
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.3
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    nt.links.new(nz2.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], p.inputs["Normal"])
    return m


def _mix_rgb(nt, fac, a_socket, b_color):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(fac, mx.inputs["Factor"])
    a = [s for s in mx.inputs if s.name == "A" and s.type == "RGBA"][0]
    b = [s for s in mx.inputs if s.name == "B" and s.type == "RGBA"][0]
    nt.links.new(a_socket, a)
    b.default_value = (*b_color, 1)
    return [s for s in mx.outputs if s.type == "RGBA"][0]


def point_light(name, loc, energy=200, color=(1, 0.8, 0.55), radius=0.2, parent=None):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = energy, color, radius
    o = bpy.data.objects.new(name, li)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def _const(obj, data_path=None):
    """Constant (stepped) interpolation on every key of obj (or of one data path)."""
    ad = obj.animation_data
    if ad and ad.action:
        for fc in fx._fcurves(ad.action):
            if data_path is None or fc.data_path == data_path:
                for k in fc.keyframe_points:
                    k.interpolation = "CONSTANT"


# ------------------------------------------------------------------ shapes
def horseshoe(r, n=40, open_floor=True):
    """Tunnel profile [(x, z)], floor at z=0: an arc from -15 to 195 degrees."""
    z0 = r * math.sin(R(15))
    pts = [(r * math.cos(R(a)), z0 + r * math.sin(R(a))) for a in
           [-15 + 210 * i / (n - 1) for i in range(n)]]
    return pts


def _rock_chunk(name, loc, size, material, seed, parent=None):
    rng = random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    off = V((rng.random() * 50, rng.random() * 50, rng.random() * 50))
    for v in o.data.vertices:
        v.co *= 1 + 0.35 * noise.noise(v.co * 1.3 + off)
    o.scale = (size * rng.uniform(0.7, 1.3), size * rng.uniform(0.7, 1.3), size * rng.uniform(0.5, 1.0))
    o.rotation_euler = (rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3))
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def _limb(name, length, r, material, parent, at, rot=(0, 0, 0)):
    """A cylinder hanging down from its pivot (origin at the top end)."""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=length, vertices=12, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    for v in o.data.vertices:
        v.co.z -= length / 2
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    o.parent = parent
    o.location = at
    o.rotation_euler = tuple(R(a) for a in rot)
    return o


def _hardhat(loc, color, parent, lamp=False, scale=1.0):
    s = scale
    hm = mat("hardhat", color, 0.35)
    dome = sph("hat_dome", loc, 0.125 * s, hm, (1.0, 1.12, 0.82), parent)
    brim = cyl("hat_brim", (loc[0], loc[1] - 0.02 * s, loc[2] - 0.035 * s), 0.15 * s, 0.012 * s, hm, parent=parent)
    brim.scale = (1, 1.1, 1)
    out = [dome, brim]
    if lamp:
        lm = mat("headlamp", (1.0, 0.95, 0.8), 0.2, emit=12)
        out.append(cyl("headlamp", (loc[0], loc[1] - 0.13 * s, loc[2]), 0.03 * s, 0.03 * s, lm, rot=(R(90), 0, 0),
                       parent=parent))
    return out


# ------------------------------------------------------------------ people
def worker(frames, shirt=(0.95, 0.42, 0.08), hat=(0.95, 0.75, 0.05), skin=(0.45, 0.28, 0.17), pants=(0.12, 0.14, 0.2),
           lamp=False, cheer=None, wave=None, sway=0.0, seed=1, vest=True, lying=False):
    """A simple stylised construction worker in a hard hat, facing -Y. cheer=t raises both arms;
    wave=t raises the right arm; lying=True lays him on his back along +Y (for a stretcher)."""
    rng = random.Random(seed)
    root = empty("worker")
    body = empty("worker_body")
    body.parent = root
    pm = mat("pants", pants, 0.8)
    sm = mat("shirt", shirt, 0.6)
    km = mat("skin", skin, 0.55)
    bm = mat("boots", (0.06, 0.05, 0.04), 0.7)
    for x in (-0.1, 0.1):
        _limb("leg", 0.82, 0.075, pm, body, (x, 0, 0.88))
        box("boot", (x, -0.04, 0.05), (0.13, 0.26, 0.1), bm, 0.02, body)
    torso = sph("torso", (0, 0, 1.17), 0.2, sm, (1.15, 0.78, 1.6), body)
    if vest:
        vm = mat("vest_band", (0.85, 0.9, 0.85), 0.25, emit=0.6)
        for z in (1.07, 1.2):
            b = cyl("vest_band", (0, 0, z), 0.205, 0.035, vm, parent=body)
            b.scale = (1.14, 0.8, 1)
    neck = cyl("neck", (0, 0, 1.47), 0.055, 0.1, km, parent=body)
    head = sph("head", (0, 0, 1.6), 0.105, km, (0.92, 1.0, 1.12), body)
    _hardhat((0, 0, 1.69), hat, body, lamp=lamp)
    arms = []
    for side, x in (("L", -0.27), ("R", 0.27)):
        up = _limb(f"arm_{side}", 0.62, 0.06, sm, body, (x, 0, 1.4), (0, R(8) * (1 if x > 0 else -1), 0))
        up.rotation_euler = (0, R(8) * (-1 if x < 0 else 1), 0)
        sph("hand", (0, 0, -0.64), 0.06, km, parent=up)
        arms.append(up)
    for a in arms:
        a.rotation_mode = "XYZ"
    if cheer is not None:
        f = key_frac(frames, cheer)
        for a, sgn in zip(arms, (-1, 1)):
            props.key(a, 1, rotation_euler=(0, R(8) * sgn, 0))
            props.key(a, f, rotation_euler=(0, R(8) * sgn, 0))
            props.key(a, f + 6, rotation_euler=(0, R(160) * sgn, 0))
            for k in range(f + 10, frames, 8):  # pump
                props.key(a, k, rotation_euler=(0, R(140 if (k // 8) % 2 else 165) * sgn, 0))
    if wave is not None:
        a = arms[1]
        f = key_frac(frames, wave)
        props.key(a, 1, rotation_euler=(0, R(8), 0))
        props.key(a, f, rotation_euler=(0, R(8), 0))
        for i, k in enumerate(range(f + 5, frames, 5)):
            props.key(a, k, rotation_euler=(R(10), R(150), R(20 if i % 2 else -20)))
    if sway:
        ph = rng.uniform(0, 6.28)
        for k in range(1, frames + 1, 6):
            props.key(body, k, rotation_euler=(0, R(sway * math.sin(ph + k * 0.18)), 0))
    if lying:
        body.rotation_euler = (R(-90), 0, 0)
        body.location = (0, 0, 0.12)
    return root


def workers(frames, n=12, area=(6.0, 4.0), seed=3, lamps=True, cheer=None, wave=None, sway=1.5):
    """A loose group of hard-hat workers spread over area (x, y) centred on the origin, facing -Y."""
    rng = random.Random(seed)
    root = empty("workers")
    placed = []
    for i in range(n):
        for _ in range(30):
            x, y = rng.uniform(-area[0] / 2, area[0] / 2), rng.uniform(-area[1] / 2, area[1] / 2)
            if all((x - a) ** 2 + (y - b) ** 2 > 0.45 for a, b in placed):
                break
        placed.append((x, y))
        w = worker(frames, shirt=rng.choice(SHIRT_COLORS), hat=rng.choice(HAT_COLORS), skin=rng.choice(SKIN_TONES),
                   lamp=lamps, cheer=None if cheer is None else cheer + rng.uniform(0, 0.08),
                   wave=wave if (wave is not None and i % 3 == 0) else None, sway=sway, seed=seed * 100 + i)
        w.parent = root
        w.location = (x, y, 0)
        w.rotation_euler = (0, 0, R(rng.uniform(-25, 25)))
        s = rng.uniform(0.94, 1.06)
        w.scale = (s, s, s)
    return root


# ------------------------------------------------------------------ the mountain
def _terrain_h(x, y, seed):
    n = noise.fractal(V((x * 0.006 + seed, y * 0.006, 0.0)), 1.0, 2.0, 6)
    ridge = 1 - abs(noise.noise(V((x * 0.004, y * 0.003 + seed, 1.0))))
    rise = max(0.0, min(1.0, (y + 1.0) / 300)) ** 0.8
    face = 16 * min(1.0, max(0.0, (y + 1.0) / 7.0))
    return 420 * rise * (0.25 + 0.6 * ridge ** 2 + 0.25 * n) + face + 0.6 * noise.noise(V((x * 0.1, y * 0.1, 3.0)))


def _axis(lo, hi, dense_lo, dense_hi, coarse=6.0, fine=0.6):
    out, v = [], lo
    while v < hi:
        out.append(v)
        v += fine if dense_lo <= v < dense_hi else coarse
    return out + [hi]


def mountains(frames, seed=2, size=900.0, res=170, portal=True, trees=320, dust=None, sun=(52, 0, -22),
              road=True):
    """Himalayan valley: a forested, snow-capped mountainside with a concrete tunnel portal at the
    origin (opening facing -Y, 9 m wide), a road leading to it, pines, a sun, and optional dust
    belching from the portal (dust=[t0, t1])."""
    root = empty("mountains")
    half = size / 2
    verts, faces = [], []
    xs = _axis(-half, half, -32, 32)          # fine grid around the portal, coarse elsewhere
    ys = _axis(-260, size - 260, -16, 16)
    for y in ys:
        for x in xs:
            z = _terrain_h(x, y, seed)
            if abs(x) < 13 and -1.0 < y < 40:  # keep the ground above the tunnel bore, behind the headwall
                z = max(z, 12.5 + 3.0 * (abs(x) / 13) ** 2)
            if y < -1.0:
                z = 0.05 + 0.3 * max(0, noise.noise(V((x * 0.05, y * 0.05, 7.0)))) + max(0, (abs(x) - 30) * 0.15)
            verts.append((x, y, z))
    w = len(xs)
    for j in range(len(ys) - 1):
        for i in range(w - 1):
            if abs(xs[i]) < 12.5 and abs(xs[i + 1]) < 12.5 and -4.5 < ys[j] and ys[j + 1] < 0.5:
                continue  # hole behind the headwall, so the portal opening looks into the bore
            a = j * w + i
            faces.append((a, a + 1, a + w + 1, a + w))
    me = bpy.data.meshes.new("terrain")
    me.from_pydata(verts, [], faces)
    me.shade_smooth() if hasattr(me, "shade_smooth") else None
    t = bpy.data.objects.new("terrain", me)
    bpy.context.scene.collection.objects.link(t)
    t.data.materials.append(terrain_mat())
    t.parent = root
    # pines: one shared mesh, linked duplicates
    rng = random.Random(seed + 11)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.6, radius2=0.0, depth=7.5, location=(0, 0, 0))
    cone = bpy.context.active_object
    cone_me = cone.data
    cone_me.materials.append(mat("pine", (0.04, 0.09, 0.04), 0.9))
    bpy.data.objects.remove(cone)
    placed = 0
    while placed < trees:
        x, y = rng.uniform(-220, 220), rng.uniform(-60, 220)
        z = _terrain_h(x, y, seed)
        if y < 0 or z > 150 or (abs(x) < 18 and y < 30):
            continue
        o = bpy.data.objects.new("pine", cone_me)
        bpy.context.scene.collection.objects.link(o)
        s = rng.uniform(0.7, 1.5)
        o.location, o.scale, o.parent = (x, y, z + 3.4 * s), (s, s, s), root
        placed += 1
    if portal:
        conc = rock_mat("concrete", (0.5, 0.5, 0.48), (0.62, 0.61, 0.58), scale=0.8, bump=0.15, rough=0.8)
        wall = box("headwall", (0, -2.2, 6.5), (26, 2.4, 13), conc)
        wall.parent = root
        cut = _horseshoe_prism("portal_cut", 4.8, 6.0, (0, -4.6, -0.01))
        bo = wall.modifiers.new("cut", "BOOLEAN")
        bo.object, bo.operation = cut, "DIFFERENCE"
        cut.hide_render = cut.hide_viewport = True
        cut.parent = root
        tube = tunnel(frames, length=60, radius=4.5, lights=True, light_every=9, ducts=True, ribs=False, floor=True)
        tube.parent, tube.location = root, (0, -3.4, 0)
        # yellow-black hazard band on the arch
        bm = mat("hazard", (0.95, 0.7, 0.05), 0.4)
        arch = horseshoe(5.0, 30)
        curve_obj("portal_band", [(x, -3.45, z) for x, z in arch], 0.18, bm, root)
    if road:
        asphalt = rock_mat("asphalt", (0.05, 0.05, 0.055), (0.11, 0.11, 0.12), scale=6, bump=0.1, rough=0.85)
        rd = box("road", (0, -60, 0.08), (9.0, 114, 0.1), asphalt)
        rd.parent = root
        lm = mat("road_line", (0.95, 0.95, 0.9), 0.5)
        for k in range(14):
            box("dash", (0, -8 - k * 8, 0.14), (0.18, 3.2, 0.02), lm, parent=root)
    sl = bpy.data.lights.new("sun", "SUN")
    sl.energy, sl.color, sl.angle = 3.5, (1.0, 0.88, 0.72), R(2)
    so = bpy.data.objects.new("sun", sl)
    so.rotation_euler = tuple(R(a) for a in sun)
    bpy.context.scene.collection.objects.link(so)
    if dust:
        _dust_burst(frames, root, (0, -4, 3.5), dust, direction=V((0, -1, 0.15)), n=14, reach=26, size=5.5)
    return root


def _horseshoe_prism(name, r, depth, loc):
    pts = horseshoe(r, 32)
    pts = [(pts[0][0], 0.0)] + pts + [(pts[-1][0], 0.0)]
    n = len(pts)
    verts = [(x, 0, z) for x, z in pts] + [(x, depth, z) for x, z in pts]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(n - 1, 0, n, 2 * n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def _dust_burst(frames, parent, origin, span, direction, n=20, reach=10.0, size=2.0, seed=4, color=(0.55, 0.5, 0.45)):
    rng = random.Random(seed)
    t0, t1 = span
    dm = mat("dust", color, 1.0, alpha=0.1)
    dm.blend_method = "BLEND" if hasattr(dm, "blend_method") else None
    for i in range(n):
        d = (direction + V((rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.3), rng.uniform(-0.2, 0.4)))).normalized()
        o = sph("dust", origin, 1.0, dm, parent=parent)
        a = key_frac(frames, t0 + (t1 - t0) * rng.uniform(0, 0.4))
        b = key_frac(frames, t1)
        props.key(o, 1, location=origin, scale=(0, 0, 0))
        props.key(o, a, location=origin, scale=(0.2 * size,) * 3)
        props.key(o, b, location=V(origin) + d * reach * rng.uniform(0.5, 1.0), scale=(size * rng.uniform(0.7, 1.3),) * 3)


# ------------------------------------------------------------------ the tunnel
def tunnel(frames, length=60.0, radius=4.5, lights=True, light_every=6.0, light_color=(1.0, 0.78, 0.5),
           ducts=True, ribs=True, floor=True, rubble_y=None, collapse=None, rubble_len=10.0, seed=5,
           start=0.0, flicker=None, dust=None, shotcrete=True):
    """A horseshoe road-tunnel bore along +Y from y=start (floor at z=0): rough shotcrete walls, steel
    lattice ribs, a ventilation duct, a string of work lights, a wet muddy floor. rubble_y puts a
    rubble plug there that fills the bore; collapse=[t0, t1] drops it from the roof during the shot.
    flicker=[t0, t1] makes the lights stutter (power hit)."""
    rng = random.Random(seed)
    root = empty("tunnel")
    prof = horseshoe(radius, 44)
    z0 = radius * math.sin(R(15))
    step = 0.6
    nseg = int(length / step)
    verts, faces = [], []
    for j in range(nseg + 1):
        y = start + j * step
        for (x, z) in prof:
            c = V((0, 0, z0))
            radial = (V((x, 0, z)) - c).normalized()
            d = 0.22 * noise.noise(V((x * 0.5, y * 0.5, z * 0.5)) + V((seed, 0, 0))) \
                + 0.08 * noise.noise(V((x * 2, y * 2, z * 2)))
            p = V((x, y, z)) + radial * d
            verts.append(tuple(p))
    w = len(prof)
    for j in range(nseg):
        for i in range(w - 1):
            a = j * w + i
            faces.append((a, a + w, a + w + 1, a + 1))
    me = bpy.data.meshes.new("bore")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("bore", me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(rock_mat("shotcrete", (0.2, 0.19, 0.18), (0.38, 0.36, 0.33), scale=0.7, bump=0.6)
                            if shotcrete else rock_mat("rockwall", (0.16, 0.14, 0.13), (0.33, 0.3, 0.27)))
    o.parent = root
    if floor:
        fw = 2 * radius * math.cos(R(15)) + 0.6
        f = box("tunnel_floor", (0, start + length / 2, 0.0), (fw, length, 0.05), mud_mat())
        f.parent = root
    if ribs:
        sm = mat("rib", (0.18, 0.17, 0.16), 0.6, 0.6)
        y = start + 1.0
        while y < start + length:
            if rubble_y is None or abs(y - rubble_y) > rubble_len / 2:
                curve_obj("rib", [(x * 0.97, y, z0 + (z - z0) * 0.97) for x, z in horseshoe(radius, 24)], 0.07, sm,
                          root)
            y += 1.6
    if ducts:
        dm = mat("duct", (0.85, 0.6, 0.12), 0.7)
        d = cyl("duct", (radius * 0.55, start + length / 2, z0 + radius * 0.78), 0.55, length, dm, rot=(R(90), 0, 0),
                parent=root, verts=24)
        for k in range(int(length / 3)):  # hoops
            cyl("hoop", (radius * 0.55, start + k * 3 + 1, z0 + radius * 0.78), 0.57, 0.08,
                mat("hoopm", (0.5, 0.35, 0.08), 0.7), rot=(R(90), 0, 0), parent=root, verts=24)
    lamps = []
    if lights:
        lm = mat("worklamp", light_color, 0.3, emit=18)
        y = start + 2.0
        k = 0
        while y < start + length:
            if rubble_y is None or abs(y - rubble_y) > rubble_len / 2 + 0.5:
                x = -radius * 0.86
                zl = z0 + radius * 0.45
                lamp = cyl("lamp", (x + 0.1, y, zl), 0.08, 0.5, lm, rot=(R(90), 0, 0), parent=root, verts=12)
                pl = point_light("tunnel_light", (x + 0.6, y, zl), 260 if k % 2 == 0 else 160, light_color, 0.25, root)
                lamps.append((lamp, pl))
                k += 1
            y += light_every
        cable = curve_obj("cable", [(-radius * 0.86 + 0.02, start + i * 1.5,
                                     z0 + radius * 0.45 + 0.18 + 0.12 * math.sin(i * 1.1)) for i in range(int(length / 1.5))],
                          0.015, mat("cable", (0.02, 0.02, 0.02), 0.5), root)
    if flicker and lamps:
        a, b = (key_frac(frames, t) for t in flicker)
        for _, pl in lamps:
            e = pl.data.energy
            pl.data.energy = e
            pl.data.keyframe_insert("energy", frame=1)
            pl.data.keyframe_insert("energy", frame=a)
            for f in range(a, b, 2):
                pl.data.energy = e * rng.choice((0.0, 0.1, 0.6, 1.0))
                pl.data.keyframe_insert("energy", frame=f)
            pl.data.energy = e * 0.55
            pl.data.keyframe_insert("energy", frame=b)
            if pl.data.animation_data and pl.data.animation_data.action:
                for fc in fx._fcurves(pl.data.animation_data.action):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
    if rubble_y is not None:
        r = rubble(frames, length=rubble_len, radius=radius, collapse=collapse, seed=seed + 1)
        r.parent, r.location = root, (0, rubble_y, 0)
    if dust and rubble_y is not None:
        _dust_burst(frames, root, (0, rubble_y - rubble_len / 2, 2.5), dust, V((0, -1, 0.1)), n=18, reach=14, size=2.6)
    return root


def rubble(frames, length=10.0, radius=4.5, collapse=None, seed=6, girders=True, fill=1.0, chunks=90):
    """A rubble plug filling a tunnel bore of this radius, centred on y=0, length along Y.
    collapse=[t0, t1]: chunks fall from the roof and the heap grows during the shot."""
    rng = random.Random(seed)
    root = empty("rubble")
    rm = rock_mat("rubble", (0.2, 0.17, 0.14), (0.45, 0.4, 0.34), scale=2.5, bump=0.8)
    rm2 = rock_mat("rubble_dark", (0.12, 0.1, 0.09), (0.3, 0.26, 0.22), scale=3.5, bump=0.8)
    z0 = radius * math.sin(R(15))
    top = (z0 + radius) * fill
    # core heap
    core = sph("heap", (0, 0, 0), 1.0, rm2, parent=root)
    core.scale = (radius * 1.05, length / 2, top * 1.02)
    d = core.modifiers.new("lumps", "DISPLACE")
    tex = bpy.data.textures.new("lumps", "CLOUDS")
    tex.noise_scale = 0.6
    d.texture, d.strength = tex, 0.5
    core.modifiers.new("sub", "SUBSURF").levels = 2
    core.modifiers.move(1, 0) if len(core.modifiers) > 1 else None
    if collapse:
        a, b = (key_frac(frames, t) for t in collapse)
        props.key(core, 1, scale=(radius * 1.05, length / 2, 0.01))
        props.key(core, a, scale=(radius * 1.05, length / 2, 0.01))
        props.key(core, b, scale=(radius * 1.05, length / 2, top * 1.02))
    for i in range(chunks):
        y = rng.uniform(-length / 2, -length / 2 + length * 0.35) if i % 3 else rng.uniform(-length / 2, length / 2)
        hfrac = max(0.05, 1 - (2 * y / length) ** 2)
        z = rng.uniform(0.2, top * hfrac)
        half_w = radius * 0.95 if z < z0 else math.sqrt(max(0.1, radius ** 2 - (z - z0) ** 2)) * 0.95
        x = rng.uniform(-half_w, half_w)
        s = rng.uniform(0.25, 0.9)
        c = _rock_chunk("chunk", (x, y, z), s, rm if i % 2 else rm2, seed * 1000 + i, root)
        if collapse:
            a, b = collapse
            ta = a + (b - a) * rng.uniform(0, 0.75)
            fa = key_frac(frames, ta)
            fb = key_frac(frames, min(b + 0.05, ta + 0.18))
            roof = z0 + math.sqrt(max(0.0, radius ** 2 - x ** 2)) - 0.3
            rot0 = tuple(c.rotation_euler)
            props.key(c, 1, location=(x, y, roof), scale=(0, 0, 0))
            props.key(c, max(1, fa - 1), location=(x, y, roof), scale=(0, 0, 0))
            props.key(c, fa, location=(x, y, roof), scale=tuple(c.scale) if False else (s, s, s * 0.8))
            props.key(c, fb, location=(x, y, z), rotation_euler=(rot0[0] + 2, rot0[1] + 1, rot0[2]))
            ad = c.animation_data.action
            for fc in fx._fcurves(ad):  # fall with gravity: ease-in
                for k in fc.keyframe_points:
                    k.interpolation = "QUAD"
                    k.easing = "EASE_IN"
    if girders:
        gm = mat("girder", (0.25, 0.2, 0.16), 0.5, 0.7)
        for i in range(7):
            y = rng.uniform(-length / 2, -length / 4)
            x = rng.uniform(-radius * 0.6, radius * 0.6)
            z = rng.uniform(0.5, top * 0.8)
            pts = [(x, y, z)]
            for k in range(4):
                x += rng.uniform(-0.7, 0.7)
                y -= rng.uniform(0.2, 0.6)
                z += rng.uniform(-0.6, 0.4)
                pts.append((x, y, z))
            g = curve_obj("girder", pts, 0.06, gm, root)
            if collapse:
                kv = key_frac(frames, collapse[1] * 0.9)
                g.scale = (0, 0, 0)
                g.keyframe_insert("scale", frame=1)
                g.keyframe_insert("scale", frame=max(1, kv - 1))
                g.scale = (1, 1, 1)
                g.keyframe_insert("scale", frame=kv)
    return root


# ------------------------------------------------------------------ machines
def steel_pipe(frames, radius=0.45, length=6.0, cut=False, color=(0.42, 0.42, 0.44), rust=True):
    """A steel casing pipe from y=0 to y=length. cut=True opens the top third so you can see inside."""
    root = empty("pipe")
    m = rock_mat("pipe_steel", (0.25, 0.22, 0.2), color, scale=1.5, bump=0.1, rough=0.45) if rust else \
        mat("pipe_steel", color, 0.4, 0.8)
    n = 48
    a0, a1 = (R(160), R(380)) if cut else (0, 2 * math.pi)
    ring = [(radius * math.cos(a0 + (a1 - a0) * i / n), radius * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    if not cut:
        ring = ring[:-1]
    segs = max(2, int(length / 0.5))
    verts = [(x, length * j / segs, z) for j in range(segs + 1) for (x, z) in ring]
    w = len(ring)
    faces = []
    for j in range(segs):
        for i in range(w if not cut else w - 1):
            i2 = (i + 1) % w
            a = j * w + i
            faces.append((a, a + w, j * w + w + i2, j * w + i2))
    me = bpy.data.meshes.new("pipe")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("pipe", me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    sol = o.modifiers.new("wall", "SOLIDIFY")
    sol.thickness = 0.03
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = root
    o.location = (0, 0, radius)
    return root


def auger(frames, spin=(0.0, 1.0), stall=None, turns=40, warn=True, rubble=True):
    """An auger boring machine on rails along +Y, pushing an 800 mm steel casing into a rubble face at
    y~4. The cutting auger turns until stall (fraction), when sparks fly and a red beacon flashes."""
    root = empty("auger")
    steel = mat("rail_steel", (0.2, 0.2, 0.22), 0.4, 0.8)
    paint = mat("machine_paint", (0.95, 0.62, 0.05), 0.35)
    dark = mat("machine_dark", (0.08, 0.08, 0.09), 0.5, 0.4)
    for x in (-0.55, 0.55):
        box("rail", (x, -4.0, 0.12), (0.18, 12.0, 0.24), steel, parent=root)
    for k in range(8):
        box("sleeper", (0, -9.0 + k * 1.4, 0.03), (1.8, 0.25, 0.06), dark, parent=root)
    body = box("auger_body", (0, -5.2, 0.95), (1.5, 2.6, 1.3), paint, 0.05, root)
    box("motor", (0, -6.6, 1.15), (1.1, 0.9, 1.0), dark, 0.04, root)
    for x in (-0.6, 0.6):
        cyl("ram", (x, -3.3, 0.7), 0.09, 2.2, mat("chrome", (0.8, 0.8, 0.82), 0.15, 1.0), rot=(R(90), 0, 0), parent=root)
    box("thrust_plate", (0, -3.9, 0.85), (1.4, 0.15, 1.4), paint, 0.03, root)
    pipe = steel_pipe(frames, radius=0.42, length=8.0)
    pipe.parent, pipe.location = root, (0, -2.5, 0.43)
    # exposed auger flight between thrust plate and casing mouth, plus the cutting head at the face
    helix = _helix("flight", 0.4, 0.1, length=1.2, pitch=0.35, material=mat("flight", (0.55, 0.55, 0.58), 0.3, 0.9))
    helix.parent, helix.location = root, (0, -3.85, 0.85)
    if spin:
        f0, f1 = key_frac(frames, spin[0]), key_frac(frames, stall if stall is not None else spin[1])
        total = R(360 * turns * (f1 - f0) / max(1, frames))
        helix.rotation_euler = (0, 0, 0)
        props.key(helix, f0, rotation_euler=(0, 0, 0))
        props.key(helix, f1, rotation_euler=(0, total, 0))
        fx._linear(helix)
    if warn:
        bm = fx.emissive("beacon", (1.0, 0.1, 0.05), 0.0, clear=True)
        bmat = bm[0] if isinstance(bm, tuple) else bm
        bcn = sph("beacon", (0.55, -6.6, 1.78), 0.09, bmat, parent=root)
        if stall is not None:
            node = [n for n in bmat.node_tree.nodes if n.type == "EMISSION"][0].inputs["Strength"]
            f = key_frac(frames, stall)
            node.default_value = 0.0
            node.keyframe_insert("default_value", frame=1)
            node.keyframe_insert("default_value", frame=f)
            for i, k in enumerate(range(f, frames + 1, 3)):
                node.default_value = 40.0 if i % 2 == 0 else 0.0
                node.keyframe_insert("default_value", frame=k)
            _const_tree(bmat.node_tree)
    if stall is not None:
        _sparks(frames, root, (0, -2.7, 0.85), stall, n=40)
    if rubble:
        r = globals()["rubble"](frames, length=8.0, radius=3.2, seed=21, chunks=60)
        r.parent, r.location = root, (0, 8.0, 0)
    return root


def _const_tree(nt):
    ad = nt.animation_data
    if ad and ad.action:
        for fc in fx._fcurves(ad.action):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"


def _helix(name, r_out, r_in, length, pitch, material):
    """A screw flight (helicoid) along +Y on a shaft, from a screw modifier."""
    root = empty(name)
    me = bpy.data.meshes.new(name)
    me.from_pydata([(r_in, 0, 0), (r_out, 0, 0)], [(0, 1)], [])
    o = bpy.data.objects.new(name + "_flight", me)
    bpy.context.scene.collection.objects.link(o)
    s = o.modifiers.new("screw", "SCREW")
    s.axis = "Y"
    s.angle = 2 * math.pi
    s.screw_offset = pitch
    s.iterations = max(1, int(length / pitch))
    s.steps = s.render_steps = 32
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.03
    o.data.materials.append(material)
    o.parent = root
    cyl(name + "_shaft", (0, length / 2, 0), r_in, length + 0.3, material, rot=(R(90), 0, 0), parent=root, verts=16)
    return root


def _sparks(frames, parent, origin, at, n=40, seed=8):
    rng = random.Random(seed)
    em = mat("spark", (1.0, 0.65, 0.2), 0.3, emit=12)
    f0 = key_frac(frames, at)
    for i in range(n):
        d = V((rng.uniform(-1, 1), rng.uniform(-1.2, -0.2), rng.uniform(-0.2, 1.2))).normalized()
        o = box("spark", origin, (0.015, 0.12, 0.015), em, parent=parent)
        o.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
        fa = f0 + rng.randint(0, 8)
        fb = fa + rng.randint(5, 10)
        props.key(o, 1, scale=(0, 0, 0), location=origin)
        props.key(o, max(1, fa - 1), scale=(0, 0, 0), location=origin)
        props.key(o, fa, scale=(1, 1, 1), location=origin)
        props.key(o, fb, scale=(0.3, 0.3, 0.3), location=V(origin) + d * rng.uniform(1.0, 2.2) + V((0, 0, -0.4)))
        props.key(o, fb + 1, scale=(0, 0, 0))


def rathole(frames, dig=(0.0, 1.0), advance=0.9, trolley=True, length=7.0, seed=9):
    """Cut-away 800 mm pipe along +Y running into rubble; inside, a miner lies prone hacking at the face
    with a hammer and a second scoops debris into a trolley that is hauled back out. The face retreats
    by `advance` metres over `dig`."""
    rng = random.Random(seed)
    root = empty("rathole")
    r = 0.45
    p = steel_pipe(frames, radius=r, length=length, cut=True, color=(0.5, 0.48, 0.46))
    p.parent = root
    rm = rock_mat("rubble_face", (0.18, 0.15, 0.12), (0.4, 0.35, 0.3), scale=3, bump=0.9)
    # rubble block the pipe is buried in (lower half) and beyond the face
    block = box("buried", (0, length * 0.55, -0.6), (4.0, length * 1.3, 1.3), rm, parent=root)
    beyond = box("beyond", (0, length + 2.2, 0.8), (4.0, 4.0, 3.0), rm, parent=root)
    face = empty("face")
    face.parent = root
    for i in range(14):
        a = rng.uniform(0, 6.28)
        rr = rng.uniform(0, r * 0.85)
        _rock_chunk("face_rock", (rr * math.cos(a), rng.uniform(0, 0.25), r + rr * math.sin(a)), rng.uniform(0.08, 0.2),
                    rm, seed * 50 + i, face)
    disc = cyl("face_disc", (0, 0.15, r), r * 0.98, 0.3, rm, rot=(R(90), 0, 0), parent=face, verts=32)
    y0 = length - 0.2
    f0, f1 = key_frac(frames, dig[0]), key_frac(frames, dig[1])
    props.key(face, 1, location=(0, y0, 0))
    props.key(face, f0, location=(0, y0, 0))
    props.key(face, f1, location=(0, y0 + advance, 0))
    fx._linear(face)
    # front miner, prone, head toward the face
    def prone(y, shirt, hammer):
        m = empty("miner")
        m.parent = root
        sm = mat("m_shirt", shirt, 0.6)
        km = mat("m_skin", rng.choice(SKIN_TONES), 0.55)
        pm = mat("m_pants", (0.12, 0.12, 0.16), 0.8)
        sph("m_torso", (0, 0, 0.2), 0.2, sm, (1.1, 1.9, 0.7), m)
        for x in (-0.09, 0.09):
            cyl("m_leg", (x, -0.75, 0.13), 0.07, 0.8, pm, rot=(R(90), 0, 0), parent=m, verts=12)
        sph("m_head", (0, 0.5, 0.26), 0.1, km, parent=m)
        _hardhat((0, 0.52, 0.34), (0.95, 0.75, 0.05), m, lamp=True, scale=0.9)
        point_light("miner_lamp", (0, 0.75, 0.35), 25, (1, 0.95, 0.8), 0.05, m)
        arm = _limb("m_arm", 0.55, 0.055, sm, m, (0.18, 0.3, 0.25), (R(-80), 0, 0))
        if hammer:
            hm = mat("hammer_head", (0.2, 0.2, 0.22), 0.4, 0.8)
            cyl("hammer_handle", (0, 0, -0.55), 0.02, 0.35, mat("handle", (0.45, 0.28, 0.12), 0.6), parent=arm)
            box("hammer_head", (0, 0, -0.72), (0.12, 0.06, 0.06), hm, parent=arm)
            for i, k in enumerate(range(1, frames + 1, 4)):
                props.key(arm, k, rotation_euler=(R(-110 if i % 2 else -60), 0, 0))
        else:  # scooping
            for i, k in enumerate(range(1, frames + 1, 9)):
                props.key(arm, k, rotation_euler=(R(-95 if i % 2 else -40), R(-25), 0))
        m.location = (0, y, 0.05)
        return m
    point_light("work_lamp", (0.6, y0 - 1.6, 1.4), 90, (1.0, 0.78, 0.5), 0.3, root)
    point_light("work_lamp2", (-0.5, y0 - 4.0, 1.5), 60, (1.0, 0.78, 0.5), 0.3, root)
    point_light("face_lamp", (0.0, y0 - 0.3, 0.75), 18, (1.0, 0.9, 0.75), 0.05, root)
    m1 = prone(y0 - 0.75, (0.95, 0.42, 0.08), True)
    props.key(m1, 1, location=(0, y0 - 0.75, 0.05))
    props.key(m1, f0, location=(0, y0 - 0.75, 0.05))
    props.key(m1, f1, location=(0, y0 - 0.75 + advance, 0.05))
    m2 = prone(y0 - 2.4, (0.12, 0.25, 0.55), False)
    if trolley:
        t = empty("trolley")
        t.parent = root
        tm = mat("trolley", (0.3, 0.32, 0.35), 0.4, 0.7)
        box("tray", (0, 0, 0.16), (0.5, 0.7, 0.18), tm, 0.02, t)
        for x in (-0.2, 0.2):
            for y in (-0.25, 0.25):
                cyl("wheel", (x, y, 0.07), 0.06, 0.04, mat("tyre", (0.03, 0.03, 0.03), 0.8), rot=(0, R(90), 0),
                    parent=t, verts=12)
        for i in range(6):
            _rock_chunk("load", (rng.uniform(-0.15, 0.15), rng.uniform(-0.25, 0.25), 0.3), 0.09, rm, 400 + i, t)
        cycle = 30
        for i, k in enumerate(range(1, frames + 1, cycle)):
            props.key(t, k, location=(0, y0 - 3.4, 0.05))
            props.key(t, min(frames, k + cycle // 2), location=(0, -0.6, 0.05))
        rope = curve_obj("rope", [(0, -2.0, 0.2), (0, 0.0, 0.2)], 0.008, mat("rope", (0.8, 0.75, 0.6), 0.7), root)
    return root


def stretcher(frames, slide=None, from_y=4.0, to_y=-3.0):
    """A wheeled rescue stretcher with a worker strapped on, sliding along -Y (out of a pipe)."""
    root = empty("stretcher")
    fm = mat("stretcher_frame", (0.85, 0.1, 0.08), 0.4)
    box("board", (0, 0, 0.12), (0.5, 2.0, 0.05), fm, 0.02, root)
    for y in (-0.8, 0.8):
        for x in (-0.18, 0.18):
            cyl("wheel", (x, y, 0.06), 0.055, 0.04, mat("tyre", (0.03, 0.03, 0.03), 0.8), rot=(0, R(90), 0),
                parent=root, verts=12)
    rider = worker(frames, shirt=(0.95, 0.42, 0.08), hat=(0.95, 0.95, 0.92), lying=True, vest=False, seed=77)
    rider.parent, rider.location = root, (0, -0.85, 0.06)
    rider.scale = (0.95, 0.95, 0.95)
    blanket = box("blanket", (0, -0.35, 0.3), (0.46, 1.1, 0.1), mat("blanket", (0.15, 0.35, 0.75), 0.9), 0.04, root)
    for y in (-0.6, 0.1):
        box("strap", (0, y, 0.36), (0.5, 0.06, 0.02), mat("strap", (0.05, 0.05, 0.05), 0.6), parent=root)
    if slide:
        a, b = (key_frac(frames, t) for t in slide)
        props.key(root, 1, location=(0, from_y, 0))
        props.key(root, a, location=(0, from_y, 0))
        props.key(root, b, location=(0, to_y, 0))
    return root


def ambulances(frames, n=3, spacing=3.2, flash=True, seed=4, label="108"):
    """A line of white Indian '108' ambulances with flashing red/blue light bars, facing -Y."""
    root = empty("ambulances")
    white = mat("amb_white", (0.92, 0.92, 0.9), 0.3)
    red = mat("amb_red", (0.85, 0.1, 0.08), 0.4)
    glass = mat("amb_glass", (0.05, 0.07, 0.1), 0.05, 0.3)
    tyre = mat("tyre", (0.03, 0.03, 0.03), 0.8)
    for i in range(n):
        a = empty("ambulance")
        a.parent = root
        a.location = ((i - (n - 1) / 2) * spacing, 0, 0)
        box("box", (0, 0.6, 1.35), (2.0, 3.2, 2.0), white, 0.06, a)
        box("cab", (0, -1.55, 1.05), (1.95, 1.3, 1.4), white, 0.08, a)
        box("windscreen", (0, -2.18, 1.4), (1.7, 0.05, 0.55), glass, parent=a)
        for x in (-1.005, 1.005):
            box("stripe", (x, 0.3, 1.2), (0.02, 4.4, 0.2), red, parent=a)
            t = fx.text(label, red, (x * 1.005, 0.6, 1.55), size=0.5, depth=0.01,
                        rotation=(R(90), 0, R(90 if x > 0 else -90)))
            t.parent = a
        box("cross_h", (0, -0.98, 1.95), (0.5, 0.02, 0.14), red, parent=a)
        for y in (-1.5, 1.4):
            for x in (-0.9, 0.9):
                cyl("wheel", (x, y, 0.38), 0.38, 0.26, tyre, rot=(0, R(90), 0), parent=a, verts=24)
        for j, col in enumerate(((1.0, 0.05, 0.03), (0.05, 0.25, 1.0))):
            em = fx.emissive(f"siren{i}{j}", col, 30.0, clear=True)
            em = em[0] if isinstance(em, tuple) else em
            box("siren", ((j - 0.5) * 0.7, -1.2, 1.8), (0.55, 0.25, 0.14), em, 0.02, a)
            if flash:
                s = [nn for nn in em.node_tree.nodes if nn.type == "EMISSION"][0].inputs["Strength"]
                off = (i * 2 + j * 3) % 6
                for k in range(1, frames + 1, 3):
                    s.default_value = 35.0 if ((k + off) // 3) % 2 else 0.5
                    s.keyframe_insert("default_value", frame=k)
                _const_tree(em.node_tree)
    return root


def diyas(frames, n=9, radius=0.9, arc=180.0, seed=3):
    """Clay oil lamps in an arc with flickering flames (Diwali)."""
    rng = random.Random(seed)
    root = empty("diyas")
    clay = mat("clay", (0.55, 0.22, 0.08), 0.7)
    for i in range(n):
        a = R(-arc / 2 + arc * i / max(1, n - 1)) - math.pi / 2
        x, y = radius * math.cos(a), radius * math.sin(a) + radius
        lathe("diya", [(0.0, 0.0), (0.05, 0.0), (0.075, 0.03), (0.085, 0.05), (0.08, 0.055), (0.06, 0.03), (0.0, 0.03)],
              clay, parent=root, loc=(x, y, 0))
        fl = sph("flame", (x, y, 0.085), 0.018, mat("flame", (1.0, 0.6, 0.15), 0.3, emit=45), (1, 1, 2.4), root)
        for k in range(1, frames + 1, 3):
            sc = rng.uniform(0.8, 1.15)
            props.key(fl, k, scale=(sc, sc, 2.4 * rng.uniform(0.85, 1.2)))
    point_light("diya_glow", (0, radius, 0.4), 18, (1.0, 0.6, 0.25), 0.3, root)
    return root


# ------------------------------------------------------------------ diagram
def section(frames, pipe=None, hand=None, vdrill=None, lifeline=True, trapped=41, glow=True, collapse=None,
            debris=(-3.5, -2.6), seed=7):
    """Cross-section of the mountain (front face in the XZ plane, facing -Y, ~10 units wide).
    The tunnel runs from the portal at x=-4.6 to x=+3; debris plugs it at `debris` (x range);
    41 glowing dots wait beyond it. pipe=[t0, t1, frac]: the machine's pipe (grey) grows into the
    debris; hand=[t0, t1, frac_from, frac_to]: the hand-dug part (orange); vdrill=[t0, t1, frac]
    a vertical bore from the summit; collapse=[t0, t1]: the debris pops in."""
    rng = random.Random(seed)
    root = empty("section")
    prof = []
    for i in range(61):
        x = -5.2 + 10.4 * i / 60
        z = 0.15 + 2.9 * math.exp(-((x + 0.3) / 2.4) ** 2) + 0.7 * math.exp(-((x - 3.0) / 1.3) ** 2) \
            + 0.06 * noise.noise(V((x * 2, 0, seed)))
        prof.append((x, max(0.0, z) if abs(x) < 5.0 else 0.0))
    pts = [(-5.2, -0.9)] + prof + [(5.2, -0.9)]
    cu = bpy.data.curves.new("section", "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = 0.25
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, z) in zip(sp.points, pts):
        p.co = (x, z, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new("section", cu)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (R(90), 0, 0)
    o.location = (0, 0.25, 0)
    o.parent = root
    m, nt, p = _nodes("strata")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 0.35
    wv.inputs["Distortion"].default_value = 4
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.2, 0.14, 0.09, 1)
    ramp.color_ramp.elements[1].color = (0.36, 0.28, 0.2, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9
    o.data.materials.append(m)
    # grass cap and snow tips on the skyline
    curve_obj("grass", [(x, -0.01, z + 0.02) for x, z in prof if z > 0.12 and z < 2.3], 0.05,
              mat("grass", (0.15, 0.4, 0.1), 0.8), root)
    curve_obj("snow", [(x, -0.02, z + 0.03) for x, z in prof if z > 2.5], 0.07, mat("snow", (0.95, 0.97, 1.0), 0.6),
              root)
    tz0, tz1 = 0.05, 0.42
    xa, xb = -4.75, 3.2
    box("bore", ((xa + xb) / 2, -0.03, (tz0 + tz1) / 2), (xb - xa, 0.05, tz1 - tz0), mat("bore", (0.04, 0.04, 0.05), 0.6),
        parent=root)
    d0, d1 = debris
    deb = box("debris", ((d0 + d1) / 2, -0.06, (tz0 + tz1) / 2 + 0.02), (d1 - d0, 0.05, tz1 - tz0 + 0.04),
              rock_mat("deb", (0.35, 0.25, 0.15), (0.6, 0.45, 0.3), scale=9, bump=0.3), parent=root)
    if collapse:
        fx.pop_in(deb, key_frac(frames, collapse[0]), scale=1.0)
    if glow:
        gm = mat("trapped_zone", (1.0, 0.7, 0.25), 0.5, emit=1.6)
        box("zone", ((d1 + xb) / 2, -0.07, (tz0 + tz1) / 2), (xb - d1 - 0.1, 0.02, tz1 - tz0 - 0.06), gm, parent=root)
    if trapped:
        dm = mat("worker_dot", (1.0, 0.95, 0.85), 0.3, emit=6)
        for i in range(trapped):
            x = d1 + 0.25 + (xb - d1 - 0.5) * (i / max(1, trapped - 1)) ** 1.6 * 0.35 + rng.uniform(-0.05, 0.05)
            sph("dot", (x, -0.1, tz0 + 0.08 + rng.uniform(0, 0.22)), 0.028, dm, parent=root)
    if lifeline:
        curve_obj("lifeline", [(d0 - 0.4, -0.11, tz0 + 0.06), (d1 + 0.3, -0.11, tz0 + 0.06)], 0.012,
                  mat("lifeline", (0.3, 0.85, 1.0), 0.3, emit=3), root)

    def grow_bar(name, x0, x1_full, z, color, t0, t1, frac_from, frac_to, r=0.05):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=1.0, vertices=16, location=(0, 0, 0), rotation=(0, R(90), 0))
        b = bpy.context.active_object
        b.name = name
        for v in b.data.vertices:
            v.co.x += 0.5
        b.data.materials.append(mat(name, color, 0.35, 0.5, emit=0.6))
        b.parent = root
        L = x1_full - x0
        b.location = (x0 + L * frac_from, -0.13, z)
        props.key(b, 1, scale=(max(0.001, 0.0), 1, 1))
        props.key(b, key_frac(frames, t0), scale=(0.001, 1, 1))
        props.key(b, key_frac(frames, t1), scale=(max(0.001, L * (frac_to - frac_from)), 1, 1))
        return b
    if pipe:
        grow_bar("pipe_machine", d0 - 0.5, d1 + 0.05, (tz0 + tz1) / 2 + 0.05, (0.75, 0.75, 0.8), pipe[0], pipe[1], 0.0,
                 pipe[2])
    if hand:
        grow_bar("pipe_hand", d0 - 0.5, d1 + 0.05, (tz0 + tz1) / 2 + 0.05, (1.0, 0.45, 0.05), hand[0], hand[1], hand[2],
                 hand[3])
    if vdrill:
        top = max(z for x, z in prof if abs(x - (d1 + 0.6)) < 0.1)
        xx = d1 + 0.6
        bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=1.0, vertices=16, location=(0, 0, 0))
        b = bpy.context.active_object
        for v in b.data.vertices:
            v.co.z -= 0.5
        b.data.materials.append(mat("vdrill", (1.0, 0.85, 0.2), 0.35, emit=0.8))
        b.parent, b.location = root, (xx, -0.13, top)
        L = top - tz1
        props.key(b, 1, scale=(1, 1, 0.001))
        props.key(b, key_frac(frames, vdrill[0]), scale=(1, 1, 0.001))
        props.key(b, key_frac(frames, vdrill[1]), scale=(1, 1, max(0.001, L * vdrill[2])))
        rig = box("vrig", (xx, -0.1, top + 0.25), (0.18, 0.12, 0.5), mat("vrig", (0.9, 0.55, 0.05), 0.4), parent=root)
    # portal marker
    box("portal", (xa - 0.05, -0.05, 0.3), (0.12, 0.08, 0.6), mat("portal_m", (0.7, 0.7, 0.68), 0.6), parent=root)
    return root


def supply_pipe(frames, length=6.0, radius=0.16, items=16, flow=(0.0, 1.0), seed=12):
    """A cut-away 4-inch lifeline pipe along +Y with food sliding through it: almonds, puffed rice,
    cashews and small water bottles."""
    rng = random.Random(seed)
    root = empty("supply_pipe")
    p = steel_pipe(frames, radius=radius, length=length, cut=True, color=(0.55, 0.55, 0.57), rust=False)
    p.parent = root
    kinds = [("almond", (0.45, 0.25, 0.12), (0.035, 0.06, 0.025)), ("rice", (0.95, 0.92, 0.85), (0.02, 0.025, 0.018)),
             ("cashew", (0.9, 0.78, 0.55), (0.03, 0.05, 0.025)), ("bottle", (0.6, 0.85, 1.0), (0.035, 0.11, 0.035))]
    for i in range(items):
        name, col, sc = kinds[i % len(kinds)] if i % 5 else kinds[3]
        m = mat(name, col, 0.15 if name == "bottle" else 0.6, alpha=0.6 if name == "bottle" else 1.0)
        o = sph(name, (0, 0, 0), 1.0, m, sc, root)
        x = rng.uniform(-radius * 0.35, radius * 0.35)
        z = radius - radius * 0.75 + sc[2]
        y_start = 0.3 + (length * 0.5) * i / items
        a, b = (key_frac(frames, t) for t in flow)
        props.key(o, 1, location=(x, y_start, z))
        props.key(o, a, location=(x, y_start, z))
        props.key(o, b, location=(x, y_start + length * 0.42, z))
        fx._linear(o)
    return root


PROPS = {name: fn for name, fn in globals().items()
         if callable(fn) and not name.startswith("_") and getattr(fn, "__module__", None) == __name__
         and name not in ("rock_mat", "mud_mat", "terrain_mat", "point_light", "horseshoe")}
