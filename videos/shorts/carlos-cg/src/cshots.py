"""python cshots.py <shot> [--frames 1,20] [--w 720] [--spp 10] [--out dir]"""
from lyon97 import *
from lyontable import SHOTS as T
H_ = lambda a, b: (lambda f: smooth((f - a) / max(1, b - a)))
LN = lambda a, b, f, N: a + (b - a) * (f - 1) / max(1, N - 1)
SPOT = (KX, KY, 0)
def fly(N, u0, u1, s=1., spin=.9):
    """ball between two points of its way; u may run past 1 (into the net)"""
    q = [flight(LN(u0, u1, f, N)) for f in range(1, N + 1)]; o = ball(); o.scale = (s,) * 3; ballkeys(o, q, spin); return o, q
def keeper(N, post=None, x=-.3): g = man97('gk'); go(g, N, x, GY - .7, None, lambda f: 0, post=post or ready(g)); return g
def ready(g):
    def h(f, p):
        legs(p, .16); lean(p, .22)
        for sd, s in (('L', 1), ('R', -1)): W, P = g.fk(*p); p = g.reach(*p, sd, P[f'upperarm01.{sd}'] + V((s * .16, -.24, -.30)), elbow=V((s, .4, -.3)), hand=(V((0, -.6, -.5)).normalized(), V((-s, 0, 0))))
        return p
    return h
def hips(a):
    def g(f, p):
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P['root'] + V((s * .20, -.04, .10)), elbow=V((s, .55, 0)), hand=(V((-s, -.35, -.3)).normalized(), V((0, -.4, 1))))
        return p
    return g
def chase(q, N, off, look, lens, dof=3.5, step=3):
    K_ = [(f, tuple(q[f - 1] + V(off)), tuple(q[f - 1] + V(look)), lens) for f in sorted({*range(1, N, step), N})]; return cam(K_, dof=dof, shake=.008)
def tape(x0, y0, x1, y1, w=.10, c=(1, .72, .05), e=3.5): m = em('tape', c, e); a, b = V((x0, y0, 0)), V((x1, y1, 0)); n = V((-(b - a).y, (b - a).x, 0)).normalized() * w / 2; return mesh('tape', [(*(a - n)[:2], GZ + .03), (*(b - n)[:2], GZ + .03), (*(b + n)[:2], GZ + .03), (*(a + n)[:2], GZ + .03)], [(0, 1, 2, 3)], m)
def grow(pts, f0, f1, N, col, name, r=.07, e=3.):
    """a glowing line that is drawn from frame f0 to f1"""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 2; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, v in zip(s.points, pts): p.co = (*v, 1)
    c.materials.append(em(name, col, e)); o = link(bpy.data.objects.new(name, c)); o.visible_shadow = False
    for f, k in ((f0, 0.), (f1, 1.)): c.bevel_factor_end = k; c.keyframe_insert('bevel_factor_end', frame=f)
    return o
def c01(N):   # TEASE: the ball is going wide
    gerland(N, 90, 80, near=(4, 8, 6)); keeper(N); wall(N); o, q = fly(N, .16, .60, 1.25); chase(q, N, (.75, -3.4, .35), (-1.5, 9, .15), 34)
def duck(a, k):
    def g(f, p):
        u = k(f); legs(p, u); legs(p, .75 * u); lean(p, .95 * u, arms=.1); p = nod(p, .55 * u)
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P['head'] + V((s * .125, -.03, .10)), elbow=V((s * 1.2, -.5, -.5)), hand=(V((-s * .25, .75, .6)).normalized(), V((-s, 0, 0))), w=u)
        return p
    return g
def c02(N):   # even the ball boy ducks
    gerland(N, -90, 85, near=(10, GY + 1, 4)); keeper(N); wall(N); b = man97('bb'); go(b, N, 9.6, GY + 1.4, None, lambda f: -.28, post=duck(b, H_(14, 24))); o, q = fly(N, .34, .84, 2.6); cam([(1, (11.0, GY + 5.4, 1.75), (8.5, 14, 1.35), 36), (N, (10.7, GY + 4.9, 1.6), (8.5, 14, 1.25), 38)], dof=4.)
def c03(N):   # the spinning ball, very close, hanging in the air
    gerland(N, 75, 90, near=(5, 10, 2), grass=0); o, q = fly(N, .655, .70, 1., spin=.42); K_ = [(f, tuple(q[f - 1] + V((.95 - .5 * f / N, -1.0, .02))), tuple(q[f - 1] + V((-.02, 0, .03))), 52) for f in sorted({*range(1, N, 4), N})]; cam(K_, dof=2.2, shake=.004)
