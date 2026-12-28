"""python mshots.py <shot> [--frames 1,20] [--w 720] [--spp 16] [--out dir]"""
from kit86 import *
from mtable import SHOTS as T
def plinth(x, y, h=.95, w=.62): box('ped', (x, y, GZ + h / 2), (w, w, h), mat('ped', (.015, .03, .10), .25, coat=.5), .02); return GZ + h
def m01(N):   # TEASE: the fist (slow motion, in profile)
    noon(N, near=(0, 0, 3), grass=9000); hit = 38; a, k, Pa, Pk, c, dr = leap(N, hit, 27, .30, 0, -PI / 2, up=.58, gap=.60); face(a, 1, open=.3, browdn=.4); face(k, 1, open=.4, browup=.3); o = ball(); b0 = c + V((1.0, .1, 1.7)); path_ball(o, [b0.lerp(c, f / hit) + V((0, 0, .25 * math.sin(PI * f / hit))) for f in range(1, hit + 1)] + [c + V((-1, 0, .25)) * .055 * i - V((0, 0, .0006 * i * i)) for i in range(1, N - hit + 1)], .12); spark(c, hit, 26)
    cam([(1, (-.35, -4.6, 1.0), (-.05, 0, 1.75), 40), (hit, (-.10, -3.1, 1.45), (-.05, 0, c.z - .20), 42), (N, (-.25, -3.5, 1.35), (-.25, 0, c.z - .15), 42)])
def whistle(r, w1, side='L'):
    """whistle to the mouth, then the arm shoots out"""
    def g(f, p):
        W, P = r.fk(*p); p = r.reach(*p, 'R', P['head'] + V((-.075, -.17, -.165)), elbow=V((-1, -.4, -.8)), hand=(V((.5, -.1, .9)).normalized(), V((0, 1, 0))), w=1 - smooth((f - w1) / 7)); W, P = r.fk(*p); return r.reach(*p, side, P[f'upperarm01.{side}'] + V((.30, -.42, .06)), elbow=V((1, .2, -.3)), hand=(V((.6, -.8, .1)).normalized(), V((0, 0, -1))), w=smooth((f - w1) / 7))
    return g
def m02(N):   # the referee gives it
    noon(N, near=(0, 0, 3)); r = man06('r8'); P = go(r, N, 0, 0, None, post=whistle(r, 12)); r.curl(.6, 'R'); face(r, 1, browdn=.4); h = P[0]['head']; title('GOAL!', 22, (.15, 4.6, GZ + 4.4), 1.15, YT(), 1.6, 4); cam([(1, (-.5, -2.7, 1.5), (.02, 0, h.z - .02), 42), (N, (-.15, -3.3, 1.4), (.08, 0, h.z + .22), 42)])
def m03(N):   # what did he say?
    noon(N, near=(0, 0, 3)); a = man06('dm'); wv = wave_arms(a, lambda f: smooth((f - 2) / 10) * (1 - smooth((f - 40) / 10)), .34, .40); P = dash(a, N, 0, 4.2, .62, w=lambda f: 1 - .9 * smooth((f - 36) / 14), post=lambda f, p: turnhead(wv(f, p), .75 * smooth((f - 10) / 7) * (1 - smooth((f - 26) / 8)))); face(a, 1, smile=.8, open=.6); face(a, 40, smile=.6, open=.4); [face(a, f, open=.8 if i % 2 == 0 else .15) for i, f in enumerate(range(44, N, 4))]
    for w, x, y in (('a1', -1.5, 6.4), ('a2', 1.45, 6.9)): b = man06(w, False); go(b, N, x, y, None, lambda f, x=x: -x * .15)
    e = P[-1]['head']; title('?', 38, (.05, e.y + 4.6, GZ + 4.35), 2.3, YT(), 1.8, 5); y0 = P[0]['root'].y; cam([(1, (.6, y0 - 4.6, 1.2), (0, y0, 1.5), 40), (N, (.12, e.y - 3.2, 1.35), (.02, e.y, e.z + .28), 40)])
