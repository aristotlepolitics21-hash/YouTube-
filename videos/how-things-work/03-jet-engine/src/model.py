"""High-bypass turbofan and a generic twin-jet, built from code. X is the engine axis, air flows towards +X, Z up, metres; fan face at x = 0.
Sizes and stage counts follow the CFM56-7B class: 1.55 m fan with 24 blades, 3 booster, 9 compressor, 1 + 4 turbine stages."""
import math, os, bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix as M
from geo import *; from geo import _nodes, _noise, _ramp, _bump, _coord
XRAY = []; FLOW = []; AS = os.path.abspath("build/assets"); FIRE = []
# ------------------------------------------------------------- materials
def gloss(name, col, rough=.28, coat=.5, metal=0):
    m, nt, p = _nodes(name); n = _noise(nt, 3, 5, _coord(nt), .6); d = tuple(c * .86 for c in col); nt.links.new(_ramp(nt, n, [(.35, d), (.65, col)]), p.inputs["Base Color"]); nt.links.new(_ramp(nt, n, [(.3, g(rough)), (.7, g(rough + .10))]), p.inputs["Roughness"]); p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .08; p.inputs["Metallic"].default_value = metal; return m
def heat(name, col, em, k):
    """Metal that glows; k is the emission strength."""
    m, nt, p = _nodes(name); n = _noise(nt, 9, 5, _coord(nt), .65); p.inputs["Metallic"].default_value = .9; p.inputs["Roughness"].default_value = .42; p.inputs["Base Color"].default_value = (*col, 1); nt.links.new(_ramp(nt, n, [(.3, tuple(c * .45 for c in em)), (.7, em)]), p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = k; return m
def air_mat():
    """Plain glowing streak; its ends fade by getting thinner, which renders much faster than transparency."""
    m = bpy.data.materials.new("air"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "col"; e.inputs[1].default_value = 1.5; nt.links.new(a.outputs["Color"], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); return m
def fire_mat(name="fire", k=2.1):
    """Flame for a tapered body along +X: blue root, yellow-white heart, orange ragged tongues; see-through towards its edges."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); t = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); tc = N("ShaderNodeTexCoord"); uv = N("ShaderNodeUVMap"); sp = N("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
    def math_(op, a, b, c=False):
        q = N("ShaderNodeMath"); q.operation = op; q.use_clamp = c
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: L(x, q.inputs[i])
        return q.outputs[0]
    v = N("ShaderNodeValue"); FIRE.append(v); mp = N("ShaderNodeMapping"); L(tc.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (.36, 1, 1); cb = N("ShaderNodeCombineXYZ"); L(v.outputs[0], cb.inputs[0]); oi = N("ShaderNodeObjectInfo"); L(oi.outputs["Random"], cb.inputs[1]); ad = N("ShaderNodeVectorMath"); ad.operation = "SUBTRACT"; L(mp.outputs[0], ad.inputs[0]); L(cb.outputs[0], ad.inputs[1]); n = _noise(nt, 62, 3, ad.outputs[0], .6)
    lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; core = math_("SUBTRACT", 1, lw.outputs["Facing"]); u = sp.outputs[0]; heart = math_("SUBTRACT", math_("ADD", math_("MULTIPLY", core, .75), math_("MULTIPLY", n, .9)), math_("MULTIPLY", u, .62))
    col = _ramp(nt, heart, [(.15, (1, .07, .003)), (.42, (1, .24, .015)), (.66, (1, .52, .10)), (.9, (1, .80, .42))]); mc = N("ShaderNodeMix"); mc.data_type = "RGBA"; L(_ramp(nt, u, [(.02, g(1)), (.16, g(0))]), mc.inputs[0]); L(col, mc.inputs[6]); mc.inputs[7].default_value = (.10, .30, 1, 1); L(mc.outputs[2], e.inputs[0]); e.inputs[1].default_value = k
    al = math_("MULTIPLY", math_("POWER", core, .9), _ramp(nt, math_("SUBTRACT", n, math_("MULTIPLY", u, .36)), [(.14, g(0)), (.40, g(1))]), True); L(al, mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m
def pbr(name, tex, scale=.5, tint=None):
    m, nt, p = _nodes(name); L = nt.links.new; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; L(tc.outputs["Object"], mp.inputs[0])
    def im(n, cs): k = nt.nodes.new("ShaderNodeTexImage"); k.image = bpy.data.images.load(f"{AS}/{tex}_{n}.jpg", check_existing=True); k.image.colorspace_settings.name = cs; L(mp.outputs[0], k.inputs[0]); return k.outputs[0]
    c = im("col", "sRGB")
    if tint: x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; L(c, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); c = x.outputs[2]
    L(c, p.inputs["Base Color"]); L(im("rough", "Non-Color"), p.inputs["Roughness"]); _bump(nt, p, im("disp", "Non-Color"), .35, .02); return m
def mats():
    d = dict(fan=steel("fan", (.78, .80, .84), .30), ti=steel("ti", (.46, .47, .50), .26), st=steel("st", (.62, .63, .65), .26), stat=steel("stat", (.34, .36, .40), .34), lip=steel("lip", (.90, .91, .93), .10), cowl=gloss("cowl", (.80, .82, .85)), blue=gloss("blue", (.012, .07, .26)), liner=plain("liner", (.13, .14, .16), .55, .3), case=gloss("case", (.36, .38, .41), .36, .1, .6), cut=plain("cut", (.62, .045, .02), .42), hotc=steel("hotc", (.42, .30, .22), .36), hotm=steel("hotm", (.55, .42, .32), .30), plug=steel("plug", (.34, .29, .26), .40),
        shaft=steel("shaft", (.80, .62, .30), .22), white=plain("white", (.85, .85, .84), .35), black=plain("black", (.015, .016, .018), .45), pipe=steel("pipe", (.55, .55, .56), .25), ghost=ghost("ghost", (.45, .65, .90), .03), glow=heat("glow", (.42, .22, .13), (1, .11, .006), .95), warm=heat("warm", (.40, .25, .16), (1, .12, .01), .35), air=air_mat(), fire=fire_mat(), glass=plain("glass", (.01, .012, .016), .08), liner2=steel("liner2", (.50, .38, .28), .38))
    for k in ("air", "fire", "glow", "warm"): d[k].cycles.emission_sampling = "NONE"
    for x in d.values():                                     # fine surface noise is invisible at this size: keep it cheap
        for n in list(x.node_tree.nodes):
            if n.type == "TEX_NOISE" and x.name != "fire": n.inputs["Detail"].default_value = min(2, n.inputs["Detail"].default_value)
            if n.type == "BUMP" and x.name.split(".")[0] not in ("white", "cowl"): [x.node_tree.links.remove(l) for l in list(n.outputs[0].links)]
    return d
# ------------------------------------------------------------- shapes
def mesh(name, vs, fs, mats_, parent=None, mi=None, angle=40, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in vs], [], fs); [me.materials.append(x) for x in mats_]
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=R(angle)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def rev(name, prof, mat, cut=None, a=(0, 360), parent=None, n=128, angle=35):
    """Closed (x, r) outline swept about X. a: degrees kept, 0 = +Y, 90 = up, 180 = -Y."""
    full = a[1] - a[0] > 359.9; n = max(6, int(n * (a[1] - a[0]) / 360)); A = np.radians(np.linspace(a[0], a[1], n + 1)[:n if full else None]); k = len(prof); P = np.array(prof, float); vs = np.concatenate([np.stack([P[:, 0], P[:, 1] * math.cos(t), P[:, 1] * math.sin(t)], 1) for t in A]); c = len(A); fs, mi = [], []
    for i in range(c if full else c - 1):
        for j in range(k): fs.append((i * k + j, ((i + 1) % c) * k + j, ((i + 1) % c) * k + (j + 1) % k, i * k + (j + 1) % k)); mi.append(0)
    if not full: fs += [tuple(range(k))[::-1], tuple((c - 1) * k + j for j in range(k))]; mi += [1, 1]
    o = mesh(name, vs, fs, [mat, cut or mat], parent, mi, angle); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def shell(fo, fi, x0, x1, n=24): X = np.linspace(x0, x1, n); return [(x, float(fo(x))) for x in X] + [(x, float(fi(x))) for x in X[::-1]]
def foil(c, th, cam, side, ns=9):
    """Aerofoil loop in (along chord, normal); cam = bulge / chord, side = +1 or -1."""
    s = (1 - np.cos(np.linspace(0, np.pi, ns))) / 2; t = th * 5 * (.2969 * np.sqrt(s) - .126 * s - .3516 * s**2 + .2843 * s**3 - .095 * s**4); m = side * cam * 4 * s * (1 - s); return np.concatenate([np.stack([s - .5, m + t], 1), np.stack([s - .5, m - t], 1)[-2:0:-1]]) * c
def blade(r0, r1, c, st, th, cam, side=-1, nr=5, ns=9, sweep=0, lean=0):
    """Blade pointing up (+Z). c, st (stagger, degrees from the axis), th, cam are (root, tip)."""
    vs = []
    for k in range(nr):
        u = k / (nr - 1); q = foil(c[0] + (c[1] - c[0]) * u, th[0] + (th[1] - th[0]) * u, cam[0] + (cam[1] - cam[0]) * u, side, ns); s = math.radians(-(st[0] + (st[1] - st[0]) * u)); r = r0 + (r1 - r0) * u; vs.append(np.stack([q[:, 0] * math.cos(s) - q[:, 1] * math.sin(s) + sweep * math.sin(math.pi * u), q[:, 0] * math.sin(s) + q[:, 1] * math.cos(s) + lean * u, np.full(len(q), r)], 1))
    k = len(vs[0]); fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(nr - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple((nr - 1) * k + j for j in range(k))]; return np.concatenate(vs), fs
def ring(name, b, n, x, mat, parent=None, keep=None, phase=0):
    """n copies of a blade about X; keep = (a0, a1) leaves only blades inside that angle range."""
    v, f = b; vs, fs, k = [], [], 0
    for i in range(n):
        d = 360 * i / n + phase
        if keep and not any(keep[0] + 1 < d + o < keep[1] - 1 for o in (0, 360, -360)): continue
        t = math.radians(d - 90); c, s = math.cos(t), math.sin(t); vs.append(np.stack([v[:, 0] + x, v[:, 1] * c - v[:, 2] * s, v[:, 1] * s + v[:, 2] * c], 1)); fs += [tuple(j + k for j in q) for q in f]; k += len(v)
    return mesh(name, np.concatenate(vs), fs, [mat], parent)
I_ = lambda *p: (lambda x: np.interp(x, [q[0] for q in p], [q[1] for q in p]))
def smooth(*p):
    from scipy.interpolate import PchipInterpolator; f = PchipInterpolator([q[0] for q in p], [q[1] for q in p]); lo, hi = p[0][0], p[-1][0]; return lambda x: f(np.clip(x, lo, hi))
RO = smooth((-.72, .80), (-.66, .772), (-.5, .757), (-.1, .785), (.35, .785), (.6, .80), (1.2, .79), (1.9, .74), (2.25, .71))   # bypass outer wall
RN = smooth((-.72, .80), (-.70, .842), (-.60, .90), (-.35, .97), (.0, 1.015), (.5, 1.03), (1.0, 1.0), (1.7, .87), (2.25, .722))  # nacelle skin
RI = smooth((.42, .458), (.6, .49), (.9, .54), (1.3, .56), (1.8, .55), (2.3, .50), (2.88, .395))                             # core cowl
CO = smooth((.42, .452), (.75, .435), (.90, .37), (1.02, .305), (1.60, .262), (1.68, .318), (1.84, .318), (1.90, .318), (2.03, .322), (2.12, .35), (2.5, .455), (2.88, .385))  # core outer
CI = smooth((-.36, .0), (-.30, .07), (0, .25), (.25, .305), (.42, .34), (.75, .345), (.90, .27), (1.02, .20), (1.60, .232), (1.68, .205), (1.84, .205), (1.90, .248), (2.03, .252), (2.12, .262), (2.5, .275), (2.88, .235), (3.2, .03))
class Jet:
    """gone = degrees cut away from the fixed parts, e.g. (100, 232); hide = names of parts to leave out; ghostly = parts drawn as see-through shells."""
    def __init__(s, m, gone=None, hide=(), ghostly=(), parent=None, hot=False, full=True):
        s.root = empty("jet", parent=parent); s.m = m; keep = (gone[1], gone[0] + 360) if gone else (0, 360); kb = keep if gone else None; s.g = {}; s.lp, s.hp = [], []
        def G(n): s.g[n] = empty(n, parent=s.root); return s.g[n]
        mt = lambda part, k: m["ghost"] if part in ghostly else m[k]; C = m["cut"]; on = lambda n: n not in hide
        def spin(gname, which): e = empty(gname + "_r", parent=s.g[gname]); (s.lp if which == "lp" else s.hp).append(e); return e
        if on("nacelle"):
            e = G("nacelle"); X = np.linspace(-.60, -.02, 14); cc = lambda p: mt("nacelle", p); hid = C if "nacelle" not in ghostly else m["ghost"]
            a = np.linspace(-.60, -.72, 9); rev("lip", [(x, float(RN(x))) for x in a] + [(x, float(RO(x))) for x in a[::-1][1:]] + [(-.60, float(RO(-.60)) + .012), (-.61, .86)], cc("lip"), hid, keep, e); rev("inl", shell(lambda x: RO(x) + .018, RO, -.598, .28, 14), cc("liner"), hid, keep, e); rev("cw1", shell(RN, lambda x: RN(x) - .016, -.598, .74, 20), cc("cowl"), hid, keep, e)
            rev("bk", [(-.56, float(RO(-.56))+ .018), (-.55, float(RO(-.55)) + .018), (-.55, .895), (-.56, .893)], cc("st"), hid, keep, e)
            for x in (.10, .46): rev("fr", [(x, .815), (x + .03, .815), (x + .03, float(RN(x)) - .018), (x, float(RN(x)) - .018)], cc("st"), hid, keep, e)
        if on("sleeve"): e = G("sleeve"); hid = C if "sleeve" not in ghostly else m["ghost"]; rev("slv", shell(RN, RO, .755, 2.25, 22), mt("sleeve", "cowl"), hid, keep, e); rev("slb", [(.752, float(RN(.752)) + .001), (.80, float(RN(.80)) + .002), (.80, .95), (.752, .95)], mt("sleeve", "blue"), hid, keep, e)
        if on("fan"):
            e = G("fan"); r = spin("fan", "lp"); ring("fanb", blade(.245, .776, (.19, .255), (24, 60), (.075, .030), (.085, .03), nr=12, ns=13, sweep=-.022), 24, .02, m["fan"], r)
            rev("disc", [(-.09, .225), (.13, .272), (.13, .10), (-.09, .10)], m["ti"], None, parent=r); X = np.linspace(-.40, -.085, 14); pr = lambda x: .226 * ((x + .402) / .317)**.62 if x > -.402 else 0; rev("spin", [(x, max(.002, pr(x))) for x in X] + [(-.085, .002)], m["black"], None, parent=r)
            U = np.linspace(0, 1, 40); sw = []; [sw.extend([(x, (pr(x) + .0025) * math.cos(t), (pr(x) + .0025) * math.sin(t)), (x + .030, (pr(x + .030) + .0025) * math.cos(t + .05), (pr(x + .030) + .0025) * math.sin(t + .05))]) for u in U for x, t in ((-.392 + .25 * u, 7.5 * u),)]; mesh("swirl", sw, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(39)], [m["white"]], r)
        if on("fancase"):
            e = G("fancase"); rev("fc", shell(lambda x: RO(x) + .034, RO, .285, .752, 10), mt("fancase", "case"), C, keep, e); ring("ogv", blade(.478, .795, (.11, .12), (-12, -12), (.09, .08), (.06, .06), 1, nr=4), 44, .62, mt("fancase", "st"), e, kb)
            rev("split", [(.405, .455), (.46, .470), (.752, .512), (.752, .49), (.46, .452)], mt("fancase", "st"), C, keep, e)
        if on("booster"):
            e = G("booster"); r = spin("booster", "lp"); X = np.linspace(.15, .74, 8); rev("bdrum", [(x, float(CI(x))) for x in X] + [(.74, .30), (.15, .24)], m["ti"], None, parent=r)
            for i in range(3): x = .475 + i * .098; ring("br", blade(float(CI(x)) - .01, float(CO(x)) - .003, (.052, .050), (38, 50), (.07, .04), (.06, .05), nr=3, ns=7), 68, x, m["st"], r); ring("bs", blade(float(CI(x)) + .002, float(CO(x)) + .006, (.042, .042), (-18, -18), (.08, .08), (.08, .08), 1, nr=2, ns=7), 76, x + .047, m["stat"], e, kb)
            rev("bcase", shell(lambda x: CO(x) + .014, CO, .425, .80, 10), m["case"], C, keep, e)
        if on("hpc"):
            e = G("hpc"); r = spin("hpc", "hp"); X = np.linspace(1.0, 1.61, 12); rev("hdrum", [(x, float(CI(x))) for x in X] + [(1.61, .17), (1.0, .15)], m["ti"], None, parent=r); rev("goose", shell(lambda x: CO(x) + .014, CO, .80, 1.0, 9), m["case"], C, keep, e); rev("goosei", shell(CI, lambda x: CI(x) - .012, .76, .995, 9), m["case"], C, keep, e)
            for i in range(9): x = 1.035 + i * .062; c = .036 - .0012 * i; ring("hr", blade(float(CI(x)) - .008, float(CO(x)) - .002, (c, c), (34, 48), (.08, .05), (.06, .05), nr=3, ns=7), 40 + 5 * i, x, m["st"], r); ring("hs", blade(float(CI(x)) + .002, float(CO(x)) + .005, (c * .8, c * .8), (-20, -20), (.09, .09), (.09, .09), 1, nr=2, ns=7), 46 + 5 * i, x + .031, m["stat"], e, kb)
            rev("hcase", shell(lambda x: CO(x) + .016, CO, 1.0, 1.62, 14), m["case"], C, keep, e)
            for x in (1.0, 1.2, 1.40, 1.60): rev("flg", [(x, float(CO(x)) + .012), (x + .018, float(CO(x)) + .012), (x + .018, float(CO(x)) + .038), (x, float(CO(x)) + .038)], m["st"], C, keep, e)
        if on("comb"):
            e = G("comb"); rev("ccase", [(1.625, .285), (1.66, .352), (1.88, .352), (1.88, .338), (1.67, .338), (1.64, .285)], m["case"], C, keep, e); rev("lo", [(1.668, .306), (1.70, .318), (1.85, .314), (1.87, .310), (1.87, .304), (1.85, .307), (1.70, .310), (1.674, .300)], m["liner2"], C, keep, e); rev("li", [(1.668, .222), (1.70, .212), (1.85, .222), (1.87, .248), (1.87, .241), (1.85, .214), (1.70, .204), (1.664, .216)], m["liner2"], C, keep, e); rev("dome", [(1.664, .218), (1.672, .218), (1.672, .304), (1.664, .304)], m["hotc"], None, parent=e); rev("icase", [(1.625, .19), (1.88, .19), (1.88, .18), (1.625, .18)], m["case"], C, keep, e)
            p = Part("noz"); h = Part("holes"); ok = lambda d: not gone or any(keep[0] + 3 < d + o < keep[1] - 3 for o in (0, 360, -360))
            for i in range(20):
                d = 18 * i + 9; 
                p.cyl(polar(.262, d, 1.640), polar(.262, d, 1.692), .019, m["st"], r2=.025, seg=20); p.cyl(polar(.262, d, 1.690), polar(.262, d, 1.6935), .015, m["black"], seg=16); p.cyl(polar(.262, d, 1.690), polar(.262, d, 1.699), .006, m["shaft"], seg=12)
                if not ok(d): p.tube([polar(.262, d, 1.655), polar(.285, d, 1.652), polar(.318, d, 1.650)], .008, m["pipe"], 8)
                if ok(d): p.tube([polar(.262, d, 1.655), polar(.31, d, 1.650), polar(.385, d, 1.650)], .008, m["pipe"], 8); p.cyl(polar(.350, d, 1.650), polar(.372, d, 1.650), .020, m["st"], seg=6)
                for j, x in enumerate((1.735, 1.785, 1.83)):
                    for dd in (0, 9):
                        q = d + dd + 4.5 * (j % 2)
                        if ok(q): r_ = (.0075, .0055, .0075)[j]; h.cyl(polar(.3005 + .007, q, x), polar(.3235, q, x), r_, m["black"], seg=12); h.cyl(polar(.2105, q, x), polar(.2235, q, x), r_, m["black"], seg=12)
            p.done(e); h.done(e); s.fl = []; fv, ff, fu = s.flame()
            for i in range(20):
                d = 18 * i + 9; o = mesh("flame", fv, ff, [m["fire"]], e); u = o.data.uv_layers.new(); u.data.foreach_set("uv", np.array([fu[o.data.loops[k].vertex_index] for k in range(len(o.data.loops))], np.float32).ravel()); o.location = polar(.262, d, 1.692); o.rotation_euler[0] = R(d - 90); o.visible_shadow = False; s.fl.append(o)
        if on("hpt"):
            e = G("hpt"); r = spin("hpt", "hp"); H = m["glow"] if hot else m["hotm"]; ring("ngv", blade(.244, .316, (.045, .045), (-42, -42), (.16, .16), (.14, .14), -1, nr=2, ns=9), 42, 1.905, m["warm"] if hot else m["hotc"], e, kb); ring("hptb", blade(.247, .315, (.040, .038), (24, 34), (.17, .12), (.17, .13), 1, nr=4, ns=11), 80, 1.968, H, r); rev("hdisc", [(1.945, .247), (1.99, .249), (1.985, .22), (1.975, .12), (1.995, .09), (1.94, .09), (1.958, .12), (1.95, .22)], m["hotc"], None, parent=r); rev("hsh", [(1.60, .17), (1.945, .125), (1.945, .11), (1.60, .155)], m["ti"], None, parent=r); rev("hpc_", shell(lambda x: CO(x) + .016, CO, 1.88, 2.045, 6), m["case"], C, keep, e)
        if on("lpt"):
            e = G("lpt"); r = spin("lpt", "lp")
            for i in range(4): x = 2.125 + i * .098; ring("lv", blade(float(CI(x)) - .002, float(CO(x)) + .004, (.036, .040), (-32, -32), (.12, .10), (.13, .12), -1, nr=2, ns=9), 74, x - .046, m["hotc"], e, kb); ring("lb", blade(float(CI(x)), float(CO(x)) - .003, (.036, .034), (16, 34), (.11, .07), (.15, .10), 1, nr=4, ns=9), 84, x, m["hotm"], r); rev("ld", [(x - .02, float(CI(x))), (x + .02, float(CI(x))), (x + .008, .22), (x + .008, .10), (x - .008, .10), (x - .008, .22)], m["hotc"], None, parent=r)
            rev("ldr", [(2.105, .225), (2.45, .235), (2.45, .215), (2.105, .205)], m["hotc"], None, parent=r); rev("lcase", shell(lambda x: CO(x) + .016, CO, 2.045, 2.52, 12), m["case"], C, keep, e)
        if on("shaft"): e = G("shaft"); r = spin("shaft", "lp"); rev("lps", [(.02, .098), (2.44, .098), (2.44, .060), (.02, .060)], m["shaft"], None, parent=r, n=64); p = Part("marks"); [p.sector(.0975, .1000, a, a + 16, .15, 2.35, m["ti"], 3) for a in range(0, 360, 60)]; p.done(r)
        if on("cowl"): rev("ccowl", shell(RI, lambda x: RI(x) - .012, .752, 2.88, 26), mt("cowl", "case"), C if "cowl" not in ghostly else m["ghost"], keep, G("cowl"))
        if on("nozzle"): e = G("nozzle"); rev("noz", shell(lambda x: CO(x) + .008, CO, 2.52, 2.88, 9), m["plug"], C, keep, e); X = np.linspace(2.52, 3.2, 14); rev("plug", [(x, float(CI(x))) for x in X] + [(3.2, .002), (2.52, .002)], m["plug"], None, parent=e); ring("tv", blade(.272, .458, (.09, .09), (0, 0), (.10, .10), (0, 0), 1, nr=2), 12, 2.60, m["plug"], e, kb)
    def flame(s, L=.195, r=.024, n=24, k=16):
        """Two nested tapered bodies, so the heart is denser than the edge."""
        vs, uv, fs = [], [], []
        for q0, l0 in ((1., 1.), (.55, .72)):
            b = len(vs)
            for i in range(n):
                u = i / (n - 1); q = q0 * r * (.40 + 1.7 * u**.55) * (1 - u)**.75 * 1.15 + .0003
                for j in range(k): a = TAU * j / k; f = 1 + .55 * u * noise.noise(V((u * 4 + q0 * 9, math.cos(a) * 1.3, math.sin(a) * 1.3))); vs.append((u * L * l0, q * f * math.cos(a), q * f * math.sin(a))); uv.append((u, j / k))
            fs += [(b + i * k + j, b + i * k + (j + 1) % k, b + (i + 1) * k + (j + 1) % k, b + (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
        return vs, fs, uv
    def spin(s, deg, hp=1.35):
        """Seen from the front the fan turns anticlockwise, as on the real engine. Both shafts turn the same way, the inner one faster."""
        for e in s.lp: e.rotation_euler[0] = -R(deg)
        for e in s.hp: e.rotation_euler[0] = -R(deg * hp)
def fire(t):
    for i, n in enumerate(FIRE): n.outputs[0].default_value = t * .9
# ------------------------------------------------------------- moving air
BO = smooth((-2.6, 1.15), (-1.6, .98), (-.9, .80), (-.6, .735), (-.3, .735), (0, .76), (.6, .775), (1.2, .765), (1.9, .72), (2.25, .695), (3.2, .70), (5, .78)); BI = smooth((-2.6, .44), (-.9, .40), (-.3, .40), (0, .44), (.35, .475), (.6, .515), (.9, .565), (1.3, .585), (1.8, .575), (2.3, .525), (2.9, .47), (5, .48))
KO = smooth((-2.6, .42), (-.9, .385), (-.3, .385), (0, .41), (.35, .425), (.75, .420), (.90, .355), (1.02, .295), (1.60, .255), (1.68, .30), (1.9, .305), (2.03, .312), (2.12, .335), (2.5, .44), (2.88, .375), (3.4, .36), (5, .42)); KI = smooth((-2.6, .03), (-.9, .05), (-.42, .09), (-.3, .14), (0, .28), (.42, .355), (.75, .36), (.90, .285), (1.02, .212), (1.60, .238), (1.68, .222), (1.9, .256), (2.03, .262), (2.12, .275), (2.5, .29), (2.88, .25), (3.4, .12), (5, .05))
class Air:
    """Streaks that travel along the two real flow paths; colour shows temperature (blue cold, orange hot)."""
    def __init__(s, mat, n, core, x0, x1, speed=1.6, w=.0055, ln=.26, seed=1, ang=(0, 360), parent=None, hotx=1.68, alpha=.9, lw=(.06, .94)):
        r = np.random.default_rng(seed); s.n, s.core, s.x0, s.x1, s.v, s.w, s.ln, s.hx, s.al = n, core, x0, x1, speed, w, ln, hotx, alpha; s.p = r.random(n); s.f = np.sqrt(r.uniform(lw[0]**2, lw[1]**2, n)); s.a = np.radians(r.uniform(*ang, n)); s.k = r.uniform(.7, 1.3, n); s.sv = 1 + .25 * r.uniform(-1, 1, n); s.M = 9; fs = []
        for i in range(n):
            for j in range(s.M - 1):
                for k in range(4): b = i * s.M * 4; fs.append((b + j * 4 + k, b + j * 4 + (k + 1) % 4, b + j * 4 + 4 + (k + 1) % 4, b + j * 4 + 4 + k))
        s.o = mesh("air", np.zeros((n * s.M * 4, 3)), fs, [mat], parent, angle=180); s.o.visible_shadow = s.o.visible_diffuse = False; s.c = s.o.data.color_attributes.new("col", "FLOAT_COLOR", "POINT")
    def set(s, t, gate=None, eye=None):
        """gate: optional x limit beyond which no air is drawn yet."""
        Ln = s.x1 - s.x0 + s.ln; h = s.x0 + ((s.p + t * s.v * s.sv / Ln) % 1) * Ln; u = np.linspace(-1, 0, s.M); X = np.clip(h[:, None] + u * s.ln * s.k[:, None], s.x0, s.x1); lo, hi = ((KI, KO) if s.core else (BI, BO)); rr = lo(X) + (hi(X) - lo(X)) * s.f[:, None]
        sw = np.interp(X, [0, .25, .62, .72], [0, .18, .30, .30]) if not s.core else np.interp(X, [0, .4, .8, 1.0, 1.62, 1.9, 2.5], [0, .2, .35, .45, 1.0, 1.25, 1.6]); A = s.a[:, None] - sw * 0 - sw; w = s.w * np.sin(np.pi * np.clip((u + 1) * .86 + .08, 0, 1))[None] ** .7 * np.ones((s.n, 1)); w[(np.abs(X - np.roll(X, 1, 1)) < 1e-6)] = 0
        if gate is not None: w = w * (X < gate)
        w = w * np.sqrt(np.clip((X - s.x0) / .25, 0, 1) * np.clip((s.x1 - X) / .35, 0, 1))
        P = np.stack([X, rr * np.cos(A), rr * np.sin(A)], -1)
        if eye is not None: d = np.linalg.norm(P - np.array(eye), axis=-1); w = w * np.clip((d - .5) / 2.2, 0, 1)
        er = np.stack([0 * X, np.cos(A), np.sin(A)], -1); et = np.stack([0 * X, -np.sin(A), np.cos(A)], -1); q = np.stack([P + er * w[..., None], P + et * w[..., None], P - er * w[..., None], P - et * w[..., None]], 2).reshape(-1, 3); s.o.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
        H = np.clip((X - .9) / (s.hx - .9), 0, 1) if s.core else 0 * X; B = np.clip((X - s.hx) / .06, 0, 1) if s.core else 0 * X; c0, c1, c2 = np.array((.03, .30, 1.0)), np.array((.55, .45, .75)), np.array((1.0, .26, .02)); col = c0 + (c1 - c0) * H[..., None]; col = col * (1 - B[..., None]) + c2 * B[..., None]; al = 0 * X + 1; c = np.concatenate([col, al[..., None]], -1).repeat(4, axis=1).reshape(-1, 4) if False else np.repeat(np.concatenate([col, al[..., None]], -1).reshape(-1, 4), 4, axis=0); s.c.data.foreach_set("color", c.astype(np.float32).ravel()); s.o.data.update()
# ------------------------------------------------------------- airliner
def loft(name, secs, mat, parent=None, caps=True, angle=40):
    k = len(secs[0]); vs = [p for q in secs for p in q]; fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(secs) - 1) for j in range(k)]
    if caps: fs += [tuple(range(k))[::-1], tuple((len(secs) - 1) * k + j for j in range(k))]
    o = mesh(name, vs, fs, [mat], parent, None, angle); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def wing(name, st, mat, parent, vertical=False, mir=1):
    """st: list of (span, leading-edge x, chord, height, thickness)."""
    S = []
    for y, x, c, z, th in st: q = foil(c, th, .015, 1, 15); S.append([(x + c / 2 + a, mir * (z + b), y) if vertical else (x + c / 2 + a, mir * y, z + b) for a, b in q])
    return loft(name, S, mat, parent, angle=50)
class Plane:
    """Generic twin-jet, 39.5 m long, 35.8 m span. Engine axis sits at (EX, ±EY, EZ)."""
    EX, EY, EZ = 12.1, 4.83, -2.05
    def __init__(s, m, gear=True, engines=(1, -1), **jet):
        s.root = empty("plane"); Wt, B = m["cowl"], m["blue"]; P = [(0, .03, -.62), (.12, .30, -.60), (.5, .68, -.50), (1.2, 1.08, -.34), (2.2, 1.44, -.17), (3.4, 1.72, -.05), (5, 1.88, 0), (8, 1.88, 0), (26, 1.88, 0), (29, 1.78, .10), (32, 1.45, .38), (35, 1.0, .78), (37.5, .52, 1.15), (38.9, .20, 1.38), (39.2, .05, 1.42)]; X = np.concatenate([np.linspace(0, 5, 26), np.linspace(5.5, 26, 24), np.linspace(26.5, 39.2, 26)]); from scipy.interpolate import PchipInterpolator as PI; fr, fz = PI([p[0] for p in P], [p[1] for p in P]), PI([p[0] for p in P], [p[2] for p in P]); A = np.linspace(0, TAU, 56, endpoint=False)
        loft("fus", [[(x, fr(x) * math.cos(a), fz(x) + fr(x) * 1.06 * math.sin(a)) for a in A] for x in X], Wt, s.root)
        W = Part("win")
        for sg in (-1, 1):
            for i in range(44):
                x = 6.1 + i * .508; r = float(fr(x)); 
                if x < 28.3: z = .42; y = math.sqrt(max(0, r * r - (z / 1.06)**2)); W.box((x, sg * (y - .012), z), (.25, .04, .36), m["glass"], M.Rotation(sg * .22, 3, "X"), .010)
            for x0, x1, z0, z1 in ((1.62, 2.18, .36, .80), (2.24, 2.85, .40, .88), (2.91, 3.35, .44, .86)):
                f = lambda x, z: (x, sg * (math.sqrt(max(.0, float(fr(x))**2 - ((z - float(fz(x))) / 1.06)**2)) + .012), z); U = np.linspace(0, 1, 7); g_ = [f(x0 + .20 * v + (x1 - x0 - .22 * v) * u, z0 + (z1 - z0) * v) for v in U for u in U]; W.verts(g_, [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(6) for j in range(6)], m["glass"])
        W.done(s.root)
        for sg in (-1, 1):
            wing("wing", [(1.0, 12.6, 7.6, -1.15, .15), (1.9, 13.2, 6.9, -1.10, .14), (5.9, 15.6, 4.35, -.72, .12), (11, 18.25, 3.0, -.22, .11), (16.6, 21.2, 1.65, .36, .10)], Wt, s.root, mir=sg); wing("wl", [(.36, 21.2, 1.65, 16.6, .10), (.70, 21.55, 1.45, 16.95, .09), (1.5, 22.15, 1.05, 17.25, .08), (2.75, 22.9, .6, 17.6, .08)], B, s.root, True, sg); wing("hst", [(.3, 33.3, 3.6, 1.0, .10), (7.1, 37.2, 1.25, 1.75, .09)], Wt, s.root, mir=sg)
            e = empty("eng", (s.EX, sg * s.EY, s.EZ), s.root); wing("pyl", [(.86, .15, 2.9, 0, .09), (1.02, .45, 3.3, 0, .085), (1.30, 1.15, 4.1, 0, .07), (1.55, 2.1, 3.6, 0, .06)], Wt, e, True)
            if sg in engines: j = Jet(m, parent=e, **jet); setattr(s, "jl" if sg < 0 else "jr", j)
        wing("fin", [(1.5, 29.2, 7.6, 0, .09), (2.6, 32.1, 5.1, 0, .10), (8.4, 37.1, 2.1, 0, .09)], B, s.root, True); loft("belly", [[(x, 1.95 * w * math.cos(a), -1.25 + .95 * w * math.sin(a)) for a in A] for x, w in ((11.3, .1), (12, .6), (13.5, .95), (16, 1.0), (19.5, .96), (21.5, .6), (22.5, .1))], Wt, s.root)
        if gear:
            p = Part("gear"); K, S = m["black"], m["st"]
            for x, y, r, h in ((4.3, 0, .34, .17), (18.9, 2.86, .56, .24), (18.9, -2.86, .56, .24)):
                zt = -3.62 + r; p.cyl((x, y, zt), (x + .1, y, -1.2), .10, S, seg=18); p.cyl((x, y - .5, zt), (x, y + .5, zt), .07, S, seg=16)
                for d in (-.40, .40): p.cyl((x, y + d - h / 2 - .06, zt), (x, y + d + h / 2 + .06, zt), r, K, seg=48, bev=.06); p.cyl((x, y + d - h / 2 - .066, zt), (x, y + d + h / 2 + .066, zt), r * .52, S, seg=32)
            p.done(s.root)
    def spin(s, d):
        for k in ("jl", "jr"):
            if hasattr(s, k): getattr(s, k).spin(d)
def flow(v): pass