def scene(N, **k): wall(N); keeper(N); [(place(a, x, y, yaw=math.atan2(x0 - x, -(y0 - y))), act(a, N, '113_21', 1 + i * 1.4, speed=.5)) for i, (w, x, y, x0, y0) in enumerate((('b1', 6.5, 4, 0, GY), ('b2', -5.5, 6, 0, GY), ('f5', 5.4, 5.5, 0, -11), ('b3', -8, -9, 0, 0), ('ref', 5.2, -8, 0, 0))) for a in [man97(w)]]
def c04(N):   # the ground from the air
    gerland(N, 90, 170, near=(0, 0, 4), grass=0, flags=14); scene(N); a = man97('rc'); place(a, KX - 1, KY - 5, yaw=PI); act(a, N, '113_21', 1, speed=.5); cam([(1, (13, -46, 22), (0, 4, 3.0), 28), (N, (3, -39, 14), (0, 8, 4.5), 30)], dof=16)
def c05(N):   # Brazil and France
    gerland(N, 90, 70, near=(0, 0, 3), grass=0); D7.waving('eng', 2.3, N, (-1.62, 4.2, GZ + 3.75), 0, .11, .30); D7.waving('ind', 2.3, N, (-.62, 5.4, GZ + 1.75), 0, .11, .27); [setattr(lathe('pole', [(0, 0), (.035, 0), (.03, z), (0, z)], mat('pole', (.7, .7, .72), .3, .9), 16), 'location', (x, y, GZ)) for x, y, z in ((-1.65, 4.2, 4.7), (-.65, 5.4, 2.7))]
    cam([(1, (.4, -1.6, 1.3), (-.15, 5, 3.05), 44), (N, (-.35, -.9, 1.5), (-.05, 5, 3.10), 44)], dof=1.8)
def c06(N):   # thirty-five metres
    gerland(N, 90, 80, near=(KX, KY, 2.6), grass=15000); o = ball(); ballkeys(o, [flight(0)] * N, 0); wall(N); keeper(N); t = tape(KX, KY + .25, 0, GY - .1, .13); t.scale.y = 1; H = H_(30, 62)
    for f in range(1, N + 1): k = max(.001, H(f)); t.location = V((KX, KY + .25, 0)) * (1 - k); t.scale = (k, k, 1); t.keyframe_insert('location', frame=f); t.keyframe_insert('scale', frame=f)
    cam([(1, (KX + .30, KY - 1.5, GZ + .24), (KX + .12, KY + 2, GZ + .36), 36), (34, (KX + .36, KY - 2.3, GZ + .75), (KX + .15, KY + 6, .62), 38), (N, (KX + .5, KY - 3.4, 2.3), (-.1, 6, .75), 42)], dof=5.6)
def c07(N):   # from behind the goalkeeper
    gerland(N, -90, 85, near=(0, GY - 2, 4)); g = keeper(N); wall(N); a = man97('rc'); place(a, KX - .8, KY - 3, yaw=PI); act(a, N, '113_21', 1, speed=.5); ballkeys(ball(), [flight(0)] * N, 0); cam([(1, (.55, GY + 3.6, 1.85), (-1.25, 12, 1.25), 36), (N, (.40, GY + 3.1, 1.8), (-1.25, 12, 1.25), 38)], dof=5.)
def c08(N):   # Roberto Carlos steps up
    gerland(N, 90, 80, near=(KX, KY - 4, 4)); a = man97('rc'); go(a, N, KX - .25, KY - 4.2, lambda f: max(0, f - 2) / 24 * .55, lambda f: PI, w=lambda f: .85, post=hips(a)); ballkeys(ball(), [flight(0)] * N, 0); wall(N); keeper(N); cam([(1, (KX + 1.0, KY - 7.6, .95), (KX - .05, KY - 3.5, 1.15), 40), (N, (KX + .55, KY - 7.0, 1.15), (KX - .05, KY - 3.3, 1.30), 42)], dof=2.8)
def c09(N):   # four men in the wall
    gerland(N, 84, 80, near=(0, KY + 9, 3)); wall(N); cam([(1, (1.5, KY + 4.2, 1.25), (-.02, KY + 9.1, 1.08), 42), (N, (.7, KY + 4.5, 1.25), (-.04, KY + 9.1, 1.12), 44)], dof=3.)
