"""Earth-pressure-balance TBM, dimensioned on the Crossrail / Elizabeth line machines:
cut dia 7.08 m, lining 6.8/6.2 m, ring 1.6 m, 7 segments + key. Frame: cutterhead face at x=0."""
import math, random
import bpy
from mathutils import Vector as V, Matrix as M
from geo import *

RC = 3.54                       # cut radius
LO, LI = 3.40, 3.10             # lining outer / inner radius
RING = 1.6
X0 = -6.30                      # front of the last ring when the rams are fully retracted
SHIELD_END = -10.2
KEY = 18.0
SEG = (360 - KEY) / 7
A, B = V((-1.35, 0, -2.62)), V((-13.6, 0, 1.30))      # screw conveyor axis

def mats():
    return dict(
        white=paint("white", (0.66, 0.67, 0.66), 0.35, 0.7), blue=paint("blue", (0.018, 0.10, 0.30), 0.3, 0.5),
        navy=paint("navy", (0.02, 0.045, 0.09), 0.35, 0.5), orange=paint("orange", (0.80, 0.22, 0.02), 0.35, 0.45),
        yellow=paint("yellow", (0.80, 0.48, 0.03), 0.38, 0.5), grey=paint("grey", (0.20, 0.22, 0.24), 0.42, 0.5),
        green=paint("green", (0.03, 0.22, 0.13), 0.35, 0.4), red=paint("red", (0.50, 0.03, 0.02), 0.35, 0.4),
        steel=steel("steel"), dark=steel("dark", (0.20, 0.20, 0.215), 0.38, 0.3), chrome=steel("chrome", (0.80, 0.81, 0.83), 0.09),
        worn=steel("worn", (0.62, 0.60, 0.56), 0.24, 0.35), rubber=plain("rubber", (0.018, 0.018, 0.02), 0.65),
        conc=concrete(), conc2=concrete("conc2", (0.53, 0.52, 0.50)), gasket=plain("gasket", (0.01, 0.01, 0.01), 0.5),
        grout=concrete("grout", (0.60, 0.62, 0.62)), paste=soil("paste", (0.15, 0.10, 0.07), (0.09, 0.065, 0.05), 0.85, False, False, False),
        muck=soil("muck", (0.17, 0.11, 0.07), (0.10, 0.075, 0.055), 0.45, False, False, False),
        ground=soil("ground"), lamp=glow("lamp", (1, 0.86, 0.62), 14), lampc=glow("lampc", (0.75, 0.88, 1.0), 10),
        grease=plain("grease", (0.34, 0.22, 0.05), 0.25), sensor=glow("sensor", (0.1, 0.9, 1.0), 4))

