"""python catchshots.py <shot> [--frames 1,20] [--w 720] [--spp 16] [--out dir]"""
from lords83 import *
from catchtable import SHOTS as T
def redball(s=1.8): return rball(s)
def c01(N):   # TEASE: all of India is under this ball (seen from above it, slow motion)
    lords(N, near=(0, 0, 5), ends=(), strip=False, grass=14000); a = man('kapil'); P = dash(a, N, -.2, 2.6, .36, lambda f: 0, post=catcher(a, 20, 66, .7)); face(a, 1, browdn=.3, open=.3); h = P[-1]['head']; o = redball(5.2)
    b0, b1 = V((.25, 1.5, 8.6)), V((h.x + .25, h.y - .15, h.z + 1.35)); p = [b0.lerp(b1, (f / N) ** 1.25) for f in range(1, N + 1)]; path_ball(o, p, spin=.22)
    cam([(f, tuple(p[f - 1] + V((.30, -1.15 - .75 * f / N, 1.55 - 1.0 * f / N))), tuple(p[f - 1].lerp(P[f - 1]['head'], .42 + .1 * f / N)), 36) for f in list(range(1, N, 9)) + [N]])
def c02(N):   # ... and the captain is running the wrong way
    lords(N, near=(0, 0, 5), strip=False, rows=4, grass=9000); a = man('kapil'); P = dash(a, N, 0, 7.6, .62, lambda f: .10 * math.sin(f * .05), post=catcher(a, 400, 440, .95)); face(a, 1, browdn=.5, open=.35); blink(a, 40); o = redball(2.2)
    path_ball(o, [P[f - 1]['head'] + V((.75 - .25 * f / N, 3.4 - 1.6 * f / N, 2.0 + .7 * math.sin(PI * f / N) - .5 * f / N)) for f in range(1, N + 1)]); q = [P[f - 1]['head'] + V((.75 - .25 * f / N, 3.4 - 1.6 * f / N, 2.0 + .7 * math.sin(PI * f / N) - .5 * f / N)) for f in range(1, N + 1)]; trail(q, N, (1, .5, .06), r=.018, tail=1.5)
    K_ = []
    for f in list(range(1, N, 8)) + [N]: r = P[f - 1]['root']; u = f / N; K_.append((f, (.55 - .4 * u, r.y - 3.9 + .4 * u, .95), (.12, r.y, 1.95), 38))
    cam(K_)
def pair(N, dy=0, gap=.50, yk=1.15, ym=1.15, pk=None, pm=None, kw='kapil', mw='madan'):
    """captain on the left, bowler on the right, half turned to each other"""
    k, m = man(kw), man(mw); Pk = go(k, N, -gap, dy, None, lambda f: yk, post=pk(k) if pk else None); Pm = go(m, N, gap, dy, None, lambda f: -ym, post=pm(m) if pm else None); return k, m, Pk, Pm
def c03(N):   # this over was never meant to be
    lords(N, near=(0, 0, 3), wk=False, strip=False); k, m, Pk, Pm = pair(N, yk=.95, ym=1.05, pk=lambda a: chain(give(a, 'R', (.22, -.44, -.20), lambda f: smooth(f / 9)), shake(.30, .50, lambda f: smooth((f - 6) / 6))), pm=lambda a: chain(give(a, 'R', (.10, -.24, -.16), .9), lambda f, p: nod(p, .10))); o = redball(1.3); holdball(o, Pm, 'R', (0, -.02, .06)); face(k, 1, browdn=.5); talk(k, 6, 40, 4, 2, .7); face(m, 1, browup=.4); blink(m, 20)
    h = Pk[0]['head']; title('OVER', 10, (-.30, 5, GZ + 4.35), 1.05, WT(), 1.5, 4); title('CANCEL?', 24, (-.30, 4.9, GZ + 3.45), .74, YT(), 1.4, 4); cam([(1, (.35, -3.1, 1.45), (-.02, 0, h.z - .12), 42), (N, (.05, -3.5, 1.35), (-.02, 0, h.z + .14), 42)])
