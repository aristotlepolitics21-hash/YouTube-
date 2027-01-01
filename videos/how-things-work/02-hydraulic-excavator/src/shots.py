"""The shots. Each function builds its scene and returns (update(t), labels)."""
import math, numpy as np, bpy
from mathutils import Vector as V
from geo import *; from stage2 import *; import model as T, kin, env as E, inner as I
def ease(u): u = max(0., min(1., u)); return u * u * u * (u * (6 * u - 15) + 10)
def soft(t, a, b): return ease((t - a) / (b - a))
def mix(a, b, u): return V(a).lerp(V(b), u) if isinstance(a, (tuple, V)) else a + (b - a) * u
def lin(t, d): return max(0., min(1., t / d))
def L(text, at, on, off=None, dx=150, dy=-90, sub="", size=1.0): return dict(kind="label", text=text, at=at, on=on, off=off, dx=dx, dy=dy, sub=sub, size=size)
def shake(t, a=.02, f=17): return V((math.sin(t * f * 1.3) + math.sin(t * f * 2.1 + 1), math.sin(t * f * 1.7 + 2), math.sin(t * f * 2.3) + math.sin(t * f * 1.1 + 4))) * a * .5
def studio(floor=None, k=1.0):
    sky("studio", 20, .55 * k, show=False); area((-4, -6, 7), (0, 0, 0), 420 * k, 4, (1, .95, .88)); area((6, 3, 5), (0, 0, 0), 380 * k, 2.5, (.55, .75, 1)); area((-5, 5, 2), (0, 0, 0), 200 * k, 3, (.4, .65, 1)); area((-7, -5, 0), (0, 0, 0), 260 * k, 1.2, (1, .97, .94), 9); area((7, -6, 1), (0, 0, 0), 150 * k, .8, (.8, .9, 1), 9)
    if floor is not None: p = Part("fl"); p.verts([(-60, -60, floor), (60, -60, floor), (60, 60, floor), (-60, 60, floor)], [(0, 1, 2, 3)], plain("floor", (.010, .013, .020), .50)); p.done()
def sl(ex, u, v): J = ex.J; p = J["tip"] + kin.rot(J["ang"][1]) @ np.array((u, v)); return p
def wp(ex, p, y=0): a = ex.up.rotation_euler[2]; return V((p[0] * math.cos(a) - y * math.sin(a), p[0] * math.sin(a) + y * math.cos(a), p[1]))
# ---------------------------------------------------------------- 1. the bite
def burst(c, n0, tt, px, zz, rng, sp=(1.2, 3.4)):
    """Clods thrown from a moving front: emission times tt, x positions px."""
    n = c.n; a = rng.uniform(-1, 1, n); v = np.stack([rng.uniform(-1.6, .9, n), a * rng.uniform(.4, 2.2, n), rng.uniform(*sp, n)], 1) * (1 - .5 * (c.r / c.r.max()))[:, None]; return tt, np.stack([px, rng.uniform(-.58, .58, n), zz], 1), v
def digscene(m, cam, turn, predig=0., clear=(), pile=None, **k): sky("sky", turn, 1.25); G = E.Ground(pile=pile, predig=predig); ex = T.Excavator(m, clear=clear, **k); return G, ex
def s01a(m, cam, D):
    G, ex = digscene(m, cam, 134); ld = E.Load(m, ex.bucket); rng = np.random.default_rng(4); U = lambda t: -.75 + 1.05 * soft(t, 0, .62) + .55 * max(0, t - .42); hit = .50
    c1, c2 = E.Clods(300, m["soil"], 1, (.014, .10)), E.Clods(600, m["soil"], 2, (.008, .035)); S = []
    for c in (c1, c2): tt = hit + np.sort(rng.random(c.n)**1.5) * 1.7; X = np.array([E.teeth(U(q))[0] for q in tt]); S.append(burst(c, 0, tt, X + rng.uniform(-.1, .16, c.n), np.full(c.n, .0), rng, (.9, 3.9)))
    d = E.Dust(34, cam); dt = hit + np.sort(rng.random(34)) * 1.3; dp = np.stack([np.array([E.teeth(U(q))[0] for q in dt]), rng.uniform(-.7, .7, 34), np.full(34, .10)], 1)
    def up(t):
        u = U(t); ex.set(*E.digpose(u)); G.dig(E.cutpath(u)); ld.set(.85 * soft(t, .55, 2.0))
        q = math.exp(-max(0, t - hit) * 4) * (t > hit); aim(cam, mix((6.0, -2.45, .34), (5.55, -2.25, .40), lin(t, D)) + shake(t, .05 * q + .006), mix((7.95, .1, 1.12), (7.30, .1, .60), soft(t, .0, 1.3)), 25, 0, 3.1, 2.2)
        for c, (a, b, v) in zip((c1, c2), S): c.fly(t, a, b, v, G.z(b[:, 0] + v[:, 0] * .4, b[:, 1] + v[:, 1] * .4))
        d.set(t, dt, dp, np.array((-.15, -.25, .28)), 1.9, .22, .55, .34)
    return up, []
