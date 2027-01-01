"""Cutaway teaching models: axial-piston pump, spool valve, cylinder, pressure gauge and tyre. Enlarged; proportions follow real parts."""
import math, bpy, numpy as np
from mathutils import Vector as V, Matrix as M
from geo import *; import model as T
def slide(o, x0, x1): o.location.x = x0; o.scale.x = max(.001, x1 - x0)
class Pump:
    """Swash-plate axial-piston pump, nine pistons, about 7x life size."""
    RP, TAN, N, L = .65, math.tan(R(20)), 9, 1.35
    def __init__(s, m, at=(0, 0, 0)):
        s.root = empty("pump", at); S, K, C = m["steel"], m["cast"], m["cut"]; h = Part("case")
        for r0, r1, mt in ((1.16, 1.36, K),): h.sector(r0, r1, -95, 62, -1.55, 1.68, mt, bev=.01)
        h.sector(1.155, 1.365, 61.5, 63.5, -1.55, 1.68, C); h.sector(1.155, 1.365, -96.5, -94.5, -1.55, 1.68, C); h.sector(.24, 1.36, 0, 360, 1.68, 2.02, K, 60, .012); h.sector(.30, 1.36, -95, 62, -1.80, -1.55, K, bev=.01); h.sector(.30, 1.365, 61, 63.5, -1.80, -1.55, C); h.sector(.30, 1.365, -96.5, -94, -1.80, -1.55, C)
        for a in range(0, 360, 45): q = polar(1.20, a + 22, 2.02); h.cyl(q, q + V((.07, 0, 0)), .075, S, seg=6, bev=.01)
        for z, r in ((1, .24), (-1, .33)): h.cyl((1.85, 0, z * 1.25), (1.85, 0, z * 1.62), r + .10, K, seg=36, bev=.02); h.cyl((1.85, 0, z * 1.55), (1.85, 0, z * 1.68), r + .17, S, seg=36, bev=.02)
        h.sector(.25, .95, 0, 360, 1.50, 1.68, m["brass"], 60, .005); h.done(s.root); k = Part("swash"); q = V((1, -s.TAN, 0)).normalized(); rot = V((1, 0, 0)).rotation_difference(q).to_matrix()
        t = Part("swd"); t.sector(.24, 1.00, 0, 360, -.13, 0, S, 64, .012); t.sector(.26, .72, 0, 360, -.34, -.13, K, 48, .02); o = t.done(s.root, loc=(-1.0, 0, 0)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = rot.to_quaternion()
        s.rot = empty("rot", parent=s.root); b = Part("block"); b.cyl((-2.5, 0, 0), (1.55, 0, 0), .155, S, seg=36, bev=.01); b.sector(.15, .43, 0, 360, 0, 1.49, S, 60, .01); b.sector(.84, .98, 0, 360, 0, .09, S, 72, .006); b.sector(.84, .98, 0, 360, 1.40, 1.49, S, 72, .006)
        for i in range(s.N): a = 360 * (i + .5) / s.N; b.sector(.43, .97, a - 2.2, a + 2.2, .0, 1.49, S, 2)
        for i in range(8): b.box(polar(.165, i * 45, -2.25), (.45, .05, .05), S, rx(i * 45), .01)
        b.done(s.rot); g_ = Part("gl"); g_.sector(.975, .985, 0, 360, .09, 1.40, m["shell"], 72); g_.done(s.rot); s.p = []
        for i in range(s.N):
            a = 360 * i / s.N; c = polar(s.RP, a); p = Part("pist"); p.cyl(c + V((.14, 0, 0)), c + V((s.L, 0, 0)), .165, m["chrome"], seg=28, bev=.012); p.cyl(c + V((.05, 0, 0)), c + V((.18, 0, 0)), .09, S, seg=20); p.sph(c, .115, S, 3); p.done(s.rot); p = bpy.context.scene.collection.objects[-1]
            oi = []
            for n in ("hots", "cools"): o = Part(n); o.cyl(c, c + V((1, 0, 0)), .168, m[n], seg=24); oi.append(o.done(s.rot))
            sh = Part("slip"); sh.cyl((0, 0, 0), (.055, 0, 0), .17, m["brass"], seg=28, bev=.008); sh.cyl((.05, 0, 0), (.12, 0, 0), .13, m["brass"], seg=24, bev=.008); sh = sh.done(s.root); sh.rotation_mode = "QUATERNION"; sh.rotation_quaternion = rot.to_quaternion(); s.p.append((p, oi, sh, a))
        s.pin, s.pout = T.Pipe("in", m["cool"], .26, s.root, 20), T.Pipe("out", m["hot"], .18, s.root, 20); s.pin.set([(1.85, 0, -4.2), (1.85, 0, -2.6), (1.85, 0, -1.3), (1.80, 0, -.95), (1.62, 0, -.66)]); s.pout.set([(1.62, 0, .66), (1.80, 0, .95), (1.85, 0, 1.3), (1.85, 0, 2.6), (1.85, 0, 4.2)])
        j = Part("jack"); j.sector(.33, .36, 0, 360, 0, 1, m["shell"], 40)
        j = Part("pipes"); [j.cyl((1.85, 0, z0), (1.85, 0, z1), r, m["shell"], seg=36) for z0, z1, r in ((-4.2, -1.66, .33), (1.66, 4.2, .24))]; j.done(s.root)
    def set(s, deg):
        """Fixed-frame angle 0 = +Y = shortest chamber. Angle falls with time, so a piston sweeps the lower half while drawing oil in, the upper half while pushing it out."""
        s.rot.rotation_euler[0] = R(-deg)
        for p, (h, c), sh, a in s.p:
            f = R((a - deg) % 360); y = s.RP * math.cos(f); x = -1.0 + s.TAN * y; p.location.x = x; xe = x + s.L; up = math.sin(f) > 0
            for o, on in ((h, up), (c, not up)): o.hide_render = not on; slide(o, xe, 1.50)
            sh.location = (x - .14, y, s.RP * math.sin(f))
class Valve:
    """Four-way spool valve cut in half: P feeds from below, A and B go to the cylinder, T returns to tank."""
    def __init__(s, m):
        s.m = m; s.root = empty("valve"); K, C, S = m["cast"], m["cut"], m["steel"]; b = Part("body"); Z, R0, D = 1.0, .22, .8
        def blk(x0, x1, z0, z1): b.box(((x0 + x1) / 2, D / 2 + .01, (z0 + z1) / 2), (x1 - x0, D, z1 - z0), K, bev=.006); b.box(((x0 + x1) / 2, .005, (z0 + z1) / 2), (x1 - x0, .012, z1 - z0), C, bev=0)
        w = .12; top = [-1.45, -.5 - w, -.5 + w, .5 - w, .5 + w, 1.45]; bot = [-1.45, -1.0 - w, -1.0 + w, -w, w, 1.0 - w, 1.0 + w, 1.45]
        for a, c in zip(top[::2], top[1::2]): blk(a, c, R0, Z)
        for a, c in zip(bot[::2], bot[1::2]): blk(a, c, -Z, -R0)
        b.box((0, D + .06, 0), (2.9, .12, 2 * Z), K, bev=.01)
        for x, z in ((-.5, 1), (.5, 1), (-1, -1), (0, -1), (1, -1)): b.cyl((x, .2, z * Z), (x, .2, z * (Z + .25)), .24, S, seg=6, bev=.02); b.cyl((x, .2, z * (Z + .2)), (x, .2, z * (Z + .5)), .19, S, seg=32, bev=.02); b.cyl((x, .2, z * (Z + .45)), (x, .2, z * (Z + 1.6)), .16, m["shell"], seg=32)
        for sx in (-1, 1): b.cyl((sx * 1.45, .2, 0), (sx * 1.60, .2, 0), .40, K, seg=40, bev=.02); b.cyl((sx * 1.60, .2, 0), (sx * 2.45, .2, 0), .34, K, seg=40, bev=.03)
        b.done(s.root); p = Part("spool")
        for x0, x1 in ((-.64, -.36), (.36, .64), (-1.55, -1.20), (1.20, 1.55)): p.cyl((x0, 0, 0), (x1, 0, 0), .212, S, seg=48, bev=.008); [p.cyl((x0 + .06 + k * .07, 0, 0), (x0 + .068 + k * .07, 0, 0), .2135, m["cast"], seg=48) for k in range(3)]
        p.cyl((-1.8, 0, 0), (1.8, 0, 0), .095, S, seg=36); s.sp = p.done(s.root)
        PI_ = lambda n, mt, pts, r=.10: T.Pipe(n, m[mt], r, s.root, 16).set(pts); s.P0 = PI_("P", "hot", [(0, .12, -2.6), (0, .12, -1.6), (0, .12, -.9), (0, .12, -.24)])
        s.run = [PI_("PB", "hot", [(0, .12, -.30), (.02, .10, -.14), (.12, .04, -.155), (.30, .02, -.155), (.40, .05, .0), (.48, .11, .20), (.5, .12, .45), (.5, .12, 1.2), (.5, .12, 2.6)]), PI_("AT", "cool", [(-.5, .12, 2.6), (-.5, .12, 1.2), (-.5, .12, .45), (-.52, .11, .20), (-.62, .04, .155), (-.80, .02, .0), (-.93, .06, -.15), (-1.0, .12, -.30), (-1.0, .12, -1.2), (-1.0, .12, -2.6)])]
        s.idle = []
        for x, z0, z1 in ((-.5, .22, 2.6), (.5, .22, 2.6), (-1, -2.6, -.22), (1, -2.6, -.22)): q = Part("idle"); q.cyl((x, .14, z0), (x, .14, z1), .10, m["cools"], seg=20); s.idle.append(q.done(s.root))
    def set(s, x, opened): s.sp.location.x = .29 * x; s.run[0].o.hide_render = s.run[1].o.hide_render = not opened; s.idle[0].hide_render = s.idle[1].hide_render = opened; s.idle[2].hide_render = opened
class Ram:
    """Cylinder cut open along its length, 5x life size: bore 0.60, rod 0.42. Base at x = 0."""
    B, RD, LN = .30, .215, 4.6
    def __init__(s, m, parent=None):
        s.root = empty("ram", parent=parent); A, C, S, K = m["arm"], m["cut"], m["steel"], m["black"]; b = Part("tube"); a0, a1 = -100, 75
        b.sector(s.B, s.B + .085, a0, a1, 0, s.LN, A, 48); [b.sector(s.B - .002, s.B + .087, a, a + 1.2, 0, s.LN, C, 2) for a in (a0 - 1, a1)]
        b.cyl((-.35, 0, 0), (0, 0, 0), s.B + .085, A, seg=56, bev=.02); b.cyl((-.62, -.26, 0), (-.62, .26, 0), .34, A, seg=44, bev=.03); b.cyl((-.62, -.28, 0), (-.62, .28, 0), .17, S, seg=32, bev=.01)
        b.sector(s.RD + .004, s.B + .15, a0, a1, s.LN - .30, s.LN + .22, K, 48, .012); [b.sector(s.RD + .002, s.B + .152, a, a + 1.2, s.LN - .30, s.LN + .22, C, 2) for a in (a0 - 1, a1)]
        for k in range(3): b.sector(s.RD + .001, s.RD + .03, a0 - 1.5, a1 + 1.5, s.LN - .2 + k * .13, s.LN - .15 + k * .13, m["white"], 48)
        b.sector(s.B - .05, s.B + .09, 0, 360, .0, .05, S, 48)
        for x in (.28, s.LN - .48): b.cyl((x, .06, s.B), (x, .06, s.B + .22), .10, S, seg=6, bev=.01); b.cyl((x, .06, s.B + .2), (x, .06, s.B + .34), .085, S, seg=28, bev=.01)
        b.done(s.root); p = Part("rod"); p.cyl((0, 0, 0), (.34, 0, 0), s.B - .006, S, seg=64, bev=.012); [p.cyl((x, 0, 0), (x + .045, 0, 0), s.B - .001, mt, seg=64, bev=.004) for x, mt in ((.05, m["rubber"]), (.145, m["white"]), (.245, m["rubber"]))]; p.cyl((-.06, 0, 0), (.02, 0, 0), .13, S, seg=6, bev=.01); p.cyl((.33, 0, 0), (4.5, 0, 0), s.RD, m["chrome"], seg=64); p.cyl((4.35, 0, 0), (4.55, 0, 0), s.RD + .03, A, seg=48, bev=.02); p.cyl((4.82, -.26, 0), (4.82, .26, 0), .33, A, seg=44, bev=.03); p.cyl((4.82, -.28, 0), (4.82, .28, 0), .17, S, seg=32, bev=.01); s.rod = p.done(s.root)
        s.hot, s.cold = [], []
        q = Part("hot"); q.cyl((0, 0, 0), (1, 0, 0), s.B - .004, m["hots"], seg=48); s.hot = q.done(s.root); q = Part("cold"); q.sector(s.RD + .002, s.B - .004, 0, 360, 0, 1, m["cools"], 48); s.cold = q.done(s.root)
        s.pi, s.po = T.Pipe("pi", m["hot"], .062, s.root, 14), T.Pipe("po", m["cool"], .062, s.root, 14); s.pi.set([(-.5, .06, 2.4), (-.2, .06, 1.5), (.2, .06, 1.05), (.28, .06, .75), (.28, .06, .30)]); x = s.LN - .48; s.po.set([(x, .06, .30), (x, .06, .75), (x + .08, .06, 1.05), (x + .5, .06, 1.5), (x + .8, .06, 2.4)])
    def set(s, x): s.rod.location.x = x; slide(s.hot, .05, x); slide(s.cold, x + .34, s.LN - .30)
def dial():
    """Gauge face 0..400 bar, drawn once."""
    from PIL import Image, ImageDraw, ImageFont; Z = 1400; im = Image.new("RGB", (Z, Z), (244, 243, 238)); d = ImageDraw.Draw(im); F = lambda n, z: ImageFont.truetype(f"/usr/share/fonts/opentype/inter/{n}.otf", z); c = Z / 2; A = lambda v: math.radians(225 - 270 * v / 400)
    d.arc((90, 90, Z - 90, Z - 90), 360 - math.degrees(A(350)), 360 - math.degrees(A(400)), fill=(214, 40, 30), width=46)
    for k in range(0, 401, 10): a = A(k); L = 92 if k % 50 == 0 else 46; r = c - 100; d.line([(c + r * math.cos(a), c - r * math.sin(a)), (c + (r - L) * math.cos(a), c - (r - L) * math.sin(a))], fill=(18, 20, 24), width=16 if k % 50 == 0 else 6)
    for k in range(0, 401, 50): a = A(k); r = c - 262; d.text((c + r * math.cos(a), c - r * math.sin(a)), str(k), font=F("Inter-Bold", 88), fill=(18, 20, 24), anchor="mm")
    d.text((c, c + 330), "bar", font=F("Inter-SemiBold", 110), fill=(18, 20, 24), anchor="mm"); p = bpy.path.abspath("//") or ""; im.save("build/assets/dial.png")
def gauge(m, at, r=.34):
    """Pressure gauge facing -Y. Returns set(bar)."""
    import os
    if not os.path.exists("build/assets/dial.png"): dial()
    e = empty("gauge", at); p = Part("gbody"); q = lambda a: M.Rotation(a, 3, "X")
    p.cyl((0, .02, 0), (0, .16, 0), r * 1.08, m["steel"], seg=72, bev=.015)
    o = Part("bez"); o.sector(r * .97, r * 1.12, 0, 360, -.045, .05, m["chrome"], 80, .014); o = o.done(e); o.rotation_euler[2] = R(90); p.cyl((0, .09, -r), (0, .09, -r - .20), .055, m["brass"], seg=6, bev=.008); p.cyl((0, .09, -r - .18), (0, .09, -r - .34), .042, m["brass"], seg=24, bev=.006); p.box((0, .09, -r - .44), (.34, .24, .24), m["cast"], bev=.025)
    for s in (-1, 1): p.cyl((s * .17, .09, -r - .44), (s * .27, .09, -r - .44), .085, m["steel"], seg=6, bev=.01); p.cyl((s * .27, .09, -r - .44), (s * .36, .09, -r - .44), .065, m["steel"], seg=28, bev=.008); p.tube([(s * .36, .09, -r - .44), (s * 2.2, .25, -r - .50)], .052, m["rubber"], 20)
    p.done(e); mt = bpy.data.materials.new("dial"); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath("build/assets/dial.png"), check_existing=True); nt.links.new(t.outputs[0], b.inputs["Base Color"]); nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .25
    me = bpy.data.meshes.new("dial"); ring = [(math.cos(TAU * i / 96), math.sin(TAU * i / 96)) for i in range(96)]; me.from_pydata([(r * x, .012, r * z) for x, z in ring], [], [tuple(range(96))]); uv = me.uv_layers.new(); uv.data.foreach_set("uv", [.5 + .5 * k for q in ring for k in q]); me.materials.append(mt); o = bpy.data.objects.new("dial", me); bpy.context.scene.collection.objects.link(o); o.parent = e
    n = Part("needle"); n.verts([(-.014, 0, -.07), (.014, 0, -.07), (.004, 0, r * .80), (-.004, 0, r * .80)], [(0, 1, 2, 3)], m["red"]); n.cyl((0, -.012, 0), (0, .006, 0), .032, m["black"], seg=32, bev=.004); n = n.done(e, loc=(0, -.012, 0)); 
    def set_(bar): n.rotation_euler[1] = R(-135 + 270 * bar / 400)
    return set_