def c04(N):   # what did the bowler say?
    lords(N, near=(0, 0, 3), wk=False, strip=False); m = man('madan'); k = man('kapil', False, False); Pm = go(m, N, .16, .4, None, lambda f: -.42, post=lambda f, p: nod(p, .07 * math.sin(f * .5))); go(k, N, -.52, -.45, None, lambda f: PI - .55); face(m, 1, browdn=.2, browup=.2); talk(m, 2, N, 3, 4, 1.); h = Pm[0]['head']
    title('?', 14, (.35, 5, GZ + 4.0), 1.9, YT(), 1.6, 4); cam([(1, (-.05, -2.7, 1.62), (.10, 0, h.z - .02), 44), (N, (.02, -2.9, 1.55), (.10, 0, h.z + .16), 44)])
def c05(N):   # Lord's, 25 June 1983
    lords(N, near=(0, -6, 6), rows=4, cols=40, grass=12000); Wicket(); a = man('in1', True, False); batter(a, N, ((1, 'stance'), (N, 'stance'))); b = man('wi2', face_=False); runner(b, N, .5, 9.5, travel=.3, speed=.5)
    flagpole('ind', 1.9, N, -4.6, 6, 4.1); flagpole('win', 1.9, N, 2.4, 6, 4.1); title("LORD'S", 40, (0, 9.6, GZ + 8.7), 1.85, WT(), 1.6); title('25 JUNE 1983', 5, (0, 9.7, GZ + 11.2), 1.32, YT(), 1.6); title('WORLD CUP FINAL', 56, (0, 9.4, GZ + 7.2), 1.08, YT(), 1.6); cam([(1, (4.2, -17.0, 7.6), (0, 4, 4.4), 33), (N, (.4, -14.6, 3.4), (0, 4, 5.6), 34)])
def c06(N):   # twice world champions
    lords(N, near=(0, 0, 3), wk=False, strip=False); hs = []
    for i, (w, x, c, t0) in enumerate((('wi1', -.52, '113_21', 1.), ('viv', .52, '113_21', 3.2))):
        b = man(w); place(b, x, .9, yaw=-x * .3); P = act(b, N, c, t0, speed=.6); face(b, 1, browdn=.5 if i else .2, smile=.0 if i else .5); blink(b, 20 + 14 * i); hs.append(P[0]['head'].z)
        K_ = mat('ped', (.30, .02, .05), .3, coat=.5); box('ped', (x * 1.05, -.35, GZ + .36), (.42, .42, .72), K_, .02); t = trophy(f'cup{i}', .95); t.location = (x * 1.05, -.35, GZ + .72); title(('1975', '1979')[i], 12 + 16 * i, (x * 1.7 - .05, 3.4, GZ + 3.95), .80, YT(), 1.4, 4)
    title('CHAMPIONS', 40, (-.05, 3.3, GZ + 3.25), .56, WT(), 1.2, 4); cam([(1, (.6, -4.1, 1.05), (0, .4, 1.5), 38), (N, (.0, -4.6, 1.2), (0, .4, 1.95), 38)])
def c07(N):   # 183 all out
    lords(N, near=(0, -3, 3), wk=False, strip=False); zc = board83([(1, '153', '8'), (16, '161', '9'), (30, '183', '10')], extra='54.4 OVERS'); title('ALL OUT!', 44, (0, -.6, GZ + 4.0), .62, RT(), 1.2, 4); cam([(1, (1.2, -7.6, 1.8), (0, -.6, zc + .1), 40), (N, (-.1, -6.6, 1.95), (0, -.6, zc + .30), 40)])