def spill(c, rng, D, n_, t0=0): return np.sort(rng.random(n_)) * D + t0
def s01b(m, cam, D):
    G, ex = digscene(m, cam, 118); ld = E.Load(m, ex.bucket); rng = np.random.default_rng(5); U = lambda t: 1.75 + 2.75 * (t / D)**1.12
    c = E.Clods(360, m["soil"], 3, (.010, .060)); tt = np.sort(rng.random(360)) * D - .25; P0 = []
    for q in tt: J = kin.pose(*E.digpose(U(max(0, q)))); u = rng.uniform(.55, 1.05); p = J["bkt"] * (1 - u) + J["teeth"] * u; P0.append((p[0], rng.uniform(-.62, .62), p[1]))
    P0 = np.array(P0); v = np.stack([rng.uniform(-.7, .3, 360), np.sign(P0[:, 1]) * rng.uniform(0, .7, 360), rng.uniform(-.2, .7, 360)], 1); d = E.Dust(26, cam); dt = np.sort(rng.random(26)) * D - .4; dp = np.stack([np.interp(dt, [0, D], [5.6, 3.9]), rng.uniform(-.8, .8, 26), np.full(26, .15)], 1)
    def up(t):
        u = U(t); ex.set(*E.digpose(u)); G.dig(E.cutpath(u)); ld.set(.45 + .6 * soft(t, 0, 1.1)); s = lin(t, D); aim(cam, mix((9.9, -5.3, .75), (9.2, -6.2, 1.05), s) + shake(t, .008), mix((3.6, 0, 1.9), (3.2, 0, 2.55), ease(s)), 27); c.fly(t, tt, P0, v, G.z(P0[:, 0], P0[:, 1]) + .01); d.set(t, dt, dp, np.array((-.2, -.3, .25)), 2.0, .35, .6, .26)
    return up, [dict(kind="stat", text="22 टन", sub="मध्यम आकार का हाइड्रोलिक एक्सकेवेटर", on=.15, off=None, y=170)]
# ---------------------------------------------------------------- 2. no motor, no gears in the arm
def s02(m, cam, D):
    G, ex = digscene(m, cam, 124, predig=.9); ld = E.Load(m, ex.bucket); ld.set(1)
    def up(t):
        s = ease(lin(t, D)); ex.set(*E.digpose(4.2 + .7 * s)); J = ex.J; a, b = wp(ex, J["tip"]), wp(ex, J["Q"]); aim(cam, mix((7.6, -3.0, 5.4), (7.9, -3.0, 1.9), s) + shake(t, .006), mix(a + V((-.5, 0, -.1)), b + V((.0, 0, .0)), s), 27, 0, 3.9, 4)
    return up, [L("न मोटर", lambda t: wp(ex, ex.J["tip"], -.28), 1.05, 2.55, -60, -250), L("न गियर", lambda t: wp(ex, ex.J["bkt"], -.28), 2.35, None, -120, 300)]
# ---------------------------------------------------------------- 3. the skin turns to glass
def s03(m, cam, D):
    G, ex = digscene(m, cam, 160, inside=True, pipes=True, predig=.9); pose = E.digpose(4.6); ex.set(*pose)
    def up(t): s = lin(t, D); a = R(-128 + 30 * ease(s)); T.xray(soft(t, .35, 1.25)); T.flow(t * 1.6); ex.fan.rotation_euler[1] = t * 9; r = mix(8.8, 6.9, ease(s)); aim(cam, (-.9 + r * math.cos(a), r * math.sin(a), 3.7), (-.45, 0, 1.75), 31)
    return up, [dict(kind="q", text="ताक़त कहां से?", on=.25, off=None)]
