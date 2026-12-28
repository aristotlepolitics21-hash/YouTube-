"""python zshots.py <shot> [--frames 1,20] [--w 720] [--spp 16] [--out dir]"""
from kit06 import *
from ztable import SHOTS as T
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../akram-cg/src'))
import importlib; A = importlib.import_module('ashots'); aloft, spark = A.aloft, A.spark
def path_ball(o, pts, spin=.5):
    for f, p in enumerate(pts, 1): o.location = p; o.rotation_euler = (-f * spin, .3, f * .1); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    linear(o)
def plinth(x, y, h=.95, w=.62): box('ped', (x, y, GZ + h / 2), (w, w, h), mat('ped', (.015, .03, .10), .25, coat=.5), .02); return GZ + h
def duo(N, dx=.44, near=(0, 0, 3), y=0., **k):
    """the two face to face, along x"""
    field(N, near=near, **k); z, m = man06('zz'), man06('mm'); Pz = go(z, N, -dx, y, None, lambda f: PI / 2, post=lambda f, p: turnhead(p, -.26)); Pm = go(m, N, dx, y, None, lambda f: -PI / 2, post=lambda f, p: turnhead(nod(p, .10), .26)); return z, m, Pz, Pm
def z01(N):   # TEASE: the World Cup final
    field(N, near=(0, -2, 3)); h = plinth(0, -1.2); t = trophy('cup', 1.9); t.location = (0, -1.2, h); title('WORLD CUP', 1, (-.27, 4, GZ + 5.0), .84, YT()); title('FINAL', 7, (-.27, 4, GZ + 3.85), 1.1, WT(), 1.6, 4); cam([(1, (.8, -5.6, 1.2), (0, -1.0, 2.0), 38), (N, (.2, -4.8, 1.15), (0, -1.0, 2.05), 38)])
def z02(N):   # his last match
    field(N, near=(0, 0, 3)); a = man06('zz'); P = go(a, N, 0, 2.2, lambda f: f / 24 * .95); face(a, 1, browdn=.6); y0, y1 = P[0]['root'].y, P[-1]['root'].y; title('LAST MATCH', 8, (-.27, 6, GZ + 4.2), .70, RT(), 1.6, 5); cam([(1, (.5, y0 - 3.3, 1.2), (0, y0, 1.62), 42), (N, (.2, y1 - 3.7, 1.15), (0, y1, 1.85), 42)])
def z03(N):   # ... did this (slow motion, cut on the blow)
    field(N, near=(0, 0, 3), grass=11000); z, m = man06('zz'), man06('mm'); P, Pm, c = headbutt(N, 68, z, m, slow=2.4, fall=False); face(z, 1, browdn=.9); face(m, 1, smile=.3); face(m, 67, smile=.2); face(m, 71, smile=0, open=.9, browup=.8); spark(c, 68, 20)
    cam([(1, (-.95, -5.6, .95), (-.80, 0, 1.25), 40), (60, (-.35, -3.5, 1.0), (-.32, 0, 1.25), 42), (N, (-.25, -3.0, 1.05), (-.25, 0, 1.25), 42)])
def z04(N):   # what had he said?
    z, m, Pz, Pm = duo(N, .42); face(z, 1, browdn=.7); face(m, 1, smile=.35, browdn=.3); talk(m, 36, 74, seed=3); blink(z, 30); blink(m, 22); h = Pm[0]['head']; title('?', 40, (0, 3.2, GZ + 3.0), 2.6, YT(), 1.8, 5); cam([(1, (.55, -3.2, 1.5), (.05, 0, h.z - .02), 44), (N, (.1, -2.6, 1.55), (.0, 0, h.z + .16), 44)])
