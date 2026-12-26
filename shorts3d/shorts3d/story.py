"""Story scenes for the history films: every shot is staged action with moving people, ships, smoke and camera.

visual.type is one of BUILDERS below. Times inside a scene are fractions of the shot unless a name says seconds.
Shared pieces: actors.py (people), sea.py (water, ships, shore), history.py (cannon, smoke, sky)."""

from __future__ import annotations

import math
import random

import bmesh
import bpy
import mathutils
import numpy as np

from . import actors as A, history as H, kit, looks, realism as re3, sea

V, M = mathutils.Vector, mathutils.Matrix
R = math.radians
TICKS = A.TICKS


def rgb(*c):
    return tuple(c)


# clothes: (coat, sash, turban or feather, trouser, cap)
def wear(coat, sash=(0.10, 0.05, 0.02), turban=(0.6, 0.55, 0.45), trouser=(0.12, 0.09, 0.06), cap=(0.03, 0.025, 0.03), skin=A.FAIR, hair=None):
    return A.outfit_colors(coat, sash, turban, trouser, cap, skin=skin, hair=hair)


def begin(frames, ctx, sky, strength=0.8, turn=0, sun=((0.6, 0.5, -0.35), 3.2, (1, 0.85, 0.66)), exposure=0.2):
    scene = H._begin(frames, ctx)
    A.start_ticks(scene)
    H._sky(scene, sky, strength, turn)
    if sun:
        H._sun(scene, sun[0], sun[1], sun[2], 1)
    H._grade(scene, exposure)
    scene.cycles.transparent_max_bounces = 40
    return scene


def haze_of(sky, strength=1.0):
    """The colour of the sky at the horizon, so that sea and hills melt into it."""
    im = bpy.data.images.load(re3.hdri(sky), check_existing=True)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[int(h * 0.508):int(h * 0.522), :, :3]
    return tuple(float(c) * strength for c in np.median(a.reshape(-1, 3), axis=0))


def camera(scene, keys, frames, fps, lens=30, shake=0.03, roll=0.0, focus=None, fstop=2.8, follow=None):
    """keys: [(t, position, target)]; eased between keys with a slight handheld drift. follow: object that carries the rig."""
    c = looks.camera(scene, tuple(keys[0][1]), tuple(keys[0][2]), lens=lens)
    c.data.clip_end, c.data.clip_start = 9000, 0.05
    if focus:
        c.data.dof.use_dof, c.data.dof.focus_distance, c.data.dof.aperture_fstop = True, focus, fstop

    def tick(f):
        t = (f - 1) / max(1, frames - 1)
        i = max(k for k, q in enumerate(keys) if q[0] <= t or k == 0)
        a, b = keys[i], keys[min(i + 1, len(keys) - 1)]
        k = 0 if b[0] <= a[0] else min(1, (t - a[0]) / (b[0] - a[0]))
        if len(keys) > 2:
            k = k * k * (3 - 2 * k)
        p, q = V(a[1]).lerp(V(b[1]), k), V(a[2]).lerp(V(b[2]), k)
        s = f / fps
        n = V((math.sin(s * 1.7) + 0.5 * math.sin(s * 3.9 + 1), math.sin(s * 1.3 + 2) + 0.4 * math.sin(s * 4.7), math.sin(s * 2.1 + 4) + 0.5 * math.sin(s * 5.3))) * shake
        if follow:
            p, q = p + follow.location, q + follow.location
        c.location = p + n
        rot = (q + n * 0.4 - p - n).to_track_quat("-Z", "Y")
        c.rotation_mode = "QUATERNION"
        c.rotation_quaternion = rot @ mathutils.Quaternion((0, 0, 1), R(roll * math.sin(s * 1.05)))
    TICKS.append(tick)
    tick(1)
    return c


def drift(at, n, mat, size=(1, 2.5), spread=(4, 4, 1), wind=(0.6, 0, 0.15), fps=12, seed=0, grow=0.12):
    """A bank of smoke, dust or mist cards carried on the wind."""
    rng = random.Random(seed)
    for _ in range(n):
        s = rng.uniform(*size)
        p = V(at) + V((rng.uniform(-1, 1) * spread[0], rng.uniform(-1, 1) * spread[1], rng.uniform(0, 1) * spread[2]))
        o = H._puff("bank", p, mat, (s * 1.4, s, 1))
        w = V(wind) * rng.uniform(0.6, 1.4)

        def tick(f, o=o, p=p, w=w, s=s):
            t = (f - 1) / fps
            o.location = p + w * t
            k = s * (1 + grow * t)
            o.scale = (k * 1.4, k, 1)
        TICKS.append(tick)


def block(name, loc, size, mat, bevel=0.03, parent=None):
    return kit.box(name, loc, size, mat, bevel, parent)


# --------------------------------------------------------------- open water
def build_voyage(spec, frames, ctx):
    """Ships under way. mood: storm, fair or sunset."""
    fps, mood = ctx["fps"], spec.get("mood", "fair")
    cross = (0.42, 0.015, 0.01)
    if mood == "storm":
        sc = begin(frames, ctx, "kloofendal_overcast_puresky", 0.17, 40, ((0.1, -0.1, -0.9), 1.1, (0.6, 0.75, 1)), 1.0)
        hz = haze_of("kloofendal_overcast_puresky", 0.17)
        sea.ocean(wave=spec.get("wave", 5.2), chop=spec.get("chop", 1.1), wind=19, fps=fps, speed=1.25, color=(0.008, 0.032, 0.042), foam=0.16, haze=hz, far=(45, 330), seed=spec.get("seed", 5))
        ship = sea.Ship("carrack", (0, 0), 20, 2.4, rock=4.0, fps=fps, cross=cross, seed=spec.get("start", 0.6))
        y = ship.half
        sea.spray((0, y * 0.95, 0.6), 170, fps, 1.5, (2.2, 1.2), (3, 8.5), 0.4, 3.0, 0.07)
        sea.spray((-14, 10, 0), 90, fps, 1.3, (5, 1.5), (2, 6), 1.4, 3.4, 0.06)
        rain(frames, fps, ship.root)
        bolts(sc, frames, fps, spec.get("bolts", (0.22, 0.6)), spec.get("flash", 1.0))
        cm = sc
    elif mood == "sunset":
        sc = begin(frames, ctx, "qwantani_sunset_puresky", 0.9, spec.get("turn", 0), ((0.1, -1, -0.10), 1.6, (1, 0.5, 0.22)), 0.15)
        sea.ocean(wave=1.1, wind=9, fps=fps, speed=0.9, color=(0.02, 0.03, 0.045), foam=0.15, haze=haze_of("qwantani_sunset_puresky", 0.9), far=(150, 900))
        ship = sea.Ship("carrack", (0, 0), 62, 3, rock=1.0, fps=fps, cross=cross)
        for x, yy, s in ((26, 26, 2.0), (-22, 34, 4.1)):
            sea.Ship("carrack", (x, yy), 62, 2.8, rock=1.0, fps=fps, cross=cross, seed=s)
        if spec.get("wreck"):                    # an Arab ship left burning astern
            from . import clash
            d = clash.Dhow(spec["wreck"], 120, 0, 1.2, fps)
            after = lambda: [clash.blaze((0.3, y, z), s, fps, sc, 8, 1.1, i, -9, 0.7, d.body) for i, (y, z, s) in enumerate(((0.5, 1.2, 3.4), (-4.6, 2.6, 2.6)))]
    else:
        sc = begin(frames, ctx, "kloofendal_43d_clear_puresky", 0.75, spec.get("turn", 180), ((0.55, -0.6, -0.5), 3.6, (1, 0.84, 0.64)), 0.1)
        sea.ocean(wave=1.8, wind=11, fps=fps, haze=haze_of("kloofendal_43d_clear_puresky", 0.75))
        ship = sea.Ship("carrack", (0, 0), 25, 3.6, rock=1.3, fps=fps, cross=cross)
        sea.spray((0, 0, 0), 1, fps, 0.1)
        for x, yy, s in ((34, -12, 2.0), (12, -34, 4.1)):
            sea.Ship("carrack", (x, yy), 25, 3.5, rock=1.2, fps=fps, cross=cross, seed=s)
        for i, (x, yy) in enumerate(spec.get("fleet", ())):        # the rest of a bigger fleet
            sea.Ship("carrack", (x, yy), 25 + 3 * math.sin(i * 2.3), 3.6, rock=1.2, fps=fps, cross=cross, seed=i * 1.37, wake=abs(x) + abs(yy) < 90)
        gulls(9, (0, 4, 13), fps)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 30), cam.get("shake", 0.06), cam.get("roll", 0), follow=ship.root if cam.get("follow") else None)
    if spec.get("wreck"):
        after()                              # smoke cards need the camera to exist
    return sc


