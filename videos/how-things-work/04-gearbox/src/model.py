"""Five-speed, three-shaft, constant-mesh gearbox built from code. X is the shaft axis (engine at -X, wheels at +X), Z up, 1 unit = 10 cm.
Main shaft at z = 0, countershaft at z = -A. Tooth counts give 3.50, 2.08, 1.39, 1 (direct) and 0.84. Reverse is left out."""
import math, os, bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix as M
from geo import *; from geo import _nodes, _noise, _ramp, _coord
XRAY = []; FLOW = []; AS = os.path.abspath("build/assets")
A = .80; BETA = math.radians(24); ND = 36; PD = 360 / ND
#            main z, counter z, x, side the dog teeth face
GEARS = dict(inp=(22, 34, .30, 1), g3=(26, 29, .92, -1), g2=(31, 23, 1.30, 1), g1=(34, 15, 1.92, -1), g5=(20, 37, 2.81, -1))
SYNC = dict(s34=.61, s12=1.61, s5=2.50); GATE = {1: ("s12", 1), 2: ("s12", -1), 3: ("s34", 1), 4: ("s34", -1), 5: ("s5", 1)}; RAILY = dict(s12=.10, s34=0., s5=-.10); LOCK = {1: "g1", 2: "g2", 3: "g3", 4: "inp", 5: "g5"}
TR = .088; RZ = .76; PIV = V((1.61, 0, 1.16))
# ------------------------------------------------------------- materials
def metal(name, col, rough=.28, act=(1., .36, .05)):
    """Satin ground steel with an oily coat; node 'act' slides the colour to orange to show the power path."""
    m, nt, p = _nodes(name); n = _noise(nt, 7, 2, _coord(nt), .6); p.inputs["Metallic"].default_value = 1; nt.links.new(_ramp(nt, n, [(.3, g(rough)), (.7, g(rough + .14))]), p.inputs["Roughness"])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.name = "act"; x.inputs[0].default_value = 0; x.inputs[6].default_value = (*col, 1); x.inputs[7].default_value = (*act, 1); nt.links.new(x.outputs[2], p.inputs["Base Color"]); return m
def cast(name="cast", col=(.50, .51, .53)):
    m, nt, p = _nodes(name); n = _noise(nt, 26, 2, _coord(nt), .7); b = _noise(nt, 2.2, 2, _coord(nt), .6); p.inputs["Metallic"].default_value = .75; nt.links.new(_ramp(nt, b, [(.3, tuple(c * .72 for c in col)), (.7, col)]), p.inputs["Base Color"]); nt.links.new(_ramp(nt, n, [(.3, g(.44)), (.7, g(.62))]), p.inputs["Roughness"])
    k = nt.nodes.new("ShaderNodeBump"); k.inputs["Strength"].default_value = .25; k.inputs["Distance"].default_value = .006; nt.links.new(n, k.inputs["Height"]); nt.links.new(k.outputs[0], p.inputs["Normal"]); return m
def mats():
    d = dict(cast=cast(), cut=plain("cut", (.60, .05, .025), .45), sleeve=metal("sleeve", (.035, .20, .72), .26), brass=metal("brass", (.86, .60, .20), .24), dog=metal("dog", (.70, .71, .74), .24), rail=metal("rail", (.62, .63, .66), .20), fork=metal("fork", (.40, .41, .44), .40), bear=metal("bear", (.50, .52, .55), .22), ball=metal("ball", (.85, .86, .88), .10), dark=plain("dark", (.02, .021, .024), .5), chrome=metal("chrome", (.88, .89, .91), .08), leather=plain("leather", (.050, .046, .044), .42), white=plain("white", (.86, .86, .84), .4), rub=plain("rub", (.03, .03, .032), .7))
    for k in GEARS: d["m_" + k] = metal("m_" + k, (.70, .71, .74), .25)
    d["main"] = metal("main", (.76, .77, .79), .22); d["cnt"] = metal("cnt", (.40, .44, .52), .27); return d