def z05(N):   # Berlin, 9 July 2006
    field(N, near=(0, -3, 6), goal_=True, grass=12000)
    for i, (w, x, y, yw) in enumerate((('zz', -.9, -1.2, .6), ('mm', 1.0, .4, -.5), ('i1', 2.6, 3.0, -.4), ('f1', -2.7, 2.2, .5))): b = man06(w, False); go(b, N, x, y, lambda f, i=i: f / 24 * .9 % 2.9, lambda f, yw=yw: yw)
    flagpole('fra', 2.1, N, -3.9, 5.2, 3.7); flagpole('ita', 2.1, N, 1.8, 5.2, 3.7); title('BERLIN', 58, (0, 8.4, GZ + 7.7), 1.35, WT(), 1.6); title('9 JULY 2006', 5, (0, 8.6, GZ + 9.3), 1.15, YT(), 1.6); cam([(1, (3.4, -10.2, 5.6), (0, 4, 3.4), 32), (N, (.4, -12.0, 3.3), (0, 4, 4.5), 34)])
SPOT = V((0, 3.2, GZ + .11)); BAR = V((.75, 8.94, GZ + 2.10))
def z06(N):   # 7': the penalty
    field(N, near=(0, 2, 4), goal_=True, grass=11000); a = man06('zz', False); hit = 50; place(a, 0, 0, yaw=PI)
    P = act(a, 120, '10_02', 1.2); k, sd, tp, d, _ = S.strike(P, first=20); a.arm.animation_data_clear(); t0 = 1.2 + (k + 1 - hit) / 24; P = act(a, N, '10_02', t0); k, sd, tp, d, pts = S.strike(P, first=30); print('KICK', k, t0, tuple(tp), tuple(d)); off = V((SPOT.x - tp.x, SPOT.y - tp.y, 0)); a.arm.location += off; o = ball(); c = SPOT; e = V((.3, 8, GZ + 2.6)); q = [c if f <= k else c.lerp(e, (f - k) / 34) + V((0, 0, 1.2 * math.sin(PI * min(1, (f - k) / 34)))) for f in range(N)]; path_ball(o, q)
    g = man06('gk', False); go(g, N, 0, 8.6, None, post=lambda f, p: lean(p, .35, arms=1.2)); title("7'", 6, (-2.6, 9.6, GZ + 3.6), 1.7, YT(), 1.6); y = SPOT.y; cam([(1, (1.6, y - 6.4, 1.5), (-.1, y + 1.5, 1.9), 38), (N, (.7, y - 5.0, 1.2), (.0, y + 1.8, 2.0), 38)])
def z07(N):   # off the bar and in
    field(N, near=(0, 7, 3), goal_=True, grass=9000); o = ball(); h, b1 = 14, 24; q = []
    for f in range(1, N + 1):
        if f <= h: u = f / h; q.append(V((.2, 5.0, GZ + 2.9)).lerp(BAR, u) + V((0, 0, .5 * math.sin(PI * u))))
        elif f <= b1: u = (f - h) / (b1 - h); q.append(V((BAR.x + .05 * u, BAR.y + .42 * u, BAR.z + (GZ + .11 - BAR.z) * u ** 1.5)))
        else: u = f - b1; q.append(V((.80 + .006 * u, 9.36 + .012 * u, GZ + .11 + abs(math.sin(u * .30)) * .55 * math.exp(-u * .07))))
    path_ball(o, q); trail(q[:h] + [q[h - 1]] * (N - h), N, (1, .5, .06), r=.02, tail=1.6); spark(BAR + V((0, 0, .08)), h, 18); g = man06('gk', False); go(g, N, -.9, 8.55, None, post=lambda f, p: lean(p, .1, arms=-6));
    for f in range(1, N + 1): u = smooth((f - 3) / 17); g.arm.location = (1.15 - .75 * u, 8.55, GZ + .16 * u + .30 * math.sin(PI * u)); g.arm.rotation_euler = (0, -1.45 * u, 0); g.arm.keyframe_insert('location', frame=f); g.arm.keyframe_insert('rotation_euler', frame=f)
    title('1 - 0', 32, (0, 11.2, GZ + 4.1), 1.5, YT(), 1.6, 5)
    cam([(1, (2.1, 3.6, 1.1), (.35, 9, 1.75), 36), (h, (1.9, 4.2, .95), (.5, 9, 1.75), 38), (N, (1.2, 2.6, .9), (.1, 9, 2.5), 36)])
