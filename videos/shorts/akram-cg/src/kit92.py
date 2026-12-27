"""World Cup 1992 cast, kit, ground and the bowling action, on top of the two earlier shorts' toolkits."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../cronje-cg/src'))
from cricket import *
import cricket as C
lin = lambda r, g, b: tuple(((c / 255 + .055) / 1.055) ** 2.4 for c in (r, g, b))
PAKG, ENGB = lin(118, 205, 104), lin(120, 186, 236); NAVY, DGRN, REDS, WHT = lin(22, 30, 92), lin(0, 92, 58), lin(206, 28, 40), (.86, .86, .84)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
# ---------------------------------------------------------------- flags and lettering
def flag_png(k, w=900):
    from PIL import Image, ImageDraw
    f = f'/root/work/flag_{k}.png'; h = w * 2 // 3; im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
    if k == 'pak':
        d.rectangle((w // 4, 0, w, h), fill=(1, 65, 28)); cx, cy = w * .625, h * .5; r = h * .30; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255,) * 3); q = r * .92; ox, oy = cx + r * .27, cy - r * .24; d.ellipse((ox - q, oy - q, ox + q, oy + q), fill=(1, 65, 28))
        sx, sy, R1 = cx + r * .52, cy - r * .46, r * .40; d.polygon([(sx + (R1 if i % 2 == 0 else R1 * .4) * math.cos(i * math.pi / 5 - .72), sy + (R1 if i % 2 == 0 else R1 * .4) * math.sin(i * math.pi / 5 - .72)) for i in range(10)], fill=(255,) * 3)
    else: t = h // 5; d.rectangle((0, h / 2 - t / 2, w, h / 2 + t / 2), fill=(206, 17, 36)); d.rectangle((w / 2 - t / 2, 0, w / 2 + t / 2, h), fill=(206, 17, 36))
    im.save(f); return f
def decal(kind, team, label):
    """front: flag above the country name; back: the player's name. 40 x 24 cm, transparent"""
    from PIL import Image, ImageDraw, ImageFont
    f = f'/root/work/dec_{kind}_{label.replace(" ", "_")}.png'; W, H = 1600, 960; im = Image.new('RGBA', (W, H), (255, 255, 255, 0)); d = ImageDraw.Draw(im); s = 330
    while ImageFont.truetype(FB, s).getlength(label) > W * (.76 if kind == 'f' else .80): s -= 4
    s = min(s, 210)
    if kind == 'b':
        L_ = label.split(); s = 330
        while max(ImageFont.truetype(FB, s).getlength(q) for q in L_) > W * .72: s -= 4
        s = min(s, 270); [d.text((W / 2, H * .30 + i * s * 1.12), q, (30, 28, 96, 255), ImageFont.truetype(FB, s), anchor='mm', stroke_width=14, stroke_fill=(255, 255, 255, 255)) for i, q in enumerate(L_)]
    else: d.text((W / 2, H * .66), label, (30, 28, 96, 255), ImageFont.truetype(FB, s), anchor='mm', stroke_width=12, stroke_fill=(255, 255, 255, 255))
    if kind == 'f': g = Image.open(flag_png(team)).resize((390, 260)); d.rectangle((W // 2 - 203, 113, W // 2 + 203, 389), fill=(255,) * 3 + (255,)); im.paste(g, (W // 2 - 195, 121))
    im.save(f); return f
def shirt92(o, arm, base, team, country, name):
    """light body, navy / green / red / white bands over the shoulders and sleeves, flag + country on the chest, name on the back"""
    me = o.data; S, E = bone(arm, 'upperarm01.L'), bone(arm, 'lowerarm01.L'); top = S.z + .045; sl = (E.z - S.z) / (E.x - S.x); yc = bone(arm, 'spine02').y - .01; A = me.attributes.new('band', 'FLOAT', 'POINT'); F = me.attributes.new('dec', 'FLOAT_VECTOR', 'POINT')
    for v in me.vertices:
        p = o.matrix_world @ v.co; x = abs(p.x); zl = top + (sl * (x - S.x) if x > S.x else (S.x - x) * .22); dp = (zl - p.z) * (math.cos(math.atan(sl)) if x > S.x else 1); A.data[v.index].value = max(dp, ((x - S.x) * 1.15 - .012) if x > S.x else 0); F.data[v.index].vector = (p.x, p.z - (S.z - .235), 1 if p.y < yc else 0)
    m = fabric(o.name, base); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = nt.nodes['Principled BSDF']; a = N('ShaderNodeAttribute'); a.attribute_name = 'band'
    def math_(op, *q):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate(q): L(v, n.inputs[i]) if hasattr(v, 'node') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    r = N('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = 'CONSTANT'; bands = [(0, NAVY), (.066, DGRN), (.092, REDS), (.114, WHT), (.134, base)]; L(math_('MULTIPLY', a.outputs['Fac'], 2.), r.inputs[0])
    while len(cr.elements) < len(bands): cr.elements.new(.9)
    for e, (z, c) in zip(cr.elements, bands): e.position = z * 2; e.color = (*c, 1)
    out = r.outputs[0]; at = N('ShaderNodeAttribute'); at.attribute_name = 'dec'; sp = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], sp.inputs[0])
    for kind, lab, sg in (('f', country, 1), ('b', name, -1)):
        if not lab: continue
        u = math_('ADD', math_('MULTIPLY', sp.outputs[0], sg / .40), .5); v = math_('ADD', math_('MULTIPLY', sp.outputs[1], 1 / .24), .5); cx = N('ShaderNodeCombineXYZ'); L(u, cx.inputs[0]); L(v, cx.inputs[1])
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(decal(kind, team, lab), check_existing=True); t.extension = 'CLIP'; L(cx.outputs[0], t.inputs[0]); side = math_('GREATER_THAN', sp.outputs[2], .5) if kind == 'f' else math_('LESS_THAN', sp.outputs[2], .5)
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(math_('MULTIPLY', t.outputs['Alpha'], side), x.inputs['Factor']); L(out, x.inputs['A']); L(t.outputs['Color'], x.inputs['B']); out = x.outputs['Result']
    L(out, bs.inputs['Base Color']); setmat(o, m)
PK = dict(african=.05, asian=.3, caucasian=.65); TONE = (.70, .54, .42)
CAST92 = dict(akram=('ycm', PK, 'short04', (.03,) * 3, .47, TONE, 'WASIM AKRAM'), pk1=('mcm', PK, 'short02', (.03,) * 3, .6, TONE, 'IMRAN KHAN'), pk2=('ycm', PK, 'short01', (.03,) * 3, .5, (.62, .47, .36), 'JAVED MIANDAD'), pk3=('ycm', PK, 'short02', (.03,) * 3, .42, (.76, .6, .48), 'MOIN KHAN'),
              lamb=('mcm', CA, 'short04', (.4, .3, .2), .58, None, 'LAMB'), lewis=('yaf', AF, 'short01', (.15,) * 3, .46, None, 'LEWIS'))
def man(who, bat_=False, face_=True):
    sk, race, hair, hk, age, tone, name = CAST92[who]; pak = tone is not None; base = PAKG if pak else ENGB
    arm, body, parts, add = human(who, {**BASE, 'race': dict(race), 'age': age, 'muscle': .6, **({'height': .62} if who == 'akram' else {})}, SK[sk], hair=hair)
    sh = add('clothes/namuhekam_male_polo_shirt/namuhekam_male_polo_shirt.mhclo', 'Clothes', 0); densify(sh, 1); shirt92(sh, arm, base, 'pak' if pak else 'eng', 'PAKISTAN' if pak else 'ENGLAND', name)
    tr = trousers(arm, add, base, None, shorts=False); boots(arm, add, (.8, .8, .78), (.5, .5, .48), sock=base); unhide(body); bake_keys(body)
    if bat_:
        kn, an = bone(arm, 'lowerleg01.L'), bone(arm, 'foot.L'); W = mat('pad', (.82, .82, .79), .6)
        p = from_body(body, 'pads', lambda q: an.z + .03 < q.z < kn.z + .15 and q.y < kn.y + .03, .052); p.data.materials.append(W); s = p.modifiers.new('s', 'SOLIDIFY'); s.thickness = .02
        for z in (kn.z + .035, kn.z - .035): pass
        for sd in 'LR':
            w = bone(arm, f'wrist.{sd}'); f = bone(arm, f'finger3-1.{sd}'); g = from_body(body, 'glove' + sd, lambda q, w=w, d=(f - w).normalized(): (q - w).dot(d) > -.045 and (q - w).length < .26 and q.x * w.x > 0, .010); g.data.materials.append(W)
    tuck_low(arm, body, [sh, tr]); fin(parts, hk); expr(body, race) if face_ else None
    a = Actor(arm); a.curl(.35); a.body = body; a.parts = parts; a.add = add; a.headup = .16
    if tone: skin_tone(a, tone)
    if bat_: helmet(a, lin(40, 96, 170) if not pak else DGRN)
    return a
def helmet(a, col):
    cap(a, col); c, rx, ry, h = headbox(a); K = mat('hel', col, .3, coat=.5); rx += .02; ry += .02; z0, z1 = c.z - .075, c.z + .055; n = 30; vs, fs = [], []
    for i in range(n + 1):
        w = (i / n - .5) * 4.1 + math.pi / 2
        for z, k in ((z0, .97), ((z0 + z1) / 2, 1.0), (z1, .99)): vs.append((rx * k * math.cos(w), c.y + ry * k * math.sin(w), z))
    for i in range(n): b = i * 3; fs += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
    o = mesh('shell', vs, fs, K, True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .007; attach(o, a, 'head'); G = mat('grille', (.55, .56, .6), .3, 1.)
    for j, z in enumerate((c.z - .035, c.z - .062, c.z - .089, c.z - .116)):
        cu = bpy.data.curves.new('g', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0028; sp = cu.splines.new('POLY'); pts = [(1.02 * rx * math.cos(w), c.y + (ry + .036 - j * .004) * math.sin(w), z) for w in [-math.pi / 2 + (i / 20 - .5) * 2.3 for i in range(21)]]; sp.points.add(20)
        for p, q in zip(sp.points, pts): p.co = (*q, 1)
        g = link(bpy.data.objects.new('g', cu)); me = bpy.data.meshes.new_from_object(g); bpy.data.objects.remove(g); g = link(bpy.data.objects.new('grille', me)); me.materials.clear(); me.materials.append(G); attach(g, a, 'head')
# ---------------------------------------------------------------- ground
def stand(end, rows=8, cols=34, N=60, anim=True):
    old = set(bpy.data.objects); e = crowd(cols, rows, 0, 16.5, -.2, seed=5 + end); 
    if anim: cheer(e, 1, N)
    if end < 0:
        q = link(bpy.data.objects.new('end', None)); q.rotation_euler.z = math.pi
        for o in set(bpy.data.objects) - old - {q}: o.parent = q
def towers(ends):
    K = mat('steel', (.25, .26, .28), .5, .6); Em = mat('lamps', (1, .97, .88), .4, emit=26)
    for sg in ends:
        for x in (-10.5, 10.5):
            y = sg * 25; box('mast', (x, y, 7), (.45, .45, 15), K, .02); box('rack', (x, y - sg * .1, 15.3), (4.4, .3, 2.9), K, .02)
            for i in range(6):
                for j in range(4): o = lathe('l', [(0, 0), (.27, 0), (.27, .05), (0, .05)], Em, 14); o.rotation_euler.x = sg * math.pi / 2; o.location = (x + (i - 2.5) * .68, y - sg * .30, 14.35 + j * .64)
def mcg(N=60, near=(0, -8, 4), grass=8000, ends=(1,), sky=0., wk=True, key=(.8, .1, -.6), anim=True, fill=1.):
    """night match: strip along y between wickets at y = -8 (batting end) and y = +8 (bowling end)"""
    world(sky, strength=.75, sun=3.2, sun_rot=key); gloomy(.95, .075); s2 = link(bpy.data.objects.new('sun2', bpy.data.lights.new('sun2', 'SUN'))); s2.data.energy = 2.2 * fill; s2.data.angle = .02; s2.data.color = (.80, .88, 1); s2.rotation_euler = (key[0] - .2, 0, key[2] + 2.5); f = link(bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'SUN'))); f.data.energy = .7 * fill; f.data.angle = 1.2; f.rotation_euler = (.5, 0, key[2] - 1.2); bpy.data.objects['sun'].data.color = (1, .97, .92)
    grid_floor(); bpy.data.materials['grid'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .2; [setattr(n.inputs['A'], 'default_value', (.001, .010, .034, 1)) or setattr(n.inputs['B'], 'default_value', (.012, .03, .07, 1)) for n in bpy.data.materials['grid'].node_tree.nodes if n.type == 'MIX']; isl = island('field', 9.5, 14.6, GZ, grass_mat(), soil(), rough=.02, sq=3.4, seed=2, n=160); z = GZ + .006
    st = texmat('strip', 'Ground054', .35, tint=(1.0, .92, .72), bump=.35, val=1.2, sat=.75); box('strip', (0, 0, z), (2.6, 18.6, .012), st, 0)
    for y, sg in ((-8, 1), (8, -1)): line((-1.1, y), (1.1, y), z + .010, .045); line((-1.3, y + sg * 1.05), (1.3, y + sg * 1.05), z + .010, .045); [line((x, y - .8), (x, y + 1.05), z + .010, .045) for x in (-1.1, 1.1)]
    if grass: tufts(9, 14, GZ, grass, near=near, ymin=-14, skip=lambda x, y: abs(x) < 1.34 and abs(y) < 9.4)
    for e in ends: stand(e, N=N, anim=anim)
    towers(ends)
    if wk: stumps(0, 8, GZ + .012)
def wball(name='wball'):
    o = cball(); o.name = name; o.data.materials[0] = mat('wleather', (.86, .85, .80), .3, bump=(90, .08), coat=.5); o.data.materials[1] = mat('wseam', (.02, .16, .06), .8); return o
class Wicket:
    """three stumps and two bails that can be knocked over"""
    def __init__(s, x=0, y=-8, z=GZ + .012):
        W = wood(); s.y = y; s.S = []; s.B = []
        for i in (-1, 0, 1): o = lathe('stump', [(0, 0), (.019, 0), (.019, .68), (.014, .70), (0, .705)], W, 18); o.location = (x + i * .095, y, z); s.S.append(o)
        for i in (-.5, .5): o = lathe('bail', [(0, -.05), (.007, -.05), (.009, 0), (.007, .05), (0, .05)], W, 12); o.rotation_euler.y = math.pi / 2; o.location = (x + i * .097, y, z + .712); s.B.append(o)
    def hit(s, f0, N, slow, main=(2,), seed=1):
        """slow = seconds of real time per frame; stump objects in `main` are ripped out"""
        r = random.Random(seed)
        for i, o in enumerate(s.S):
            x, y, z = o.location; o.keyframe_insert('location', frame=f0); o.keyframe_insert('rotation_euler', frame=f0); big = i in main; vy, vz, w = (-3.0, 2.9, 7.5) if big else (0, 0, 0); vx = (i - 1) * .5 + .15
            for f in range(f0 + 1, N + 1):
                t = (f - f0) * slow
                if big: zz = z + vz * t - 4.9 * t * t; k = max(zz, z + .03); o.location = (x + vx * t, y + vy * t * .8, k); o.rotation_euler.x = w * t if zz > z or t < .2 else o.rotation_euler.x
                else: o.rotation_euler.x = .22 * (1 - math.exp(-t * 9)) * (1 if i == 1 else .6)
                o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            linear(o)
        for i, o in enumerate(s.B):
            x, y, z = o.location; o.keyframe_insert('location', frame=f0); o.keyframe_insert('rotation_euler', frame=f0); v = (r.uniform(-.8, .8) + (i - .5), r.uniform(-1.6, -.4), r.uniform(2.6, 3.6)); w = [r.uniform(-14, 14) for _ in 'xyz']
            for f in range(f0 + 1, N + 1): t = (f - f0) * slow; o.location = (x + v[0] * t, y + v[1] * t, max(z + v[2] * t - 4.9 * t * t, GZ + .02)); o.rotation_euler = (w[0] * t, math.pi / 2 + w[1] * t, w[2] * t); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            linear(o)
def waving(k, w, N, loc, rz=0, amp=.10, speed=.16):
    """cloth flag hanging from its left edge, animated by driving vertices through shape keys"""
    nx, ny = 44, 24; h = w * 2 / 3; vs = [(i / nx * w, 0, (j / ny - .5) * h) for j in range(ny + 1) for i in range(nx + 1)]; m = bpy.data.materials.new('flag'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(flag_png(k), check_existing=True); b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7; b.inputs['Sheen Weight'].default_value = .3
    o = mesh('flag', vs, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m, True); uv = o.data.uv_layers.new()
    for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = (v.x / w, v.z / h + .5)
    o.shape_key_add(name='b'); P = 16
    for q in range(P):
        k_ = o.shape_key_add(name=f'w{q}'); ph = 2 * math.pi * q / P
        for i, v in enumerate(vs): u = v[0] / w; k_.data[i].co = (v[0] * .97, amp * w * u ** .7 * math.sin(7.5 * u - ph + v[2] / h * .9), v[2] - .03 * w * u * u + .012 * w * u * math.sin(5 * u - ph))
    for f in range(1, N + 1):
        x = (f * speed / (2 * math.pi) * P) % P; i = int(x); g = x - i
        for q in range(P):
            val = (1 - g) if q == i else g if q == (i + 1) % P else 0; kb = o.data.shape_keys.key_blocks[f'w{q}']; kb.value = val; kb.keyframe_insert('value', frame=f)
    o.location = loc; o.rotation_euler.z = rz; return o
def trail(pts, F, col=(1, .55, .08), r=.024, e=2.6, tail=None):
    """glowing line behind the ball; pts per frame, F(frame) list of 0..1 is implied by the points"""
    cu = bpy.data.curves.new('trail', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; sp = cu.splines.new('POLY'); Q_ = [pts[0]]
    for p in pts[1:]:
        if (p - Q_[-1]).length > .004: Q_.append(p)
    sp.points.add(len(Q_) - 1); n = len(Q_)
    for i, (a, p) in enumerate(zip(sp.points, Q_)): a.co = (*p, 1); a.radius = .25 + .75 * i / n
    m = bpy.data.materials.new('trail'); m.use_nodes = True; nt = m.node_tree; em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = e; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .62; nt.links.new(tr.outputs[0], x.inputs[1]); nt.links.new(em.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], nt.nodes['Material Output'].inputs[0]); cu.materials.append(m)
    L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(Q_, Q_[1:])]; o = link(bpy.data.objects.new('trail', cu)); o.visible_shadow = False; tot = 0; cu.bevel_factor_mapping_end = cu.bevel_factor_mapping_start = 'SPLINE'; prev = pts[0]
    for f, p in enumerate(pts, 1): tot += (p - prev).length if (p - prev).length > .004 else 0; prev = p; cu.bevel_factor_end = max(.0005, min(1, tot / L[-1])); cu.keyframe_insert('bevel_factor_end', frame=f); cu.bevel_factor_start = max(0, cu.bevel_factor_end - tail / L[-1]) if tail else 0; cu.keyframe_insert('bevel_factor_start', frame=f)
    return o
# ---------------------------------------------------------------- movement
SW = lambda b: b[:-1] + ('R' if b[-1] == 'L' else 'L') if b[-2:] in ('.L', '.R') else b
def mirror(p): return {SW(b): Q((q.w, q.x, -q.y, -q.z)) for b, q in p[0].items()}, V((-p[1].x, p[1].y, p[1].z))
def smooth(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def curve(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = smooth((t - a) / (b - a)); return u + (v - u) * k
    return keys[-1][1]
def cycle(name='09_01'):
    c = clip(name); ix = [c['ix'][k] for k in ('lfemur', 'rfemur', 'ltibia', 'rtibia', 'lhumerus', 'rhumerus')]; q = c['q'][:, ix]; best = min(range(30, min(56, len(q) - 8)), key=lambda n: sum(1 - abs((q[4 + j] * q[4 + j + n]).sum(-1)).mean() for j in range(3))); return 4 / 60, (4 + best) / 60
RUN = '09_01'; T0 = -.46
def bowl_pose(a, tau, ball_side='L'):
    """left-arm fast bowling action; tau = seconds from the release"""
    if not hasattr(a, 'bw'): 
        c = cycle(); a.bw = c; T = c[1] - c[0]; a.rlo = min(a.sole(a.play(RUN, c[0], c[0] + T * i / 12, loop=c, travel=1.1)) for i in range(12)); a.t9 = c[0] + T * 9 + T0; a.h0 = a.play(RUN, c[0], a.t9, loop=c, travel=1.1)[1]
        a.p0 = mirror(a.play('124_01', 2.9, 3.02, travel=4.0))[1]; a.pr = mirror(a.play('124_01', 2.9, 3.64, travel=4.0))[1]
    def pit(t):
        tp = curve([(T0, 3.02), (T0 + .001, 3.0214)], t) if t <= T0 else 3.02 + (t - T0) * (.62 / -T0) if t < 0 else 3.64 + t * 1.0
        p = mirror(a.play('124_01', 2.9, min(tp, 5.3), travel=4.0)); e = max(0, min(.24, t - T0)); h = p[1] - V((0, a.pr.y, 0)); h.x -= a.pr.x; h.x *= .4
        fl = -a.sole(p); hop = .13 * math.sin(math.pi * max(0, min(1, (t - T0 + .06) / .30))); dy = 3.6 * (.24 - e) - max(0, min(t, .5)) * .9; return p[0], h + V((0, dy, fl + hop))
    def rn(t):
        p = a.play(RUN, a.bw[0], a.t9 + (t - T0) , loop=a.bw, travel=1.1); base = a.p0.y - a.pr.y + 3.6 * .24; return p[0], V(((p[1].x - a.h0.x) * .5, p[1].y - a.h0.y + base, p[1].z - a.rlo))
    w = smooth((tau - T0 + .11) / .20); p = rn(tau) if w <= 0 else pit(tau) if w >= 1 else Actor.mix(rn(tau), pit(tau), w); R_, h = dict(p[0]), p[1]
    # arms: the bowling arm makes a full straight-armed circle; the front arm reaches high, then pulls down
    k = smooth((tau - T0 + .16) / .16) * (1 - smooth((tau - .55) / .35))
    if k > 0:
        ph = curve([(-.55, -40), (-.34, 20), (-.17, 95), (0, 192), (.13, 285), (.30, 335), (.6, 350)], tau); fr = curve([(-.55, 205), (-.30, 192), (-.14, 215), (.0, 300), (.16, 380), (.5, 400)], tau)
        for sd, an, sx, bend in (('L', ph, 1, .985 if tau > -.36 else .8), ('R', fr, -1, .93)):
            W, P = a.fk(R_, h); S_ = P[f'upperarm01.{sd}']; an = math.radians(an); cross = (-.45 * smooth(tau / .22) if sd == 'L' else .0); up = max(0, -math.cos(an))
            d = V((sx * (.16 + .10 * up) + cross, math.sin(an), -math.cos(an))).normalized(); L_ = ((a.head[f'lowerarm01.{sd}'] - a.head[f'upperarm01.{sd}']).length + (a.head[f'wrist.{sd}'] - a.head[f'lowerarm01.{sd}']).length)
            for b, q in ((f'clavicle.{sd}', .30 * up), (f'shoulder01.{sd}', .5 * up)): R_[b] = Q((0, 1, 0), -sx * q * k) @ R_[b]
            S_ = a.fk(R_, h)[1][f'upperarm01.{sd}']; a.reach(R_, h, sd, S_ + d * L_ * bend, elbow=V((sx, .3, 0)), hand=(d, V((0, -1, 0)) if abs(d.y) < .7 else V((0, 0, 1 if d.y > 0 else -1))), w=k)
        for b, q in (('neck02', .4), ('neck03', .7), ('head', 1)): R_[b] = R_[b].slerp(Q((1, 0, 0), .10), q * .8 * k)
    return R_, h
def bowl(a, taus, x, y):
    """hip stands at y when the ball is released; returns world joints per frame"""
    place(a, x, y); a.curl(1.0, 'L'); out = []
    for f, t in enumerate(taus, 1):
        w, P = a.key(f, bowl_pose(a, t)); M_ = M.Translation(a.arm.location); out.append({k: M_ @ P[k] for k in ('head', 'wrist.L', 'wrist.R', 'finger3-1.L', 'finger3-2.L', 'spine02', 'root', 'foot.L', 'foot.R')})
    return out
def warp(N, keys):
    """frame -> tau, piecewise linear with keys (frame, tau)"""
    out = []
    for f in range(1, N + 1):
        for (a, u), (b, v) in zip(keys, keys[1:]):
            if f <= b or b == keys[-1][0]: out.append(u + (v - u) * (f - a) / (b - a)); break
    return out
YR, YS = 5.9, -8.0
def path(kind, s, r0):
    """ball position, s = 0 at release .. 1 at the stumps; bowler's round-the-wicket angle comes from +x (off side)"""
    y = r0.y + (YS - r0.y) * s
    if kind == 1: k = max(0, (s - .55) / .45); x = r0.x + (-.60 - r0.x + .10 - .10) * s + (.095 + .60) * k * k; sp, zt = .70, .60
    else: k = max(0, (s - .30) / .70); x = r0.x + (.98 - r0.x) * s - .93 * k * k; sp, zt = .80, .42
    zg = GZ + .05
    if s < sp: q = s / sp; z = r0.z + (zg - r0.z) * (.55 * q + .45 * q * q)
    else: q = (s - sp) / (1 - sp); z = zg + (zt - .03) * (1.35 * q - .35 * q * q)
    return V((x, y, z))
BATK = dict(stance=((-.06, -.30, .80), (-.10, -.06, -1)), lift=((-.16, -.24, 1.08), (-.78, .10, .62)), drive=((.30, -.40, .98), (-.10, -.10, -1)), through=((.42, -.42, 1.12), (.62, -.25, -.74)))
def batter(a, N, keys, x=-.55, y=YS + 1.0, base=((1, 7.1),), look=1.0, back=None):
    """right-hander side-on; keys (frame, pose name); base = clip time per frame of the stance / stride"""
    place(a, x, y, yaw=math.pi / 2); a.curl(1.25); b = bat(); b.rotation_mode = 'QUATERNION'; out = []; Mw = M.Translation(a.arm.location) @ M.Rotation(math.pi / 2, 4, 'Z')
    for f in range(1, N + 1):
        t = curve(base, f); p = a.play('124_07', 7.1, t); p = (dict(p[0]), p[1].copy()); p[1].z += -a.sole(p); g = [None, None]
        for i in (0, 1): g[i] = V([curve([(k, (BATK[n] if isinstance(n, str) else n)[i][c]) for k, n in keys], f) for c in range(3)])
        D = g[1].normalized(); G = g[0] + V((p[1].x, p[1].y, 0)) + V((0, 0, .004 * math.sin(f * .35))); lk = curve(look, f) if isinstance(look, tuple) else look
        for bn, w in (('neck01', .25), ('neck02', .5), ('neck03', .75), ('head', 1)): p[0][bn] = Q((0, 0, 1), 1.25 * w * lk) @ Q((1, 0, 0), .10)
        for sd, off, s_ in (('L', .065, 1), ('R', -.065, -1)): p = a.reach(*p, sd, G - D * off + V((s_ * .035, .075, .01)), elbow=V((s_ * .9, .1, -.7)), hand=(V((-s_ * .25, -1, -.1)).normalized(), V((-s_, -.15, 0))))
        w, P = a.key(f, p); z = -D; nx = V((1, 0, 0)); nx = (nx - z * nx.dot(z)).normalized(); yl = -nx; xl = yl.cross(z); q = Mw.to_quaternion() @ M((xl, yl, z)).transposed().to_quaternion(); b.location = Mw @ G; b.rotation_quaternion = q; b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_quaternion', frame=f); out.append({k: Mw @ P[k] for k in ('head', 'root', 'spine02')} | {'bat': Mw @ (G + D * .45)})
    return out
def keeper(N, who='pk3', x=.35, y=-10.6):
    a = man(who, face_=False); place(a, x, y, yaw=math.pi); act(a, N, '124_07', 7.0, speed=.3, post=carry(a, dy=-.36, dz=-.34, w=.06)); return a
def carry(a, dy=-.34, dz=-.16, w=.13):
    def f(fr, p, fl):
        W, P = a.fk(*p); c = (P['upperarm01.L'] + P['upperarm01.R']) / 2 + V((0, dy, dz))
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, c + V((s * w, .06, 0)), elbow=V((s * .7, .4, -1)), hand=(V((-s * .35, -1, .05)).normalized(), V((0, 0, 1))))
        return p
    return f
