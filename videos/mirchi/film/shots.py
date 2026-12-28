"""MIRCHI episode 1, eighteen shots. Each function builds a shot and returns (duration, update(t), camera(t))."""
from desert import *
from desert import _if_, _sph
SPEED = 8.5; HS = .78
R180 = E(0, 0, 180)
def shake(t, a=1., s=0): return V(noise(t * 9, s, 1), noise(t * 9, s, 5), noise(t * 11, s, 9)) * .035 * a
def ride(h, q, t, up=0.):
    """Seat the mongoose on the blackbuck. up 0 seated .. 1 standing."""
    W = q.body.world(); Q = W.to_quaternion(); seat = W @ V(.10, 0, .145); h.root.sc = HS; h.root.rot = Q.slerp(Quaternion(), .55 + .4 * up); h.hips.loc = V(0, 0, .33); bob = .018 * math.sin(t * 2 * pi * 2.4 + .6)
    h.root.loc = seat - h.root.rot @ V(0, 0, .33 * HS) + V(0, 0, .075 * HS + bob + up * .20)
    h.hips.rot = E(0, lerp(34, 14, up), 0); h.chest.rot = E(0, 0, 0); h.neck.rot = E(0, -12, 0); h.head.rot = E(0, lerp(-20, -6, up), 0)
    for k, y in (("L", 1), ("R", -1)):
        h.step(k, W @ lerp(V(.12, y * .175, -.02), V(.02 + .1 * y, y * .06, .17), up), W.to_quaternion() @ V(1, y * .5, .5)); h.reach(k, (W @ V(.44, y * .055, .23)).lerp(h.chest.pos((.10, y * .36, .22 + .05 * math.sin(t * 9 + y))), up), None)
def drive_bear(b, c, t, look=0.):
    """Bear on the seat holding the reins."""
    W = c.body.world(); Q = W.to_quaternion(); b.root.rot = Q; b.root.loc = W @ V(.95, 0, 1.34 + .30 - .92 + .02 * math.sin(t * 15)); b.hips.rot = E(0, 10, 0); b.neck.rot = E(0, -4, look * .4); b.head.rot = E(3 * math.sin(t * 7), 0, look * .6)
    for k, y in (("L", 1), ("R", -1)): b.step(k, W @ V(1.62, y * .34, 1.0), Q @ V(1, y * .3, 1)); b.reach(k, b.hips.pos((.78, y * .26, .38 + .06 * math.sin(t * 14 + y))), Q @ V(-.3, y, -.6), E(0, -70, 0))
def camel_go(q, c, ph, dx=4.6): q.gallop(ph, .85); q.root.loc = V(c.root.loc.x + dx, 0, 0)
def reins(rs, b, q):
    for r, k, y in zip(rs, "LR", (1, -1)): r.set(b.arm[k][2].pos((.05, 0, -.12)), q.head.pos((.30, .12 * y, -.02)))
def rig(cx, sacks=True, camel=True, broken=False, edge=None):
    build(cx, edge); c = Cart(sacks, broken); b = Biped("bear"); q = Quad("camel") if camel else None; rs = [Rope(), Rope()] if camel else []; return c, b, q, rs
def wheel_dust(c, x0, dur, **k): return [trail(lambda t, y=y: (x0 + SPEED * t - .3, y, .1), dur, seed=int(10 + y), **{**dict(rate=16, s1=1.0, a=.5), **k}) for y in (-1.08, 1.08)]
def lid(b, deg): b.lid.rot = E(0, -deg, 0)

def a1():   # tease: the golden mango, then the lid slams
    build(0); c = Cart(True); m = Mango(c.box.n, (0, 0, .185), .10); c.sacks[1].vis = c.sacks[3].vis = False; b = Biped("bear"); lp = bpy.data.lights.new("g", "POINT"); lp.energy = 5; lp.color = (1, .62, .2); lp.shadow_soft_size = .12; o = link(bpy.data.objects.new("g", lp)); c.box.glow.add(o); hit = 2.22
    def up(t):
        c.drive(SPEED * .5 * t, t, 1.4); m.n.rot = E(9 * math.sin(t * 6), 5 * math.sin(t * 8.3), 14 * math.sin(t * 3)); m.n.loc = m.n.rest + V(.012 * math.sin(t * 7), .01 * math.sin(t * 9), .006 * abs(math.sin(t * 16)))
        b.rest(); W = c.body.world(); b.root.rot = E(0, 0, -90); b.root.loc = W @ V(.20, .74, .42); b.hips.rot = E(0, 22, 0); k = smooth(1.55, hit, t) ** 2.2; lid(c.box, lerp(108, 0, k) + (2.5 * math.exp(-(t - hit) * 14) if t > hit else 0))
        tip = c.box.lid.pos((.40, 0, .10)); b.reach("R", V(tip.x + .02, tip.y + .22, tip.z + .16).lerp(W @ V(-.75, .35, 2.5), 1 - smooth(1.05, 1.62, t)), V(-.6, .6, .9), E(0, -52, 0)); b.arm["L"][0].rot = E(-10, 0, 0); b.face(.3, 14)
    def cam(t): x = SPEED * .5 * t + .18; k = smooth(0, 2.1, t); return V(x + lerp(.86, .62, k), -.32 - lerp(.44, .34, k), lerp(2.02, 1.78, k)) + shake(t, .15 + .8 * (t > hit) * math.exp(-(t - hit) * 6)), V(x - .02, -.30, 1.21), 38, .006
    return 3., up, cam
def a2():   # the chase, seen from the front
    x0 = -8; hx = lambda t: x0 + SPEED * t - 2.6 + .6 * t; c, b, q, rs = rig(12); h = Biped("hero"); k = Quad("buck"); wheel_dust(c, x0, 3); trail(lambda t: (x0 + SPEED * t + 4.2, 0, .1), 3, rate=16, s1=.8, a=.4, seed=5); trail(lambda t: (hx(t) - .2, -2.35, .05), 3, rate=12, s1=.55, a=.45, seed=6)
    def up(t):
        x = x0 + SPEED * t; c.drive(x, t); camel_go(q, c, t * 1.75); b.rest(); drive_bear(b, c, t, 24 * smooth(1.2, 1.7, t) * -1); b.face(.28, 14, look=(-20 * smooth(1.1, 1.6, t), 0)); b.flap(t); b.jaw.rot = E(0, 8 + 6 * math.sin(t * 9), 0); reins(rs, b, q)
        k.gallop(t * 2.5 + .3); k.root.loc = V(hx(t), -2.35, 0); h.rest(); ride(h, k, t); h.wag(t, 14, 2, 14, 10); h.flap(t, 1.2); h.face(.22, 12)
    def cam(t): x = x0 + SPEED * t; return V(x + lerp(9.0, 7.6, t / 3), -5.3, 1.05) + shake(t, .9), V(x + .3, -1.5, 1.70), 40, 0
    return 3., up, cam