def jump(f, c, h=.55, d=9): u = (f - c) / d; return h * max(0, 1 - u * u)
def z08(N):   # 19': the header
    field(N, near=(0, 4, 4), goal_=True, grass=9000); hit = 34; m = man06('mm', False)
    def arms(a, up=.12):
        def g(f, p):
            k = smooth((f - hit + 16) / 9) * (1 - smooth((f - hit - 8) / 10)); lean(p, -.22 * k + .55 * smooth((f - hit + 4) / 5) * (1 - smooth((f - hit - 4) / 9)))
            for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P[f'upperarm01.{sd}'] + V((s * .42, -.12, up)), elbow=V((s, .4, -.4)), w=k)
            return p
        return g
    Pm = go(m, N, .1, 3.7, lambda f: min(f, 26) / 24 * 1.0, lambda f: PI, lambda f: 1 - smooth((f - 20) / 6), arms(m), lambda f: (0, jump(f, hit, .62, 10))); c = Pm[hit - 1]['head'] + V((.0, .14, .14)); z = man06('f2', False, 'def'); go(z, N, .95, 4.6, None, lambda f: PI - .5, post=arms(z), extra=lambda f: (0, jump(f, hit + 1, .30, 8)))
    o = ball(); e = V((-1.5, 9.4, GZ + 1.5)); q = [V((-4.6, 6.6, GZ + 2.2)).lerp(c, f / hit) + V((0, 0, 1.6 * math.sin(PI * f / hit))) if f <= hit else c.lerp(e, min(1, (f - hit) / 16)) if f < hit + 16 else e + V((0, .03 * (f - hit - 16) ** .5, -min(e.z - GZ - .11, .012 * (f - hit - 16) ** 2))) for f in range(1, N + 1)]; path_ball(o, q); trail(q[hit:hit + 16] and q[:hit + 16] + [q[hit + 15]] * (N - hit - 16), N, (1, .5, .06), r=.018, tail=1.6); spark(c, hit, 14)
    title("19'", 5, (-2.4, 9.8, GZ + 4.5), 1.5, YT(), 1.6); title('1 - 1', 69, (.5, 9.7, GZ + 3.1), 1.5, WT(), 1.6, 5); cam([(1, (1.5, -1.6, 1.0), (0, 4.6, 1.95), 38), (hit, (1.1, -.2, .9), (0, 4.8, 1.95), 40), (N, (.6, -1.4, .9), (-.1, 5.4, 2.5), 38)])
def z09(N):   # extra time
    field(N, near=(0, -3, 3), cols=30); zc = board06(N, [(1, "91'")] + [(8 + i * 3, f"{92 + i}'") for i in range(16)] + [(58, "108'")]); title('EXTRA TIME', 14, (0, -.2, GZ + 3.75), .52, WT(), 1.2); cam([(1, (1.3, -9.0, 1.8), (0, -.4, zc + .45), 40), (N, (-.1, -7.3, 2.0), (0, -.4, zc + .35), 40)])
def z10(N):   # the shirt is held, words are said
    field(N, near=(0, 0, 3)); z, m = man06('zz'), man06('mm'); ph = lambda f: f / 24 * .62; Pz = go(z, N, -.16, 1.6, ph, post=lambda f, p: turnhead(p, .0 + .25 * smooth((f - 44) / 10))); 
    def hold(f, p):
        k = smooth(f / 10 + .5) * (1 - smooth((f - 40) / 9)); L_ = m.arm.location if False else None; q = Pz[f - 1]; hipm = V((.30, 2.02 + Pz[f - 1]['root'].y - Pz[0]['root'].y, GZ)); t1 = q['spine02'] + V((.235, -.09, -.02)) - hipm; W, P = m.fk(*p); p = m.reach(*p, 'R', t1, elbow=V((.1, .3, -1)), hand=(V((-.75, -.6, 0)).normalized(), V((-.5, .8, 0)).normalized()), w=k); return turnhead(p, -.30)
    Pm = go(m, N, .30, 2.02, ph, post=hold); face(z, 1, browdn=.5); face(z, 50, browdn=.9); face(m, 1, browdn=.3, smile=.2); talk(m, 45, 66, 3, 5, .9); y0, y1 = Pz[0]['root'].y, Pz[-1]['root'].y; cam([(1, (.6, y0 - 2.9, 1.35), (.08, y0, 1.35), 42), (N, (.35, y1 - 1.9, 1.5), (.10, y1, 1.52), 46)])
