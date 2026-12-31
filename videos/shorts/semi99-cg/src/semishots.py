"""python semishots.py <shot> [--frames 1,20] [--w 720] [--spp 16] [--out dir]"""
from edg99 import *
from semitable import SHOTS as T
RT2 = lambda: mat('tr2', (1., .03, .02), .35, emit=.5)
KL, DO = dict(who='klu', bat_=True), dict(who='don', bat_=True)
def runbat(a): hold_bat(a, 'R', False); return a
def d01(N):   # TEASE: four balls, one run
    edg(N, near=(0, -6, 3), ends=(-1,), key=BACK); Wicket(); a = man99(**KL); batterL(a, N, ((1, 'stance'), (16, 'stance'), (24, 'lift'), (32, 'stance'), (N - 8, 'stance'), (N, 'lift'))); face(a, 1, browdn=.7); blink(a, 14)
    rtitle('4 BALLS', 4, (.95, -13.6, GZ + 5.7), 1.15, RT2()); rtitle('1 RUN', 32, (.85, -13.4, GZ + 4.05), 1.6, YT()); cam([(1, (-.5, -3.0, 1.0), (.1, -7.4, 1.55), 38), (N, (-.3, -2.5, .9), (.1, -7.4, 1.85), 36)])
def d02(N):   # one batsman runs, the other does not move
    edg(N, near=(0, 6, 3)); stumps(0, 8, GZ + .012); d = man99(**DO); d.curl(.9, 'R'); Pd = go(d, N, .62, 6.7, None, lambda f: .12, post=lambda f, p: turnhead(p, -.75 + .10 * math.sin(f * .2))); dropbat(Pd, N, N); face(d, 1, open=.45, browup=.7); blink(d, 26)
    k = man99('klu', True, False); runbat(k); dash(k, N, -.75, -1.0, .92, lambda f: PI); cam([(1, (.25, 1.2, 1.05), (-.05, 6.7, 1.45), 36), (N, (.30, 2.6, 1.25), (.20, 6.7, 1.62), 40)])
def keeper_break(N, hit, slow=.02, who='gil', rx=0.):
    """ball rolls along the pitch to the keeper, who takes it and breaks the wicket"""
    w = Wicket(); g = man99(who, False, True, cap_=True); c0, c1 = V((.0, -8.42, GZ + .34)), V((.0, -8.10, GZ + .66)); at = lambda f: c0.lerp(c1, smooth((f - hit + 6) / 6)) + V((0, -.22, .52)) * smooth((f - hit - 3) / 9)
    def post(f, p):
        lunge(p, .75, 'L'); lean(p, .80 - .55 * smooth((f - hit - 4) / 12), arms=.1); nod(p, -.35)
        for sd, s in (('L', 1), ('R', -1)): p = world_reach(g, sd, lambda f, s=s: at(f) + V((-s * .060, -.115, 0)), hand=(V((0, -1, -.1)).normalized(), V((-s, 0, 0))))(f, p)
        return p
    P = go(g, N, rx, -8.95, None, lambda f: PI, post=post); face(g, 1, browdn=.6, open=.4); face(g, hit, open=.4); face(g, hit + 8, open=1., smile=.9, browdn=0); t0 = hit - 6; q = []
    for f in range(1, N + 1): q.append(at(f) if f >= t0 else V((.05 * (t0 - f) / t0, at(t0).y + .30 * (t0 - f), GZ + .06 + max(0, .28 * (1 - (t0 - f) / 3)))))
    o = whiteball(1.6); path_ball(o, q); trail(q[:t0] + [q[t0 - 1]] * (N - t0), N, (1, .5, .06), r=.014, tail=1.5); w.hit(hit, N, slow, ()); spark(V((0, -8, GZ + .72)), hit, 24); return P
def d03(N):   # the most painful run-out
    edg(N, near=(0, -7, 3), ends=(-1,), key=BACK); keeper_break(N, 24, .016); rtitle('RUN OUT!', 32, (-.75, -13.4, GZ + 4.2), 1.15, RT2()); cam([(1, (1.0, -4.9, .45), (0, -8.2, .75), 40), (N, (.5, -5.0, .6), (0, -8.2, 1.15), 40)])