def m04(N):   # Mexico City, 22 June 1986
    noon(N, near=(0, -3, 6), goal_=True, grass=12000, rows=11)
    for i, (w, x, y, yw) in enumerate((('dm', -.9, -1.2, .5), ('e2', 1.0, .4, -.5), ('e3', 2.6, 3.0, -.4), ('a1', -2.7, 2.2, .5))): b = man06(w, False); go(b, N, x, y, lambda f: f / 24 * .55, lambda f, yw=yw: yw)
    flagpole('arg', 2.1, N, -3.9, 5.2, 3.7); flagpole('eng', 2.1, N, 1.8, 5.2, 3.7); title('22 JUNE 1986', 4, (0, 8.6, GZ + 9.3), 1.0, YT(), 1.6); title('MEXICO CITY', 48, (0, 8.4, GZ + 7.8), 1.05, WT(), 1.6); title('QUARTER-FINAL', 102, (0, 8.2, GZ + 6.6), .80, RT(), 1.6); cam([(1, (3.6, -10.6, 6.0), (0, 4, 3.9), 32), (N, (.3, -12.2, 3.3), (0, 4, 4.7), 33)])
def m05(N):   # 0-0 before more than a hundred thousand
    noon(N, near=(0, -3, 3), cols=30, rows=10); zc = board86([(1, '0 - 0')], [(1, "45'")] + [(6 + i * 7, f"{46 + i}'") for i in range(5)]); title('114,580 FANS', 8, (0, -.2, GZ + 3.80), .42, YT(), 1.2); cam([(1, (1.3, -9.0, 1.8), (0, -.4, zc + .45), 40), (N, (-.1, -7.3, 2.0), (0, -.4, zc + .40), 40)])
def m06(N):   # 51': the clearance goes the wrong way
    noon(N, near=(0, 1, 4), goal_=True, grass=10000); hit = 42; e = man06('e1'); place(e, 0, 0, yaw=0); t0 = 1.2; P = act(e, 120, '10_02', t0); k, sd, tp, d, _ = S.strike(P, first=20); e.arm.animation_data_clear(); t0 += (k + 1 - hit) / 24; P = act(e, N, '10_02', t0); k, sd, tp, d, pts = S.strike(P, first=26); at = V((.55, 1.7, 0)); off = V((at.x - tp.x, at.y - tp.y, 0)); e.arm.location += off; c = V((at.x, at.y - .05, tp.z + .05)); print('KICK', k, c)
    o = ball(); far = V((-.5, 7.7, GZ + 2.7)); n = N - k; q = [V((-2.6, .2, GZ + .11)).lerp(c, f / k) + V((0, 0, .15 * abs(math.sin(PI * 2 * f / k)))) for f in range(1, k + 1)] + arc(c, far, n + 6, 2.1)[:n]; path_ball(o, q); trail([q[k]] * k + q[k:], N, (1, .5, .06), r=.022, tail=1.6)
    g = man06('sh', False); go(g, N, .1, 8.4, None); m = man06('dm', False); dash(m, N, -2.0, -.3, .62, lambda f: PI - .22, w=lambda f: smooth((f - 20) / 14) * (1 - smooth((f - 82) / 12))); face(e, 1, browdn=.4); title("51'", 4, (-1.9, 9.6, GZ + 4.7), 1.5, YT(), 1.6); cam([(1, (.9, -4.4, 1.2), (0, 2, 1.6), 38), (hit, (.6, -4.0, 1.1), (-.05, 2.2, 1.75), 38), (N, (-.1, -4.6, 1.0), (-.35, 4, 2.75), 36)])
