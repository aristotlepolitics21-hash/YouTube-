"""python yuvshots.py <shot> [--frames 1,20] [--w 720] [--spp 16] [--out dir]"""
import durban07
from durban07 import *
import durban07
from yuvtable import SHOTS as T
H_ = lambda a, b: (lambda f: smooth((f - a) / max(1, b - a)))
def pt(a, side, to, w, hand=(0, -1, .1), el=None, n=(0, 0, 1)):
    """arm to an offset from the shoulder (actor frame)"""
    def g(f, p): W, P = a.fk(*p); s = 1 if side == 'L' else -1; return a.reach(*p, side, P[f'upperarm01.{side}'] + V(to), elbow=V(el or (s * .8, .3, -.6)), hand=(V(hand).normalized(), V(n)), w=w(f))
    return g
def hips(a, w=lambda f: 1):
    def g(f, p):
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P['root'] + V((s * .20, -.04, .10)), elbow=V((s, .55, 0)), hand=(V((-s, -.35, -.3)).normalized(), V((0, -.4, 1))), w=w(f))
        return p
    return g
def still(who, x, y, yaw, N, post=None, **k):
    a = man07(who, **k); return a, go(a, N, x, y, None, yaw if callable(yaw) else (lambda f: yaw), post=post)
def withbat(who='yuv', hel=True, up=False): a = man07(who, True, hel); hold_bat(a, 'R', up); return a
def field(N, spots, face_to=(0, -8)):
    for i, (w, x, y) in enumerate(spots): a = man07(w, cap_=i % 2 == 0); place(a, x, y, yaw=math.atan2(face_to[0] - x, -(face_to[1] - y))); act(a, N, '113_21', 1 + i * 1.3, speed=.5)
def d01(N):   # TEASE: the last six, from behind the bowler's arm, low
    kings(N, -64, 75, near=(0, -6, 4)); hit = 17; Wicket(); a, P, q, c = six(N, hit, (9, 17, 15), 1., slow=.75); cam([(1, (-1.5, -3.5, .75), (.35, -7.0, 1.35), 40), (hit, (-1.35, -3.7, .70), (.30, -7.0, 1.45), 40), (N, (-1.2, -4.0, .62), (.45, -6.9, 1.75), 38)])
def d02(N):   # not at Broad: Yuvraj looks past the bowler
    kings(N, 90, 75, near=(0, -6, 4)); a = withbat(); go(a, N, .25, -6.2, None, lambda f: PI + .05, post=lambda f, p: turnhead(p, 1.15 * H_(40, 58)(f))); b = man07('bro'); go(b, N, -.55, 1.6, lambda f: f / 24 * .9, lambda f: PI + .03)
    cam([(1, (.95, -9.1, 1.75), (.0, -4.0, 1.50), 42), (N, (.70, -8.6, 1.80), (.05, -4.0, 1.62), 44)], dof=2.8)
def d03(N):   # what did Flintoff say?
    kings(N, 90, 75, near=(0, 0, 3), wk=False); f_, Pf = still('fre', 0, -.62, PI, N, post=lambda f, p: lean(p, .10 + .05 * H_(8, 24)(f))); y = withbat(); go(y, N, .10, .42, None, lambda f: .06, post=lambda f, p: lean(p, .06)); h = Pf[0]['head']
    cam([(1, (-.95, -2.1, 1.82), (.10, .1, h.z - .02), 50), (N, (-.72, -1.85, 1.86), (.10, .2, h.z + .02), 54)])
def d04(N):   # the ground from the air
    kings(N, 90, 200, near=(0, -8, 4), grass=0, wk=2, flags=14); a = man07('ia', True, True); batter(a, N, ((1, 'stance'), (N, 'stance'))); b = man07('ea'); dash(b, N, .5, 14, .9, lambda f: 0); field(N, (('ea', -9, -2), ('mas', 11, 3), ('fre', -7, 12), ('ea', 16, -10), ('ea', -17, 6), ('fre', .6, -13)))
    cam([(1, (13, -44, 21), (0, 2, 3.0), 26), (N, (2, -37, 13), (0, 6, 5.0), 27)], dof=16)