def act(m, k, u): m[k].node_tree.nodes["act"].inputs[0].default_value = u
# ------------------------------------------------------------- meshes
def stack(name, rings, mat, parent=None, angle=32, closed=True):
    """Rings of (K, 3) points joined into a closed tube; every ring has the same K."""
    K = len(rings[0]); n = len(rings); v = np.concatenate(rings); j = np.arange(K); jn = (j + 1) % K; f = []
    for i in range(n if closed else n - 1): a, b = i * K, ((i + 1) % n) * K; f.append(np.stack([a + j, b + j, b + jn, a + jn], 1))
    f = np.concatenate(f); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(mat); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=R(angle)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def wedge(name, rings, mats_, parent, a0, a1):
    """Same as stack, but the columns between angles a0 and a1 (degrees) are left out and the two cut faces painted with the second material."""
    P = np.stack(rings); an = np.degrees(np.arctan2(P[0, :, 2], P[0, :, 1])) % 360; K = P.shape[1]; c = np.where((an >= a1) | (an <= a0))[0]; c = c[np.argsort((an[c] - a1) % 360)]; P = P[:, c]; n, k = P.shape[:2]; fs = [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(k - 1)]; fs += [tuple(i * k for i in range(n)), tuple(i * k + k - 1 for i in range(n))]; o = solid(name, P.reshape(-1, 3), fs, mats_, parent, 32, [0] * (n * (k - 1)) + [1, 1]); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); return o
def ring3(x, r, a): r = np.broadcast_to(r, a.shape); return np.stack([np.full(a.shape, x), r * np.cos(a), r * np.sin(a)], 1)
inv = lambda a: np.tan(a) - a
def involute(z, mt, nf=6, back=.965, top=1.0):
    """Radius and angle of one gear outline, z teeth of transverse module mt, a tooth centred on angle 0."""
    rp = z * mt / 2; al = math.atan(math.tan(R(20)) / math.cos(BETA)); rb = rp * math.cos(al); ra, rf = rp + mt * .92 * top, rp - mt * 1.12; rr = np.linspace(rf + mt * .12, ra - mt * .05, nf); q = np.arccos(np.clip(rb / np.maximum(rr, rb), 0, 1)); h = math.pi / (2 * z) * back + inv(al) - inv(q); h = np.maximum(h, .10 * mt / rp); p = math.pi / z; ft = (h[0] + (p - h[0]) * .35)
    a = np.concatenate([[-p], [-ft], -h, [-h[-1] * .80], [0], [h[-1] * .80], h[::-1], [ft]]); r = np.concatenate([[rf], [rf], rr, [ra], [ra], [ra], rr[::-1], [rf]]); k = np.arange(z)[:, None] * 2 * math.pi / z; return np.tile(r, z), (a[None] + k).ravel(), rp, ra, rf
def gear(name, z, mt, w, hand, bore, mat, parent, x=0, boss=None, web=.030):
    r, a, rp, ra, rf = involute(z, mt); tw = lambda u: hand * u * math.tan(BETA) / rp; c = .014; X = [-w / 2, -w / 2 + c] + list(np.linspace(-w / 2, w / 2, 6)[1:-1]) + [w / 2 - c, w / 2]; R_ = []
    for i, u in enumerate(X): R_.append(ring3(x + u, np.minimum(r, ra - .016) if i in (0, len(X) - 1) else r, a + tw(u)))
    bo = boss or bore + .075; ri = rf - .035; side = lambda s: [(w / 2, rf - .012)] + ([(w / 2, ri), (w / 2 - web, ri - .008), (w / 2 - web, bo + .008), (w / 2, bo)] if ri > bo + .05 else []) + [(w / 2, bore + .006), (w / 2 - .006, bore)]
    for u, q in side(1): R_.append(ring3(x + u, q, a + tw(w / 2)))
    for u, q in side(1)[::-1]: R_.append(ring3(x - u, q, a + tw(-w / 2)))
    return stack(name, R_, mat, parent)
def teeth(n, r0, r1, half=.25, phase=0.):
    """Trapezoid spline outline: (radius, angle) with n teeth, tooth half-width as a part of the pitch."""
    p = 2 * math.pi / n; h = half * p; a = np.array([-p / 2, -h * 1.25, -h * .80, 0, h * .80, h * 1.25]); r = np.array([r0, r0, r1, r1, r1, r0]); k = np.arange(n)[:, None] * p; return np.tile(r, n), (a[None] + k).ravel() + phase, np.tile(np.array([0, -1, -1, 0, 1, 1.]), n) * h