def a3():   # the bear turns and hurls a sack
    x0 = 10; c, b, q, rs = rig(24); s = sack(None, (0, 0, 0), None, 7, 1.05); c.sacks[1].vis = False; wheel_dust(c, x0, 3, a=.35); rel = 2.22; rd = {}
    tr = [Puffs([(rel + i * .03, V(x0 + SPEED * rel - 1.3 - i * .10 + SPEED * i * .03, -.1, 3.15 + .03 * i), V(SPEED * .6 - 3, 0, .2), .9, .06, .35, .9) for i in range(18)], chili())]
    def up(t):
        x = x0 + SPEED * t; c.drive(x, t); camel_go(q, c, t * 1.75); b.rest(); W = c.body.world(); tu = smooth(.0, .55, t); b.root.rot = E(0, 0, lerp(40, 180, tu)); b.root.loc = W @ V(.32, .08, 1.0); lift = smooth(.75, 1.55, t); th = smooth(1.95, rel + .12, t); wind = smooth(1.5, 1.95, t) * (1 - th)
        b.hips.loc = V(0, 0, .92 - .16 * smooth(.55, .8, t) * (1 - lift)); b.hips.rot = E(0, 26 * smooth(.5, .8, t) * (1 - lift) - 16 * wind + 30 * th, 0); b.neck.rot = E(0, -8, 0); b.head.rot = E(0, 10 - 14 * wind, 0)
        for k, y in (("L", 1), ("R", -1)):
            b.step(k, W @ V(.32 - .05 * y, -y * .30, 1.05), V(-1, -y * .3, .1)); low = b.root.pos((.62, y * .30, .42)); hi = b.root.pos((lerp(.22, -.05, wind) + 1.05 * th, y * .30, lerp(2.42, 1.85, th))); b.reach(k, low.lerp(hi, lift), b.root.rot @ V(-.1, y, -.35), E(0, -40, 0))
        mid = (b.arm["L"][2].pos((.05, -.05, -.12)) + b.arm["R"][2].pos((.05, .05, -.12))) / 2
        if t < rel: s.rot = b.root.rot @ E(80 * lift, 0, 90 * 0); s.loc = mid + V(0, 0, lerp(-.30, .72, lift)) - (s.rot @ V(0, 0, .3)) * lift; rd["p"], rd["q"] = s.loc.copy(), s.rot.copy()
        else: g = t - rel; s.loc = rd["p"] + V((SPEED - 5.2) * g, -.5 * g, 2.2 * g - 4.9 * g * g); s.rot = rd["q"] @ E(0, 260 * g, 90 * g)
        s.vis = t > .6; b.face(.22, 20 * tu, look=(0, 14), wide=.05); b.flap(t); b.jaw.rot = E(0, 6 + 20 * smooth(1.5, 2.0, t), 0); reins(rs, b, q); [setattr(r.n, "vis", False) for r in rs]
    def cam(t): x = x0 + SPEED * t; return V(x - 4.5, -.75, 1.62) + shake(t, 1.6), V(x + .15, .05, 2.55), 33, 0
    return 3., up, cam
def a4():   # red cloud, then the leap
    build(4); h = Biped("hero", .0); k = Quad("buck"); s = sack(None, (0, 0, 0), None, 7, 1.05); hit = .42; burst(hit, (0, 0, .3), 100, 7.5, 2.0, 5.2, 1., 3, 1.15, drag=1.9, span=.25); burst(hit, (0, 0, .3), 40, 12, 1.3, 2.6, 1., 9, .5, drag=3); Grit(hit, (0, 0, .3), 90, 7, mat("chilli", tuple(CRIM), .95, bump=.8, scale=60, vary=.4), .03); T0 = .95
    burst(T0 + .12, (1.2, 0, 1.6), 26, 6, .9, 2.0, 1., 21, .6, dirv=(1, 0, .25), cone=.45, floor=False)
    def up(t):
        g = max(0, hit - t); s.loc = V(7.5 * g * 1.0, 0, .2 + 5.5 * g - 1.5 * g * g); s.rot = E(200 * t, 300 * t, 0); s.vis = t < hit
        u = (t - T0) / 1.95; x = -1.6 + 8.6 * u; k.root.loc = V(x, .15 * math.sin(u * 3), 2.15 * 4 * u * (1 - u) * (.85) if 0 < u < 1 else 0); k.leap(clamp(u)); vis = t > T0; k.root.vis = vis; h.root.vis = vis; h.rest(); ride(h, k, t); h.hips.rot = E(0, 50, 0); h.wag(t, 16, 1.2, -6, -12); h.flap(t, .6); h.face(.0, 0, wide=.12, look=(0, 0))
        for kk, y in (("L", 1), ("R", -1)): h.reach(kk, k.neck.pos((.13, y * .075, .10)))
    def cam(t): return V(10.6, -4.4, .85) + shake(t, 2.4 * math.exp(-max(0, t - hit) * 4) * (t > hit)), V(lerp(.6, 6.6, smooth(1.15, 3.0, t)), 0, lerp(2.0, 1.75, smooth(1.4, 2.6, t))), lerp(31, 52, smooth(1.35, 2.5, t)), 0
    return 3., up, cam
def a5():   # dusted red, one tiny sneeze, eyes narrow
    x0 = 20; build(32); h = Biped("hero", .85); k = Quad("buck"); sn = 1.42; hx = lambda t: x0 + SPEED * t; trail(lambda t: (hx(t) - .3, 0, 1.3), 3, rate=9, s0=.03, s1=.22, a=.5, seed=8, m=chili(), life=.7, back=(SPEED * .55, 0, .1), spread=.2, pre=.6); trail(lambda t: (hx(t) - .3, 0, .1), 3, rate=12, s1=.6, a=.45, seed=6)
    burst(sn, (hx(sn) + .62, -.05, 1.43), 24, 3.0, .20, .75, 1., 5, dirv=(1, -.25, -.1), cone=.35, s0=.02, floor=False, drag=3.); BAKE[-1].__self__.it = [(a, p, v + V(SPEED, 0, 0) * 1.0, l, u, w, e) for a, p, v, l, u, w, e in BAKE[-1].__self__.it]
    def up(t):
        k.gallop(t * 2.5, .7); k.root.loc = V(hx(t), 0, 0); h.rest(); ride(h, k, t); inh = smooth(.75, sn - .06, t) * (1 - smooth(sn - .05, sn + .03, t)); ex = smooth(sn - .05, sn + .03, t) * (1 - smooth(sn + .15, sn + .5, t)); an = smooth(2.0, 2.35, t); h.hips.rot = E(0, 26 + 16 * an, 0)
        h.head.rot = E(0, -14 - 24 * inh + 22 * ex - 14 * an, -14); h.wag(t, 14, 2, 14, 10); h.flap(t); bl = max(max(0, math.sin(t * 13)) ** 8 * (t < .8), smooth(sn - .2, sn - .08, t) * (1 - smooth(sn + .2, sn + .35, t))); h.face(max(.05 + .16 * smooth(.4, .9, t) + .26 * an, bl), 22 * an, .35 * an + .25 * inh, wide=.08 * (1 - an)); [setattr(e, "rot", E(0, 0, 0) @ E(0, -30 * an + 25 * inh, 0)) for e in h.ears]
    def cam(t): x = hx(t); k_ = smooth(0, 3, t); return V(x + lerp(1.12, .92, k_), -lerp(1.34, 1.10, k_), 1.56) + shake(t, .3), V(x + lerp(.16, .23, k_), -.02, lerp(1.44, 1.31, k_)), 56, .02
    return 3., up, cam