def d05(N):   # India and England
    kings(N, 90, 70, near=(0, 0, 3), grass=0, wk=False); waving('ind', 2.3, N, (-1.62, 4.2, GZ + 3.75), 0, .11, .30); waving('eng', 2.3, N, (-.62, 5.4, GZ + 1.75), 0, .11, .27); [setattr(lathe('pole', [(0, 0), (.035, 0), (.03, z), (0, z)], mat('pole', (.7, .7, .72), .3, .9), 16), 'location', (x, y, GZ)) for x, y, z in ((-1.65, 4.2, 4.7), (-.65, 5.4, 2.7))]
    cam([(1, (.4, -1.6, 1.3), (-.15, 5, 3.05), 44), (N, (-.35, -.9, 1.5), (-.05, 5, 3.10), 44)], dof=1.8)
def d06(N):   # the clash; the umpire steps in
    kings(N, 90, 75, near=(0, 0, 4), wk=False); k = 34; f_ = man07('fre'); go(f_, N, -1.75, -.4, lambda f: min(f, k) / 24 * .78, lambda f: PI / 2 + .35, w=lambda f: 1 - H_(k - 6, k + 4)(f), post=lambda f, p: pt(f_, 'R', (.05, -.50, .02 + .04 * math.sin(f * .7)), H_(k - 4, k + 4))(f, lean(p, .12 * H_(k - 8, k)(f)))); f_.curl(.9, 'R')
    y = withbat(); go(y, N, 1.65, .35, lambda f: min(f, k) / 24 * .74, lambda f: -PI / 2 + .2, w=lambda f: 1 - H_(k - 6, k + 4)(f), post=lambda f, p: lean(p, .10 * H_(k - 8, k)(f))); u = man07('ump', cap_=False); go(u, N, .1, 3.4, lambda f: max(0, min(f, 52) - 14) / 24 * 1.1, lambda f: 0, w=lambda f: H_(14, 20)(f) * (1 - H_(46, 54)(f)), post=lambda f, p: pt(u, 'L', (.30, -.22, -.05), H_(34, 50))(f, pt(u, 'R', (-.30, -.22, -.05), H_(34, 50))(f, p)))
    cam([(1, (-.9, -5.8, 1.35), (0, .2, 1.25), 38), (N, (-.35, -4.5, 1.45), (.05, .2, 1.40), 42)], dof=2.8)
def d07(N):   # RE-HOOK: 21-year-old Broad walks back to his mark
    kings(N, 90, 75, near=(0, 4, 4), wk=True); a = man07('bro'); P = go(a, N, .2, 2.6, lambda f: f / 24 * .95, lambda f: PI, post=lambda f, p: nod(p, .12)); a.curl(1., 'R'); o = ball07([p['finger3-1.R'] + V((0, .0, -.03)) for p in P], 1.15); Y = [p['root'].y for p in P]
    cam([(f, (.75 - .6 * f / N, Y[f - 1] - 2.7 + .5 * f / N, 1.25), (.15, Y[f - 1], 1.42), 42) for f in (1, 23, 46, N)])
def d08(N):   # first ball
    kings(N, 208, 75, near=(0, -8, 4)); Wicket(); a, P, q, c = six(N, 22, (16, 9, 14), 1., slow=.9); cam([(1, (3.9, -5.6, 1.0), (.15, -7.1, 1.35), 38), (N, (3.5, -5.2, .85), (.20, -7.1, 1.75), 37)])
def d09(N):   # second, from behind the stumps
    kings(N, 90, 75, near=(0, -8, 4)); Wicket(); a, P, q, c = six(N, 16, (13, 15, 12), 1., slow=.8); b = man07('bro'); go(b, N, -.8, 4.0, lambda f: f / 24 * .8, lambda f: 0, w=lambda f: 1 - H_(10, 20)(f), post=lambda f, p: turnhead(p, .8 * H_(18, 28)(f))); cam([(1, (-1.0, -11.3, 1.05), (.25, -6.8, 1.45), 40), (N, (-.75, -10.9, .85), (.35, -6.6, 1.95), 38)], dof=2.4)
