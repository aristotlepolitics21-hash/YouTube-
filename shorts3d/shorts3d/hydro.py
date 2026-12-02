"""Props for hydropower 'how it was built' Shorts: a Himalayan river gorge with a concrete gravity
dam and reservoir, a cut-away tunnel boring machine (with water inrush, mud and a fault zone),
a drill-and-blast tunnel face, an underground powerhouse with spinning generator units, a
foundation stone, rising coin stacks and a cut-away diagram of dam -> head race tunnel -> powerhouse.

Same contract as kit.py / disaster.py: fn(frames, **params) -> root; times are fractions of the shot;
units are metres, except `hydro_section`, a ~7-unit-wide diagram in the XZ plane facing -Y.
Registered into kit.PROPS by stage.py.
"""

from __future__ import annotations

import math
import random

import bpy
import mathutils
from mathutils import noise

from . import fx, props
from .disaster import _const, _dust_burst, _nodes, _rock_chunk, mud_mat, point_light, rock_mat, terrain_mat, workers
from .kit import box, curve_obj, cyl, empty, key_frac, mat, sph

V = mathutils.Vector
R = math.radians


# ------------------------------------------------------------------ helpers
def water_mat(name="water", deep=(0.02, 0.12, 0.14), foam=(0.55, 0.7, 0.72), flow=(0.0, -6.0), frames=None,
              scale=0.25, rough=0.06):
    """Glossy river water with a drifting noise pattern (flow = texture travel in X/Y over the shot)."""
    m, nt, p = _nodes(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (1.0, 0.35, 1.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.55, 0.8
    ramp.color_ramp.elements[0].color = (*deep, 1)
    ramp.color_ramp.elements[1].color = (*foam, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.25
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], p.inputs["Normal"])
    if frames:
        for f, k in ((1, 0.0), (frames, 1.0)):
            mp.inputs["Location"].default_value = (flow[0] * k, flow[1] * k, 0)
            mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        fx._linear_data(m.node_tree)
    return m


def _plane(name, loc, size, material, parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], 1)
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def _prism_x(name, pts_yz, x0, x1, material, parent=None):
    """Extrude a convex-ish polygon given in the YZ plane along X from x0 to x1."""
    n = len(pts_yz)
    verts = [(x0, y, z) for y, z in pts_yz] + [(x1, y, z) for y, z in pts_yz]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def _energy_keys(light_obj, frames, pairs):
    """pairs = [(t, energy), ...] with constant interpolation (lights snapping on/off)."""
    for t, e in pairs:
        light_obj.data.energy = e
        light_obj.data.keyframe_insert("energy", frame=max(1, key_frac(frames, t)))
    _const(light_obj.data)


def _emit_keys(material, frames, pairs):
    p = material.node_tree.nodes["Principled BSDF"]
    s = p.inputs["Emission Strength"]
    for t, e in pairs:
        s.default_value = e
        s.keyframe_insert("default_value", frame=max(1, key_frac(frames, t)))
    _const(material.node_tree)


def concrete_mat(name="dam_concrete"):
    return rock_mat(name, (0.55, 0.55, 0.52), (0.7, 0.69, 0.66), scale=0.15, bump=0.08, rough=0.85)


# ------------------------------------------------------------------ the gorge and dam
def _gorge_h(x, y, seed):
    xc = 22 * math.sin(y / 150.0)
    v = abs(x - xc)
    ridge = 1 - abs(noise.noise(V((x * 0.005, y * 0.004 + seed, 1.0))))
    n = noise.fractal(V((x * 0.008 + seed, y * 0.008, 0.0)), 1.0, 2.0, 5)
    if v < 8:
        return -1.5 + 0.02 * v * v
    d = v - 8
    wall = 230 * (1 - math.exp(-d / 85)) + 0.0009 * d * d
    return wall * (0.75 + 0.35 * ridge ** 2 + 0.15 * n) + 1.2 * noise.noise(V((x * 0.08, y * 0.08, 3.0)))


def _dam_halfwidth(h, seed):
    """How far across the gorge (at y=0) the walls stay below height h."""
    out = []
    for s in (-1, 1):
        x = 0.0
        while abs(x) < 300 and _gorge_h(x, 0.0, seed) < h:
            x += s * 1.0
        out.append(x)
    return out


