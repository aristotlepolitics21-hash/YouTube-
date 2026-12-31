"""World Cup semi-final 1999: coloured kits with country names, white ball, electronic scoreboard, left-handed batting; on top of the 1983 final's toolkit."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../catch-cg/src'))
from lords83 import *
import lords83 as L83
from catchshots import catcher, give, chain, holdball, ride, shake
GOLD, BOTTLE, SAG, BEI = (.82, .50, .02), (.005, .10, .035), (.004, .105, .045), (.52, .40, .25)
K83.CAST83.update(klu=('mcm', CA, 'short02', (.38, .26, .14), .50, None, None), don=('ycm', CA, 'short04', (.55, .42, .24), .54, None, None), gib=('ycm', PK, 'short01', (.03,) * 3, .45, IN2, None), sa1=('mcm', CA, 'short04', (.20, .14, .08), .52, None, None),
    fle=('ycm', CA, 'short04', (.34, .24, .13), .50, None, None), gil=('ycm', CA, 'short01', (.12, .08, .05), .47, None, None), war=('mcm', CA, 'short04', (.60, .46, .24), .50, None, None), wau=('mcm', CA, 'short02', (.16, .11, .07), .55, None, None), leh=('ycm', CA, 'short02', (.42, .30, .17), .50, None, None))
SA = ('klu', 'don', 'gib', 'sa1')
def label_png(s, col, edge):
    from PIL import Image, ImageDraw, ImageFont
    f = f'/root/work/lab_{s.replace(" ", "_")}.png'; W, H = 1600, 960; im = Image.new('RGBA', (W, H), (*edge, 0)); d = ImageDraw.Draw(im); k = 330
    while ImageFont.truetype(K92.FB, k).getlength(s) > W * .74: k -= 4
    d.text((W / 2, H * .5), s, (*col, 255), ImageFont.truetype(K92.FB, min(k, 210)), anchor='mm'); im.save(f); return f
def shirt99(o, arm, base, trim, label, ink):
    """plain body, contrast shoulders and sleeve ends, country name on the chest"""
    me = o.data; S_, E = bone(arm, 'upperarm01.L'), bone(arm, 'lowerarm01.L'); top = S_.z + .045; sl = (E.z - S_.z) / (E.x - S_.x); yc = bone(arm, 'spine02').y - .01; A_ = me.attributes.new('band', 'FLOAT', 'POINT'); F = me.attributes.new('dec', 'FLOAT_VECTOR', 'POINT')
    for v in me.vertices:
        p = o.matrix_world @ v.co; x = abs(p.x); zl = top + (sl * (x - S_.x) if x > S_.x else (S_.x - x) * .22); A_.data[v.index].value = max(0, (zl - p.z) * (math.cos(math.atan(sl)) if x > S_.x else 1)); F.data[v.index].vector = (p.x, p.z - (S_.z - .20), 1 if p.y < yc else 0)
    m = fabric(o.name, base); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    def mt(op, *q):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate(q): L(v, n.inputs[i]) if hasattr(v, 'node') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    a = N('ShaderNodeAttribute'); a.attribute_name = 'band'; r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; r.color_ramp.elements.new(.9); L(mt('MULTIPLY', a.outputs['Fac'], 2.), r.inputs[0])
    for e, (z, c) in zip(r.color_ramp.elements, ((0, trim), (.052, (.86, .86, .84)), (.064, base))): e.position = z * 2; e.color = (*c, 1)
    at = N('ShaderNodeAttribute'); at.attribute_name = 'dec'; sp = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], sp.inputs[0]); cx = N('ShaderNodeCombineXYZ'); L(mt('ADD', mt('MULTIPLY', sp.outputs[0], 1 / .40), .5), cx.inputs[0]); L(mt('ADD', mt('MULTIPLY', sp.outputs[1], 1 / .24), .5), cx.inputs[1])
    t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(label_png(label, ink, ink), check_existing=True); t.extension = 'CLIP'; L(cx.outputs[0], t.inputs[0]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(mt('MULTIPLY', t.outputs['Alpha'], mt('GREATER_THAN', sp.outputs[2], .5)), x.inputs['Factor']); L(r.outputs[0], x.inputs['A']); L(t.outputs['Color'], x.inputs['B']); L(x.outputs['Result'], nt.nodes['Principled BSDF'].inputs['Base Color']); setmat(o, m)
def man99(who, bat_=False, face_=True, hel=None, cap_=None):
    sa = who in SA; got = []; p0 = K83.paint
    def cp(o, fn): got.append(o); return p0(o, fn)
    K83.paint = cp; a = L83.man(who, bat_, face_, col=SAG if sa else GOLD); K83.paint = p0
    shirt99(got[0], a.arm, SAG if sa else GOLD, GOLD if sa else BOTTLE, 'SOUTH AFRICA' if sa else 'AUSTRALIA', (250, 200, 40) if sa else (0, 88, 50))
    if bat_ if hel is None else hel: K92.helmet(a, SAG if sa else BOTTLE)
    elif cap_: cap(a, SAG if sa else BOTTLE)
    return a
def whiteball(s=1.5): o = K92.wball(); o.scale = (s,) * 3; return o
def edg(N=60, near=(0, -8, 4), grass=8000, ends=(1,), key=(.85, .1, -.5), sides=(), wk=False, strip=True, rows=8, cols=44, **k):
    lords(N, near=near, grass=grass, ends=ends, key=key, sides=sides, wk=wk, strip=strip, rows=rows, cols=cols, pav=False, **k)
BACK = (.85, .1, PI - .5)      # light for cameras that look towards -y
_ff = K92.flag_png
def flag_png(k, w=900):
    from PIL import Image, ImageDraw
    if k not in ('aus', 'rsa'): return _ff(k, w)
    f = f'/root/work/flag_{k}.png'; h = w * 2 // 3; im = Image.new('RGB', (w, h), (255,) * 3); d = ImageDraw.Draw(im); P = lambda q: [(x * w, y * h) for x, y in q]
    if k == 'rsa':
        d.rectangle((0, 0, w, h / 2), fill=(222, 56, 49)); d.rectangle((0, h / 2, w, h), fill=(0, 35, 149)); d.line(P([(0, 0), (.36, .5), (0, 1)]), fill=(255,) * 3, width=int(h * .36)); d.rectangle((w * .33, h / 3, w, h * 2 / 3), fill=(255,) * 3)
        d.line(P([(-.02, -.03), (.36, .5), (-.02, 1.03)]), fill=(0, 122, 77), width=int(h * .22)); d.rectangle((w * .33, h * .4, w, h * .6), fill=(0, 122, 77)); d.polygon(P([(0, .13), (.285, .5), (0, .87)]), fill=(255, 182, 18)); d.polygon(P([(0, .21), (.225, .5), (0, .79)]), fill=(0, 0, 0))
    else:
        B_ = (0, 0, 139); d.rectangle((0, 0, w, h), fill=B_); W_, R_ = (255,) * 3, (228, 0, 43); a, b = w // 2, h // 2; u = Image.new('RGB', (a, b), B_); e = ImageDraw.Draw(u)
        for p in (((0, 0), (a, b)), ((0, b), (a, 0))): e.line(p, fill=W_, width=int(b * .2)); e.line(p, fill=R_, width=int(b * .07))
        for c, s in ((W_, .33), (R_, .2)): e.rectangle((a / 2 - b * s / 2, 0, a / 2 + b * s / 2, b), fill=c); e.rectangle((0, b / 2 - b * s / 2, a, b / 2 + b * s / 2), fill=c)
        im.paste(u, (0, 0))
        for x, y, r in ((.25, .75, .15), (.75, .83, .07), (.625, .45, .07), (.75, .17, .07), (.86, .37, .07), (.80, .55, .042)): d.polygon([(x * w + h * (r if i % 2 == 0 else r * .45) * math.sin(i * PI / 7), y * h - h * (r if i % 2 == 0 else r * .45) * math.cos(i * PI / 7)) for i in range(14)], fill=W_)
    im.save(f); return f
K92.flag_png = flag_png
def rtitle(s, f, loc, size, m, h=1.2, d=4):
    """title that faces a camera looking towards -y"""
    t = title(s, f, (0, 0, 0), size, m, h, d); e = link(bpy.data.objects.new('e', None)); e.location = loc; e.rotation_euler.z = PI; t.parent = e; return t
def board99(rows, y=-.4, z0=.8, W=3.5, H=2.5):
    """electronic board; rows: (frame on, frame off or None, text, dx, dz from the centre, size, 'w'|'y'|'r')"""
    K_ = mat('sc', (.004, .006, .016), .4); F_ = mat('scf', (.12, .125, .14), .35, .7); zc = GZ + z0 + H / 2; box('bd', (0, y, zc), (W, .16, H), K_, .02)
    for s_, c in (((W + .16, .24, .09), (0, zc + H / 2)), ((W + .16, .24, .09), (0, zc - H / 2)), ((.09, .24, H), (W / 2 + .04, zc)), ((.09, .24, H), (-W / 2 - .04, zc))): box('f', (c[0], y, c[1]), s_, F_, .01)
    for x in (-1.25, 1.25): box('leg', (x, y + .02, GZ + z0 / 2), (.14, .14, z0 + .1), F_, .01)
    MM = dict(w=mat('dw', (.85, .9, 1), .4, emit=1.4), y=mat('dy', (1, .62, .04), .4, emit=2.), r=mat('dr', (1, .05, .03), .4, emit=2.4), g=mat('dg', (.1, 1, .25), .4, emit=1.6))
    for f, e, s, dx, dz, k, m in rows:
        o = text(s, (dx, y - .095, zc + dz), k, MM[m], .004)
        for g, h in [(1, f > 1)] + ([(f - 1, True), (f, False)] if f > 1 else []) + ([(e - 1, False), (e, True)] if e else []): o.hide_render = h; o.keyframe_insert('hide_render', frame=g)
        if f > 1: [(setattr(o, 'scale', (q, q, 1)), o.keyframe_insert('scale', frame=g)) for g, q in ((f, .3), (f + 2, 1.12), (f + 4, 1))]
    return zc
# ---------------------------------------------------------------- left-handed batting: the right-hander's stroke mirrored
FX = lambda v: V((-v.x, v.y, v.z))
def batterL(a, N, keys, x=-.55, y=YS + 1.0, base=((1, 7.1),), look=1.0, back=None):
    BK = K92.BATK; place(a, -x, y, yaw=-PI / 2); a.curl(1.25); b = bat(); b.rotation_mode = 'QUATERNION'; out = []; Mr = M.Translation((x, y, GZ)) @ M.Rotation(PI / 2, 4, 'Z')
    for f in range(1, N + 1):
        t = curve(base, f); p = a.play('124_07', 7.1, t); p = (dict(p[0]), p[1].copy()); p[1].z += -a.sole(p); g = [V([curve([(k, (BK[n] if isinstance(n, str) else n)[i][c]) for k, n in keys], f) for c in range(3)]) for i in (0, 1)]
        D = g[1].normalized(); G = g[0] + V((p[1].x, p[1].y, 0)) + V((0, 0, .004 * math.sin(f * .35))); lk = curve(look, f) if isinstance(look, tuple) else look
        for bn, w in (('neck01', .25), ('neck02', .5), ('neck03', .75), ('head', 1)): p[0][bn] = Q((0, 0, 1), 1.25 * w * lk) @ Q((1, 0, 0), .10)
        for sd, off, s_ in (('L', .065, 1), ('R', -.065, -1)): p = a.reach(*p, sd, G - D * off + V((s_ * .035, .075, .01)), elbow=V((s_ * .9, .1, -.7)), hand=(V((-s_ * .25, -1, -.1)).normalized(), V((-s_, -.15, 0))))
        W, P = a.key(f, mirror(p)); Mw = M.Translation(a.arm.location) @ M.Rotation(-PI / 2, 4, 'Z'); z = -D; nx = V((1, 0, 0)); nx = (nx - z * nx.dot(z)).normalized(); yl = -nx; xl = yl.cross(z); q = Mr.to_quaternion() @ M((xl, yl, z)).transposed().to_quaternion()
        b.location = FX(Mr @ G); b.rotation_quaternion = Q((q.w, q.x, -q.y, -q.z)); b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_quaternion', frame=f); out.append({k: Mw @ P[k] for k in ('head', 'root', 'spine02')} | {'bat': FX(Mr @ (G + D * .45))})
    return out
def strokeL(a, N, hit, kind='four', k=1., x=-.45, look=1.0):
    b0 = K83.batter; K83.batter = batterL; P = K83.stroke(a, N, hit, kind, k, x=x, look=look); K83.batter = b0; return P
def world_reach(a, side, at, w=lambda f: 1, elbow=None, hand=None):
    """hand to a world point at(frame)"""
    def g(f, p): Mi = (M.Translation(a.arm.location) @ M.Rotation(a.arm.rotation_euler.z, 4, 'Z')).inverted(); return a.reach(*p, side, Mi @ at(f), elbow=elbow or V((1 if side == 'L' else -1, .2, -.6)), hand=hand, w=w(f))
    return g
def dropbat(P, f0, N, side='R', land=(.25, -.25), rz=.5):
    """bat hangs from the hand, slips out at frame f0 and falls flat"""
    b = bat(); b.rotation_mode = 'XYZ'
    for f in range(1, N + 1):
        h = P[min(f, f0) - 1][f'finger3-1.{side}'] + V((0, 0, -.02)); u = max(0, f - f0); t = u / 24; z = max(GZ + .045, h.z - 4.9 * t * t); k = 1 - (z - GZ - .045) / (h.z - GZ - .045); b.location = (h.x + land[0] * k, h.y + land[1] * k, z); b.rotation_euler = (-.25 + (PI / 2 + .25) * smooth(k), 0, rz * k); b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
    linear(b); return b
def flying(o, q): path_ball(o, q); trail(q, len(q), (1, .5, .06), r=.016, tail=1.6)
