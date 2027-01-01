"""python finshots.py <shot> [--frames 1,20] [--w 720] [--spp 10] [--out dir]"""
import wander07 as D7
from wander07 import *
from fintable import SHOTS as T
bowl_pose, mirror, warp = K92.bowl_pose, K92.mirror, K92.warp
H_ = lambda a, b: (lambda f: smooth((f - a) / max(1, b - a)))
K92.BATK.update(paddle=((.26, -.36, .84), (.86, -.40, -.22)), flick=((.16, -.30, 1.28), (.25, -.15, .95)))
def pt(a, side, to, w, hand=(0, -1, .1), el=None, n=(0, 0, 1)):
    """arm to an offset from the shoulder (actor frame)"""
    def g(f, p): W, P = a.fk(*p); s = 1 if side == 'L' else -1; return a.reach(*p, side, P[f'upperarm01.{side}'] + V(to), elbow=V(el or (s * .8, .3, -.6)), hand=(V(hand).normalized(), V(n)), w=w(f))
    return g
def hips(a, w=lambda f: 1):
    def g(f, p):
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P['root'] + V((s * .20, -.04, .10)), elbow=V((s, .55, 0)), hand=(V((-s, -.35, -.3)).normalized(), V((0, -.4, 1))), w=w(f))
        return p
    return g
def chain(*fs):
    def g(f, p):
        for h in fs: p = h(f, p) or p
        return p
    return g
def catcher(a, f0, f1, back=0., d=(0, -.40, .30)):
    """both hands cupped under the ball, head tipped back"""
    def g(f, p):
        k = smooth((f - f0) / (f1 - f0)); turnhead(p, back * (1 - .75 * k)); nod(p, -.42 - .12 * k)
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, (P['upperarm01.L'] + P['upperarm01.R']) / 2 + V((s * .062, 0, 0)) + V(d), elbow=V((s * .8, .1, -1)), hand=(V((-s * .15, -.55, .85)).normalized(), V((0, .85, .55)).normalized()), w=k)
        return p
    return g
def field(N, spots, to=(0, -8)):
    for i, (w, x, y) in enumerate(spots): a = man07(w, cap_=i % 2 == 0 or w == 'har'); place(a, x, y, yaw=math.atan2(to[0] - x, -(to[1] - y))); act(a, N, '113_21', 1 + i * 1.3, speed=.5)
def bowlR(a, taus, x, y):
    """right-arm: the left-arm action mirrored"""
    place(a, x, y); a.curl(1., 'R'); out = []
    for t_, f in zip(taus, range(1, 999)): w, P = a.key(f, mirror(bowl_pose(a, t_))); M_ = M.Translation(a.arm.location); out.append({k: M_ @ P[k] for k in ('head', 'finger3-1.R', 'root')})
    return out
def keeper(N, x=.35, y=-11.2):
    a = man07('dho', True, False, True); place(a, x, y, yaw=PI); act(a, N, '124_07', 7.0, speed=.3, post=K92.carry(a, dy=-.36, dz=-.34, w=.06)); return a
def ln(a, b, n): return [V(a).lerp(V(b), i / max(1, n - 1)) for i in range(n)]
def up(f0, N, c, v, slow=1., g=4.9): return [V(c) + V(v) * ((f - f0) / 24 * slow) - V((0, 0, g * ((f - f0) / 24 * slow) ** 2)) for f in range(f0 + 1, N + 1)]
def smoothy(P, k='root', r=5): n = len(P); return [sum(P[max(0, min(n - 1, i + j))][k].y for j in range(-r, r + 1)) / (2 * r + 1) for i in range(n)]
def f01(N):   # TEASE: one wicket left, Joginder is running in
    kings(N, 90, 75, near=(0, -7, 4)); Wicket(); a = man07('mis', True, True); K92.batter(a, N, ((1, 'stance'), (12, 'stance'), (19, 'lift'), (26, 'stance'), (34, 'stance'), (42, 'lift'), (N, 'lift')), x=-.45); b = man07('jog'); dash(b, N, .9, 16, .92, lambda f: .02); b.curl(1., 'R'); cam([(1, (.95, -11.4, .62), (-.05, -5, 1.35), 38), (N, (.55, -10.7, .55), (-.10, -5, 1.42), 40)], dof=3.6)