def d10(N):   # third: over long-off, the ball climbs into the lights
    kings(N, 100, 80, near=(0, -7, 4)); Wicket(); hit = 14; a, P, q, c = six(N, hit, (-5, 19, 14.5), 1., slow=.85); bpy.data.objects['wball'].scale = (2.4,) * 3; b = man07('bro'); go(b, N, -1.0, 4.2, None, lambda f: 0 + 2.4 * H_(hit + 2, hit + 18)(f), post=lambda f, p: nod(p, -.30 * H_(hit + 2, hit + 14)(f)))
    K_ = []
    for f in sorted({*range(1, N, 4), hit, N}): u = H_(hit + 1, hit + 12)(f); b_ = q[f - 1]; K_.append((f, tuple(V((1.0, -10.9, 1.15)).lerp(V((.75, -11.1, 1.0)), f / N)), tuple(V((.15, -6.8, 1.45)).lerp(V((b_.x * .8, max(b_.y, -5), b_.z * .75 + .6)), u * .85)), 38 - 4 * u))
    cam(K_, dof=3.5)
def d11(N):   # fourth: full toss, slow motion on the bat
    kings(N, -62, 80, near=(0, -7, 3)); Wicket(); hit = 33; a, P, q, c = six(N, hit, (-15, 9, 11), 2.0, slow=.36, kick=-.012); cam([(1, (-1.9, -4.2, 1.15), (.10, -7.0, 1.35), 42), (hit, (-1.35, -4.7, 1.05), (.05, -7.0, 1.30), 46), (N, (-1.1, -4.9, .95), (.05, -7.0, 1.50), 44)])
def d12(N):   # fifth: into the stand
    kings(N, -90, 75, near=(0, -8, 3), grass=0, wk=2, flags=8); a = man07('yuv', True, True); strokeL(a, N, 2, 'six', 1.); field(N, (('ea', -6, -1), ('fre', 8, 2), ('ea', .7, -12))); b = man07('bro'); place(b, -.4, 3, yaw=PI + .4); act(b, N, '113_21', 2, speed=.5)
    e = V((.7, 36.6, 5.2)); s = V((.2, -7, 1.4)); h = 21; q = [s.lerp(e, min(1.06, .32 + .68 * f / h)) + V((0, 0, 13 * max(0, math.sin(PI * min(1, .32 + .68 * f / h))))) for f in range(1, N + 1)]; ball07(q, 1.9)
    ms = [m for m in bpy.data.meshes if m.name.startswith('sp')]; r = random.Random(8)
    for j, (y, z) in enumerate(((36.0, 3.0), (37.0, 3.5))):
        for i in range(8):
            x = (i - 3.5) * .62 + .2 * j; o = link(bpy.data.objects.new('p', ms[(i * 5 + j * 3) % len(ms)])); o.location = (x, y, z); o.rotation_euler.z = r.uniform(-.2, .2); t0 = 8 + r.randint(0, 8)
            for f in range(1, N + 1): o.location.z = z + .22 * abs(math.sin(max(0, f - t0) * .36)); o.keyframe_insert('location', frame=f)
    [box('step', (0, y, z - .5), (12, .9, 1.), mat('conc2', (.16, .165, .18), .9), .01) for y, z in ((36., 3.), (37., 3.5))]; cam([(1, (.55, 39.3, 5.15), (.1, 6, 4.0), 32), (N, (.3, 39.0, 5.05), (.2, 8, 5.0), 33)], dof=5.6)
def d13(N):   # one ball left: Broad runs in
    kings(N, -90, 75, near=(0, 6, 4), wk=True); Wicket(); a = man07('yuv', True, True); K83.stroke; batterL(a, N, ((1, 'stance'), (14, 'stance'), (22, 'lift'), (30, 'stance'), (N, 'lift')), x=-.45); b = man07('bro'); P = dash(b, N, -.75, 13.5, .92, lambda f: 0); Y = [p['root'].y for p in P]; b.curl(1., 'R'); ball07([p['finger3-1.R'] + V((0, -.03, 0)) for p in P], 1.15)
    cam([(f, (-.15 + .25 * f / N, Y[f - 1] + 3.1, 1.35), (-.45, Y[f - 1] - .5, 1.35), 40) for f in list(range(1, N, 9)) + [N]], dof=4.)
def d14(N):   # sixth, hero angle
    kings(N, 224, 85, near=(0, -8, 4)); Wicket(); hit = 19; a, P, q, c = six(N, hit, (12, 11, 14), 1.35, slow=.5); cam([(1, (2.9, -4.7, .62), (.25, -7.0, 1.35), 38), (hit, (2.6, -4.6, .50), (.25, -7.0, 1.45), 38), (N, (2.3, -4.5, .42), (.25, -7.0, 1.95), 35)])
