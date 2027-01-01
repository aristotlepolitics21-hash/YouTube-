import math, random, bpy, bmesh
from mathutils import Vector as V, Matrix as M, noise
from geo import *
from stage import *
import model as T
from timeline import loc, SHOTS

def ease(t, a=0.0, b=1.0):
    u = max(0., min(1., (t - a) / (b - a))) if b != a else float(t >= a); return u * u * (3 - 2 * u)
def soft(t, a, b):                       # gentler at the ends, near-linear in the middle: for camera moves
    u = max(0., min(1., (t - a) / (b - a))); return .6 * u + .4 * u * u * (3 - 2 * u)
def mix(a, b, u): return V(a).lerp(V(b), u)
def L(text, at, on, off=None, sub=None, dx=90, dy=-90, size=1.0): return dict(kind="label", text=text, sub=sub, at=at, on=on, off=off, dx=dx, dy=dy, size=size)

def studio(cx=-5, scale=1.0, floor=-4.0, power=1.0):
    p = Part("floor"); m = plain("floor", (.018, .021, .027), .28)
    p.verts([(cx - 300, -200, floor), (cx + 200, -200, floor), (cx + 200, 200, floor), (cx - 300, 200, floor)], [(0, 1, 2, 3)], m); p.done()
    k = scale * scale * power
    area((cx + 9 * scale, -13 * scale, 11 * scale), (cx, 0, 0), 2600 * k, 8 * scale, (1, .94, .86))
    area((cx - 14 * scale, -9 * scale, 4 * scale), (cx, 0, 0), 900 * k, 6 * scale, (.55, .75, 1))
    area((cx + 2 * scale, 12 * scale, 7 * scale), (cx, 0, 1), 2400 * k, 7 * scale, (.50, .72, 1))
def section_lights(cx=-5, k=1.0):
    area((cx - 1, -16, 9), (cx, 0, 0), 2700 * k, 7, (1, .93, .84)); area((cx + 13, -10, 2), (cx + 5, 0, 0), 1000 * k, 4, (.65, .8, 1))
    area((cx - 15, -14, 3), (cx - 11, 0, 0), 1300 * k, 5, (1, .85, .7))

class Rig:
    """The machine with everything that moves exposed as simple setters."""
    def __init__(s, m, parts="head fill bulk drive screw thrust shield rings erector backup", rings=12, cut=True, cars=3, adv0=0.0, skin=None, a0=-125, a1=115, screw_cut=True, tail=True):
        s.m = m; s.root = empty("tbm"); ps = parts.split(); s.world = empty("world"); s.grp = {}
        if "head" in ps: s.head = s.grp["head"] = T.cutterhead(m, s.root)
        if "fill" in ps: s.fill = T.chamber_fill(m, s.root)
        if "bulk" in ps: s.grp["bulk"] = T.bulkhead(m, s.root)
        if "drive" in ps: s.grp["drive"], s.gear, s.pins = T.drive(m, s.root)
        if "screw" in ps: s.grp["screw"], s._screw = T.screw(m, s.root, screw_cut)
        if "thrust" in ps: s.grp["thrust"], s.stroke = T.thrust(m, s.root); s.stroke(0)
        if "shield" in ps: s.grp["shield"] = T.shield(m, s.root, a0 if cut else 0, a1 if cut else 360, skin, tail)
        if "rings" in ps:
            for i in range(rings):
                x = T.X0 - T.RING * i - adv0
                if cut: T.cut_ring(m, s.world, x, a0, a1, 90 + (i % 2) * 24)
                else: T.ring(m, s.world, x, 90 + (i % 2) * 24)
        if "erector" in ps: s.grp["erector"], s.erot, s.arm = T.erector(m, s.root)
        if "backup" in ps: s.grp["backup"], s._belt = T.backup(m, s.root, cars); s._belt(0)
        if "screw" in ps: s._screw(0)
    def spin(s, deg):
        s.head.rotation_euler[0] = R(deg)
        if hasattr(s, "gear"):
            s.gear.rotation_euler[0] = R(deg)
            for p in s.pins: p.rotation_euler[0] = -R(deg) * 1.49 / .215
    def advance(s, a, stroke=True):       # machine stays put; the ground and finished rings slide back
        s.world.location.x = -a
        for v in SCROLL: v.outputs[0].default_value = a
        if stroke: s.stroke(a)
    def muck(s, d): s._screw(d); hasattr(s, "_belt") and s._belt(d * 1.6)

class Sliced:
    """True cross-section: re-cuts a (rotating) mesh on the y=0 plane every frame and caps the cut."""
    def __init__(s, root, capmat):
        s.obs = []
        for o in [c for c in root.children_recursive if c.type == "MESH"] + ([root] if root.type == "MESH" else []):
            b = bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world if o.parent is None else M()); o.data.materials.append(capmat); s.obs.append((o, b, len(o.data.materials) - 1))
    def cut(s, deg=0, y=0.0):
        for o, b, cap in s.obs:
            t = b.copy(); t.transform(M.Rotation(R(deg), 4, "X"))
            r = bmesh.ops.bisect_plane(t, geom=t.verts[:] + t.edges[:] + t.faces[:], plane_co=(0, y, 0), plane_no=(0, -1, 0), clear_outer=True)
            ed = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            f = bmesh.ops.holes_fill(t, edges=ed, sides=0)["faces"]
            for x in f: x.material_index = cap; x.smooth = False
            t.to_mesh(o.data); t.free(); o.data.update()

def people(name, at, turn=0, scale=1.0, _c={}):
    with bpy.data.libraries.load("build/people.blend", link=False) as (a, b): b.objects = [name]
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = (0, 0, R(turn)); o.scale = (scale,) * 3; o.hide_render = False; return o

def lumps(m, n, mat, r=(.10, .24), seed=1):
    rnd = random.Random(seed); pr = []; out = []
    for k in range(6):
        t = Part("lp"); t.sph((0, 0, 0), 1, mat, 3, (1, .9, .8), .9, k + seed); o = t.done(); pr.append(o.data); bpy.data.objects.remove(o)
    for i in range(n):
        o = bpy.data.objects.new("lp", pr[i % 6]); bpy.context.scene.collection.objects.link(o); q = rnd.uniform(*r); o.scale = (q,) * 3
        o.rotation_euler = [rnd.uniform(0, 6) for _ in range(3)]; out.append(o)
    return out, rnd