def c08(N):   # Sandhu bowls Greenidge, who offers no stroke
    lords(N, near=(0, -8, 3), ends=(1,), grass=6000); w = Wicket(); a = man('gre', True); hit = 13; up = ((-.22, -.18, 1.42), (-.35, .30, .90)); batter(a, N, ((1, 'lift'), (6, up), (N, up)), x=-.50, base=((1, 7.4), (10, 8.0), (N, 8.1)), look=((1, 1.), (hit, 1.), (hit + 12, -.7))); face(a, 1, browdn=.3); face(a, hit + 2, browdn=.0); face(a, hit + 9, open=.6, browup=.9)
    Z = V((.09, -7.98, GZ + .52)); pts = [V((.09 + .42 * (1 - u) ** 2 * (1 if u < 1 else 0), -7.98 + 5.0 * (1 - u), GZ + .52 - .34 * (1 - u) + .3 * (1 - u) ** 2)) for u in [f / hit for f in range(1, hit + 1)]] + [Z + V((-.35, -1.8, .5)) * ((f - hit) * .02) for f in range(hit + 1, N + 1)]; o = redball(1.5); path_ball(o, pts); trail(pts[:hit] + [pts[hit - 1]] * (N - hit), N, (1, .5, .06), r=.014, tail=2.2); w.hit(hit, N, .017, (2,)); spark(Z, hit, 20)
    cam([(1, (1.9, -10.6, 1.05), (.0, -7.4, .95), 42), (N, (1.4, -11.2, .85), (-.05, -7.5, 1.0), 42)])
def c09(N):   # RE-HOOK: Viv Richards
    lords(N, near=(0, 1, 4), wk=False, strip=False, rows=4); a = man('viv', True); hold_bat(a, 'R', False); P = go(a, N, 0, 3.2, lambda f: f / 24 * .92, post=lambda f, p: nod(lean(p, -.05), -.06)); face(a, 1, browdn=.4, smile=.35); [face(a, f, open=.35 if i % 2 else .05) for i, f in enumerate(range(3, N, 6))]; y0, y1 = P[0]['root'].y, P[-1]['root'].y
    title('VIV', 8, (-.05, 8.5, GZ + 6.15), 1.35, YT(), 1.6, 4); title('RICHARDS', 14, (-.05, 8.4, GZ + 5.0), 1.0, WT(), 1.6, 4); cam([(1, (.6, y0 - 3.0, .9), (0, y0, 1.6), 40), (N, (.1, y1 - 3.6, .8), (0, y1, 2.10), 38)])
def c10(N):   # four! four!
    a, P, p, c = batshot(N, 11, 'four', .8, who='viv', v=(7.5, 6, .5)); face(a, 1, browdn=.7); face(a, 13, browdn=.6, open=.5); spark(c, 11)
    for s_, f, y, z in (('4', 3, -7.75, 2.75), ('4', 18, -6.55, 2.75)):
        t = title(s_, f, (0, 0, 0), 1.05, YT(), 1., 3); e = link(bpy.data.objects.new('e', None)); e.location = (-2.2, y, GZ + z); e.rotation_euler.z = PI / 2 - .15; t.parent = e
    cam([(1, (4.3, -5.8, .85), (-.25, -7.0, 1.45), 40), (N, (3.9, -5.6, .8), (-.1, -6.95, 1.6), 40)])
def c11(N):   # 33 from 27
    lords(N, near=(3, 3, 5), strip=False, grass=10000); o = redball(1.7); p = [V((.5 + 2.6 * (f - 1) / N, -3 + 14.5 * (f - 1) / N, GZ + .07 + .10 * abs(math.sin(f * .55)) * (1 - f / N))) for f in range(1, N + 1)]; path_ball(o, p); trail(p, N, (1, .5, .06), r=.02, tail=2.5)
    r = lathe('rope', [(0, -12), (.04, -12), (.04, 12), (0, 12)], mat('rope', (.9, .9, .88), .8), 12); r.rotation_euler.y = PI / 2; r.location = (0, 10.5, GZ + .05); b = man('in2', face_=False); dash(b, N, -2.4, 4.4, .8, lambda f: PI - .35); title('33 RUNS', 18, (1.75, 14.2, GZ + 3.9), 1.05, YT(), 1.8, 4); title('27 BALLS', 5, (1.75, 14.3, GZ + 5.3), .85, WT(), 1.8, 4)
    cam([(f, (q.x - .4, min(q.y, 6.6 + .15 * q.y) - 3.0, .75), (q.x * .6 + .5, min(q.y, 6.6 + .15 * q.y) + 5, 1.75), 36) for f, q in enumerate(p, 1) if f % 6 == 1 or f == N])