def pinch(a, d, u): return a - d * u                                          # u = 1 pulls each tooth to a point
def splined(name, x0, x1, r0, r1, rin, mat, parent, n=ND, half=.25, phase=0., tip=(0, 0), ln=.016, cut=None, red=None):
    """External splines on a ring; tip = pointed tooth ends at (x0, x1)."""
    r, a, d = teeth(n, r0, r1, half, phase); S = [(x0, tip[0] * .9), (x0 + ln, 0), (x1 - ln, 0), (x1, tip[1] * .9)]; L = [ring3(x, r, pinch(a, d, u)) for x, u in S]; L += [ring3(x1, r0 - .004, a), ring3(x1, rin, a), ring3(x0, rin, a), ring3(x0, r0 - .004, a)]; return wedge(name, L, [mat, red], parent, *cut) if cut else stack(name, L, mat, parent)
def rev(name, prof, mat, parent=None, n=96, angle=35, arc=None):
    """Closed (x, r) outline swept about X; arc = (from, to) degrees leaves the rest out."""
    P = np.array(prof, float)
    if arc is None: a = np.linspace(0, 2 * math.pi, n, endpoint=False); return stack(name, [ring3(x, r, a) for x, r in P], mat, parent, angle)
    A_ = np.radians(np.linspace(*arc, max(4, int(n * (arc[1] - arc[0]) / 360)))); k = len(P); vs = [(x, r * math.cos(t), r * math.sin(t)) for t in A_ for x, r in P]; fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(A_) - 1) for j in range(k)] + [tuple(range(k)), tuple((len(A_) - 1) * k + j for j in range(k))[::-1]]; return solid(name, vs, fs, mat, parent, angle)
def solid(name, vs, fs, mat, parent=None, angle=35, mi=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in vs], [], fs); [me.materials.append(q) for q in (mat if isinstance(mat, list) else [mat])]
    if mi: me.polygons.foreach_set("material_index", mi)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=R(angle)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def bearing(m, x, z, r0, r1, parent, n=11, w=.13):
    for a, b in ((r0, r0 + .035), (r1 - .035, r1)): rev("race", [(x - w / 2, a), (x - w / 2, b), (x + w / 2, b), (x + w / 2, a)], m["bear"], parent).location.z = z
    p = Part("balls"); rm = (r0 + r1) / 2; [p.sph((x, rm * math.cos(i * TAU / n), z + rm * math.sin(i * TAU / n)), (r1 - r0) / 2 - .030, m["ball"], 2) for i in range(n)]; p.done(parent)
# ------------------------------------------------------------- pieces of one synchroniser; u = +1 faces +X
def dogring(m, mat, x, u, parent, arc=None):
    """Dog teeth and friction cone, fixed to a gear. x = centre of the synchroniser, u = side."""
    s = lambda q: x + u * q; a, b = sorted((s(.142), s(.190))); o = splined("dogs", a, b, .252, .276, .15, mat, parent, tip=(1, 0) if u > 0 else (0, 1)); c = rev("cone", [(s(.086), .150), (s(.086), .212), (s(.144), .232), (s(.215), .232), (s(.215), .150)], m["dog"], parent); return o, c
def blocker(m, x, u, parent, cut=None):
    s = lambda q: x + u * q; a, b = sorted((s(.106), s(.136))); e = empty("blk", parent=parent); splined("btee", a, b, .254, .276, .245, m["brass"], e, tip=(1, 1), ln=.010, cut=cut, red=m["cut"]); rev("bring", [(s(.080), .2145), (s(.080), .246), (s(.136), .248), (s(.136), .2335)], m["brass"], e, arc=(cut[1], cut[0] + 360) if cut else None)
    for i in range(0 if cut else 3): p = Part("lug"); p.sector(.246, .262, i * 120 - 9, i * 120 + 9, *sorted((s(.082), s(.108))), m["brass"]); p.done(e)
    return e