def rain(frames, fps, root, n=520, box=(26, 26, 16)):
    m = bpy.data.materials.new("rain")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Alpha"].default_value, p.inputs["Roughness"].default_value = (0.7, 0.78, 0.85, 1), 0.33, 0.3
    rng = random.Random(1)
    bm = bmesh.new()
    slant = V((0.20, -0.05, -1.0))
    for _ in range(n):
        a = V((rng.uniform(-1, 1) * box[0], rng.uniform(-1, 1) * box[1], rng.uniform(0, 1) * box[2]))
        re3.limb(bm, a, a + slant * rng.uniform(0.5, 1.0), 0.008, 0.008, 0, 3)
    me = bpy.data.meshes.new("rain")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    obs = []
    for _ in range(3):
        o = bpy.data.objects.new("rain", me)
        o.visible_shadow = False
        bpy.context.scene.collection.objects.link(o)
        obs.append(o)

    def tick(f):
        z = (f / fps * 13) % box[2]
        for i, o in enumerate(obs):
            o.location = root.location + V((slant.x * -(z - i * box[2]) * -1, 0, 0)) + V((0, 0, (i - 0) * box[2] - z - 1))
    TICKS.append(tick)


def bolts(scene, frames, fps, times, power=1.0):
    """Lightning: a forked bolt far off and a cold flash over everything."""
    l = bpy.data.lights.new("flash", "SUN")
    l.color, l.angle = (0.72, 0.84, 1.0), R(8)
    lo = bpy.data.objects.new("flash", l)
    lo.rotation_euler = V((0.35, -0.8, -0.55)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(lo)
    m = kit.mat("bolt", (0.75, 0.86, 1), 1, emit=60)
    made = []
    for i, t in enumerate(times):
        rng = random.Random(i + 11)
        bm = bmesh.new()

        def fork(p, d, w, n):
            pts = [p]
            for _ in range(n):
                pts.append(pts[-1] + V((d[0] + rng.uniform(-3.5, 3.5), 0, d[1] * rng.uniform(0.6, 1.3))))
                if w > 0.12 and rng.random() < 0.3:
                    fork(pts[-1], (rng.choice((-3, 3)), -4), w * 0.5, 5)
            re3.tube(bm, pts, w, 0, 5, False)
        fork(V((spread_x(i), 150, 78)), (0, -6.5), 0.32, 12)
        me = bpy.data.meshes.new("bolt")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        o = bpy.data.objects.new("bolt", me)
        scene.collection.objects.link(o)
        made.append((o, kit.key_frac(frames, t)))

    def tick(f):
        e = 0
        for o, f0 in made:
            k = f - f0
            o.hide_render = k not in (0, 1, 3)
            e = max(e, {0: 5.5, 1: 2.4, 2: 0.5, 3: 4.0, 4: 1.4, 5: 0.5}.get(k, 0))
        l.energy = e * power
    TICKS.append(tick)


def spread_x(i):
    return (-26, 30, 4)[i % 3]


def gulls(n, at, fps, seed=2):
    rng = random.Random(seed)
    m = kit.mat("gull", (0.78, 0.78, 0.76), 0.7)
    for _ in range(n):
        root = kit.empty("gull")
        kit.sph("body", (0, 0, 0), 0.09, m, parent=root, scale=(1, 2.6, 0.9))
        wings = []
        for sd in (-1, 1):
            me = bpy.data.meshes.new("wing")
            me.from_pydata([(0, 0.1, 0), (0, -0.09, 0), (sd * 0.34, 0.13, 0.05), (sd * 0.34, -0.05, 0.05), (sd * 0.72, -0.06, 0.0)], [], [(0, 1, 3, 2), (2, 3, 4)])
            me.materials.append(m)
            w = bpy.data.objects.new("wing", me)
            w.parent = root
            bpy.context.scene.collection.objects.link(w)
            wings.append((w, sd))
        r, z, ph, sp = rng.uniform(5, 13), rng.uniform(-4, 5), rng.uniform(0, 6), rng.uniform(0.25, 0.45)

        def tick(f, root=root, wings=wings, r=r, z=z, ph=ph, sp=sp):
            t = (f - 1) / fps
            a = ph + t * sp
            root.location = V(at) + V((r * math.cos(a), r * math.sin(a), z + math.sin(t + ph)))
            root.rotation_euler = (0, R(-18), a)
            for w, sd in wings:
                w.rotation_euler = (0, -sd * R(26 * math.sin(t * 9 + ph) + 8), 0)
        TICKS.append(tick)


# --------------------------------------------------------------- on deck
def build_deck(spec, frames, ctx):
    """The crew on deck: haul, steer, then cheer when land is sighted (at spec["sighted"])."""
    fps = ctx["fps"]
    sc = begin(frames, ctx, spec.get("sky", "kloofendal_48d_partly_cloudy_puresky"), 0.75, spec.get("turn", 0), (spec.get("sun", (0.45, -0.7, -0.5)), 3.8, (1, 0.84, 0.62)), 0.15)
    sea.ocean(wave=1.6, wind=10, fps=fps, haze=haze_of(spec.get("sky", "kloofendal_48d_partly_cloudy_puresky"), 0.75))
    ship = sea.Ship("galleon", (0, 0), 0, 2.5, rock=0.75, fps=fps, cross=(0.42, 0.015, 0.01))
    bpy.context.view_layer.update()
    hull = next(o for o in ship.model.children if "hull" in o.name)
    inv = ship.body.matrix_world.inverted() @ hull.matrix_world
    bvh = mathutils.bvhtree.BVHTree.FromPolygons([inv @ v.co for v in hull.data.vertices], [tuple(p.vertices) for p in hull.data.polygons])

    def deck(x, y, top=14):
        hit = bvh.ray_cast(V((x, y, top)), V((0, 0, -1)))[0]
        return (x, y, hit.z if hit else 3.0)
    if spec.get("probe"):
        for y in range(-16, 17, 2):
            print("deck", y, [round(deck(x, y)[2], 2) for x in (-2, -1, 0, 1, 2)])
    B = ctx["bundle"]
    leader = A.Actor("captain", B, wear((0.035, 0.03, 0.06) if spec.get("who") == "dias" else (0.10, 0.008, 0.012), sash=(0.02, 0.02, 0.025), trouser=(0.022, 0.026, 0.045)), deck(*spec["lead"]), spec.get("lead_turn", 0), ship.body, "sword" if spec.get("sword") else None)
    s = spec.get("sighted", 0.5) * frames / fps
    lt = spec.get("lead_turn", 0)
    leader.play([(0, "look_out", 0.4, None, lt), (s, "point", 0.6, None, lt + spec.get("lead_swing", 0))], fps)
    cols = [((0.20, 0.16, 0.10), (0.18, 0.02, 0.015)), ((0.05, 0.09, 0.12), (0.2, 0.12, 0.04)), ((0.16, 0.05, 0.03), (0.05, 0.05, 0.05)), ((0.24, 0.21, 0.16), (0.03, 0.08, 0.1))]
    for i, (x, y, turn, act) in enumerate(spec["crew"]):
        a = A.Actor("sailor" if i % 4 else "marine", B, wear(*cols[i % 4], hair=(0.05, 0.03, 0.015) if i % 2 else None), deck(x, y), turn, ship.body, scale=1 - 0.03 * (i % 3))
        a.play([(0, act, 0.7, None, turn), (s + 0.12 * (i % 4), "cheer", 1.4, None, turn + spec.get("crew_swing", 0))], fps, seed=i * 0.37)
    if spec.get("lookout"):          # a man in the fore top
        rig = next(o for o in ship.model.children if "rigging" in o.name)
        ri = ship.body.matrix_world.inverted() @ rig.matrix_world
        rb = mathutils.bvhtree.BVHTree.FromPolygons([ri @ v.co for v in rig.data.vertices], [tuple(p.vertices) for p in rig.data.polygons])
        lx, ly = spec["lookout"]
        hits = [rb.ray_cast(V((lx + dx, ly + dy, 11.95)), V((0, 0, -1)))[0] for dx in (-0.15, 0, 0.15) for dy in (-0.1, 0, 0.1)]
        lz = float(np.median([h.z for h in hits if h]))
        print("deck lookout", lz)
        m = A.Actor("sailor", B, wear((0.30, 0.26, 0.19), (0.22, 0.02, 0.015), hair=(0.05, 0.03, 0.015)), (lx, ly, lz), 0, ship.body)
        m.play([(0, "look_out", 0.5, None, 18), (s * 0.5, "look_out", 0.5, None, -14), (s, "point", 1.0, None, -34)], fps)
    if spec.get("land"):
        coast(spec["land"], 1100, 70, haze=haze_of(spec.get("sky", "kloofendal_48d_partly_cloudy_puresky"), 0.75))
    if spec.get("gulls", True):
        gulls(8, (0, 8, 14), fps)
    cam = spec["camera"]
    c = camera(sc, cam["keys"], frames, fps, cam.get("lens", 26), 0.02, follow=None)
    piv = kit.empty("rig")
    TICKS.append(lambda f: setattr(piv, "location", ship.root.location + V((0, 0, ship.body.location.z * 0.6))))
    c.parent = piv
    return sc


def coast(at, width, height, seed=4, green=(0.035, 0.07, 0.03), haze=(0.40, 0.48, 0.55)):
    """A distant shoreline with hills, blue with haze."""
    m = kit.mat("coast", green, 0.95)
    sea.hazy(m, haze, 60, 1100, 0.8)
    back = -1 if at[1] < 0 else 1
    nz = mathutils.noise.noise
    vs, fs, n = [], [], 220
    for i in range(n + 1):
        x = (i / n - 0.5) * width
        h = max(0.5, height * (0.35 + 0.5 * nz(V((x * 0.006, seed, 0))) + 0.18 * nz(V((x * 0.03, seed, 2))))) * min(1, 6 * min(i, n - i) / n)
        vs += [(at[0] + x, at[1], -1), (at[0] + x, at[1] + 20 * back, h * 0.55), (at[0] + x, at[1] + 70 * back, h)]
    for i in range(n):
        a = 3 * i
        fs += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    me = bpy.data.meshes.new("coast")
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    me.materials.append(m)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("coast", me))