def gorge(frames, seed=4, dam=True, dam_height=60.0, reservoir=True, spill=None, trees=380, night=False,
          lights_off=None, lights_on=None, camp=True, sun=(48, 0, -25), muddy=False, dry=None, rain=False):
    """A deep Himalayan river gorge running along Y (river flows toward -Y), with a concrete gravity
    dam across it at y=0, a still green reservoir behind (y>0) and a fast river below. spill=[t0, t1]
    opens white water down the spillway; night=True gives moonlight and work lights on the dam and a
    small camp, which snap off at lights_off=t (and on at lights_on=t). muddy=True turns the river and
    spill silt-brown (a reservoir being flushed); dry=[t0, t1] drains the river below the dam down to
    a bouldery bed; rain=True adds rain over the dam."""
    rng = random.Random(seed)
    root = empty("gorge")
    xs = [x for x in range(-420, 421, 6)]
    ys = [y for y in range(-320, 601, 6)]
    verts, faces = [], []
    for y in ys:
        for x in xs:
            verts.append((x, y, _gorge_h(x, y, seed)))
    w = len(xs)
    for j in range(len(ys) - 1):
        for i in range(w - 1):
            a = j * w + i
            faces.append((a, a + 1, a + w + 1, a + w))
    me = bpy.data.meshes.new("gorge")
    me.from_pydata(verts, [], faces)
    t = bpy.data.objects.new("gorge", me)
    bpy.context.scene.collection.objects.link(t)
    for poly in me.polygons:
        poly.use_smooth = True
    t.data.materials.append(terrain_mat("gorge_terrain", snow_from=0.7, top=330.0))
    t.parent = root
    # pines on the lower slopes
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=2.0, radius2=0.0, depth=9.0, location=(0, 0, 0))
    cone = bpy.context.active_object
    cone_me = cone.data
    cone_me.materials.append(mat("pine", (0.04, 0.09, 0.04), 0.9))
    bpy.data.objects.remove(cone)
    placed, tries = 0, 0
    while placed < trees and tries < trees * 20:
        tries += 1
        x, y = rng.uniform(-260, 260), rng.uniform(-300, 400)
        z = _gorge_h(x, y, seed)
        if z < 6 or z > 170 or abs(y) < 25:
            continue
        o = bpy.data.objects.new("pine", cone_me)
        bpy.context.scene.collection.objects.link(o)
        s = rng.uniform(0.7, 1.4)
        o.location, o.scale, o.parent = (x, y, z + 4 * s), (s, s, s), root
        placed += 1
    # river below the dam, reservoir above
    if muddy:
        river = water_mat("river", (0.22, 0.14, 0.07), (0.6, 0.47, 0.32), flow=(0, 45), frames=frames, scale=0.12)
    else:
        river = water_mat("river", (0.03, 0.14, 0.13), (0.7, 0.8, 0.78), flow=(0, 30), frames=frames, scale=0.12)
    rp = _plane("river", (0, -170, 0.6), (120, 300, 1), river, root)
    if dry:
        bed_m = rock_mat("dry_bed", (0.3, 0.27, 0.22), (0.55, 0.5, 0.42), scale=0.3, bump=0.3)
        for k in range(140):
            y = rng.uniform(-310, -30)
            x = 22 * math.sin(y / 150.0) + rng.uniform(-7, 7)
            _rock_chunk("boulder", (x, y, -1.2), rng.uniform(0.5, 1.6), bed_m, 300 + k, root)
        a, b = key_frac(frames, dry[0]), key_frac(frames, dry[1])
        props.key(rp, 1, location=(0, -170, 0.6), scale=(120, 300, 1))
        props.key(rp, a, location=(0, -170, 0.6), scale=(120, 300, 1))
        props.key(rp, b, location=(0, -170, -1.25), scale=(120, 300, 1))
    top = dam_height
    if reservoir:
        lake = water_mat("reservoir", (0.03, 0.17, 0.16), (0.12, 0.3, 0.28), flow=(0, 2), frames=frames, scale=0.05,
                         rough=0.03)
        _plane("reservoir", (0, 300, top - 6), (500, 600, 1), lake, root)
    if dam:
        xl, xr = _dam_halfwidth(top + 4, seed)
        xl, xr = xl - 25, xr + 25
        conc = concrete_mat()
        # gravity section: vertical upstream face at y=+6, sloping downstream face to y=-36
        _prism_x("dam", [(8, -6), (8, top), (0, top + 1.5), (-6, top + 1.5), (-40, -6)], xl, xr, conc, root)
        # crest road, parapet, spillway piers and gates in the middle of the river
        box("parapet_u", ((xl + xr) / 2, 7.6, top + 2.3), (xr - xl, 0.5, 1.6), conc, parent=root)
        box("parapet_d", ((xl + xr) / 2, -5.6, top + 2.1), (xr - xl, 0.5, 1.2), conc, parent=root)
        gate_m = mat("gate", (0.12, 0.3, 0.55), 0.4, 0.6)
        for k in range(5):
            gx = -26 + k * 13
            box("pier", (gx, 0, top + 7), (3.0, 16, 12), conc, parent=root)
            if k < 4:
                box("gate", (gx + 6.5, 6.5, top + 4.5), (9.5, 0.8, 7), gate_m, parent=root)
        box("hoist_bridge", (0, 1, top + 13.5), (60, 6, 1.2), conc, parent=root)
        for k in range(4):
            box("hoist", (-19.5 + k * 13, 1, top + 15.2), (4, 3.5, 2.4), mat("hoist", (0.85, 0.6, 0.1), 0.5), parent=root)
        if spill:
            if muddy:
                foam = water_mat("spill", (0.35, 0.24, 0.13), (0.7, 0.58, 0.42), flow=(0, -60), frames=frames,
                                 scale=0.3, rough=0.3)
            else:
                foam = water_mat("spill", (0.6, 0.72, 0.75), (0.95, 0.98, 1.0), flow=(0, -60), frames=frames,
                                 scale=0.3, rough=0.3)
            for k in range(4):
                gx = -19.5 + k * 13
                sheet = _prism_x("spill", [(0.2, top - 1), (-3, top - 1.2), (-39, -5.0), (-39.5, -3.6), (0.5, top + 0.2)],
                                 gx - 4.5, gx + 4.5, foam, root)
                fx.pop_in(sheet, key_frac(frames, spill[0]), over=8)
            _dust_burst(frames, root, (0, -40, 2), spill, direction=V((0, -1, 0.4)), n=16, reach=30, size=9,
                        color=(0.6, 0.48, 0.34) if muddy else (0.95, 0.97, 1.0))
        # intake structure on the left bank, upstream
        box("intake", (xl + 30, 24, top - 2), (14, 10, 16), conc, parent=root)
    if camp:
        roof = mat("camp_roof", (0.55, 0.2, 0.12), 0.7)
        for k in range(6):
            x, y = -55 - k * 9, -70 - (k % 2) * 12
            z = max(_gorge_h(x, y, seed), _gorge_h(x + 4, y, seed)) + 2
            box("hut", (x, y, z), (7, 5, 4), mat("hut", (0.75, 0.72, 0.65), 0.8), parent=root)
            box("hut_roof", (x, y, z + 2.3), (7.6, 5.6, 0.5), roof, parent=root)
    if rain:
        fx.rain(frames, 12, centre=(0, -60, 0), count=3000, speed=60, spread=(160, 160)).parent = root
    sl = bpy.data.lights.new("sun", "SUN")
    sl.energy, sl.color, sl.angle = (1.2, (0.55, 0.65, 1.0), R(1)) if night else (3.5, (1.0, 0.88, 0.72), R(2))
    if rain and not night:
        sl.energy, sl.color = 2.2, (0.7, 0.75, 0.85)
    so = bpy.data.objects.new("sun", sl)
    so.rotation_euler = tuple(R(a) for a in sun)
    bpy.context.scene.collection.objects.link(so)
    if night:
        lamp_m = mat("site_lamp", (1.0, 0.8, 0.5), 0.3, emit=25)
        spots = [(x, -2, top + 6) for x in (-45, -15, 15, 45)]
        if camp:
            spots += [(-55 - k * 9, -76 - (k % 2) * 12, _gorge_h(-55 - k * 9, -76, seed) + 6) for k in range(0, 6, 2)]
        for i, loc in enumerate(spots):
            sph("lamp", loc, 0.9, lamp_m, parent=root)
            li = point_light("site_light", loc, energy=150000, color=(1.0, 0.78, 0.5), radius=1.0, parent=root)
            pairs = [(0, 150000)]
            if lights_off is not None:
                pairs.append((lights_off + 0.04 * i, 0))
            if lights_on is not None:
                pairs = [(0, 0), (lights_on + 0.04 * i, 150000)]
            _energy_keys(li, frames, pairs)
        pairs = [(0, 25)]
        if lights_off is not None:
            pairs.append((lights_off + 0.04 * (len(spots) - 1), 0))
        if lights_on is not None:
            pairs = [(0, 0), (lights_on, 25)]
        _emit_keys(lamp_m, frames, pairs)
    return root