def sleeve(m, x, parent, mat=None, cut=None):
    w = .10; r, a, d = teeth(ND, .281, .256, .24, math.pi / ND); mt = mat or m["sleeve"]; out = [(-w, .290), (-w, .332), (-w + .012, .344), (-.040, .344), (-.036, .312), (.036, .312), (.040, .344), (w - .012, .344), (w, .332), (w, .290)]
    L = [ring3(x + u, q, a) for u, q in out] + [ring3(x + u, r, pinch(a, d, k)) for u, k in ((w, .9), (w - .016, 0), (-w + .016, 0), (-w, .9))]; return wedge("sleeve", L, [mt, m["cut"]], parent, *cut) if cut else stack("sleeve", L, mt, parent)
def hub(m, x, parent):
    w = .074; r, a, d = teeth(ND, .2545, .278, .24); L = [ring3(x - w, r, a), ring3(x + w, r, a)] + [ring3(x + u, q, a) for u, q in ((w, .245), (w, .232), (w - .03, .225), (w - .03, .185), (w, .18), (w, .125), (-w, .125), (-w, .18), (-w + .03, .185), (-w + .03, .225), (-w, .232), (-w, .245))]; stack("hub", L, m["main"], parent)
    for i in range(3): p = Part("key"); q = R(60 + i * 120); p.box((x, .262 * math.cos(q), .262 * math.sin(q)), (.11, .040, .030), m["rail"], rot=rx(60 + i * 120 - 90), bev=.006); p.done(parent)