def f03(N):   # Harbhajan still has an over
    kings(N, 90, 75, near=(0, 0, 4), wk=True); a = man07('har', cap_=True); go(a, N, .05, .2, None, lambda f: PI - .10, post=lambda f, p: turnhead(hips(a, lambda f: 1)(f, p), .55 * H_(18, 36)(f))); j = man07('jog'); go(j, N, 1.15, 6.4, lambda f: f / 24 * .9, lambda f: PI - .05)
    cam([(1, (-.75, -3.1, 1.25), (.12, .4, 1.38), 40), (N, (-.45, -2.5, 1.35), (.14, .4, 1.45), 42)], dof=2.6)
def f05(N):   # the ground from the air
    kings(N, 90, 200, near=(0, -8, 4), grass=0, wk=2, flags=14); a = man07('mis', True, True); K92.batter(a, N, ((1, 'stance'), (N, 'stance'))); b = man07('jog'); dash(b, N, .6, 14, .9, lambda f: 0); keeper(N); field(N, (('ia', -9, -2), ('har', 11, 3), ('ib', -7, 12), ('ia', 16, -10), ('sre', -11, -16), ('ib', 9, 15)))
    cam([(1, (-13, -44, 21), (0, 2, 3.0), 26), (N, (-2, -37, 13), (0, 6, 5.0), 27)], dof=16)
def f06(N):   # India and Pakistan
    kings(N, 90, 70, near=(0, 0, 3), grass=0, wk=False); waving('ind', 2.3, N, (-1.62, 4.2, GZ + 3.75), 0, .11, .30); waving('pak', 2.3, N, (-.62, 5.4, GZ + 1.75), 0, .11, .27); [setattr(lathe('pole', [(0, 0), (.035, 0), (.03, z), (0, z)], mat('pole', (.7, .7, .72), .3, .9), 16), 'location', (x, y, GZ)) for x, y, z in ((-1.65, 4.2, 4.7), (-.65, 5.4, 2.7))]
    cam([(1, (.4, -1.6, 1.3), (-.15, 5, 3.05), 44), (N, (-.35, -.9, 1.5), (-.05, 5, 3.10), 44)], dof=1.8)
def board(N, rows):
    """big screen at the boundary; rows (text, x, z, size, colour, frame it appears)"""
    K_ = mat('sc', (.003, .005, .014), .35); F_ = mat('scf', (.05, .052, .06), .4, .6); C_ = dict(w=em('dw', (.85, .92, 1), 2.2), y=em('dy', (1, .62, .06), 3.2), g=em('dg', (.12, 1, .35), 2.4)); y = 27.; box('bd', (0, y, 8.2), (12.4, .4, 9.6), K_, .02); [box('f', (x, y, 8.2), (.35, .7, 10.0), F_, .02) for x in (-6.3, 6.3)]; [box('f', (0, y, z), (12.9, .7, .35), F_, .02) for z in (3.35, 13.05)]; [box('leg', (x, y + .1, 1.8), (.5, .5, 3.6), F_, .02) for x in (-4, 4)]
    for s, x, z, k, c, f0 in rows:
        o = text(s, (x, y - .22, z), k, C_[c], .01)
        if f0 > 1: [(setattr(o, 'hide_render', h), o.keyframe_insert('hide_render', frame=g)) for g, h in ((f0 - 1, True), (f0, False))]