def z11(N):   # walks on ... stops ... turns
    field(N, near=(0, 0, 3)); z, m = man06('zz'), man06('mm', False); st_ = 30; Pz = go(z, N, 0, 1.6, lambda f: min(f, st_) / 24 * .95, lambda f: 2.75 * smooth((f - 47) / 14), lambda f: 1 - smooth((f - st_ + 7) / 7), post=lambda f, p: turnhead(nod(p, .22 * smooth((f - 24) / 8) * (1 - smooth((f - 44) / 6))), .8 * smooth((f - 41) / 8) * (1 - smooth((f - 54) / 8)))); go(m, N, .75, 3.6, lambda f: min(f, 50) / 24 * .45, lambda f: 0, lambda f: 1 - smooth((f - 44) / 8)); face(z, 1, browdn=.6); face(z, 34, browdn=1.); blink(z, 36); h = Pz[-1]['head']; y0 = Pz[0]['root'].y
    cam([(1, (-.6, y0 - 3.2, 1.3), (.05, y0, 1.45), 44), (st_, (-.35, h.y - 2.1, h.z - .1), (.03, h.y, h.z - .12), 48), (N, (-.3, h.y - 1.75, h.z - .05), (.05, h.y, h.z - .1), 48)])
def z12(N):   # the headbutt
    field(N, near=(0, 0, 3), grass=11000); z, m = man06('zz'), man06('mm'); P, Pm, c = headbutt(N, 28, z, m, slow=1.1); face(z, 1, browdn=1.); face(m, 1, smile=.25); face(m, 27, smile=.2); face(m, 29, smile=0, open=1, browup=.8); spark(c, 28, 26)
    cam([(1, (-.7, -4.6, .8), (-.55, 0, 1.15), 38), (28, (-.1, -3.7, .75), (-.15, 0, 1.15), 40), (N, (.3, -4.2, .8), (.25, 0, .85), 38)])
def z13(N):   # RE-HOOK: the referee saw nothing
    field(N, near=(0, 0, 3)); r = man06('ref'); Pr = go(r, N, -.35, -.2, lambda f: f / 24 * .55, post=lambda f, p: turnhead(p, -.35 + .5 * smooth((f - 30) / 14))); face(r, 1, browup=.1); face(r, 40, browup=.6); blink(r, 24); blink(r, 50); m, z = man06('mm', False), man06('zz', False); go(m, N, 1.05, 4.2, None, lambda f: -PI / 2); m.arm.animation_data_clear() if False else None
    for f in (1, N): m.arm.rotation_euler = (-1.5, 0, -PI / 2); m.arm.location = (.75, 4.0, GZ + .13); m.arm.keyframe_insert('location', frame=f); m.arm.keyframe_insert('rotation_euler', frame=f)
    for fc in curves(m.arm):
        if fc.data_path in ('location', 'rotation_euler') and fc.array_index in (0, 1, 2): v = {'location': (.75, 4.0, GZ + .13), 'rotation_euler': (-1.5, 0, -PI / 2)}[fc.data_path][fc.array_index]; [setattr(k, 'co', (k.co[0], v)) for k in fc.keyframe_points]
    go(z, N, .2, 4.1, None, lambda f: PI / 2 - .4); title('DID NOT SEE IT!', 28, (-.25, 5, GZ + 3.95), .52, RT(), 1.5); y = Pr[0]['root'].y; cam([(1, (.5, y - 2.9, 1.5), (.1, y + .5, 1.55), 40), (N, (.25, y - 3.7, 1.45), (.05, y, 1.95), 40)])