# ------------------------------------------------------------- the gearbox
class Box:
    """Everything turns from one number, the countershaft angle: gears follow their tooth counts, the main shaft follows the gear it is locked to."""
    def __init__(s, m, case=True, front=False, forks=True, lever=True, bell=False, only=None, counter=True, prop=False, cut=None):
        s.m = m; s.root = empty("box"); E = lambda n, x=0, z=0: empty(n, (0, 0, z), s.root); s.cnt = E("cnt", z=-A); s.main = E("main"); s.g = {}; s.sl = {}; s.bl = {}; W = .18; only = only or list(GEARS)
        for k, (z2, z1, x, u) in GEARS.items():
            if k not in only: continue
            mt = 2 * A / (z1 + z2); e = s.g[k] = E(k); M_ = m["m_" + k]; gear(k, z2, mt, W, -1, .137, M_, e, x, boss=.245 if k != "g5" else .2); sx = {"inp": "s34", "g3": "s34", "g2": "s12", "g1": "s12", "g5": "s5"}[k]; dogring(m, M_, SYNC[sx], -u, e)
            if counter: gear("c" + k, z1, mt, W, 1, .10, m["cnt"], s.cnt, x, boss=.2)
        for k, x in SYNC.items():
            if not any({"inp": "s34", "g3": "s34", "g2": "s12", "g1": "s12", "g5": "s5"}[q] == k for q in s.g): continue
            hub(m, x, s.main); q = cut if k == "s12" else None; s.sl[k] = sleeve(m, x, s.main, cut=q); s.bl[k] = {u: blocker(m, x, u, s.main, (q[0] + 12, q[1] - 0) if q and u > 0 else None) for u in ((-1, 1) if k != "s5" else (1,))}
        if "inp" in s.g:
            e = s.g["inp"]; rev("ishaft", [(-1.25, 0.001), (-1.25, .075), (-1.02, .075), (-1.02, .125), (.215, .125), (.215, .001)], m["m_inp"], e, 64); splined("isp", -1.0, -.62, .125, .145, .05, m["m_inp"], e, 22)
        rev("mshaft", [(.34, .001), (.34, .085), (.46, .085), (.46, .128), (2.95, .128), (2.95, .115), (3.42, .115), (3.42, .001)], m["main"], s.main, 64)
        for x0, x1 in ((.685, .825), (1.02, 1.20), (1.69, 1.82), (2.03, 2.42), (2.58, 2.71)): splined("msp", x0, x1, .126, .141, .05, m["main"], s.main, 24)
        rev("flange", [(3.28, .10), (3.28, .17), (3.40, .17), (3.42, .30), (3.50, .30), (3.50, .05)], m["main"], s.main, 72); p = Part("fb"); [p.cyl((3.37, .235 * math.cos(q), .235 * math.sin(q)), (3.41, .235 * math.cos(q), .235 * math.sin(q)), .034, m["rail"], seg=6) for q in (R(45 + 90 * i) for i in range(4))]; p.done(s.main)
        if counter: rev("cshaft", [(-.03, .001), (-.03, .11), (.14, .11), (.14, .155), (2.95, .155), (2.95, .11), (3.13, .11), (3.13, .001)], m["cnt"], s.cnt, 64)
        if prop:
            rev("prop", [(3.50, .05), (3.50, .29), (3.57, .29), (3.60, .15), (3.95, .15), (4.0, .24), (9.5, .24), (9.5, .05)], m["main"], s.main, 64)
        if case: s.case = s.casing(1, bell); [bearing(m, x, z, r0, r1, s.root) for x, z, r0, r1 in ((.03, 0, .125, .29), (3.10, 0, .115, .29), (.05, -A, .11, .25), (3.05, -A, .11, .25))]
        if front: s.front = s.casing(-1, bell)
        s.fk = {}; s.lev = None
        if forks: s.forks(only)
        if lever: s.lever()
        s.set(0)
    def casing(s, side, bell):
        """Half of the cast case, side = +1 is the far half. Cut faces are red."""
        m = s.m; par = empty("case", parent=s.root); t = .075; r = .66; zt, zb = .34, -A - .02; n = 20
        def outline(k): a = [(k * math.cos(q), zt + k * math.sin(q)) for q in np.linspace(math.pi / 2, 0, n)]; return [(side * y, z) for y, z in a + [(k * math.cos(q), zb + k * math.sin(q)) for q in np.linspace(0, -math.pi / 2, n)]]
        O, I = outline(r + t), outline(r); X = [-.15, 3.24]; K = len(O); P = O + I[::-1]; N = len(P); vs = [(x, y, z) for x in X for y, z in P]; fs, mi = [], []
        for j in range(N): fs.append((j, (j + 1) % N, N + (j + 1) % N, N + j)); mi.append(1 if j in (K - 1, N - 1) else 0)
        for o in (0, N): fs += [(o + j, o + j + 1, o + N - 2 - j, o + N - 1 - j) for j in range(K - 1)]; mi += [0] * (K - 1)
        solid("shell", vs, fs, [m["cast"], m["cut"]], par, 30, mi)
        for x0, x1 in ((-.15, -.06), (3.16, 3.24)):                                  # end walls with openings for the shafts
            H = [(0, .295), (-A, .255)]; c = .0; seg = []; ya = [side * 0]; z_ = [zt + r]; path = [(0, zt + r)]
            pts = [(0., zt + r)] + [(y, z) for y, z in outline(r + .01)[1:-1]] + [(0., zb - r)]
            for zc, hr in sorted(H, key=lambda h: h[0]): pts += [(side * hr * math.cos(q), zc + hr * math.sin(q)) for q in np.linspace(-math.pi / 2, math.pi / 2, 16)]
            k = len(pts); vs = [(x, y, z) for x in (x0, x1) for y, z in pts]; fs = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)]; cutf = {k - 1, 0 + len(outline(r)) - 1, len(outline(r)) + 15, len(outline(r)) - 1 + 32}; mi = [0, 0] + [1 if abs(pts[j][0]) < 1e-6 and abs(pts[(j + 1) % k][0]) < 1e-6 else 0 for j in range(k)]; o = solid("wall", vs, fs, [m["cast"], m["cut"]], par, 30, mi)
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free()
        p = Part("ribs"); q = r + t
        for x in (.25, .85, 1.45, 2.05, 2.65): p.box((x, side * (q + .02), -.25), (.05, .10, 1.05), m["cast"], bev=.02); p.sector(q - .01, q + .05, *((-90, 0) if side > 0 else (180, 270)), x - .025, x + .025, m["cast"])
        for x, z, rr in ((.55, .18, .10), (2.35, .18, .10), (1.15, -.62, .075), (2.35, -.80, .12)): p.cyl((x, side * (q - .01), z), (x, side * (q + .035), z), rr, m["cast"], seg=36, bev=.008); p.cyl((x, side * (q + .03), z), (x, side * (q + .07), z), rr * .5, m["rail"], seg=6)
        p.done(par)
        f = Part("flg")
        for z in (zt + r + t, zb - r - t):
            f.box((1.545, side * .035, z), (3.39, .07, .13), m["cast"], bev=.012)
            for x in np.linspace(.05, 3.04, 8):
                if abs(x - PIV.x) > .34 or z < 0: f.cyl((x, side * .07, z + .0), (x, side * .115, z), .038, m["rail"], seg=6)
        f.done(par); tz = zt + r + t - .02                                           # gear-lever turret
        arc = (0, 180) if side > 0 else (180, 360)
        def half(name, prof, mat): vs = [(PIV.x + rr * math.cos(R(d)), rr * math.sin(R(d)), zz) for d in np.linspace(*arc, 28) for rr, zz in prof]; k = len(prof); fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(27) for j in range(k)] + [tuple(range(k)), tuple(27 * k + j for j in range(k))]; solid(name, vs, fs, [mat, m["cut"]], par, 35, [0] * (27 * k) + [1, 1])
        half("turret", [(.30, tz - .05), (.30, tz + .05), (.20, tz + .10), (.155, tz + .22), (.10, tz + .22), (.12, tz + .05), (.20, tz - .05)], m["cast"])
        if bell:
            B = [(-.13, .74, 0), (-.35, .80, -.05), (-.75, 1.12, -.16), (-1.05, 1.34, -.20), (-1.05, 1.44, -.20), (-1.12, 1.44, -.20), (-1.12, 1.26, -.20), (-.75, 1.03, -.16), (-.35, .72, -.05), (-.15, .66, 0)]; a0 = (-90, 90) if side > 0 else (90, 270); vs = []; A_ = np.linspace(*a0, 48)
            for d in A_:
                for x, rr, zc in B: f = max(0, min(1, (x + .75) / .6)); c, s_ = math.cos(R(d)), math.sin(R(d)); y1, z1 = rr * c, zc + rr * s_; y2 = (r + t) * c; z2 = (zt if s_ > 0 else zb) + (r + t) * s_; vs.append((x, y1 * (1 - f) + y2 * f, z1 * (1 - f) + z2 * f))
            k = len(B); solid("bell", vs, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(47) for j in range(k)] + [tuple(range(k)), tuple(47 * k + j for j in range(k))], [m["cast"], m["cut"]], par, 35, [0] * (47 * k) + [1, 1])
        return par
    def forks(s, only):
        m = s.m
        for k, x in SYNC.items():
            if k not in s.sl: continue
            e = s.fk[k] = empty("fk", parent=s.root); y = RAILY[k]; p = Part("fork"); p.cyl((.0, y, RZ), (3.14, y, RZ), .036, m["rail"], seg=24)
            p.sector(.316, .345, -8, 188, x - .030, x + .030, m["fork"], n=40); p.sector(.345, .405, -4, 184, x - .030, x + .030, m["fork"], n=40, bev=.008)
            p.box((x, y * .6, .545), (.060, .15, .34), m["fork"], bev=.012); p.cyl((x - .075, y, RZ), (x + .075, y, RZ), .062, m["fork"], seg=28, bev=.008)
            for dx in (-.070, .070): p.box((PIV.x + dx, y, RZ + .045), (.040, .080, .12), m["fork"], bev=.008)
            p.box((PIV.x, y, RZ + .005), (.18, .080, .05), m["fork"], bev=.008); p.done(e)
    def lever(s):
        m = s.m; s.lev = empty("lev", PIV, s.root); p = Part("lever"); p.sph((0, 0, 0), .095, m["chrome"], 3); p.cyl((0, 0, -.06), (0, 0, -.36), .030, m["rail"], r2=.026, seg=20); p.sph((0, 0, -.345), .030, m["rail"], 2); p.cyl((0, 0, .05), (0, 0, 1.15), .036, m["chrome"], r2=.030, seg=24); p.done(s.lev); knob(m, s.lev, 1.25)
    def spin(s, c):
        """Angles (degrees) of every main-shaft gear for a countershaft angle c."""
        return {k: -90 - 360 * (.5 - z1 * (90 - c) / 360) / z2 for k, (z2, z1, x, u) in GEARS.items()}
    def set(s, c, psi=0., sh=None, sel=0., blk=None):
        """c: countershaft angle; psi: main-shaft angle; sh: {synchroniser: -1..1}; sel: sideways position of the lever (rail y); blk: {(synchroniser, side): (slide, twist)}"""
        sh = sh or {}; an = s.spin(c); s.cnt.rotation_euler[0] = R(c); s.main.rotation_euler[0] = R(psi)
        for k, e in s.g.items(): e.rotation_euler[0] = R(an[k])
        for k, o in s.sl.items():
            q = sh.get(k, 0.); o.location.x = q * TR
            if k in s.fk: s.fk[k].location.x = q * TR
            for u, b in s.bl[k].items(): b.location.x = u * .004 * max(0, q * u); b.rotation_euler[0] = 0
        if s.lev: x = max(sh.values(), key=abs, default=0.) * TR; L_ = .345; s.lev.rotation_euler = (math.asin(sel / L_), -math.asin(x / L_), 0)