# ------------------------------------------------------ Constantinople, 1453
def city_wall(y, width, mat, height=9.0, towers=5, breach=None):
    rng = random.Random(3)
    step = width / (towers - 1)

    def merlons(x0, x1, yy, z):
        n = int((x1 - x0) / 1.5)
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            if not breach or abs(x - breach) > 4.2:
                block("merlon", (x, yy, z + 0.55), (0.85, 0.6, 1.1), mat, 0.05)
    for i in range(towers - 1):
        a, b = -width / 2 + i * step, -width / 2 + (i + 1) * step
        if breach is not None and a < breach < b:
            for x0, x1 in ((a, breach - 3.4), (breach + 3.4, b)):
                block("wall", ((x0 + x1) / 2, y, height / 2), (x1 - x0, 2.2, height), mat)
                merlons(x0, x1, y - 0.8, height)
            for k in range(70):   # the broken gap and its rubble
                r = rng.uniform(0.25, 1.0)
                d = rng.uniform(0, 1)
                o = block("rubble", (breach + rng.uniform(-4, 4), y - 2.5 - d * 5 + rng.uniform(0, 5), max(0.1, (1 - d) * 1.6 * rng.random())), (r * 1.3, r, r * 0.8), mat, 0.05)
                o.rotation_euler = [rng.uniform(0, 3) for _ in range(3)]
        else:
            block("wall", ((a + b) / 2, y, height / 2), (step, 2.2, height), mat)
            merlons(a, b, y - 0.8, height)
    for i in range(towers):
        x = -width / 2 + i * step
        kit.cyl("tower", (x, y - 1, (height + 4) / 2), 3.2, height + 4, mat, verts=8)
        for k in range(8):
            a = math.pi / 4 * (k + 0.5)
            o = block("merlon", (x + 2.8 * math.cos(a), y - 1 + 2.8 * math.sin(a), height + 4.5), (0.6, 1.1, 1.1), mat, 0.05)
            o.rotation_euler.z = a


def fireball():
    """Muzzle fire with a soft edge: bright yellow in the middle, orange and transparent at the rim."""
    m = bpy.data.materials.new("fireball")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    n, l = nt.nodes, nt.links
    lw, ns, mul, cr, em, tr, mx, out = (n.new("ShaderNode" + k) for k in ("LayerWeight", "TexNoise", "Math", "ValToRGB", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 3.0, 5
    mul.operation = "MULTIPLY_ADD"
    l.new(lw.outputs["Facing"], mul.inputs[0])
    mul.inputs[1].default_value = -1.5
    l.new(ns.outputs[0], mul.inputs[2])
    add = n.new("ShaderNodeMath")
    add.operation, add.use_clamp = "ADD", True
    l.new(mul.outputs[0], add.inputs[0])
    add.inputs[1].default_value = 0.45
    e = cr.color_ramp.elements
    e[0].color, e[1].color = (1, 0.16, 0.01, 1), (1, 0.72, 0.28, 1)
    l.new(add.outputs[0], cr.inputs[0])
    l.new(cr.outputs[0], em.inputs["Color"])
    em.inputs["Strength"].default_value = 9
    l.new(add.outputs[0], mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs[0])
    return m


def build_siege(spec, frames, ctx):
    fps, B = ctx["fps"], ctx["bundle"]
    sc = begin(frames, ctx, spec.get("sky", "kloppenheim_06_puresky"), 0.6, spec.get("turn", 60), ((-0.75, 0.35, -0.30), 3.4, (1, 0.62, 0.36)), 0.3)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 28), 0.05)
    H._ground((0, 0), 260)
    stone = re3.pbr("city_stone", "byzantine_stone_wall", 0.16, (0.36, 0.27, 0.18), 0.35)
    sea.hazy(stone, (0.42, 0.33, 0.26), 30, 260, 0.8)
    city_wall(46, 112, stone, 10, 6, breach=2)
    dome = kit.mat("dome", (0.10, 0.12, 0.13), 0.6)
    sea.hazy(dome, (0.42, 0.33, 0.26), 30, 260, 0.8)
    kit.sph("dome", (-14, 100, 20), 13, dome, scale=(1, 1, 0.62))       # the great church above the wall
    kit.box("base", (-14, 100, 10), (30, 26, 20), stone, 0.2)
    for x, r in ((-32, 6), (8, 5), (24, 4)):
        kit.sph("dome", (x, 98, 13), r, dome, scale=(1, 1, 0.8))
        kit.cyl("drum", (x, 98, 6.5), r, 13, stone, verts=20)
    rt = random.Random(8)
    for i in range(26):          # roofs of the city behind the wall
        h = rt.uniform(4, 9)
        block("roof", (-48 + i * 3.9, 62 + rt.uniform(0, 14), h / 2), (rt.uniform(3.5, 6), 5, h), stone, 0.05)
    K = H.Kit(B, "mughal", H.TEAL, (0.42, 0.13, 0.02), (0.62, 0.57, 0.47), (0.02, 0.09, 0.13), (0.25, 0.02, 0.015))
    gun = K.cannon()
    smoke, dust, flash = H._smoke_mat(), H.dust_mat(), fireball()
    crew = A.Crowd("ottoman", B, wear((0.02, 0.07, 0.05), (0.25, 0.05, 0.02), skin=A.OLIVE), "point")
    crew2 = A.Crowd("ottoman", B, wear((0.02, 0.07, 0.05), (0.25, 0.05, 0.02), skin=A.OLIVE), "cheer")
    for i, (x, t) in enumerate(((-7.5, 0.30), (-2.6, 0.06), (2.4, 0.5))):
        K.put(gun, (x, 0, 0), 0, 1.5)
        H._shot_fired((x, 2.7, 1.6), frames, t, smoke, flash, i)
        for dx in (-1.3, 1.35):
            (crew if dx < 0 else crew2).add((x + dx, -1.8 + 0.3 * dx, 0), 0, 0.5 if dx < 0 else 1.1, fps=fps)
    red = wear((0.17, 0.013, 0.002), (0.03, 0.05, 0.10), (0.62, 0.58, 0.5), (0.05, 0.06, 0.09), skin=A.OLIVE)
    green = wear((0.02, 0.075, 0.045), (0.3, 0.1, 0.02), (0.6, 0.55, 0.45), (0.14, 0.1, 0.06), skin=A.OLIVE)
    waves = [A.Crowd("janissary", B, red, "charge", "sabre"), A.Crowd("ottoman", B, green, "charge", "spear"), A.Crowd("janissary", B, red, "run", "flag")]
    rng = random.Random(5)
    for i in range(26):          # the second wave pours past the guns, close to the camera
        x = rng.choice((-5.0, -0.1, 4.7, 7.5)) + rng.uniform(-0.8, 0.8)
        waves[2 if i % 9 == 4 else rng.choice((0, 0, 1))].add((x, rng.uniform(-22, -3), 0), rng.uniform(-3, 3), rng.uniform(1.05, 1.3), fps=fps, scale=rng.uniform(0.95, 1.05))
    for i in range(spec.get("men", 90)):
        k = 2 if i % 15 == 0 else rng.choice((0, 0, 1))
        x, y = rng.uniform(-17, 21), rng.uniform(-9, 25)
        if y < 5 and min(abs(x + 7.5), abs(x + 2.6), abs(x - 2.4)) < 2.2:
            x += 14 if x > -3 else -9
        aim = math.degrees(math.atan2(-(2 - x) * 0.35, 46 - y))
        waves[k].add((x, y, 0), aim + rng.uniform(-4, 4), rng.uniform(0.95, 1.25), fps=fps, scale=rng.uniform(0.95, 1.05))
    drift((2, 41, 1), 18, dust, (2.5, 5), (7, 3, 6), (0.5, -0.4, 0.5), fps, 1)
    drift((0, 14, 0.3), 16, dust, (0.8, 1.8), (18, 12, 0.6), (0.7, 0.3, 0.1), fps, 2)
    fire_glow((-30, 60, 11), sc, fps)
    drift((-30, 62, 14), 12, H._smoke_mat((0.10, 0.09, 0.085), 0.5), (3, 7), (3, 2, 16), (0.8, 0, 1.2), fps, 3)
    drift((22, 66, 13), 12, H._smoke_mat((0.12, 0.105, 0.1), 0.5), (3, 7), (3, 2, 16), (0.8, 0, 1.2), fps, 4)
    return sc