def m07(N):   # twenty centimetres
    noon(N, near=(0, 0, 3)); a, k = man06('dm'), man06('sh'); Pa = go(a, N, -.44, 0, None, lambda f: .12, post=lambda f, p: turnhead(nod(p, -.12 * smooth((f - 26) / 10)), .55 * smooth((f - 26) / 10))); Pk = go(k, N, .42, .05, None, lambda f: -.12, post=lambda f, p: turnhead(nod(p, .14 * smooth((f - 34) / 10)), -.5 * smooth((f - 34) / 10))); face(a, 1, browdn=.5); face(k, 1, browdn=.3); blink(a, 20); blink(k, 28)
    za, zk = Pa[0]['head'].z + top(a) + .01, Pk[0]['head'].z + top(k) + .01; print('HEIGHTS', za - GZ, zk - GZ); L = mat('ln', (1, .62, .04), .4, emit=1.4)
    for z in (za, zk):
        o = box('ln', (0, 0, z), (1.9, .012, .014), L, .002)
        for f, s in ((1, 0), (35, 0), (44, 1)): o.scale.x = s; o.keyframe_insert('scale', frame=f)
    title('20 CM', 50, (0, .5, max(za, zk) + .20), .36, YT(), 1.2, 4); cam([(1, (.4, -3.9, 1.2), (0, 0, 1.35), 40), (N, (.05, -3.3, 1.35), (0, 0, 1.62), 40)])
def m08(N):   # the hand of God
    noon(N, near=(0, 5, 4), goal_=True, grass=10000); hit = 44; a, k, Pa, Pk, c, dr = leap(N, hit, 17, .25, 4.0, PI, ph=.9, up=.60, gap=.66, face_=False); o = ball(); e = V((-.75, 9.45, GZ + .11)); n = 26; q = arc(V((-1.9, 1.6, GZ + 4.2)), c, hit, .7) + arc(c, e, n, .35); q += [e + V((0, .004 * i, 0)) for i in range(1, N - len(q) + 1)]; path_ball(o, q[:N]); trail(q[:hit + n] + [q[hit + n - 1]] * (N - hit - n), N, (1, .5, .06), r=.02, tail=1.4); spark(c, hit, 26)
    cam([(1, (2.4, -.8, .95), (.05, 5.0, 1.9), 38), (hit, (1.9, 1.3, 1.0), (.05, 5.4, 2.15), 42), (N, (1.5, .2, .95), (-.15, 6.4, 1.75), 40)])
def claim(a, s=0):
    """taps the raised forearm: handball!"""
    def g(f, p): q = smooth(f / 9); b = .05 * math.sin(f * .75 + s); W, P = a.fk(*p); p = a.reach(*p, 'L', P['upperarm01.L'] + V((.12, -.30, .34)), elbow=V((1, -.3, -.6)), hand=(V((0, -.1, 1)).normalized(), V((-1, 0, 0))), w=q); W, P = a.fk(*p); return a.reach(*p, 'R', P['wrist.L'] + V((-.07 - abs(b), -.04, -.07)), elbow=V((-1, -.4, -.8)), w=q)
    return g
def m09(N):   # RE-HOOK: England protest
    noon(N, near=(0, 0, 3)); wv = None
    for i, (w, x, y) in enumerate((('e2', 0, .1), ('e3', -1.0, .75), ('e4', 1.0, .85))):
        a = man06(w); P = go(a, N, x, y + .9, lambda f: min(f, 44) / 24 * .75, lambda f, x=x: -x * .12, lambda f: 1 - smooth((f - 38) / 8), claim(a, i) if i < 2 else wave_arms(a, lambda f: smooth(f / 9), .30, .44)); face(a, 1, browdn=.9, open=.5); [face(a, f, open=1. if (j + i) % 2 else .2) for j, f in enumerate(range(6 + i, 52, 5))]
        if i == 0: h = P[-1]['head']
    title('HANDBALL!', 26, (0, 5, GZ + 4.45), .82, RT(), 1.5, 4); cam([(1, (.5, -3.2, 1.3), (0, .8, 1.5), 40), (N, (.05, -3.5, 1.25), (0, .3, h.z + .28), 40)])
