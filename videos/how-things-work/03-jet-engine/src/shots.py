"""The shots. Each function builds its scene and returns (update(t), labels)."""
import math, numpy as np, bpy
from mathutils import Vector as V, Matrix as M
from geo import *; from stage2 import *; import model as T
def ease(u): u = max(0., min(1., u)); return u * u * u * (u * (6 * u - 15) + 10)
def soft(t, a, b): return ease((t - a) / (b - a))
def mix(a, b, u): return V(a).lerp(V(b), u) if isinstance(a, (tuple, V)) else a + (b - a) * u
def lin(t, d): return max(0., min(1., t / d))
def L(text, at, on, off=None, dx=150, dy=-90, sub="", size=1.0): return dict(kind="label", text=text, at=at, on=on, off=off, dx=dx, dy=dy, sub=sub, size=size)
def stat(text, sub, on, y=170, **k): return dict(kind="stat", text=text, sub=sub, on=on, off=None, y=y, **k)
def shake(t, a=.02, f=17): return V((math.sin(t * f * 1.3) + math.sin(t * f * 2.1 + 1), math.sin(t * f * 1.7 + 2), math.sin(t * f * 2.3) + math.sin(t * f * 1.1 + 4))) * a * .5
def look(cam, loc, tgt, lens, up=(0, 0, 1)):
    """Camera with any 'up' on screen, for frames where the engine stands upright."""
    aim(cam, loc, tgt, lens); f = (V(tgt) - V(loc)).normalized(); r = f.cross(V(up)).normalized(); u = r.cross(f); cam.rotation_quaternion = M((r, u, -f)).transposed().to_quaternion()
def studio(k=1.):
    sky("studio", 20, .6 * k, show=False); area((-4, -6, 5), (1, 0, 0), 420 * k, 3, (1, .95, .88)); area((5, 3, 5), (1, 0, 0), 300 * k, 2.5, (.55, .75, 1)); area((-4, -4, -1), (1, 0, 0), 120 * k, 2, (.9, .95, 1))
def runway(m):
    Z = -3.62; a = T.pbr("asph", "asphalt_02", .22, (.80, .80, .82)); p = Part("rw"); p.verts([(-900, -900, Z), (900, -900, Z), (900, 900, Z), (-900, 900, Z)], [(0, 1, 2, 3)], a); w = plain("line", (.62, .62, .60), .6)
    for i in range(-20, 40): p.verts([(i * 30, -.45, Z + .004), (i * 30 + 18, -.45, Z + .004), (i * 30 + 18, .45, Z + .004), (i * 30, .45, Z + .004)], [(0, 1, 2, 3)], w)
    for y in (-22, 22): p.verts([(-600, y - .45, Z + .004), (900, y - .45, Z + .004), (900, y + .45, Z + .004), (-600, y + .45, Z + .004)], [(0, 1, 2, 3)], w)
    g_ = T.gloss("grass", (.055, .085, .025), .9, 0); [p.verts([(-900, y0, Z + .006), (900, y0, Z + .006), (900, y1, Z + .006), (-900, y1, Z + .006)], [(0, 1, 2, 3)], g_) for y0, y1 in ((30, 900), (-900, -30))]; p.done()
EN = V((T.Plane.EX, -T.Plane.EY, T.Plane.EZ)); CUT = (95, 235); SP = 26.          # blade speed in cutaways, degrees a second (slowed for the eye)
def at(x, r, d): return polar(r, d, x)
# ---------------------------------------------------------------- 1. the breath
def s01a(m, cam, D):
    sky("day", 60, 1.); runway(m); p = T.Plane(m); a = T.Air(m["air"], 420, False, -2.6, .1, 3.0, .0042, .34, parent=p.jl.root); b = T.Air(m["air"], 160, True, -2.6, .1, 3.0, .0042, .34, 4, parent=p.jl.root)
    def up(t): p.spin(150 * t); s = ease(lin(t, D) * .9 + .1); e = mix((-4.6, -1.9, .10), (-2.35, -.85, .20), s); a.set(t, eye=e); b.set(t, eye=e); aim(cam, EN + e + shake(t, .006), EN + mix((0, .1, .05), (0, .02, .0), s), 27)
    return up, []