def d04(N):   # why did he not run?
    edg(N, near=(0, 0, 3), strip=False); d = man99(**DO); P = go(d, N, .10, .4, None, lambda f: -.30 + .15 * f / N, post=shake(.22, .30)); face(d, 1, browup=.7, open=.2); blink(d, 18); blink(d, 40); h = P[0]['head']; title('?', 16, (.0, 5, GZ + 4.0), 1.9, YT(), 1.6, 4); cam([(1, (.15, -2.6, 1.6), (.06, 0, h.z - .04), 44), (N, (.0, -2.9, 1.5), (.06, 0, h.z + .16), 44)])
def d05(N):   # Edgbaston, 17 June 1999
    edg(N, near=(0, -6, 6), cols=48, grass=12000, wk=True); Wicket(); a = man99('sa1', True, False); batter(a, N, ((1, 'stance'), (N, 'stance'))); b = man99('fle', face_=False); runner(b, N, .5, 9.5, travel=.3, speed=.5)
    for x, y in ((-3.5, 2), (3.8, 0), (-4.2, -5), (2.4, 9)): f = man99(('wau', 'leh', 'war', 'wau')[int(abs(x * 2)) % 4], face_=False, cap_=True); place(f, x, y, yaw=math.atan2(-x, y + 8) + 0); act(f, N, '113_21', abs(x), speed=.5)
    flagpole('aus', 1.9, N, -4.6, 6, 4.4); flagpole('rsa', 1.9, N, 2.6, 6, 4.4); title('17 JUNE 1999', 5, (0, 9.7, GZ + 11.0), 1.32, YT(), 1.6); title('EDGBASTON', 36, (0, 9.6, GZ + 9.2), 1.45, WT(), 1.6); title('SEMI-FINAL', 56, (0, 9.4, GZ + 7.7), 1.35, YT(), 1.6); cam([(1, (4.2, -17.0, 7.6), (0, 4, 4.4), 33), (N, (.4, -14.6, 3.4), (0, 4, 5.6), 34)])
def bowled(N, hit, who, pts, x=-.50):
    w = Wicket(); a = man99(who, True); up = ((-.22, -.18, 1.42), (-.35, .30, .90)); batter(a, N, ((1, 'lift'), (6, up), (hit + 3, 'block'), (N, 'block')), x=x, base=((1, 7.4), (10, 8.0), (N, 8.1)), look=((1, 1.), (hit, 1.), (hit + 12, -.7))); face(a, 1, browdn=.4); face(a, hit + 2, browdn=0); face(a, hit + 8, open=.7, browup=.9)
    Z = pts[-1]; q = pts + [Z + V((-.35, -1.8, .5)) * ((f - hit) * .02) for f in range(hit + 1, N + 1)]; o = whiteball(1.6); path_ball(o, q); trail(pts + [Z] * (N - hit), N, (1, .5, .06), r=.016, tail=6.); w.hit(hit, N, .017, (2,)); spark(Z, hit, 20); return a
def d06(N):   # Australia 213 all out
    edg(N, near=(0, -8, 3), grass=7000, ends=(1,), rows=5); hit = 12; bowled(N, hit, 'leh', [V((.09 + .42 * (1 - u) ** 2, -7.98 + 5.0 * (1 - u), GZ + .52 - .34 * (1 - u) + .3 * (1 - u) ** 2)) for u in [f / hit for f in range(1, hit + 1)]])
    title('213', 18, (-1.0, 6, GZ + 5.3), 1.7, YT(), 1.6, 4); title('ALL OUT', 34, (-1.0, 5.9, GZ + 3.95), 1.05, WT(), 1.4, 4); cam([(1, (1.7, -10.8, 1.0), (.0, -7.4, 1.05), 42), (N, (.8, -11.4, .8), (-.05, -7.5, 1.45), 40)])
