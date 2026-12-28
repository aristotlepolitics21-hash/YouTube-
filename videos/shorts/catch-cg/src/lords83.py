"""World Cup final 1983, Lord's: cast, pavilion, right-arm bowling, two-hander helpers; on top of the 1983 (kapil-cg), 1986 and 1992 toolkits."""
import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(H_, '../../', d, 'src')) for d in ('akram-cg', 'maradona-cg', 'kapil-cg')]
from kit86 import *
import kit06 as K6, shots as S; S.world = K6._w          # daylight world of the cricket shorts
import kit83 as K83, kshots as KS
from kshots import *
from kit83 import copy_tree, crown_mesh
from kit06 import go, talk, lean, lunge, nod, turnhead, idle
from kit86 import dash, wave_arms
AF_ = dict(african=1., asian=0., caucasian=0.); IN2 = (.62, .47, .36); MAROON = (.10, .004, .012); CAPS = dict(kirmani=None)
K83.CAST83.update(madan=('mcm', PK, 'short02', (.03,) * 3, .50, (.66, .50, .38), None), yash=('ycm', PK, 'short01', (.03,) * 3, .52, IN2, None),
    viv=('yaf', AF_, 'short01', (.03,) * 3, .52, None, None), gre=('maf', AF_, 'short01', (.03,) * 3, .55, None, None), wi1=('maf', AF_, 'short01', (.05,) * 3, .60, None, None), wi2=('yaf', AF_, 'short01', (.03,) * 3, .47, None, None),
    o1=('ycm', CA, 'short04', (.30, .20, .11), .50, None, None), o2=('ycm', CA, 'short04', (.22, .15, .09), .55, None, None), nz=('mcm', CA, 'short02', (.25, .17, .10), .5, None, None),
    f1=('ycm', PK, 'short04', (.03,) * 3, .42, TONE, None), f2=('ycm', CA, 'short04', (.36, .24, .13), .45, None, None), f3=('mcm', PK, 'short02', (.03,) * 3, .55, IN2, None), f4=('yaf', AF_, 'short01', (.03,) * 3, .45, None, None))
CAPOF = dict(viv=MAROON, wi1=MAROON, wi2=MAROON, gre=MAROON)
_man, _tr = K83.man83, K83.trousers
def man(who, bat_=False, face_=True, col=None, legs_=None):
    w0 = K83.WH; K83.WH = col or w0
    if legs_: K83.trousers = lambda arm, add, c, *a, **k: _tr(arm, add, legs_, *a, **k)
    a = _man(who, bat_, face_); K83.WH, K83.trousers = w0, _tr
    if who in CAPOF: cap(a, CAPOF[who])
    return a
_ff = K92.flag_png
def flag_png(k, w=900):
    if k != 'win': return _ff(k, w)
    from PIL import Image, ImageDraw
    f = '/root/work/flag_win.png'; h = w * 2 // 3; im = Image.new('RGB', (w, h), (110, 10, 30)); d = ImageDraw.Draw(im); c = (w / 2, h / 2); r = h * .33      # simplified West Indies cricket flag: palm, sun and stumps on maroon
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(120, 190, 235), outline=(250, 200, 40), width=10); d.ellipse((c[0] + r * .12, c[1] - r * .62, c[0] + r * .56, c[1] - r * .18), fill=(255, 205, 30)); d.chord((c[0] - r * .82, c[1] + r * .28, c[0] + r * .82, c[1] + r * 1.1), 180, 360, fill=(235, 205, 130))
    d.line((c[0] - r * .1, c[1] + r * .45, c[0] - r * .22, c[1] - r * .3), fill=(110, 65, 25), width=14)
    for i in range(7): t = PI * (.05 + i * .15); e = (c[0] - r * .22 + r * .55 * math.cos(t), c[1] - r * .3 - r * .32 * math.sin(t) + r * .18); d.line((c[0] - r * .22, c[1] - r * .3, *e), fill=(20, 120, 45), width=17)
    for i in range(3): x = c[0] + r * (.18 + i * .13); d.line((x, c[1] + r * .5, x, c[1] + r * .02), fill=(245, 235, 210), width=9)
    im.save(f); return f