def f07(N):   # India 157
    kings(N, 90, 70, near=(0, 0, 3), grass=0, wk=False); board(N, (('INDIA', 0, 11.1, 1.6, 'w', 1), ('157-5', 0, 7.4, 3.3, 'y', 14), ('20 OVERS', 0, 4.6, 1.2, 'w', 1))); cam([(1, (-3.2, -3.5, 2.2), (-.4, 27, 7.8), 40), (N, (-.6, -1.0, 2.0), (-.1, 27, 8.0), 41)], dof=8)
def f08(N):   # the ninth wicket: a batter walks off, India celebrate
    kings(N, 90, 78, near=(0, -2, 4), cheer_=1.5); a = man07('pkb', True, True); hold_bat(a, 'R', False); go(a, N, -.30, -2.2, lambda f: f / 24 * .95, lambda f: .14, post=lambda f, p: nod(p, .42))
    for w, x, y, t, yw in (('sre', .75, 2.0, 0, -.9), ('ia', 1.75, 2.2, 1, .9), ('ib', 1.2, 3.3, 2, .1)): b = man07(w); go(b, N, x, y, None, lambda f, yw=yw: yw + PI, post=wave_arms(b, H_(2 + 2 * t, 12 + 2 * t), .22, .44))
    cam([(1, (.75, -7.9, 1.05), (.15, -1, 1.40), 40), (N, (.55, -7.5, 1.0), (.10, -1, 1.42), 40)], dof=4.2)
def f09(N):   # RE-HOOK: Misbah is still there
    kings(N, 52, 85, near=(0, -7, 4)); Wicket(); a = man07('mis', True, True); P = K92.batter(a, N, ((1, 'stance'), (8, 'lift'), (15, 'stance'), (22, 'stance'), (30, 'lift'), (N, 'lift')), x=-.45); h = P[0]['head']; cam([(1, (-2.5, -9.6, 1.05), (h.x + .1, h.y, h.z - .28), 42), (N, (-2.0, -9.1, 1.20), (h.x + .05, h.y, h.z - .16), 46)], dof=2.2)
def f10(N):   # first ball: wide
    kings(N, -90, 78, near=(0, 6, 4), wk=True); Wicket(); a = man07('mis', True, True); K92.batter(a, N, ((1, 'lift'), (N, 'stance')), x=-.45); keeper(N, .8); b = man07('jog'); R0 = 9; P = bowlR(b, warp(N, ((1, -.34), (R0, 0), (N, .95))), .62, 6.7); r = P[R0 - 1]['finger3-1.R'] + V((0, -.03, .02)); c = V((2.0, -4.9, GZ + .05)); e = V((2.75, -11.5, GZ + .75))
    q = [p['finger3-1.R'] + V((0, -.03, .02)) for p in P[:R0]] + ln(r, c, 9)[1:]; q += ln(c, e, 9)[1:]; q = (q + [q[-1]] * N)[:N]; o = ball07(q, 1.6); u = man07('ump'); k = H_(19, 27); go(u, N, -.62, 10.2, None, lambda f: 0, post=lambda f, p: wave_arms(u, k, .58, .02)(f, p)); cam([(1, (-1.55, 14.3, 1.95), (.35, -2, 1.05), 44), (N, (-1.35, 13.9, 1.90), (.45, -2, 1.10), 44)], dof=5.)
def f11(N):   # second: Misbah swings and misses
    kings(N, -90, 78, near=(0, -7, 4)); Wicket(); hit = 22; a = man07('mis', True, True); P = K83.stroke(a, N, hit, 'six', 1.); k = keeper(N, .42, -10.9); c = V((.62, -7.0, GZ + .62)); q = [c + V((-.02, 1, 0)) * (hit - f) * .60 + V((0, 0, .035 * (hit - f))) for f in range(1, hit + 1)] + ln(c, (.44, -10.4, GZ + .80), 8)[1:]; q = (q + [q[-1]] * N)[:N]; ball07(q, 1.5)
    cam([(1, (1.8, -2.5, 1.0), (-.18, -7.6, 1.15), 39), (N, (1.5, -2.9, .95), (-.10, -7.8, 1.15), 41)], dof=3.4)