def b1():   # alongside: he stands on the blackbuck
    x0 = -20; c, b, q, rs = rig(-4); h = Biped("hero", .5); k = Quad("buck"); wheel_dust(c, x0, 4, a=.35); hx = lambda t: x0 + SPEED * t + lerp(-3.4, -.55, smooth(0, 1.7, t)); trail(lambda t: (hx(t) - .3, -2.3, .05), 4, rate=12, s1=.6, a=.4, seed=6)
    def up(t):
        x = x0 + SPEED * t; c.drive(x, t); camel_go(q, c, t * 1.75); b.rest(); drive_bear(b, c, t); b.face(.3, 14); b.flap(t); reins(rs, b, q); k.gallop(t * 2.5, .8); k.root.loc = V(hx(t), -2.3, 0); st = smooth(1.75, 2.6, t); wb = st * math.sin(t * 8.5) * (1 - .6 * smooth(3.1, 3.6, t)); cr = smooth(3.45, 3.95, t)
        h.rest(); ride(h, k, t, st); h.root.rot = h.root.rot @ E(9 * wb, 0, 0); h.root.loc += V(0, .03 * wb, -.10 * cr); h.hips.rot = E(0, lerp(34, 12, st) + 26 * cr, 14 * st); h.head.rot = E(-8 * wb, lerp(-18, -4, st) - 14 * cr, 22 * st)
        for kk, y in (("L", 1), ("R", -1)): h.step(kk, k.body.pos(lerp(V(.12, y * .175, -.02), V(.03 + .10 * y, y * .055, .175), st)), h.root.rot @ V(1, y * .5, .5))
        for kk, y in (("L", 1), ("R", -1)): h.reach(kk, k.body.pos((.44, y * .055, .23)).lerp(h.chest.pos((.04, y * .37, .24 + .12 * y * wb)), st), None)
        h.wag(t, 20, 1.4, 14, 8); h.flap(t); h.face(.12, 10 * st, wide=.06)
    def cam(t): x = x0 + SPEED * t; k_ = smooth(0, 4, t); hh = hx(t); return V(hh + lerp(2.6, 1.7, k_), -lerp(6.3, 5.3, k_), lerp(1.0, 1.35, k_)) + shake(t, .8), V(hh + lerp(.75, .42, k_), -1.9, lerp(1.45, 1.62, k_)), 36, 0
    return 4., up, cam
def b2():   # slow-motion leap across the gap
    x0 = 12; c, b, q, rs = rig(18); h = Biped("hero", .5); k = Quad("buck"); sl = .30; wheel_dust(c, x0, 3, a=.3, rate=9)
    def up(t):
        g = t * sl; x = x0 + SPEED * g; c.drive(x, g); camel_go(q, c, g * 1.75); b.rest(); drive_bear(b, c, g); b.flap(g); k.gallop(g * 2.5 + .5, .8); k.root.loc = V(x - .6, -2.75, 0); u = clamp((t + .15) / 3.05); h.rest(); h.root.sc = HS; h.root.loc = V(x - .72 + .1 * u, lerp(-2.55, -.95, u), lerp(1.05, 1.60, u) + 1.0 * 4 * u * (1 - u) * .62); yaw = 62
        h.root.rot = E(0, 0, yaw) @ E(0, lerp(38, 88, smooth(0, .8, u)), 0); h.hips.rot = E(0, 0, 0); h.chest.rot = E(0, 0, 0); h.head.rot = E(0, -58, -8 * math.sin(u * 3)); Q = h.root.rot
        for kk, y in (("L", 1), ("R", -1)): h.reach(kk, h.chest.pos((.10, y * .13, .50)), Q @ V(.2, y, 0), E(0, 0, 0)); h.leg[kk][0].rot = E(8 * y, 18 + 16 * y * math.sin(t * 2.2), 0); h.leg[kk][1].rot = E(0, 26 + 14 * y, 0); h.leg[kk][2].rot = E(0, 50, 0)
        h.wag(t, 9, .5, 6, 8); h.flap(t, .35); h.face(.0, 6, wide=.14); [setattr(e, "rot", E(0, -30, 0)) for e in h.ears]
    def cam(t): x = x0 + SPEED * t * sl; return V(x + 1.35, -3.75, .75) + shake(t, .15), V(x - .45, lerp(-2.2, -1.3, t / 3), lerp(1.62, 2.05, t / 3)), 38, .01
    return 3., up, cam