K92.flag_png = flag_png
def side_stand(sg, rows, cols, N):
    old = set(bpy.data.objects); e = crowd(cols, rows, 0, 16.5, -.2, seed=9 + sg); cheer(e, 1, N); q = link(bpy.data.objects.new('side', None)); q.rotation_euler.z = -sg * PI / 2
    for o in set(bpy.data.objects) - old - {q}: o.parent = q
def pavilion(y=36.):
    """red-brick Victorian pavilion with two towers and white balconies (reconstruction)"""
    Bk = mat('brick', (.36, .105, .055), .85, bump=(30, .3)); Wt = mat('pwhite', (.80, .78, .72), .6); Dk = mat('pdark', (.02, .018, .016), .4); Sl = mat('slate', (.10, .11, .13), .7)
    box('pbody', (0, y, 4.1), (17, 2.4, 8.2), Bk, .03); box('proof', (0, y, 8.35), (17.4, 2.8, .25), Wt, .03)
    for z in (3.4, 5.7):
        box('pop', (0, y - 1.2, z + .75), (13.4, .12, 1.45), Dk, .01); box('pbal', (0, y - 1.62, z - .10), (13.8, .85, .14), Wt, .01); box('prail', (0, y - 2.0, z + .52), (13.8, .07, .08), Wt, .01)
        for i in range(47): box('pb', (-6.8 + i * .2957, y - 2.0, z + .22), (.05, .05, .58), Wt, 0)
        for i in range(8): box('pcol', (-6.8 + i * 1.943, y - 1.9, z + .70), (.15, .15, 1.5), Wt, .01)
    for sx in (-1, 1):
        box('ptw', (sx * 8.6, y - .3, 4.9), (3.3, 3.1, 9.8), Bk, .03); box('pcr', (sx * 8.6, y - .3, 9.9), (3.7, 3.5, .22), Wt, .02)
        for z in (3.9, 6.1, 8.3):
            for dx in (-.75, .75): box('pwf', (sx * 8.6 + dx, y - 1.87, z), (.86, .06, 1.36), Wt, .01); box('pwn', (sx * 8.6 + dx, y - 1.91, z), (.66, .06, 1.16), Dk, .01)
        t = lathe('ptop', [(0, 0), (2.35, 0), (1.55, .55), (.55, 1.45), (.10, 1.7), (.06, 2.7), (0, 2.7)], Sl, 4); t.location = (sx * 8.6, y - .3, 10.0); t.rotation_euler.z = PI / 4
        for q in t.data.polygons: q.use_smooth = False