def c12(N):   # the captain wants to rest him
    lords(N, near=(0, 0, 3), wk=False, strip=False); w = lambda f: smooth((f - 22) / 10)
    k, m, Pk, Pm = pair(N, gap=.46, yk=1.05, ym=.75, pk=lambda a: chain(give(a, 'L', (.02, -.42, -.24), w), lambda f, p: nod(p, .06 * math.sin(f * .3))), pm=lambda a: lambda f, p: nod(turnhead(p, -.25 * smooth((f - 34) / 10)), .34 * (1 - smooth((f - 34) / 12)))); face(m, 1, browup=.7, browdn=.2); face(k, 1, browdn=.3); talk(k, 28, 62, 4, 3, .7); blink(m, 12); blink(m, 44); o = redball(1.3); holdball(o, Pm, 'R', (0, -.02, .02)); h = Pm[0]['head']
    title('MADAN LAL', 22, (-.15, 5, GZ + 4.05), .72, YT(), 1.4, 4); title('REST?', 42, (-.15, 4.9, GZ + 3.38), .60, WT(), 1.3, 4); cam([(1, (.75, -2.7, 1.45), (.18, 0, h.z - .08), 44), (24, (.1, -3.3, 1.38), (.0, 0, h.z + .07), 42), (N, (.0, -3.55, 1.35), (.0, 0, h.z + .10), 42)])
def c13(N):   # his next over
    lords(N, near=(0, 5, 4), ends=(1,), rows=4); a = man('madan'); R0 = 24; P = bowlR(a, [(-.80 + .80 * min(f, R0) / R0) + max(0, f - R0) * .022 for f in range(1, N + 1)], -.75, 5.4); o = redball(1.5); holdball(o, P, 'R', (0, -.03, .02), R0); r0 = P[R0 - 1]['finger3-1.R']; face(a, 1, browdn=.7, open=.4)
    for f in range(R0 + 1, N + 1): o.location = r0 + V((.02, -.42, -.035)) * (f - R0); o.keyframe_insert('location', frame=f)
    linear(o); y0, y1 = P[0]['root'].y, P[-1]['root'].y; cam([(1, (.5, y0 - 4.6, .9), (-.65, y0, 1.35), 40), (N, (.25, y1 - 3.7, .85), (-.6, y1, 1.45), 40)])
def c14(N):   # Richards hooks it into the air
    a, P, p, c = batshot(N, 10, 'six', 1.1, who='viv', v=(-2.5, 1.0, 9.5), slow=.60, sides=(-1,)); face(a, 1, browdn=.7); face(a, 12, open=.4); face(a, 26, open=.6, browup=.8, browdn=0); spark(c, 10, 20); cam([(1, (3.7, -4.5, .75), (-.25, -7.0, 1.2), 42), (12, (3.6, -4.6, .7), (-.3, -6.9, 1.5), 40), (N, (3.6, -4.4, .55), (-.9, -6.6, 2.95), 32)])