def c10(N):   # Barthez behind them
    gerland(N, -84, 80, near=(0, GY - 2, 3)); g = keeper(N, x=-.1); wall(N); cam([(1, (.9, GY + 2.35, 1.35), (-.08, GY - 1, 1.12), 42), (N, (.35, GY + 2.3, 1.45), (-.08, GY - 1, 1.20), 44)], dof=2.8)
def c11(N):   # the long run-up
    gerland(N, 120, 85, near=(KX, KY - 6, 5)); a = man97('rc'); P = dash(a, N, KX - .5, KY - 9.3, 1.0, lambda f: PI); Y = [p['root'].y for p in P]; ballkeys(ball(), [flight(0)] * N, 0)
    cam([(f, (KX + 2.9 - .5 * f / N, Y[f - 1] - 1.9 + .6 * f / N, .85), (KX - .45, Y[f - 1] + .25, 1.05), 38) for f in sorted({*range(1, N, 6), N})], dof=3.)
def c12(N):   # left foot, full power
    gerland(N, 62, 85, near=(KX, KY, 2.4), grass=16000); a = man97('rc'); hit = 11; kickL(a, N, hit, SPOT, slow=.55); ballat(N, hit, slow=.55); cam([(1, (KX - 2.3, KY - 1.9, .75), (KX - .12, KY - .50, .84), 34), (N, (KX - 2.1, KY - 2.1, .65), (KX - .02, KY - .25, .86), 34)], dof=3.2)
def c13(N):   # right of the wall, going wide
    gerland(N, 86, 85, near=(KX, KY, 5)); a = man97('rc'); hit = 5; kickL(a, N, hit, SPOT, slow=.42); wall(N, hop_=14); keeper(N); q = [flight(max(0, (f - hit) / (N - hit)) ** .9 * .70) for f in range(1, N + 1)]; o = ball(); ballkeys(o, q); trail(q, None, tail=3.2, r=.022, e=2.); s = H_(10, 50)
    for f in range(1, N + 1): o.scale = (1 + 1.1 * s(f),) * 3; o.keyframe_insert('scale', frame=f)
    K_ = []
    for f in sorted({*range(1, N, 4), N}): u = H_(4, N)(f); b = q[f - 1]; K_.append((f, tuple(V((KX + 1.3, KY - 4.6, 1.35)).lerp(V((3.0, 1.5, 1.9)), u)), tuple(V((KX + .1, KY + 2, 1.05)).lerp(V((b.x - .45, b.y + 3, 1.5)), min(1, u * 2))), 36 + 2 * u))
    cam(K_, dof=6)
def c14(N):   # and it bends
    gerland(N, 92, 85, near=(4, 17, 6)); g = keeper(N, post=lambda f, p: turnhead(legs(p, .05) or p, .55 * H_(4, 20)(f))); b = man97('bb'); go(b, N, 9.6, GY + 1.4, None, lambda f: 0, post=duck(b, lambda f: 1 - .5 * H_(12, 30)(f))); o, q = fly(N, .66, .985, 1.7); trail(q, None, tail=2.6, r=.022, e=2.); K_ = []
    for f in sorted({*range(1, N, 3), N}): u = (f - 1) / (N - 1); b_ = q[f - 1]; K_.append((f, (7.2 - 1.2 * u, 8.6 + 6.2 * u, 1.45), tuple(V((b_.x - .9 * (1 - u), b_.y + 3 * (1 - u), 1.15))), 36))
    cam(K_, dof=5.)
def ripple(ob, hit, f0, N):
    for o in ob[:1]:
        o.shape_key_add(name='b'); s = o.shape_key_add(name='hit')
        for i, v in enumerate(o.data.vertices): d = (v.co - hit).length; s.data[i].co = v.co + V((-.10, .45, .03)) * math.exp(-(d / .60) ** 2)
        for f, x in ((f0, 0), (f0 + 5, 1), (f0 + 12, .45), (f0 + 20, .75), (N, .55)): s.value = x; s.keyframe_insert('value', frame=f)
def c15(N):   # off the post, in
    ob = gerland(N, 75, 90, near=(2.5, GY - 2, 4), net=False); hit = 11; sl = .42; q = []
    for f in range(1, N + 1): t = (f - hit) / 24 * sl; q.append(flight(1 + t / 1.25) if t <= 0 else after(t))
    o = ball(); ballkeys(o, q); i = next(i for i, p in enumerate(q) if p.y > GY + 1.35); ripple(ob, q[i] + V((0, .2, 0)), i, N); net_solid(ob); keeper(N, post=lambda f, p: turnhead(legs(p, .05) or p, .9)); wall(N); K_ = [(1, (.7, GY - 5.4, 1.0), (3.5, GY - .6, 1.0), 34), (hit, (.7, GY - 5.1, 1.0), (3.1, GY, 1.0), 36), (N, (.6, GY - 4.6, .95), (.95, GY + .7, .80), 36)]; cam(K_, dof=4.)