def tyre(m, at, turn=0):
    """205/55 R16 car tyre: 632 mm across, 205 mm wide; axle along local Y."""
    e = empty("tyre", at); e.rotation_euler[2] = R(turn); p = Part("ty"); RU = m["rubber"]; pr = [(.205, .070), (.222, .086), (.262, .101), (.292, .098), (.309, .084), (.315, .060), (.316, 0)]; pr = pr + [(r, -y) for r, y in pr[-2::-1]]; n = 120; vs = [(r * math.cos(TAU * i / n), y, r * math.sin(TAU * i / n)) for i in range(n) for r, y in pr]; k = len(pr); p.verts(vs, [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(k - 1)], RU)
    for i in range(64):
        a = TAU * i / 64; rot = M.Rotation(-a, 3, "Y")
        for y, sk, w in ((-.066, .25, .030), (-.024, -.2, .034), (.024, .2, .034), (.066, -.25, .030)): p.box(rot @ V((.3165, y, 0)), (.012, w, .024), RU, rot @ M.Rotation(sk, 3, "X"), .003)
    AL = m["chrome"]; prf = [(.208, .088), (.200, .078), (.188, .070), (.182, .02), (.180, -.06), (.205, -.088)]; vs = [(r * math.cos(TAU * i / n), -y, r * math.sin(TAU * i / n)) for i in range(n) for r, y in prf]; k = len(prf); p.verts(vs, [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(k - 1)], m["steel"])
    for i in range(5):
        a = TAU * i / 5 + .3
        for d in (-.13, .13): q = M.Rotation(-(a + d), 3, "Y"); p.box(q @ V((.115, -.055, 0)), (.150, .028, .024), m["steel"], q, .008)
    p.cyl((0, -.075, 0), (0, -.01, 0), .052, m["steel"], seg=40, bev=.01); [p.cyl((.034 * math.cos(a), -.079, .034 * math.sin(a)), (.034 * math.cos(a), -.05, .034 * math.sin(a)), .007, m["chrome"], seg=6) for a in np.linspace(0, TAU, 5, endpoint=False)]; p.cyl((0, .0, 0), (0, .03, 0), .145, m["cast"], seg=56, bev=.004); p.done(e, 30); return e