def knob(m, par, z):
    """Gear knob with its H pattern."""
    vs = [(.030, -.17), (.075, -.165), (.085, -.10), (.135, -.02), (.155, .06), (.150, .12), (.118, .165), (.085, .176), (.001, .178)]; n = 48; o = solid("knob", [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z + q) for i in range(n) for r, q in vs], [(i * 9 + j, i * 9 + j + 1, ((i + 1) % n) * 9 + j + 1, ((i + 1) % n) * 9 + j) for i in range(n) for j in range(8)], m["leather"], par, 50); mm = o.modifiers.new("s", "SUBSURF"); mm.levels = mm.render_levels = 1
    p = Part("pat"); h = z + .1795; q = .0035; p.cyl((0, 0, h - .006), (0, 0, h - .001), .108, m["dark"], seg=48); p.sector
    for y in (-.045, 0, .045): p.box((0, y, h), (.085, .006, q), m["white"], bev=0)
    p.box((0, 0, h), (.006, .09, q), m["white"], bev=0); p.done(par)
    for tx, x, y in (("1", -.060, -.045), ("3", -.060, 0), ("5", -.060, .045), ("2", .060, -.045), ("4", .060, 0), ("R", .060, .045)):
        c = bpy.data.curves.new("t", "FONT"); c.body = tx; c.size = .040; c.align_x = c.align_y = "CENTER"; c.extrude = .0015; c.materials.append(m["white"]); o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.parent = par; o.location = (x, y, h); o.rotation_euler = (0, 0, R(90))