def c16(N):   # Barthez never moved
    gerland(N, 90, 80, near=(0, GY - 3, 4)); g = man97('gk'); go(g, N, -.3, GY - .7, None, lambda f: 0, post=lambda f, p: nod(turnhead(p, .95 * H_(6, 26)(f) - .5 * H_(44, 58)(f)), .30 * H_(40, 56)(f))); ballkeys(ball(), [V((.95, GY + 1.25, GZ + BR))] * N, 0); cam([(1, (1.7, GY - 6.0, 1.45), (.15, GY, 1.30), 40), (N, (1.2, GY - 5.0, 1.45), (.10, GY, 1.32), 42)], dof=3.5)
def c17(N):   # how?
    gerland(N, -60, 80, near=(1, GY - 2, 3)); ballkeys(ball(), [V((.95, GY + 1.25 - .004 * f, GZ + BR)) for f in range(N)], 0.02); cam([(1, (.35, GY - 1.1, .62), (.95, GY + 1.25, .38), 40), (N, (.5, GY - .5, .55), (.95, GY + 1.25, .36), 44)], dof=2.5)
    c = bpy.context.scene.camera; c.location
def c18(N):   # ANSWER 1: air and spin
    gerland(N, 90, 90, near=(0, 0, 2), grass=0); C_ = V((0, 0, 2.35)); s = 3.4; rb = BR * s; o = ball(); o.scale = (s,) * 3; ballkeys(o, [C_] * N, .16); r = random.Random(4); A1, B1 = em('air', (.45, .78, 1.), 1.5), em('air2', (1., .55, .12), 2.6)
    for lane in [sd * (.16 + .105 * i) for i in range(9) for sd in (-1, 1)]:
        side = lane < 0; L0 = 3.4; sp = .060 if side else .032; n_ = 6; ph = r.random(); ln = .36 if side else .22
        for j in range(n_):
            st = lathe('st', [(0, 0), (.0075, .02), (.0075, ln - .02), (0, ln)], B1 if side else A1, 6); st.visible_shadow = False; prev = None
            X_ = lambda y: lane + (1 if lane > 0 else -1) * (rb * 1.18 - abs(lane) * .25) * math.exp(-(y / .46) ** 2) * math.exp(-(abs(lane) / .62) ** 2) + .55 * smooth((-y - .15) / 1.4) * math.exp(-(abs(lane) / .7) ** 2)
            for f in range(1, N + 1):
                y = 1.9 - ((ph + j / n_) * L0 + f * sp) % L0; d = math.atan2(X_(y - ln / 2) - X_(y + ln / 2), ln); st.location = C_ + V((X_(y), y, 0)); st.rotation_euler = (PI / 2, 0, d); k_ = smooth((y + 1.5) / .25) * smooth((1.9 - y) / .25); st.scale = (1, 1, max(.01, k_)); [st.keyframe_insert(c, frame=f) for c in ('location', 'rotation_euler', 'scale')]
            linear(st)
    G_ = em('push', (1, .85, .10), 4.); k = 30; e = link(bpy.data.objects.new('ar', None)); e.location = C_ + V((-rb - .10, 0, 0)); sh = lathe('a', [(0, 0), (.028, 0), (.028, .40), (.075, .40), (0, .56)], G_, 20); sh.rotation_euler = (0, -PI / 2, 0); sh.parent = e; [(setattr(e, 'scale', (v,) * 3), e.keyframe_insert('scale', frame=f)) for f, v in ((1, .001), (k, .001), (k + 8, 1.15), (k + 12, 1.), (N, 1.1))]
    cam([(1, (.35, -2.9, 4.5), (-.10, .0, 2.33), 36), (N, (-.35, -2.7, 4.6), (-.22, .0, 2.33), 36)], dof=7, shake=.005)
def path_(n=90, u1=1.): return [flight(u1 * i / (n - 1)) for i in range(n)]
def c19(N):   # ANSWER 2: the distance
    gerland(N, 90, 150, near=(0, 0, 4), grass=0, flags=10); wall(N); keeper(N); tape(KX, KY + .3, 0, GY - .1, .22); o = ball(); ballkeys(o, [flight(0)] * N, 0); o.scale = (2.2,) * 3; a = man97('rc'); place(a, KX - .9, KY - 2.4, yaw=PI); act(a, N, '113_21', 1, speed=.5)
    cam([(1, (-15, -26, 9), (0, 5, 1.5), 32), (N, (-10, -28, 12), (0, 6, 1.5), 33)], dof=11)