def d07(N):   # South Africa need 214
    edg(N, near=(0, -3, 3), strip=False, rows=5); zc = board99([(1, None, 'SOUTH AFRICA', 0, .72, .38, 'w'), (3, None, 'TARGET', 0, .22, .36, 'w'), (24, None, '214', 0, -.85, 1.15, 'y')]); cam([(1, (1.6, -9.4, 1.5), (0, -.4, zc + .1), 40), (N, (-.1, -8.3, 1.9), (0, -.4, zc + .2), 40)])
def d08(N):   # Warne's spin
    edg(N, near=(0, -6, 3), ends=(-1,), key=BACK, grass=7000); hit = 17; A0, B0, Z = V((.30, -1.6, GZ + 1.75)), V((-.42, -6.25, GZ + .06)), V((.09, -7.98, GZ + .52)); n1 = 11; pts = []
    for f in range(1, hit + 1):
        if f <= n1: u = f / n1; p = A0.lerp(B0, u); p.z = A0.z + (B0.z - A0.z) * u + .35 * math.sin(PI * u); p.x += -.16 * math.sin(PI * u)
        else: u = (f - n1) / (hit - n1); p = B0.lerp(Z, u); p.z += .06 * math.sin(PI * u)
        pts.append(p)
    bowled(N, hit, 'gib', pts, x=-.92); rtitle('WARNE', 3, (-1.0, -13.6, GZ + 5.5), 1.2, YT()); rtitle('4 WICKETS', 28, (-.95, -13.4, GZ + 4.25), .82, WT()); cam([(1, (.75, -2.4, 1.35), (-.12, -7.4, 1.55), 37), (N, (.6, -2.8, 1.0), (-.12, -7.4, 1.65), 37)])
def d09(N):   # RE-HOOK: Klusener
    edg(N, near=(0, 1, 4), strip=False); a = runbat(man99(**KL)); P = go(a, N, 0, 3.2, lambda f: f / 24 * .95, post=lambda f, p: nod(lean(p, -.04), -.05)); face(a, 1, browdn=.7); y0, y1 = P[0]['root'].y, P[-1]['root'].y
    title('KLUSENER', 6, (0, 8.5, GZ + 5.7), 1.22, YT(), 1.6, 4); cam([(1, (.5, y0 - 3.0, .85), (0, y0, 1.75), 40), (N, (.05, y1 - 3.5, .75), (0, y1, 2.0), 38)])
def d10(N):   # last over, nine to win, last wicket
    edg(N, near=(0, 5, 4)); a = man99('fle'); R0 = 42; P = bowlR(a, [(-1.25 + 1.25 * min(f, R0) / R0) + max(0, f - R0) * .022 for f in range(1, N + 1)], -.75, 5.4); o = whiteball(1.5); holdball(o, P, 'R', (0, -.03, .02), R0); r0 = P[R0 - 1]['finger3-1.R']; face(a, 1, browdn=.7, open=.4)
    for f in range(R0 + 1, N + 1): o.location = r0 + V((.02, -.42, -.035)) * (f - R0); o.keyframe_insert('location', frame=f)
    linear(o); Y = [p['root'].y for p in P]; t = [title('LAST OVER', 3, (0, 6, GZ + 5.0), .92, WT(), 1.5, 4), title('9 RUNS', 21, (0, 5.9, GZ + 3.85), 1.05, YT(), 1.5, 4), title('1 WICKET', 38, (0, 5.8, GZ + 2.95), .72, RT2(), 1.4, 4)]; ride(t, N, lambda f: (-1.05, Y[f - 1] - .5, 0)); cam([(f, (.35 - .3 * f / N, Y[f - 1] - 4.4, .9), (-.5, Y[f - 1], 2.0), 36) for f in list(range(1, N, 6)) + [N]])
def lhshot(N, hit, v, cam_, kind='four', slow=1., sides=(1,), key_=-1.2, t=(), bt=None, k=.8):
    edg(N, near=(0, -8, 4), ends=(), sides=sides, key=(.85, .1, key_), grass=7000, rows=5); Wicket(); a = man99(**KL); P = strokeL(a, N, hit, kind, k); c = P[hit - 1]['bat'] + V((-.02, .03, -.10)); face(a, 1, browdn=.7); face(a, hit + 2, open=.5, browdn=.6); o = whiteball(1.5)
    q = [c + V((-.10, 1, 0)) * (hit - f) * .42 * slow + V((0, 0, .02 * (hit - f))) for f in range(1, hit + 1)] + [c + V(v) * ((f - hit) / 24 * slow) - V((0, 0, 4.9 * ((f - hit) / 24 * slow) ** 2)) for f in range(hit + 1, N + 1)]; q = [V((p.x, p.y, max(p.z, GZ + .06))) for p in q]; flying(o, q); spark(c, hit); cam(cam_); return a, P, q, c