def lords(N=60, near=(0, -8, 4), grass=7000, ends=(1,), sky=.6, wk=True, key=(.85, .1, -.5), sides=(), rows=3, cols=34, warm=0, strip=True, pav=True, sx_=14.):
    world(sky, warm=warm, sun_rot=key); grid_floor(); island('field', sx_, 15.2, GZ, grass_mat(), soil(), rough=.02, sq=3.4, seed=2, n=160); z = GZ + .006
    if strip:
        st = texmat('strip', 'Ground054', .35, tint=(1.0, .92, .72), bump=.35, val=1.5, sat=.7); box('strip', (0, 0, z), (2.6, 18.6, .012), st, 0)
        for y, sg in ((-8, 1), (8, -1)): line((-1.1, y), (1.1, y), z + .010, .045); line((-1.3, y + sg * 1.05), (1.3, y + sg * 1.05), z + .010, .045); [line((x, y - .8), (x, y + 1.05), z + .010, .045) for x in (-1.1, 1.1)]
    if grass: tufts(sx_ - .5, 14.4, GZ, grass, near=near, ymin=-14.4, skip=(lambda x, y: abs(x) < 1.34 and abs(y) < 9.4) if strip else None)
    F_ = mat('fence', (.85, .85, .83), .6)
    for e in ends: stand(e, rows=rows, cols=cols, N=N); box('fence', (0, e * 15.7, .62), (cols * .62 + 2, .05, .75), F_, .01)
    for s_ in sides: side_stand(s_, rows, cols, N); box('fence', (s_ * 15.7, 0, .62), (.05, cols * .62 + 2, .75), F_, .01)
    if 1 in ends and pav: pavilion()
    r = random.Random(3); T0 = link(bpy.data.objects.new('T0', None)); cr = crown_mesh(); cr.parent = T0; tk = lathe('trunk', [(0, 0), (.17, 0), (.12, 1.4), (.08, 2.4), (0, 2.4)], mat('bark', (.13, .075, .04), .9, bump=(25, .7)), 12); tk.parent = T0; T0.location.y = -300; g_ = mat('bank', (.035, .12, .015), .9, bump=(6, .6))
    for e in ends:
        for i in range(-9, 10):
            x = i * 3.6 + r.uniform(-.7, .7)
            if not (e == 1 and pav and abs(x) < 11.5): copy_tree(T0, (x, e * (27 + r.uniform(0, 4)), 0), r.uniform(1.3, 1.9), r.uniform(0, 6))
        box('bank', (0, e * 38.5, .6), (90, 1, 3.4), g_, .1)
    for s_ in sides:
        for i in range(-8, 9): copy_tree(T0, (s_ * (21 + r.uniform(0, 3)), i * 3.7, 0), r.uniform(1.3, 1.8), r.uniform(0, 6))
        box('bank', (s_ * 26, 0, .6), (1, 80, 3.4), g_, .1)
    if wk and strip: stumps(0, 8, GZ + .012)
K83.kent = KS.kent = kent = lords; K83.man83 = KS.man83 = man83 = man
def bowlR(a, taus, x, y):
    """right-arm fast: the left-arm action mirrored"""
    place(a, x, y); a.curl(1.0, 'R'); out = []
    for f, t in enumerate(taus, 1): w, P = a.key(f, mirror(bowl_pose(a, t))); M_ = M.Translation(a.arm.location); out.append({k: M_ @ P[k] for k in ('head', 'finger3-1.R', 'finger3-2.R', 'spine02', 'root')})
    return out
def holdball(o, P, side='R', off=(0, -.03, .03), f1=None):
    for f, p in enumerate(P, 1):
        if f1 and f > f1: break
        o.location = p[f'finger3-1.{side}'] + V(off); o.keyframe_insert('location', frame=f)
    linear(o)
def give(a, side, to, w, up=(0, 0, 1)):
    """hand to an offset (actor frame) from the shoulder, palm up"""
    def g(f, p): W, P = a.fk(*p); return a.reach(*p, side, P[f'upperarm01.{side}'] + V(to), elbow=V((1 if side == 'L' else -1, .2, -1)), hand=(V((0, -1, .1)).normalized(), V(up)), w=w(f) if callable(w) else w)
    return g
def chain(*fs):
    def g(f, p):
        for h in fs: p = h(f, p) or p
        return p
    return g
def ride(objs, N, pos):
    """titles that travel with the camera"""
    e = link(bpy.data.objects.new('ride', None))
    for f in range(1, N + 1): e.location = pos(f); e.keyframe_insert('location', frame=f)
    linear(e)
    for o in objs: o.parent = e
def shake(k=.28, s=.55, w=lambda f: 1): return lambda f, p: turnhead(p, k * math.sin(f * s) * w(f))
def catcher(a, f0, f1, back=0., d=(0, -.40, .30)):
    """both hands cupped under the ball; head tipped back, looking over the shoulder"""
    def g(f, p):
        k = smooth((f - f0) / (f1 - f0)); turnhead(p, back * (1 - .75 * k)); nod(p, -.42 - .12 * k)
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, (P['upperarm01.L'] + P['upperarm01.R']) / 2 + V((s * .062, 0, 0)) + V(d), elbow=V((s * .8, .1, -1)), hand=(V((-s * .15, -.55, .85)).normalized(), V((0, .85, .55)).normalized()), w=k)
        return p
    return g