def fire_glow(at, scene, fps, energy=9000, size=2.0):
    l = bpy.data.lights.new("fire", "POINT")
    l.color, l.shadow_soft_size = (1, 0.42, 0.12), size
    o = bpy.data.objects.new("fire", l)
    o.location = at
    scene.collection.objects.link(o)
    TICKS.append(lambda f: setattr(l, "energy", energy * (0.75 + 0.2 * math.sin(f * 1.9) + 0.15 * math.sin(f * 3.1 + 1))))


# ------------------------------------------------------------- the caravan
def camel_frames(mats, n=12):
    """A laden dromedary in a pacing walk (both legs of a side swing together), as n looping meshes."""
    out = []
    for i in range(n):
        w = 2 * math.pi * i / n
        bm = bmesh.new()
        E, L = re3.ell, re3.limb
        bob = 0.03 * math.sin(2 * w)
        E(bm, (0, -0.05, 1.52 + bob), (0.34, 0.80, 0.36))
        E(bm, (0, -0.55, 1.50 + bob), (0.30, 0.42, 0.33))
        E(bm, (0, 0.52, 1.47 + bob), (0.27, 0.36, 0.38))
        E(bm, (0, -0.05, 1.90 + bob), (0.17, 0.36, 0.27))
        nod = 0.05 * math.sin(w)
        neck = re3.rounded([(0, 0.70, 1.42 + bob), (0, 1.12, 1.27 + bob), (0, 1.40, 1.50 + bob), (0, 1.48 + nod, 1.95 + bob), (0, 1.56 + nod, 2.16 + bob)], 5)
        re3.tube(bm, neck, list(np.linspace(0.21, 0.092, len(neck))), 0, 12, False)
        h = V((0, 1.62 + nod, 2.20 + bob))
        E(bm, h, (0.095, 0.17, 0.105))
        E(bm, h + V((0, 0.21, -0.055)), (0.062, 0.15, 0.062))
        for sd in (-1, 1):
            E(bm, h + V((sd * 0.085, -0.10, 0.08)), (0.022, 0.03, 0.05))
            ph = w + (0 if sd > 0 else math.pi)
            for y0, front in ((0.50, True), (-0.62, False)):
                a = 17 * math.sin(ph + (0.35 if front else 0))
                lift = max(0, math.cos(ph + (0.35 if front else 0)))
                hip = V((sd * 0.19, y0, 1.38 + bob))
                k1 = hip + V((0, 0.66 * math.sin(R(a + (4 if front else 14 * lift))), -0.66 * math.cos(R(a))))
                bend = a - (30 if front else 38) * lift - (0 if front else 6)
                k2 = k1 + V((0, 0.62 * math.sin(R(bend)), -0.62 * math.cos(R(bend))))
                foot = V((k2.x, k2.y + 0.05, max(0.05, k2.z - 0.04)))
                L(bm, hip, k1, 0.13 if front else 0.17, 0.066, 0, 12)
                E(bm, k1, (0.075, 0.08, 0.085))
                L(bm, k1, foot, 0.056, 0.045, 0, 12)
                E(bm, foot, (0.095, 0.13, 0.055))
        L(bm, (0, -0.94, 1.62 + bob), (0.02, -1.06, 1.05 + bob), 0.035, 0.015, 0, 8)
        me = bpy.data.meshes.new("raw")
        bm.to_mesh(me)
        bm.free()
        body = re3.remeshed(me, 0.028, 5)

        def build(b2, body=body, bob=bob, w=w):
            re3.append_mesh(b2, body, 0)
            for v in b2.verts:       # woolly on the hump, crown and throat
                if v.co.z > 1.75 and v.co.y < 0.4 or (1.0 < v.co.y < 1.5 and v.co.z < 1.6):
                    v.co += v.normal * mathutils.noise.noise(v.co * 22) * 0.03
            sw = 0.03 * math.sin(w)
            re3.cube(b2, (0, -0.05, 1.86 + bob), (0.72, 1.0, 0.05), 1)
            for sd in (-1, 1):
                re3.ell(b2, (sd * (0.50 + sw * sd), -0.05, 1.52 + bob), (0.20, 0.50, 0.30), mi=2, seg=20)
                re3.ell(b2, (sd * (0.42 + sw * sd), -0.05, 1.90 + bob), (0.17, 0.40, 0.17), mi=1 if sd > 0 else 2, seg=18)
                cx = sd * (0.50 + sw * sd)
                for y in (-0.28, 0.2):
                    k = math.sqrt(1 - ((y + 0.05) / 0.5) ** 2)
                    pts = [(cx + 0.21 * k * math.cos(q), y, 1.52 + bob + 0.31 * k * math.sin(q)) for q in (2 * math.pi * j / 24 for j in range(24))]
                    re3.tube(b2, pts, 0.014, 3, 6)
            re3.tube(b2, [(0, 1.80, 2.13 + bob), (0.02, 1.9, 1.6), (0.02, 2.4, 1.15)], 0.012, 3, 6, False)
        out.append(re3.mesh_from("camel", build, mats))
    return out


def dunes(scene, seed=3, haze=(0.78, 0.52, 0.32)):
    sand = re3.pbr("dune", "aerial_sand", 0.10, (0.50, 0.29, 0.13), 0.7)
    sea.hazy(sand, haze, 40, 420, 0.92)
    nz = mathutils.noise.noise
    vs, nx, ny = [], 200, 200

    def height(x, y):
        far = min(1, max(0, (abs(y - 6) - 5) / 30))
        ridge = 1 - abs(nz(V((x * 0.018 + 0.4 * nz(V((x * 0.02, y * 0.02, 7))), y * 0.030, seed))))
        return far * (ridge ** 2 * 11 - 4.5) + 0.12 * nz(V((x * 0.2, y * 0.25, 1))) + 0.012 * math.sin(y * 5 + 2 * nz(V((x * 0.3, y * 0.3, 0))))
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * 260, j / ny * 240 - 40
            vs.append((x, y, height(x, y)))
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new("dunes")
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    me.materials.append(sand)
    scene.collection.objects.link(bpy.data.objects.new("dunes", me))
    return height