def stitle(s, f, loc, size, m, rz):
    t = title(s, f, (0, 0, 0), size, m, 1., 3); e = link(bpy.data.objects.new('e', None)); e.location = loc; e.rotation_euler.z = rz; t.parent = e
def d11(N):   # first ball: four
    lhshot(N, 9, (-7.5, 6, .5), [(1, (-4.3, -5.8, .85), (.25, -7.0, 1.45), 40), (N, (-3.9, -5.6, .8), (.1, -6.95, 1.75), 40)]); stitle('4', 11, (3.2, -7.1, GZ + 2.75), 1.45, YT(), -PI / 2 + .12)
def d12(N):   # second ball: four
    lhshot(N, 8, (-3, 9, .8), [(1, (-3.4, -4.2, .55), (.2, -7.0, 1.25), 38), (N, (-3.0, -3.7, .5), (.1, -6.9, 1.70), 36)]); stitle('4', 10, (3.0, -8.9, GZ + 2.75), 1.5, YT(), -PI / 2 - .75)
def d13(N):   # scores level
    edg(N, near=(0, -3, 3), strip=False, rows=5); zc = board99([(1, None, 'AUS', -1.08, .55, .40, 'w'), (1, None, '213', .55, .48, .62, 'w'), (1, None, 'SA', -1.18, -.12, .40, 'w'), (1, 8, '209-9', .55, -.18, .62, 'y'), (8, None, '213-9', .55, -.18, .62, 'g'), (28, None, '4 BALLS', -.80, -.92, .33, 'w'), (42, None, '1 RUN', .85, -.96, .46, 'r')]); cam([(1, (-1.4, -9.3, 1.6), (0, -.4, zc + .1), 40), (N, (.1, -8.2, 1.95), (0, -.4, zc + .15), 40)])
def d14(N):   # fourth ball: mis-hit
    lhshot(N, 8, (-.5, 3.6, .3), [(1, (-3.3, -4.4, .75), (.2, -7.0, 1.15), 40), (N, (-2.9, -4.0, .55), (.0, -6.6, .95), 38)], kind='block', k=.7)
def d15(N):   # Klusener runs
    edg(N, near=(0, -2, 3), ends=(-1,), key=BACK); a = runbat(man99(**KL)); P = dash(a, N, .55, -5.2, 1.0, lambda f: PI, post=lambda f, p: lean(p, .10)); face(a, 1, browdn=.7, open=.9); cam([(f, (-.15, P[f - 1]['root'].y + 3.3, .75), (.45, P[f - 1]['root'].y, 1.40), 38) for f in (1, 6, 12, N)])
def d16(N):   # Donald stays, his bat slips
    edg(N, near=(0, 6, 3)); stumps(0, 8, GZ + .012); d = man99(**DO); fd = 28; P = go(d, N, .55, 6.6, None, lambda f: .10, post=lambda f, p: nod(turnhead(p, -.85 + 1.1 * smooth((f - 16) / 8)), .28 * smooth((f - fd) / 6))); d.curl(.7, 'R'); dropbat(P, fd, N, 'R', (-.12, -.30), .9); face(d, 1, open=.3, browup=.6); face(d, 16, open=.3); face(d, 24, open=.9, browup=1.)
    k = man99('klu', True, False); runbat(k); dash(k, N, -.70, 5.2, .80, lambda f: PI, w=lambda f: 1 - .75 * smooth((f - 22) / 16)); cam([(1, (1.25, 3.1, .95), (.35, 6.6, 1.35), 40), (N, (1.05, 3.4, .75), (.30, 6.6, 1.15), 40)])