def z14(N):   # the fourth official did
    field(N, near=(0, 0, 3), grass=5000); a = man06('four'); headphones(a); mc = lathe('boom', [(0, 0), (.004, 0), (.004, .11), (.010, .112), (.010, .135), (0, .138)], mat('hp', (.015, .015, .018), .4), 10); c_, rx, ry, h_ = C.headbox(a); mc.matrix_basis = M.Translation((rx + .012, c_.y + .0, c_.z - .03)) @ V((0, 0, 1)).rotation_difference(V((-.42, -.80, -.42))).to_matrix().to_4x4(); attach(mc, a, 'head')
    def ear(f, p): W, P = a.fk(*p); k = smooth(f / 14); h = P['head']; return a.reach(*p, 'L', h + V((.185, -.03, -.085)), elbow=V((.8, -.3, -1)), hand=(V((-.30, .0, 1)).normalized(), V((-1, 0, 0))), w=k)
    P = go(a, N, 0, 0, None, post=ear); face(a, 1, browdn=.4, browup=.0); talk(a, 24, 58, 4, 2, .5); talk(a, 68, 88, 3, 6, 1.); face(a, 66, browup=0, browdn=.3); face(a, 72, browup=.6, browdn=.0); blink(a, 20); blink(a, 63); title('4TH OFFICIAL', 28, (.1, 5, GZ + 4.75), .55, WT(), 1.4); title('"I SAW IT!"', 68, (.1, 4.9, GZ + 3.85), .74, YT(), 1.4); h = P[0]['head']; cam([(1, (-.5, -2.2, 1.6), (.03, 0, h.z - .05), 48), (27, (-.06, -2.85, 1.5), (.02, 0, h.z + .20), 45), (N, (-.02, -2.75, 1.5), (.02, 0, h.z + .20), 45)])
def z15(N):   # red
    field(N, near=(0, 0, 3), grass=5000); r = man06('ref'); K_ = mat('red', (.85, .005, .01), .35, emit=.5)
    def up(f, p): W, P = r.fk(*p); k = smooth((f + 1) / 6); return r.reach(*p, 'R', P['upperarm01.R'] + V((-.10, -.16, .52)), elbow=V((-1, -.2, -.1)), hand=(V((0, -.1, 1)).normalized(), V((0, -1, 0))), w=k)
    P = go(r, N, 0, 0, None, post=up); r.curl(.7, 'R'); face(r, 1, browdn=.8); o = box('card', (0, 0, 0), (.13, .006, .18), K_, .002)
    for f, q in enumerate(P, 1): o.location = q['finger3-1.R'] + V((0, -.03, .10)); o.keyframe_insert('location', frame=f)
    h = P[0]['head']; title('RED CARD', 5, (-.38, 4.5, GZ + 5.0), .68, WT(), 1.4, 4); cam([(1, (.35, -2.4, 1.25), (-.08, 0, h.z + .20), 42), (N, (.15, -2.8, 1.2), (-.05, 0, h.z + .32), 42)])
def z16(N):   # and it is over
    field(N, near=(0, 1, 3), key=(.95, .1, -.4), warm=.45, sky=3.5); a = man06('zz', False); P = go(a, N, 0, .4, lambda f: f / 24 * .8, lambda f: PI, post=lambda f, p: nod(p, .55)); y0, y1 = P[0]['root'].y, P[-1]['root'].y; cam([(1, (.35, y0 - 2.8, 1.3), (0, y0, 1.35), 42), (N, (.1, y1 - 4.2, 1.5), (0, y1, 1.55), 42)])