def build_caravan(spec, frames, ctx):
    fps, B = ctx["fps"], ctx["bundle"]
    sc = begin(frames, ctx, "qwantani_sunset_puresky", 0.75, 180, ((0.75, -0.45, -0.22), 4.2, (1, 0.60, 0.30)), 0.15)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 32), 0.03)
    ground = dunes(sc)
    hide = re3.noisy("camel_hide", (0.23, 0.135, 0.065), (0.36, 0.23, 0.12), 5, 0.85, bump=0.35, fine=60)
    mats = [hide, re3.pbr("camel_cloth", "denim_fabric", 2.2, (0.22, 0.02, 0.015), 0.95), re3.pbr("camel_sack", "hessian_230", 2.0, (0.30, 0.2, 0.1), 0.5),
            re3.noisy("camel_rope", (0.15, 0.1, 0.05), (0.25, 0.17, 0.1), 40, 0.9)]
    meshes = camel_frames(mats)
    walk = [A.Crowd("arab", B, wear(c, s, t, skin=A.OLIVE), "walk") for c, s, t in
            (((0.42, 0.36, 0.27), (0.12, 0.03, 0.02), (0.55, 0.5, 0.42)), ((0.05, 0.07, 0.12), (0.3, 0.14, 0.04), (0.35, 0.04, 0.03)))]
    n, rate = spec.get("camels", 7), 0.62
    v = 1.42 * 0.9
    turn = -90       # walking toward +X
    for i in range(n):
        x0, y0 = 5.5 - i * 4.9, 6 + 0.5 * math.sin(i * 2.2)
        o = bpy.data.objects.new("camel", meshes[0])
        sc.collection.objects.link(o)

        def tick(f, o=o, x0=x0, y0=y0, i=i):
            t = (f - 1) / fps
            x = x0 + v * t
            o.data = meshes[int((t * rate * 1.35 + i * 0.29) * 12) % 12]
            o.location = (x, y0, ground(x, y0))
            o.rotation_euler = (0, 0, R(turn))
        TICKS.append(tick)
        if i % 2 == 0:
            p = walk[(i // 2) % 2].add((x0 + 2.55, y0 - 0.1, 0), turn, 0.9, fps=fps)
            TICKS.append(lambda f, p=p, y0=y0: setattr(p.location, "z", ground(p.location.x, y0)))
    drift((-4, 6, 0.0), 20, H.dust_mat(), (0.5, 1.2), (16, 2, 0.3), (0.9, 0, 0.05), fps, 7)
    return sc


# ----------------------------------------------------------- spice market
def sack_open(at, r, spice, cloth, seed=0):
    """An open sack with the mouth rolled down and a heap of spice."""
    bm = bmesh.new()
    prof = [(0.75, 0), (1.0, 0.12), (1.06, 0.45), (0.98, 0.8), (0.94, 0.95), (1.05, 1.0), (1.08, 0.93), (0.98, 0.9)]
    nn = 32
    rows = [[bm.verts.new((r * q * math.cos(a) * (1 + 0.03 * math.sin(5 * a + seed)), r * q * math.sin(a) * (1 + 0.03 * math.sin(4 * a + seed)), h * r * 1.5))
             for a in (2 * math.pi * k / nn for k in range(nn))] for q, h in prof]
    for a, b in zip(rows, rows[1:]):
        for k in range(nn):
            bm.faces.new((a[k], a[(k + 1) % nn], b[(k + 1) % nn], b[k])).smooth = True
    me = bpy.data.meshes.new("sack")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(cloth)
    o = bpy.data.objects.new("sack", me)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    h = kit.sph("heap", (at[0], at[1], at[2] + r * 1.33), r * 0.95, spice, scale=(1, 1, 0.42))
    return o, h


def house(at, size, mat, turn=0, seed=0, awning=None):
    rng = random.Random(seed)
    root = kit.empty("house")
    root.location, root.rotation_euler = at, (0, 0, R(turn))
    w, d, h = size
    block("walls", (0, d / 2, h / 2), (w, d, h), mat, 0.04, root)
    block("parapet", (0, d / 2, h + 0.12), (w + 0.2, d + 0.2, 0.28), mat, 0.04, root)
    dark = bpy.data.materials.get("opening") or kit.mat("opening", (0.012, 0.009, 0.007), 0.9)
    wood = bpy.data.materials.get("shutter") or re3.pbr("shutter", "brown_planks_05", 1.0, bright=0.6)
    dx = rng.uniform(-w * 0.2, w * 0.2)
    block("door", (dx, -0.01, 1.15), (1.2, 0.12, 2.3), dark, 0.01, root)
    kit.cyl("arch", (dx, -0.01, 2.3), 0.6, 0.12, dark, parent=root, verts=24).rotation_euler = (R(90), 0, 0)
    for x in np.arange(-w / 2 + 1, w / 2 - 0.5, 2.0):
        if h > 4.4:
            block("window", (x, -0.01, 4.1), (0.75, 0.12, 1.1), dark, 0.01, root)
            for sd in (-1, 1):
                block("leaf", (x + sd * 0.56, -0.08, 4.1), (0.36, 0.05, 1.12), wood, 0.01, root)
    if awning:
        o = block("awning", (dx, -0.9, 2.9), (2.9, 1.9, 0.04), awning, 0.01, root)
        o.rotation_euler.x = R(16)
        for sd in (-1, 1):
            kit.cyl("post", (dx + sd * 1.35, -1.75, 1.32), 0.035, 2.64, wood, parent=root, verts=8)


def build_market(spec, frames, ctx):
    """An Arab trader sells pepper to a European merchant, who cannot believe the price."""
    fps, B = ctx["fps"], ctx["bundle"]
    sc = begin(frames, ctx, "qwantani_late_afternoon_puresky", 0.7, 90, ((0.65, 0.55, -0.55), 3.8, (1, 0.78, 0.52)), 0.3)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 34), 0.02, focus=cam.get("focus"), fstop=1.4)
    kit_floor = re3.pbr("street", "cobblestone_floor_04", 0.35, (0.30, 0.22, 0.14), 0.4)
    H.props.floor(kit_floor, size=80)
    walls = [re3.pbr(f"plaster{i}", a, 0.3, c, 0.55) for i, (a, c) in enumerate((("clay_plaster", (0.46, 0.33, 0.2)), ("plastered_wall_02", (0.55, 0.45, 0.33)), ("worn_plaster_wall", (0.42, 0.25, 0.14))))]
    aw = [re3.pbr("awning_red", "denim_fabric", 1.0, (0.28, 0.03, 0.015), 0.9), re3.pbr("awning_blue", "denim_fabric", 1.0, (0.03, 0.10, 0.16), 0.9)]
    for i, (x, y, w, h, t) in enumerate(((-7.5, 7, 6, 6.2, 0), (-1.2, 8.5, 6, 5, 0), (5, 7.2, 6, 6.6, 0), (-8.0, 5.5, 7, 5.4, 78), (8.3, 6, 7, 5.6, -78), (1.5, 17, 9, 9, 0),
                                          (5.2, -7.5, 6.5, 6.4, 216), (-1.5, -9.5, 6.5, 5.2, 180), (10.5, -2.2, 7, 5.8, 255))):
        house((x, y, 0), (w, 5, h), walls[i % 3], t, i, aw[i % 2] if i < 3 else None)
    table = sea.asset("WoodenTable_01", (0, 1.15, 0), 0, 1.45)
    cloth = re3.pbr("sackcloth", "hessian_230", 2.5, (0.36, 0.25, 0.13), 0.4)
    spices = [re3.noisy("pepper", (0.010, 0.007, 0.005), (0.055, 0.035, 0.022), 55, 0.8, bump=1.2), re3.noisy("turmeric", (0.45, 0.20, 0.01), (0.62, 0.30, 0.02), 40, 0.9, bump=0.5),
              re3.noisy("cinnamon", (0.13, 0.045, 0.015), (0.25, 0.09, 0.03), 45, 0.9, bump=0.9)]
    for i, (x, y, r, s) in enumerate(((-1.55, 0.35, 0.33, 0), (-0.85, 0.15, 0.27, 2), (1.5, 0.45, 0.33, 0), (0.95, 0.18, 0.25, 1), (-1.9, 1.15, 0.36, 1), (2.0, 1.25, 0.36, 2))):
        sack_open((x, y, 0), r, spices[s], cloth, i)
    brass = re3.noisy("brass_s", (0.4, 0.24, 0.07), (0.62, 0.4, 0.13), 20, 0.3, 1.0, 0.1)
    top = 0.80
    kit.cyl("post", (0.45, 1.2, top + 0.32), 0.014, 0.64, brass, verts=12)
    beam = kit.empty("beam")
    beam.location = (0.45, 1.2, top + 0.62)
    kit.cyl("bar", (0, 0, 0), 0.009, 0.62, brass, parent=beam, verts=8).rotation_euler = (0, R(90), 0)
    pans = []
    for sd in (-1, 1):
        p = kit.empty("pan")
        kit.sph("dish", (0, 0, -0.36), 0.12, brass, parent=p, scale=(1, 1, 0.22))
        for a in range(3):
            q = V((0.11 * math.cos(a * 2.09), 0.11 * math.sin(a * 2.09), -0.35))
            kit.curve_obj("chain", [V((0, 0, 0)), q], 0.0025, brass).parent = p
        if sd < 0:
            kit.sph("load", (0, 0, -0.345), 0.08, spices[0], parent=p, scale=(1, 1, 0.6))
        pans.append((p, sd))

    def tick(f):
        a = 9 * math.sin(f / fps * 2.4) * math.exp(-((f / fps) % 5) * 0.35)
        beam.rotation_euler = (0, R(a), 0)
        for p, sd in pans:
            p.location = beam.location + V((sd * 0.30 * math.cos(R(a)), 0, -sd * 0.30 * math.sin(R(a))))
    TICKS.append(tick)
    sea.asset("brass_pot_01", (-0.55, 1.2, top), 20, 1.0)
    sea.asset("wicker_basket_01", (-0.15, 1.05, top), 10, 1.0)
    dur = frames / fps
    seller = A.Actor("arab", B, wear((0.045, 0.09, 0.10), (0.36, 0.14, 0.03), (0.62, 0.57, 0.48), skin=A.OLIVE), (-0.25, 2.05, 0), 180)
    seller.play([(0, "talk", 0.5, None, 178), (dur * 0.42, dict(arm={"R": 58, "L": 22}, elbow={"R": 62, "L": 75}, out={"R": 6, "L": 10}, grip={"R": 5, "L": 40}, nod=-5, bend=1, leg=2), 0.5, None, 176),
                 (dur * 0.72, dict(arm={"R": 42, "L": 42}, elbow={"R": 95, "L": 95}, roll=62, out=6, nod=-8, look=-8), 0.5, None, 180)], fps)
    shock = dict(arm={"R": 105, "L": 60}, elbow={"R": 118, "L": 85}, out={"R": 6, "L": 26}, bend=-7, nod=-12, grip={"R": 5, "L": 5}, leg={"R": -12, "L": 12}, knee=8)
    buyer = A.Actor("euro_merchant", B, wear((0.09, 0.018, 0.05), (0.03, 0.03, 0.03)), (0.55, -0.55, 0), 8)
    buyer.play([(0, "talk", 0.6, None, 12), (dur * 0.42, "idle", 0.5, None, 12), (dur * 0.55, shock, 0.5, None, 26), (dur * 0.78, "talk", 1.3, None, 6)], fps, 0.4)
    street = [A.Crowd("arab", B, wear((0.42, 0.36, 0.27), (0.12, 0.03, 0.02), skin=A.OLIVE), "walk"), A.Crowd("ottoman", B, wear((0.20, 0.03, 0.02), (0.05, 0.1, 0.12), skin=A.OLIVE), "walk"),
              A.Crowd("sailor", B, wear((0.15, 0.13, 0.09), (0.2, 0.03, 0.02)), "walk", "sack")]
    for i, (x, y, t) in enumerate(((-6, 5.2, -92), (7, 5.6, 88), (-3, 6.1, -88), (4.2, 4.7, 93), (-1, 13, 170), (3.2, 15, 178), (4.4, -4.6, 60), (2.2, -6.2, -110))):
        street[i % 3].add((x, y, 0), t, 0.85 + 0.05 * i, fps=fps)
    drift((0, 6, 0.2), 8, H.dust_mat(), (0.8, 1.6), (6, 3, 1.2), (0.2, 0, 0.04), fps, 3)
    return sc