def b3():   # face first into the chilli, then the creep past the bear
    x0 = -10; c, b, q, rs = rig(10); h = Biped("hero", .45); r = Biped("hero", 1.); hit = .42; tgt = V(-.70, .05, 1.0); W0 = lambda t: V(x0 + SPEED * t, 0, 0); wheel_dust(c, x0, 5, a=.25, rate=9)
    for tt, n, sp in ((hit, 34, 2.6), (1.62, 26, 2.0)): bb = burst(tt, tuple(W0(tt) + V(-.70, .05, 1.75)), n, sp, .42, 1.15, 1., 6 + n, 1.4, s0=.05, floor=False, drag=3.); bb.it = [(a, p, v + V(SPEED * 1.35, 0, 0), l, u, w, e) for a, p, v, l, u, w, e in bb.it]
    def up(t):
        x = x0 + SPEED * t; c.drive(x, t); W = c.body.world(); camel_go(q, c, t * 1.75); b.rest(); drive_bear(b, c, t); b.face(.3, 14); b.flap(t); reins(rs, b, q); c.sacks[3].sc = .9; sq = math.exp(-abs(t - hit - .05) * 9) * (t > hit); c.sacks[3].sc = (.9 * (1 + .18 * sq), .9 * (1 + .18 * sq), .9 * (1 - .22 * sq))
        h.root.vis = t < 1.62; r.root.vis = not h.root.vis; h.rest(); h.root.sc = HS; u = clamp(t / hit)
        dv = W @ V(lerp(-1.05, -.72, u), lerp(-1.1, .05, u), lerp(2.75, 2.12, u) + .1 * math.sin(u * pi)); h.root.rot = E(0, 0, 25) @ E(0, lerp(110, 176, u), 0); wr = math.sin(t * 34) * (t > hit) * (1 if t < 1.25 else .3); h.root.loc = dv - h.root.rot @ V(0, 0, .33 * HS) + V(0, 0, .03 * wr * (t > hit))
        for kk, y in (("L", 1), ("R", -1)): h.arm[kk][0].rot = E(24 * y, -165, 0); h.leg[kk][0].rot = E(10 * y, -20 + 34 * y * wr, 0); h.leg[kk][1].rot = E(0, 40 + 30 * y * wr, 0)
        h.wag(t, 26, 3, -6, 0); h.face(1)
        # the red mongoose pops up, shakes, climbs down and tiptoes
        r.rest(); r.root.sc = HS; p = smooth(1.62, 1.86, t); j = smooth(2.45, 2.85, t); w = smooth(2.85, 4.8, t); pos = V(-.70, .05, lerp(1.02, 1.36, p)); pos = pos.lerp(V(-.52, -.34, 1.03), j) + V(0, 0, .22 * math.sin(j * pi)); pos = pos.lerp(V(-.18, -.34, 1.03), w); r.root.loc = W @ pos; r.root.rot = E(0, 0, lerp(-60, -8, j)); sh = math.sin(t * 52) * smooth(1.86, 1.95, t) * (1 - smooth(2.2, 2.4, t)); crn = smooth(2.7, 3., t)
        r.hips.rot = E(0, 28 * crn, 0); r.hips.loc = V(0, 0, .33 - .05 * crn); r.head.rot = E(0, -20 * crn - 5, 24 * sh + 0); st = w * 4 * pi
        for kk, y in (("L", 1), ("R", -1)):
            if j > .5: ph = math.sin(st + (0 if y > 0 else pi)); r.step(kk, r.root.pos((.10 * math.cos(st + (0 if y > 0 else pi)) * (w < 1), .07 * y, .025 + .09 * max(0, ph) * (0 < w < 1))))
            else: r.leg[kk][0].rot = E(6 * y, -40 * math.sin(j * pi), 0); r.leg[kk][1].rot = E(0, 60 * math.sin(j * pi), 0)
            r.reach(kk, r.chest.pos((.17, y * .085, .16 + .02 * math.sin(st + y))), None, E(0, 25, 0))
        r.wag(t, 12, 1.2, 14, 6); r.flap(t, .7); r.face(.02 + .98 * (max(0, math.sin((t - 1.9) * 16)) ** 6) * (1.8 < t < 2.4), 0, wide=.12, look=(0, -12 * w))
    def cam(t): x = x0 + SPEED * t; k_ = smooth(1.8, 4.6, t); return V(x + lerp(-2.95, -1.95, k_), lerp(-1.45, -1.22, k_), lerp(2.85, 2.25, k_)) + shake(t, .7), V(x + lerp(-.40, -.02, k_), lerp(-.05, -.18, k_), lerp(1.90, 1.72, k_)), 28, 0
    return 5., up, cam
def b4():   # the box knocks from the inside
    x0 = 10; build(18); c = Cart(True); r = Biped("hero", 1.); kn = (1.15, 1.42)
    def up(t):
        x = x0 + SPEED * t; c.drive(x, t, .6); W = c.body.world(); r.rest(); r.root.sc = HS; r.root.loc = W @ V(-.21, -.32, 1.03); r.hips.loc = V(0, 0, .31); fr = smooth(1.15, 1.22, t); r.hips.rot = E(0, 26 - 14 * fr, 0); r.head.rot = E(0, 6 - 8 * fr, 0); r.neck.rot = E(0, 0, 0)
        for kk, y in (("L", 1), ("R", -1)): r.step(kk, W @ V(-.18, -.32 + .06 * y, 1.055)); r.reach(kk, (W @ V(-.02, -.32 + .11 * y, 1.50)).lerp(W @ V(.03, -.32 + .10 * y, 1.355), smooth(.15 + .1 * (y > 0), .85, t)) + V(-.05, 0, .11) * fr, None, E(0, -62, 0))
        k_ = sum(math.exp(-(t - a) * 16) * abs(math.sin((t - a) * 26)) for a in kn if t > a); lid(c.box, 15 * k_); c.box.n.loc = c.box.n.rest + V(0, 0, .035 * k_); r.wag(t, 4 if t > 1.15 else 12, 1.2, 14, 6); r.flap(t, .5); r.face(.18 - .18 * fr, 0, wide=.10 + .22 * fr, look=(0, 34 - 6 * fr)); [setattr(e, "rot", E(0, 16 * fr, 0)) for e in r.ears]
    def cam(t): x = x0 + SPEED * t; k_ = smooth(1.4, 3, t); return V(x + lerp(.98, .84, k_), -.32 - lerp(.42, .34, k_), 1.74) + shake(t, .2), V(x - .08, -.32, lerp(1.50, 1.53, k_)), 32, .008
    return 3., up, cam
def stand_bear(b, W, x=.55, y=0., crouch=0.):
    b.root.rot = R180; b.root.loc = W @ V(x, y, 1.0); b.hips.loc = V(0, 0, .92 - crouch)
    for k, s in (("L", 1), ("R", -1)): b.step(k, W @ V(x - .04, y - s * .34, 1.06), V(-1, -s * .35, .1))
def c1():   # a shadow falls over him
    x0 = -5; c, b, q, rs = rig(4, camel=False); c.sacks[1].vis = c.sacks[3].vis = False; r = Biped("hero", 1.)
    def up(t):
        x = x0 + SPEED * t; c.drive(x, t, .7); W = c.body.world(); b.rest(); ri = smooth(.15, 1.5, t); stand_bear(b, W, .78, -.12, lerp(.30, 0, ri)); b.hips.rot = E(0, lerp(34, 14, ri), 0); b.neck.rot = E(0, 8, 0); b.head.rot = E(0, 14, 0); b.face(.30, 22, look=(0, 14)); b.flap(t); b.jaw.rot = E(0, 4 + 16 * smooth(1.6, 2.2, t), 0)
        for k, y in (("L", 1), ("R", -1)): b.reach(k, b.root.pos((.55, y * lerp(.45, .88, ri), lerp(.8, 1.55, smooth(.8, 2.4, t)))), b.root.rot @ V(-.3, y, -.2), E(0, -45, 0))
        r.rest(); r.root.sc = HS; r.root.loc = W @ V(-.52, -.26, 1.03); r.hips.loc = V(0, 0, .30); lu = smooth(1.0, 2.1, t); r.hips.rot = E(0, 22 - 26 * lu, 0); r.head.rot = E(0, -4 - 34 * lu, 0)
        for kk, y in (("L", 1), ("R", -1)): r.step(kk, W @ V(-.49, -.26 + .06 * y, 1.055)); r.reach(kk, r.chest.pos((.16, y * .10, .15)), None, E(0, 20, 0))
        r.wag(t, 6, 1.2, 14, 6); r.flap(t, .6); r.face(0, wide=.2)
    def cam(t): x = x0 + SPEED * t; return V(x - 1.95, -.66, 1.36) + shake(t, .5), V(x + .15, -.22, lerp(1.86, 2.08, smooth(.2, 2.2, t))), 25, 0
    return 3., up, cam