# ---------------------------------------------------------------- 4. exploded view
def s04(m, cam, D):
    studio(None, .7); area((6, -9, 9), (1, 0, 3), 650, 5, (1, .95, .9)); ex = T.Excavator(m, inside=True, man=False); pose = kin.ik(4.3, 1.9, -150); ex.set(*pose); base = {o: o.location.copy() for o in ex.up.children}; und = [o for o in ex.root.children if o is not ex.up][0]
    for h, _ in ex.hoses: h.o.hide_render = True
    off = {ex.body: (-.3, .5, 2.05), ex.cabo: (.9, -1.1, 2.0), ex.eng: (-.3, -.9, .35), ex.boom: (-.9, 0, 3.0), ex.stick: (-.15, 0, 1.5), ex.bucket: (.45, -.4, -.35), ex.idler: (.15, 0, .25), ex.blink: (.45, 0, .05)}
    for n, d in (("boomL", (.1, .3, 1.75)), ("boomR", (.1, -.5, 1.75)), ("stick", (-1.0, 0, 3.75)), ("bucket", (.75, 0, 1.6))): off[ex.cyl[n][0]] = off[ex.cyl[n][1]] = d
    for j in ex.joy: off[j] = off[ex.cabo]
    vl = [o for o in ex.up.children if o.name.startswith("valves")][0]; off[vl] = (.7, -.5, .75); dec = None
    def up(t):
        k = ease((t + .18) / .95) + .035 * lin(t, D)
        for o, l in base.items(): o.location = l + V(off.get(o, (0, 0, 0))) * k
        und.location.z = -.55 * k; a = R(-52 - 13 * lin(t, D)); aim(cam, (1.3 + 17.2 * math.cos(a), 17.2 * math.sin(a), 5.6), (1.55, 0, 2.5), 38)
    at = lambda o, p: (lambda t: o.matrix_world @ V(p)); J = ex.J
    return up, [L("बूम", at(ex.boom, (2.6, -.2, 1.2)), .55, None, -250, -120), L("आर्म", at(ex.stick, (1.0, -.16, .1)), .7, None, -190, 170), L("बकेट", at(ex.bucket, (.8, -.6, .5)), .85, None, 40, 170), L("इंजन + पंप", at(ex.eng, (0, -.4, .4)), 1.0, None, -230, 250), L("सिलेंडर", at(ex.cyl["bucket"][0], (.8, 0, 0)), 1.12, None, 0, -330)]
# ---------------------------------------------------------------- 5. engine drives the pump
def s05(m, cam, D):
    studio(0, .8); e, fan = T.engine(m, None, (0, 0, .42)); lg = glow("rim", (1, .36, .03), 0.); al = area((1.3, -1.6, 1.4), (0, -.7, .6), 26, .8, (1, .75, .5)); p = Part("bed"); [p.box((x, -.05, .30), (.12, 1.5, .10), m["rubber"], bev=.01) for x in (-.16, .16)]; [p.box((x, y, .13), (.10, .10, .26), m["rubber"], bev=.01) for x in (-.16, .16) for y in (-.6, .5)]; p.done()
    oi = T.Pipe("o", m["hot"], .035, None, 16).set([(0, -.60, .80), (0, -.62, 1.05), (.02, -.72, 1.35), (.05, -.95, 1.6), (.1, -1.4, 1.9), (.2, -2.2, 2.3)])
    def up(t): s = ease(lin(t, D)); T.flow(max(0, t - 2.9) * 1.3); oi.o.hide_render = t < 2.95; fan.rotation_euler[1] = -t * 15; v = shake(t, .0016, 60); e.location = V((0, 0, .42)) + v; aim(cam, mix((2.35, .95, 1.50), (1.75, -2.15, 1.25), s), mix((0, .12, .66), (0, -.62, .66), s), 33, 0, None)
    return up, [L("डीज़ल इंजन", (.1, .05, 1.05), .35, 2.75, -40, -240), L("हाइड्रोलिक पंप", (.05, -.72, .76), 2.95, None, -60, 330)]