def sixR(N, hit, v, slow=.8, k=1., toss=.02):
    a = man07('mis', True, True); P = K83.stroke(a, N, hit, 'six', k); c = P[hit - 1]['bat'] + V((.02, .03, -.10)); ball07([c + V((.05, 1, 0)) * (hit - f) * .62 * slow + V((0, 0, toss * (hit - f) * slow)) for f in range(1, hit + 1)] + up(hit, N, c, v, slow)); return a, P, c
def f12(N):   # full toss: six, straight down the ground
    kings(N, 218, 85, near=(0, -8, 4), cheer_=1.3); Wicket(); hit = 15; sixR(N, hit, (1, 18, 14), .75); cam([(1, (3.5, -4.7, .72), (-.20, -7.0, 1.30), 38), (hit, (3.3, -4.7, .62), (-.15, -7.0, 1.45), 38), (N, (2.9, -4.7, .52), (-.05, -6.9, 1.95), 36)])
def f13(N):   # six from four: Joginder goes back to his mark
    kings(N, 90, 75, near=(0, 4, 4), wk=True, cheer_=1.3); a = man07('jog'); P = go(a, N, .2, 2.6, lambda f: f / 24 * .95, lambda f: PI, post=lambda f, p: nod(p, .14)); a.curl(1., 'R'); ball07([p['finger3-1.R'] + V((0, .0, -.03)) for p in P], 1.15); Y = smoothy(P)
    cam([(f, (-.75 + .5 * f / N, Y[f - 1] - 2.8 + .5 * f / N, 1.2), (.15, Y[f - 1], 1.42), 42) for f in (1, 17, 33, N)])
def f14(N):   # the scoop
    kings(N, -90, 80, near=(0, -7, 4), rows=15); Wicket(); hit = 21; a = man07('mis', True, True); P = K92.batter(a, N, ((1, 'stance'), (9, 'lift'), (15, 'paddle'), (hit, 'paddle'), (hit + 6, 'flick'), (N, 'flick')), x=-.30, base=((1, 7.1), (hit, 7.75), (N, 7.9)), look=((1, 1.), (hit, .9), (hit + 10, .1))); keeper(N, .30, -11.4)
    c = P[hit - 1]['bat'] + V((0, .22, .06)); ball07([c + V((.03, 1, 0)) * (hit - f) * .52 + V((0, 0, .034 * (hit - f))) for f in range(1, hit + 1)] + up(hit, N, c, (-2.3, -3.2, 9.5), .62)); cam([(1, (1.35, -3.0, .85), (-.15, -7.2, 1.15), 40), (hit, (1.25, -3.2, .75), (-.15, -7.2, 1.20), 40), (N, (1.05, -3.3, .60), (-.55, -7.6, 2.55), 33)])
def f15(N):   # the ball hangs over the ground
    kings(N, -115, 110, near=(0, 0, 2), grass=0, wk=False, flags=8); q = [V((-4.5 - 1.6 * f / N, -10 - 2.2 * f / N, 8.6 + 1.3 * math.sin(PI * (.15 + .7 * f / N)))) for f in range(1, N + 1)]; ball07(q, 1.9); cam([(f, tuple(q[f - 1] + V((.55 - .3 * f / N, 1.25, -.42))), tuple(q[f - 1] + V((-.06, 0, .02))), 44) for f in sorted({*range(1, N, 4), N})], dof=1.3, shake=.006)
SP = V((-9., -15., 0)); SW = math.atan2(9, 8); SD = V((math.sin(PI - SW), -math.cos(PI - SW), 0)); SY = PI - SW      # Sreesanth's place, looking at the pitch
def f16(N):   # short fine leg: Sreesanth is under it
    kings(N, 42, 85, near=(-9, -15, 4), wk=True); a = man07('sre'); P = go(a, N, SP.x, SP.y, None, lambda f: SY, post=catcher(a, 2, 20, .2)); h = P[-1]['head']; o = h + SD * .34 + V((0, 0, .22)); q = [o + (V((3.2, 3.4, 8.2)) * (1.12 - f / N)) for f in range(1, N + 1)]; ball07(q, 1.7); p0 = SP - SD * 2.7; s = V((-SD.y, SD.x, 0))
    cam([(1, tuple(p0 + s * .75 + V((0, 0, .75))), tuple(SP + SD * .6 + V((0, 0, 2.15))), 33), (N, tuple(p0 + SD * .5 + s * .55 + V((0, 0, .85))), tuple(SP + SD * .4 + V((0, 0, 1.85))), 36)], dof=2.6)