def c2():   # swipe, duck between the legs, claws split the rail
    x0 = 0; c, b, q, rs = rig(17, camel=False, broken=True); c.box.n.rest = c.box.n.loc = V(-.55, .45, 1.0); [setattr(s_, "vis", i < 2) for i, s_ in enumerate(c.sacks)]; r = Biped("hero", 1.); hit = 1.52; wheel_dust(c, x0, 4, a=.25, rate=9); w = mat("wood"); ch = Grit(hit, (x0 + SPEED * hit - .25, -.92, 1.42), 46, 3.2, w, .035, 11, (SPEED / 3.2, -1.2, .8), .5)
    def up(t):
        x = x0 + SPEED * t; c.drive(x, t, 1.); W = c.body.world(); b.rest(); wd = smooth(.2, .95, t); sw = smooth(1.12, 1.62, t); rc = smooth(1.75, 2.4, t); stand_bear(b, W, .45, .10, .06 + .10 * sw * (1 - rc)); tw = lerp(-34, 46, sw) * wd * (1 - rc)
        b.hips.rot = E(0, 14 + 14 * sw * (1 - rc), tw); b.head.rot = E(0, 12 + 12 * rc, -tw * .6); b.face(.2, 22, look=(0, 16)); b.flap(t); b.jaw.rot = E(0, 10 + 24 * smooth(.9, 1.2, t) * (1 - rc), 0)
        lo = b.root.pos((.45, .62, .95)); hi = b.root.pos((.10, .95, 2.35)); en = W @ V(-.30, -1.02, 1.38); fin = b.root.pos((.45, .55, .9)); a = lo.lerp(hi, wd); m = W @ V(-.62, -.35, 1.95); a = a.lerp(m, clamp(sw * 2)) if sw < .5 else m.lerp(en, sw * 2 - 1); a = a.lerp(fin, rc); b.reach("L", a, b.root.rot @ V(-.3, 1, .3), E(0, -50, 0)); b.reach("R", b.root.pos((.35, -.75, 1.1)), None, E(0, -40, 0))
        for n, s_ in c.rails: g = max(0, t - hit); k_ = 1 - math.exp(-g * 9); n.rot = E(0, s_ * 20 * k_, -s_ * 46 * k_ * (1 + .2 * math.exp(-g * 3) * math.sin(g * 22)))
        r.rest(); r.root.sc = HS; d = smooth(1.18, 2.35, t); r.root.loc = W @ V(lerp(-.72, .98, d), lerp(-.12, .10, smooth(1.1, 1.5, t)), 1.03); du = smooth(1.0, 1.3, t); fl = du * (1 - smooth(2.3, 2.7, t)); r.hips.loc = V(0, 0, lerp(.33, .17, fl)); r.hips.rot = E(0, 78 * fl, 0); r.head.rot = E(0, -30 * (1 - du) - 58 * fl, 0); tn = smooth(2.6, 3.1, t); r.root.rot = E(0, 0, 176 * tn); st = d * 5 * pi
        for kk, y in (("L", 1), ("R", -1)): r.step(kk, r.root.pos((lerp(.03, -.05, fl) + .10 * math.sin(st + y) * fl, .07 * y, .03))); r.reach(kk, r.root.pos((.36 + .10 * math.sin(st - y), .08 * y, .05)).lerp(r.chest.pos((.16, y * .10, .15)), 1 - fl))
        r.wag(t, 16, 2, 10, 4 + 40 * fl); r.flap(t); r.face(0, 0, wide=.14)
    def cam(t): x = x0 + SPEED * t; return V(x - 1.35, -3.9, 3.05) + shake(t, .9 + 2.5 * (t > hit) * math.exp(-(t - hit) * 6)), V(x + .06, -.1, 1.80), 30, 0
    return 4., up, cam
def c3a():   # a pawful of chilli, thrown up
    x0 = 8; c, b, q, rs = rig(14, camel=False); r = Biped("hero", 1.); th = .92; sv = W0 = V(x0 + SPEED * th, 0, 0); bb = burst(th, tuple(W0 + V(.05, -.36, 1.88)), 46, 4.2, .36, 1.3, 1., 5, dirv=(.75, .1, 1.1), cone=.32, s0=.04, floor=False, drag=2., span=.16); bb.it = [(a, p, v + V(SPEED * 1.35, 0, 0), l, u, w, e) for a, p, v, l, u, w, e in bb.it]; Grit(th, tuple(W0 + V(.05, -.36, 1.88)), 60, 3.4, mat("chilli", tuple(CRIM), .95, bump=.8, scale=60, vary=.4), .011, 5, (SPEED / 3.4 * 1.2 + .3, 0, 1.2), .25)
    def up(t):
        x = x0 + SPEED * t; c.drive(x, t, .7); W = c.body.world(); b.rest(); stand_bear(b, W, 1.02, -.05, .12); b.hips.rot = E(0, 24, 0); b.head.rot = E(0, 16, 0); b.face(.25, 22, look=(0, 16)); b.flap(t); b.jaw.rot = E(0, 14, 0); [b.reach(k, b.root.pos((.62, y * .72, 1.65)), b.root.rot @ V(-.3, y, -.2), E(0, -45, 0)) for k, y in (("L", 1), ("R", -1))]
        r.rest(); r.root.sc = HS; r.root.loc = W @ V(-.22, -.36, 1.03); r.root.rot = E(0, 0, 10); wi = smooth(.1, .6, t); f = smooth(.70, th + .06, t); r.hips.rot = E(0, 18 * wi - 34 * f, 30 * wi - 46 * f); r.head.rot = E(0, -22, -20 * wi + 26 * f)
        for kk, y in (("L", 1), ("R", -1)): r.step(kk, r.root.pos((.03 + .07 * y, .08 * y, .03)))
        r.reach("R", r.root.pos((-.14, -.30, .34)).lerp(r.root.pos((.26, -.06, 1.08)), f), None, E(0, -30, 0)); r.reach("L", r.chest.pos((.12, .20, .12))); r.wag(t, 14, 1.6, 14, 6); r.flap(t, .6 + f); r.face(.12 * (1 - f), 20, .1, look=(0, -14))
    def cam(t): x = x0 + SPEED * t; return V(x - .25, -2.75, 2.42) + shake(t, .5), V(x + .30, -.22, lerp(1.72, 2.02, smooth(.7, 1.3, t))), 31, 0
    return 1.7, up, cam