# ------------------------------------------------------------- cutterhead
def cutterhead(m, parent):
    root = empty("cutterhead", parent=parent); p = Part("cutterhead_mesh")
    p.sector(3.24, RC, 0, 360, -0.75, -0.06, m["white"], 120, 0.03)
    p.sector(3.40, RC + .005, 0, 360, -0.50, -0.30, m["dark"], 120)
    p.cyl((-0.75, 0, 0), (0.02, 0, 0), 0.62, m["white"], seg=48, bev=0.04)
    p.cyl((0.0, 0, 0), (0.10, 0, 0), 0.40, m["blue"], seg=48, bev=0.05)
    for i in range(6):
        a = 90 + i * 60; q = rx(a)            # local +Y becomes the radial direction
        def at(x, r, t): return V((x, 0, 0)) + q @ V((0, r, t))
        p.box(at(-0.37, 1.9, 0), (0.62, 2.8, 0.66), m["white"], q, 0.03)
        for r in (0.95, 1.45, 1.95, 2.45, 2.95):                    # twin disc cutters in recessed boxes
            p.box(at(-0.05, r, 0), (0.06, 0.36, 0.50), m["dark"], q, 0.015)
            for dr in (-0.075, 0.075):
                p.cyl(at(-0.05, r + dr - .022, 0), at(-0.05, r + dr + .022, 0), 0.215, m["worn"], seg=28, bev=0.012)
            p.cyl(at(-0.05, r - .15, 0), at(-0.05, r + .15, 0), 0.10, m["steel"], seg=16)
        for sgn in (-1, 1):                                        # scrapers on both edges: the head turns both ways
            for k in range(8):
                r = 0.85 + k * 0.31
                p.box(at(0.0, r, sgn * 0.37), (0.20, 0.25, 0.085), m["worn"], q @ M.Rotation(R(sgn * 24), 3, "Y"), 0.015)
                p.box(at(-0.14, r, sgn * 0.36), (0.14, 0.25, 0.10), m["dark"], q, 0.01)
        b = a + 30; q2 = rx(b)
        def at2(x, r, t): return V((x, 0, 0)) + q2 @ V((0, r, t))
        p.box(at2(-0.38, 2.62, 0), (0.58, 1.36, 0.46), m["white"], q2, 0.03)
        p.sector(2.72, 3.28, b - 15, b + 15, -0.66, -0.12, m["white"], 10, 0.02)
        for sgn in (-1, 1):
            for k in range(4):
                p.box(at2(0.0, 2.1 + k * 0.31, sgn * 0.27), (0.20, 0.25, 0.085), m["worn"], q2 @ M.Rotation(R(sgn * 24), 3, "Y"), 0.015)
        for k in (-9, 9):
            p.cyl(polar(3.0, b + k, -0.14), polar(3.0, b + k, -0.07), 0.045, m["orange"], seg=14)     # foam ports
        for s2 in (0, 30):                                         # gauge buckets on the rim
            p.box(polar(3.45, a + s2 + 12, -0.10), (0.22, 0.20, 0.30), m["worn"], rx(a + s2 + 12), 0.02)
    for a in (30, 150, 270):                                       # support arms to the drive, and mixing bars
        p.cyl(polar(1.75, a, -0.6), polar(1.75, a, -1.95), 0.17, m["grey"])
    for a, r in ((90, 2.3), (210, 2.7), (330, 1.2)): p.cyl(polar(r, a, -0.6), polar(r, a, -1.35), 0.09, m["worn"])
    p.done(root); return root

# ------------------------------------------------- chamber, bulkhead, drive
def bulkhead(m, parent):
    root = empty("bulkhead", parent=parent); p = Part("bulkhead_mesh")
    p.cyl((-2.02, 0, 0), (-1.84, 0, 0), 3.44, m["blue"], seg=120, bev=0.02)
    p.sector(3.15, 3.44, 0, 360, -2.16, -2.02, m["navy"], 120, 0.02)
    for i in range(48): p.cyl(polar(3.3, i * 7.5, -2.2), polar(3.3, i * 7.5, -2.16), 0.035, m["steel"], seg=6)
    p.sector(1.35, 1.95, 0, 360, -1.86, -1.74, m["navy"], 80, 0.02)
    for a in (60, 120, 180, 0, 235): p.cyl(polar(2.55, a, -1.86), polar(2.55, a, -1.25), 0.085, m["worn"])
    for i in range(12): p.box(polar(2.72, i * 30 + 15, -2.12), (0.2, 0.75, 0.05), m["navy"], rx(i * 30 + 15))
    p.cyl(polar(2.6, 118, -2.10), polar(2.6, 118, -2.02), 0.34, m["yellow"], seg=32, bev=0.02)      # access hatch
    for a, r in ((90, 3.0), (20, 3.0), (160, 3.0), (200, 3.0), (-20, 3.0)):
        p.cyl(polar(r, a, -1.85), polar(r, a, -1.76), 0.10, m["sensor"], seg=20)                       # earth-pressure cells
    p.done(root); return root