# ------------------------------------------------------- Prince Henry's cape
def build_cape(spec, frames, ctx):
    """Prince Henry watches his ships from the cliffs; later the same cliff at dusk, empty."""
    fps, B = ctx["fps"], ctx["bundle"]
    cut = kit.key_frac(frames, spec.get("dusk", 0.70))
    sc = begin(frames, ctx, "kloofendal_48d_partly_cloudy_puresky", 0.75, 200, None, 0.1)
    s = bpy.data.lights.new("sun", "SUN")
    s.angle = R(1)
    so = bpy.data.objects.new("sun", s)
    sc.collection.objects.link(so)
    sea.ocean(size=260, wave=1.5, wind=10, fps=fps, haze=haze_of("kloofendal_48d_partly_cloudy_puresky", 0.75), far=(160, 1100))
    rock = re3.pbr("cliff", "rock_face_03", 0.14, (0.30, 0.22, 0.15), 0.4)
    nz = mathutils.noise.noise
    vs, nx, ny = [], 150, 110
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, v = (i / nx - 0.5) * 90, j / ny
            edge = 3.0 + 2.2 * nz(V((x * 0.12, 0, 3))) - 0.012 * x * x
            if v < 0.55:                      # the headland
                y, z = edge - (0.55 - v) / 0.55 * 42, 24 + 0.35 * nz(V((x * 0.3, v * 14, 1))) - 0.6 * max(0, v / 0.55 - 0.9) * 10 * 0.3
            else:                             # the face, stepped and broken
                k = (v - 0.55) / 0.45
                z = 24 - k * 28
                y = edge + 5 * k + 2.2 * nz(V((x * 0.18, z * 0.12, 5))) + 1.1 * nz(V((x * 0.5, z * 0.6, 8)))
            vs.append((x, y, z))
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new("cliff")
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    me.materials.append(rock)
    cliff = bpy.data.objects.new("cliff", me)
    sc.collection.objects.link(cliff)
    bvh = mathutils.bvhtree.BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    top = lambda x, y: (bvh.ray_cast(V((x, y, 60)), V((0, 0, -1)))[0] or V((x, y, 24))).z
    prince = A.Actor("prince", B, wear((0.018, 0.017, 0.022), (0.22, 0.12, 0.03), cap=(0.015, 0.014, 0.018)), (0, 0.6, top(0, 0.6)), 0)
    aide = A.Actor("captain", B, wear((0.12, 0.015, 0.015), (0.03, 0.03, 0.03), trouser=(0.022, 0.026, 0.045)), (-0.9, 1.7, top(-0.9, 1.7)), -20)
    dur = frames / fps
    prince.play([(0, "idle", 0.3, None, 4), (dur * 0.24, "point", 0.4, None, -38)], fps)
    aide.play([(0, "look_out", 0.4, None, -20)], fps)
    for i, (x, y) in enumerate(((4, 66), (26, 92), (46, 78))):
        sea.Ship("carrack", (x, y), -8, 3.4, rock=1, fps=fps, cross=(0.42, 0.015, 0.01), seed=i * 1.9)
    gulls(8, (4, 22, 26), fps)
    dusk = bpy.data.images.load(re3.hdri("qwantani_sunset_puresky"))
    env = next(n for n in sc.world.node_tree.nodes if n.type == "TEX_ENVIRONMENT")
    day = env.image

    def tick(f):
        late = f >= cut
        env.image = dusk if late else day
        s.energy, s.color = (1.3, (1, 0.42, 0.18)) if late else (3.4, (1, 0.86, 0.68))
        so.rotation_euler = V((-0.5, -0.8, -0.12) if late else (-0.6, 0.35, -0.5)).to_track_quat("-Z", "Y").to_euler()
        for a in (prince, aide):
            a.obj.hide_render = late
    TICKS.append(tick)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 28), 0.03)
    return sc