def d17(N):   # run out
    edg(N, near=(0, -8, 3), ends=(1,), rows=5); keeper_break(N, 12, .02); d = man99('don', True, True, True); dash(d, N, -.75, 1.6, .85, lambda f: 0); face(d, 1, open=.9, browup=.8); title('RUN OUT!', 15, (-1.75, 5, GZ + 4.6), 1.0, RT2(), 1.4, 4); cam([(1, (1.5, -11.6, 1.35), (-.05, -7.6, .85), 38), (N, (1.0, -12.0, 1.2), (-.05, -7.4, 1.30), 38)])
def d18(N):   # match tied
    edg(N, near=(0, -3, 3), strip=False, rows=5); zc = board99([(1, None, 'AUS', -1.0, .60, .42, 'w'), (1, None, '213', .65, .52, .70, 'w'), (1, None, 'SA', -1.1, -.14, .42, 'w'), (1, None, '213', .65, -.22, .70, 'w'), (4, None, 'MATCH TIED', 0, -.98, .46, 'r')]); cam([(1, (.5, -9.0, 1.8), (0, -.4, zc + .1), 40), (N, (.1, -8.2, 1.95), (0, -.4, zc + .15), 40)])
def d19(N):   # Australia are in the final
    edg(N, near=(0, 0, 4), strip=False); 
    for i, (w, x, y, t) in enumerate((('fle', 0, 3.0, .72), ('gil', -.95, 4.2, .74), ('wau', .95, 4.4, .72), ('war', -1.9, 5.6, .74), ('leh', 1.9, 5.5, .72))): b = man99(w, cap_=i in (1, 2)); dash(b, N, x, y, t, lambda f, x=x: -x * .06, post=wave_arms(b, lambda f: 1, .30, .42)); face(b, 1, smile=1, open=.9)
    title('FINAL!', 7, (0, 7, GZ + 5.0), 1.35, YT(), 1.5, 4); cam([(1, (.6, -1.6, .8), (0, 3.4, 1.9), 38), (N, (.0, -3.0, .9), (0, 2.6, 2.1), 38)])
def d20(N):   # higher in the Super Six table
    edg(N, near=(0, -3, 3), strip=False, rows=5); zc = board99([(1, None, 'SUPER SIX', 0, .74, .42, 'y'), (1, None, 'PTS', 1.28, .40, .19, 'w'), (3, None, '2', -1.42, -.08, .42, 'w'), (3, None, 'AUSTRALIA', -.22, -.06, .33, 'g'), (3, None, '6', 1.28, -.08, .42, 'g'), (10, None, '3', -1.42, -.72, .42, 'w'), (10, None, 'SOUTH AFRICA', -.13, -.68, .29, 'r'), (10, None, '6', 1.28, -.72, .42, 'r')]); cam([(1, (1.1, -9.3, 1.7), (0, -.4, zc + .1), 40), (N, (.0, -8.2, 1.95), (0, -.4, zc + .15), 40)])
def d21(N):   # ANSWER: so why?
    edg(N, near=(0, 0, 3), strip=False); d = man99('don', True, True, False); P = go(d, N, .0, .4, None, lambda f: .22, post=lambda f, p: nod(p, .34 - .40 * smooth((f - 6) / 14))); face(d, 1, browup=.9, open=.1); blink(d, 10); h = P[0]['head']; title('KYUN?', 6, (0, 5, GZ + 4.0), 1.15, YT(), 1.5, 4); cam([(1, (-.35, -2.9, 1.5), (0, 0, h.z + .10), 44), (N, (-.1, -2.5, 1.55), (0, 0, h.z + .08), 44)])
def d22(N):   # one ball earlier he had gone too soon
    edg(N, near=(0, 4, 4)); stumps(0, 8, GZ + .012); d = runbat(man99(**DO)); st_ = lambda f: 1 - .9 * smooth((f - 38) / 8); P = dash(d, N, .45, 7.4, .82, lambda f: 0, w=st_, post=lambda f, p: turnhead(p, -.55 * smooth((f - 34) / 8))); face(d, 1, browdn=.4, open=.5); face(d, 36, open=.5); face(d, 44, open=1., browup=1., browdn=0); Y = [p['root'].y for p in P]
    t = [title('1 BALL', 6, (0, 6, GZ + 4.75), 1.15, YT(), 1.5, 4), title('BEFORE', 14, (0, 5.9, GZ + 3.65), .95, WT(), 1.4, 4)]; ride(t, N, lambda f: (0, Y[f - 1] - .5, 0)); cam([(f, (-.7 + .5 * f / N, Y[f - 1] - 4.0, .85), (.15, Y[f - 1], 1.85), 38) for f in list(range(1, N, 6)) + [N]])