def city(m, top=15.0):
    """Night street above the tunnel, with the buried services that must not move."""
    rnd = random.Random(12); b = Part("city"); wallm = [concrete("w%d" % i, c) for i, c in enumerate(((.20, .17, .15), (.16, .17, .19), (.24, .20, .16)))]
    win = [glow("win%d" % i, c, s) for i, (c, s) in enumerate((((1, .72, .38), 2.6), ((1, .83, .55), 1.5), ((.55, .7, 1), .8)))]; off = plain("winoff", (.02, .025, .035), .15)
    road = plain("road", (.035, .036, .04), .55); pave = concrete("pave", (.20, .20, .20))
    b.box((0, 4.5, top + .06), (260, 7, .12), road, None, 0); b.box((0, .6, top + .11), (260, 1.2, .22), pave, None, 0); b.box((0, 9, top + .11), (260, 2, .22), pave, None, 0)
    for i in range(-20, 21): b.box((i * 5, 4.5, top + .125), (2, .12, .01), plain("ln", (.7, .7, .65)) if i == -20 else bpy.data.materials["ln"], None, 0)
    x = -95
    while x < 95:
        w = rnd.uniform(7, 13); h = rnd.choice([9, 12, 15, 18, 24]); dd = rnd.uniform(9, 12); wm = rnd.choice(wallm); y0 = 10
        b.box((x + w / 2, y0 + dd / 2, top + h / 2), (w - .15, dd, h), wm, None, .04); b.box((x + w / 2, y0 + dd / 2, top + h + .15), (w + .1, dd + .3, .3), pave, None, .03)
        nx = int(w // 1.9)
        for fl in range(int(h // 3)):
            for k in range(nx):
                lit = rnd.random(); mt = off if lit < .58 else win[0] if lit < .82 else win[1] if lit < .94 else win[2]
                b.box((x + w * (k + .5) / nx, y0 - .01, top + fl * 3 + 1.7), (1.0, .08, 1.6), mt, None, 0)
        b.box((x + w / 2, 5 + 7.5, top - 1.6), (w - .4, 5, 3.2), wm, None, 0)
        x += w
    lp = []
    for i in range(-6, 7):
        x = i * 13 + 3; b.cyl((x, 1.0, top), (x, 1.0, top + 6), .06, m["dark"], seg=10); b.cyl((x, 1.0, top + 6), (x, 2.2, top + 6.2), .05, m["dark"], seg=10); b.box((x, 2.3, top + 6.15), (.3, .7, .1), m["lamp"], None, 0)
        if abs(i) < 5: point((x, 2.3, top + 5.9), 420, (1, .74, .42), .2)
    brick = paint("brick", (.26, .09, .05), .8, .6)
    b.done()
    s = Part("svc"); s.cyl((-130, 0, top - 2.0), (130, 0, top - 2.0), .28, m["blue"], seg=24); s.cyl((-130, 0, top - 3.1), (130, 0, top - 3.1), .18, m["yellow"], seg=24)
    s.cyl((-130, .1, top - 1.2), (130, .1, top - 1.2), .10, m["rubber"], seg=14)
    for i in range(-9, 10): s.cyl((i * 13 - .1, 0, top - 2.0), (i * 13 + .1, 0, top - 2.0), .36, m["navy"], seg=24)
    sew = Part("sewer"); sew.sector(.85, 1.1, 0, 360, -130, 130, brick, 40); so = sew.done(); so.location = (0, 0, top - 5.6); s.done()

# =================================================================== SHOTS
def s01a(m, cam, d):
    r = Rig(m, "head"); p = Part("rim"); p.sector(3.47, 3.535, 0, 360, -9, -.8, m["white"], 120); p.done(r.root)
    bk = Part("bk"); bk.cyl((-1.9, 0, 0), (-1.8, 0, 0), 3.45, m["navy"], seg=100); bk.done()
    area((3.5, -7, 6), (0, 0, 0), 1100, 2.5, (1, .80, .55)); area((3, 7, -3), (0, 0, 0), 650, 3, (.35, .6, 1)); area((7, 0, 7), (0, 0, 0), 260, 2, (1, 1, 1))
    ls, rnd = lumps(m, 70, m["muck"], (.03, .15), 3); seeds = [(rnd.uniform(.25, 1.1), rnd.uniform(-3.3, 3.3), rnd.uniform(-1, 3.4), rnd.uniform(0, 3), rnd.uniform(1.6, 3)) for _ in ls]
    def up(t):
        r.spin(-20 + 14 * t); u = soft(t, 0, d)
        aim(cam, mix((17, -5.5, -1.6), (6.0, -2.4, .35), u), mix((0, 0, 0), (0, -.15, .2), u), 32)
        for o, (x, y, z, ph, per) in zip(ls, seeds):
            q = ((t + ph) % per); o.location = (x + .25 * q, y, z - 2.4 * q * q * .8); o.rotation_euler[1] = q * 3
    return up, []
def s01b(m, cam, d):
    r = Rig(m, "head fill bulk drive screw thrust shield rings erector backup", rings=22, cars=4); g_ = T.ground(m, -130, 130, 15, -14); city(m); section_lights(-6, 1.1)
    area((10, -30, 22), (0, 4, 10), 9000, 14, (.6, .72, 1)); area((-45, -26, 6), (-40, 0, 6), 3500, 10, (1, .8, .6)); area((45, -26, 6), (40, 0, 6), 3000, 10, (1, .8, .6))
    def up(t):
        r.spin(12 * t); r.advance(.05 * t); r.muck(.5 * t); u = ease(t, 0, d * .92)
        aim(cam, mix((-14, -34, 24), (6, -20, 1.5), u), mix((-6, 4, 17.5), (-2.5, 0, .5), u), 30)
    a = loc("s01b", 7.2)
    return up, [L("Water main", (-4, 0, 13.0), loc("s01b", 9.8), loc("s01b", 12.6), dx=120, dy=-60), L("Brick sewer", (3, 0, 9.6), loc("s01b", 10.3), loc("s01b", 12.9), dx=130, dy=40),
                L("Soft, wet ground", (5.5, 0, 1.0), loc("s01b", 13.4), d - .1, dx=70, dy=-120)]
def s01c(m, cam, d):
    T.ground(m, -24, 20, 12, -9, face_x=2.0); area((-7, -13, 6), (0, 0, 0), 3600, 5, (1, .85, .65)); area((9, -14, 6), (4, 0, 2), 1900, 6, (.6, .78, 1)); area((-9, -3, 1), (1, 1, 0), 420, 2, (1, .85, .65))
    ls, rnd = lumps(m, 190, m["muck"], (.08, .42), 5); S = []
    for i, o in enumerate(ls):
        roof = i % 3 == 0; a = rnd.uniform(-70, 85); r = rnd.uniform(0, 3.3)
        if roof: p = V((rnd.uniform(-4.5, 1.8), 3.3 * math.cos(R(rnd.uniform(50, 88))), 0)); p.z = math.sqrt(max(0, 3.5**2 - p.y**2)) + .15
        else: p = V((2.05, max(.1, r * math.cos(R(a))), r * math.sin(R(a))))
        S.append((p, rnd.uniform(.2, d * .85) * (.45 + .55 * rnd.random()), rnd.uniform(.2, 1.9) * (0 if roof else -1), rnd.uniform(-1.5, 1.5)))
    def up(t):
        for o, (p, t0, vx, w) in zip(ls, S):
            q = max(0, t - t0); g9 = 4.9; yy = p.y * (1 - .62 * min(1, q / 1.1)); fl = -math.sqrt(max(.1, 3.5**2 - min(yy, 3.3)**2)) + .12 + .75 * max(0, 1 - abs(p.x + .2) / 3.5) * min(1, t / d) * (.3 + abs(w) / 1.6)
            z = p.z - .5 * g9 * q * q; hit = z < fl; tq = math.sqrt(2 * max(0, p.z - fl) / g9) if hit else q
            o.location = (p.x + vx * tq, yy, max(z, fl)); o.rotation_euler[0] = w * 2 * tq
            o.hide_render = False if q > 0 else (p.x > 1.9)
        aim(cam, mix((-5.0, -14.5, 2.2), (-3.4, -11.5, .9), soft(t, 0, d)), mix((-.6, 0, .4), (.2, 0, -.1), soft(t, 0, d)), 29)
    return up, [L("Unsupported face", (2.0, .3, 1.2), .5, 4.6, sub="What happens without a shield", dx=120, dy=-110)]

def s02a(m, cam, d):
    r = Rig(m, "head shield bulk", cut=False); studio(-5, 1.0, -3.56); k = Part("cradle")
    for x in (-2.6, -5, -7.6): k.sector(3.56, 3.9, -115, -65, x - .25, x + .25, m["navy"], 12, .02)
    k.done(); people("worker_stand", (1.6, -4.0, -3.56), 25); people("worker_panel", (-4.3, -5.0, -3.56), 200)
    def up(t):
        r.spin(12 * t); a = R(-58 + 40 * soft(t, 0, d)); R_ = 16.5 - 2.0 * soft(t, 0, d)
        aim(cam, (-4 + R_ * math.cos(a), R_ * math.sin(a), -.9 + 1.6 * soft(t, 0, d)), (-3.4, 0, -.45), 30)
    return up, [dict(kind="title", on=.3, off=loc("s02a", 3.35)), L("1.73 m person, to scale", (1.6, -4.0, -1.75), loc("s02a", 3.9), d - .1, dx=100, dy=-110, size=.85)]
def s02b(m, cam, d):
    r = Rig(m, "head shield bulk screw backup", cut=False, cars=20); studio(-10, 1.0, -3.56, .8)
    for i in range(1, 8): area((-10 - i * 20, -13, 9), (-10 - i * 20, 0, 0), 1700, 7, (1, .94, .86)); area((-i * 20, 12, 7), (-i * 20, 0, 0), 900, 7, (.5, .72, 1))
    area((12, -12, 7), (0, 0, 0), 1700, 5, (1, .95, .88))
    for x in (-18, -40): people("worker_stand", (x, -4.2, -3.56), 10 + x)
    def up(t):
        r.spin(12 * t); u = ease(t, d * .28, d * .98); aim(cam, mix((11, -15, 1.5), (-122, -22, 4.5), u), mix((-1, 0, 0), (-139, 0, 0), u * .97 + .0), 30 - 2 * u)
    return up, [dict(kind="dim", a=(0.2, 0, 3.54), b=(0.2, 0, -3.54), text="7.08 m", on=.25, off=d * .42), dict(kind="counter", text="LENGTH", unit="m", fmt="{:.0f}", fn=lambda t: 148 * ease(t, d * .28, d * .95), on=d * .30, off=d + 1)]
def s02c(m, cam, d):
    r = Rig(m, rings=14); T.ground(m, -60, 30, 20, -14); section_lights(-6)
    def up(t): r.spin(12 * t); r.advance(.06 * t); r.muck(.5 * t); u = soft(t, 0, d); aim(cam, mix((6, -17, 4.5), (-2, -18.5, 3.2), u), mix((-5, 0, .2), (-7, 0, .1), u), 29)
    return up, [L("1  DIG", (.1, -1.5, 2.6), loc("s02c", 14.1), d - .05, dx=90, dy=-110, size=1.25), L("2  HOLD", (-1.3, -2.9, -1.0), loc("s02c", 15.25), d - .05, dx=130, dy=150, size=1.25), L("3  BUILD", (-13, 1.5, 2.7), loc("s02c", 16.9), d - .05, dx=-60, dy=-140, size=1.25)]

EXP = dict(head=(11.5, 0, 0), fill=(9.2, 0, 0), bulk=(7.0, 0, 0), drive=(4.2, 0, 0), thrust=(-1.0, 0, 0), erector=(-5.6, 0, 0), screw=(0.5, -7.2, -2.2), shield=(-14.5, 0, 0))
def _explode(m, cam, d, sid):
    r = Rig(m, "head fill bulk drive screw thrust shield erector", cut=False); r.grp["fill"] = r.fill; r.stroke(.9); r.fill.data.materials[0] = m["paste"]
    studio(-5, 1.6, -5.2, .75); area((14, -12, 6), (8, 0, 0), 1200, 5, (1, .95, .9)); area((-22, -12, 6), (-18, 0, 0), 1300, 6, (1, .9, .8))
    off = {"head": 0, "fill": .25, "bulk": .35, "drive": .6, "screw": .8, "thrust": 1.0, "erector": 1.1, "shield": .15}
    g0 = SHOTS["s03a"]["start"]; s0 = SHOTS[sid]["start"] - g0
    def up(t):
        T_ = t + s0; r.spin(9 * T_); r.muck(.35 * T_); r.erot.rotation_euler[0] = R(40 + 8 * T_)
        for k, v in EXP.items():
            u = ease(T_, .5 + off[k], 3.0 + off[k]); r.grp[k].location = (V(v) * u) + (T.A if k == "screw" else V())
        if sid == "s03a":
            u = ease(T_, .2, 4.2); w = ease(T_, 4.5, 12.4); a = mix((6, -19, 4.5), (20, -22, 6.5), u); a = a.lerp(V((17.5, -15, 3.2)), w); g1 = mix((-5, 0, 0), (1.5, 0, -.5), u).lerp(V((7.2, 0, .1)), w)
            aim(cam, a, g1, 30)
        else:
            u = soft(t, 0, d); w = ease(t, loc(sid, 18.0), d * .96); a = mix((9, -19, 3.5), (-2, -22, 3.2), ease(t, 0, loc(sid, 18.0))).lerp(V((-12, -27, 6.0)), w)
            aim(cam, a, mix((1.8, 0, -1.0), (-4.5, 0, -.6), ease(t, 0, loc(sid, 18.0))).lerp(V((-11.5, 0, -.3)), w), 30)
    if sid == "s03a":
        lb = [L("CUTTERHEAD", (11.5, -1.8, 3.0), loc(sid, 4.3), d, dx=70, dy=-90), L("EXCAVATION CHAMBER", (8.0, 0, 3.4), loc(sid, 6.6), d, sub="filled with soil in use", dx=-60, dy=-105), L("BULKHEAD", (5.1, -3.3, -.9), loc(sid, 10.2), d, dx=-120, dy=140)]
    else:
        lb = [L("MAIN DRIVE", (4.2 - 3.6, -1.3, 1.7), loc(sid, 12.2), loc(sid, 18.2), dx=60, dy=-130), L("SCREW CONVEYOR", (-5.5, -7.2, -2.9), loc(sid, 13.6), loc(sid, 21.5), dx=-90, dy=90),
              L("THRUST CYLINDERS", (-5.2, -1.3, 3.1), loc(sid, 15.8), loc(sid, 22.0), dx=-30, dy=-120), L("SEGMENT ERECTOR", (-12.2, -1.5, -1.2), loc(sid, 18.6), d + 1, dx=-50, dy=190), L("SHIELD", (-19, -2.2, 2.75), loc(sid, 21.4), d + 1, sub="steel tube around it all", dx=-40, dy=-95)]
    return up, lb
def s03a(m, cam, d): return _explode(m, cam, d, "s03a")
def s03b(m, cam, d): return _explode(m, cam, d, "s03b")

def _face_bits(m, n, seed, r=(.02, .10)):
    ls, rnd = lumps(m, n, m["muck"], r, seed); S = [(rnd.uniform(.9, 3.2), rnd.uniform(0, 360), rnd.uniform(0, 1.6), rnd.uniform(.8, 1.7), rnd.uniform(-.3, .9)) for _ in ls]
    def up(t, back=False):
        for o, (rr, a, ph, per, v) in zip(ls, S):
            q = (t + ph) % per; p = polar(rr, a, .12); o.location = (p.x + (-1.3 if back else .35) * q + .02, p.y + v * .3 * q, p.z - 2.2 * q * q); o.rotation_euler[0] = q * 5 + a
    return up
def s04a(m, cam, d):
    r = Rig(m, "head bulk shield", cut=False); bits = _face_bits(m, 120, 7); area((3, -5, 5), (0, -1, 1), 520, 1.6, (1, .86, .68)); area((3.5, 4, -2), (0, 0, 0), 300, 2, (.45, .7, 1)); area((7, -2, 1), (0, 0, 0), 140, 3)
    def up(t):
        r.spin(-36 + 12 * t); bits(t); u = soft(t, 0, d); aim(cam, mix((8.2, -3.6, .6), (2.5, -3.1, 2.2), u), mix((0, 0, 0), (-.05, -1.15, 1.35), u), 34, dof=(mix((8.2, -3.6, .6), (2.5, -3.1, 2.2), u) - mix((0, 0, 0), (0, -1.15, 1.35), u)).length, fstop=1.6)
    return up, [L("Scrapers", lambda t: polar(2.1, 90 - 36 + 12 * t + 11 + 60, .05), loc("s04a", 3.7), d, sub="peel away soft soil", dx=-150, dy=-110)]
def s04b(m, cam, d):
    r = Rig(m, "head bulk"); bits = _face_bits(m, 60, 8, (.015, .07)); area((2.6, -3.5, 4), (0, 0, 2), 260, 1.1, (1, .84, .64)); area((2.5, 2.5, 1), (0, 0, 2), 170, 1.2, (.45, .7, 1))
    def up(t):
        an = 84 + 12 * t; r.spin(an - 90); bits(t); u = soft(t, 0, d); tg = polar(1.95, 97, 0); a = mix((1.55, -1.75, 2.35), (1.25, -1.2, 2.25), u); aim(cam, a, tg, 34, dof=(a - tg).length, fstop=1.8)
    return up, [L("Disc cutters", lambda t: polar(1.95, 84 + 12 * t, .1), .25, d, sub="crack rock and boulders", dx=160, dy=-90)]
def s04c(m, cam, d):
    r = Rig(m, "head shield", cut=False); e = Part("earthface"); e.cyl((.28, 0, 0), (1.2, 0, 0), 3.52, m["ground"], seg=90); e.done()
    ls, rnd = lumps(m, 300, m["muck"], (.05, .20), 9); S = [(rnd.uniform(.9, 3.1), rnd.choice([30, 90, 150, 210, 270, 330]) + rnd.uniform(-17, 17), rnd.uniform(0, 1.5), rnd.uniform(.8, 1.5), rnd.uniform(.5, 1.5)) for _ in ls]
    p = Part("pile")
    for i in range(150):
        rn = random.Random(i); a = rn.uniform(-152, -28); p.sph(polar(rn.uniform(2.6, 3.35), a, rn.uniform(-2.3, -.9)), rn.uniform(.14, .34), m["muck"], 2, (1, 1, .8), .8, i)
    p.done(); area((-5.5, -2.0, 2.6), (-.5, 0, 0), 380, 2, (1, .88, .7)); area((-5.5, 2.4, .5), (-.5, 0, 0), 240, 2, (.55, .75, 1))
    def up(t):
        an = 12 * t + 8; r.spin(an); u = soft(t, 0, d); aim(cam, mix((-5.4, -1.5, .9), (-4.3, .5, .7), u), mix((-.3, 0, 0), (-.3, 0, -.25), u), 24)
        for o, (rr, a, ph, per, v) in zip(ls, S):
            q = (t + ph) % per; pp = polar(rr, a + 12 * (t - q) + 8, 0); o.location = (.15 - v * q, pp.y * .97, max(pp.z - 2.9 * q * q, -3.0)); o.rotation_euler[0] = q * 5 + a
    return up, [L("Openings", lambda t: polar(1.75, 12 * t + 8 + 180, .1), .3, d, sub="soil falls through into the chamber", dx=110, dy=-170)]
def s04d(m, cam, d):
    r = Rig(m, "head bulk drive"); area((-7, -4, 4), (-3, 0, 0), 520, 2, (1, .88, .7)); area((-4, 5, 2), (-2.7, 0, 0), 420, 2, (.45, .7, 1)); point((-2.75, 0, 0), 30, (1, .7, .4), .3)
    def up(t): r.spin(12 * t); u = soft(t, 0, d); aim(cam, mix((-8.2, -3.6, 1.8), (-4.9, -2.3, 2.2), u), mix((-2.7, 0, 0), (-2.8, -.35, 1.0), u), 34)
    return up, [L("Electric motors", polar(1.95, 126, -4.0), .2, d, dx=-130, dy=-120), L("Ring gear", polar(1.46, 144, -2.8), loc("s04d", 13.4), d, sub="turns the whole cutterhead", dx=190, dy=140)]
def s04e(m, cam, d):
    r = Rig(m, "head bulk shield", cut=False); studio(-3, .9, -3.56, .9); people("worker_stand", (2.6, -4.0, -3.56), 60); area((15, -7, 8), (0, 0, 0), 2300, 5, (1, .93, .84)); area((13, 9, 1), (0, 0, 0), 900, 4, (.5, .72, 1))
    def up(t): r.spin(12 * t); u = soft(t, 0, d); aim(cam, mix((12.5, -4.5, -1.6), (10.0, 1.5, -.4), u), (0, -.2, .0), 31)
    return up, [dict(kind="stat", text="≈ 2 rpm", sub="at full torque (9,800 kNm), shown at real speed", on=loc("s04e", 17.4), off=d - .1)]

def _slice_scene(m, paste=True):
    """Side section of the chamber: wheel and bulkhead stay whole, the skin and ground between them are cut away."""
    r = Rig(m, "head bulk drive"); T.shield(m, r.root, -90, 90, None, False); T.ground(m, -24, 26, 18, -13); a = Part("aux"); a.sector(3.02, 3.46, -90, 90, -3.2, -2.98, m["grey"], 50, .02)
    for ang in range(-80, 90, 20): a.cyl(polar(3.24, ang, -5.8), polar(3.24, ang, -3.2), .135, m["yellow"])
    a.done(); section_lights(-1, .8); area((-1.2, -9, .5), (-1.2, 0, 0), 420, 3, (1, .95, .9)); point((-1.3, -2.2, 2.0), 40); point((-1.3, -2.2, -1.5), 40)
    fo = bpy.data.objects.new("paste", bpy.data.meshes.new("paste")); bpy.context.scene.collection.objects.link(fo); fo.data.materials.append(m["paste"])
    def level(z, t=0):
        z = min(z, 3.44); b = bmesh.new(); x0, x1, rr = -1.83, -.74, 3.44; n = 40; a1 = math.asin(max(-1, min(1, z / rr))); pts = []
        for i in range(n + 1):
            a_ = -math.pi / 2 + (a1 + math.pi / 2) * i / n; pts.append((rr * math.cos(a_), rr * math.sin(a_)))
        vs = [[b.verts.new((x, .015, pts[0][1]))] + [b.verts.new((x, max(.015, y), zz)) for y, zz in pts] + [b.verts.new((x, .015, pts[-1][1]))] for x in (x0, x1)]
        for v0, v1 in zip(vs, vs[1:]):
            for i in range(len(v0)): j = (i + 1) % len(v0); b.faces.new((v0[i], v0[j], v1[j], v1[i]))
        b.faces.new(vs[0]); b.faces.new(vs[1][::-1]); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.002); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(fo.data); b.free()
    return r, level
def s05a(m, cam, d):
    r, level = _slice_scene(m); foam = plain("foam", (.88, .90, .92), .5); fl, rnd = lumps(m, 130, foam, (.03, .085), 21); S = [(rnd.choice([(.1, 2.9), (.1, 1.9), (.1, -1.9), (-1.8, 2.6), (-1.8, 1.3), (-1.8, -.2), (-1.8, -1.7), (.1, .6)]), rnd.uniform(0, 1.8), rnd.uniform(1, 1.9), rnd.uniform(-.35, .35), rnd.uniform(-.3, .3)) for _ in fl]
    so, rn2 = lumps(m, 70, m["muck"], (.07, .2), 22); S2 = [(rn2.uniform(-1.5, -.8), rn2.uniform(.1, .9), rn2.uniform(-.5, 3.1), rn2.uniform(0, 2), rn2.uniform(.9, 1.6)) for _ in so]
    tf = loc("s05a", 4.9)
    def up(t):
        r.spin(12 * t); lv = -2.2 + 5.64 * ease(t, .2, loc("s05a", 9.5)); level(lv)
        for o, ((x, z), ph, per, vy, vz) in zip(fl, S):
            q = (t + ph) % per; o.hide_render = t < tf or t - q < tf - .2; s_ = 1 if x > -1 else -1; o.location = (x + (.16 if x > -1 else .5) * q, (-.45 if x > -1 else -.12) + .05 * vy, z + vz * q - .15 * q * q)
        for o, (x, y, z, ph, per) in zip(so, S2):
            q = (t + ph) % per; zz = z - 2.4 * q * q; o.location = (x, y, zz); o.hide_render = zz < lv
        u = soft(t, 0, d); aim(cam, mix((-1.2, -14, 1.5), (-1.35, -9.0, .4), u), mix((-.7, 0, .2), (-1.1, 0, .2), u), 33)
    return up, [L("Excavation chamber", (-1.3, 0, 1.9), .8, loc("s05a", 4.6), dx=-200, dy=-90), L("Foam injection", (.14, -.4, 2.35), tf, d, sub="conditions the soil into a paste", dx=170, dy=-60)]
def s05b(m, cam, d):
    r, level = _slice_scene(m); level(3.44); tm = loc("s05b", 13.3); ar = []
    for z in (-2.7, -1.6, -.5, .6, 1.7, 2.75):
        ar.append(dict(kind="arrow", a=(3.1, 0, z), b=(.38, 0, z), col="blue", on=loc("s05b", 13.7), off=d + 9))
        ar.append(dict(kind="arrow", a=(-1.74, 0, z), b=(-.84, 0, z), col="amber", on=.5, off=d + 9, grow=(.5, tm + .6)))
    def up(t): r.spin(130 + 12 * t); u = soft(t, 0, d); aim(cam, mix((-1.35, -9.0, .4), (-.9, -11.6, .5), u), mix((-1.1, 0, .2), (.3, 0, .05), u), 33)
    return up, ar + [L("Chamber pressure", (-1.0, 0, 3.15), .7, d, dx=-230, dy=-50), L("Earth + water pressure", (2.2, 0, 3.0), loc("s05b", 13.7), d, dx=60, dy=-60), dict(kind="stat", text="BALANCED", sub="the tunnel face stays still", on=loc("s05b", 16.2), off=d - .1)]

def s06a(m, cam, d):
    r = Rig(m, rings=10, cars=2); T.ground(m, -50, 20, 18, -12); section_lights(-7, .9); area((-6, -7, -3), (-6, 0, -1), 300, 2, (1, .9, .8)); K = [(0, .55), (loc("s06a", 2.3), .55), (loc("s06a", 3.2), 1.9), (loc("s06a", 7.2), 1.9), (loc("s06a", 8.2), .14), (99, .14)]
    def sp(t):
        for (a, v), (b, w) in zip(K, K[1:]):
            if t <= b: return v + (w - v) * ease(t, a, b)
    acc = [0.]; 
    for i in range(3000): acc.append(acc[-1] + sp(i / 100) / 100)
    def press(t):
        p = .5; 
        for i in range(int(t * 50)): p += (-(sp(i / 50) - .55) * (.14 if sp(i / 50) > .55 else 1.0)) / 50; p = max(.18, min(.86, p))
        return p
    def up(t): r.spin(12 * t); r.advance(.04 * t); r.muck(acc[int(t * 100)]); u = soft(t, 0, d); aim(cam, mix((-5.0, -11.5, .2), (-6.6, -9.0, -.2), u), mix((-5.8, 0, -.6), (-6.8, 0, -.75), u), 31)
    return up, [L("Screw conveyor", lambda t: T.A.lerp(T.B, .42) + V((0, -.45, .1)), .4, loc("s06a", 2.2), dx=-120, dy=170), dict(kind="gauges", speed=lambda t: sp(t) / 2.1, press=press, on=loc("s06a", 1.9), off=d - .05)]
def s06b(m, cam, d):
    r = Rig(m, "bulk shield", cut=False); ls, rnd = lumps(m, 260, m["paste"], (.16, .42), 31); sens = m["sensor"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; base = sens.default_value
    for o in ls:
        y = rnd.uniform(-3.2, 3.2); o.location = (rnd.uniform(-1.8, .2), y, max(-math.sqrt(max(0, 3.35**2 - y * y)) + .1, -1.5 + rnd.uniform(-1.2, .0) + .25 * math.sin(y * 2)))
    h = Part("housings")
    for a in (90, 20, 160, 200, -20):
        c = polar(3.0, a, 0)
        for k in range(8): q = polar(.19, k * 45, 0); h.cyl((-1.85, c.y + q.y, c.z + q.z), (-1.755, c.y + q.y, c.z + q.z), .022, m["worn"], seg=6)
        h.cyl((-1.85, c.y, c.z), (-1.79, c.y, c.z), .25, m["steel"], seg=32, bev=.01)
    h.done(); area((3.2, -2.2, 2.6), (-1.8, 0, .6), 330, 1.5, (1, .88, .72)); area((3, 2.6, 0), (-1.8, 0, .5), 190, 1.5, (.45, .7, 1))
    def up(t): sens.default_value = base * (.55 + .45 * math.sin(t * 7)); u = soft(t, 0, d); aim(cam, mix((3.6, -1.9, 1.1), (1.7, -.9, 1.7), u), mix((-1.8, .3, .5), (-1.8, 1.35, 1.5), u), 28)
    return up, [L("Earth-pressure sensors", (-1.76, 2.82, 1.03), .25, d, dx=-330, dy=130)]
def s07a(m, cam, d):
    r = Rig(m, rings=14); T.ground(m, -60, 24, 18, -12); section_lights(-6)
    def up(t): a = 1.0 * ease(t, .6, d + 2) ; r.spin(12 * t); r.advance(a); r.muck(.6 * t); u = soft(t, 0, d); aim(cam, mix((-13, -14.5, 3.6), (-9.5, -12, 2.2), u) - V((a, 0, 0)), mix((-8.5, 0, 0), (-6.8, 0, 0), u) - V((a, 0, 0)), 30)
    return up, [L("Finished tunnel", lambda t: V((-11.5 - 1.0 * ease(t, .6, d + 2), 2.0, -2.35)), loc("s07a", 5.0), d, sub="the machine pushes against this", dx=-60, dy=170)]
def s07b(m, cam, d):
    r = Rig(m, rings=10, cars=1); T.ground(m, -50, 20, 18, -12); section_lights(-6, .8); r.erot.rotation_euler[0] = R(325); area((-8.5, -2.2, 2.8), (-6.5, 3, 0), 210, 1.2, (1, .9, .8)); area((-5.0, -1.5, 2.8), (-6, 3, 0), 120, 1.2, (.6, .8, 1))
    def up(t): a = .35 + 1.0 * ease(t, .2, d); r.spin(60 + 12 * t); r.advance(a); r.muck(.6 * t); u = soft(t, 0, d); q = V((a, 0, 0)); aim(cam, mix((-7.6, -.9, 2.1), (-6.5, -1.0, 1.9), u) - q, mix((-6.5, 3.2, 1.35), (-5.9, 3.2, 1.2), u) - q, 21)
    return up, [L("Hydraulic cylinder", lambda t: polar(3.12, 56.25, -5.3), .5, d, dx=-60, dy=190), L("Last concrete ring", lambda t: V((T.X0 - .35 - 1.0 * ease(t, .2, d) - .5, 3.05, .35)), loc("s07b", 9.0), d, dx=-60, dy=170)]
def s07c(m, cam, d):
    r = Rig(m, rings=12); T.ground(m, -60, 24, 18, -12); section_lights(-6)
    def up(t): a = 1.35 + .27 * ease(t, 0, loc("s07c", 15.9)); w = loc("s07c", 15.9); tt = t if t < w - .5 else w - .5 + .5 * ease(t, w - .5, w + .7); r.spin(12 * tt); r.advance(a); r.muck(.6 * tt); u = soft(t, 0, d); aim(cam, mix((-5, -14, 2.0), (-6.5, -11.5, 1.4), u), mix((-5.5, 0, 0), (-6.8, 0, 0), u), 30)
    return up, [dict(kind="dim", a=(T.X0 - .02, 0, 1.0), b=(T.X0 - 1.62, 0, 1.0), text="1.6 m: room for one ring", on=loc("s07c", 13.9), off=d)]

def _liner(m, r, placed):
    out = {}
    for a, sp, alt in placed:
        o = T.segment(m, sp, alt).done(r.root); o.location.x = T.X0 - .02; o.rotation_euler[0] = R(a); out[a] = o
    return out
CONTACT = .952                            # fraction of the 1.62 m stroke withdrawn when a shoe rests on the NEW ring
def _near(q, a, w=T.SEG / 2 + 2): return abs(((q - a + 180) % 360) - 180) < w

def s08a(m, cam, d):
    r = Rig(m, "head fill bulk drive thrust shield rings erector backup", rings=10, adv0=1.62, cars=2); T.ground(m, -50, 20, 18, -12); section_lights(-7, .95); area((-10.5, -4, 3.5), (-7, 1.5, -1), 330, 2, (1, .92, .85)); S = T.SEG
    done = [270, 270 + S]; tgt = 270 + 2 * S; _liner(m, r, [(a, S, i % 2) for i, a in enumerate(done)]); seg = _liner(m, r, [(tgt, S, 0)])[tgt]; t1, t2, t3 = loc("s08a", 4.3), loc("s08a", 9.4), loc("s08a", 10.9)
    def up(t):
        an = 270 + 2 * S * ease(t, t1 + .3, t2); out = ease(t, t2 - .1, t3); rad = -1.15 + 1.15 * out - .22 * ease(t, t1 - .6, t1 + .6) * (1 - ease(t, t2 - 1.2, t2)); seg.rotation_euler[0] = R(an); seg.location = V((T.X0 - .02, 0, 0)) + polar(rad, an)
        r.erot.rotation_euler[0] = R(270 - 70 * (1 - ease(t, .1, t1 - 1.6)) if t < t1 - 1.5 else an); r.arm.location = (0, rad - .55 * (1 - ease(t, t1 - 1.7, t1 - .7)), 0)
        r.stroke(1.62, lambda q: CONTACT if any(_near(q, a) for a in done) else (1 - (1 - CONTACT) * ease(t, t3, t3 + .5)) * ease(t, .2, 2.2) if _near(q, tgt) else 0)
        u = soft(t, 0, d); aim(cam, mix((-12.0, -6.6, 2.9), (-9.9, -6.0, 2.0), u), mix((-7.2, 0, -.9), (-7.0, .8, -.3), u), 27)
    return up, [dict(kind="note", text="Screw conveyor hidden for clarity", on=.3, off=d + 9), L("Erector", lambda t: V((T.XE + .6, -1.0, 1.55)), .5, loc("s08a", 3.2), dx=-150, dy=-110), L("Concrete segment", lambda t: seg.location + polar(3.12, math.degrees(seg.rotation_euler[0]) - 20, -1.1), loc("s08a", 5.0), d, sub="≈ 3 tonnes", dx=-210, dy=70)]
def s08b(m, cam, d):
    r = Rig(m, "head bulk drive thrust shield rings erector", rings=8, adv0=1.62); T.ground(m, -50, 20, 18, -12); section_lights(-7, .8); area((-9.5, -3.5, .5), (-7, 2, 1.5), 260, 1.4, (1, .92, .85)); S = T.SEG; done = [270, 270 + S, 270 + 2 * S]; tg = 270 + 3 * S - 360
    _liner(m, r, [(a, S, i % 2) for i, a in enumerate(done)]); seg = _liner(m, r, [(tg, S, 1)])[tg]; t1, t2 = .2, d - 1.0
    def up(t):
        ret = ease(t, t1, t1 + 1.6); out = ease(t, t1 + 1.5, t2); rad = -1.15 + 1.15 * out; an = tg - 34 * (1 - ease(t, 0, t1 + 1.9)); seg.rotation_euler[0] = R(an); seg.location = V((T.X0 - .02, 0, 0)) + polar(rad, an); r.erot.rotation_euler[0] = R(an); r.arm.location = (0, rad, 0)
        r.stroke(1.62, lambda q: CONTACT if any(_near(q, a) for a in done) else ret * (1 - (1 - CONTACT) * ease(t, t2, t2 + .5)) if _near(q, tg) else 0)
        u = soft(t, 0, d); aim(cam, mix((-10.6, -4.2, -.3), (-9.9, -3.6, -.1), u), (-6.7, 1.9, 1.1), 25)
    return up, [dict(kind="note", text="Screw conveyor hidden for clarity", on=-9, off=d + 9), L("These pull back", lambda t: polar(3.2, 78.75, -5.95), .5, d - 1.4, dx=110, dy=-110), L("These keep holding", polar(3.2, -11.25, -6.2), loc("s08b", 15.3), d, dx=150, dy=130)]
def s08c(m, cam, d):
    r = Rig(m, "thrust shield erector drive bulk", cut=False, tail=False); T.ring(m, r.world, T.X0 - 1.62, 114); T.ring(m, r.world, T.X0 - 3.22, 90); T.ring(m, r.world, T.X0 - 4.82, 114); T.ring(m, r.world, T.X0 - 6.42, 90); T.ring(m, r.world, T.X0 - 8.02, 114)
    S = T.SEG; _liner(m, r, [(90 + a, S, i % 2) for i, a in enumerate(T.SEG_ANG)]); key = _liner(m, r, [(90, T.KEY, 1)])[90]; key.data.materials[0] = concrete("keyc", (.72, .55, .33)); t1, t2 = loc("s08c", 19.3), loc("s08c", 21.6)
    point((-9, 1.0, .6), 150, (1, .88, .7), .4); point((-6.6, -1.2, -.5), 110, (.8, .9, 1), .4); point((-11, -1, 1.0), 90, (1, .8, .6), .4); r.erot.rotation_euler[0] = R(90 - 38)
    def up(t):
        u = ease(t, t1 - 1.0, t2); key.location = (T.X0 - .02 + 1.35 * (1 - u), 0, -.02 * (1 - u)); r.stroke(1.62, lambda q: 1 - (1 - CONTACT) * ease(t, t2, t2 + .5) if abs(q - 90) < 16 else CONTACT); r.arm.location = (0, -1.1, 0)
        w = soft(t, 0, d); aim(cam, mix((-10.6, .4, -1.2), (-9.3, .3, -.3), w), mix((-7.0, 0, 2.4), (-7.0, 0, 3.0), w), 24)
    return up, [L("Key segment", lambda t: key.location + V((-1.1, 0, 3.1)), loc("s08c", 19.3), d, sub="locks the ring", dx=190, dy=60)]

def _tail(m):
    r = Rig(m, "shield rings", rings=12, a0=-90, a1=90, adv0=0.0); T.ground(m, -40, 20, 14, -12); gr = T.grout_shell(m, r.root, -40, T.SHIELD_END - .01)
    area((-9, -6, 8), (-10, 0, 3.4), 700, 2.5, (1, .92, .82)); area((-13, -6, 3), (-10, 0, 3.4), 260, 2, (.6, .8, 1)); area((-8, -5, 1.5), (-9.5, 0, 3), 160, 2, (1, .85, .7)); return r, gr
def s09a(m, cam, d):
    r, gr = _tail(m)
    def up(t): r.advance(.02 * t, False); u = soft(t, 0, d); a = mix((-10.9, -2.5, 3.75), (-9.95, -1.45, 3.55), u); tg = mix((-9.7, 0, 3.42), (-9.62, 0, 3.43), u); aim(cam, a, tg, 36 + 20 * u, dof=(a - tg).length, fstop=4)
    return up, [L("Wire brush seals", (-9.69, 0, 3.43), loc("s09a", 1.6), d, dx=-60, dy=170), L("Grease", (-9.44, 0, 3.44), loc("s09a", 2.6), d, dx=120, dy=130), L("Shield tail", (-9.1, 0, 3.52), .4, d, dx=90, dy=-110)]
def s09b(m, cam, d):
    r, gr = _tail(m); t1 = loc("s09b", 5.7)
    def up(t): a = 1.7 * ease(t, t1 - .4, d + .6); r.advance(a, False); u = soft(t, 0, d); aim(cam, mix((-11.3, -3.4, 4.3), (-11.0, -3.9, 4.15), u) - V((a, 0, 0)), mix((-10.2, 0, 3.35), (-9.9, 0, 3.35), u) - V((a, 0, 0)), 34)
    return up, [L("Grout fills the gap", (-10.75, 0, 3.47), loc("s09b", 7.9), d, dx=-130, dy=-130), L("Concrete ring", lambda t: V((-12.2, 0, 3.25)), .5, d, dx=-20, dy=170), dict(kind="arrow", a=(-9.2, -.1, 3.85), b=(-7.6, -.1, 3.85), col="white", on=t1, off=loc("s09b", 8.0)), L("Ground", (-11.7, 0, 4.15), loc("s09b", 11.4), d, dx=90, dy=-60)]

def s10a(m, cam, d):
    r = Rig(m, rings=14); T.ground(m, -60, 24, 18, -12); section_lights(-6)
    def up(t): r.spin(12 * t); r.advance(.2 + .1 * t); r.muck(.7 * t); r.erot.rotation_euler[0] = R(20 * t); u = soft(t, 0, d); aim(cam, mix((4, -16, 3.2), (-5, -16.5, 3.0), u), mix((-4.5, 0, .1), (-6.5, 0, 0), u), 29)
    f = lambda t: loc("s10a", t); return up, [L("CUT", (.1, -1.6, 2.7), f(2.8), d, dx=90, dy=-120, size=1.3), L("BALANCE", (-1.3, -2.9, -1.0), f(3.55), d, dx=120, dy=170, size=1.3), L("PUSH", (-4.4, -2.5, 1.9), f(4.5), d, dx=-20, dy=-190, size=1.3), L("BUILD", lambda t: V((-8.8, 1.6, 2.6)), f(5.05), d, dx=-120, dy=-130, size=1.3)]
def s10b(m, cam, d):
    r = Rig(m, rings=26, cars=4, a0=-125, a1=100); T.ground(m, -80, 20, 18, -12); section_lights(-9, .8)
    for x in (-20, -28, -36): area((x, -10, 7), (x, 0, 0), 900, 4, (1, .9, .78))
    people("worker_panel", (-24.5, -2.35, -1.07), 180); people("worker_stand", (-33, -2.35, -1.07), 90)
    def up(t): r.spin(12 * t); r.muck(1.3 * t); u = ease(t, .1, d + .3); aim(cam, mix((-9.5, -7.2, 1.4), (-31.5, -6.6, 2.6), u), mix((-10.5, 0, .4), (-34.0, 0, .55), u), 28)
    return up, [L("Conveyor belt", lambda t: V((-15.5 - 1.3 * 1.6 * t, 0, 1.0)), loc("s10b", 8.5), d - 1.0, dx=-120, dy=-130)]
def s10c(m, cam, d):
    r = Rig(m, rings=20, cars=3); T.ground(m, -80, 30, 22, -14); section_lights(-6, 1.1); area((-28, -15, 7), (-26, 0, 0), 1400, 6, (1, .88, .74))
    def up(t): a = 1.6 * (t / d); r.spin(18 * t); r.advance(a); r.muck(.8 * t); u = soft(t, 0, d); aim(cam, mix((-3, -19, 3.5), (-6, -26, 5.5), u) - V((a, 0, 0)), mix((-7, 0, 0), (-10, 0, .5), u) - V((a, 0, 0)), 29)
    return up, []

def _tunnel(m, n, x0=0, lamps=True, track=True):
    w = empty("tw")
    for i in range(n): T.ring(m, w, x0 - i * T.RING, 90 + (i % 2) * 24)
    p = Part("trk"); xe = x0 - n * T.RING; md = (x0 + xe) / 2; ln = x0 - xe
    if track:
        p.box((md, 0, -2.75), (ln, 2.7, .5), m["conc2"], None, .0); p.box((md, -2.05, -1.9), (ln, 1.1, .9), m["conc"], None, .02)
        for s in (-1, 1): p.box((md, s * .7175, -2.42), (ln, .07, .15), m["steel"], None, 0)
        p.cyl((x0, -2.35, -1.0 + .2), (xe, -2.35, -.8), .02, m["steel"], seg=10)
        for z in (.2, .5, .8): p.cyl((x0, 2.95 - abs(z - .2) * .1, z), (xe, 2.95 - abs(z - .2) * .1, z), .045, m["rubber"], seg=10)
    for i in range(int(ln / 6.4)):
        x = x0 - 3.2 - i * 6.4; p.box((x, -2.45, 1.75), (1.3, .10, .14), m["lampc"], rx(-35), 0)
        if lamps: point((x, -2.2, 1.6), 75, (.82, .92, 1), .25)
    p.done(w); return w
def s11a(m, cam, d):
    _tunnel(m, 58, 4); people("worker_stand", (-52, -2.1, -1.45), 90); people("worker_panel", (-55, -2.0, -1.45), 120); t0, t1 = loc("s11a", 5.5), loc("s11a", 9.1)
    def up(t): u = soft(t, 0, d); x = 1 - 44 * u; aim(cam, (x, .55, -.9 + .5 * u), (x - 12, .0, -.35), 22)
    return up, [dict(kind="counter", text="ELLIE  ·  24 HOURS", unit="m", fmt="{:.0f}", fn=lambda t: 72 * ease(t, t0, t1), on=loc("s11a", 2.9), off=d + 1)]
def s11b(m, cam, d):
    r = Rig(m, "head shield bulk", cut=False); studio(-5, 1.2, -5.5, .7); gl = ghost("gh", (.15, .6, 1), .03); p = Part("path"); p.cyl((-60, 0, 0), (80, 0, 0), .035, glow("ln", (.1, .85, 1), 9), seg=12)
    for i in range(14): p.sector(3.60, 3.68, 0, 360, 4 + i * 4, 4.08 + i * 4, bpy.data.materials["ln"], 90)
    p.done()
    def up(t): u = soft(t, 0, d); dy = .55 * math.sin(t * .9) * (1 - ease(t, 2, d - 1)); r.root.location.y = dy; r.root.rotation_euler[2] = .05 * math.cos(t * .9) * (1 - ease(t, 2, d - 1)); r.spin(12 * t); aim(cam, mix((-20, -19, 8), (17, -19, 6.0), u), mix((-1, 0, 0), (1.5, 0, 0), u), 29)
    return up, [L("Planned line", (11.0, 0, 0), .5, d, dx=60, dy=-150), dict(kind="stat", text="± 50 mm", sub="Crossrail drive tolerance. Drift exaggerated here for clarity", on=loc("s11b", 13.6), off=d - .1)]

def s12a(m, cam, d):
    iron = steel("iron", (.16, .15, .15), .5, .6); wood = paint("wood", (.20, .11, .05), .7, .2); brick = paint("brk", (.28, .11, .06), .85, .5); p = Part("bshield"); W, H, D = .93, 6.6, 2.4
    for i in range(13):
        y = (i - 6) * W
        for x in (-.1, -D): p.box((x, y, 0), (.16, .10, H), iron)
        for z in (-H / 2 + .05, -H / 6, H / 6, H / 2): p.box((-D / 2, y, z), (D, .09, .10), iron)
    for z in (-H / 2, -H / 6, H / 6): p.box((-D / 2 - .2, 0, z), (D + .3, 12 * W, .07), wood, None, .01)
    p.box((-D / 2 - .1, 0, H / 2 + .1), (D + .5, 12 * W + .3, .12), iron); rnd = random.Random(5)
    for i in range(12):
        for c in range(3):
            for k in range(11):
                if (i + c * 2) % 5 == 1 and 4 < k < 8: continue
                p.box((.02, (i - 5.5) * W, -H / 2 + c * H / 3 + .22 + k * .19), (.07, W - .14, .17), wood, None, .008)
    # brick lining with the two arches, still rough at the working end
    for cy in (-2.9, 2.9):
        for a in range(0, 180, 6):
            for k in range(5): p.box(V((-D - .7 - k * .46, cy, -.1)) + V((0, 2.45 * math.cos(R(a + 3 * (k % 2))), 2.45 * math.sin(R(a + 3 * (k % 2))))), (.44, .32, .245), brick, rx(a + 3 * (k % 2)), .01)
        for s in (-1, 1): p.box((-D - 1.63, cy + s * 2.6, -1.7), (2.3, .55, 3.2), brick, None, .02)
    p.done(); so = Part("sw"); so.box((1.6, 0, 0), (3, 22, 14), m["ground"], None, 0); so.box((-6, 0, -H / 2 - .5), (16, 22, .9), m["ground"], None, 0); so.done()
    for i, c, t_ in ((2, 0, -90), (4, 1, -90), (6, 0, -90), (7, 1, -90), (8, 0, -90), (9, 1, -90), (10, 0, -90), (3, 2, -90), (8, 2, -90), (1, 1, -90)):
        people("miner_dig", (-.95, (i - 5.5) * W, -H / 2 + c * H / 3 + .04), 90 + rnd.uniform(-12, 12), .98); point((-1.6, (i - 5.5) * W + .25, -H / 2 + c * H / 3 + 1.85), 85, (1, .58, .22), .05)
    area((-15, -5, 4), (0, 1, 0), 2300, 3, (1, .76, .5)); area((-11, 9, 5), (0, 0, 0), 1100, 4, (.45, .6, 1))
    def up(t): u = soft(t, 0, d); aim(cam, mix((-17.0, -1.5, 1.2), (-7.6, 2.7, .0), u), mix((-1, .8, -.1), (-.5, 2.6, -.5), u), 27)
    return up, [dict(kind="stat", text="1825", sub="Marc Brunel's Thames Tunnel shield (simplified)", on=loc("s12a", 3.3), off=loc("s12a", 7.6))]
def s12b(m, cam, d):
    wd = bpy.data.materials.new("wd"); wd.use_nodes = True; nt = wd.node_tree; p_ = nt.nodes["Principled BSDF"]; c = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.35, 3, 3); nt.links.new(c.outputs["Object"], mp.inputs[0]); n_ = _noise_(nt, 2.2, mp.outputs[0]); cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.10, .045, .018, 1); cr.color_ramp.elements[1].color = (.42, .23, .10, 1); cr.color_ramp.elements[0].position = .32; cr.color_ramp.elements[1].position = .68; nt.links.new(n_, cr.inputs[0]); nt.links.new(cr.outputs[0], p_.inputs["Base Color"]); p_.inputs["Roughness"].default_value = .6
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .05; nt.links.new(n_, bp.inputs["Height"]); nt.links.new(bp.outputs[0], p_.inputs["Normal"])
    g_ = T.ground(m, -40, 20, 12.0, -12.0, mat=wd); g_.scale = (1, .8, .8) if False else (1, 1, 1); chalk = concrete("chalk", (.80, .77, .70)); flesh = plain("flesh", (.66, .47, .38), .28); flesh.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .35; shell = paint("shell", (.82, .78, .68), .35, .15)
    q = Part("lin"); q.sector(3.3, 3.53, -90, 90, -26, -4.2, chalk, 50); q.done()
    b = bmesh.new(); rows = []; N, K = 220, 40
    body = bpy.data.objects.new("worm", bpy.data.meshes.new("worm")); bpy.context.scene.collection.objects.link(body); body.data.materials.append(flesh)
    hd = empty("hd"); h = Part("shells")
    for s in (-1, 1):
        for k in range(16): a0 = k * 11.25; rr = 2.75 - .018 * (k - 8)**2; h.sector(.5 if k % 2 else .55, rr - (.0 if k % 2 else .06), s * 90 - 84 + a0 * .93, s * 90 - 84 + a0 * .93 + 10.4, -1.9 + .05 * abs(k - 8) * .5, -.35 - .03 * abs(k - 8), shell, 3, .04)
    h.sph((-.9, 0, 0), 1.5, flesh, 4, (.8, 1, 1)); h.done(hd); dust, rnd = lumps(m, 60, wd, (.04, .13), 41); S = [(rnd.uniform(.6, 3.1), rnd.uniform(-85, 85), rnd.uniform(0, 1.5), rnd.uniform(.8, 1.6)) for _ in dust]
    area((-4, -14, 9), (-4, 0, 0), 2300, 4, (1, .88, .7)); area((7, -10, -2), (0, 0, 0), 800, 4, (.5, .75, 1)); area((-20, -11, 5), (-14, 0, 0), 1100, 5, (1, .85, .65))
    def up(t):
        bb = bmesh.new(); rw = []
        for i in range(N + 1):
            x = -1.6 - i * .11; w = math.sin(i * .11 * 1.1 + t * 2.0) * .10; rr = (2.25 + w) * (1 if i > 6 else .55 + .075 * i) + .05 * math.sin(i * 1.9); oz = -.35 + .25 * math.sin(i * .035 + t * .5); rw.append([bb.verts.new((x, rr * math.cos(TAU * j / K) + .5, oz + rr * math.sin(TAU * j / K))) for j in range(K)])
        for u_, v_ in zip(rw, rw[1:]):
            for j in range(K): f = bb.faces.new((u_[j], u_[(j + 1) % K], v_[(j + 1) % K], v_[j])); f.smooth = True
        bmesh.ops.recalc_face_normals(bb, faces=bb.faces); bb.to_mesh(body.data); bb.free(); hd.rotation_euler[0] = R(24 * math.sin(t * 3.2)); hd.location = (.12 * math.sin(t * 3.2 + 1) - .1, .3, -.15)
        for o, (rr, a, ph, per) in zip(dust, S): q_ = (t + ph) % per; pp = polar(rr, a, -.1); o.location = (-.1 - .7 * q_, pp.y * .6, pp.z - 1.2 * q_ * q_)
        for v in SCROLL: v.outputs[0].default_value = 0
        u = soft(t, 0, d); aim(cam, mix((4.5, -13, 3.0), (-6, -15.5, 3.4), u), mix((-2.5, 0, 0), (-6, 0, -.1), u), 31)
    return up, [L("Shipworm", (-5, -1.5, 1.2), loc("s12b", 13.1), d, sub="Teredo, a wood-boring clam", dx=60, dy=-170), L("Shell used as a drill", (-.7, -1.2, 1.6), loc("s12b", 14.9), d, dx=150, dy=-150), L("Chalky lining", (-12.5, .0, 3.4), loc("s12b", 16.5), d, dx=-60, dy=-100)]
def _noise_(nt, sc, vec):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = 5; n.inputs["Distortion"].default_value = .6; nt.links.new(vec, n.inputs["Vector"]); return n.outputs[0]

def s13a(m, cam, d):
    r = Rig(m, rings=18, cars=3); T.ground(m, -80, 40, 22, -16); section_lights(-6, 1.05); area((-28, -14, 6), (-26, 0, 0), 1200, 6, (1, .88, .74))
    def up(t): r.spin(12 * t); r.advance(.1 * t); r.muck(.7 * t); r.erot.rotation_euler[0] = R(15 * t); u = soft(t, 0, d); aim(cam, mix((-20, -13, 4.5), (8.5, -13.5, 2.6), u), mix((-16, 0, .2), (-3.5, 0, 0), u), 29)
    return up, []
def _train(m):
    t = empty("train"); p = Part("car"); wh = plain("trn", (.55, .56, .60), .2, .3); pu = plain("pur", (.16, .05, .32), .25); gls = plain("gl", (.01, .012, .02), .05); win = glow("tw", (1, .90, .72), 3.2)
    for c in range(3):
        x = -c * 20.8; p.box((x - 10, 0, .02), (20, 2.72, 3.1), wh, None, .32); p.box((x - 10, 0, -1.35), (20.02, 2.74, .45), pu, None, .05)
        for s in (-1, 1):
            for k in range(8): p.box((x - 2.2 - k * 2.25, s * 1.345, .42), (1.55, .06, .95), win, None, .02)
            for k in range(3): p.box((x - 4.3 - k * 5.7, s * 1.35, -.1), (1.3, .07, 2.2), pu, None, .02)
        for k in (2.5, 4.9, 15.1, 17.5):
            for s in (-1, 1): p.cyl((x - k, s * .68, -1.93), (x - k, s * .80, -1.93), .42, m["steel"], seg=28)
    p.box((.03, 0, .45), (.10, 2.1, 1.25), gls, None, .1); p.box((.05, 0, -.75), (.1, 2.5, .5), pu, None, .1)
    for s in (-1, 1): p.box((.10, s * .95, -.55), (.06, .42, .16), glow("hl", (1, .97, .9), 45) if s < 0 else bpy.data.materials["hl"], None, 0)
    p.done(t); return t
def s13b(m, cam, d):
    _tunnel(m, 46, 8); tr = _train(m); hl = [area((0, s * .95, -.55), (10, 0, -1.2), 300, .4, (1, .95, .85)) for s in (-1, 1)]
    def up(t):
        x = -62 + 13.5 * t; tr.location = (x, 0, -.02)
        for s, o in zip((-1, 1), hl): o.location = (x + .3, s * .95, -.55)
        aim(cam, mix((7.0, -2.15, -.35), (6.0, -2.15, -.25), soft(t, 0, d)), (-9, .1, .2), 21)
    return up, []
def s13c(m, cam, d):
    r = Rig(m, "head shield bulk", cut=False); studio(-5, 1.0, -3.56, .9); N = 26; rs = []
    for i in range(N):
        e, segs = T.ring(m, r.root, T.X0 - 1.6 - 1.6 * i - 1.9, 90 + (i % 2) * 24); rs.append((e, segs))
        if i % 5 == 2: area((e.location.x, -13, 9), (e.location.x, 0, 0), 1300, 6, (1, .92, .82)); area((e.location.x, 12, 6), (e.location.x, 0, 0), 800, 6, (.5, .72, 1))
    def up(t):
        r.spin(12 * t)
        for i, (e, segs) in enumerate(rs):
            t0 = .05 + i * .16
            for k, (o, a, sp) in enumerate(segs):
                u = ease(t, t0 + k * .025, t0 + .55 + k * .025); p = polar(3.0 * (1 - u), a); o.location = (0, p.y, p.z); o.hide_render = u <= 0
        u = ease(t, 0, d * .8); aim(cam, mix((9, -13, .6), (2, -37, 9), u), mix((-5, 0, 0), (-20, 0, -.5), u), 29)
    return up, [dict(kind="end", on=loc("s13c", 18.6), off=99)]
ALL = {k: v for k, v in globals().items() if k in SHOTS}