def drive(m, parent):
    root = empty("drive", parent=parent); p = Part("drive_mesh")
    p.sector(1.15, 2.02, 0, 360, -2.50, -2.02, m["grey"], 90, 0.03)
    p.sector(2.02, 2.16, 0, 360, -2.30, -2.18, m["grey"], 90, 0.015)
    for i in range(30): p.cyl(polar(2.09, i * 12, -2.34), polar(2.09, i * 12, -2.30), 0.03, m["steel"], seg=6)
    angs = [90 + k * 36 for k in range(-4, 5)]
    for a in angs:
        p.cyl(polar(1.80, a, -3.10), polar(1.80, a, -2.95), 0.27, m["navy"], seg=28, bev=0.02)
        p.cyl(polar(1.80, a, -3.55), polar(1.80, a, -3.10), 0.20, m["steel"], seg=28)
        p.cyl(polar(1.80, a, -4.45), polar(1.80, a, -3.55), 0.25, m["green"], seg=28, bev=0.03)
        for k in range(10): p.cyl(polar(1.80, a, -4.40 + k * .085), polar(1.80, a, -4.375 + k * .085), 0.268, m["green"], seg=28)
        p.cyl(polar(1.80, a, -4.58), polar(1.80, a, -4.45), 0.20, m["dark"], seg=24, bev=0.02)
    p.done(root)
    ring = empty("ringgear", parent=root); q = Part("gear")
    q.sector(1.12, 1.46, 0, 360, -2.90, -2.56, m["chrome"], 120, 0.01)
    for i in range(72): q.box(polar(1.49, i * 5, -2.73), (0.34, 0.12, 0.062), m["chrome"], rx(i * 5), 0.01)
    q.done(ring); pins = []
    for a in angs:
        e = empty("pin", polar(1.80, a), root); q = Part("pinion")
        q.cyl((-2.90, 0, 0), (-2.56, 0, 0), 0.20, m["steel"], seg=32); q.cyl((-3.0, 0, 0), (-2.5, 0, 0), 0.08, m["dark"])
        for i in range(14): q.box(polar(0.215, i * 360 / 14, -2.73), (0.34, 0.11, 0.055), m["steel"], rx(i * 360 / 14), 0.008)
        q.done(e); pins.append(e)
    return root, ring, pins

# ----------------------------------------------------------- screw conveyor
def screw(m, parent, cut=True):
    root = empty("screw", A, parent); d = B - A; L = d.length
    root.rotation_mode = "QUATERNION"; root.rotation_quaternion = V((1, 0, 0)).rotation_difference(d)
    p = Part("casing")
    a0, a1 = (-118, 118) if cut else (0, 360)
    p.sector(0.43, 0.48, a0, a1, 0.15, L, m["orange"], 40, 0.008)
    for x in (0.9, 3.2, 5.5, 7.8, 10.1, L - .05):
        p.sector(0.48, 0.58, a0, a1, x - .05, x + .05, m["orange"], 40, 0.01)
    p.cyl((L, 0, 0), (L + .35, 0, 0), 0.42, m["grey"], seg=32, bev=0.03)                   # screw drive motor
    p.cyl((L + .35, 0, 0), (L + .95, 0, 0), 0.24, m["green"], seg=28, bev=0.03)
    p.box((L - .55, 0, -0.62), (0.75, 0.62, 0.40), m["grey"])                                # discharge gate
    p.done(root)
    fl = empty("flight", parent=root); q = Part("flight_mesh")
    q.cyl((0.0, 0, 0), (L, 0, 0), 0.095, m["steel"], seg=20)
    pitch, n = 0.72, 28; T = int((L - .2) / pitch * n); th = 0.018; vs, fs = [], []
    for i in range(T + 1):
        x = 0.05 + i / n * pitch; a = TAU * i / n; cy, cz = math.cos(a), math.sin(a)
        for r, dx in ((0.09, -th), (0.405, -th), (0.405, th), (0.09, th)): vs.append((x + dx, r * cy, r * cz))
    for i in range(T):
        for j in range(4): fs.append((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j))
    q.verts(vs, fs, m["worn"]); q.done(fl, 50)
    rnd = random.Random(4); lumps = []; protos = []
    for k in range(6):
        t = Part("lump"); t.sph((0, 0, 0), 0.13, m["muck"], 3, (1, 1, .85), 0.9, k); o = t.done(None); o.hide_render = True; protos.append(o.data)
    for i in range(210):
        o = bpy.data.objects.new("lump", protos[i % 6]); bpy.context.scene.collection.objects.link(o); o.parent = root
        r = rnd.uniform(.16, .31); a = rnd.uniform(-200, -10); s = rnd.uniform(.7, 1.15)
        o.scale = (s, s, s); o.rotation_euler = [rnd.uniform(0, 6)] * 3
        lumps.append((o, rnd.uniform(0, L - .6), r * math.cos(R(a)), r * math.sin(R(a))))
    def move(s):                          # s = metres the soil has travelled up the screw
        fl.rotation_euler[0] = -TAU * s / pitch
        for o, x0, y, z in lumps: o.location = ((x0 + s) % (L - .6), y, z)
    return root, move