def d23(N):   # and was nearly run out: the throw misses
    edg(N, near=(0, 7, 3), ends=(), sides=(-1,), key=(.85, .1, 1.2), grass=9000); stumps(0, 8, GZ + .012); d = man99(**DO); runbat(d); P = dash(d, N, -.95, 5.4, .46, lambda f: PI, post=lambda f, p: lunge(lean(p, .30 * smooth((f - 18) / 8)), .5 * smooth((f - 20) / 8), 'L'), w=lambda f: 1 - .6 * smooth((f - 26) / 10)); face(d, 1, open=.9, browup=.8); o = whiteball(1.7); f1 = 21
    q = [V((-.02, 8.16, GZ + .74)) + V((.03, -.36, .012)) * (f1 - f) if f <= f1 else V((-.02, 8.16, GZ + .74)) + V((-.03, .36, -.02)) * (f - f1) for f in range(1, N + 1)]; q = [p + V((.10, 0, 0)) for p in q]; flying(o, q); stitle('MISS!', 25, (-3.4, 7.3, GZ + 3.0), 1.15, WT(), PI / 2); cam([(1, (4.7, 6.0, .85), (-.4, 6.65, 1.15), 32), (N, (4.4, 6.9, .8), (-.4, 7.5, 1.55), 33)])
def d24(N):   # this time his eyes were on the ball
    edg(N, near=(0, 4, 3), grass=11000); stumps(0, 8, GZ + .012); d = man99(**DO); d.curl(.9, 'R'); q = [V((-.95 + .75 * f / N, 3.0 + 1.6 * f / N, GZ + .075)) for f in range(1, N + 1)]; Pd = go(d, N, .55, 7.0, None, lambda f: .10, post=lambda f, p: nod(turnhead(p, -.55 + .18 * f / N), .22)); dropbat(Pd, N, N); face(d, 1, browup=.4, open=.35); o = whiteball(1.9); flying(o, q); title('NAZAR', 8, (0, 9, GZ + 5.2), 1.0, YT(), 1.5, 4); title('GEND PAR', 20, (0, 8.9, GZ + 4.15), .92, WT(), 1.4, 4); cam([(1, (-.75, 1.2, .38), (-.05, 5.6, 1.35), 34), (N, (-.35, 2.0, .42), (.10, 6.2, 1.75), 34)])
def d25(N):   # the noise swallowed the call
    edg(N, near=(0, -1, 3), ends=(-1,), key=BACK, rows=9); a = runbat(man99(**KL)); P = dash(a, N, .35, -3.6, .62, lambda f: PI); face(a, 1, browdn=.6); [face(a, f, open=1.3 if i % 2 else .3) for i, f in enumerate(range(3, N, 5))]; Y = [p['root'].y for p in P]
    t = [rtitle('BHAAGO!', 5, (.45, -5.5, GZ + 3.95), .76, YT()), rtitle('SHOR!', 20, (.45, -5.4, GZ + 4.85), .98, RT2())]
    e = link(bpy.data.objects.new('ride', None)); [(setattr(e, 'location', (0, Y[f - 1] + 1.6, 0)), e.keyframe_insert('location', frame=f)) for f in range(1, N + 1)]; linear(e); [setattr(q.parent, 'parent', e) for q in t]; cam([(f, (-.25, Y[f - 1] + 3.0, 1.15), (.12, Y[f - 1], 1.95), 38) for f in list(range(1, N, 6)) + [N]])