# ---------------------------------------------------------------- Calicut
def hut(at, turn, thatch, wall, w=4.6, d=3.6):
    root = kit.empty("hut")
    root.location, root.rotation_euler = at, (0, 0, R(turn))
    block("walls", (0, 0, 0.95), (w, d, 1.9), wall, 0.03, root)
    block("door", (0, -d / 2 - 0.01, 0.85), (0.9, 0.08, 1.7), bpy.data.materials.get("opening") or kit.mat("opening", (0.012, 0.009, 0.007), 0.9), 0.01, root)
    W, D, z0, z1 = w / 2 + 0.75, d / 2 + 0.85, 1.55, 3.5
    me = bpy.data.meshes.new("thatch")
    me.from_pydata([(-W, -D, z0), (W, -D, z0), (W, D, z0), (-W, D, z0), (-w * 0.24, 0, z1), (w * 0.24, 0, z1)], [], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)])
    me.materials.append(thatch)
    o = bpy.data.objects.new("thatch", me)
    o.parent = root
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness, s.offset = 0.22, 1
    bpy.context.scene.collection.objects.link(o)


def build_landing(spec, frames, ctx):
    """Longboats row in from the anchored fleet to a palm beach where the people of Calicut watch."""
    fps, B = ctx["fps"], ctx["bundle"]
    sc = begin(frames, ctx, "kloofendal_43d_clear_puresky", 0.8, 130, ((0.55, -0.45, -0.62), 3.8, (1, 0.88, 0.68)), 0.15)
    o = sea.ocean(size=240, wave=0.55, wind=7, fps=fps, color=(0.012, 0.085, 0.085), foam=0.12, haze=haze_of("kloofendal_43d_clear_puresky", 0.8))
    bch = sea.beach(170, 60, 0.075, -3.0)
    bch.rotation_euler.z = R(180)      # sand rises toward -Y; the sea is to +Y
    bvh = mathutils.bvhtree.BVHTree.FromPolygons([V((-v.co.x, -v.co.y, v.co.z)) for v in bch.data.vertices], [tuple(p.vertices) for p in bch.data.polygons])
    z = lambda x, y: (bvh.ray_cast(V((x, y, 30)), V((0, 0, -1)))[0] or V((x, y, 0))).z
    print("deck shore", [(y, round(z(0, y), 2)) for y in range(-14, 14, 2)])
    for i, (x, y, t) in enumerate(((-24, 74, 60), (10, 92, 75), (42, 84, 55))):
        sea.Ship("carrack", (x, y), t, 0, rock=0.7, fps=fps, cross=(0.42, 0.015, 0.01), seed=i * 2.1, wake=False)
    wood = re3.pbr("boat_wood", "weathered_brown_planks", 0.6, bright=0.8)
    rate, v = 0.5, spec.get("boat_speed", 1.7)
    cols = [((0.20, 0.16, 0.10), (0.18, 0.02, 0.015)), ((0.05, 0.09, 0.12), (0.2, 0.12, 0.04)), ((0.16, 0.05, 0.03), (0.05, 0.05, 0.05))]
    row = [A.Crowd("sailor", B, wear(*c), "row") for c in cols]
    for bi, (x, y) in enumerate(spec.get("boats", ((0.3, 15.5), (5.2, 22)))):
        boat = sea.longboat((x, y, 0), 180, wood)        # bow toward the beach (-Y)
        ph = bi * 0.23

        def tick(f, boat=boat, x=x, y=y, ph=ph):
            t = (f - 1) / fps
            boat.location = (x, y - v * t + 0.10 * math.sin(2 * math.pi * (t * rate + ph)), 0.02 + 0.06 * math.sin(t * 1.6 + ph * 9))
            boat.rotation_euler = (R(1.6 * math.sin(t * 1.6 + ph * 9)), R(2.2 * math.sin(t * 1.1 + ph * 5)), R(180))
        TICKS.append(tick)
        for k, yy in enumerate((-2.0, -0.9, 0.2)):
            for sd in (-1, 1):     # rowers sit facing astern; hips on the thwart
                p = row[(k + sd + bi) % 3].add((sd * 0.36, yy, 0.45 - 0.89), 180, rate, 0, boat, 1.0, ph, fps)
                sea.oar(boat, (sd * 0.80, yy - 0.55, 0.72), sd, fps, rate, wood, ph)
        who = A.Actor("captain" if bi == 0 else "marine", B, wear((0.10, 0.008, 0.012), (0.02, 0.02, 0.025), trouser=(0.022, 0.026, 0.045)), (0, 2.0, 0.12), 0, boat)
        who.play([(0, "look_out" if bi == 0 else "idle", 0.4, None, 0), (frames / fps * 0.55, "point" if bi == 0 else "idle", 0.4, None, 0)], fps)
        if bi == 0:
            fl = A.Actor("marine", B, wear((0.16, 0.05, 0.03), (0.42, 0.40, 0.36)), (0.1, -2.75, 0.10), 0, boat, "flag")
            fl.play([(0, "march_spear", 0.0001, None, 0)], fps, 0.0)
    for i, (x, y, h, l, t) in enumerate(((-7.5, -13, 9.5, 2.2, 20), (-10, -10, 7.5, 2.6, 60), (8.5, -14, 10, 2.4, 160), (11.5, -11, 8, 2.8, 120), (-15, -15, 9, 1.5, 0), (17, -16, 9, 1.8, 190),
                                          (-21, -11, 8, 2.4, 80), (24, -12, 9, 2, 100), (-4.6, -20, 10, 1.4, 40), (5.6, -21, 9, 1.5, 150))):
        sea.palm((x, y, z(x, y) - 0.1), h, l, t, i, 1, fps)
    folk = [A.Crowd(k, B, wear(c, s, skin=A.BROWN), a) for k, c, s, a in
            (("malabar", (0.55, 0.50, 0.40), (0.35, 0.04, 0.02), "look_out"), ("malabar", (0.36, 0.05, 0.03), (0.5, 0.42, 0.2), "talk"), ("nayar", (0.50, 0.46, 0.38), (0.4, 0.2, 0.03), "idle"))]
    for i, (x, y, t, k) in enumerate(spec.get("folk", ((-1.95, -7.6, -14, 0), (-1.25, -8.4, -8, 1), (-2.9, -6.2, -20, 2), (1.45, -8.0, 14, 0), (2.1, -7.2, 20, 1), (3.3, -5.6, 18, 2), (-3.9, -4.6, -24, 0), (4.6, -4.4, 24, 1)))):
        folk[k].add((x, y, z(x, y)), t, 0.4 + 0.04 * i, fps=fps)
    runner = A.Crowd("malabar", B, wear((0.45, 0.30, 0.10), (0.3, 0.05, 0.02), skin=A.BROWN), "run")
    runner.add((-11, -7.4, z(-11, -7.4)), -82, 1.0, fps=fps, stop=3.2)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 30), 0.03)
    gulls(6, (4, 16, 10), fps)
    return sc


# ----------------------------------------------------------- the Zamorin
FOLD = dict(arm={"R": -4, "L": -8}, elbow={"R": 76, "L": 72}, roll=74, out=6)