# ------------------------------------------------------------ thrust rams
def thrust(m, parent):
    root = empty("thrust", parent=parent); p = Part("barrels"); rods = []
    angs = [11.25 + i * 22.5 for i in range(16)]
    p.sector(3.02, 3.46, 0, 360, -3.20, -2.98, m["grey"], 120, 0.02)
    for a in angs:
        p.cyl(polar(3.24, a, -5.75), polar(3.24, a, -3.2), 0.135, m["yellow"], seg=24, bev=0.01)
        p.cyl(polar(3.24, a, -5.82), polar(3.24, a, -5.70), 0.165, m["dark"], seg=24, bev=0.01)
        q = Part("rod"); q.cyl(polar(3.24, a, -5.98), polar(3.24, a, -3.6), 0.085, m["chrome"], seg=20)
        q.sector(3.11, 3.39, a - 8.5, a + 8.5, -6.16, -5.98, m["dark"], 6, 0.02)
        q.sector(3.12, 3.38, a - 8.2, a + 8.2, -6.24, -6.16, m["rubber"], 6, 0.01); rods.append((a, q.done(root)))
    p.done(root)
    def stroke(s, lift=lambda a: 0.0):
        for a, o in rods: o.location.x = -(s + 0.06) * (1 - lift(a))
    return root, stroke

# ------------------------------------------------- shield skin + tail seals
def shield(m, parent, a0=-125, a1=115, mat=None, tail=True):
    root = empty("shield", parent=parent); p = Part("skin"); sk = mat or m["white"]; full = a1 - a0 >= 360
    p.sector(3.47, 3.535, a0, a1, SHIELD_END, -0.80, sk, 110, 0.006)
    if not mat:
        for x in (-2.0, -5.9): p.sector(3.535, 3.542, a0, a1, x - .03, x + .03, m["dark"], 110)
        p.sector(3.535, 3.541, a0, a1, -4.6, -3.4, m["blue"], 110)
        for x in (-3.1, -5.9): p.sector(3.40, 3.47, a0, a1, x - .06, x + .06, m["navy"], 110, 0.01)
    if tail:
        for x in (-9.25, -9.60, -9.95):
            p.sector(3.445, 3.47, a0, a1, x - .05, x + .03, m["dark"], 110)
            n = int((a1 - a0) / 1.1)
            for i in range(n):
                a = a0 + (i + .5) * (a1 - a0) / n
                p.box(polar(3.425, a, x - .09), (0.20, 0.016, 0.050), m["worn"], rx(a) @ M.Rotation(R(16), 3, "Z"), 0)
        for x in (-9.44, -9.79): p.sector(3.405, 3.468, a0, a1, x - .05, x + .05, m["grease"], 110)
    p.done(root); return root

# ------------------------------------------------------------------ lining
SEG_ANG = [KEY / 2 + SEG * (i + .5) for i in range(7)]        # centre offsets from the key
def segment(m, span, alt=False, name="seg"):
    p = Part(name); c = m["conc2"] if alt else m["conc"]; h = span / 2 - 0.10
    p.sector(LI, LO, -h, h, -RING + .006, -.006, c, max(4, int(span / 4)), 0.018)
    p.sector(LO - .075, LO - .045, -h - .07, h + .07, -RING, 0, m["gasket"], max(4, int(span / 4)))
    for a in ((-.30, .30) if span > 30 else ()):
        for x in (-.22, -RING + .22): p.box(polar(LI + .005, a * span, x), (.20, .03, .16), m["dark"], rx(a * span), 0.01)
    p.cyl(polar(LI - .004, 0, -RING / 2), polar(LI + .03, 0, -RING / 2), .05, m["dark"], seg=16)   # grout / lifting hole
    return p