# ---------------------------------------------------------------- 6. inside the pump
def s06(m, cam, D):
    studio(None, 1.2); area((-1, -5, 5), (0, 0, 0), 300, 2.4, (1, .97, .92)); p = I.Pump(m)
    def up(t): p.set(118 * t); T.flow(t * 1.5); s = ease(lin(t, D)); a = mix(-112, -76, s); r = mix(5.7, 6.9, s); aim(cam, (.35 + r * math.cos(R(a)), r * math.sin(R(a)), mix(2.7, 1.5, s)), mix((.0, 0, -.1), (.25, 0, -.1), s), 31)
    return up, [L("घूमते पिस्टन", lambda t: (.0, -.66, .25), .35, 2.2, -120, -420), L("तेल अंदर", (1.85, -.34, -2.0), 1.75, None, -330, 130), L("दबाव के साथ बाहर", (1.85, -.26, 2.0), 3.1, None, -330, -120)]
# ---------------------------------------------------------------- 7. the pressure
def s07(m, cam, D):
    studio(0, .75); area((.3, -2.4, 2.9), (0, 0, 1.6), 60, 1.2, (1, .97, .93)); set_ = I.gauge(m, (0, 0, 1.72)); I.tyre(m, (.02, -.35, .328), 24)
    def up(t): b = 350 * soft(t, .25, 1.75) + 3.5 * math.sin(t * 31) * soft(t, .6, 1.8); set_(max(0, b)); s = soft(t, 2.35, 3.5); aim(cam, mix((-.10, -1.50, 1.60), (-.22, -2.75, 1.05), s), mix((0, 0, 1.55), (0, 0, .60), s), 33)
    return up, [dict(kind="stat", text="350 बार", sub="मुख्य हाइड्रोलिक दबाव", on=1.35, off=2.55, y=180), L("350 बार", (.30, -.02, 1.9), 3.3, None, 290, -40, "हाइड्रोलिक सिस्टम", 1.1), L("2.3 बार", (.26, -.14, .42), 3.0, None, 190, 60, "आम कार का टायर", 1.1), dict(kind="stat", text="≈ 150 गुना", sub="", on=3.75, off=None, y=725)]
# ---------------------------------------------------------------- 8. joystick and valve
JOY = V((.432, .672, 1.775))                                             # lever head sits under the operator's palm
def s08a(m, cam, D):
    G, ex = digscene(m, cam, 96, predig=.9); ld = E.Load(m, ex.bucket); ld.set(0); area((-.3, .75, 2.75), (.5, .75, 1.8), 30, .5, (1, .95, .88)); area((.5, 1.30, 2.6), (.4, .75, 1.8), 16, .4, (.85, .93, 1))
    def up(t):
        k = soft(t, 1.95, 2.45); ex.hand(k); ex.joy[1].location = JOY + V((0, 0, .018 * k)); ex.joy[1].rotation_euler = (R(-6) * k, R(11) * k, 0); u = -.9 + .0 * t; ex.set(*E.digpose(5.2 - 1.2 * soft(t, 2.1, 4.2))); s = ease(lin(t, D)); aim(cam, mix((-.06, .56, 2.40), (.06, .50, 2.24), s), mix((.80, .80, 1.98), (.50, .72, 1.93), s), 21, 0, .55, 5)
    return up, [L("जॉयस्टिक", lambda t: ex.joy[1].matrix_world @ V((0, 0, .2)), 1.55, None, 140, -260)]
def s08b(m, cam, D):
    studio(None, 1.15); area((0, -5, 3), (0, 0, 0), 240, 2.5, (1, .97, .93)); v = I.Valve(m)
    def up(t): k = soft(t, .30, .95); v.set(k, k > .55); T.flow(max(0, t - .6) * 1.5); s = ease(lin(t, D)); aim(cam, mix((-.9, -4.7, .9), (.55, -5.6, .55), s), mix((0, 0, 0), (0, 0, .05), s), 33)
    return up, [L("वाल्व स्पूल", lambda t: v.sp.matrix_world @ V((.5, -.2, .05)), .25, 1.7, 90, -470), L("पंप से", (0, -.05, -1.9), 1.5, None, 110, 90), L("सिलेंडर की ओर", (.5, -.05, 1.9), 1.95, None, 210, -60), L("टैंक में वापस", (-1, -.05, -1.9), 2.35, None, -60, 130)]