def z17(N):   # Italy win the shoot-out
    field(N, near=(0, 0, 4)); A.confet(N, (0, -.3), 170); a = man06('i1'); place(a, 0, 0); P = act(a, N, '113_21', 1., speed=.6, post=overhead(a, w=.13, dz=.40, ramp=(1, 12))); face(a, 1, smile=.9, open=.5); c = trophy('cup', 1.25); follow(c, [q + V((0, -.02, -.02)) for q in mid(P)])
    for w, x, y, t0 in (('mm', -1.0, .5, 1.5), ('i2', 1.0, .6, 6.6), ('i3', -1.9, 1.5, 2.4)): b = man06(w); place(b, x, y, yaw=-x * .15); act(b, N, '79_69', t0, speed=.6); face(b, 1, smile=1, open=.6)
    flagpole('ita', 1.4, N, .95, 4.5, 3.1); title('ITALY', 5, (-.35, 3.2, GZ + 4.75), .85, WT(), 1.3); title('5 - 3', 34, (-.35, 3.1, GZ + 3.75), .95, YT(), 1.3); cam([(1, (-.7, -4.4, 1.2), (0, .1, 1.85), 40), (N, (.1, -5.2, 1.1), (0, .1, 2.35), 40)])
def z18(N):   # and yet the best player of the tournament
    field(N, near=(0, -1, 3), warm=.4, sky=3.5); h = plinth(-.42, -1.0, .92, .5); o = ball('gb', .20); [o.data.materials.__setitem__(i, m) for i, m in enumerate((gold(), mat('gold2', (.75, .40, .06), .28, 1.)))]
    for f in range(1, N + 1): o.location = (-.42, -1.0, h + .27); o.rotation_euler = (.3, 0, f * .035); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    s = lathe('cupst', [(0, 0), (.12, 0), (.10, .03), (.03, .05), (.03, .08), (.09, .10), (0, .10)], gold()); s.location = (-.42, -1.0, h); a = man06('zz'); go(a, N, .36, -.7, None, lambda f: -.18, post=lambda f, p: turnhead(nod(p, .30 * (1 - smooth((f - 50) / 16))), -.45 * (1 - smooth((f - 50) / 16)))); face(a, 1, browdn=.3); face(a, 70, browdn=.1, smile=.12); blink(a, 34); title('GOLDEN BALL', 16, (-.05, 4.2, GZ + 4.35), .66, YT(), 1.4); title('ZIDANE', 66, (-.05, 4.1, GZ + 3.5), .80, WT(), 1.4); cam([(1, (.7, -3.9, 1.3), (0, -1.0, 1.45), 42), (20, (.12, -4.6, 1.3), (0, -.8, 1.92), 42), (N, (-.05, -4.4, 1.3), (0, -.8, 1.95), 42)])
def z19(N):   # ANSWER: the shirt
    z, m, Pz, Pm = duo(N, .46); 
    def shirt_(f, p): k = smooth((f - 50) / 10) * (1 - smooth((f - 92) / 10)); turnhead(p, -.34); W, P = z.fk(*p); return z.reach(*p, 'L', P['spine02'] + V((.10, -.24, .06)), elbow=V((.7, .1, -1)), hand=(V((-.8, .3, .1)).normalized(), V((-.2, 1, 0))), w=k)
    go(z, N, -.46, 0, None, lambda f: PI / 2, post=shirt_); face(z, 1, browdn=.6); talk(z, 58, 76, 3, 1, .9); talk(z, 79, 98, 3, 8, .8); face(m, 1, browdn=.3); blink(m, 40); blink(z, 30); h = Pz[0]['head']; cam([(1, (.70, -2.9, 1.58), (-.02, 0, h.z - .02), 42), (34, (.62, -2.4, 1.6), (-.15, 0, h.z - .04), 44), (N, (.42, -1.65, 1.62), (-.36, 0, h.z - .06), 46)])