def flag_down(a, N, P_):
    """linesman's flag hanging from the right hand"""
    s = lathe('stick', [(0, 0), (.011, 0), (.011, .62), (0, .62)], mat('stk', (.75, .72, .65), .5), 10); f_ = sheet = box('lf', (.17, 0, .46), (.32, .006, .28), mat('lf', (1., .55, .02), .6), .001); f_.parent = s
    for f, p in enumerate(P_, 1): s.location = p['finger3-1.R'] + V((0, 0, .06)); s.rotation_euler = (PI - .16, 0, .5 + .02 * math.sin(f * .2)); s.keyframe_insert('location', frame=f); s.keyframe_insert('rotation_euler', frame=f)
def m10(N):   # he looks to the linesman
    noon(N, near=(0, 0, 3)); r, l = man06('r8'), man06('l8'); P = go(r, N, -.32, -.2, None, lambda f: .1, post=lambda f, p: turnhead(p, .95 * smooth((f - 24) / 9))); face(r, 1, browdn=.6, browup=0); face(r, 24, browdn=.5); face(r, 34, browdn=.0, browup=.6); blink(r, 22); Pl = go(l, N, 1.15, 4.2, None, lambda f: -.2); flag_down(l, N, Pl); h = P[0]['head']; title('?', 30, (-.5, 5.2, GZ + 4.2), 1.7, YT(), 1.6, 4); cam([(1, (.3, -2.9, 1.5), (-.12, 0, h.z - .04), 44), (N, (.05, -3.0, 1.45), (.10, 0, h.z + .16), 42)])
def m11(N):   # who says nothing
    noon(N, near=(0, 0, 3)); l = man06('l8'); P = go(l, N, 0, 0, None, post=lambda f, p: turnhead(p, -.35 + .5 * smooth((f - 8) / 12))); flag_down(l, N, P); face(l, 1, browup=.4); blink(l, 12); h = P[0]['head']; title('GOAL!', 28, (0, 4.6, GZ + 4.4), 1.2, YT(), 1.6, 4); cam([(1, (.6, -3.0, 1.25), (0, 0, 1.40), 42), (26, (.35, -3.4, 1.2), (0, 0, 1.75), 40), (N, (.3, -3.5, 1.2), (0, 0, 1.80), 40)])
def m12(N):   # RE-HOOK: four minutes later
    noon(N, near=(0, 0, 4), grass=9000); a = man06('dm'); P = dash(a, N, .9, 6.6, .80, lambda f: -.25 + .35 * math.sin(f * .055), post=lambda f, p: lean(p, .08)); face(a, 1, browdn=.6, open=.3); path_ball(ball(), dribble(P, N))
    for w, x, y in (('e5', -1.6, 6.2), ('e4', 1.9, 7.4)): b = man06(w, False); dash(b, N, x, y, .55, lambda f, x=x: -x * .10)
    y1 = P[-1]['root'].y; title('4 MINUTES', 5, (-.05, 9.4, GZ + 5.6), .95, WT(), 1.6); title('LATER', 14, (-.05, 9.3, GZ + 4.4), 1.15, YT(), 1.6); p0, p1 = P[0]['root'], P[-1]['root']; cam([(1, (p0.x - .3, p0.y - 5.6, 1.1), (p0.x * .6, p0.y, 1.9), 38), (N, (p1.x + .2, p1.y - 4.6, .9), (p1.x * .8, p1.y, 1.95), 38)])