_cache = {}
def ring(m, parent, x, key=90, skip=()):
    """Full ring whose front face is at x. skip = angle range (lo, hi) to leave out for cutaways."""
    root = empty("ring", (x, 0, 0), parent); segs = []
    for i in range(8):
        span = KEY if i == 0 else SEG; alt = i % 2; ck = (span, alt)
        if ck not in _cache:
            o = segment(m, span, alt).done(None); _cache[ck] = o.data; bpy.data.objects.remove(o)
        a = key if i == 0 else key + SEG_ANG[i - 1]
        if skip and skip[0] < (a % 360) < skip[1]: continue
        o = bpy.data.objects.new("seg", _cache[ck]); bpy.context.scene.collection.objects.link(o)
        o.parent = root; o.rotation_euler[0] = R(a); segs.append((o, a % 360, span))
    return root, segs
def cut_ring(m, parent, x, a0=-125, a1=115, phase=0):
    """Ring sliced on the same cutaway planes as the shield, with its real joints."""
    root = empty("cring", (x, 0, 0), parent); p = Part("cring_mesh")
    joints = sorted({a0, a1} | {j + k for j in [(phase + KEY / 2 + SEG * i) for i in range(8)] for k in (-360, 0, 360) if a0 < j + k < a1})
    for i, (u, v) in enumerate(zip(joints, joints[1:])):
        if v - u < 1: continue
        p.sector(LI, LO, u + .1, v - .1, -RING + .006, -.006, m["conc2"] if i % 2 else m["conc"], max(2, int((v - u) / 4)), 0.014)
        p.sector(LO - .075, LO - .045, u, v, -RING, 0, m["gasket"], max(2, int((v - u) / 4)))
        if v - u > 20:
            c = (u + v) / 2
            for a in (c - .3 * (v - u), c + .3 * (v - u)):
                for xx in (-.22, -RING + .22): p.box(polar(LI + .005, a, xx), (.20, .03, .16), m["dark"], rx(a), .01)
            p.cyl(polar(LI - .004, c, -RING / 2), polar(LI + .03, c, -RING / 2), .05, m["dark"], seg=16)
    p.done(root); return root

# ----------------------------------------------------------------- erector
XE = X0 - 0.02 - RING / 2
def erector(m, parent):
    root = empty("erector", parent=parent); p = Part("erector_frame")
    for s in (-1, 1): p.box((-5.2, s * 1.55, 1.75), (3.2, .22, .26), m["grey"]); 
    p.sector(1.86, 2.02, 0, 360, XE + .98, XE + 1.16, m["grey"], 90, .01)
    for i in range(12): p.cyl(polar(1.94, i * 30 + 8, XE + .80), polar(1.94, i * 30 + 8, XE + 1.0), .07, m["steel"], seg=16)
    for a in (35, 145, 90): p.box(polar(2.45, a, XE + 1.10), (.16, 1.0, .18), m["grey"], rx(a))
    p.done(root)
    rot = empty("erector_rot", parent=root); q = Part("erector_ring")
    q.sector(1.66, 2.02, 0, 360, XE + .46, XE + .80, m["orange"], 90, .02)
    for i in range(36): q.cyl(polar(1.93, i * 10, XE + .44), polar(1.93, i * 10, XE + .47), .025, m["steel"], seg=6)
    for s in (-1, 1): q.box((XE + .15, 1.95, s * .62), (1.0, .34, .20), m["orange"]); q.cyl((XE, 1.70, s * .62), (XE, 2.35, s * .62), .10, m["yellow"], seg=20)
    q.sector(1.7, 1.98, 168, 192, XE + .1, XE + .9, m["grey"], 8, .02)                        # counterweight
    q.done(rot)
    arm = empty("arm", parent=rot); k = Part("erector_arm")
    for s in (-1, 1): k.cyl((XE, 2.0, s * .62), (XE, 2.82, s * .62), .062, m["chrome"], seg=20)
    k.box((XE, 2.80, 0), (.62, .14, 1.62), m["orange"], None, .03)
    k.sector(2.90, 3.03, -17, 17, XE - .48, XE + .48, m["yellow"], 12, .02)
    k.sector(3.03, 3.085, -16, 16, XE - .45, XE + .45, m["rubber"], 12, .01)
    for a in (-10, 10): k.cyl(polar(2.78, a, XE + .2), polar(2.92, a, XE + .2), .07, m["steel"], seg=16)
    k.tube([(XE + .3, 2.72, -.4), (XE + .5, 2.5, -.3), (XE + .55, 2.1, -.2)], .035, m["rubber"]); k.done(arm)
    return root, rot, arm