def c3b():   # the bear's face: it is coming
    x0 = 14; c, b, q, rs = rig(24, camel=False); trail(lambda t: (x0 + SPEED * t - .35, .1, 2.95), 2.3, rate=6, s0=.04, s1=.26, a=.28, seed=8, m=chili(), life=.8, back=(SPEED * .85, 0, .1), spread=.5, pre=.6)
    def up(t):
        x = x0 + SPEED * t; c.drive(x, t, .6); W = c.body.world(); b.rest(); stand_bear(b, W, .8, 0, .1); inh = smooth(.9, 2.2, t); tr = inh * math.sin(t * 60); b.hips.rot = E(0, 14 - 20 * inh, 0); b.neck.rot = E(0, 0, 0); b.head.rot = E(1.2 * tr, 12 - 20 * inh, 3 * math.sin(t * 11) * (1 - inh)); sq = smooth(1.55, 2.0, t)
        b.face(lerp(0, .72, sq), lerp(-14, 10, sq), .55 * sq, wide=.26 * smooth(0, .2, t) * (1 - .8 * sq), look=(6 * math.sin(t * 8) * (1 - sq), 8)); b.jaw.rot = E(0, 5 + 26 * inh + 3 * tr, 0); b.flap(t); [b.reach(k, b.root.pos((.55, y * .6, 1.45 + .15 * inh)), b.root.rot @ V(-.3, y, -.2), E(0, -60, 0)) for k, y in (("L", 1), ("R", -1))]
    def cam(t): x = x0 + SPEED * t; k_ = t / 2.3; return V(x + lerp(-1.75, -1.35, k_), -.42, 3.22) + shake(t, .4 + k_), V(x + .62, 0, 3.06), 32, .02
    return 2.3, up, cam
def jet(b, t0, dur, vx, n=70):
    p = V(*t0[1]); rng = np.random.default_rng(4); it = []
    for i in range(n): tb = t0[0] + dur * (i / n) ** 1.2; d = V(-1, rng.normal(0, .14), rng.normal(-.02, .14)); it.append((tb, p + V(vx * (tb - t0[0]), 0, 0), d * rng.uniform(5, 15), rng.uniform(1.3, 2.4), .10, rng.uniform(.8, 2.0), 1.))
    return Puffs(it, chili(), 2.0)
def c4():   # the sneeze launches the cart
    x0 = -17; EDGE = 24; c, b, q, rs = rig(4, edge=EDGE); r = Biped("hero", 1.); sn = .85; xs = lambda t: x0 + 6 * min(t, sn) + (13.5 * (t - sn) - 1.3 * (t - sn) ** 2 if t > sn else 0); jet(b, (sn, (xs(sn) - .15, 0, 2.75)), .7, 13, 95); [trail(lambda t, y=y: (xs(t) - .3, y, .1), 4, rate=15, s1=1., a=.5, seed=int(10 + y)) for y in (-1.08, 1.08)]; Grit(sn + .05, (xs(sn) + 2.6, 0, 1.2), 24, 4, mat("wood"), .035, 4, (1, 0, .8), .6)
    def up(t):
        x = xs(t); c.drive(x, t, 1.2); g = max(0, t - sn); W = c.body.world(); b.rest(); stand_bear(b, W, .6, 0, .08); a = smooth(.1, sn - .08, t) * (1 - smooth(sn - .06, sn + .04, t)); e = smooth(sn - .06, sn + .04, t) * (1 - smooth(sn + .55, sn + 1.2, t)); b.hips.rot = E(0, 6 - 18 * a + 34 * e, 0); b.head.rot = E(0, -24 * a + 26 * e, 0); b.jaw.rot = E(0, 20 * a + 34 * e + 6, 0); b.face(1 if .4 < t < 1.9 else .1, 0, wide=.15); b.flap(t)
        for k, y in (("L", 1), ("R", -1)): b.reach(k, b.root.pos((.35, y * (.7 + .3 * e), 1.3 + .5 * a + (.5 * math.sin(t * 14 + y) if t > 2 else 0))), None, E(0, -40, 0))
        # the camel peels away towards the camera side
        xc = xs(min(t, sn)) + 4.6 + 7.2 * g - .9 * g * g * .6; yc = 4.4 * smooth(0, 1.3, g); q.gallop(t * 1.75, .85); q.root.loc = V(xc, yc, 0); q.root.rot = E(0, 0, 34 * smooth(0, .45, g) * (1 - .6 * smooth(1.0, 1.8, g))); q.look(.0, .15 * (g > 0)); [setattr(s_.n, "vis", False) for s_ in rs]
        r.rest(); r.root.sc = HS; r.root.loc = W @ V(1.05, -.2, 1.35); r.root.rot = E(0, 0, 0); r.hips.rot = E(0, -14 * (g > 0), 0); [r.step(kk, r.root.pos((.04, .08 * y, .03))) for kk, y in (("L", 1), ("R", -1))]; [r.reach(kk, W @ V(1.44, -.2 + .15 * y, 1.50) if t < 2.2 else r.chest.pos((.05, y * .3, .5 + .05 * math.sin(t * 25 + y)))) for kk, y in (("L", 1), ("R", -1))]; r.wag(t, 14, 2, 14, 0); r.flap(t, 1.3); r.face(0, wide=.22); c.box.n.loc = c.box.n.rest
    def cam(t): x = xs(t); k_ = smooth(.7, 2.0, t); return V(x - lerp(3.9, 6.6, k_), lerp(-4.4, -3.4, k_), lerp(1.7, 2.7, k_)) + shake(t, .8 + 2 * (t > sn) * math.exp(-(t - sn) * 3)), V(x + lerp(.1, 1.6, k_), lerp(-.2, .2, k_), lerp(1.95, 1.75, k_)), 30, 0
    return 4., up, cam
EDGE = 24.; XSTOP = EDGE - .75
def ledge():
    c, b, q, rs = rig(4, camel=False, edge=EDGE); return c, b, Biped("hero", .6)