def d15(N):   # 36 runs in the over, on the big screen
    kings(N, 90, 70, near=(0, 0, 3), grass=0, wk=False); K_ = mat('sc', (.003, .005, .014), .35); F_ = mat('scf', (.05, .052, .06), .4, .6); W_ = em('dw', (.85, .92, 1), 2.2); Y_ = em('dy', (1, .62, .06), 3.2); y = 27.; box('bd', (0, y, 8.2), (12.4, .4, 9.6), K_, .02); [box('f', (x, y, 8.2), (.35, .7, 10.0), F_, .02) for x in (-6.3, 6.3)]; [box('f', (0, y, z), (12.9, .7, .35), F_, .02) for z in (3.35, 13.05)]; [box('leg', (x, y + .1, 1.8), (.5, .5, 3.6), F_, .02) for x in (-4, 4)]
    tx = lambda s, x, z, k, m: text(s, (x, y - .22, z), k, m, .01); tx('INDIA', -3.2, 11.3, 1.25, W_); tx('OVER 19', 3.0, 11.3, 1.0, W_)
    for i in range(6):
        o = tx('6', -4.75 + i * 1.9, 8.2, 2.3, Y_); f = 2 + i * 3; [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=g)) for g, h in ((f - 1, True), (f, False))]
    o = tx('36 RUNS', 0, 5.0, 2.3, Y_); [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=g)) for g, h in ((17, True), (18, False))]
    cam([(1, (3.2, -3.5, 2.2), (.4, 27, 7.8), 40), (N, (.6, -1.0, 2.0), (.1, 27, 8.0), 41)], dof=8)
def d16(N):   # fifty in twelve balls: the bat goes up
    kings(N, 90, 80, near=(0, -5, 4), cheer_=1.6); a = withbat(up=True); u = H_(2, 14); go(a, N, 0, -5, None, lambda f: PI - .5 + .35 * f / N, post=lambda f, p: nod(pt(a, 'R', (-.20, -.12, .52 + .02 * math.sin(f * .4)), u, hand=(0, -.95, .35), el=(-1, .1, 0), n=(1, 0, 0))(f, p), -.12)); cam([(1, (.55, -7.7, .75), (.0, -5, 1.70), 36), (N, (.25, -7.4, .65), (.0, -5, 1.95), 36)])
def d17(N):   # India win
    kings(N, 90, 80, near=(0, 0, 4), cheer_=1.8, wk=False)
    for w, x, y, t, hb in (('yuv', .05, -1.2, .72, 0), ('ia', -1.0, -.2, .76, 0), ('ib', 1.1, .1, .74, 0), ('jog', -1.9, 1.5, .72, 0), ('dho', 2.0, 1.7, .74, 0)): b = man07(w, cap_=w == 'ib'); dash(b, N, x, y, t, lambda f, x=x: PI + x * .05, post=wave_arms(b, H_(4, 16), .30, .44))
    cam([(1, (.5, -4.2, 1.0), (0, 2, 1.65), 36), (N, (.1, -2.2, 1.1), (0, 5, 1.95), 36)], dof=2.8)
def d18(N):   # ANSWER: Flintoff walks up
    kings(N, 90, 75, near=(0, -2, 4), wk=False); y = withbat(); Py = go(y, N, .14, -3.0, None, lambda f: PI); f_ = man07('fre', cap_=True); go(f_, N, -.35, 1.9, lambda f: f / 24 * .8, lambda f: .12, post=lambda f, p: nod(p, .34)); cam([(1, (-.55, -5.2, 1.60), (-.10, 0, 1.45), 46), (N, (-.42, -4.9, 1.62), (-.08, 0, 1.50), 48)], dof=2.0)
def d19(N):   # the threat, over Flintoff's shoulder
    kings(N, 90, 75, near=(0, 0, 3), wk=False); f_ = man07('fre'); f_.curl(1.0, 'R'); jab = lambda f: .03 * math.sin(f * .55); go(f_, N, -.25, -.85, None, lambda f: PI - .10, post=lambda f, p: pt(f_, 'R', (.10, -.56 + jab(f), .03), H_(6, 16), el=(-1, .1, -.4))(f, lean(p, .08 + .06 * H_(6, 18)(f)))); y = withbat(); Py = go(y, N, .30, .75, None, lambda f: -.15, post=lambda f, p: turnhead(p, -.10)); h = Py[0]['head']; cam([(1, (.62, -3.1, 1.66), (-.02, .4, h.z - .12), 44), (N, (.55, -2.8, 1.70), (.02, .5, h.z - .07), 46)], dof=2.4)