def c15(N):   # fifteen, twenty yards, eyes on the ball
    lords(N, near=(0, 0, 8), strip=False, rows=4, cols=56, grass=16000, sx_=17.); a = man('kapil'); P = dash(a, N, -6.2, 0, .74, lambda f: PI / 2 - .06, post=catcher(a, 62, 84, -1.15)); face(a, 1, browdn=.5, open=.4); blink(a, 30); b = man('yash', face_=False); dash(b, N, 8.6, 5.2, .60, lambda f: -PI / 2 + .1)
    q = [P[f - 1]['head'] + V((-1.25 + 1.55 * (f / N), -.05, 1.15 + .95 * math.sin(PI * f / N) - .55 * (f / N) ** 2)) for f in range(1, N + 1)]; o = redball(2.1); path_ball(o, q); trail(q, N, (1, .5, .06), r=.02, tail=1.8)
    X = [sum(P[max(0, min(N - 1, i + j))]['root'].x for j in range(-6, 7)) / 13 for i in range(N)]; t = [title('15-20', 24, (0, 5.4, GZ + 4.45), 1.15, YT(), 1.6, 4), title('YARDS', 32, (0, 5.3, GZ + 3.45), .82, WT(), 1.6, 4)]; ride(t, N, lambda f: (X[f - 1], 0, 0))
    cam([(f, (X[f - 1] + .9 - 1.0 * f / N, -5.3 + .5 * f / N, 1.0), (X[f - 1] - .15, 0, 2.05), 38) for f in list(range(1, N, 6)) + [N]])
def c16(N):   # CATCH
    lords(N, near=(0, 0, 3), strip=False, rows=4); a = man('kapil'); hit = 9; P = dash(a, N, 0, 1.6, .34, lambda f: .12, post=chain(catcher(a, -30, -10, .35, d=(0, -.40, -.13)), lambda f, p: nod(p, .72 * smooth((f - hit - 1) / 10)))); face(a, 1, browdn=.3, open=.5); face(a, hit, open=.3); face(a, N, smile=1., open=.8, browdn=0); o = redball(1.5); off = V((0, -.05, .06))
    q = [mid(P)[f - 1] + off + (V((.22, .75, 1.25)) * (1 - f / hit) if f < hit else V((0, 0, 0))) for f in range(1, N + 1)]; path_ball(o, q); trail(q[:hit] + [q[hit - 1]] * (N - hit), N, (1, .5, .06), r=.016, tail=1.); spark(q[hit - 1], hit, 30); h = P[hit - 1]['head']; cam([(1, (.75, h.y - 2.6, 1.35), (.03, h.y, h.z - .02), 44), (N, (.45, h.y - 2.4, 1.45), (.03, h.y - .25, h.z - .06), 48)])
def c17(N):   # over the fence they come
    lords(N, near=(0, 2, 5), strip=False, rows=4)
    for i, (w, x, y, c, l, sp) in enumerate((('f1', -.5, 5.0, (.10, .22, .55), (.10, .08, .06), .86), ('f2', .65, 5.6, (.75, .55, .12), (.05, .08, .20), .82), ('f3', -1.4, 6.5, (.72, .70, .66), (.16, .12, .09), .84), ('f4', 1.5, 6.9, (.50, .06, .06), (.08, .08, .09), .80))): b = man(w, col=c, legs_=l); dash(b, N, x, y, sp, lambda f, x=x: -x * .04, post=(lambda f, p, b=b: aloft(b, (-9, -1), w=.34, dz=.42)(f, p, 0)) if i in (0, 3) else None); face(b, 1, smile=1, open=.9)
    cam([(1, (.5, -1.4, .85), (0, 6, 1.6), 38), (N, (.1, -3.2, .8), (0, 2.5, 1.7), 38)])
def c18(N):   # West Indies 140 all out
    lords(N, near=(0, -3, 3), wk=False, strip=False); zc = board83([(1, '57', '3'), (14, '119', '7'), (28, '140', '10')], name='WINDIES', extra='TARGET 184'); title('ALL OUT!', 37, (0, -.6, GZ + 4.0), .62, RT(), 1.2, 4); cam([(1, (-1.2, -7.6, 1.8), (0, -.6, zc + .1), 40), (N, (.1, -6.6, 1.95), (0, -.6, zc + .30), 40)])
def champs(N, ws, y=.5, sp=.6):
    for w, x, dy, t0 in ws: b = man(w); place(b, x, y + dy, yaw=-x * .15); act(b, N, '79_69', t0, speed=sp); face(b, 1, smile=1, open=.6)