def s01b(m, cam, D):
    sky("day", 60, 1.); runway(m); p = T.Plane(m); a = T.Air(m["air"], 380, False, -2.6, 1.0, 3.2, .010, .6, parent=p.jl.root)
    def up(t): p.spin(150 * t); a.set(t); s = lin(t, D); aim(cam, mix((-3.5, -14.5, -2.9), (-1.5, -15.2, -2.5), s), mix((9.6, -2.5, .9), (10.2, -2.5, 1.0), s), 25)
    return up, [stat("≈ 350 किलो", "हवा, हर सेकंड (टेक-ऑफ़ पर)", .0)]
# ---------------------------------------------------------------- 2. fire, but not the push
def hotlight(par=None): a = point((1.80, -.24, .05), 1.6, (1, .45, .12), .03); b = point((1.80, -.05, .25), 1.2, (1, .45, .12), .03); return a, b
def s02a(m, cam, D):
    studio(.7); j = T.Jet(m, gone=CUT, hot=True); hotlight()
    def up(t): j.spin(SP * t); T.fire(t); s = ease(lin(t, D) * .9 + .1); aim(cam, mix((.75, -2.1, .95), (1.30, -1.15, .50), s), mix((1.55, 0, .0), (1.80, -.12, .06), s), 36)
    return up, []
def s02b(m, cam, D):
    sky("dusk", 200, 1.1); p = T.Plane(m, gear=False, hot=True); q = point(EN + V((2.35, 0, .0)), 25, (1, .35, .08), .15); b = T.Air(m["air"], 170, True, 2.3, 5.5, 3.4, .009, .5, 4, parent=p.jl.root)
    def up(t): p.spin(150 * t); b.set(t); s = lin(t, D); aim(cam, EN + mix((6.0, -2.6, -.2), (5.0, -3.4, .35), s) + shake(t, .006), EN + mix((1.9, .1, .15), (1.5, .1, .15), s), 26)
    return up, [L("गर्म गैस", lambda t: EN + V((3.5, -.2, .0)), .5, None, -110, 320)]
def s03(m, cam, D):
    sky("day", 120, 1.); p = T.Plane(m, gear=False)
    def up(t): p.spin(150 * t); s = lin(t, D); aim(cam, mix((.5, -15.0, -5.2), (-1.0, -13.2, -4.8), s), mix((13.2, -3, .1), (12.6, -3, .1), s), 24)
    return up, [dict(kind="q", text="धक्का कौन देता है?", at=(0, 0, 0), on=.35, off=None)]
# ---------------------------------------------------------------- 3. opened up
EXP = dict(nacelle=(-2.95, 0, 0), fan=(-1.62, 0, 0), fancase=(-1.35, 0, 0), booster=(-.62, 0, 0), hpc=(-.30, 0, 0), comb=(.12, 0, 0), hpt=(.50, 0, 0), lpt=(.95, 0, 0), nozzle=(1.35, 0, 0), shaft=(.2, 0, 1.05), sleeve=(6.5, 0, 0))
def s04(m, cam, D):
    studio(1.1); j = T.Jet(m, hide=("cowl",)); pos = lambda n, x, r, d: (lambda t: j.g[n].matrix_world @ at(x, r, d))
    def up(t):
        u = soft(t, .05, 1.15)
        for k, o in EXP.items(): j.g[k].location = V(o) * u
        j.spin(SP * t); s = ease(lin(t, D)); look(cam, mix((.3, -5.6, 1.7), (.5, -8.1, 2.2), s), mix((1.05, 0, 0), (1.25, 0, .10), s), 30, (-1, 0, .0))
    return up, [L("पंखा", pos("fan", .05, .6, 200), .70, None, -230, -70), L("कंप्रेसर", pos("hpc", 1.3, .30, 200), .85, None, -260, -40), L("दहन कक्ष", pos("comb", 1.76, .34, 200), 1.0, None, -270, 30), L("टर्बाइन", pos("lpt", 2.35, .44, 200), 1.15, None, 250, -40)]
# ---------------------------------------------------------------- 4. two paths
def s05(m, cam, D):
    studio(); j = T.Jet(m, gone=CUT); T.fire(0); a = T.Air(m["air"], 620, False, -2.0, 4.0, 1.5); b = T.Air(m["air"], 190, True, -2.0, 4.0, 1.3, seed=3)
    def up(t): j.spin(SP * 1.3 * t); T.fire(t); a.set(t); b.set(t); s = ease(lin(t, D) * .9 + .05); look(cam, mix((-2.5, -2.5, 1.3), (-.9, -3.1, 1.45), s), mix((.10, 0, .0), (.62, 0, .05), s), 30, (-.25, 0, 1))
    return up, [L("पंखा", at(.02, .62, 150), .1, 1.35, -120, -330), L("बाहरी हवा", at(.95, .67, 120), 1.5, None, 60, -260), L("अंदरूनी हवा", at(.55, .40, 190), 1.75, None, 60, 390)]