def m13(N):   # one, two, three, four, and the goalkeeper
    noon(N, near=(0, 3, 6), goal_=True, grass=12000); a = man06('dm', False); xs = [(-.95, .0), (.95, 1.9), (-.9, 3.9), (.95, 5.6)]; fr = [12, 26, 41, 55]
    yaw = lambda f: PI + .36 * math.sin((f - 2) / 14.5 * PI) * (1 - smooth((f - 62) / 8)); P = dash(a, N, .1, -3.4, .80, yaw, lambda f, p: lean(p, .08)); q = dribble(P, N, T_=10)
    for i, (w, (x, _)) in enumerate(zip(('e5', 'e4', 'e2', 'e3'), xs)):
        b = man06(w, False); fp = fr[i]; y = P[min(N - 1, fp + 2)]['root'].y; px = P[min(N - 1, fp + 2)]['root'].x; s = 1 if x > 0 else -1; X = px + s * .72; print('DEF', w, X, y)
        def ps(f, p, fp=fp): k_ = smooth((f - fp + 9) / 8) * (1 - .55 * smooth((f - fp - 8) / 12)); lunge(p, k_, 'L'); return lean(p, .55 * k_, arms=-.8)
        go(b, N, X, y, None, lambda f, s=s, fp=fp: -s * (.35 + .7 * smooth((f - fp + 9) / 8)) - s * 1.5 * smooth((f - fp - 8) / 12), post=ps); tt = title(str(i + 1), fp - 2, (X * .75, y + .6, GZ + 2.25), .50, YT(), 1.0, 3); [(setattr(tt, 'hide_render', h_), tt.keyframe_insert('hide_render', frame=g_)) for g_, h_ in ((fp + 12, False), (fp + 13, True))]
    g = man06('sh', False); y = 7.5; go(g, N, -.25, y, None, post=lambda f, p: lean(p, .15, arms=-3)); fall(g, 66, 13, -.25, y, -1, N=N, dx=.8, h=.12); path_ball(ball(), q)
    p = lambda f: P[f - 1]['root']; cam([(1, (.9, p(1).y - 3.6, 2.1), (.1, p(1).y + 2.2, 1.2), 34), (40, (.7, p(40).y - 4.0, 2.4), (.1, p(40).y + 2.0, 1.25), 34), (62, (-.9, p(62).y - 4.4, 2.5), (.05, p(62).y + 1.6, 1.25), 34), (N, (-1.0, p(N).y - 4.6, 2.3), (.0, p(N).y + 1.2, 1.4), 34)])
def m14(N):   # the goal of the century
    noon(N, near=(0, 7, 3), goal_=True, grass=9000); a = man06('dm', False); P = dash(a, N, 1.0, 5.6, .75, lambda f: PI, w=lambda f: 1 - smooth((f - 20) / 14)); hit = 9; q = dribble(P, N)[:hit]; c = q[-1]; e = V((-.55, 9.55, GZ + .22)); n = 10; q += arc(c, e, n, .15); q += [e + V((.02 * math.sin(i), .0, -.11 * min(1, i / 5))) for i in range(1, N - len(q) + 1)]; path_ball(ball(), q[:N]); trail(q[:hit + n] + [q[hit + n - 1]] * (N - hit - n), N, (1, .5, .06), r=.02, tail=1.4); spark(e, hit + n, 16)
    g = man06('sh', False); go(g, N, .2, 7.2, None); fall(g, -20, 10, .2, 7.2, -1, N=N, dx=.9, h=0); title('GOAL OF THE', 16, (.1, 11.2, GZ + 5.0), .86, WT(), 1.6); title('CENTURY', 25, (.1, 11.1, GZ + 3.8), 1.12, YT(), 1.6); cam([(1, (2.0, 1.6, 1.2), (.35, 7.6, 1.5), 38), (N, (.9, .4, 1.1), (.1, 8.4, 2.6), 36)])
def m15(N):   # 2-1, and then the World Cup
    noon(N, near=(0, 0, 4)); A.confet(N, (0, -.3), 170); a = man06('dm'); place(a, 0, 0); P = act(a, N, '113_21', 1., speed=.6, post=overhead(a, w=.13, dz=.40, ramp=(34, 46))); face(a, 1, smile=.9, open=.4); c = trophy('cup', 1.25); follow(c, [q + V((0, -.02, -.02)) for q in mid(P)])
    for w, x, y, t0 in (('a1', -1.0, .5, 1.5), ('a2', 1.0, .6, 6.6), ('a3', -1.9, 1.5, 2.4)): b = man06(w); place(b, x, y, yaw=-x * .15); act(b, N, '79_69', t0, speed=.6); face(b, 1, smile=1, open=.6)
    flagpole('arg', 1.4, N, .95, 4.5, 3.1); title('2 - 1', 8, (-.25, 3.2, GZ + 4.7), 1.0, WT(), 1.3); title('CHAMPIONS', 52, (-.25, 3.1, GZ + 3.7), .62, YT(), 1.3); cam([(1, (-.6, -4.6, 1.2), (0, .1, 2.05), 40), (30, (-.2, -5.0, 1.15), (0, .1, 2.25), 40), (N, (.1, -5.2, 1.1), (0, .1, 2.35), 40)])