def c19(N):   # world champions
    lords(N, near=(0, 0, 4), wk=False, strip=False, rows=4); A.confet(N, (0, -.3), 170); a = man('kapil'); place(a, 0, 0); P = act(a, N, '113_21', 1., speed=.6, post=overhead(a, w=.13, dz=.40, ramp=(-12, 1))); face(a, 1, smile=1, open=.6); c = trophy('cup', 1.25); follow(c, [q + V((0, -.02, -.02)) for q in mid(P)]); champs(N, (('madan', -.98, 0, 1.5), ('yash', .98, .1, 6.6)))
    title('CHAMPIONS', 6, (.05, 3.2, GZ + 4.75), .66, YT(), 1.2, 4); title('WON BY 43 RUNS', 16, (.05, 3.1, GZ + 4.18), .44, WT(), 1.2, 4); cam([(1, (-.6, -4.4, 1.2), (0, .1, 1.95), 40), (N, (.1, -4.9, 1.1), (0, .1, 2.35), 40)])
def c20(N):   # ANSWER: so what did he say?
    lords(N, near=(0, 0, 3), wk=False, strip=False); k, m, Pk, Pm = pair(N, gap=.44, yk=1.25, ym=1.0, pk=lambda a: give(a, 'L', (.0, -.42, -.10), 1.), pm=lambda a: chain(give(a, 'R', (.12, -.22, -.12), 1.), lambda f, p: nod(p, .22 * (1 - smooth((f - 14) / 12))))); o = redball(1.3); holdball(o, Pm, 'R', (0, -.02, .06)); face(k, 1, browdn=.2); face(m, 1, browup=.4); face(m, 28, browdn=.5, browup=0); blink(m, 12); h = Pm[0]['head']
    title('KYA KAHA THA?', 8, (.0, 5, GZ + 4.0), .60, YT(), 1.4, 4); cam([(1, (.0, -3.7, 1.4), (0, 0, h.z + .10), 40), (N, (.25, -2.8, 1.5), (.16, 0, h.z + .10), 42)])
def c21(N):   # ANSWER: "just one more over"
    lords(N, near=(0, 0, 3), wk=False, strip=False); m = man('madan'); one = lambda f: smooth((f - 3) / 7) * (1 - smooth((f - 40) / 8))
    def fin_(f, p): W, P = m.fk(*p); return m.reach(*p, 'L', P['upperarm01.L'] + V((.06, -.34, .10)), elbow=V((1, .1, -.8)), hand=(V((-.05, -.15, 1)).normalized(), V((0, -1, 0))), w=one(f))
    def fist(f, p): b = .02 * math.sin(f * .9); return give(m, 'R', (.16, -.30, -.02 + b), smooth((f - 44) / 9))(f, p)
    m.curl(1.35, 'L'); [setattr(m.arm.pose.bones[f'finger2-{j}.L'], 'rotation_quaternion', Q()) for j in (1, 2, 3)]      # one finger up
    m.curl(1.15, 'R'); P = go(m, N, 0, 0, None, lambda f: -.28 + .12 * smooth((f - 40) / 12), post=chain(fin_, fist, lambda f, p: nod(p, .05 * math.sin(f * .42)))); o = redball(1.3); holdball(o, P, 'R', (0, -.045, .035)); face(m, 1, browup=.5); face(m, 34, browup=.1, browdn=.5); face(m, 78, browdn=.9); talk(m, 2, 30, 3, 5, .95); talk(m, 35, 72, 3, 8, .95); talk(m, 79, 91, 3, 3, 1.); face(m, N, smile=.5, open=.1); blink(m, 32); blink(m, 74); h = P[0]['head']
    title('EK OVER', 12, (.0, 5, GZ + 4.62), .80, YT(), 1.4, 4); title('AUR!', 26, (.0, 4.9, GZ + 3.80), .80, WT(), 1.4, 4); cam([(1, (-.30, -2.35, 1.5), (0, 0, h.z - .02), 44), (24, (-.12, -2.9, 1.42), (0, 0, h.z + .16), 44), (N, (.05, -2.7, 1.45), (0, 0, h.z + .14), 46)])