def s06a(m, cam, D):
    studio(.9); j = T.Jet(m, gone=CUT); b = T.Air(m["air"], 420, True, -.6, 2.9, .9, .0042, .18, seed=3); T.fire(0)
    def up(t): j.spin(SP * t); b.set(t); T.fire(t); s = ease(lin(t, D) * .9 + .05); look(cam, mix((-.55, -1.75, .85), (.72, -1.30, .62), s), mix((.45, -.05, .05), (1.10, -.05, .04), s), 30, (-.18, 0, 1))
    return up, [L("घूमते ब्लेड", lambda t: at(1.10, .26, 170), 1.15, None, 60, -300)]
def s06b(m, cam, D):
    studio(.9); j = T.Jet(m, gone=CUT); b = T.Air(m["air"], 520, True, .6, 1.64, .55, .0036, .12, seed=5); T.fire(0)
    def up(t): j.spin(SP * .9 * t); b.set(t); T.fire(t); s = ease(lin(t, D) * .9 + .05); look(cam, mix((.80, -.92, .42), (1.12, -.84, .40), s), mix((1.16, -.08, .03), (1.36, -.08, .03), s), 30, (-.12, 0, 1))
    return up, [stat("≈ 30 गुना", "हवा का दबाव", 1.35)]
# ---------------------------------------------------------------- 5. fire
def s07(m, cam, D):
    studio(.6); j = T.Jet(m, gone=CUT, hot=True); la, lb = hotlight(); b = T.Air(m["air"], 260, True, 1.15, 2.9, .7, .0036, .14, seed=7)
    gl = next(n for n in m["glow"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]; g0 = gl.default_value
    def up(t):
        k = soft(t, .70, 1.5); gl.default_value = g0 * (.03 + .97 * soft(t, 1.0, 2.2)); j.spin(SP * t); b.set(t, gate=1.66 + 1.4 * soft(t, .80, 2.0)); T.fire(t); la.data.energy, lb.data.energy = 1.8 * k * (1 + .08 * math.sin(t * 31)), 1.3 * k * (1 + .08 * math.sin(t * 27 + 1))
        for i, o in enumerate(j.fl): q = max(.001, k * (1 + .07 * math.sin(t * 23 + i * 2.1))); o.scale = (q, .6 + .4 * k, .6 + .4 * k); o.hide_render = k < .02
        s = ease(lin(t, D) * .9 + .05); look(cam, mix((1.42, -1.20, .62), (1.50, -.80, .44), s), mix((1.74, -.10, .04), (1.79, -.16, .08), s), 32, (-.10, 0, 1))
    return up, [L("ईंधन नोज़ल", at(1.69, .262, 153), .25, 1.75, -190, -330), L("दहन कक्ष", at(1.80, .312, 120), 1.95, None, 40, -250)]
# ---------------------------------------------------------------- 6. hotter than the metal can take
def s08(m, cam, D):
    studio(.35); j = T.Jet(m, gone=CUT, hot=True); la, lb = hotlight(); b = T.Air(m["air"], 520, True, 1.70, 2.9, .75, .0034, .13, seed=9)
    def up(t): j.spin(SP * .7 * t); b.set(t); T.fire(t); la.data.energy = 2.0; s = ease(lin(t, D) * .94 + .03); look(cam, mix((2.75, -1.35, .70), (2.28, -.62, .34), s), mix((1.95, -.05, .02), (1.965, -.20, .09), s), 32, (.10, 0, 1))
    return up, [L("टर्बाइन ब्लेड", at(1.985, .295, 165), 1.95, None, 90, -330, "गैस इनके गलनांक से भी गर्म")]
class Trail:
    """Short streaks running along given curves: P is (n, k, 3)."""
    def __init__(s, mat, P, col, w, ln=.22, speed=.9, seed=0, alpha=.95):
        r = np.random.default_rng(seed); s.P = np.asarray(P, float); n, s.k = s.P.shape[:2]; s.n, s.M, s.w, s.ln, s.v = n, 8, w, ln, speed; s.p = r.random(n); s.sv = r.uniform(.8, 1.2, n); fs = [(i * s.M * 4 + j * 4 + k, i * s.M * 4 + j * 4 + (k + 1) % 4, i * s.M * 4 + j * 4 + 4 + (k + 1) % 4, i * s.M * 4 + j * 4 + 4 + k) for i in range(n) for j in range(s.M - 1) for k in range(4)]; s.o = T.mesh("trail", np.zeros((n * s.M * 4, 3)), fs, [mat], None, angle=180); s.o.visible_shadow = s.o.visible_diffuse = False; s.c = s.o.data.color_attributes.new("col", "FLOAT_COLOR", "POINT"); s.col = np.array(col); s.al = alpha
    def set(s, t, on=1.):
        h = (s.p + t * s.v * s.sv) % 1 * (1 + s.ln); U = np.clip(h[:, None] + np.linspace(-1, 0, s.M) * s.ln, 0, 1); q = U * (s.k - 1); i = np.minimum(q.astype(int), s.k - 2); f = (q - i)[..., None]; I = np.arange(s.n)[:, None]; X = s.P[I, i] * (1 - f) + s.P[I, i + 1] * f; d = np.gradient(X, axis=1); d /= np.linalg.norm(d, axis=2)[..., None] + 1e-9; a = np.cross(d, (0, .01, 1.)); a /= np.linalg.norm(a, axis=2)[..., None] + 1e-9; b = np.cross(d, a); w = ((s.w * on * np.sin(np.pi * np.linspace(.08, .95, s.M))**.7)[None, :] * np.sqrt(np.clip(U / .06, 0, 1) * np.clip((1 - U) / .25, 0, 1)))[..., None]; s.o.data.vertices.foreach_set("co", np.stack([X + a * w, X + b * w, X - a * w, X - b * w], 2).astype(np.float32).ravel()); al = s.al * np.clip(U / .06, 0, 1) * np.clip((1 - U) / .25, 0, 1); c = np.concatenate([np.broadcast_to(s.col, U.shape + (3,)), al[..., None]], -1); s.c.data.foreach_set("color", np.repeat(c.reshape(-1, 4), 4, axis=0).astype(np.float32).ravel()); s.o.data.update()
def s09(m, cam, D):
    """One blade, enlarged about 15 times: cooling air leaves through fine holes and lies on the metal as a film."""
    studio(.55); hot = T.heat("bh", (.60, .58, .57), (1, .12, .01), .3); hot.cycles.emission_sampling = "NONE"; hole = plain("hole", (.004, .004, .005), .8); C, H, ST, CAM = .62, 1.05, 30., .17; v, f = T.blade(0, H, (C, C * .96), (ST, ST + 6), (.17, .14), (CAM, CAM * .85), 1, nr=14, ns=19); T.mesh("big", v, f, [hot], None); loop = len(v) // 14; B = v.reshape(14, loop, 3)
    for dy in (-.62, .62, 1.24, -1.24): o = T.mesh("nb", v, f, [hot], None); o.location = (0, dy, 0)
    b = Part("root"); K = m["st"]; b.box((0, 0, -.05), (.86, 3.10, .10), K, bev=.02)
    for dy in (-1.24, -.62, 0, .62, 1.24):
        for z, w in ((-.17, .30), (-.28, .40), (-.39, .24), (-.50, .32), (-.60, .16)): b.box((0, dy, z), (.70, w, .115), K, bev=.03)
    b.done(); pt = lambda z, j: B[min(13, int(z * 13))][j % loop] * (1 - (z * 13) % 1) + B[min(13, int(z * 13) + 1)][j % loop] * ((z * 13) % 1); nr = lambda z, j: (lambda d: np.array((d[1], -d[0], 0)) / (np.linalg.norm(d) + 1e-9))(pt(z, j + 1) - pt(z, j - 1)); cen = lambda z: B[int(z * 13)].mean(0); h = Part("h"); cold = []; rng = np.random.default_rng(3); sgn = 1 if nr(.5, 6) @ (pt(.5, 6) - cen(.5)) > 0 else -1
    ns = 19
    for j in (0, 1, loop - 1, 5, loop - 5, 9, loop - 9):
        side = 1 if j < ns else -1
        for z in np.linspace(.07, .93, 15) + (.02 if j % 2 else 0):
            q, n = pt(z, j), nr(z, j) * sgn; e = V(q + n * .0025); [h.cyl(V(q - n * .01) + V((0, dy, 0)), e + V((0, dy, 0)), .0085, hole, seg=14) for dy in (-1.24, -.62, 0, .62, 1.24)]; path = [q + n * .004]
            for k in range(1, 9):
                jj = j + side * k * (1.0 if j not in (0,) else 1.0); jj = min(jj, ns - 1) if side > 0 else max(jj, loop - ns + 1); a = int(math.floor(jj)); path.append(pt(z, a) + nr(z, a if a not in (ns - 1, loop - ns + 1) else a - side) * sgn * (.010 + .0022 * k) + np.array((0, 0, .004 * k)))
            P = np.array(path); u = np.linspace(0, 8, 26); cold.append(np.stack([np.interp(u, range(9), P[:, c]) for c in range(3)], 1))
    h.done(); cs = Trail(m["air"], cold * 2, (.04, .42, 1.0), .0062, .42, .8, 1); hp = []
    ang = math.radians(-(ST + 3))
    for i in range(150):
        y0, z0 = rng.uniform(-.80, 1.7), rng.uniform(.03, 1.03); g0 = (y0 + .31) % .62 - .31; off = (.13 if g0 >= 0 else -.13) * (1 - abs(g0) / .31) ; X = np.linspace(-1.1, 1.15, 40); Y = y0 + np.where(X < -.25, (X + .25) * -.55, 0) - np.clip((X + .25) / .5, 0, 1)**1.6 * .18 * 1 - np.clip(X - .25, 0, None) * .75 + off * np.exp(-(X / .42)**2); hp.append(np.stack([X, Y, np.full(40, z0)], 1))
    hs = Trail(m["air"], hp, (1.0, .24, .02), .0048, .20, .55, 2, .8); em = next(n for n in hot.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    def up(t): k = soft(t, 1.5, 2.6); em.default_value = .50 - .47 * k; cs.set(t, max(.001, k)); hs.set(t, 1); s = ease(lin(t, D) * .94 + .03); aim(cam, mix((-1.25, -1.75, 1.05), (-.92, -1.08, .84), s), mix((.0, -.02, .46), (-.02, -.02, .56), s), 34)
    return up, [L("बारीक छेद", lambda t: V(pt(.72, loop - 5)), .75, 2.0, -230, -240), L("ठंडी हवा की परत", lambda t: V(pt(.60, loop - 9)) + V((0, -.03, 0)), 2.55, None, 150, -420)]
# ---------------------------------------------------------------- 7. turbine, shaft, fan
def s10a(m, cam, D):
    studio(.8); j = T.Jet(m, gone=CUT, hot=True); hotlight(); b = T.Air(m["air"], 420, True, 1.70, 3.6, .9, .0042, .16, seed=9)
    def up(t): j.spin(SP * t); b.set(t); T.fire(t); s = ease(lin(t, D) * .9 + .05); look(cam, mix((3.0, -1.45, .80), (2.75, -1.20, .62), s), mix((2.18, -.06, .03), (2.24, -.08, .04), s), 30, (.15, 0, 1))
    return up, [L("टर्बाइन", at(2.42, .40, 170), .35, None, 40, -330)]
def s10b(m, cam, D):
    studio(1.); j = T.Jet(m, hide=("nacelle", "sleeve", "cowl", "hpc", "comb", "hpt", "fancase", "nozzle")); 
    for o in j.g["booster"].children:
        if o.type == "MESH": o.hide_render = True
    for o in j.g["lpt"].children:
        if o.name.startswith(("lv", "lcase")): o.hide_render = True
    def up(t): j.spin(SP * 1.3 * t); s = ease(lin(t, D) * .94 + .03); look(cam, mix((3.9, -2.7, 1.2), (-1.7, -3.2, 1.2), s), mix((1.75, 0, 0), (.85, 0, 0), s), 30, (.16 - .5 * s, 0, 1))
    return up, [L("टर्बाइन", at(2.42, .40, 170), .15, 1.45, 60, -300), L("शाफ़्ट", at(1.30, .098, 150), .95, None, 30, 330), L("पंखा", at(.02, .66, 130), 2.0, None, -40, -240)]
# ---------------------------------------------------------------- 8. the air that never meets the fire
def s11(m, cam, D):
    studio(1.); j = T.Jet(m, gone=CUT, hot=True); hotlight(); a = T.Air(m["air"], 1000, False, -2.0, 4.8, 1.8, .0075, .34); b = T.Air(m["air"], 170, True, -2.0, 4.8, 1.5, seed=3)
    def up(t): j.spin(SP * 1.3 * t); a.set(t); b.set(t); T.fire(t); s = ease(lin(t, D) * .94 + .03); look(cam, mix((-1.7, -3.9, 1.6), (2.2, -4.0, 1.45), s), mix((.50, 0, 0), (1.30, 0, 0), s), 29, (-.42 + .06 * s, 0, 1))
    return up, [L("बाहरी हवा", lambda t: at(1.5, .66, 110), 1.9, None, 40, -300, "आग से गुज़रती ही नहीं")]
def s12(m, cam, D):
    studio(1.); j = T.Jet(m, hot=True); point((2.5, 0, .0), 8, (1, .35, .08), .1); a = T.Air(m["air"], 1100, False, 1.9, 5.0, 2.0, .0085, .40); b = T.Air(m["air"], 210, True, 2.3, 5.0, 1.8, .0085, .36, seed=3)
    def up(t): j.spin(SP * t); a.set(t); b.set(t); s = ease(lin(t, D) * .9 + .05); aim(cam, mix((5.3, -2.2, 1.25), (4.7, -2.5, 1.4), s), mix((2.25, 0, .05), (2.15, 0, .05), s), 27)
    return up, [stat("≈ 5 गुना", "बाहरी हवा, अंदरूनी हवा से", .15)]
# ---------------------------------------------------------------- 9. the push
def s13(m, cam, D):
    sky("day", 120, 1.); p = T.Plane(m, gear=False); a = T.Air(m["air"], 700, False, 1.6, 7.5, 5.0, .020, 1.1, parent=p.jl.root); a2 = T.Air(m["air"], 500, False, 1.6, 7.5, 5.0, .020, 1.1, 5, parent=p.jr.root)
    def up(t): p.spin(150 * t); a.set(t); a2.set(t); s = ease(lin(t, D) * .9 + .05); aim(cam, EN + mix((-4.6, -8.2, -1.3), (-6.0, -9.4, .3), s), EN + mix((.8, .5, .7), (1.2, 1.0, .9), s), 26)
    return up, [L("ठंडी हवा पीछे", lambda t: EN + V((4.0, -.68, .0)), .5, None, 0, 330), dict(kind="arrow", a=lambda t: EN + V((-1.0, -.3, 0)), b=lambda t: EN + V((-3.3, -.3, 0)), on=1.0, off=None, col="amber", w=2.0), dict(kind="stat", text="धक्का आगे", sub="", on=1.0, off=None, y=250)]
def s14(m, cam, D):
    sky("day", 120, 1.); p = T.Plane(m, gear=False, engines=(-1,), gone=CUT, hot=True); par = p.jl.root; a = T.Air(m["air"], 700, False, -2.2, 6, 2.6, .010, .45, parent=par); b = T.Air(m["air"], 200, True, -2.2, 5, 1.8, .006, .3, seed=3, parent=par); l = point(EN + V((1.8, -.24, .05)), 3, (1, .45, .12), .03); k = T.Jet(m, parent=None); k.root.location = EN * 1; k.root.location.y = T.Plane.EY
    def up(t):
        p.spin(SP * 1.3 * t); T.fire(t); s = soft(t, .7, D * .97); r = mix(1.0, 11.5, s**1.7); d = mix((-.25, -1, .42), (-.72, -1, .10), soft(t, .5, 2.6)).normalized(); e = mix((1.72, -.10, .06), (1.5, 1.6, 1.1), soft(t, 1.0, D)) + d * r; a.set(t, eye=e); b.set(t, eye=e); aim(cam, EN + e, EN + mix((1.80, -.10, .05), (1.5, 2.3, 1.1), soft(t, .6, D * .9)), mix(30, 24, s))
    return up, [L("आग", lambda t: EN + at(1.80, .27, 150), .25, 1.15, -190, -260), L("पंखा", lambda t: EN + at(.0, .6, 170), 1.35, 2.35, -200, -280)]
def s15(m, cam, D):
    sky("dusk", 150, 1.15); p = T.Plane(m, gear=False); q = [point(V((T.Plane.EX + 2.4, sg * T.Plane.EY, T.Plane.EZ)), 20, (1, .35, .08), .15) for sg in (1, -1)]; p.root.rotation_euler[1] = R(5)
    def up(t): p.spin(150 * t); s = ease(lin(t, D) * .8 + .1); aim(cam, mix((-13.5, -25.5, -7.5), (-4.5, -32, -8.0), s), mix((15.5, 0, 1.5), (17.8, 0, 3.4), s), 25)
    return up, [dict(kind="end", at=(0, 0, 0), text="", on=.5, off=None)]
ALL = {k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit()}