# ---------------------------------------------------------------- 9, 10. the cylinder
def s09(m, cam, D):
    studio(None, 1.15); area((1, -5, 4), (1.5, 0, 0), 260, 2.5, (1, .97, .93)); r = I.Ram(m); r.root.rotation_euler = (0, R(-58), 0); f = lambda t: mix(.75, 1.02, soft(t, 0, 1.9)) + 1.45 * ease((t - 2.0) / 2.3)
    w = lambda x, y=0, z=0: r.root.matrix_world @ V((x, y, z))
    def up(t): r.set(f(t)); T.flow(t * 1.3); s = ease(lin(t, D)); aim(cam, mix((.3, -4.5, 1.7), (1.3, -7.7, 2.3), s), mix((.62, 0, 1.05), (1.35, 0, 2.15), s), 33)
    ar = [dict(kind="arrow", a=(lambda t, y=y: w(f(t) - .62, -.3, y)), b=(lambda t, y=y: w(f(t) - .06, -.3, y)), on=1.9, off=None, col="amber") for y in (-.16, .0, .16)]
    return up, [L("दबाव वाला तेल", lambda t: w(f(t) * .55, -.25, 0), .3, 2.1, 350, -20), L("पिस्टन", lambda t: w(f(t) + .17, -.3, 0), 2.0, None, 210, 150)] + ar
def s10(m, cam, D):
    studio(None, 1.15); area((1, -5, 4), (1.5, 0, 0), 260, 2.5, (1, .97, .93)); r = I.Ram(m); r.root.rotation_euler = (0, R(-90), 0); f = lambda t: .9 + 2.9 * ease(t / D * .92 + .04)
    p = Part("plate"); p.box((5.24, 0, 0), (.22, 2.5, 2.5), m["steel"], bev=.03); p.box((5.42, 0, 0), (.16, 2.1, 2.1), m["cast"], bev=.03); pl = p.done(r.root)
    def up(t): r.set(f(t)); pl.location.x = f(t) - .0; T.flow(t * 1.7); s = ease(lin(t, D)); a = R(mix(-112, -78, s)); c_, s_ = math.cos(a), math.sin(a); q = V((-s_, c_, 0)) * 1.9; aim(cam, V((9.6 * c_, 9.6 * s_, 2.2)) + q, V((0, 0, mix(3.1, 4.1, s))) + q, 29)
    w = lambda x, y=0, z=0: r.root.matrix_world @ V((x, y, z))
    return up, [dict(kind="arrow", a=lambda t: w(f(t) + 5.65, 0), b=lambda t: w(f(t) + 7.1, 0), on=.7, off=None, col="amber", w=2.0), dict(kind="stat", text="≈ 40 टन", sub="120 मिमी × 350 बार", on=.95, off=None, y=620, cx=725)]
# ---------------------------------------------------------------- 11. three movements
def act(m, cam, clear, turn): G, ex = digscene(m, cam, turn, predig=.9, clear=clear); return G, ex
def s11a(m, cam, D):
    G, ex = act(m, cam, ("boomL", "boomR"), 122); ld = E.Load(m, ex.bucket); ld.set(1)
    def up(t): s = ease(lin(t, D) * .9 + .05); ex.set(mix(24, 54, s), mix(-78, -48, s), mix(-184, -184, s)); aim(cam, mix((6.4, -6.4, .75), (6.2, -6.9, .95), s), mix((2.9, 0, 2.2), (2.7, 0, 2.9), s), 26)
    return up, [L("बूम ऊपर", lambda t: wp(ex, (ex.J["boom_base"] + ex.J["boom_pin"]) / 2, -.46), .35, None, -60, 330, "2 सिलेंडर", 1.1)]
def s11b(m, cam, D):
    G, ex = act(m, cam, ("stick",), 122)
    def up(t): s = ease(lin(t, D) * .94 + .03); ex.set(34, mix(-28, -92, s), mix(-95, -168, s)); aim(cam, mix((7.4, -6.6, 4.9), (6.6, -7.0, 4.6), s), (3.9, 0, 4.05), 29)
    return up, [L("आर्म अंदर", lambda t: wp(ex, ex.J["stick_base"] * .55 + ex.J["stick_tail"] * .45, -.1), .15, None, -90, -250, "1 सिलेंडर", 1.1)]
def s11c(m, cam, D):
    G, ex = act(m, cam, ("bucket",), 122); ld = E.Load(m, ex.bucket); ld.set(0)
    def up(t): s = ease(lin(t, D) * .94 + .03); ex.set(36, -62, mix(-72, -196, s)); aim(cam, mix((8.4, -4.9, 2.5), (8.0, -5.1, 2.3), s), (5.75, 0, 3.0), 27)
    return up, [L("बकेट मुड़ी", lambda t: wp(ex, (ex.J["bkt_base"] + ex.J["Q"]) / 2, -.1), .15, None, 90, -240, "1 सिलेंडर", 1.1)]