def c22(N):   # the captain trusts him
    lords(N, near=(0, 0, 3), wk=False, strip=False); sw = 13; at = V((0, -.24, 1.36 + GZ)); L_ = {}
    def to(who, side, w):
        def mk(a):
            def g(f, p): M_ = (M.Translation(a.arm.location) @ M.Rotation(a.arm.rotation_euler.z, 4, 'Z')).inverted(); return a.reach(*p, side, M_ @ (at + V((-.05 if who == 'k' else .05, 0, .035 if who == 'k' else -.045))), elbow=V((1 if side == 'L' else -1, .2, -1)), hand=(V((0, -1, 0)), V((0, 0, -1 if who == 'k' else 1))), w=w(f))
            return g
        return mk
    k, m, Pk, Pm = pair(N, gap=.46, yk=1.1, ym=1.1, pk=lambda a: chain(to('k', 'L', lambda f: 1 - smooth((f - sw - 2) / 9))(a), lambda f, p: nod(p, .16 * math.sin(f * .45))), pm=lambda a: to('m', 'R', lambda f: 1)(a)); o = redball(1.35)
    path_ball(o, [(Pk[f - 1]['finger3-1.L'] + V((0, 0, -.05))).lerp(Pm[f - 1]['finger3-1.R'] + V((0, -.01, .055)), smooth((f - sw + 4) / 5)) for f in range(1, N + 1)], spin=0); face(k, 1, smile=.7); face(m, 1, browup=.3); face(m, 16, smile=.7, browdn=.4, browup=0); cam([(1, (.35, -2.1, 1.5), (0, -.1, 1.46 + GZ), 44), (N, (.1, -2.7, 1.5), (0, 0, 1.58 + GZ), 44)])
def c23(N):   # and that over changed history
    lords(N, near=(0, 0, 4), strip=False, rows=4); A.confet(N, (0, -.4), 110); a = man('kapil')
    def ball_up(f, p): W, P = a.fk(*p); return a.reach(*p, 'R', P['upperarm01.R'] + V((-.12, -.10, .50 + .03 * math.sin(f * .5))), elbow=V((-1, -.2, 0)), hand=(V((0, -.1, 1)).normalized(), V((0, -1, 0))), w=smooth(f / 7))
    P = dash(a, N, -.1, 4.4, .58, post=ball_up); a.curl(1.0, 'R'); o = redball(1.6); holdball(o, P, 'R', (0, -.05, .05)); face(a, 1, smile=1., open=.9); face(a, 26, open=.4); face(a, 40, open=.9)
    for w, x, y, t in (('madan', -1.15, 6.2, .60), ('yash', 1.05, 6.6, .62), ('in1', -2.1, 7.6, .62)): b = man(w); dash(b, N, x, y, t, lambda f, x=x: -x * .05, post=lambda f, p, b=b: wave_arms(b, lambda f: 1, .32, .40)(f, p)); face(b, 1, smile=1, open=.8)
    y0, y1 = P[0]['root'].y, P[-1]['root'].y; t = [title('VIV OUT!', 6, (-.1, 5.4, GZ + 4.75), .84, YT(), 1.5, 4), title('57/3', 22, (0, 5.3, GZ + 3.75), 1.0, WT(), 1.5, 4)]; ride(t, N, lambda f: (0, P[f - 1]['root'].y - .4, 0)); cam([(f, (.5 - .4 * f / N, P[f - 1]['root'].y - 3.6 - .6 * f / N, .95), (0, P[f - 1]['root'].y, 2.12), 38) for f in list(range(1, N, 7)) + [N]])
