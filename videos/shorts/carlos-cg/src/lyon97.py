"""Lyon, 3 June 1997: floodlit football ground, yellow and blue kits, the free kick that bends; on top of the Durban short's night stadium.
Players are generic MakeHuman people with plain kits, never a likeness of a real face. Goal and distance are in real metres (7.32 x 2.44, kick 35 m out)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../yuvraj-cg/src'))
import durban07 as D7
from durban07 import *
import people as PP, cast as CS
YEL, GRN, BRB, WHT, FRB, FRR, GKC = lin(250, 205, 20), lin(0, 120, 60), lin(20, 60, 170), (.80, .80, .78), lin(20, 45, 140), lin(200, 25, 40), lin(70, 78, 88)
GY = 24.; GW, GH = 7.32, 2.44; KX, KY = -.6, GY - 35.; BR = .11      # goal line, goal, kick spot, ball radius
AFR, CAU, MIX = dict(african=1., asian=0., caucasian=0.), dict(african=0., asian=0., caucasian=1.), dict(african=.5, asian=.1, caucasian=.4)
# who: kit, number, name on the back, skin, race, hair, hair tint, body
CAST = dict(rc=('bra', 6, 'R. CARLOS', 'yaf', MIX, 'short01', (.05,) * 3, dict(age=.46, height=.36, muscle=.74, weight=.47)),
            b1=('bra', 9, None, 'yaf', MIX, 'short01', (.05,) * 3, dict(age=.44, muscle=.66)), b2=('bra', 8, None, 'maf', AFR, 'short01', (.05,) * 3, dict(age=.5)), b3=('bra', 5, None, 'ycm', MIX, 'short04', (.05,) * 3, dict(age=.48)),
            f1=('fra', 7, None, 'ycm', CAU, 'short02', (.10, .08, .06), dict(age=.5)), f2=('fra', 4, None, 'maf', AFR, 'short01', (.05,) * 3, dict(age=.5, height=.62)), f3=('fra', 10, None, 'mcm', CAU, 'short01', (.08, .06, .05), dict(age=.5, height=.58)), f4=('fra', 5, None, 'mcm', CAU, 'short04', (.10, .08, .06), dict(age=.5)), f5=('fra', 2, None, 'yaf', AFR, 'short01', (.05,) * 3, dict(age=.46, height=.6)),
            gk=('gk', 16, 'BARTHEZ', 'ycm', CAU, None, (.05,) * 3, dict(age=.48, height=.54)), ref=('ref', None, None, 'mcm', CAU, 'short02', (.10, .08, .06), dict(age=.62)), bb=('bb', None, None, 'ycm', CAU, 'short04', (.2, .14, .09), dict(age=.40, height=.40, muscle=.45)))
KIT = dict(bra=(YEL, GRN, BRB, WHT, GRN, GRN), fra=(FRB, WHT, WHT, FRR, WHT, WHT), gk=(GKC, (.012,) * 3, (.014,) * 3, (.014,) * 3, None, WHT), ref=((.014,) * 3, WHT, (.014,) * 3, (.014,) * 3, None, WHT), bb=(lin(210, 212, 216), lin(20, 45, 140), lin(20, 45, 140), WHT, None, FRB))      # shirt, collar, shorts, socks, sock top, ink
def shirt97(o, arm, base, trim, ink, num, name):
    """plain shirt with collar and cuffs, number (front small, back big) and name on the back"""
    from mathutils.kdtree import KDTree
    bd = [p for p in PP.boundary(o) if p.z > bone(arm, 'spine03').z]; kd = KDTree(len(bd)); [kd.insert(p, i) for i, p in enumerate(bd)]; kd.balance(); S_ = bone(arm, 'upperarm01.L')
    me = o.data; T_ = [1. if kd.find(o.matrix_world @ v.co)[2] < .021 else 0. for v in me.vertices]; loosen(o, S_.z - .14, .34, .034, .026); dress_shirt(o, arm)
    attr(o, 'trim', T_ if len(T_) == len(me.vertices) else [0.] * len(me.vertices)); yc = bone(arm, 'spine02').y - .01; attr(o, 'dec', [(p.x, p.z - (S_.z - .16), p.y - yc) for p in (o.matrix_world @ v.co for v in me.vertices)], 'FLOAT_VECTOR')
    m = fabric(o.name, base); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    def mt(op, *q):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate(q): L(v, n.inputs[i]) if hasattr(v, 'node') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    def mix(f, a, b):
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(f, x.inputs['Factor'])
        for k, v in (('A', a), ('B', b)): L(v, x.inputs[k]) if hasattr(v, 'node') else setattr(x.inputs[k], 'default_value', (*v, 1))
        return x.outputs['Result']
    at = N('ShaderNodeAttribute'); at.attribute_name = 'dec'; sp = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], sp.inputs[0]); X, Z, Y_ = sp.outputs; front, back = mt('LESS_THAN', Y_, 0.), mt('GREATER_THAN', Y_, 0.); ta = N('ShaderNodeAttribute'); ta.attribute_name = 'trim'; out = mix(mt('GREATER_THAN', ta.outputs['Fac'], .5), base, trim)
    rgb = tuple(int(255 * max(0, min(1, c)) ** (1 / 2.2)) for c in ink)
    for lab, sg, sd, w, h, dz in ((name, -1, back, .40, .24, .070), (num and f'{num}', -1, back, .78, .468, -.105), (num and f'{num}', 1, front, .34, .204, -.03)):
        if not lab: continue
        cx = N('ShaderNodeCombineXYZ'); L(mt('ADD', mt('MULTIPLY', X, sg / w), .5), cx.inputs[0]); L(mt('ADD', mt('MULTIPLY', mt('SUBTRACT', Z, dz), 1 / h), .5), cx.inputs[1]); t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(label(lab, rgb), check_existing=True); t.extension = 'CLIP'; L(cx.outputs[0], t.inputs[0]); out = mix(mt('MULTIPLY', t.outputs['Alpha'], sd), out, t.outputs['Color'])
    L(out, nt.nodes['Principled BSDF'].inputs['Base Color']); crease(m); setmat(o, m)
def label(s, rgb):
    from PIL import Image, ImageDraw, ImageFont
    f = f'/root/work/l97_{s.replace(" ", "_")}_{rgb[0]}_{rgb[1]}.png'
    if os.path.exists(f): return f
    W, H = 1600, 960; im = Image.new('RGBA', (W, H), (*rgb, 0)); d = ImageDraw.Draw(im); k = 620 if s.isdigit() else 210
    while ImageFont.truetype(K92.FB, k).getlength(s) > W * .74: k -= 4
    d.text((W / 2, H / 2), s, (*rgb, 255), ImageFont.truetype(K92.FB, k), anchor='mm'); t = f'{f}.{os.getpid()}.png'; im.save(t); os.replace(t, f); return f
def dress_shirt(o, arm):
    sh = bone(arm, 'upperarm01.L'); sd = hash(arm.name) % 97
    def f(p, n):
        low = smooth((sh.z - .10 - p.z) / .45); q = V((p.x * 7 + sd, p.y * 7, p.z * 2.2)); w = NZ.noise(q * .7) * .5; a_ = ridge(q + V((w, w, 0)), 1.7); s = 1 if p.x > 0 else -1; k = V(((p.x * s * .8 + p.z * .6) * 9, p.y * 6 + s * 5, (p.z * .8 - p.x * s * .6) * 2.5 + sd)); b_ = ridge(k, 1.6); arm_ = smooth((abs(p.x) - sh.x) / .05); h = a_ * low + b_ * (1 - low) * .8 + arm_ * .3 * ridge(V((p.x * 22, p.y * 9, p.z * 9))); return h * (.012 + .010 * low) + .004 * low, .25 + .75 * min(1, h)
    sculpt(o, f, 0)
def man97(who, name=None, face_=False):
    kit, num, nm, sk, race, hair, hk, mac = CAST[who]; sh_, tr_, st_, so_, top_, ink = KIT[kit]
    arm, body, parts, add = human(name or who, {**CS.BASE, 'race': dict(race), **mac}, CS.SK[sk], hair=hair); sh = PP.shirt(arm, add, sh_, tr_); shirt97(sh, arm, sh_, tr_, ink, num, nm); tr = PP.trousers(arm, add, st_, None, len_=.52); hip = bone(arm, 'upperleg01.L')
    def g(p, n): s = 1 if p.x > 0 else -1; q = V((p.x * 11 + s * 4, p.y * 11, p.z * 3)); h = ridge(q, 1.6); return h * .014 + .008 * smooth((hip.z - p.z) / .15), .3 + .7 * h
    sculpt(tr, g, 0); [crease(m) for m in tr.data.materials]; PP.boots(arm, add, sock=so_); PP.unhide(body); PP.bake_keys(body); PP.socks(arm, body, so_, [(0, .035, top_)] if top_ else None); PP.tuck(body, [sh, tr]); CS.fin(parts, hk); a = CS.Actor(arm); a.curl(.35); a.body = body; a.parts = parts; a.headup = .12; return a
# ---------------------------------------------------------------- the ground
_t, _wv = D7.tufts, D7.waving
D7.tufts = lambda *a, skip=None, **k: _t(*a, **k)
D7.waving = lambda k, *a, **q: _wv({'ind': 'fra', 'eng': 'bra'}.get(k, k), *a, **q)
_fl = K92.flag_png
def flag_png(k, w=900):
    if k not in ('fra', 'bra'): return _fl(k, w)
    from PIL import Image, ImageDraw
    f = f'/root/work/flag97_{k}.png'; h = w * 2 // 3; im = Image.new('RGB', (w, h), (255,) * 3); d = ImageDraw.Draw(im)
    if k == 'fra': d.rectangle((0, 0, w // 3, h), fill=(0, 40, 150)); d.rectangle((2 * w // 3, 0, w, h), fill=(230, 30, 45))
    else: d.rectangle((0, 0, w, h), fill=(0, 140, 65)); d.polygon([(w * .08, h / 2), (w / 2, h * .09), (w * .92, h / 2), (w / 2, h * .91)], fill=(255, 210, 0)); r = h * .25; d.ellipse((w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), fill=(0, 40, 120)); d.arc((w / 2 - r * 1.5, h / 2 - r * .35, w / 2 + r * 1.5, h / 2 + r * 2.4), 205, 335, fill=(255,) * 3, width=14)
    t = f'{f}.{os.getpid()}.png'; im.save(t); os.replace(t, f); return f
K92.flag_png = flag_png
D7.BOARDS = ('ads97', ('LYON 1997', 'TOURNOI DE FRANCE', 'FRANCE v BRAZIL', 'STADE DE GERLAND', '3 JUNE 1997', 'LYON 1997'))
D7.RA, D7.RS, D7.RB = 37., 39.5, 36.
def gerland(N, look=90, span=80, near=(0, 0, 4), net=True, grass=12000, **k):
    D7.kings(N, look, span, near, grass, wk=False, **k)
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in ('strip', 'line', 'rope'): bpy.data.objects.remove(o)
    b = bpy.data.materials.get('blade')
    if b:
        for n in b.node_tree.nodes:
            if n.type == 'VALTORGB': n.color_ramp.elements[0].color = (.85,) * 3 + (1,)
        for n in b.node_tree.nodes:
            if n.type == 'MIX':
                for i in n.inputs:
                    if i.type == 'RGBA' and not i.is_linked and i.name == 'A': i.default_value = (.21, .33, .085, 1)
        b.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.21, .33, .085, 1)
    z = GZ + .012; w = .12; line((-33, GY), (33, GY), z, w); [line((s * 33, GY), (s * 33, -30), z, w) for s in (-1, 1)]
    for x, d in ((20.16, 16.5), (9.16, 5.5)): line((-x, GY - d), (x, GY - d), z, w); [line((s * x, GY), (s * x, GY - d), z, w) for s in (-1, 1)]
    a0 = math.asin(5.5 / 9.15); arc((0, GY - 11), 9.15, PI + a0, 2 * PI - a0, z, w); s = lathe('spot', [(0, 0), (.11, 0), (.11, .004), (0, .004)], bpy.data.materials['chalk'], 20); s.location = (0, GY - 11, z)
    ob = goal(GY, GZ, GW, GH, 2.0); net_solid(ob) if net else None; return ob
# ---------------------------------------------------------------- the ball
POST = V((GW / 2 - .02, GY, GZ + .62))      # inside of the post on the kicker's right
def flight(u, bend=4.3, straight=False):
    """position on the way to the post, u = 0..1 of the distance; straight=True: same ball without spin"""
    pk = 1.5 / 2.35; G_ = lambda u: u ** 1.5 * max(0, 1 - u) ** .85 / (pk ** 1.5 * (1 - pk) ** .85); X_ = lambda u: KX + (POST.x - KX) * u + bend * G_(u); x = X_(u)
    if straight and u > .30: x = X_(.30) + (u - .30) * (X_(.301) - X_(.299)) / .002      # leaves on the tangent
    z = GZ + BR + 4 * 1.55 * u * (1 - u) * (1 - .35 * u) + (POST.z - GZ - BR) * u; return V((x, KY + (GY - .05 - KY) * u, z))
def after(t):
    """off the post into the far side of the net; t seconds after the touch"""
    v = V((-7.5, 5.5, 1.0)); p = POST + V((-BR - .05, .0, 0)) + v * min(t, .30); d = max(0, t - .30); p += V((-1.2, .15, 0)) * (1 - math.exp(-d * 3)); p.z = max(GZ + BR, p.z - 4.9 * t * t); return p
def ballkeys(o, pts, spin=.9):
    for f, p in enumerate(pts, 1): o.location = p; o.rotation_euler = (f * .12, .25, f * spin); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    linear(o); return o
def ballat(N, hit, T=1.25, slow=1., s=1., u0=0.):
    """kicked on frame hit (or already u0 on its way), T seconds to the post"""
    q = []
    for f in range(1, N + 1): t = (f - hit) / 24 * slow; u = u0 + t / T; q.append(flight(0) if u <= 0 else flight(u) if u <= 1 else after((u - 1) * T))
    o = ball(); o.scale = (s,) * 3; return ballkeys(o, q), q
KC = '10_02'
def kickL(a, N, hit, spot, yaw=PI, slow=1., post=None):
    """captured free kick, mirrored: the left toe meets the ball on frame hit"""
    n = len(A.clip(KC)['q']) / 60; P_ = lambda t, ref: a.play(KC, .05, t, travel=ref); sp = []
    for i in range(6, int(n * 30)): sp.append(((a.fk(*P_(i / 30, n * .6))[1]['toe1-1.R'] - a.fk(*P_((i - 1) / 30, n * .6))[1]['toe1-1.R']).length, i / 30))
    tc = max(sp)[1]; out = []; rot = Q((0, 0, 1), yaw)
    def pose(t): p = mirror(P_(max(.02, min(n - .05, t)), tc)); return dict(p[0]), p[1].copy()
    p = pose(tc); p[1].z += -a.sole(p); toe = a.fk(*p)[1]['toe1-1.L']; off = V(spot) - rot @ V((toe.x, toe.y, 0)) - rot @ V((0, -.13, 0)); a.arm.location = (off.x, off.y, GZ); a.arm.rotation_euler = (0, 0, yaw)
    for f in range(1, N + 1):
        p = pose(tc + (f - hit) / 24 * slow); p[1].z += -a.sole(p); p = (post(f, p) or p) if post else p; W, P = a.key(f, p); Mw = M.Translation(a.arm.location) @ M.Rotation(yaw, 4, 'Z'); out.append({k: Mw @ P[k] for k in (*KEEP, 'toe1-1.L', 'toe1-1.R')})
    a.tc = tc; a.n = n; return out
def guard(a):
    """forearms crossed over the stomach, as in a wall"""
    def g(f, p):
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, P['root'] + V((-s * .07, -.25 - .03 * (s > 0), .27 + .03 * s)), elbow=V((s, .2, -.6)), hand=(V((-s, -.1, .12)).normalized(), V((0, 1, 0))))
        return p
    return g
def wall(N, who=('f1', 'f2', 'f3', 'f4'), x0=-.9, hop_=None, yaw=0.):
    """four men 9.15 m from the ball"""
    out = []
    for i, w in enumerate(who): a = man97(w, f'w{i}'); g = guard(a); go(a, N, x0 + i * .56, KY + 9.15, None, lambda f: yaw, post=lambda f, p, g=g: g(f, p), extra=(lambda f, i=i: (0, .22 * max(0, 1 - ((f - hop_ - i) / 6) ** 2))) if hop_ else None); out.append(a)
    return out
def main(T, G): H9.main(T, G)