def d1():   # skid, teeter, silence
    c, b, r = ledge(); xs = lambda t: XSTOP - 6.5 * (1 - clamp(t / .95)) ** 2 if t < .95 else XSTOP; [trail(lambda t, y=y: (xs(t) + .2, y, .08), 1., rate=30, s1=1.3, a=.6, seed=int(9 + y), back=(3, 0, .6), pre=.3, life=1.1) for y in (-1.08, 1.08)]; Grit(.95, (EDGE, 0, .1), 40, 3, mat_ground(), .05, 6, (1, 0, .4), .5, floor=-40)
    def up(t):
        x = xs(t); c.drive(x, t, 1 - smooth(.6, 1., t)); te = max(0, t - .95); c.body.rot = E(0, 9 * math.exp(-te * 1.6) * math.cos(te * 7) * (t > .95) + 5 * smooth(.3, .95, t) * (t <= .95), 0); W = c.body.world(); b.rest(); stand_bear(b, W, .55, 0, .1); b.root.rot = E(0, 0, 0); st = smooth(.7, 1.0, t)
        for k, y in (("L", 1), ("R", -1)): b.step(k, W @ V(.58, y * .34, 1.06), V(1, y * .35, .1)); b.reach(k, b.root.pos((.35, y * 1.0, 1.55 + .35 * math.sin(t * 16 + y * 1.3) * math.exp(-te))), None, E(0, -30, 0))
        b.hips.rot = E(0, 12 * st * math.exp(-te) - 8, 0); b.face(0, -14, wide=.2, look=(0, 20)); b.flap(t, .5, .5); r.rest(); r.root.sc = HS; r.root.loc = W @ V(1.02, -.45, 1.35); r.hips.rot = E(0, 26 * st, 0); [r.step(kk, r.root.pos((.04, .08 * y, .03))) for kk, y in (("L", 1), ("R", -1))]; [r.reach(kk, W @ V(1.46, -.45 + .15 * y, 1.50)) for kk, y in (("L", 1), ("R", -1))]; r.wag(t, 14, 2, 14, 0); r.flap(t, .5, .6); r.face(0, wide=.22, look=(0, 25))
    def cam(t): return V(EDGE + 4.4, -6.6, 2.5) + shake(t, 1.5 * math.exp(-t * 1.5)), V(EDGE - .55, 0, 1.35), 30, 0
    return 2., up, cam
def park(c, b, t):
    c.drive(XSTOP, 0, 0); c.body.rot = E(0, 1.1 * math.sin(t * 1.9), 0); return c.body.world()
def beside(r, W, x=.10, y=.03, yaw=-72, hip=.31):
    r.rest(); r.root.sc = HS; r.root.loc = W @ V(x, y, 1.03); r.root.rot = E(0, 0, yaw); r.hips.loc = V(0, 0, hip); [r.step(kk, r.root.pos((.04, .075 * q, .03))) for kk, q in (("L", 1), ("R", -1))]
def d2():   # the answer
    c, b, r = ledge(); m = Mango(c.box.n, (0, 0, .225), .135, split=True); k = Chick(c.box.n, (0, 0, .19)); lp = bpy.data.lights.new("g", "POINT"); lp.energy = 6; lp.color = (1, .66, .25); lp.shadow_soft_size = .1; c.box.glow.add(link(bpy.data.objects.new("g", lp))); op = 3.05; Grit(op, tuple(V(XSTOP, 0, 0) + V(.18, -.32, 1.27)), 40, .9, mat("gold", (1., .6, .12)), .005, 5, (0, 0, 1.6), .5, g=4, floor=1.02)
    def up(t):
        W = park(c, b, t); b.root.vis = False; beside(r, W); o = smooth(.35, 1.35, t); a = smooth(op, op + .12, t); r.hips.rot = E(0, 24 - 20 * a, 0); r.head.rot = E(0, 14 - 6 * a, 10 * smooth(3.7, 4.1, t) * 1)
        lid(c.box, 112 * o); r.step("L", r.root.pos((.04, .075, .03))); r.step("R", r.root.pos((.04, -.075, .03))); [r.reach(kk, c.box.lid.pos((.40 + .04 * y, .19, .02)).lerp(r.chest.pos((.17, y * .10, .12)), smooth(.75, 1.2, t)), None, E(0, -55 + 50 * o, 0)) for kk, y in (("L", 1), ("R", -1))]
        w = sum(math.exp(-(t - q) * 7) * math.sin((t - q) * 38) for q in (1.75, 2.2, 2.6) if t > q); cr = .012 * smooth(1.75, 1.8, t) + .02 * smooth(2.2, 2.25, t) + .03 * smooth(2.6, 2.65, t); m.n.rot = E(9 * w, 5 * w, 20); m.n.loc = V(0, 0, lerp(.140, .225, smooth(.85, 1.5, t))); pop = smooth(op, op + .28, t); H = m.halves[0]; H.loc = V(-.05 * pop, .09 * pop, cr * .5 + .20 * math.sin(pop * pi * .62)); H.rot = E(-10 * pop, -96 * pop, 0) ; m.halves[1].loc = V(0, 0, 0)
        ri = smooth(op + .1, op + .6, t); k.n.vis = t > op - .1; k.n.loc = V(0, 0, lerp(.13, .222, ri)); k.n.rot = E(0, 0, -50 + 30 * math.sin((t - op) * 2.6) * smooth(3.7, 4, t)); k.head.rot = E(14 * math.sin(t * 5) * ri, -14 * ri, 0); k.look(max(0, math.sin((t - 3.95) * 11)) ** 10 * (t > 3.6)); k.crest.rot = E(0, lerp(-80, 0, smooth(op + .5, op + .85, t)), 0); ch = max(0, math.sin((t - 4.2) * 14)) * (4.2 < t < 4.65); k.b1.rot = E(0, -16 * ch, 0); k.b2.rot = E(0, 26 * ch, 0)
        r.wag(t, 8, .8, 14, 6); r.flap(t, .15, .8); r.face(.05 + .95 * max(0, math.sin((t - 3.6) * 12)) ** 8 * (3.6 < t < 3.9), 0, wide=.10 + .16 * a, look=(0, 20)); [setattr(e, "rot", E(0, -14 * a, 0)) for e in r.ears]
    def cam(t): k_ = smooth(0, 4.4, t); return V(XSTOP + lerp(.78, .56, k_), -.32 - lerp(1.16, .84, k_), lerp(2.02, 1.86, k_)), V(XSTOP + lerp(.08, .13, k_), -.16, lerp(1.45, 1.47, k_)), 32, .008
    return 5., up, cam