# ------------------------------------------------- back-up train + conveyor
def gantry_mesh(m, L=6.4, seed=0):
    """One back-up car: portal frames, decks, cabinets, tanks, pipes, rails. Origin at front, runs to -L."""
    rnd = random.Random(seed); p = Part("gantry")
    for x in (-.3, -L / 2, -L + .3):
        for s in (-1, 1): p.box((x, s * 2.05, -.35), (.16, .16, 3.3), m["blue"]); p.box((x, s * 1.72, 1.45), (.14, .75, .14), m["blue"], rx(s * -32))
        p.box((x, 0, 1.68), (.16, 2.9, .16), m["blue"])
    for s in (-1, 1):
        p.box((-L / 2, s * 2.05, -1.95), (L - .1, .24, .20), m["blue"]); p.box((-L / 2, s * 2.05, .05), (L - .1, .12, .14), m["blue"])
        p.box((-L / 2, s * 2.38, -1.1), (L - .1, .62, .05), m["grey"], None, .01)                # walkway
        for h in (-.55, -.1): p.cyl((-.1, s * 2.66, h), (-L + .1, s * 2.66, h), .022, m["yellow"], seg=10)
        for i in range(5): p.cyl((-.2 - i * (L - .4) / 4, s * 2.66, -1.1), (-.2 - i * (L - .4) / 4, s * 2.66, -.1), .022, m["yellow"], seg=10)
        for x in (-1.2, -L + 1.2): p.cyl((x, s * 2.05 - .09, -2.2), (x, s * 2.05 + .09, -2.2), .17, m["steel"], seg=24, bev=.01)
        x = -.55
        while x < 0 and x > -L + 1.2:
            w = rnd.uniform(.9, 1.7); w = min(w, L + x - .3); kind = rnd.random(); c = rnd.choice(["grey", "white", "navy", "green"])
            if kind < .65:
                h = rnd.uniform(.9, 1.5); p.box((x - w / 2, s * 1.60, -1.84 + h / 2), (w, .68, h), m[c])
                for k in range(3): p.box((x - w / 2, s * 1.95, -1.6 + k * .18), (w * .6, .02, .05), m["dark"], None, 0)
                p.box((x - w * .2, s * 1.95, -1.84 + h - .16), (.10, .02, .05), m["sensor"] if rnd.random() < .6 else m["red"], None, 0)
            else: p.cyl((x - .05, s * 1.6, -1.42), (x - w, s * 1.6, -1.42), .38, m[c], seg=32, bev=.06)
            x -= w + .18
        for k, (z, r, c) in enumerate(((.42, .09, "steel"), (.68, .06, "red"), (.86, .05, "rubber"), (1.0, .05, "rubber"))):
            p.cyl((0, s * 2.18, z), (-L, s * 2.18, z), r, m[c], seg=14)
    p.cyl((0, 1.0, 2.2), (-L, 1.0, 2.2), .40, m["yellow"], seg=36)                          # ventilation duct
    for i in range(8): p.sector(.395, .425, 0, 360, -i * L / 8 - .06, -i * L / 8, m["grey"], 24) if False else None
    for x in (-1.6, -4.8): p.box((x, 0, 1.58), (1.1, .12, .05), m["lampc"], None, 0)
    for s in (-1, 1): p.box((-L / 2, s * .48, .80), (L, .08, .14), m["grey"])                 # belt frame
    for i in range(6): p.cyl((-.5 - i * 1.07, -.45, .80), (-.5 - i * 1.07, .45, .80), .06, m["steel"], seg=14)
    return p