def d20(N):   # you see this bat?
    kings(N, 90, 75, near=(0, 0, 3), wk=False); y = withbat(up=True); u = H_(12, 30); P = go(y, N, 0, .4, None, lambda f: -.05, post=lambda f, p: pt(y, 'R', (-.14, -.36, .02 + .012 * math.sin(f * .5)), u, hand=(.1, -1, .1), el=(-1, .1, -.5), n=(1, 0, 0))(f, lean(p, .04))); h = P[0]['head']; cam([(1, (.55, -2.5, 1.45), (-.05, .2, h.z - .22), 42), (N, (.30, -2.0, 1.50), (-.05, .2, h.z - .12), 44)], dof=2.4)
def d21(N):   # first look: Flintoff
    kings(N, 100, 75, near=(-1, -2, 4), wk=False); y = withbat(); go(y, N, .35, -3.0, None, lambda f: PI + .10, post=lambda f, p: turnhead(p, -.35 + 1.05 * H_(6, 26)(f))); f_ = man07('fre', cap_=True); go(f_, N, -1.5, 1.6, None, lambda f: -.15, post=lambda f, p: nod(hips(f_)(f, p), .24)); cam([(1, (.30, -6.5, 1.62), (-.30, 0, 1.42), 44), (N, (.18, -6.0, 1.66), (-.42, 0, 1.46), 46)], dof=4.)
def d22(N):   # second look: Mascarenhas
    kings(N, 80, 75, near=(1, -2, 4), wk=False); y = withbat(); go(y, N, -.35, -3.0, None, lambda f: PI - .10, post=lambda f, p: turnhead(p, .1 - .85 * H_(1, 14)(f))); m = man07('mas', cap_=True); go(m, N, 1.5, 1.6, None, lambda f: .15, post=lambda f, p: nod(hips(m)(f, p), .20)); cam([(1, (-.26, -6.3, 1.62), (.34, 0, 1.42), 44), (N, (-.18, -6.0, 1.66), (.42, 0, 1.46), 46)], dof=4.)
def d23(N):   # weeks earlier: Mascarenhas hits, Yuvraj had bowled it
    durban07.BOARDS = ('adsodi', ('ENGLAND 2007', 'ONE DAY SERIES', 'INDIA v ENGLAND', 'ENGLAND 2007', 'SEPTEMBER', 'ONE DAY SERIES')); kings(N, -90, 80, near=(0, 5, 4), wk=True); Wicket(); hit = 20; m = man07('mas', True, True); P = K83.stroke(m, N, hit, 'six', 1.); c = P[hit - 1]['bat'] + V((.02, .03, -.10)); y = man07('yuv'); go(y, N, .22, 5.0, None, lambda f: 0, post=lambda f, p: nod(p, -.34 * H_(hit + 3, hit + 16)(f)))
    q = [c + V((.05, 1, 0)) * (hit - f) * .62 + V((0, 0, .045 * (hit - f))) for f in range(1, hit + 1)] + [c + V((-4, 17, 14)) * ((f - hit) / 24) - V((0, 0, 4.9 * ((f - hit) / 24) ** 2)) for f in range(hit + 1, N + 1)]; ball07(q, 1.5); cam([(1, (-.35, 8.4, 1.50), (.05, 0, 1.35), 48), (N, (-.25, 8.1, 1.45), (.10, 0, 1.75), 46)], dof=4.)