def pair(c, b, r, W, t, up_=0.):
    b.rest(); b.root.rot = E(0, 0, -112); b.root.loc = W @ V(.62, .62, 1.0); b.hips.loc = V(0, 0, .56); [b.step(k, b.root.pos((.45, y * .42, .06)), b.root.rot @ V(1, y * .8, 1)) for k, y in (("L", 1), ("R", -1))]; b.hips.rot = E(0, 26 - 24 * up_, 0); b.neck.rot = E(0, 4 - 14 * up_, 0); b.head.rot = E(0, 2 - 32 * up_, 0); [b.reach(k, b.root.pos((.60, y * .34, .55)), None, E(0, -50, 0)) for k, y in (("L", 1), ("R", -1))]; b.flap(t, .12, 1.); r.flap(t, .12, .9); r.wag(t, 9, .8, 14, 6)
def d3():   # two enemies, one chick
    c, b, r = ledge(); m = Mango(c.box.n, (0, 0, .225), .135, split=True); m.halves[0].vis = False; k = Chick(c.box.n, (0, 0, .222))
    def up(t):
        W = park(c, b, t); lid(c.box, 112); pair(c, b, r, W, t); beside(r, W, -.10, .02, -58); r.hips.rot = E(0, 20, 0); r.head.rot = E(9 * smooth(.8, 1.3, t), 12, 8); r.step("L", r.root.pos((.04, .075, .03))); r.step("R", r.root.pos((.04, -.075, .03))); [r.reach(kk, r.chest.pos((.17, y * .06, .16)), None, E(0, 20, 0)) for kk, y in (("L", 1), ("R", -1))]
        gl = smooth(1.9, 2.15, t); b.head.rot = b.head.rot @ E(-10 * smooth(.5, 1.0, t), 0, 0); b.face(.08 + .92 * max(0, math.sin((t - .7) * 10)) ** 8 * (.7 < t < 1), -18, .1, wide=.22, look=(-26 * gl, 20 * (1 - gl))); b.jaw.rot = E(0, 9 * smooth(.6, 1, t), 0); r.face(.04 + .96 * max(0, math.sin((t - 1.3) * 12)) ** 8 * (1.3 < t < 1.6), -6, wide=.2, look=(-20 * gl, 34 * (1 - gl)))
        ch = max(0, math.sin((t - .9) * 14)) * (.9 < t < 1.75); k.n.rot = E(0, 0, -62 + 10 * math.sin(t * 2)); k.head.rot = E(0, -20 - 10 * ch, 0); k.b1.rot = E(0, -18 * ch, 0); k.b2.rot = E(0, 28 * ch, 0); k.look(); k.n.loc = V(0, 0, .222 + .012 * ch)
    def cam(t): k_ = t / 3; return V(XSTOP + lerp(.42, .38, k_), -lerp(2.45, 2.25, k_), 2.32), V(XSTOP + .20, 0, 1.78), 28, 0
    return 3., up, cam
def feather():
    vs, fs = [], []; n = 60; L_ = 2.2
    for i in range(n):
        t = i / (n - 1); w = .34 * math.sin(pi * min(1, t * .96 + .05)) ** .7 * (1 - .15 * t); 
        for y in (-1, -.5, 0, .5, 1): vs.append((t * L_ - L_ / 2 + .20 * abs(y), y * w * (1 + .04 * math.sin(i * 2.1) * abs(y)), .28 * (t - .5) ** 2 * 1.6 - .10 * y * y * w * 2 + .012 * (i % 2) * abs(y)))
    for i in range(n - 1): fs += [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for j in range(4)]
    return mesh_np("f", vs, fs), tube([(t * L_ - L_ / 2 - .22 * (t == 0), 0, .28 * (t - .5) ** 2 * 1.6 + .006) for t in np.linspace(0, 1, 24)], [.020 * (1 - .8 * t) for t in np.linspace(0, 1, 24)], 8)
def d4():   # something enormous flies over
    c, b, r = ledge(); m = Mango(c.box.n, (0, 0, .225), .135, split=True); m.halves[0].vis = False; k = Chick(c.box.n, (0, 0, .222)); f = Node(); a_, s_ = feather(); gm = mat("goldf", (1., .56, .10), .28, .85, bump=.5, scale=9, stretch=(9, 1, 1), wave=True); f.add(obj("fe", a_, gm), obj("sh", s_, mat("gold", (1., .6, .12))))
    # the shadow caster: a bird shape high on the line to the sun
    bird = Node(); pts = [(4.5, 0), (3.2, 1.0), (2.2, 3.5), (1.6, 8.5), (.2, 13), (-1.6, 12), (-.9, 8), (-1.6, 4), (-2.2, 1.3), (-7.5, 2.6), (-8.5, 0)]; pts += [(x, -y) for x, y in pts[-2:0:-1]]; bird.add(obj("bird", mesh_np("b", [(x * .8, y * .8, 0) for x, y in pts], [tuple(range(len(pts)))], False), mat("dark", (.02, .012, .01), .5)))
    def up(t):
        W = park(c, b, t); lid(c.box, 112); lu = smooth(1.15, 1.75, t); pair(c, b, r, W, t, lu); beside(r, W, -.10, .02, -58, .29 + .04 * lu); r.hips.rot = E(0, 18 - 26 * lu, 0); r.head.rot = E(0, 10 - 48 * lu, -20 * lu); r.step("L", r.root.pos((.04, .075, .03))); r.step("R", r.root.pos((.04, -.075, .03))); [r.reach(kk, r.chest.pos((.17, y * .06, .16)), None, E(0, 20, 0)) for kk, y in (("L", 1), ("R", -1))]
        b.face(.08, -16, wide=.1 + .18 * lu, look=(0, 14 - 40 * lu)); r.face(.04, -6, wide=.1 + .16 * lu, look=(0, 26 - 46 * lu)); b.jaw.rot = E(0, 22 * lu, 0); k.n.rot = E(0, 0, -62); k.head.rot = E(0, -20 - 34 * lu, 0); k.look()
        u = (t - .55) / 2.0; bird.loc = V(XSTOP - .2, -.3, 1.5) + SUNPOS * 34 + V(lerp(-26, 26, u), lerp(9, -9, u), 0); bird.rot = E(0, 0, -19); bird.vis = -.1 < u < 1.3
        g = clamp((t - 2.0) / 2.0, 0, 1.2); f.sc = .44; f.loc = V(EDGE + .98 + .26 * math.sin(g * 6.2), -1.35 + .2 * math.cos(g * 5), lerp(4.6, 1.55, g)); f.rot = E(48 + 26 * math.sin(g * 6.2 + 1), 20 * math.cos(g * 6.2), 60 + 40 * g); f.vis = t > 1.9
    def cam(t): k_ = smooth(0, 4, t); return V(EDGE + 1.35, -lerp(4.3, 4.7, k_), 2.75), V(EDGE - .42, 0, lerp(1.95, 2.12, k_)), 30, 0
    return 4., up, cam
ORDER = "a1 a2 a3 a4 a5 b1 b2 b3 b4 c1 c2 c3a c3b c4 d1 d2 d3 d4".split()