def m16(N):   # ANSWER: nobody came
    noon(N, near=(0, 0, 3)); a = man06('dm'); wv = wave_arms(a, lambda f: smooth(f / 8) * (1 - smooth((f - 26) / 12)), .36, .42); P = go(a, N, 0, .2, None, post=lambda f, p: turnhead(wv(f, p), .8 * smooth((f - 34) / 9) - 1.3 * smooth((f - 56) / 10))); face(a, 1, smile=.9, open=.5); face(a, 28, smile=.8, open=.4); face(a, 40, smile=0, open=.2, browup=.5); face(a, 74, browup=.6); blink(a, 50); blink(a, 68)
    for w, x, y in (('a1', -1.15, 4.0), ('a2', 1.2, 4.3), ('a3', -2.3, 5.2)): b = man06(w, False); go(b, N, x, y, None, lambda f, x=x: -x * .12)
    h = P[0]['head']; title('KYA KAHA THA?', 14, (-.2, 5.2, GZ + 4.0), .60, YT(), 1.4); cam([(1, (.4, -3.6, 1.35), (0, .2, h.z + .20), 40), (N, (-.05, -2.9, 1.4), (0, .2, h.z + .22), 40)])
def m17(N):   # ANSWER: come and hug me!
    noon(N, near=(0, 0, 3)); a = man06('dm')
    def beck(f, p):
        q = 1 - smooth((f - 44) / 9); b = .5 + .5 * math.sin(f * .62)
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P[f'upperarm01.{sd}'] + V((s * (.34 - .14 * b), -.34 + .10 * b, .02 + .22 * b)), elbow=V((s, .1, -.7)), hand=(V((s * .2, -.5 + .5 * b, .7)).normalized(), V((0, 1, .2)).normalized()), w=q * smooth(f / 6))
        return p
    P = go(a, N, 0, 0, None, post=beck); face(a, 1, browdn=.3); talk(a, 3, 34, 3, 5, 1.); talk(a, 38, 52, 3, 9, .9); face(a, 56, smile=1., open=.4, browdn=0); head = P[0]['head']; ch = P[0]['spine02'].z - GZ - .02
    for w, x, y, tx, ty, yw, sd, dl in (('a1', -2.1, 3.2, -.42, .10, .95, 'L', 0), ('a2', 2.2, 3.4, .42, .12, -.95, 'R', 3), ('a3', .7, 4.6, .06, .46, 0, 'R', 7)):
        b = man06(w); n = 50 + dl; pos = lambda f, x=x, y=y, tx=tx, ty=ty, n=n: smooth(min(1, f / n))
        def hug(f, p, b=b, n=n, sd=sd, tx=tx, ty=ty, yw=yw):
            q = smooth((f - n + 12) / 10); o_ = b_loc[id(b)](f)
            for s_, t in (('L', V((.15, -.10, ch))), ('R', V((-.15, -.10, ch)))) if yw == 0 else ((sd, V((-.10 if sd == 'L' else .10, -.12, ch))),): L_ = M.Rotation(-yaw_[id(b)](f), 4, 'Z') @ (t + V((0, 0, GZ)) - o_); p = b.reach(*p, s_, L_, elbow=V((1 if s_ == 'L' else -1, 0, -.6)), w=q)
            return lean(p, .10 * q)
        b_loc = globals().setdefault('_bl', {}); yaw_ = globals().setdefault('_yw', {}); d = math.atan2(tx - x, -(ty - y)); b_loc[id(b)] = lambda f, x=x, y=y, tx=tx, ty=ty, n=n: V((x + (tx - x) * smooth(f / n), y + (ty - y) * smooth(f / n), GZ)); yaw_[id(b)] = lambda f, d=d, yw=yw, n=n: d + (yw - d) * smooth((f - n + 14) / 12)
        dash(b, N, x, y, .72, yaw_[id(b)], hug, lambda f, n=n: 1 - smooth((f - n + 10) / 10)); face(b, 1, smile=.3); face(b, n, smile=1, open=.5)
        for f in range(1, N + 1): b.arm.location = b_loc[id(b)](f); b.arm.keyframe_insert('location', frame=f)
    title('HUG ME!', 10, (0, 5.0, GZ + 4.15), .95, YT(), 1.5, 4); cam([(1, (.3, -2.9, 1.4), (0, 0, head.z + .22), 40), (N, (-.1, -3.6, 1.3), (0, 0, head.z + .25), 40)])