def d24(N):   # five of them: Yuvraj can only watch
    durban07.BOARDS = ('adsodi', ('ENGLAND 2007', 'ONE DAY SERIES', 'INDIA v ENGLAND', 'ENGLAND 2007', 'SEPTEMBER', 'ONE DAY SERIES')); kings(N, 90, 80, near=(0, 0, 4), wk=False); y = man07('yuv'); P = go(y, N, .1, 0, None, lambda f: PI, post=lambda f, p: turnhead(nod(hips(y)(f, p), -.42 + .16 * H_(18, 40)(f)), -.30 * H_(4, 36)(f))); q = [V((-1.6 + 6 * f / N, 3 + 34 * f / N, 5.0 + 9 * math.sin(PI * (.25 + .6 * f / N)))) for f in range(1, N + 1)]; ball07(q, 3.); cam([(1, (-.75, -2.9, 1.15), (.15, 0, 1.75), 38), (N, (-.45, -2.7, 1.05), (.2, 0, 2.0), 38)], dof=3.2)
def d25(N):   # PUSH: the final's last over: Dhoni walks up with the ball
    durban07.BOARDS = ('adsfin', ('JOHANNESBURG', 'T20 WORLD CUP', 'INDIA v PAKISTAN', 'WANDERERS', '24 SEPTEMBER', 'THE FINAL')); kings(N, 90, 80, near=(0, 0, 4), wk=True, key=.92); a = man07('dho'); hold = lambda f, p: pt(a, 'R', (.06, -.34, -.22), lambda f: .9, hand=(0, -1, .1))(f, p); P = go(a, N, .15, -1.2, lambda f: f / 24 * .9, lambda f: PI, post=hold); a.curl(1., 'R'); ball07([p['finger3-1.R'] + V((0, .02, .03)) for p in P], 1.15); j = man07('jog'); go(j, N, -.45, 6.2, None, lambda f: PI - 2.75, post=lambda f, p: nod(p, .30)); Y = [p['root'].y for p in P]
    cam([(f, (.95 - .5 * f / N, Y[f - 1] - 2.9 + .6 * f / N, 1.35), (.08, Y[f - 1] + .3, 1.48), 42) for f in (1, 28, 55, N)], dof=2.4)
def d26(N):   # the ball goes into Joginder's hand
    durban07.BOARDS = ('adsfin', ('JOHANNESBURG', 'T20 WORLD CUP', 'INDIA v PAKISTAN', 'WANDERERS', '24 SEPTEMBER', 'THE FINAL')); kings(N, 90, 80, near=(0, 0, 3), wk=False, key=.92); g = 34; M_ = V((.0, 0, GZ + 1.16)); a, j = man07('dho'), man07('jog'); ia, ij = lambda f: M_ + V((-.42, -.02, .06)) * (1 - H_(8, g)(f)) + V((-.34, 0, .02)) * H_(g + 6, g + 26)(f), lambda f: M_ + V((.05, 0, -.05)) + V((.24, 0, -.10)) * (1 - H_(10, g - 4)(f)) + V((.04, 0, .10)) * H_(g + 10, g + 34)(f)
    Pa = go(a, N, -.62, .06, None, lambda f: PI / 2, post=lambda f, p: world_reach(a, 'R', ia, hand=(V((0, -1, -.05)).normalized(), V((0, 0, -1))))(f, nod(p, .25))); Pj = go(j, N, .66, -.04, None, lambda f: -PI / 2, post=lambda f, p: world_reach(j, 'R', ij, hand=(V((0, -1, .05)).normalized(), V((0, 0, 1))))(f, nod(p, .25))); a.curl(.8, 'R'); j.curl(.75, 'R')
    fa, fj = [p['finger3-1.R'] for p in Pa], [p['finger3-1.R'] for p in Pj]; q = [(fa[f - 1] + V((.01, -.02, -.035))).lerp(fj[f - 1] + V((-.01, -.01, .045)), H_(g - 2, g + 2)(f)) for f in range(1, N + 1)]; ball07(q, .98); cam([(1, (.24, -1.95, 1.26), (0, 0, 1.40), 44), (g, (.18, -1.55, 1.22), (0, 0, 1.41), 45), (N, (.12, -1.15, 1.22), (.10, 0, 1.44), 46)], dof=2.4)
def cv(N):   # the cover: six, through the grille
    kings(N, -62, 85, near=(0, -7, 4), flags=7); Wicket(); a, P, q, c = six(N + 40, 24, (9, 15, 13), 1.6, slow=.5); cam([(1, (-1.3, -3.9, .60), (.32, -7.0, 1.50), 44), (40, (-1.3, -3.9, .60), (.32, -7.0, 1.50), 44)], shake=0)
if __name__ == '__main__': main(T, globals())