# ---------------------------------------------------------------- 12. two tonnes out
def s12(m, cam, D):
    A = -62.; ca, sa = math.cos(R(A)), math.sin(R(A)); px, py = 5.05 * ca, 5.05 * sa; sky("sky", 40, 1.25); G = E.Ground(pile=(px, py, 2.15, 1.05), x0=-.5, x1=8.5, hw=7.2, res=.07, predig=0); ex = T.Excavator(m); ld = E.Load(m, ex.bucket); rng = np.random.default_rng(8)
    K = lambda t: -184 + 112 * soft(t, .35, 1.75); PV = lambda t: (5.75, 3.35 + .25 * soft(t, .6, 2.6)); W = lambda x, y, z: np.stack([x * ca - y * sa, x * sa + y * ca, z], -1); C = []
    for n, sd, r in ((700, 11, (.016, .11)), (1100, 12, (.008, .045))):
        c = E.Clods(n, m["soil"], sd, r); tt = .78 + np.sort(rng.beta(1.6, 2.6, n)) * 1.9; P = []
        for q in tt: J = kin.pose(*kin.ik(*PV(q), K(q))); u = rng.uniform(.45, 1.0); p = J["bkt"] * (1 - u) + J["teeth"] * u; P.append((p[0], rng.uniform(-.52, .52), p[1]))
        P = np.array(P); v = np.stack([rng.uniform(-.7, .1, n), rng.uniform(-.25, .25, n), rng.uniform(-1.3, -.1, n)], 1); C.append((c, tt, W(*P.T), W(*v.T)))
    d = E.Dust(44, cam, col=(.60, .47, .34)); dt = 1.15 + np.sort(rng.random(44)) * 1.7; dp = np.stack([px + rng.normal(0, .55, 44), py + rng.normal(0, .55, 44), rng.uniform(.8, 1.3, 44)], 1)
    def up(t):
        ex.set(*kin.ik(*PV(t), K(t)), swing=A - 26 * (1 - ease((t + .9) / 1.5))); f = 1 - soft(t, .75, 2.1); ld.set(f * 1.0, .0); s = ease(lin(t, D)); aim(cam, mix((8.6, -6.7, .85), (8.1, -7.5, .75), s) + shake(t, .006), mix((1.9, -3.4, 3.0), (2.0, -3.7, 2.7), s), 24)
        for c, a, b, v in C: q = b + v * .7; c.fly(t, a, b, v, G.z(q[:, 0], q[:, 1]) + .01)
        d.set(t, dt, dp, np.array((.25, .2, .22)), 2.3, .40, .45, .13)
    return up, [dict(kind="stat", text="≈ 2 टन", sub="1.19 घन मीटर की एक भरी बकेट", on=.75, off=None, y=170)]
# ---------------------------------------------------------------- 13, 14. conclusion and call back to the start
def s13(m, cam, D):
    G, ex = digscene(m, cam, 132, predig=.9, clear=("boomL", "boomR", "stick", "bucket")); ld = E.Load(m, ex.bucket); ld.set(1)
    def up(t): s = lin(t, D); ex.set(*E.digpose(4.3 + 1.2 * ease(s))); a = R(mix(-62, -38, ease(s))); r = mix(9.3, 11.2, s); aim(cam, (2.6 + r * math.cos(a), r * math.sin(a), mix(.65, 1.15, s)), (2.9, 0, mix(2.6, 2.9, s)), 28)
    return up, []
def s14(m, cam, D):
    G, ex = digscene(m, cam, 150, predig=.9); ld = E.Load(m, ex.bucket); ld.set(0)
    def up(t): s = lin(t, D); ex.set(*E.digpose(mix(1.0, -.72, ease(s * 1.02)) if False else -1 + 0 * t) if s < 0 else kin.ik(*(np.array((6.3, 3.6, -120)) + (np.array((7.9, 2.75, -54)) - np.array((6.3, 3.6, -120))) * ease(s)))); a = R(mix(-40, -66, ease(s))); r = mix(12.9, 13.9, ease(s)); aim(cam, (2.6 + r * math.cos(a), r * math.sin(a), mix(1.6, .8, ease(s))), (mix(3.1, 4.0, ease(s)), 0, 2.6), 24)
    return up, [dict(kind="end", on=.15, off=None)]
ALL = {k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit()}