# ------------------------------------------------------------------ tunnel boring machine
def _cut_bore(name, radius, y0, y1, keep=(-125, 125), thick=2.5, material=None, parent=None, seed=1):
    """A circular bore along +Y (axis at z=radius) cut open on the -X side so a camera there sees in."""
    n_a, n_y = 64, max(8, int((y1 - y0) / 0.8))
    a0, a1 = keep
    verts, faces = [], []
    off = V((seed * 7.1, seed * 3.3, 0))
    for j in range(n_y + 1):
        y = y0 + (y1 - y0) * j / n_y
        for i in range(n_a + 1):
            a = R(a0 + (a1 - a0) * i / n_a)
            r = radius * (1 + 0.025 * noise.noise(V((math.cos(a) * 2, y * 0.4, math.sin(a) * 2)) + off))
            verts.append((r * math.cos(a), y, radius + r * math.sin(a)))
    w = n_a + 1
    for j in range(n_y):
        for i in range(n_a):
            a = j * w + i
            faces.append((a, a + w, a + w + 1, a + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for poly in me.polygons:
        poly.use_smooth = True
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness, sol.offset = thick, 1.0
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def tbm(frames, spin=(0.0, 1.0), turns=1.5, radius=4.15, fault=False, flood=None, mud=None, rocks=None,
        stuck=None, length=34.0, crew=True, face=True, seed=3):
    """An open hard-rock tunnel boring machine (8.3 m) in a cut-away bore along +Y, cutterhead at y=0
    against the rock face, gantries and a conveyor trailing back toward -Y, floor at z=0.
    fault=True: a band of shattered dark rock across the face and roof. flood=[t0, t1]: high-pressure
    water jets burst from the roof and face and the bore fills with water to ~1.4 m. mud=[t0, t1]:
    a slurry of mud and pebbles pours in and buries the front of the machine. rocks=[t0, t1]: chunks
    drop from the roof. stuck=t: the cutterhead stops turning and a red beacon flashes."""
    rng = random.Random(seed)
    root = empty("tbm")
    R0 = 4.5
    rock = rock_mat("tbm_rock", (0.2, 0.18, 0.16), (0.4, 0.36, 0.31), scale=0.9, bump=0.6)
    _cut_bore("bore", R0, -length, 0.6, material=rock, parent=root, seed=seed)
    # rock face ahead of the cutterhead
    if face:
        cyl("face", (0, 1.6, R0), R0 + 2.5, 2.0, rock, rot=(R(90), 0, 0), parent=root)
    floor = box("invert", (0.0, -length / 2, 0.25), (6.5, length, 0.5), mud_mat("tbm_mud"), parent=root)
    if fault:
        crushed = rock_mat("fault_rock", (0.09, 0.08, 0.08), (0.25, 0.2, 0.17), scale=4, bump=1.0)
        for k in range(55):
            a = R(rng.uniform(-60, 240))
            y = rng.uniform(-3.5, 0.7)
            r = R0 + rng.uniform(-0.15, 0.25)
            _rock_chunk("fault_chunk", (r * math.cos(a) * 0.98, y, R0 + r * math.sin(a) * 0.98),
                        rng.uniform(0.25, 0.6), crushed, seed + k, parent=root)
        band = rock_mat("fault_band", (0.06, 0.05, 0.05), (0.2, 0.15, 0.12), scale=6, bump=1.2)
        box("fault_band", (0.6, 0.55, R0 + 1.2), (7.0, 0.3, 5.5), band, parent=root).rotation_euler = (0, R(35), 0)
    # cutterhead: dished steel disc with disc cutters and muck buckets, turning about Y
    head = empty("cutterhead")
    head.parent, head.location = root, (0, 0, R0)
    steel = mat("tbm_steel", (0.35, 0.35, 0.37), 0.35, 0.9)
    orange = mat("tbm_orange", (0.9, 0.42, 0.06), 0.4, 0.2)
    dark = mat("tbm_dark", (0.08, 0.08, 0.09), 0.5, 0.5)
    cyl("head_disc", (0, -0.5, 0), radius, 0.9, steel, rot=(R(90), 0, 0), parent=head, verts=64)
    cyl("head_rim", (0, -0.5, 0), radius + 0.05, 0.75, orange, rot=(R(90), 0, 0), parent=head, verts=64)
    cutter_m = mat("cutter", (0.75, 0.75, 0.78), 0.25, 1.0)
    for k in range(54):
        rr = 0.3 + (radius - 0.5) * math.sqrt(k / 53)
        a = k * 2.39996
        c = cyl("cutter", (rr * math.cos(a), 0.0, rr * math.sin(a)), 0.22, 0.09, cutter_m, rot=(0, 0, R(90)), parent=head,
                verts=20)
        c.rotation_euler = (0, a, R(90))
    for k in range(8):
        a = k * math.pi / 4
        sp = box("spoke", (0, 0.02, 0), (radius * 2 - 0.4, 0.25, 0.32), dark, parent=head)
        sp.rotation_euler = (0, a, 0)
        bk = box("bucket", ((radius - 0.35) * math.cos(a), 0.0, (radius - 0.35) * math.sin(a)), (0.5, 0.35, 0.9), dark,
                 parent=head)
        bk.rotation_euler = (0, a, 0)
    cyl("hub", (0, 0.1, 0), 0.6, 0.4, orange, rot=(R(90), 0, 0), parent=head)
    t_spin_end = stuck if stuck is not None else spin[1]
    a, b = key_frac(frames, spin[0]), key_frac(frames, t_spin_end)
    deg = 360 * turns * (t_spin_end - spin[0]) / max(0.05, spin[1] - spin[0])
    props.key(head, 1, rotation_euler=(0, 0, 0))
    props.key(head, a, rotation_euler=(0, 0, 0))
    props.key(head, b, rotation_euler=(0, R(deg), 0))
    props.key(head, frames, rotation_euler=(0, R(deg), 0))
    fx._linear(head)
    # shield, main beam, grippers
    cyl("shield", (0, -2.6, R0), radius - 0.1, 3.4, orange, rot=(R(90), 0, 0), parent=root, verts=64)
    cyl("shield_band", (0, -1.0, R0), radius - 0.05, 0.25, dark, rot=(R(90), 0, 0), parent=root, verts=64)
    box("main_beam", (0, -9, R0 - 0.4), (1.6, 10, 1.6), orange, parent=root)
    box("gripper", (R0 - 0.7, -8.5, R0), (1.0, 3.2, 2.6), dark, parent=root)  # the -X one would block the cutaway view
    box("gripper_ram", (R0 - 2.0, -8.5, R0), (1.8, 0.6, 0.6), steel, parent=root)
    cyl("motor_ring", (0, -5.0, R0), 2.0, 1.6, mat("motor", (0.15, 0.3, 0.55), 0.4, 0.4), rot=(R(90), 0, 0), parent=root)
    # trailing gantries with a conveyor of muck
    yel = mat("gantry", (0.95, 0.75, 0.08), 0.45)
    for k in range(5):
        y = -15 - k * 4.2
        for s in (-1, 1):
            box("gantry_leg", (s * 2.6, y, 2.2), (0.25, 0.25, 3.8), yel, parent=root)
        box("gantry_deck", (0, y, 4.1), (5.6, 3.8, 0.2), yel, parent=root)
        box("gantry_rail", (-2.6, y, 4.9), (0.08, 3.8, 0.08), yel, parent=root)
        box("cabinet", (1.6, y, 4.9), (1.4, 2.5, 1.5), mat("cabinet", (0.75, 0.78, 0.8), 0.5, 0.3), parent=root)
    belt = box("conveyor", (0, -length / 2 - 3, 5.2), (1.1, length - 6, 0.12), dark, parent=root)
    muck_m = rock_mat("muck", (0.3, 0.26, 0.22), (0.45, 0.4, 0.34), scale=8)
    for k in range(26):
        y0 = -6 - k * (length - 8) / 26
        mk = _rock_chunk("muck", (0, y0, 5.42), 0.22, muck_m, seed + 100 + k, parent=root)
        travel = 14.0
        props.key(mk, 1, location=(rng.uniform(-0.3, 0.3), y0, 5.42))
        stop = b if stuck is not None else frames
        props.key(mk, stop, location=(mk.location.x, y0 - travel * (stop - 1) / frames, 5.42))
        props.key(mk, frames, location=(mk.location.x, y0 - travel * (stop - 1) / frames, 5.42))
        fx._linear(mk)
    # lights: work lamps along the gantry, a spot near the face
    lamp_m = mat("tbm_lamp", (1.0, 0.92, 0.75), 0.3, emit=20)
    for k in range(6):
        y = -6 - k * 4.5
        box("lamp", (0.4, y, 8.2), (0.5, 1.2, 0.15), lamp_m, parent=root)
        point_light("tbm_light", (0.4, y, 7.6), energy=900, color=(1.0, 0.85, 0.65), radius=0.3, parent=root)
    point_light("face_light", (-1.5, -1.8, 7.2), energy=1500, color=(1.0, 0.9, 0.75), radius=0.4, parent=root)
    point_light("fill_light", (-6.0, -10, 6.0), energy=2500, color=(0.75, 0.85, 1.0), radius=1.0, parent=root)
    if crew:
        cw = workers(frames, n=4, area=(3.0, 6.0), seed=seed + 7, lamps=True, sway=2.0)
        cw.parent, cw.location = root, (0.2, -19, 4.2)
        cw.rotation_euler = (0, 0, R(180))
    beacon_t = stuck if stuck is not None else None
    if beacon_t is not None:
        bm = mat("beacon", (1.0, 0.1, 0.05), 0.3, emit=0.0)
        sph("beacon", (-1.0, -6.2, R0 + 1.1), 0.22, bm, parent=root)
        pairs = [(0, 0)]
        t = beacon_t
        while t < 1.0:
            pairs += [(t, 40), (min(1.0, t + 0.05), 0)]
            t += 0.1
        _emit_keys(bm, frames, pairs)
        bl = point_light("beacon_light", (-1.0, -6.6, R0 + 1.1), energy=0, color=(1.0, 0.15, 0.05), radius=0.2, parent=root)
        _energy_keys(bl, frames, [(p[0], p[1] * 60) for p in pairs])
    wm = water_mat("inrush", (0.25, 0.42, 0.45), (0.9, 0.96, 1.0), flow=(0, 0), frames=None, scale=2.0, rough=0.15)
    if flood:
        t0, t1 = flood
        jets = [(-0.5, -5.6, 8.9), (1.4, -7.5, 8.6), (0.3, -10.0, 8.9), (2.2, -12.5, 8.0), (-1.2, -14.0, 8.7)]
        jm = water_mat("jet", (0.55, 0.7, 0.75), (0.95, 0.98, 1.0), flow=(0, 0), frames=None, scale=4.0, rough=0.25)
        nt = jm.node_tree
        mp = [n for n in nt.nodes if n.type == "MAPPING"][0]
        for f, z in ((1, 0.0), (frames, 40.0)):
            mp.inputs["Location"].default_value = (0, 0, z)
            mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        for i, (x, y, z) in enumerate(jets):
            j = cyl("jet", (x, y, z / 2), 0.3 + 0.1 * (i % 2), z, jm, parent=root, verts=16)
            j.rotation_euler = (R(rng.uniform(-6, 6)), R(rng.uniform(-6, 6)), 0)
            ts = t0 + (t1 - t0) * 0.12 * i
            props.key(j, 1, scale=(0, 0, 0))
            props.key(j, key_frac(frames, ts), scale=(0.01, 0.01, 0.01))
            props.key(j, key_frac(frames, ts) + 3, scale=(1.3, 1.3, 1.0))
            props.key(j, frames, scale=(1.0, 1.0, 1.0))
            # splash
            spl = sph("splash", (x, y, 0.6), 0.9, mat("splash", (0.9, 0.95, 1.0), 0.4, alpha=0.35), parent=root)
            props.key(spl, 1, scale=(0, 0, 0))
            props.key(spl, key_frac(frames, ts), scale=(0, 0, 0))
            props.key(spl, key_frac(frames, ts) + 4, scale=(1.6, 1.6, 0.7))
        lvl = box("flood_water", (0, -length / 2, 0.5), (8.4, length, 0.04), wm, parent=root)
        props.key(lvl, 1, location=(0, -length / 2, 0.3), scale=(1, 1, 1))
        props.key(lvl, key_frac(frames, t0), location=(0, -length / 2, 0.3))
        props.key(lvl, key_frac(frames, t1), location=(0, -length / 2, 1.5))
        props.key(lvl, frames, location=(0, -length / 2, 1.6))
    if mud:
        t0, t1 = mud
        mm = rock_mat("slurry", (0.16, 0.11, 0.07), (0.32, 0.24, 0.15), scale=3, bump=0.7, rough=0.35)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(0, 0, 0))
        heap = bpy.context.active_object
        heap.name = "mud_heap"
        for v in heap.data.vertices:
            v.co *= 1 + 0.18 * noise.noise(v.co * 2.0)
        heap.data.materials.append(mm)
        heap.parent = root
        bpy.ops.object.shade_smooth()
        props.key(heap, 1, location=(0.8, -1.0, 9.0), scale=(0.01, 0.01, 0.01))
        props.key(heap, key_frac(frames, t0), location=(0.8, -1.0, 9.0), scale=(0.3, 0.3, 0.3))
        props.key(heap, key_frac(frames, t1), location=(0.2, -4.0, 0.0), scale=(4.6, 7.5, 5.2))
        props.key(heap, frames, location=(0.2, -4.4, 0.0), scale=(4.7, 8.0, 5.4))
        pm = rock_mat("pebbles", (0.4, 0.36, 0.3), (0.65, 0.6, 0.52), scale=5, bump=0.3, rough=0.5)
        for k in range(40):
            x, y = rng.uniform(-1.5, 3.0), rng.uniform(-2.5, 0.0)
            p = sph("pebble", (x, y, 8.6), rng.uniform(0.12, 0.3), pm, parent=root)
            ts = t0 + (t1 - t0) * rng.uniform(0, 0.8)
            fall = key_frac(frames, ts)
            land = min(frames, fall + int(rng.uniform(4, 9)))
            props.key(p, 1, location=(x, y, 8.6), scale=(0, 0, 0))
            props.key(p, fall, location=(x, y, 8.6), scale=(1, 1, 1))
            props.key(p, land, location=(x + rng.uniform(-1, 1), y - rng.uniform(1, 5), rng.uniform(0.4, 2.5)),
                      scale=(1, 1, 1))
        _dust_burst(frames, root, (0.5, -2, 6.5), (t0, min(1.0, t1 + 0.1)), direction=V((0, -1, -0.2)), n=10, reach=8,
                    size=2.5, color=(0.35, 0.28, 0.2))
    if rocks:
        t0, t1 = rocks
        for k in range(18):
            a = R(rng.uniform(40, 140))
            x, y = (R0 - 0.3) * math.cos(a), rng.uniform(-6, 0)
            z = R0 + (R0 - 0.3) * math.sin(a)
            ch = _rock_chunk("roof_rock", (x, y, z), rng.uniform(0.25, 0.6), rock, seed + 300 + k, parent=root)
            ts = key_frac(frames, t0 + (t1 - t0) * rng.uniform(0, 1))
            props.key(ch, 1, location=(x, y, z))
            props.key(ch, ts, location=(x, y, z))
            props.key(ch, min(frames, ts + 6), location=(x + rng.uniform(-1, 1), y - rng.uniform(0, 2), 0.6))
    return root


# ------------------------------------------------------------------ drill and blast
def drill_blast(frames, drill=(0.0, 0.45), blast=None, holes=34, seed=5, crew=True, length=30.0):
    """A horseshoe tunnel heading (face at y=0) attacked the old way: a yellow two-boom drill jumbo
    drives steel into the face, then (blast=t) the face flashes, dust and rock blow toward -Y."""
    from .disaster import tunnel
    rng = random.Random(seed)
    root = empty("drill_blast")
    tun = tunnel(frames, length=length, radius=4.5, lights=True, light_every=7, ducts=True, ribs=True, floor=True,
                 start=0.0)
    tun.parent, tun.location = root, (0, -length, 0)
    rock = rock_mat("face_rock", (0.24, 0.21, 0.18), (0.45, 0.4, 0.34), scale=1.2, bump=0.8)
    box("face", (0, 0.6, 4), (11, 1.2, 9), rock, parent=root)
    hole_m = mat("drillhole", (0.01, 0.01, 0.01), 0.9)
    pts = []
    for k in range(holes):
        rr = 3.4 * math.sqrt((k + 0.5) / holes)
        a = k * 2.39996
        x, z = rr * math.cos(a) * 1.1, 3.4 + rr * math.sin(a) * 0.95
        if z < 0.6:
            continue
        pts.append((x, z))
        cyl("hole", (x, -0.005, z), 0.06, 0.02, hole_m, rot=(R(90), 0, 0), parent=root, verts=10)
    # jumbo
    yel = mat("jumbo", (0.95, 0.72, 0.05), 0.45)
    dark = mat("jumbo_dark", (0.07, 0.07, 0.08), 0.5)
    steel = mat("drill_steel", (0.7, 0.7, 0.72), 0.3, 1.0)
    jb = empty("jumbo")
    jb.parent, jb.location = root, (0, -9.5, 0)
    box("chassis", (0, 0, 1.2), (2.6, 7.0, 1.3), yel, parent=jb)
    box("cab", (0.6, -2.6, 2.5), (1.4, 1.6, 1.5), mat("cab_glass", (0.2, 0.3, 0.35), 0.1, 0.3), parent=jb)
    for x in (-1.2, 1.2):
        for y in (-2.4, 2.4):
            cyl("wheel", (x, y, 0.65), 0.65, 0.5, dark, rot=(0, R(90), 0), parent=jb)
    for i, s in enumerate((-1, 1)):
        tx, tz = pts[(i * 7) % len(pts)]
        base = V((s * 0.8, 3.4, 1.9))
        tip = V((tx, 9.3, tz))
        boom = curve_obj("boom", [base, base.lerp(tip, 0.55) + V((0, 0, 0.6)), tip - V((0, 2.4, 0))], 0.16, yel, jb)
        feed = curve_obj("feed", [tip - V((0, 4.2, 0)), tip - V((0, 0.4, 0))], 0.09, dark, jb)
        rod = curve_obj("rod", [tip - V((0, 1.2, 0)), tip], 0.035, steel, jb)
        a, b = key_frac(frames, drill[0]), key_frac(frames, drill[1])
        for obj in (feed, rod):
            props.key(obj, 1, location=(0, -0.8, 0))
            props.key(obj, a, location=(0, -0.8, 0))
            props.key(obj, b, location=(0, 0.3, 0))
        sp = _sparks_simple(frames, jb, tip + V((0, -0.1, 0)), drill, seed + i)
    point_light("jumbo_lamp", (0, -4.0, 4.0), energy=1800, color=(1.0, 0.88, 0.7), radius=0.4, parent=root)
    if crew:
        cw = workers(frames, n=3, area=(4.0, 2.0), seed=seed + 3, lamps=True, sway=2.0)
        cw.parent, cw.location = root, (0.0, -15.5, 0)
    if blast is not None:
        # everything near the face is hidden at the blast; the flash and dust take over
        fl = point_light("blast_flash", (0, -1.5, 4), energy=0, color=(1.0, 0.75, 0.4), radius=2.0, parent=root)
        _energy_keys(fl, frames, [(0, 0), (blast, 400000), (blast + 0.04, 120000), (blast + 0.1, 0)])
        fm = mat("fireball", (1.0, 0.6, 0.2), 0.5, emit=30, alpha=0.8)
        ball = sph("fireball", (0, -0.5, 4), 3.5, fm, parent=root)
        bf = key_frac(frames, blast)
        props.key(ball, 1, scale=(0, 0, 0))
        props.key(ball, bf, scale=(0.1, 0.1, 0.1))
        props.key(ball, bf + 2, scale=(1.2, 1.0, 1.1))
        props.key(ball, bf + 5, scale=(0, 0, 0))
        for k in range(30):
            x, z = rng.uniform(-3, 3), rng.uniform(1, 7)
            ch = _rock_chunk("blast_rock", (x, 0.2, z), rng.uniform(0.2, 0.5), rock, seed + 50 + k, parent=root)
            props.key(ch, 1, location=(x, 0.2, z), scale=(0, 0, 0))
            props.key(ch, bf, location=(x, 0.2, z), scale=(0, 0, 0))
            props.key(ch, bf + 1, location=(x, 0.0, z), scale=(1, 1, 1))
            props.key(ch, min(frames, bf + rng.randint(6, 12)),
                      location=(x * 1.3, -rng.uniform(3, 12), rng.uniform(0.3, 1.0)), scale=(1, 1, 1))
        _dust_burst(frames, root, (0, -0.5, 4), (blast, 1.0), direction=V((0, -1, 0.05)), n=22, reach=24, size=5.0)
        # the jumbo backs off before the blast
        props.key(jb, 1, location=(0, -9.5, 0))
        props.key(jb, key_frac(frames, max(drill[1], blast - 0.25)), location=(0, -9.5, 0))
        props.key(jb, key_frac(frames, blast - 0.05), location=(0, -13, 0))
    return root


def _sparks_simple(frames, parent, origin, span, seed):
    rng = random.Random(seed)
    sm = mat("drill_spark", (1.0, 0.7, 0.3), 0.3, emit=8)
    a, b = key_frac(frames, span[0]), key_frac(frames, span[1])
    for k in range(10):
        s = sph("spark", origin, 0.03, sm, parent=parent)
        for f in range(a, b + 1, 2):
            d = V((rng.uniform(-1, 1), -rng.uniform(0.2, 1), rng.uniform(-0.5, 1))) * rng.uniform(0.2, 0.9)
            props.key(s, f, location=origin + d, scale=(1, 1, 1))
        props.key(s, 1, scale=(0, 0, 0))
        props.key(s, max(1, a - 1), scale=(0, 0, 0))
        props.key(s, min(frames, b + 1), scale=(0, 0, 0))
    return None


# ------------------------------------------------------------------ powerhouse
def powerhouse(frames, n=3, spin=None, power=None, spacing=14.0, turns=6, crew=True, seed=6):
    """An underground powerhouse cavern (long axis X): a vaulted rock roof, a polished floor with
    n generator units (big round housings with spinning shafts), an overhead crane and lights.
    spin=[t0, t1] spins the rotors up; power=t lights the green/blue status rings."""
    root = empty("powerhouse")
    L = spacing * n + 14
    rock = rock_mat("cavern_rock", (0.25, 0.23, 0.2), (0.42, 0.4, 0.36), scale=0.5, bump=0.4)
    # vault: half cylinder along X
    bpy.ops.mesh.primitive_cylinder_add(radius=13, depth=L, vertices=64, location=(0, 0, 9), rotation=(0, R(90), 0))
    v = bpy.context.active_object
    v.name = "vault"
    v.data.materials.append(rock)
    v.parent = root
    for poly in v.data.polygons:
        poly.use_smooth = True
    fm = mat("ph_floor", (0.55, 0.57, 0.6), 0.25, 0.1)
    box("floor", (0, 0, -0.1), (L, 24, 0.2), fm, parent=root)
    box("stripe", (0, -6.5, 0.01), (L, 0.4, 0.02), mat("ph_stripe", (1.0, 0.75, 0.05), 0.5), parent=root)
    box("back_wall", (0, 10.5, 7), (L, 1, 14), mat("ph_wall", (0.75, 0.72, 0.65), 0.7), parent=root)
    yel = mat("crane", (0.95, 0.72, 0.05), 0.45)
    box("crane_rail_a", (0, 9.5, 14), (L, 0.6, 0.8), yel, parent=root)
    box("crane_rail_b", (0, -9.5, 14), (L, 0.6, 0.8), yel, parent=root)
    box("crane_beam", (-spacing * 0.5, 0, 14.4), (2.2, 20, 1.6), yel, parent=root)
    box("crane_trolley", (-spacing * 0.5, 2.0, 13.3), (2.6, 2.6, 1.2), mat("trolley", (0.2, 0.2, 0.22), 0.5), parent=root)
    housing = mat("gen_housing", (0.12, 0.35, 0.55), 0.35, 0.3)
    top_m = mat("gen_top", (0.9, 0.9, 0.88), 0.4, 0.2)
    ring_m = mat("gen_ring", (0.1, 0.15, 0.12), 0.3, emit=0.0, emit_color=(0.25, 1.0, 0.5))
    for i in range(n):
        x = (i - (n - 1) / 2) * spacing
        cyl("housing", (x, 1.5, 1.4), 4.6, 2.8, housing, parent=root, verts=64)
        cyl("housing_top", (x, 1.5, 2.9), 4.2, 0.25, top_m, parent=root, verts=64)
        cyl("ring", (x, 1.5, 2.6), 4.65, 0.25, ring_m, parent=root, verts=64)
        rot = empty("rotor")
        rot.parent, rot.location = root, (x, 1.5, 3.0)
        cyl("exciter", (0, 0, 0.7), 1.6, 1.4, mat("exciter", (0.85, 0.6, 0.08), 0.4, 0.3), parent=rot, verts=48)
        for k in range(6):
            a = k * math.pi / 3
            box("stripe", (1.62 * math.cos(a), 1.62 * math.sin(a), 0.7), (0.15, 0.15, 1.3),
                mat("rot_stripe", (0.1, 0.1, 0.1), 0.5), parent=rot).rotation_euler = (0, 0, a)
        cyl("cap", (0, 0, 1.5), 0.6, 0.3, mat("cap", (0.75, 0.75, 0.78), 0.3, 1.0), parent=rot)
        if spin:
            a, b = key_frac(frames, spin[0]), key_frac(frames, spin[1])
            props.key(rot, 1, rotation_euler=(0, 0, 0))
            props.key(rot, a, rotation_euler=(0, 0, 0))
            props.key(rot, b, rotation_euler=(0, 0, R(360 * turns * 0.35)))
            props.key(rot, frames, rotation_euler=(0, 0, R(360 * turns)))
            fx._linear(rot)
        box("panel", (x + 5.5, 8.5, 1.4), (2.4, 1.0, 2.8), mat("panel", (0.8, 0.82, 0.85), 0.4, 0.2), parent=root)
    if power is not None:
        _emit_keys(ring_m, frames, [(0, 0), (power, 6)])
    lamp_m = mat("ph_lamp", (1.0, 0.95, 0.85), 0.3, emit=15)
    for i in range(n + 1):
        x = (i - n / 2) * spacing
        box("lamp", (x, 0, 19.5), (3.0, 0.6, 0.2), lamp_m, parent=root)
        point_light("ph_light", (x, 0, 18.5), energy=7000, color=(1.0, 0.93, 0.82), radius=1.0, parent=root)
    point_light("ph_fill", (0, -14, 8), energy=6000, color=(0.8, 0.88, 1.0), radius=3.0, parent=root)
    if crew:
        cw = workers(frames, n=4, area=(10.0, 3.0), seed=seed, lamps=False, sway=2.0)
        cw.parent, cw.location = root, (0, -5.0, 0)
    return root


# ------------------------------------------------------------------ foundation stone
def foundation_stone(frames, text="DUL HASTI\nHYDRO-ELECTRIC PROJECT\nFOUNDATION STONE\n1983", reveal=None, seed=2):
    """A marble plinth with a black granite plaque, a marigold garland and a cut red ribbon.
    reveal=[t0, t1]: a red cloth slides down off the plaque."""
    rng = random.Random(seed)
    root = empty("foundation_stone")
    marble = rock_mat("marble", (0.82, 0.8, 0.76), (0.95, 0.94, 0.92), scale=3, bump=0.05, rough=0.25)
    box("step", (0, 0, 0.1), (2.4, 1.4, 0.2), marble, parent=root)
    box("plinth", (0, 0, 0.95), (1.7, 0.8, 1.5), marble, parent=root)
    box("plaque", (0, -0.41, 1.05), (1.4, 0.04, 1.0), mat("granite", (0.02, 0.02, 0.025), 0.15, 0.1), parent=root)
    gold = mat("plaque_gold", (0.95, 0.7, 0.25), 0.3, 1.0, emit=0.3)
    sizes = [0.12, 0.075, 0.07, 0.15]
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        t = fx.text(ln, gold, (0, -0.44, 1.38 - i * 0.22 - (0.05 if i == len(lines) - 1 else 0)),
                    size=sizes[i] if i < len(sizes) else 0.07, depth=0.01)
        t.parent = root
    # marigold garland draped across the top corners
    orange, yellow = mat("marigold_o", (1.0, 0.45, 0.02), 0.6), mat("marigold_y", (1.0, 0.75, 0.05), 0.6)
    for k in range(40):
        u = k / 39
        x = -0.85 + 1.7 * u
        z = 1.74 - 0.1 * math.sin(math.pi * u)
        sph("marigold", (x, -0.44, z), 0.045, orange if k % 2 else yellow, parent=root)
    for s in (-1, 1):
        for k in range(10):
            sph("marigold", (s * 0.86, -0.44, 1.7 - k * 0.07), 0.04, orange if k % 2 else yellow, parent=root)
    red = mat("ribbon", (0.75, 0.04, 0.05), 0.5)
    if reveal:
        cloth = box("cloth", (0, -0.47, 1.05), (1.5, 0.03, 1.1), red, parent=root)
        a, b = key_frac(frames, reveal[0]), key_frac(frames, reveal[1])
        props.key(cloth, 1, location=(0, -0.47, 1.05), scale=(1, 1, 1))
        props.key(cloth, a, location=(0, -0.47, 1.05), scale=(1, 1, 1))
        props.key(cloth, b, location=(0, -0.55, 0.3), scale=(1, 1, 0.05))
    # a few diyas and petals on the step
    for k in range(14):
        sph("petal", (rng.uniform(-1.1, 1.1), rng.uniform(-0.65, -0.45), 0.21), 0.03, orange, (1, 1, 0.3), root)
    return root


# ------------------------------------------------------------------ the cost
def coin_stacks(frames, values=(160, 5228), grow=(0.15, 0.85), unit=0.0011, gap=1.6):
    """Gold coin columns, one per value (in crore rupees), standing in a row along X; the last one
    grows from the first one's height to its own over `grow` (the cost exploding)."""
    root = empty("coin_stacks")
    m, nt, p = _nodes("coins")
    p.inputs["Base Color"].default_value = (1.0, 0.72, 0.22, 1)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = 0.28
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 18
    nt.links.new(tc.outputs["Generated"], wv.inputs["Vector"])
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.4
    nt.links.new(wv.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], p.inputs["Normal"])
    n = len(values)
    for i, val in enumerate(values):
        x = (i - (n - 1) / 2) * gap
        h = max(0.03, val * unit * 1000 / 1000)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=1.0, vertices=64, location=(x, 0, 0))
        c = bpy.context.active_object
        c.name = f"stack{i}"
        for v in c.data.vertices:
            v.co.z += 0.5
        c.data.materials.append(m)
        c.parent = root
        bpy.ops.object.shade_smooth()
        # a step-wave coin edge: use the wave on Z in generated coords scaled per stack height
        if i == n - 1 and n > 1:
            h0 = max(0.03, values[0] * unit)
            props.key(c, 1, scale=(1, 1, h0))
            props.key(c, key_frac(frames, grow[0]), scale=(1, 1, h0))
            props.key(c, key_frac(frames, grow[1]), scale=(1, 1, h))
        else:
            c.scale = (1, 1, h)
    point_light("coin_key", (-2.5, -3.5, 4.0), energy=1500, color=(1.0, 0.9, 0.75), radius=1.0, parent=root)
    return root