def f17(N):   # CATCH
    kings(N, 42, 85, near=(-9, -15, 4), wk=True, cheer_=1.6); a = man07('sre'); hit = 6; P = go(a, N, SP.x, SP.y, None, lambda f: SY, post=chain(catcher(a, -30, -10, .1, d=(0, -.36, .10)), lambda f, p: nod(p, .40 * smooth((f - hit) / 8)), lambda f, p: wave_arms(a, H_(hit + 10, hit + 20), .26, .46)(f, p)))
    m_ = [(p['finger3-1.L'] + p['finger3-1.R']) / 2 + V((0, 0, .05)) for p in P]; rr = [p['finger3-1.R'] + V((0, 0, .03)) for p in P]; q = [m_[f - 1] + V((.35, .38, 1.1)) * (1 - f / hit) if f < hit else m_[f - 1].lerp(rr[f - 1], H_(hit + 7, hit + 11)(f)) for f in range(1, N + 1)]; ball07(q, 1.4); s = V((-SD.y, SD.x, 0))
    cam([(1, tuple(SP - SD * 1.35 + s * .95 + V((0, 0, 1.55))), tuple(SP + SD * .2 + V((0, 0, 1.45))), 42), (N, tuple(SP - SD * 2.1 + s * .8 + V((0, 0, 1.15))), tuple(SP + SD * .1 + V((0, 0, 1.70))), 38)], dof=1.8)
def cup(s=1.):
    """plain silver trophy, a made-up shape"""
    e = link(bpy.data.objects.new('cup', None)); g = mat('silver', (.86, .88, .92), .12, 1.)
    for o in (lathe('bowl', [(0, .24), (.03, .25), (.085, .33), (.115, .44), (.120, .52), (.112, .52), (.10, .44), (.07, .34), (0, .28)], g, 48), lathe('stem', [(0, .05), (.07, .05), (.035, .09), (.020, .16), (.026, .24), (0, .25)], g, 32), lathe('base', [(0, 0), (.09, 0), (.09, .045), (.08, .055), (0, .055)], mat('plinth', (.02, .012, .008), .2, coat=.6), 40)): o.parent = e
    e.scale = (s,) * 3; return e
def f18(N):   # India, world champions
    kings(N, 90, 80, near=(0, 0, 4), cheer_=1.8, wk=False); a = man07('dho'); hold = lambda f, p: wave_arms(a, lambda f: 1, -.02, .44)(f, p); P = go(a, N, 0, -.6, None, lambda f: PI, post=hold); c = cup(1.05)
    for f, p in enumerate(P, 1): c.location = (p['finger3-1.L'] + p['finger3-1.R']) / 2 + V((0, 0, -.04)); c.keyframe_insert('location', frame=f)
    linear(c)
    for w, x, y, t, hb in (('jog', -.95, -.1, .72, 0), ('sre', 1.0, .1, .76, 0), ('har', -1.8, 1.2, .74, 1), ('ia', 1.9, 1.5, .72, 0), ('ib', .5, 1.9, .74, 1)): b = man07(w, cap_=bool(hb)); place(b, x, y, yaw=PI + x * .12); act(b, N, '79_69', 1.5 + abs(x), speed=.8, post=lambda f, p, fl, b=b: wave_arms(b, H_(1, 10), .28, .42)(f, p))
    cam([(1, (.75, -4.8, .95), (0, .2, 1.75), 36), (N, (.20, -3.9, .85), (0, .2, 2.0), 36)], dof=3.4)