def build_court(spec, frames, ctx):
    """The Zamorin of Calicut receives Vasco da Gama; Arab traders watch from the pillars, unhappy."""
    fps, B = ctx["fps"], ctx["bundle"]
    sc = begin(frames, ctx, "qwantani_late_afternoon_puresky", 0.55, 30, ((0.8, 0.35, -0.42), 4.5, (1, 0.74, 0.46)), 0.55)
    H.props.floor(re3.pbr("floor", "red_sandstone_tiles", 0.4, (0.16, 0.035, 0.02), 0.6, -0.2), size=60)
    wood = re3.pbr("teak", "dark_wooden_planks", 0.5, (0.13, 0.05, 0.02), 0.5)
    gold = re3.noisy("gilt", (0.45, 0.26, 0.06), (0.7, 0.45, 0.13), 20, 0.3, 1.0, 0.1)
    plaster = re3.pbr("palace_wall", "clay_plaster", 0.25, (0.50, 0.38, 0.24), 0.4)
    for x in (-3.4, 3.4):
        for y in (-3.6, 0, 3.6, 7.2):
            kit.cyl("pillar", (x, y, 2.0), 0.21, 4.0, wood, verts=24)
            for zz, r in ((0.12, 0.36), (0.32, 0.29), (3.5, 0.28), (3.72, 0.34)):
                kit.cyl("collar", (x, y, zz), r, 0.18, gold if 0.2 < zz < 3.6 else wood, verts=24)
        block("beam", (x, 2, 4.0), (0.4, 14, 0.34), wood)
    for y in np.arange(-4.5, 9.5, 0.75):
        block("rafter", (0, y, 4.3), (7.6, 0.13, 0.2), wood)
    block("ceiling", (0, 2.4, 4.46), (8, 15, 0.08), wood)
    block("back", (0, 9.6, 2.2), (14, 0.3, 4.6), plaster)
    silk = re3.pbr("silk", "denim_fabric", 1.5, (0.32, 0.02, 0.02), 0.95)
    block("dais", (0, 7.4, 0.2), (4.4, 2.8, 0.4), wood, 0.03)
    block("carpet", (0, 2.6, 0.012), (1.7, 7.2, 0.02), silk, 0.005)
    block("couch", (0, 7.8, 0.62), (1.7, 1.05, 0.42), gold, 0.05)
    block("cushion", (0, 7.8, 0.86), (1.6, 1.0, 0.13), silk, 0.06)
    block("bolster", (0, 8.35, 1.1), (1.5, 0.25, 0.5), silk, 0.1)
    for sd in (-1, 1):
        kit.cyl("post", (sd * 1.5, 8.5, 1.8), 0.04, 3.0, gold, verts=12)
    block("canopy", (0, 7.9, 3.32), (3.3, 1.6, 0.06), silk, 0.02)
    for x in np.arange(-1.6, 1.61, 0.2):
        kit.sph("tassel", (x, 7.1, 3.2), 0.045, gold, scale=(1, 1, 1.8))
    flame = kit.mat("flame", (1, 0.55, 0.16), 1, emit=22)
    lamps = []
    for x, y in ((-1.95, 6.0), (1.95, 6.0), (-2.5, 1.9), (2.5, 1.9)):     # standing brass oil lamps
        kit.cyl("stem", (x, y, 0.6), 0.03, 1.2, gold, verts=12)
        for zz, r in ((0.05, 0.17), (1.0, 0.16), (1.2, 0.11)):
            kit.cyl("tray", (x, y, zz), r, 0.035, gold, verts=24)
        for a in range(5):
            q = kit.sph("flame", (x + 0.13 * math.cos(a * 1.257), y + 0.13 * math.sin(a * 1.257), 1.06), 0.016, flame, scale=(1, 1, 2.6))
            lamps.append((q, a))
        fire_glow((x, y, 1.45), sc, fps, 45, 0.15)
    TICKS.append(lambda f: [setattr(q, "scale", (1, 1, 2.4 + 0.7 * math.sin(f * 2.3 + a))) for q, a in lamps] and None)
    yard = re3.pbr("yard_wall", "coral_stone_wall", 0.3, (0.40, 0.29, 0.19), 0.4)
    for at, size in (((-3, -11, 2.2), (30, 0.6, 4.4)), ((-12, -2, 2.2), (0.6, 18, 4.4))):
        block("yard", at, size, yard, 0.05)
    for i, (x, y, h, l, t) in enumerate(((-7, -8.5, 8, 1.4, 30), (-9.5, -5, 9, 1.8, 80), (-4.2, -9.5, 7, 1.0, 10), (-10, -9, 8.5, 1, 200))):
        sea.palm((x, y, 0), h, l, t, i, 1, fps)
    fill = bpy.data.lights.new("fill", "AREA")
    fill.energy, fill.size, fill.color = 130, 2.0, (1, 0.8, 0.58)
    fo = bpy.data.objects.new("fill", fill)
    fo.location, fo.rotation_euler = (0.6, 1.8, 2.6), V((-3.3, -3.1, -1.1)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(fo)
    zam = A.Actor("zamorin", B, wear((0.62, 0.52, 0.30), (0.42, 0.04, 0.03), skin=A.BROWN), (0, 7.55, 0.925 - 0.89 + 0.02), 180)
    dur = frames / fps
    w = dur * 0.36
    sit = A.ACTIONS["sit"](0)
    act = spec.get("act", "welcome")
    refuse = {**sit, "arm": {"R": 96, "L": 24}, "elbow": {"R": 62, "L": 55}, "out": {"R": 34, "L": 8}, "roll": {"R": 0, "L": 14}, "grip": {"R": 2, "L": 60}, "bend": 0, "nod": -2, "look": -14}
    zam.play([(0, "sit", 0.4, None, 180), (dur * 0.12, refuse, 0.4, None, 180), (dur * 0.30, {**refuse, "look": 16}, 0.4, None, 180), (dur * 0.42, {**refuse, "look": -12}, 0.4, None, 180), (dur * 0.7, {**refuse, "look": 0, "nod": 6}, 0.4, None, 180)] if act == "refuse" else
             [(0, "sit", 0.4, None, 180), (dur * 0.5, {**sit, "bend": 9, "nod": -4, "look": -14}, 0.4, None, 180)] if act == "demand" else
             [(0, "sit", 0.4, None, 180), (dur * 0.45, {**sit, "arm": {"R": 62, "L": 28}, "elbow": {"R": 38, "L": 48}, "out": {"R": 26, "L": 9}, "grip": {"R": 4, "L": 30}, "nod": 8}, 0.4, None, 180)], fps, sink=False)
    gama = A.Actor("captain", B, wear((0.03, 0.05, 0.035) if spec.get("who") == "cabral" else (0.10, 0.008, 0.012), (0.02, 0.02, 0.025), trouser=(0.022, 0.026, 0.045)), (0.1, 2.3, 0) if act == "welcome" else (-0.25, 5.1, 0), 0)
    if act == "demand":        # he points at the Arab traders by the pillars
        gama.play([(0, "talk", 1.0, None, 0), (dur * 0.30, "point", 0.7, None, 156)], fps)
    elif act == "refuse":      # and storms out
        gama.play([(0, "talk", 1.1, None, 0), (dur * 0.34, "idle", 0.4, None, 6), (dur * 0.46, "walk", 1.1, (0.35, 1.4), None)], fps)
    else:
        gama.play([(0, "walk", 1.0, (-0.25, 5.1), None), (w, "bow", 0.5, None, 0), (dur * 0.72, "talk", 0.6, None, 0)], fps)
    for i, (x, y) in enumerate(((-0.75, -2.6), (0.75, -2.9))):
        m = A.Actor("marine", B, wear((0.16, 0.05, 0.03), (0.05, 0.05, 0.05)), (x, y, 0), 0)
        m.play([(0, "walk", 1.0, (x, y + 2.6), None), (w, "idle", 0.4, None, 0)], fps, i * 0.3)
    guard = A.Crowd("nayar", B, wear((0.52, 0.47, 0.38), (0.40, 0.04, 0.02), skin=A.BROWN), "march_spear", "spear", 1)
    for x, y, t in ((-2.45, 5.0, -90), (2.45, 5.0, 90), (-2.45, 3.3, -90), (2.45, 3.3, 90)):
        guard.add((x, y, 0), t, 0, 0, phase=0, fps=fps)
    att = A.Crowd("malabar", B, wear((0.55, 0.50, 0.40), (0.45, 0.30, 0.05), skin=A.BROWN), "idle")
    for x in (-1.6, 1.6):
        att.add((x, 8.3, 0.4), 180, 0.4, 0, fps=fps)
    grim = dict(**FOLD, nod=6, leg={"R": 4, "L": -4}, knee=3, grip=35)
    for i, (x, y, t, c) in enumerate(((-2.75, -0.7, -32, (0.05, 0.08, 0.10)), (-3.0, -1.75, -28, (0.42, 0.36, 0.27)), (-2.05, -1.6, -18, (0.16, 0.05, 0.03)))):
        a = A.Actor("arab", B, wear(c, (0.30, 0.12, 0.03), skin=A.OLIVE), (x, y, 0), t)
        a.play([(0, grim, 0.4, None, t), (dur * (0.55 + 0.1 * i), {**grim, "look": (40, -34, 30)[i], "nod": 10}, 0.4, None, t)], fps, i)
    cam = spec["camera"]
    camera(sc, cam["keys"], frames, fps, cam.get("lens", 28), 0.015)
    return sc


BUILDERS = {"voyage": build_voyage, "deck": build_deck, "siege": build_siege, "caravan": build_caravan, "market": build_market, "cape": build_cape,
            "landing": build_landing, "court": build_court}