def z20(N):   # ANSWER: his own words
    z, m, Pz, Pm = duo(N, .46); face(m, 1, browdn=.2, smile=.1); talk(m, 76, 121, 3, 4, .9); face(m, 74, smile=.2); face(m, 100, smile=.45); face(z, 1, browdn=.5); face(z, 108, browdn=.5); face(z, 116, browdn=1.1); blink(z, 40); blink(m, 28); blink(m, 66); h = Pm[0]['head']; tt = title('MATERAZZI', 5, (.95, 3.4, GZ + 3.45), .46, WT(), 1.2); [(setattr(tt, 'hide_render', h_), tt.keyframe_insert('hide_render', frame=g)) for g, h_ in ((57, False), (58, True))]; cam([(1, (-.70, -2.7, 1.58), (.06, 0, h.z + .12), 42), (72, (-.55, -1.9, 1.62), (.26, 0, h.z + .02), 46), (N, (-.30, -1.3, 1.66), (.42, 0, h.z - .02), 48)])
def z21(N):   # PUSH: the hand
    field(N, near=(0, 5, 4), goal_=True, warm=0, sky=.6, key=(.75, .1, -.6), towers_=False); hit = 50; a, k = man06('ar', False), man06('en', False)
    def fist(f, p): q = smooth((f - hit + 14) / 10); W, P = a.fk(*p); lean(p, -.10 * q); W, P = a.fk(*p); return a.reach(*p, 'L', P['upperarm01.L'] + V((-.06, -.12, .50)), elbow=V((1, -.2, 0)), hand=(V((0, -.2, 1)).normalized(), V((0, -1, 0))), w=q)
    sl = lambda f: hit - 14 + (f - hit + 14) * .5 if f > hit - 14 else f
    Pa = go(a, N, .15, 4.0, lambda f: min(f, 36) / 24 * 1.0, lambda f: PI, lambda f: 1 - smooth((f - 30) / 6), fist, lambda f: (0, jump(sl(f), hit - 7, .62, 11))); a.curl(1.1, 'L')
    def punch(f, p): q = smooth((f - hit + 12) / 9); W, P = k.fk(*p); return k.reach(*p, 'R', P['upperarm01.R'] + V((-.05, -.25, .46)), elbow=V((-1, -.2, 0)), hand=(V((0, -.2, 1)).normalized(), V((0, -1, 0))), w=q)
    c = Pa[hit - 1]['finger3-1.L'] + V((0, .06, .15)); go(k, N, .05, c.y + .75, None, lambda f: 0, post=punch, extra=lambda f: (0, jump(sl(f), hit - 7, .34, 10))); o = ball(); e = V((-.9, 8.6, GZ + .8)); q = [V((-2.2, 2.4, GZ + 3.6)).lerp(c, f / hit) + V((0, 0, 1.2 * math.sin(PI * f / hit))) if f <= hit else c.lerp(e, min(1, (f - hit) / 60)) + V((0, 0, .5 * math.sin(PI * min(1, (f - hit) / 60)))) for f in range(1, N + 1)]; path_ball(o, q, .3); spark(c, hit, 20)
    title('NEXT VIDEO', 74, (-.72, 9.6, GZ + 5.35), .84, WT(), 1.6); title('THE HAND', 92, (-.72, 9.5, GZ + 4.2), 1.0, YT(), 1.6); cam([(1, (2.3, -.6, 1.0), (0, 5.0, 1.8), 38), (hit, (1.7, 1.2, 1.0), (.05, 5.4, 2.0), 40), (N, (1.0, -.4, .9), (.0, 5.6, 2.9), 38)])
def cv(N):
    z, m, Pz, Pm = duo(N, .40); face(z, 1, browdn=1.); face(m, 1, open=.8, browdn=.4); title('KYA KAHA THA?', 1, (-.1, 3.2, GZ + 3.75), .50, YT()); title('ZIDANE 2006', 1, (-.1, 3.2, GZ + 3.15), .42, WT()); h = Pm[0]['head']; cam([(1, (.1, -3.3, 1.35), (0, 0, h.z + .22), 44)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()