def d26(N):   # the dream is over
    edg(N, near=(0, 0, 3), grass=11000); b = bat(); b.location = (-.30, .1, GZ + .05); b.rotation_euler = (PI / 2, 0, 1.0); d = man99('don', True, False, False); go(d, N, .25, 2.2, lambda f: f / 24 * .62, lambda f: PI, post=lambda f, p: nod(lean(p, .12), .45)); title('213 - 213', 8, (0, 9, GZ + 5.3), 1.15, WT(), 1.5, 4); title('SAPNA KHATAM', 30, (0, 8.9, GZ + 4.2), .78, RT2(), 1.4, 4); cam([(1, (-.15, -2.4, .42), (.0, 2.4, 1.10), 36), (N, (-.05, -2.8, .55), (.05, 2.6, 1.75), 36)])
def d27(N):   # PUSH: the last ball rolled along the ground
    edg(N, near=(0, 1, 5), grass=9000, wk=True); b = L83.man('o1', col=GOLD); c_ = L83.man('o2', False, col=GOLD); hit = 34; k = lambda f: smooth((f - 10) / 20) * (1 - .8 * smooth((f - 52) / 24)); sw_ = lambda f: curve([(1, -.1), (18, .55), (hit, -.42), (hit + 14, -.75)], f)
    def roll(f, p): q = k(f); lunge(p, q, 'L'); lean(p, .72 * q, arms=.1); W, P = b.fk(*p); return b.reach(*p, 'R', P['upperarm01.R'] + V((-.04, sw_(f), -.62)), elbow=V((-1, .3, -.3)), hand=(V((0, -.2, -1)).normalized(), V((0, -1, 0))), w=smooth((f - 2) / 8) * (1 - smooth((f - 56) / 14)))
    P = go(b, N, -.45, 5.6, None, post=roll); face(b, 1, browdn=.5); go(c_, N, -1.75, 7.2, None, lambda f: .35, post=give(c_, 'R', (-.05, -.42, -.10), lambda f: smooth(f / 8) * (1 - smooth((f - 30) / 10)))); face(c_, 1, browdn=.6); r0 = P[hit - 1]['finger3-1.R']; o = rball(1.8); e = V((-.05, -5.2, GZ + .08)); q = []
    for f in range(1, N + 1):
        if f <= hit: q.append(P[f - 1]['finger3-1.R'] + V((0, -.03, -.03)))
        else: g_ = r0.lerp(e, (f - hit) / (N - hit)); g_.z = max(GZ + .08, r0.z - .05 * (f - hit)); q.append(g_)
    path_ball(o, q, spin=.35); trail([q[hit]] * hit + q[hit:], N, (1, .5, .06), r=.014, tail=1.6); title('NEXT VIDEO', 66, (-.1, 12, GZ + 6.3), 1.1, WT(), 1.4, 4); title('LAST BALL', 80, (-.1, 11.8, GZ + 4.9), 1.3, RT2(), 1.4, 4); K_ = []
    for f in list(range(1, N, 4)) + [N]: u = smooth((f - 20) / 26); g_ = q[f - 1]; K_.append((f, (1.0 * (1 - u) + .28 * u, (1.9) * (1 - u) + (g_.y - 2.5) * u, .75 * (1 - u) + .42 * u), (-.45 * (1 - u) + (g_.x + .05) * u, 5.6 * (1 - u) + (g_.y + 2.5) * u, 1.10 * (1 - u) + (.85 + .45 * smooth((f - 50) / 30)) * u), 38))
    cam(K_)
def cv(N):
    edg(2, near=(0, 6, 3)); stumps(0, 8, GZ + .012); d = man99(**DO); P = go(d, 12, .25, 6.6, None, lambda f: .06, post=lambda f, p: nod(p, .05)); face(d, 1, open=.8, browup=1.); bpy.context.scene.frame_set(1); b = bat(); b.location = (-.42, 5.75, GZ + .32); b.rotation_euler = (.9, .15, .7); h = P[0]['head']; title('1 RUN', 1, (.05, 11, GZ + 5.75), 1.5, YT()); title('4 BALLS', 1, (.05, 10.9, GZ + 4.55), .95, WT()); cam([(1, (-.15, 2.9, .85), (.08, 6.6, 1.72), 38)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()