def f19(N):   # ANSWER: so why Joginder?
    kings(N, 90, 75, near=(0, 0, 4), key=.55, cheer_=.5); a = man07('jog'); P = go(a, N, 0, 0, None, lambda f: PI + .10 - .2 * f / N, post=lambda f, p: pt(a, 'R', (.10, .17, -.46), lambda f: 1, hand=(.5, .1, -1), el=(-1, .6, -.2), n=(0, 1, 0))(f, p)); a.curl(1., 'R'); ball07([p['finger3-1.R'] + V((0, -.045, -.02)) for p in P], 1.15); cam([(1, (.45, -2.9, 1.2), (0, 0, 1.25), 42), (N, (.25, -2.3, 1.2), (0, 0, 1.28), 44)], dof=2.2)
def f20(N):   # Harbhajan's over: Misbah hits him back over his head
    kings(N, -90, 80, near=(0, 5, 4)); Wicket(); hit = 17; sixR(N, hit, (-3, 18, 14), .8, 1., .05); y = man07('har', cap_=True); go(y, N, .22, 5.0, None, lambda f: 0, post=lambda f, p: nod(p, -.34 * H_(hit + 3, hit + 16)(f))); cam([(1, (-.45, 8.3, 1.50), (.05, 0, 1.35), 46), (N, (-.35, 8.0, 1.45), (.10, 0, 1.75), 44)], dof=4.)
def f21(N):   # and again
    kings(N, 130, 85, near=(0, -8, 4), cheer_=1.3); Wicket(); hit = 9; sixR(N, hit, (-9, 15, 13), .8); cam([(1, (1.5, -10.6, .70), (-.25, -7.0, 1.35), 38), (N, (1.2, -10.3, .55), (-.25, -6.9, 1.9), 36)])
def f22(N):   # Dhoni trusts him: a hand on the shoulder, out to the middle
    kings(N, 90, 75, near=(0, 1, 4), wk=True); a, j = man07('dho'), man07('jog'); ph = lambda f: f / 24 * .85; Pa = go(a, N, -.27, 0, ph, lambda f: PI, post=pt(a, 'R', (-.40, .09, .04), lambda f: 1, hand=(-1, .05, -.1), el=(-.5, .5, .3), n=(0, 0, 1))); Pj = go(j, N, .27, .05, lambda f: ph(f) + .5, lambda f: PI, post=lambda f, p: nod(p, .10 * math.sin(f * .25))); Y = smoothy(Pa)
    cam([(f, (.55 - .5 * f / N, Y[f - 1] - 3.0 + .4 * f / N, 1.35), (0, Y[f - 1], 1.38), 42) for f in (1, 18, 36, N)], dof=2.8)
def f23(N):   # the yorker: base of the stumps
    kings(N, -90, 75, near=(0, -7, 3)); w = Wicket(); hit = 13; z = V((.06, -7.95, GZ + .10)); q = ln((.35, .2, GZ + .95), z, hit) + [z + V((-.1, -1.6, .35)) * (f - hit) * .03 for f in range(hit + 1, N + 1)]; ball07(q, 1.4); w.hit(hit, N, .020, (1, 2)); cam([(1, (.85, -4.7, .62), (.05, -8, .50), 44), (N, (.60, -5.1, .52), (.02, -8, .58), 46)], dof=3.)
def f24(N):   # the semi-final's last over was his too
    D7.CROWD2 = 'aus'; D7.BOARDS = ('adssemi', ('DURBAN 2007', 'T20 WORLD CUP', 'INDIA v AUSTRALIA', 'KINGSMEAD', '22 SEPTEMBER', 'SEMI-FINAL')); kings(N, -90, 75, near=(0, 6, 4)); Wicket(); a = man07('au', True, True); K92.batter(a, N, ((1, 'stance'), (14, 'stance'), (22, 'lift'), (30, 'stance'), (N, 'lift')), x=-.45); b = man07('jog'); P = dash(b, N, .75, 13.5, .92, lambda f: 0); Y = smoothy(P); b.curl(1., 'R'); ball07([p['finger3-1.R'] + V((0, -.03, 0)) for p in P], 1.15)
    cam([(f, (.15 - .25 * f / N, Y[f - 1] + 3.1, 1.35), (.45, Y[f - 1] - .5, 1.35), 40) for f in list(range(1, N, 9)) + [N]], dof=4.)