def c24(N):   # PUSH: one captain had the last ball rolled along the ground
    GOLD, BEI = (.80, .50, .03), (.52, .40, .25); lords(N, near=(0, 1, 6), ends=(1, -1), rows=8, cols=44, pav=False, key=(.85, .1, PI - .5), grass=9000, wk=False); Wicket(); b = man('o1', col=GOLD); c_ = man('o2', False, col=GOLD); z = man('nz', True, False, col=BEI); batter(z, N, ((1, 'stance'), (N, 'stance'))); hit = 34; k = lambda f: smooth((f - 10) / 20) * (1 - .8 * smooth((f - 52) / 24))
    sw_ = lambda f: curve([(1, -.1), (18, .55), (hit, -.42), (hit + 14, -.75)], f)
    def roll(f, p): q = k(f); lunge(p, q, 'L'); lean(p, .72 * q, arms=.1); W, P = b.fk(*p); return b.reach(*p, 'R', P['upperarm01.R'] + V((-.04, sw_(f), -.62)), elbow=V((-1, .3, -.3)), hand=(V((0, -.2, -1)).normalized(), V((0, -1, 0))), w=smooth((f - 2) / 8) * (1 - smooth((f - 56) / 14)))
    P = go(b, N, -.45, 5.6, None, post=roll); face(b, 1, browdn=.5); Pc = go(c_, N, -1.75, 7.2, None, lambda f: .35, post=chain(give(c_, 'R', (-.05, -.42, -.10), lambda f: smooth(f / 8) * (1 - smooth((f - 30) / 10))))); face(c_, 1, browdn=.6); r0 = P[hit - 1]['finger3-1.R']; o = redball(1.6); e = V((-.05, -6.3, GZ + .075)); q = []
    for f in range(1, N + 1):
        if f <= hit: q.append(P[f - 1]['finger3-1.R'] + V((0, -.03, -.03)))
        else: u = (f - hit) / (N - hit); g_ = r0.lerp(e, u); g_.z = max(GZ + .075, r0.z - .05 * (f - hit)); q.append(g_)
    path_ball(o, q, spin=.35); trail([q[hit]] * hit + q[hit:], N, (1, .5, .06), r=.014, tail=1.6)
    for s_, f, z_, sz, m_ in (('NEXT VIDEO', 58, 6.0, 1.05, WT()), ('LAST BALL', 74, 4.6, 1.25, RT())): t = title(s_, f, (0, 0, 0), sz, m_, .9, 4); e_ = link(bpy.data.objects.new('e', None)); e_.location = (0, -13.2, GZ + z_); e_.rotation_euler.z = PI; t.parent = e_
    cut = hit + 9; K_ = []
    for f in range(1, N + 1):      # his hand, then a cut to a low camera rolling along behind the ball
        if f <= cut: u = smooth(f / hit); K_.append((f, (1.15 - .1 * u, 1.9 + .1 * u, .95 - .25 * u), (.10 - .45 * u - .40 * smooth((f - hit + 4) / 12), 5.8 - .6 * u, 1.15 - .30 * u), 38))
        else: u = smooth((f - cut) / (N - cut)); g_ = q[f - 1]; K_.append((f, (g_.x + .38 - .1 * u, g_.y + 1.45 + 1.5 * u, .50 + .12 * u), (g_.x + .02, g_.y - 3.0, .72 + .75 * u), 36))
    cam(K_)
def cv(N):
    lords(2, near=(0, 0, 3), strip=False, rows=4); a = man('kapil'); P = dash(a, 12, 0, .3, .5, lambda f: .12, post=catcher(a, -30, -10, .30, d=(0, -.40, -.10))); face(a, 1, browdn=.3, open=.45); bpy.context.scene.frame_set(1); o = redball(2.2); o.location = mid(P)[0] + V((.16, -.02, .62)); title('1 GEND', 1, (0, 4.4, GZ + 5.35), 1.0, YT()); title('POORA INDIA', 1, (0, 4.3, GZ + 4.55), .56, WT()); h = P[0]['head']; cam([(1, (.35, h.y - 3.5, 1.1), (.0, h.y, 2.15), 40)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()