def m18(N):   # the hand of God
    noon(N, near=(0, 0, 3)); a = man06('dm'); mk, mf = mat('mk', (.015, .015, .018), .4), mat('mf', (.10, .10, .11), .8)
    def point(f, p): q = smooth((f - 54) / 9); W, P = a.fk(*p); return nod(a.reach(*p, 'L', P['upperarm01.L'] + V((.16, -.26, .42)), elbow=V((1, -.2, -.5)), hand=(V((0, -.1, 1)).normalized(), V((0, -1, 0))), w=q), -.10 * q)
    P = go(a, N, 0, 0, None, post=point); face(a, 1, smile=.3); talk(a, 3, 20, 3, 2, .8); talk(a, 25, 54, 3, 4, .8); talk(a, 61, 88, 3, 6, .8); face(a, 90, smile=1.1, open=.2); blink(a, 22); blink(a, 58); h = P[0]['head']
    for i, (x, r, cc) in enumerate(((-.20, .35, (.7, .03, .03)), (-.05, .1, (.02, .10, .5)), (.10, -.15, (.75, .55, .03)), (.24, -.4, (.05, .05, .05)))):
        m_ = lathe(f'mic{i}', [(0, 0), (.014, 0), (.016, .16), (.030, .17), (.036, .20), (.030, .235), (0, .25)], mk, 18); m_.location = (x, -.42, h.z - .52 + .02 * (i % 2)); m_.rotation_euler = (-.55, r * .6, 0); b = box(f'cube{i}', (0, 0, .135), (.055, .055, .055), mat(f'cube{i}', cc, .5), .004); b.parent = m_
    title('THE HAND', 26, (-.1, 5, GZ + 4.75), .78, WT(), 1.4); title('OF GOD', 60, (-.1, 4.9, GZ + 3.80), .92, YT(), 1.4); cam([(1, (-.35, -2.3, 1.5), (.0, 0, h.z - .04), 46), (24, (-.15, -2.75, 1.4), (0, 0, h.z + .18), 44), (N, (.1, -2.65, 1.4), (0, 0, h.z + .18), 44)])
def m19(N):   # PUSH: Kapil's catch, on the set of the 1983 short
    S.world = K6._w; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../kapil-cg/src')); importlib.import_module('kshots').k24(N)
def cv(N):
    noon(2, near=(0, 0, 3)); a, k, Pa, Pk, c, dr = leap(60, 38, 27, .30, 0, -PI / 2, up=.58, gap=.60); bpy.context.scene.frame_set(38)
    for o in list(bpy.data.objects):   # freeze the leap at the contact frame
        if o.animation_data and o.animation_data.action:
            for fc in curves(o):
                v = fc.evaluate(38)
                for kp in fc.keyframe_points: kp.co = (kp.co[0], v); kp.interpolation = 'CONSTANT'
    o = ball(); o.location = c; face(a, 1, open=.3, browdn=.4); face(k, 1, open=.4, browup=.3); title('HAATH SE GOAL?!', 1, (-.12, 3.2, GZ + 4.45), .56, YT()); title('MARADONA 1986', 1, (-.12, 3.2, GZ + 3.75), .46, WT()); cam([(1, (-.1, -4.3, 1.35), (-.08, 0, c.z - .12), 42)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()