def c20(N):   # slower and slower, but still spinning
    gerland(N, 90, 85, near=(5, 6, 6)); wall(N); keeper(N); n = N; q = []; u = .18
    for f in range(n): q.append(flight(u)); u += .0092 * math.exp(-f / 52) + .0012
    o = ball(); o.scale = (1.15,) * 3; ballkeys(o, q, .55); K_ = [(f, tuple(q[f - 1] + V((1.15 - .5 * f / N, -1.9, .42))), tuple(q[f - 1] + V((-.16, .5, .02))), 42) for f in sorted({*range(1, N, 4), N})]; cam(K_, dof=3.2, shake=.006)
def high(N): cam([(1, (6.0, -25, 21), (2.0, 7.5, 0.), 38), (N, (4.5, -24, 23), (2.0, 7.5, 0.), 38)], dof=16, shake=.01)
def c21(N):   # the bend tightens at the end
    gerland(N, 90, 120, near=(0, 0, 4), grass=0, flags=10); wall(N); keeper(N); grow(path_(), 2, 42, N, (1, .74, .05), 'bend', .085); grow([flight(i / 40, straight=True) for i in range(41)], 2, 36, N, (.9, .12, .08), 'str', .045, 2.); q = [flight(min(1, max(0, (f - 2) / 40))) for f in range(1, N + 1)]; o = ball(); o.scale = (2.6,) * 3; ballkeys(o, q); high(N)
def c22(N):   # from close by it never turns in time
    gerland(N, 90, 120, near=(0, 0, 4), grass=0, flags=10); keeper(N); y0 = GY - 17.; d = V((.2 - KX, y0 - KY, 0)); pts = [flight(.53 * i / 60) + d for i in range(61)]; grow([p + V((0, 0, .02)) for p in path_()], -5, 0, N, (.35, .27, .05), 'ghost', .04, .8); grow(pts, 8, 42, N, (.95, .22, .06), 'short', .085)
    q = [flight(.53 * min(1, max(0, (f - 8) / 34))) + d for f in range(1, N + 1)]; o = ball(); o.scale = (2.6,) * 3; ballkeys(o, q); a = man97('rc'); place(a, .2 - .7, y0 - 1.4, yaw=PI); act(a, N, '113_21', 1, speed=.5); cam([(1, (7.0, -14, 15), (2.6, 14., 0.), 38), (N, (5.5, -12, 16), (2.8, 15., 0.), 40)], dof=14, shake=.01)
def c23(N):   # he still does not know
    gerland(N, 90, 80, near=(0, -2, 4)); a = man97('rc'); k = lambda f: H_(36, 50)(f) * (1 - .35 * H_(76, 92)(f))
    def g(f, p):
        u = k(f)
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P[f'upperarm01.{sd}'] + V((s * .30, -.20, -.10)), elbow=V((s * .5, .5, -1)), hand=(V((s * .8, -.5, .25)).normalized(), V((0, 0, 1))), w=u)
        return turnhead(nod(p, -.10 * u), .30 * math.sin(f * .09) * H_(30, 60)(f))
    go(a, N, 0, -3, lambda f: min(f, 34) / 24 * .8, lambda f: PI, w=lambda f: 1 - H_(28, 40)(f), post=g); cam([(1, (.9, -6.9, 1.15), (.05, -2.4, 1.18), 40), (N, (.25, -5.6, 1.30), (.02, -1.8, 1.30), 42)], dof=2.6)
def cv(N):
    gerland(N, 90, 80, near=(KX, KY - 2, 4)); a = man97('rc'); kickL(a, N, 26, SPOT); ballkeys(ball(), [flight(0)] * N, 0); wall(N); keeper(N); grow([p + V((0, 0, .05)) for p in path_()], -5, 0, N, (1, .70, .05), 'bend', .07, 4.); o = ball(); o.scale = (3.2,) * 3; o.location = flight(.80) + V((0, 0, .1)); cam([(1, (KX + 1.3, KY - 5.4, 4.3), (KX + 1.25, KY + 4, 1.05), 34), (N, (KX + 1.3, KY - 5.4, 4.3), (KX + 1.25, KY + 4, 1.05), 34)], dof=9)
if 'c18' in sys.argv: sys.argv.append('--noblur')      # dashes jump back to the start: no smear
if __name__ == '__main__': main(T, globals())