def console(m):
    """Plain dark centre console with a pleated boot, for the opening close-up. Returns the boot's mesh updater."""
    p = Part("cons"); z = PIV.z + .30; p.box((1.6, 0, z - .10), (5.4, 1.25, .12), m["rub"], bev=.05); p.box((1.58, 0, z - .045), (1.30, .98, .03), m["dark"], bev=.012); p.sph
    for y in (-.56, .56): p.box((1.6, y, z - .038), (5.2, .018, .012), m["chrome"], bev=.004)
    for i in range(5): p.box((.62, -.36 + i * .18, z - .03), (.16, .13, .04), m["dark"], bev=.015)
    p.done(); q = solid("trim", *torus(PIV.x, 0, z + .0, .40, .030), m["chrome"], None, 60); n, k = 64, 14; o = solid("boot", [(0, 0, 0)] * (n * k), [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(k - 1)], m["leather"], None, 80)
    def up(top):
        b = np.array((PIV.x, 0, z - .04)); T_ = np.array(top); u = np.linspace(0, 1, k); a = np.linspace(0, TAU, n, endpoint=False)[:, None]; r = (.35 * (1 - u)**1.25 + .055) * (1 + .085 * np.sin(u * 30) * (1 - u * .6) + .045 * np.sin(a * 4) * np.sin(u * math.pi)); c = b + (T_ - b) * u[:, None]; P = np.stack([c[:, 0] + r * np.cos(a), c[:, 1] + r * np.sin(a), np.broadcast_to(c[:, 2], r.shape)], 2); o.data.vertices.foreach_set("co", P.ravel().astype(np.float32)); o.data.update()
    return up
def torus(x, y, z, r, t, n=64, k=12): return [(x + (r + t * math.cos(TAU * j / k)) * math.cos(TAU * i / n), y + (r + t * math.cos(TAU * j / k)) * math.sin(TAU * i / n), z + t * math.sin(TAU * j / k)) for i in range(n) for j in range(k)], [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)]