# ------------------------------------------------------------------ the diagram
def hydro_section(frames, dig=None, flow=None, power=None, fault=None, labels=True, tbm_mark=True, seed=5,
                  tunnel_full=False):
    """Cut-away diagram (XZ plane, facing -Y, x from -3.3 to 3.3): reservoir and dam on the left, the
    head race tunnel through the mountain, a surge shaft and penstock dropping to the powerhouse on
    the right. dig=[t0, t1, f0, f1]: the bored part (yellow) grows from fraction f0 to f1 with a
    machine at its tip; flow=[t0, t1]: water fills the tunnel then streams to the turbines;
    power=t: the powerhouse glows and its three turbines spin; fault=t: a red fault zone pops in."""
    rng = random.Random(seed)
    root = empty("hydro_section")
    xa, xb = -3.4, 3.4

    def ground(x):
        hill = 2.35 * math.exp(-((x + 0.1) / 1.25) ** 2) + 0.75 * math.exp(-((x - 1.25) / 0.7) ** 2)
        base = 0.0 if x < 0 else -0.42 * min(1.0, max(0.0, (x - 0.6) / 1.6))
        return base + hill + 0.04 * noise.noise(V((x * 2.5, 0, seed)))

    prof = [(xa + (xb - xa) * i / 80, ground(xa + (xb - xa) * i / 80)) for i in range(81)]
    pts = [(xa, -1.3)] + prof + [(xb, -1.3)]
    cu = bpy.data.curves.new("hsec", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude = "2D", "BOTH", 0.25
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, z) in zip(sp.points, pts):
        p.co = (x, z, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new("hsec", cu)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler, o.location, o.parent = (R(90), 0, 0), (0, 0.25, 0), root
    m, nt, p = _nodes("hsec_strata")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type, wv.bands_direction = "BANDS", "Y"
    wv.inputs["Scale"].default_value = 0.45
    wv.inputs["Distortion"].default_value = 4
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.2, 0.14, 0.09, 1)
    ramp.color_ramp.elements[1].color = (0.36, 0.28, 0.2, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9
    o.data.materials.append(m)
    curve_obj("grass", [(x, -0.01, z + 0.02) for x, z in prof if z < 1.9], 0.04, mat("hs_grass", (0.15, 0.4, 0.1), 0.8),
              root)
    curve_obj("snow", [(x, -0.02, z + 0.03) for x, z in prof if z > 2.0], 0.06, mat("hs_snow", (0.95, 0.97, 1.0), 0.6),
              root)
    water = mat("hs_water", (0.1, 0.45, 0.8), 0.15, emit=0.6)
    # reservoir and dam (left), river leaving the powerhouse (right)
    dam_x = -2.75
    box("reservoir", ((xa + dam_x) / 2 - 0.05, -0.04, 0.24), (dam_x - xa - 0.1, 0.06, 0.48), water, parent=root)
    conc = mat("hs_dam", (0.78, 0.78, 0.76), 0.6)
    dm = bpy.data.meshes.new("hs_dam")
    dv = [(dam_x - 0.08, -0.08, 0), (dam_x + 0.32, -0.08, 0), (dam_x + 0.02, -0.08, 0.62), (dam_x - 0.08, -0.08, 0.62)]
    dv += [(x, 0.1, z) for x, _, z in dv]
    dm.from_pydata(dv, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    dobj = bpy.data.objects.new("hs_dam", dm)
    bpy.context.scene.collection.objects.link(dobj)
    dobj.data.materials.append(conc)
    dobj.parent = root
    box("river_l", (dam_x + 0.55, -0.04, 0.03), (0.5, 0.06, 0.06), water, parent=root)
    # tunnel path: intake -> surge shaft
    p0, p1 = V((-2.45, -0.1, 0.2)), V((2.0, -0.1, -0.05))
    tun_len = (p1 - p0).length
    ang = math.atan2(p1.z - p0.z, p1.x - p0.x)
    bore = box("hs_bore", ((p0 + p1) / 2), (tun_len, 0.04, 0.11), mat("hs_bore", (0.03, 0.03, 0.035), 0.6), parent=root)
    bore.rotation_euler = (0, -ang, 0)
    pen0, pen1 = V((2.0, -0.1, -0.05)), V((2.55, -0.1, -0.4))
    box("surge", (2.0, -0.1, 0.3), (0.08, 0.04, 0.7), mat("hs_bore2", (0.03, 0.03, 0.035), 0.6), parent=root)
    pen = curve_obj("penstock", [pen0, pen1], 0.035, mat("hs_pen", (0.55, 0.55, 0.6), 0.4, 0.6), root)
    ph = box("hs_powerhouse", (2.75, -0.1, -0.33), (0.4, 0.05, 0.26),
             mat("hs_ph", (0.25, 0.25, 0.3), 0.5, emit=0.0, emit_color=(1.0, 0.8, 0.3)), parent=root)
    box("river_r", (3.08, -0.04, -0.4), (0.6, 0.06, 0.06), water, parent=root)

    def along(u):
        return p0.lerp(p1, u)

    def grow(name, color, t0, t1, f0, f1, emit=0.6, z_off=0.0, dy=-0.13, thick=0.07):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
        b = bpy.context.active_object
        b.name = name
        for v in b.data.vertices:
            v.co.x += 0.5
        b.data.materials.append(mat(name, color, 0.35, 0.3, emit=emit))
        b.parent = root
        start = along(f0)
        b.location = (start.x, dy, start.z + z_off)
        b.rotation_euler = (0, -ang, 0)
        L = tun_len
        props.key(b, 1, scale=(0.001, 0.03, thick))
        props.key(b, key_frac(frames, t0), scale=(0.001, 0.03, thick))
        props.key(b, key_frac(frames, t1), scale=(max(0.001, L * (f1 - f0)), 0.03, thick))
        return b

    if tunnel_full:
        grow("dug_full", (1.0, 0.75, 0.1), 0.0, 0.001, 0.0, 1.0, emit=0.5)
    if dig:
        t0, t1, f0, f1 = dig
        if f0 > 0:
            grow("dug_before", (1.0, 0.75, 0.1), 0.0, 0.001, 0.0, f0, emit=0.5)
        grow("dug", (1.0, 0.75, 0.1), t0, t1, f0, f1, emit=0.9)
        if tbm_mark:
            mk = box("hs_tbm", (0, 0, 0), (0.16, 0.05, 0.13), mat("hs_tbm", (1.0, 0.45, 0.05), 0.4, emit=2.0), parent=root)
            a, b = along(f0), along(f1)
            props.key(mk, 1, location=(a.x, -0.16, a.z))
            props.key(mk, key_frac(frames, t0), location=(a.x, -0.16, a.z))
            props.key(mk, key_frac(frames, t1), location=(b.x, -0.16, b.z))
            mk.rotation_euler = (0, -ang, 0)
    if fault is not None:
        fm = mat("hs_fault", (1.0, 0.12, 0.08), 0.4, emit=2.5)
        fx_ = -0.55
        zf = along((fx_ - p0.x) / (p1.x - p0.x)).z
        pts_f = [V((fx_ - 0.25 + 0.5 * k / 8 + (0.06 if k % 2 else -0.06), -0.15, zf - 0.6 + 1.2 * k / 8)) for k in range(9)]
        fc = curve_obj("fault", pts_f, 0.025, fm, root)
        fx.pop_in(fc, key_frac(frames, fault))
    if flow:
        t0, t1 = flow
        grow("water_fill", (0.15, 0.55, 1.0), t0, t0 + (t1 - t0) * 0.5, 0.0, 1.0, emit=2.0, dy=-0.18, thick=0.05)
        dm_ = mat("hs_drop", (0.6, 0.85, 1.0), 0.2, emit=6)
        path = [along(u) for u in (0, 0.25, 0.5, 0.75, 1.0)] + [pen1, V((2.9, -0.1, -0.4)), V((3.3, -0.1, -0.4))]
        lens = [0.0]
        for i in range(1, len(path)):
            lens.append(lens[-1] + (path[i] - path[i - 1]).length)
        total = lens[-1]

        def at(d):
            d = d % total
            for i in range(1, len(path)):
                if lens[i] >= d:
                    u = (d - lens[i - 1]) / max(1e-6, lens[i] - lens[i - 1])
                    return path[i - 1].lerp(path[i], u)
            return path[-1]
        a = key_frac(frames, t0 + (t1 - t0) * 0.3)
        for k in range(14):
            d0 = total * k / 14
            dr = sph("drop", (0, 0, 0), 0.035, dm_, parent=root)
            for f in range(1, frames + 1, 2):
                pos = at(d0 + 0.09 * max(0, f - a)) if f >= a else at(d0)
                pos = V((pos.x, -0.2, pos.z))
                props.key(dr, f, location=pos, scale=(1, 1, 1) if f >= a else (0, 0, 0))
    if power is not None:
        p_ = ph.data.materials[0].node_tree.nodes["Principled BSDF"]
        p_.inputs["Emission Strength"].default_value = 0
        p_.inputs["Emission Strength"].keyframe_insert("default_value", frame=max(1, key_frac(frames, power)))
        p_.inputs["Emission Strength"].default_value = 2.5
        p_.inputs["Emission Strength"].keyframe_insert("default_value", frame=max(2, key_frac(frames, power) + 4))
        tm = mat("hs_turbine", (0.9, 0.95, 1.0), 0.3, 0.5, emit=1.0)
        for k in range(3):
            tr = empty("turbine")
            tr.parent, tr.location = root, (2.62 + k * 0.13, -0.14, -0.36)
            for j in range(4):
                bl = box("blade", (0, 0, 0), (0.09, 0.01, 0.018), tm, parent=tr)
                bl.rotation_euler = (0, j * math.pi / 4, 0)
            a = key_frac(frames, power)
            props.key(tr, 1, rotation_euler=(0, 0, 0))
            props.key(tr, a, rotation_euler=(0, 0, 0))
            props.key(tr, frames, rotation_euler=(0, R(1440), 0))
            fx._linear(tr)
    if labels:
        lm = mat("hs_label", (1.0, 1.0, 1.0), 0.4, emit=1.6)
        for txt, loc, size in (("DAM", (dam_x - 0.15, -0.2, 0.85), 0.16), ("POWERHOUSE", (2.65, -0.2, 0.15), 0.13),
                               ("HEAD RACE TUNNEL", (-0.2, -0.2, -0.38), 0.15)):
            fx.text(txt, lm, loc, size=size, depth=0.01).parent = root
    return root


PROPS = {name: fn for name, fn in globals().items()
         if callable(fn) and not name.startswith("_") and getattr(fn, "__module__", None) == __name__
         and name not in ("water_mat", "concrete_mat")}