def backup(m, parent, n=4, start=-14.2):
    root = empty("backup", parent=parent); ms = []
    for k in range(3):
        o = gantry_mesh(m, seed=k).done(None); ms.append(o.data); bpy.data.objects.remove(o)
    for i in range(n):
        o = bpy.data.objects.new("car", ms[i % 3]); bpy.context.scene.collection.objects.link(o); o.parent = root; o.location.x = start - i * 6.6
    b = Part("belt"); xe = start - n * 6.6
    b.box(((-12.4 + xe) / 2, 0, .885), (-12.4 - xe, .80, .03), m["rubber"], None, 0); b.box((-13.2, 0, .80), (2.0, 1.0, .10), m["grey"])
    b.cyl((-12.4, -.42, .80), (-12.4, .42, .80), .09, m["steel"]); b.done(root)
    rnd = random.Random(8); pr = []; lumps = []
    for k in range(5):
        t = Part("bl"); t.sph((0, 0, 0), .17, m["muck"], 3, (1.3, 1, .6), .9, k + 9); o = t.done(None); pr.append(o.data); bpy.data.objects.remove(o)
    span = -12.9 - xe
    for i in range(int(span * 7)):
        o = bpy.data.objects.new("bl", pr[i % 5]); bpy.context.scene.collection.objects.link(o); o.parent = root
        s = rnd.uniform(.7, 1.3); o.scale = (s, s, s); o.rotation_euler[2] = rnd.uniform(0, 6); lumps.append((o, rnd.uniform(0, span), rnd.uniform(-.2, .2)))
    def move(s):
        for o, x0, y in lumps: o.location = (-12.9 - (x0 + s) % span, y, .96)
    return root, move

def chamber_fill(m, parent, a0=-180, a1=0):
    """Conditioned soil in the chamber; the cut face sits on the y=0 plane side we look at."""
    p = Part("chamber"); rows, n, k = [], 64, 14; vs, fs = [], []
    p.sector(.25, 3.42, a0, a1, -1.80, -.72, m["paste"], 60, 0); return p.done(parent)

# ------------------------------------------------------------------ ground
def ground(m, x0=-34, x1=16, top=15.0, bot=-11.0, hole_back=None, face_x=0.0, mat=None):
    """Half-space of earth behind the y=0 section plane with the bored tunnel cut out of it."""
    mt = mat or m["ground"]; root = empty("ground"); rt = RC + .005; p = Part("earth"); nx = 2
    def q(ax, az, bx, bz): p.verts([(ax, 0, az), (bx, 0, az), (bx, 0, bz), (ax, 0, bz)], [(0, 1, 2, 3)], mt)
    q(x0, rt, x1, top); q(x0, bot, x1, -rt); q(face_x, -rt, x1, rt)
    n = 48; vs, fs = [], []
    for i in range(n + 1):
        a = math.pi * i / n - math.pi / 2
        for x in (x0, face_x): vs.append((x, rt * math.cos(a), rt * math.sin(a)))
    for i in range(n): fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    p.verts(vs, fs, mt)
    vs = [(face_x, 0, 0)] + [(face_x, rt * math.cos(math.pi * i / n - math.pi / 2), rt * math.sin(math.pi * i / n - math.pi / 2)) for i in range(n + 1)]
    p.verts(vs, [(0, i, i + 1) for i in range(1, n + 1)], mt)
    p.verts([(x0, 0, top), (x1, 0, top), (x1, 60, top), (x0, 60, top)], [(0, 1, 2, 3)], mt); p.done(root); return root

def grout_shell(m, parent, x0, x1, a0=-90, a1=90):
    p = Part("grout"); p.sector(LO + .002, RC - .002, a0, a1, x0, x1, m["grout"], 80); return p.done(parent)