def f25(N):   # ... and he won it
    D7.CROWD2 = 'aus'; D7.BOARDS = ('adssemi', ('DURBAN 2007', 'T20 WORLD CUP', 'INDIA v AUSTRALIA', 'KINGSMEAD', '22 SEPTEMBER', 'SEMI-FINAL')); kings(N, -90, 78, near=(0, 3, 4), cheer_=1.6); a = man07('au', True, True); hold_bat(a, 'R', False); go(a, N, -.95, -2.4, lambda f: f / 24 * .9, lambda f: -.35, post=lambda f, p: nod(p, .4)); b = man07('jog'); go(b, N, .25, 2.6, lambda f: f / 24 * 1.0, lambda f: 0, post=wave_arms(b, H_(1, 9), .30, .44)); cam([(1, (.75, 6.0, 1.05), (.05, 0, 1.55), 38), (N, (.45, 5.3, .95), (.05, 0, 1.70), 38)], dof=3.2)
def f26(N):   # "if we lose ..."
    kings(N, 90, 75, near=(0, 0, 4), wk=True, key=.9); a, j = man07('dho'), man07('jog', cap_=True); go(a, N, -.06, -.42, None, lambda f: PI - .05, post=lambda f, p: pt(a, 'R', (-.02, -.38, -.16 + .05 * math.sin(f * .32)), H_(4, 16), hand=(.1, -1, .25), n=(1, 0, 0))(f, lean(p, .06))); go(j, N, .03, .52, None, lambda f: .08, post=lambda f, p: nod(hips(j)(f, p), .16 + .08 * math.sin(f * .22)))
    cam([(1, (.34, -2.85, 1.42), (-.02, .1, 1.42), 44), (N, (.16, -2.3, 1.46), (-.03, .1, 1.46), 46)], dof=2.3)
def f27(N):   # "... the blame is mine": Joginder goes off to bowl, his captain watches
    kings(N, 90, 75, near=(0, 0, 4), wk=True, key=.9); a, j = man07('dho'), man07('jog'); go(a, N, -.25, -.4, None, lambda f: PI + .12, post=lambda f, p: nod(hips(a)(f, p), .05)); P = go(j, N, .36, .9, lambda f: f / 24 * .95, lambda f: PI - .02, post=lambda f, p: nod(p, -.04)); j.curl(1., 'R'); ball07([p['finger3-1.R'] + V((0, 0, -.03)) for p in P], 1.15)
    cam([(1, (.34, -2.95, 1.32), (.02, .3, 1.38), 42), (N, (.20, -2.55, 1.38), (.06, .3, 1.42), 43)], dof=3.)
def cv(N):   # the cover: Joginder, ball in hand, under the lights
    kings(N, 90, 85, near=(0, 0, 4), flags=7); a = man07('jog'); P = go(a, N + 40, 0, 0, None, lambda f: PI + .06, post=lambda f, p: pt(a, 'R', (-.16, .02, -.44), lambda f: 1, hand=(-.1, -.2, -1), el=(-1, .6, -.2), n=(1, 0, 0))(f, p)); a.curl(1., 'R'); ball07([p['finger3-1.R'] + V((0, -.02, -.045)) for p in P], 1.25); cam([(1, (.40, -2.75, .85), (.0, 0, 1.42), 36), (40, (.40, -2.75, .85), (.0, 0, 1.42), 36)], shake=0)
if __name__ == '__main__': main(T, globals())
