"""22-tonne-class hydraulic excavator (generic design). +X forward, +Y left, Z up, metres. Dimensions from the maker's spec sheet:
track 4.45 m long, gauge 2.38, shoes 0.6, tail radius 2.83, cab top 2.96, body width 2.78, clearance 0.47."""
import math, os, random, bpy, bmesh
import numpy as np
from mathutils import Vector as V, Matrix as M, noise
from geo import *; from geo import _nodes, _noise, _ramp, _bump, _coord
import kin
_cache = {}; XRAY = []; FLOW = []
AS = os.path.abspath("build/assets")
# ---------------------------------------------------------------- materials
def dusty(name, col, rough=.32, wear=.5, dust=(.42, .31, .19), amount=.5, coat=.35, xray=False):
    """Machine paint: clear-coated, with dust lying on upward faces and low down, scratches and chips."""
    m, nt, p = _nodes(name); c = _coord(nt); L = nt.links.new
    n1 = _noise(nt, 2.2, 6, c, .7); n2 = _noise(nt, 14, 5, c, .75)
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sp.inputs[0]); ps = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], ps.inputs[0])
    def math_(op, a, b, c_=None):
        k = nt.nodes.new("ShaderNodeMath"); k.operation = op
        for i, v in enumerate((a, b, c_)):
            if v is None: continue
            if isinstance(v, (int, float)): k.inputs[i].default_value = v
            else: L(v, k.inputs[i])
        return k.outputs[0]
    up = math_("MAXIMUM", sp.outputs[2], 0); low = math_("MAXIMUM", math_("SUBTRACT", 1, math_("DIVIDE", ps.outputs[2], 1.5)), 0)
    f = math_("MULTIPLY", math_("ADD", math_("MULTIPLY", up, .75), math_("MULTIPLY_ADD", low, .8, .12)), math_("MULTIPLY", n1, 1.7 * amount)); f = _ramp(nt, math_("MULTIPLY_ADD", n2, .16, f), [(.18, g(0)), (.75, g(.9))])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(f, mx.inputs[0]); mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (*dust, 1)
    chip = _ramp(nt, n2, [(.74 - .05 * wear, g(0)), (.755, g(1))]); m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; L(chip, m2.inputs[0]); L(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (.16, .11, .08, 1); L(m2.outputs[2], p.inputs["Base Color"])
    L(math_("MULTIPLY_ADD", f, .5, rough), p.inputs["Roughness"]); p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .12; _bump(nt, p, n2, .08, .01)
    if xray: add_xray(m, nt, p, col)
    return m
def add_xray(m, nt, p, col):
    """Lets a panel fade from solid to a glassy shell through one shared value."""
    o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.35, .65, 1, 1); e.inputs[1].default_value = .55
    w = nt.nodes.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = .30; r = _ramp(nt, w.outputs["Facing"], [(.25, g(.035)), (.95, g(.75))]); gh = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(r, gh.inputs[0]); nt.links.new(t.outputs[0], gh.inputs[1]); nt.links.new(e.outputs[0], gh.inputs[2])
    v = nt.nodes.new("ShaderNodeValue"); XRAY.append(v); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(v.outputs[0], mx.inputs[0]); nt.links.new(p.outputs[0], mx.inputs[1]); nt.links.new(gh.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
def glass(name, tint=(.55, .68, .70), a=.16):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (*tint, 1); gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .03
    f = nt.nodes.new("ShaderNodeFresnel"); f.inputs[0].default_value = 1.5; k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = 1.1; k.inputs[2].default_value = a * .3; nt.links.new(f.outputs[0], k.inputs[0]); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(k.outputs[0], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def oil(name, col, emit=.9, alpha=.9, freq=5.0, flow=True):
    """Coloured oil with brighter pulses that travel along the pipe (UV.x = metres along the run)."""
    m, nt, p = _nodes(name); L = nt.links.new; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = .12; p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Alpha"].default_value = alpha; p.inputs["Emission Strength"].default_value = emit
    if flow:
        uv = nt.nodes.new("ShaderNodeUVMap"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], s.inputs[0]); v = nt.nodes.new("ShaderNodeValue"); FLOW.append(v); a = nt.nodes.new("ShaderNodeMath"); a.operation = "SUBTRACT"; L(s.outputs[0], a.inputs[0]); L(v.outputs[0], a.inputs[1])
        b = nt.nodes.new("ShaderNodeMath"); b.operation = "MULTIPLY"; L(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = freq; q = nt.nodes.new("ShaderNodeMath"); q.operation = "FRACT"; L(b.outputs[0], q.inputs[0]); r = _ramp(nt, q.outputs[0], [(0, g(.35)), (.45, g(.35)), (.8, g(2.2)), (1, g(.35))]); k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L(r, k.inputs[0]); k.inputs[1].default_value = emit; L(k.outputs[0], p.inputs["Emission Strength"])
    return m
def pbr(name, tex, scale=.5, disp=.6, tint=None, objco=True):
    m, nt, p = _nodes(name); L = nt.links.new; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; L(tc.outputs["Object"], mp.inputs[0])
    def im(n, cs):
        k = nt.nodes.new("ShaderNodeTexImage"); k.image = bpy.data.images.load(f"{AS}/{tex}_{n}.jpg", check_existing=True); k.image.colorspace_settings.name = cs; k.projection = "BOX"; k.projection_blend = .3; L(mp.outputs[0], k.inputs[0]); return k.outputs[0]
    col = im("col", "sRGB"); big = _noise(nt, .35, 4, tc.outputs["Object"], .6); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L(col, mx.inputs[6]); t = tint or (1, 1, 1); L(_ramp(nt, big, [(.3, tuple(.72 * x for x in t)), (.7, tuple(1.18 * x for x in t))]), mx.inputs[7]); L(mx.outputs[2], p.inputs["Base Color"])
    L(im("rough", "Non-Color"), p.inputs["Roughness"]); _bump(nt, p, im("disp", "Non-Color"), disp, .06); return m
def mats():
    Y = (.82, .375, .004)
    return dict(body=dusty("body", Y, amount=.24, xray=True), arm=dusty("arm", Y, amount=.20), under=dusty("under", (.035, .035, .038), .5, .8, amount=.50, coat=0), black=dusty("black", (.028, .028, .031), .42, .3, amount=.13, coat=.1), blackx=dusty("blackx", (.028, .028, .031), .42, .3, amount=.35, coat=.1, xray=True),
        track=steel("track", (.33, .30, .27), .42, .9), worn=steel("worn", (.60, .58, .55), .22, .25), bucket=dusty("bucket", (.10, .095, .09), .45, 1.2, amount=.34, coat=0), chrome=steel("chrome", (.88, .89, .91), .12), steel=steel("steel", (.55, .56, .58), .28), cast=paint("cast", (.16, .17, .18), .5, .5), castg=paint("castg", (.05, .16, .22), .4, .4), cut=plain("cut", (.62, .045, .02), .42), brass=steel("brass", (.72, .50, .20), .25),
        rubber=plain("rubber", (.02, .02, .022), .55), seat=plain("seat", (.03, .032, .036), .8), glass=glass("glass"), tube=ghost("tube", (.75, .85, .95), .02), shell=ghost("shell", (.45, .62, .80), .01), lamp=glow("lamp", (1, .93, .80), 5), red=plain("red", (.5, .02, .015), .25), white=plain("white", (.82, .82, .80), .3), stripe=plain("stripe", (.02, .02, .02), .4),
        hot=oil("hot", (.95, .17, .0), .42), cool=oil("cool", (.0, .13, .85), .42), hots=oil("hots", (.95, .17, .0), .30, .88, flow=False), cools=oil("cools", (.0, .13, .85), .30, .88, flow=False),
        soil=pbr("soil", "brown_mud_dry", .5, .9), soilb=pbr("soilb", "brown_mud_dry", .8, .8, (.82, .76, .70)), ground=pbr("ground", "dry_ground_rocks", .28, .7, (1.05, .98, .90)))
# ------------------------------------------------------------- mesh helpers
def prism(p, poly, y0, y1, mat, bev=.012, tf=None):
    """Side-plane polygon (x, z) extruded across Y, bevelled."""
    t = bmesh.new(); a = [t.verts.new((x, y0, z)) for x, z in poly]; b = [t.verts.new((x, y1, z)) for x, z in poly]; n = len(poly); t.faces.new(a); t.faces.new(b[::-1])
    for i in range(n): t.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    if bev: bmesh.ops.bevel(t, geom=[e for e in t.edges if e.calc_face_angle(0) > .5], offset=bev, segments=2, profile=.5, affect="EDGES")
    if tf: bmesh.ops.transform(t, matrix=tf, verts=t.verts)
    p._merge(t, mat); return p
def strip(p, E, h, w, mat):
    """Plate that follows a curved edge (x, z), as four clean faces per step."""
    n = len(E); rows = [[(x, -w, z - h), (x, w, z - h), (x, w, z + h), (x, -w, z + h)] for x, z in E]
    for k in range(4): vs = [q for r in rows for q in (r[k], r[(k + 1) % 4])]; p.verts(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], mat)
    for r in (rows[0], rows[-1]): p.verts(r, [(0, 1, 2, 3)], mat)
def plan(p, poly, z0, z1, mat, bev=.03):
    """Plan-view polygon (x, y) extruded up."""
    t = bmesh.new(); a = [t.verts.new((x, y, z0)) for x, y in poly]; b = [t.verts.new((x, y, z1)) for x, y in poly]; n = len(poly); t.faces.new(a[::-1]); t.faces.new(b)
    for i in range(n): t.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(t, faces=t.faces)
    if bev: bmesh.ops.bevel(t, geom=[e for e in t.edges if e.calc_face_angle(0) > .5], offset=bev, segments=3, profile=.5, affect="EDGES")
    p._merge(t, mat); return p
def spline(pts, n=10):
    P = [np.array(q, float) for q in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        for k in range(n): u = k / n; a, b, c, d = P[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u**3))
    return out + [P[-2]]
class Pipe:
    """Round pipe or hose along a path, UV.x in metres; the path can change every frame."""
    def __init__(s, name, mat, r, parent=None, seg=10): s.r, s.seg = r, seg; s.me = bpy.data.meshes.new(name); s.me.materials.append(mat); s.o = bpy.data.objects.new(name, s.me); bpy.context.scene.collection.objects.link(s.o); s.o.parent = parent
    def set(s, pts, smooth=8):
        P = np.array(spline(pts, smooth) if smooth else pts, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; u = np.cross(d[0], (0, 1, .01)); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .01 else np.array((1., 0, 0)); ring = []; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for q, t in zip(P, d): u = u - t * (u @ t); u /= np.linalg.norm(u); w = np.cross(t, u); ring.append([q + s.r * (math.cos(a) * u + math.sin(a) * w) for a in np.linspace(0, TAU, s.seg, endpoint=False)])
        n, k = len(P), s.seg; vs = np.array(ring).reshape(-1, 3)
        if len(s.me.vertices) != len(vs):
            s.me.clear_geometry(); s.me.from_pydata(vs.tolist(), [], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]); s.me.shade_smooth(); uv = s.me.uv_layers.new(name="UVMap")
            uv.data.foreach_set("uv", np.array([(L[i // k], 0) for i in (l.vertex_index for l in s.me.loops)], np.float32).ravel())
        else: s.me.vertices.foreach_set("co", vs.astype(np.float32).ravel())
        s.me.update(); return s
def bolts(p, pts, axis, r, mat, h=.02):
    for q in pts: q = V(q); p.cyl(q, q + V(axis) * h, r, mat, seg=6)
def pinboss(p, x, z, y, r, m, mat, w=.03):
    for s in (-1, 1): p.cyl((x, s * y, z), (x, s * (y + w), z), r, m[mat], seg=28, bev=.006); p.cyl((x, s * (y + w), z), (x, s * (y + w + .012), z), r * .55, m["worn"], seg=20, bev=.004); bolts(p, [(x + r * .72, s * (y + w), z)], (0, s, 0), .012, m["worn"], .012)
# ------------------------------------------------------------- undercarriage
def under(m, root):
    p = Part("under"); Zc, Rt, HL = .49, .40, 1.825
    for s in (-1, 1):
        y = s * 1.19
        per = 2 * HL * 2 + TAU * Rt; n = 49
        for i in range(n):
            d = per * (i + .5) / n
            if d < 2 * HL: x, z, a = -HL + d, Zc - Rt, 0
            elif d < 2 * HL + math.pi * Rt: q = (d - 2 * HL) / Rt; x, z, a = HL + Rt * math.sin(q), Zc - Rt * math.cos(q), -q
            elif d < 4 * HL + math.pi * Rt: u = d - 2 * HL - math.pi * Rt; x, z, a = HL - u, Zc + Rt - .035 * math.sin(math.pi * u / (2 * HL)) * abs(math.sin(math.pi * u / HL * 1.0)), math.pi
            else: q = (d - 4 * HL - math.pi * Rt) / Rt; x, z, a = -HL - Rt * math.sin(q), Zc + Rt * math.cos(q), math.pi - q
            r = M.Rotation(a, 3, "Y"); at = lambda v: V((x, y, z)) + r @ V(v)
            p.box(at((0, 0, -.035)), (.192, .60, .014), m["track"], r, .004)
            for k in (-.072, 0, .072): p.box(at((k, 0, -.058)), (.014, .60, .034), m["track"], r, .004)
            for q in (-.075, .075): p.box(at((0, q, .005)), (.20, .035, .07), m["track"], r, .008)
            bolts(p, [at((k, q, -.028)) for k in (-.04, .04) for q in (-.14, .14)], r @ V((0, 0, 1)), .014, m["track"], .016)
        prism(p, [(-1.45, .36), (1.35, .36), (1.45, .44), (1.38, .66), (1.0, .72), (-1.05, .72), (-1.5, .62)], y - .17, y + .17, m["under"], .02)
        for k in range(8): x = -1.38 + k * .39; p.cyl((x, y - .16, .215), (x, y + .16, .215), .078, m["under"], seg=22, bev=.01); [p.cyl((x, y + q * .11, .215), (x, y + q * .15, .215), .10, m["under"], seg=22, bev=.01) for q in (-1, 1)]; p.cyl((x, y + s * .16, .215), (x, y + s * .19, .215), .05, m["track"], seg=14, bev=.006); p.box((x, y, .31), (.14, .30, .10), m["under"], bev=.01)
        for x in (-.65, .65): p.cyl((x, y - .10, .80), (x, y + .10, .80), .07, m["under"], seg=20, bev=.01); p.box((x, y, .74), (.10, .10, .10), m["under"], bev=.01)
        p.cyl((HL, y - .05, Zc), (HL, y + .05, Zc), .345, m["under"], seg=44, bev=.02); p.cyl((HL, y - .11, Zc), (HL, y + .11, Zc), .29, m["track"], seg=44, bev=.02); p.cyl((HL, y - .19, Zc), (HL, y + .19, Zc), .09, m["under"], seg=24, bev=.01)
        p.cyl((-HL, y - .18, Zc), (-HL, y + .20, Zc), .245, m["under"], seg=36, bev=.02); p.cyl((-HL, y - .03, Zc), (-HL, y + .03, Zc), .315, m["track"], seg=44, bev=.008); bolts(p, [(-HL + .20 * math.cos(a), y + s * .20, Zc + .20 * math.sin(a)) for a in np.linspace(0, TAU, 12, endpoint=False)], (0, s, 0), .018, m["track"], .015)
        for k in range(21): a = TAU * k / 21; r = M.Rotation(-a, 3, "Y"); p.box(V((-HL, y, Zc)) + r @ V((.335, 0, 0)), (.07, .055, .055), m["track"], r, .015)
        for e in (-1, 1): prism(p, [(e * .25, .52), (e * .55, .50), (e * 1.15, .46), (e * 1.15, .66), (e * .45, .86), (e * .2, .86)], min(s * .45, s * 1.06), max(s * .45, s * 1.06), m["under"], .02)
        p.box((-.0, s * 1.37, .66), (.34, .05, .03), m["under"], bev=.006)
    p.box((0, 0, .70), (1.5, 1.3, .34), m["under"], bev=.04); p.cyl((0, 0, .84), (0, 0, 1.02), .68, m["under"], seg=60, bev=.01); p.cyl((0, 0, .93), (0, 0, .99), .72, m["track"], seg=60, bev=.005)
    return p.done(root)
# ------------------------------------------------------------- upper structure
def upper(m, root):
    p = Part("frame"); Y, B = m["body"], m["blackx"]
    plan(p, [(-1.95, -1.30), (1.05, -1.30), (1.10, -.45), (1.10, .40), (1.0, .40), (1.0, 1.32), (-1.95, 1.32)], 1.04, 1.20, m["black"], .015)
    for s in (-1, 1): prism(p, [(-1.6, 1.18), (1.05, 1.18), (1.05, 1.42), (.80, 1.46), (.48, 1.98), (.15, 2.02), (-.10, 1.95), (-.4, 1.55), (-1.6, 1.35)], s * .33 - .02, s * .33 + .02, m["black"], .006)
    pinboss(p, .15, 1.80, .35, .11, m, "black"); pinboss(p, .92, 1.30, .46, .085, m, "black"); p.cyl((.92, -.47, 1.30), (.92, .47, 1.30), .05, m["steel"], seg=18)
    # counterweight: rear face follows the tail-swing radius
    R0 = 2.83; a1 = math.asin(1.36 / R0); arc = [(-R0 * math.cos(a), R0 * math.sin(a)) for a in np.linspace(a1, -a1, 17)]
    plan(p, [(-1.93, 1.36)] + arc + [(-1.93, -1.36)], 1.08, 1.98, Y, .09); arc2 = [(x + .30, y * .93) for x, y in arc]; plan(p, [(-1.93, 1.24)] + arc2 + [(-1.93, -1.24)], 1.90, 2.16, Y, .09)
    for s in (-1, 1): p.box((-2.52, s * .95, 1.86), (.30, .24, .03), B, bev=.01); p.cyl((-2.30, s * .7, 2.16), (-2.30, s * .7, 2.19), .045, m["black"], seg=18)
    for k in range(-4, 5):                                                                         # hazard stripe
        a = k * .1; x, y = -(R0 + .002) * math.cos(a), (R0 + .002) * math.sin(a); p.box((x, y, 1.27), (.012, .13, .09), m["stripe"] if k % 2 else m["white"], M.Rotation(-a, 3, "Z"), .002)
    for s in (-1, 1): p.box((-2.62, s * 1.02, 1.45), (.03, .20, .08), m["red"], M.Rotation(-s * .37, 3, "Z"), .01)
    # engine bay, right-hand tanks
    for y0, y1, x0, x1, z1 in ((.50, 1.37, -1.92, -.56, 2.08), (-1.37, -.50, -1.92, -.66, 2.08)): p.box(((x0 + x1) / 2, (y0 + y1) / 2, (1.20 + z1) / 2), (x1 - x0, y1 - y0, z1 - 1.20), Y, bev=.045)
    p.box((-1.26, 0, 2.03), (1.30, 1.06, .14), Y, bev=.04); prism(p, [(-1.85, 2.08), (-.80, 2.08), (-.92, 2.26), (-1.72, 2.26)], -.62, .62, Y, .035); p.box((-1.32, 0, 2.27), (.62, .80, .02), B, bev=.008)
    for k in range(9): p.box((-1.59 + k * .068, 0, 2.285), (.022, .74, .012), m["black"], M.Rotation(.5, 3, "Y"), .003)
    p.box((-.02, -.92, 1.66), (1.22, .88, .92), Y, bev=.05); p.box((.82, -.92, 1.42), (.44, .86, .44), Y, bev=.045); p.box((.82, -.92, 1.66), (.38, .78, .02), B, bev=.006); p.box((1.07, -.92, 1.30), (.16, .60, .05), B, bev=.01)
    p.cyl((-.28, -.92, 2.12), (-.28, -.92, 2.19), .07, m["black"], seg=24, bev=.01); p.cyl((.25, -1.1, 2.12), (.25, -1.1, 2.17), .055, m["black"], seg=24, bev=.01)
    for s, x0 in ((1, -1.24), (-1, -1.29)):                                                        # doors: seams, louvres, latches, hinges
        y = s * 1.372
        for x in (x0 - .60, x0, x0 + .60): p.box((x, y, 1.64), (.012, .006, .76), m["black"], bev=0)
        for z in (1.26, 2.02): p.box((x0, y, z), (1.2, .006, .012), m["black"], bev=0)
        for k in range(9): p.box((x0 - .30, y + s * .004, 1.42 + k * .055), (.44, .02, .026), B, M.Rotation(s * .5, 3, "X"), .004)
        p.box((x0 + .48, y + s * .012, 1.66), (.06, .03, .13), m["black"], bev=.008); [p.cyl((x0 + .02, y + s * .008, z), (x0 + .02, y + s * .008, z + .09), .014, m["black"], seg=10) for z in (1.36, 1.82)]
    for y in (-1.374,): p.box((-.02, y, 1.60), (.9, .006, .012), m["black"], bev=0)
    p.cyl((-1.62, -.84, 2.06), (-1.62, -.84, 2.42), .062, m["steel"], seg=24); p.cyl((-1.62, -.84, 2.42), (-1.70, -.84, 2.54), .062, m["steel"], seg=24); p.cyl((-1.62, -.84, 2.08), (-1.62, -.84, 2.13), .10, m["black"], seg=24, bev=.01)
    p.cyl((-.86, .9, 2.08), (-.86, .9, 2.30), .07, m["black"], seg=24, bev=.01); p.cyl((-.86, .9, 2.28), (-.86, .9, 2.40), .12, m["black"], seg=28, bev=.02)
    # rails, steps, mirrors, lights
    rl = [((.98, -1.30, 1.30), (.98, -1.30, 2.35), (.60, -1.30, 2.72), (-.60, -1.30, 2.72), (-.60, -1.30, 2.10)), ((.98, -.56, 1.64), (.98, -.56, 2.30), (.62, -.56, 2.70), (.2, -.56, 2.70), (.2, -.56, 2.10))]
    for q in rl: p.tube(q, .017, m["black"], 10)
    p.tube([(-.60, -1.30, 2.42), (.86, -1.30, 2.42)], .013, m["black"], 8); p.box((1.03, -1.12, 2.28), (.05, .20, .30), m["black"], bev=.03); p.tube([(.98, -1.28, 2.1), (1.02, -1.14, 2.14)], .01, m["black"], 8)
    for y in (-1.08, -.76): p.box((1.045, y, 1.52), (.04, .15, .09), m["black"], bev=.015); p.box((1.068, y, 1.52), (.01, .12, .065), m["lamp"], bev=.01)
    return p.done(root)
def cab(m, root):
    p = Part("cab"); K, G = m["black"], m["glass"]; x0, x1, y0, y1, zb, zt = -.50, 1.28, .44, 1.37, 1.16, 2.94
    front = [(x1 - .10, zb), (x1, 1.45), (x1 - .02, 1.95), (x1 - .22, zt - .05)]
    for y in (y0, y1):
        s = .035 if y == y0 else -.035
        for a, b in zip(front, front[1:]): d = V((b[0] - a[0], 0, b[1] - a[1])); p.box(((a[0] + b[0]) / 2 - .035, y + s, (a[1] + b[1]) / 2), (.075, .07, d.length + .03), K, V((0, 0, 1)).rotation_difference(d).to_matrix(), .015)
        for x in (x0 + .035, .36): p.box((x, y + s, (zb + zt) / 2), (.075, .07, zt - zb), K, bev=.015)
        prism(p, [(x0, zb), (x1 - .10, zb), (x1, 1.45), (x1, 1.50), (x0, 1.50)], min(y, y + s), max(y, y + s), m["body"], .012); p.box(((x0 + x1) / 2 - .1, y + s, zt - .04), (x1 - x0 - .2, .07, .09), K, bev=.015)
        p.verts([(x0 + .06, y + s * .6, 1.5), (.34, y + s * .6, 1.5), (.34, y + s * .6, zt - .07), (x0 + .06, y + s * .6, zt - .07)], [(0, 1, 2, 3)], G); p.verts([(.38, y + s * .6, 1.5), (x1 - .07, y + s * .6, 1.5), (x1 - .07, y + s * .6, 1.95), (x1 - .27, y + s * .6, zt - .07), (.38, y + s * .6, zt - .07)], [(0, 1, 2, 3, 4)], G)
    for a, b in zip(front[:], front[1:]): p.verts([(a[0] - .03, y0 + .06, a[1]), (a[0] - .03, y1 - .06, a[1]), (b[0] - .03, y1 - .06, b[1]), (b[0] - .03, y0 + .06, b[1])], [(0, 1, 2, 3)], G)
    p.verts([(x0 + .03, y0 + .07, 1.6), (x0 + .03, y1 - .07, 1.6), (x0 + .03, y1 - .07, zt - .1), (x0 + .03, y0 + .07, zt - .1)], [(0, 1, 2, 3)], G); p.box((x0 + .03, (y0 + y1) / 2, 1.38), (.05, y1 - y0, .44), m["body"], bev=.012)
    p.box((x1 - .06, (y0 + y1) / 2, 1.95), (.05, y1 - y0 - .08, .035), K, bev=.01); p.box((.34, (y0 + y1) / 2, zt), (1.50, .97, .075), m["body"], bev=.035); p.box((.28, (y0 + y1) / 2, zt + .045), (.62, .6, .02), G, bev=.005)
    for y in (.58, 1.22): p.box((1.02, y, zt + .085), (.07, .17, .10), K, bev=.02); p.box((1.058, y, zt + .085), (.01, .14, .075), m["lamp"], bev=.01)
    p.box(((x0 + x1) / 2, (y0 + y1) / 2, zb + .03), (x1 - x0 - .1, y1 - y0 - .06, .05), K, bev=.01)
    # door handle, mirror, wiper
    p.tube([(.30, y1 + .0, 1.75), (.30, y1 + .05, 1.77), (.30, y1 + .05, 2.05), (.30, y1, 2.07)], .012, K, 8); p.tube([(1.22, y1, 1.7), (1.34, y1 + .14, 1.78), (1.34, y1 + .14, 2.2)], .012, K, 8); p.box((1.36, y1 + .15, 2.16), (.045, .18, .32), K, bev=.03); p.box((1.336, y1 + .15, 2.16), (.005, .15, .28), m["chrome"], bev=0)
    p.tube([(1.27, .66, 1.98), (1.18, 1.02, 2.50)], .008, K, 8)
    # interior: seat, consoles, joysticks, monitor
    cy = .90; p.box((.02, cy, 1.61), (.50, .38, .14), m["seat"], bev=.05); p.box((-.25, cy, 1.95), (.14, .46, .66), m["seat"], M.Rotation(-.16, 3, "Y"), .06); p.box((-.33, cy, 2.36), (.09, .28, .17), m["seat"], bev=.04); p.box((.02, cy, 1.37), (.42, .40, .34), K, bev=.03)
    for s in (-1, 1): p.box((.20, cy + s * .25, 1.745), (.66, .11, .10), K, bev=.03)
    p.box((1.02, .56, 1.96), (.04, .17, .22), K, bev=.015); p.box((.996, .56, 1.97), (.004, .145, .17), glow("screen", (.12, .45, .8), 1.2), bev=0); p.tube([(1.0, .9 + .07, 1.25), (.92, .97, 1.75)], .014, K, 8); p.tube([(1.0, .83, 1.25), (.92, .83, 1.75)], .014, K, 8)
    return p.done(root)
def joystick(m, root, at):
    """Origin at the pivot so it can tilt."""
    p = Part("joy"); K = m["rubber"]
    for i in range(6): r = .060 - i * .007; p.cyl((0, 0, i * .012), (0, 0, .012 + i * .012), r, K, r2=r - .008, seg=28)
    p.cyl((0, 0, .06), (0, 0, .11), .012, m["steel"], seg=16); p.cyl((0, 0, .10), (0, 0, .225), .019, K, r2=.022, seg=28, bev=.004); p.sph((0, 0, .235), .026, K, 3, (1, .9, .9)); p.cyl((0, .012, .255), (0, .014, .263), .007, m["red"], seg=16, bev=.002)
    return p.done(root, loc=at)
def operator(root, at, which=("op_a", "op_b")):
    with bpy.data.libraries.load("build/operator.blend", link=False) as (a, b): b.objects = list(which)
    o, q = b.objects; bpy.context.scene.collection.objects.link(o); n = len(o.data.vertices); A, Bv = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", A); q.data.vertices.foreach_get("co", Bv)
    o.parent = root; o.location = at; o.rotation_euler = (0, 0, R(90)); o.hide_render = False
    def set_(u): o.data.vertices.foreach_set("co", A + (Bv - A) * u); o.data.update()
    return o, set_
# ------------------------------------------------------------- front linkage
def boom(m, root):
    p = Part("boom"); c = [(-.12, -.02, .15), (.5, .20, .22), (1.3, .56, .31), (2.1, .90, .37), (2.75, 1.04, .38), (3.5, .88, .34), (4.5, .47, .27), (5.35, .12, .19), (5.62, .02, .15)]
    up_, lo = [], []
    for (u, v, h), q in zip(c, [None] * len(c)): up_.append((u, v + h)); lo.append((u, v - h))
    U, Lw = [tuple(q) for q in spline(up_, 4)], [tuple(q) for q in spline(lo, 4)]
    prism(p, U + Lw[::-1], -.20, .20, m["arm"], .012)
    for E, s in ((U, 1), (Lw, -1)):                                                                # flange plates overhang the webs
        strip(p, E, .012 * s, .23, m["arm"])
    p.cyl((0, -.30, 0), (0, .30, 0), .125, m["arm"], seg=32, bev=.01)
    for s in (-1, 1): prism(p, [(5.3, -.07), (5.3, .34), (5.55, .22), (5.83, .11), (5.85, -.11), (5.65, -.14)], s * .225 - .025, s * .225 + .025, m["arm"], .008)
    pinboss(p, 5.7, 0, .25, .10, m, "arm"); x, z = kin.BOOM_PIN; p.cyl((x, -.30, z), (x, .30, z), .10, m["arm"], seg=28, bev=.008); pinboss(p, x, z, .435, .075, m, "black", .02); p.cyl((x, -.43, z), (x, .43, z), .05, m["steel"], seg=18)
    x, z = kin.STICK_BASE
    for s in (-1, 1): prism(p, [(x - .34, z - .12), (x - .09, z + .06), (x + .05, z + .10), (x + .12, z), (x + .30, z - .13)], s * .13 - .018, s * .13 + .018, m["arm"], .006)
    pinboss(p, x, z, .148, .07, m, "arm", .015)
    p.box((1.55, .215, 1.16 - .18), (.12, .05, .10), m["black"], bev=.015); p.box((1.612, .215, .98), (.008, .04, .07), m["lamp"], bev=.006)
    for s in (-1, 1):                                                                              # steel lines along the top of the boom
        for k in range(3):
            ys = s * (.06 + k * .035); pts = [(u, ys, v + .035) for u, v in U[5:-5]]; p.tube(pts[::2], .011, m["steel"], 8)
        for i in (8, 13, 18, 23): u, v = U[i]; p.box((u, s * .095, v + .045), (.05, .13, .035), m["black"], bev=.005)
    o = p.done(root); t = bpy.data.curves.new("t", "FONT"); t.body = "HTW 220"; t.size = .30; t.extrude = .002; t.align_x = "CENTER"; t.align_y = "CENTER"; t.font = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-Black.otf", check_existing=True) if os.path.exists("/usr/share/fonts/opentype/inter/Inter-Black.otf") else t.font; t.materials.append(m["stripe"])
    for s in (-1, 1): q = bpy.data.objects.new("decal", t); bpy.context.scene.collection.objects.link(q); q.parent = o; q.location = (3.85, s * .2015, .76); q.rotation_euler = (R(90), 0 if s < 0 else 0, 0) if s < 0 else (R(90), 0, R(180)); q.rotation_euler.rotate_axis("Z", R(-20) if s < 0 else R(20))
    return o
def stick(m, root):
    p = Part("stick"); up_ = [(-.86, .17), (-.5, .34), (0, .44), (.5, .40), (1.5, .26), (2.5, .15), (2.98, .12)]; lo = [(-.86, .02), (-.5, -.10), (0, -.17), (.5, -.20), (1.5, -.16), (2.5, -.12), (2.98, -.12)]
    U, Lw = [tuple(q) for q in spline(up_, 4)], [tuple(q) for q in spline(lo, 4)]; prism(p, U + Lw[::-1], -.155, .155, m["arm"], .012)
    strip(p, U, .012, .18, m["arm"]); strip(p, Lw, -.012, .18, m["arm"])
    p.cyl((0, -.19, 0), (0, .19, 0), .135, m["arm"], seg=32, bev=.01); x, z = kin.STICK_TAIL; pinboss(p, x, z, .17, .085, m, "arm", .02); x, z = kin.BKT_BASE
    for s in (-1, 1): prism(p, [(x - .22, .40), (x - .09, z + .03), (x + .02, z + .085), (x + .10, z), (x + .34, .38)], s * .115 - .016, s * .115 + .016, m["arm"], .006)
    pinboss(p, x, z, .13, .065, m, "arm", .015); p.cyl((2.9, -.24, 0), (2.9, .24, 0), .115, m["arm"], seg=28, bev=.008); p.cyl((kin.IDLER[0], -.22, kin.IDLER[1]), (kin.IDLER[0], .22, kin.IDLER[1]), .075, m["arm"], seg=24, bev=.006)
    for k in (-.05, .05): p.tube([(u, k, v + .03) for u, v in U[8:18:2]], .011, m["steel"], 8)
    return p.done(root)
def link(m, root, L, y, w, name):
    p = Part(name)
    for s in (-1, 1): prism(p, [(-.075, 0), (-.05, .065), (.05, .07), (L - .05, .065), (L + .07, .03), (L + .075, -.03), (L - .05, -.065), (.05, -.07), (-.05, -.065)], s * y - w / 2, s * y + w / 2, m["arm"], .008)
    for x in (0, L): pinboss(p, x, 0, y + w / 2, .06, m, "arm", .012); p.cyl((x, -y, 0), (x, y, 0), .042, m["worn"], seg=18)
    return p.done(root)
def cyl_pair(m, root, lmin, lmax, rb, rr, y=0, name="cyl", clear=False):
    """Hydraulic cylinder: barrel pinned at its base eye, rod pinned at the other end; both along +X."""
    bl = lmin - .20; b = Part(name + "_b"); A = m["arm"]; rod = lmax - bl + .10
    b.cyl((.10, y, 0), (bl - .07, y, 0), rb, m["tube"] if clear else A, seg=36, bev=.0 if clear else .006); b.cyl((bl - .14, y, 0), (bl, y, 0), rb * 1.16, m["black"], seg=36, bev=.01); b.cyl((.06, y, 0), (.13, y, 0), rb * 1.05, A, seg=36, bev=.01); b.cyl((0, y - .06, 0), (0, y + .06, 0), rb * .95, A, seg=28, bev=.008)
    bolts(b, [(bl, y + rb * .95 * math.cos(a), rb * .95 * math.sin(a)) for a in np.linspace(0, TAU, 10, endpoint=False)], (1, 0, 0), .011, m["worn"], .014)
    b.tube([(.20, y, rb), (.20, y, rb + .045), (bl - .20, y, rb + .045), (bl - .20, y, rb)], .016, m["steel"], 10); b.box((.2, y, rb + .02), (.06, .05, .05), m["black"], bev=.008); b.box((bl * .55, y, rb + .03), (.04, .06, .05), m["black"], bev=.006)
    r = Part(name + "_r"); r.cyl((-rod, y, 0), (-.06, y, 0), rr, m["chrome"], seg=36); r.cyl((-rod - .05, y, 0), (-rod + .03, y, 0), rb * .90, m["steel"], seg=36, bev=.004); r.cyl((-.10, y, 0), (-.04, y, 0), rr * 1.1, A, seg=28, bev=.006); r.cyl((0, y - .055, 0), (0, y + .055, 0), rb * .88, A, seg=28, bev=.008)
    c = []
    if clear:
        for k, rr_ in (("hots", 0), ("cools", 1)): q = Part(name + k); q.cyl((0, y, 0), (1, y, 0), rb * .88, m[k], seg=28); c.append(q.done(root))
    return b.done(root), r.done(root), c, rod, bl
SHELL = [(.10, .02), (.02, .34), (.13, .66), (.38, .90), (.72, .96), (1.02, .80), (1.24, .46), (1.38, .12)]
BW = .575
def bucket(m, root):
    p = Part("bucket"); C = m["bucket"]; S = [tuple(q) for q in spline(SHELL, 5)]; n = len(S)
    nr = []
    for i in range(n): a, b = np.array(S[max(0, i - 1)]), np.array(S[min(n - 1, i + 1)]); d = (b - a) / np.linalg.norm(b - a); nr.append((d[1], -d[0]))
    cen = np.array((.7, .35)); nr = [q if (np.array(s) - cen) @ q > 0 else (-q[0], -q[1]) for s, q in zip(S, nr)]; O = [(s[0] + .032 * q[0], s[1] + .032 * q[1]) for s, q in zip(S, nr)]
    vs = [(x, y, z) for y in (-BW, BW) for x, z in S + O]; k = 2 * n; fs = []
    for i in range(n - 1): fs += [(i, i + 1, k + i + 1, k + i), (n + i, k + n + i, k + n + i + 1, n + i + 1)]
    fs += [(0, k, k + n, n), (n - 1, 2 * n - 1, k + 2 * n - 1, k + n - 1)]
    t = bmesh.new(); q = [t.verts.new(v) for v in vs]; [t.faces.new([q[i] for i in f]) for f in fs]; bmesh.ops.recalc_face_normals(t, faces=t.faces); p._merge(t, C)
    for s in (-1, 1):
        poly = O + [(1.40, .02), (1.0, .06), (.55, .07), (.2, .03)]; prism(p, poly, s * BW - .014 + s * .014, s * BW + .014 + s * .014, C, .005)
        prism(p, [(.62, .045), (1.43, -.01), (1.42, .12), (.64, .14)], s * (BW + .022) - .018, s * (BW + .022) + .018, m["worn"], .006)
        for c in ((.5, .80), (.82, .84), (1.08, .62)): p.box((c[0], s * (BW + .03), c[1]), (.20, .02, .09), C, M.Rotation(.5 - c[0] * .3, 3, "Y"), .005)
        prism(p, [(-.10, -.07), (.16, -.06), (.26, .30), (.24, .78), (.05, .66), (-.10, .55), (-.13, .44), (-.07, .2)], s * .235 - .022, s * .235 + .022, C, .008)
    for i in range(2, n - 4, 5): a, b = np.array(O[i]), np.array(O[i + 1]); d = b - a; p.box(((a[0] + b[0]) / 2 + nr[i][0] * .012, 0, (a[1] + b[1]) / 2 + nr[i][1] * .012), (.09, 2 * BW, .022), C, V((1, 0, 0)).rotation_difference(V((d[0], 0, d[1]))).to_matrix(), .005)
    d = V((SHELL[-1][0] - SHELL[-2][0], 0, SHELL[-1][1] - SHELL[-2][1])).normalized(); q = V((1, 0, 0)).rotation_difference(d).to_matrix(); e = V((1.38, 0, .12)); p.box(e + d * .01, (.16, 2 * BW + .03, .045), m["worn"], q, .008)
    for i in range(5):
        y = -BW + .07 + i * (2 * BW - .14) / 4; c = e + V((0, y, 0)); p.box(c + d * .045, (.17, .10, .085), C, q, .014); tf = M.Translation(c + d * .10) @ q.to_4x4()
        t = bmesh.new(); w, h, L_ = .046, .042, .20; v = [t.verts.new(x) for x in ((0, -w, -h), (0, w, -h), (0, w, h), (0, -w, h), (L_, -w * .62, -.008), (L_, w * .62, -.008), (L_, w * .62, .008), (L_, -w * .62, .008))]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)): t.faces.new([v[j] for j in f])
        bmesh.ops.bevel(t, geom=t.edges[:], offset=.006, segments=2, affect="EDGES"); bmesh.ops.transform(t, matrix=tf, verts=t.verts); p._merge(t, m["worn"])
    pinboss(p, 0, 0, .26, .085, m, "bucket", .02); pinboss(p, kin.PIN2[0], kin.PIN2[1], .26, .07, m, "bucket", .02)
    return p.done(root)
# ------------------------------------------------------------- what is inside the body
def engine(m, root, at=(-1.28, .05, 1.28)):
    """Four-cylinder diesel, crankshaft across the machine; pumps bolted to the right-hand end."""
    e = empty("engine", at, root); p = Part("engine_mesh"); C, K, S = m["castg"], m["cast"], m["steel"]
    p.box((0, 0, .26), (.42, .78, .36), C, bev=.03); p.box((0, 0, .03), (.34, .72, .16), K, bev=.03); p.box((.0, 0, .49), (.36, .76, .13), C, bev=.02); p.box((.0, 0, .59), (.25, .70, .10), K, bev=.035)
    for i in range(4): y = -.285 + i * .19; p.cyl((0, y, .63), (0, y, .68), .03, S, seg=16, bev=.005); p.tube([(0, y, .67), (.10, y, .69), (.16, y, .56)], .008, S, 8); p.cyl((-.18, y, .47), (-.27, y, .47), .035, K, seg=16); p.tube([(.18, y, .47), (.25, y, .47)], .032, K, 14)
    p.cyl((-.28, -.33, .47), (-.28, .33, .47), .05, K, seg=20, bev=.01); p.cyl((.27, -.33, .47), (.27, .33, .47), .055, S, seg=20, bev=.01); p.cyl((-.34, .02, .60), (-.34, .12, .60), .11, S, seg=32, bev=.02); p.cyl((-.34, -.10, .60), (-.34, .02, .60), .09, K, seg=32, bev=.02); p.cyl((-.34, -.14, .60), (-.34, -.10, .60), .055, K, seg=24)
    p.cyl((.24, .15, .22), (.24, .15, .02), .05, m["white"], seg=24, bev=.01); p.cyl((.24, .28, .22), (.24, .28, .02), .05, m["white"], seg=24, bev=.01); p.box((.26, -.15, .24), (.12, .26, .14), K, bev=.02)
    p.cyl((0, .39, .18), (0, .43, .18), .13, K, seg=36, bev=.01); p.cyl((.15, .39, .42), (.15, .43, .42), .06, S, seg=24, bev=.01); p.tube([(.0, .41, .31), (.20, .41, .46)], .01, m["rubber"], 8); p.tube([(-.12, .41, .22), (.10, .41, .47)], .01, m["rubber"], 8)
    p.cyl((0, -.39, .20), (0, -.47, .20), .24, K, seg=44, bev=.015); p.done(e)
    f = Part("fan"); f.cyl((0, 0, 0), (0, .05, 0), .06, K, seg=20, bev=.01)
    for k in range(7): q = M.Rotation(TAU * k / 7, 3, "Y") @ M.Rotation(.5, 3, "Z"); f.box(M.Rotation(TAU * k / 7, 3, "Y") @ V((.17, .025, 0)), (.24, .012, .09), m["black"], q, .004)
    fan = f.done(e, loc=(0, .50, .36)); r = Part("rad"); r.box((0, .72, .36), (.66, .12, .72), K, bev=.01)
    for k in range(20): r.box((-.28 + k * .0295, .655, .36), (.008, .01, .64), S, bev=0)
    r.done(e); h = Part("pump"); G = m["steel"]
    for y0, L_ in ((-.48, .20), (-.70, .20)): h.cyl((0, y0, .20), (0, y0 - L_, .20), .145, G, seg=36, bev=.02); h.box((0, y0 - L_ / 2, .20), (.24, .14, .33), G, bev=.02)
    h.cyl((0, -.69, .20), (0, -.72, .20), .16, K, seg=36, bev=.005); h.cyl((0, -.90, .20), (0, -.97, .20), .07, K, seg=24, bev=.01); h.box((0, -.60, .40), (.12, .10, .08), K, bev=.01); h.done(e)
    return e, fan
def valves(m, root, at=(-.42, 0, 1.30)):
    p = Part("valves"); K = m["cast"]; p.box((0, 0, .16), (.36, .50, .30), K, bev=.02)
    for i in range(5):
        y = -.20 + i * .10
        for s in (-1, 1): p.cyl((s * .18, y, .22), (s * .27, y, .22), .032, m["steel"], seg=18, bev=.006); p.cyl((s * .18, y, .10), (s * .24, y, .10), .026, m["brass"], seg=16, bev=.005)
        p.cyl((0, y, .31), (0, y, .35), .028, m["steel"], seg=16, bev=.004)
    return p.done(root, loc=at)
class Excavator:
    def __init__(s, m, inside=False, man=True, pipes=False, clear=()):
        s.m = m; s.root = empty("exc"); s.up = empty("upper", parent=s.root); under(m, s.root); s.body = upper(m, s.up); s.cabo = cab(m, s.up); s.boom = boom(m, s.up); s.stick = stick(m, s.up); s.bucket = bucket(m, s.up); s.idler = link(m, s.up, kin.R1, .195, .035, "idler"); s.blink = link(m, s.up, kin.R2, .10, .05, "blink")
        s.cyl = {"boomL": cyl_pair(m, s.up, 1.62, 2.92, .078, .043, .385, "bl", "boomL" in clear), "boomR": cyl_pair(m, s.up, 1.62, 2.92, .078, .043, -.385, "br", "boomR" in clear), "stick": cyl_pair(m, s.up, 2.55, 4.05, .090, .050, 0, "st", "stick" in clear), "bucket": cyl_pair(m, s.up, 1.85, 2.95, .078, .042, 0, "bk", "bucket" in clear)}
        s.joy = [joystick(m, s.up, (.445, .90 + k * .195, 1.80)) for k in (1, -1)]
        if man: s.man, s.hand = operator(s.up, (.02, .90, .88)); s.hand(0)
        s.hoses = [(Pipe(f"h{k}", m["rubber"], .019, s.up), k) for k in range(4)]
        if inside: s.eng, s.fan = engine(m, s.up); valves(m, s.up)
        s.pipes = []
        if pipes:
            for pts, mt, r in (([(-1.28, -.62, 1.72), (-1.1, -.60, 1.86), (-.8, -.35, 1.78), (-.62, -.1, 1.66), (-.42, -.1, 1.64)], "hot", .026), ([(-1.28, -.84, 1.72), (-1.0, -.82, 1.90), (-.7, -.5, 1.80), (-.55, .1, 1.68), (-.42, .1, 1.64)], "hot", .026), ([(-.15, .1, 1.52), (.0, .12, 1.60), (.12, .1, 1.95), (.5, .09, 2.15)], "hot", .024), ([(-.15, -.1, 1.52), (.0, -.12, 1.60), (.12, -.1, 1.95), (.5, -.09, 2.15)], "cool", .024), ([(-.24, -.2, 1.40), (-.1, -.5, 1.40), (-.05, -.8, 1.45)], "cool", .03), ([(-.3, -.9, 1.40), (-.8, -.95, 1.33), (-1.15, -.75, 1.36)], "cool", .034)): s.pipes.append(Pipe("run", m[mt], r, s.up).set(pts))
    def set(s, b, st, k, swing=0):
        J = s.J = kin.pose(b, st, k); s.up.rotation_euler[2] = R(swing); P = lambda q: (q[0], 0, q[1])
        for o, at, a in ((s.boom, kin.FOOT, J["ang"][0]), (s.stick, J["tip"], J["ang"][1]), (s.bucket, J["bkt"], J["ang"][2])): o.location = P(at); o.rotation_euler = (0, -a, 0)
        def along(o, a, c, flip=False): d = (c - a) * (-1 if flip else 1); o.location = P(a if not flip else c); o.rotation_euler = (0, -math.atan2((c - a)[1], (c - a)[0]), 0)
        for n, a, c in (("boomL", "boom_base", "boom_pin"), ("boomR", "boom_base", "boom_pin"), ("stick", "stick_base", "stick_tail"), ("bucket", "bkt_base", "Q")): along(s.cyl[n][0], J[a], J[c]); along(s.cyl[n][1], J[a], J[c], True); s.oil(n, J[a], J[c])
        along(s.idler, J["idler"], J["Q"]); along(s.blink, J["Q"], J["pin2"]); B, S = kin.rot(J["ang"][0]), kin.rot(J["ang"][1])
        bl = lambda u, v: kin.FOOT + B @ np.array((u, v)); sl = lambda u, v: J["tip"] + S @ np.array((u, v))
        for h, i in s.hoses:
            y = (-.10, -.05, .05, .10)[i]; a, c = bl(4.55, .80), bl(5.15, .50 + .02 * i); e, f = sl(.30, .46), sl(.85, .385); mid = (c + e) / 2 + (bl(5.7, .75) - bl(5.7, 0)) * (.33 + .05 * i) * .6
            h.set([(a[0], y, a[1]), (c[0], y, c[1]), (mid[0], y, mid[1]), (e[0], y, e[1]), (f[0], y, f[1])], 7)
        return J
Excavator.oil = lambda s, n, a, c: _oil(s, n, a, c)
def _oil(s, n, a, c):
    """Cap side (hot) from the base to the piston, rod side (cool) from the piston to the gland."""
    _, _, q, rod, bl = s.cyl[n]
    if not q: return
    d = c - a; L = float(np.hypot(*d)); u = d / L; x = L - rod
    for o, x0, x1 in ((q[0], .12, x - .05), (q[1], x + .04, bl - .10)): p = a + u * x0; o.location = (p[0], 0, p[1]); o.rotation_euler = (0, -math.atan2(d[1], d[0]), 0); o.scale = (max(.002, x1 - x0), 1, 1)
def xray(v):
    for n in XRAY: n.outputs[0].default_value = v
def flow(v):
    for n in FLOW: n.outputs[0].default_value = v
