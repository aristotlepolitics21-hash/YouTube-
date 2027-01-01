"""Johannesburg, 24 September 2007 (built on the Durban kit of the Yuvraj short): floodlit ground with full stands, sky-blue, green and yellow kits with names on the back; on top of the 1999 toolkit's realism pass.
Players are generic MakeHuman people: seen from behind or through a helmet grille, never a likeness of a real face."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../semi99-cg/src'))
from hq99 import *
import hq99 as H9, edg99 as E99
SKY, ORG, NVY7, RED7, NV2 = lin(96, 172, 226), lin(240, 120, 30), lin(22, 34, 92), lin(196, 24, 34), lin(18, 26, 62)
K83.CAST83.update(yuv=('ycm', PK, 'short04', (.03,) * 3, .45, TONE, None), dho=('ycm', PK, 'short04', (.03,) * 3, .45, IN2, None), har=('ycm', PK, 'short02', (.03,) * 3, .47, TONE, None), sre=('ycm', PK, 'short04', (.03,) * 3, .44, IN2, None), mis=('mcm', PK, 'short02', (.03,) * 3, .52, TONE, None), pkb=('ycm', PK, 'short01', (.03,) * 3, .47, TONE, None), au=('mcm', CA, 'short02', (.2, .14, .09), .5, None, None), jog=('ycm', PK, 'short02', (.03,) * 3, .43, TONE, None), ia=('ycm', PK, 'short01', (.03,) * 3, .5, IN2, None), ib=('mcm', PK, 'short02', (.03,) * 3, .5, TONE, None),
    fre=('mcm', CA, 'short02', (2.6, 1.7, .95), .50, None, None), bro=('ycm', CA, 'short02', (4.2, 2.9, 1.5), .40, None, None), mas=('ycm', CA, 'short02', (.07, .05, .035), .5, (.86, .74, .62), None), ea=('ycm', CA, 'short02', (.2, .14, .09), .5, None, None), ump=('mcm', CA, 'short01', (.4, .38, .35), .65, None, None))
NAME = dict(dho='DHONI', jog='JOGINDER', har='HARBHAJAN', sre='SREESANTH', mis='MISBAH'); IND = ('dho', 'jog', 'har', 'sre', 'ia', 'ib'); PGR, PG2, YLW, AGR = lin(14, 96, 52), lin(8, 52, 30), lin(244, 200, 30), lin(16, 74, 44)
def side(who): return ('INDIA', SKY, SKY, NVY7) if who in IND else ('PAKISTAN', PGR, PGR, PG2) if who in ('mis', 'pkb') else ('AUSTRALIA', YLW, YLW, AGR)      # words, shirt, trousers, side panel and cap
def loosen(o, z0, span, d, waist=0.):
    """let the cloth hang away from the body below z0"""
    me = o.data; mw = o.matrix_world; mi = mw.inverted(); n3 = mw.to_3x3(); Nn = [(n3 @ v.normal).normalized() for v in me.vertices]
    for v, n in zip(me.vertices, Nn):
        p = mw @ v.co; k = smooth((z0 - p.z) / span)
        k = k * d + waist * math.exp(-((p.z - z0 + .15) / .11) ** 2)
        if k > 0 and abs(p.x) < .34: h = V((n.x, n.y, 0)); v.co = mi @ (p + h * k)
    me.update()
def shirt07(o, arm, base, side, label, name, tri):
    """plain body, side panels, country name on the chest, player's name on the back"""
    loosen(o, bone(arm, 'upperarm01.L').z - .16, .36, .026, .034)
    me = o.data; S_ = bone(arm, 'upperarm01.L'); yc = bone(arm, 'spine02').y - .01; F = me.attributes.new('dec', 'FLOAT_VECTOR', 'POINT')
    for v in me.vertices: p = o.matrix_world @ v.co; F.data[v.index].vector = (p.x, p.z - (S_.z - .16), p.y - yc)
    m = fabric(o.name, base); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    def mt(op, *q):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate(q): L(v, n.inputs[i]) if hasattr(v, 'node') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    def mix(f, a, b):
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(f, x.inputs['Factor'])
        for k, v in (('A', a), ('B', b)): L(v, x.inputs[k]) if hasattr(v, 'node') else setattr(x.inputs[k], 'default_value', (*v, 1))
        return x.outputs['Result']
    at = N('ShaderNodeAttribute'); at.attribute_name = 'dec'; sp = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], sp.inputs[0]); X, Z, Y_ = sp.outputs
    ax = mt('ABSOLUTE', X); front = mt('LESS_THAN', Y_, 0.); back = mt('GREATER_THAN', Y_, 0.)
    out = mix(mt('MULTIPLY', mt('LESS_THAN', mt('ABSOLUTE', mt('ADD', Y_, .01)), .035), mt('LESS_THAN', Z, .02)), base, side)      # side panel under the arm
    if tri:      # brush stroke in orange, white and green across the lower chest
        d = mt('SUBTRACT', Z, mt('ADD', mt('MULTIPLY', X, .55), -.17))
        for lo, c in ((.0, ORG), (-.016, (.86, .86, .84)), (-.032, lin(20, 120, 60))): out = mix(mt('MULTIPLY', front, mt('LESS_THAN', mt('ABSOLUTE', mt('SUBTRACT', d, lo)), .008)), out, c)
    for lab, sg, sd, w, h, dz in ((label, 1, front, .34, .204, .0), (name, -1, back, .38, .228, .055)):
        if not lab: continue
        cx = N('ShaderNodeCombineXYZ'); L(mt('ADD', mt('MULTIPLY', X, sg / w), .5), cx.inputs[0]); L(mt('ADD', mt('MULTIPLY', mt('SUBTRACT', Z, dz), 1 / h), .5), cx.inputs[1]); t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(E99.label_png(lab, (255, 255, 255), (255, 255, 255)), check_existing=True); t.extension = 'CLIP'; L(cx.outputs[0], t.inputs[0]); out = mix(mt('MULTIPLY', t.outputs['Alpha'], sd), out, t.outputs['Color'])
    L(out, nt.nodes['Principled BSDF'].inputs['Base Color']); setmat(o, m)
def patka(a):
    """tied cloth over the hair with a small knot on top"""
    c, rx, ry, h = K92.headbox(a); z0 = c.z + .035; H = h - .035 + .020; rx += .012; ry += .013; n, k = 40, 9; vs = [(rx * (math.cos(j / k * PI / 2) ** .75 if j < k else 0) * math.cos(2 * PI * i / n), c.y + ry * (math.cos(j / k * PI / 2) ** .75 if j < k else 0) * math.sin(2 * PI * i / n), z0 + H * math.sin(j / k * PI / 2)) for j in range(k + 1) for i in range(n)]
    m = mat('patka', NVY7, .9, bump=(90, .35)); o = mesh('patka', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], m, True); attach(o, a, 'head')
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=.036, location=(0, c.y - ry * .45, z0 + H * .93)); o = bpy.context.object; o.scale = (1, 1, .85); o.data.materials.append(m); o.data.shade_smooth(); attach(o, a, 'head')
def man07(who, bat_=False, hel=False, cap_=False):
    ind = who in IND; got = []; p0 = K83.paint; lab_, base, leg, trim = side(who)
    if who == 'ump': base, leg = (.62, .60, .55), (.012, .012, .016)
    def cp(o, fn): got.append(o); return p0(o, fn)
    K83.paint = cp; a = E99.L83.man(who, bat_, False, col=base, legs_=leg); K83.paint = p0; hz = bone(a.arm, 'upperleg01.L').z; [loosen(q, hz + .06, .12, .016) for q in got[1:2]]; shirt07(got[0], a.arm, base, trim if who != 'ump' else base, None if who == 'ump' else lab_, NAME.get(who), ind)
    if bat_:      # straps across the back of the pads
        kn, an = bone(a.arm, 'lowerleg01.L').z, bone(a.arm, 'foot.L').z
        for q in (.22, .52, .82): z = an + (kn - an) * q; o = from_body(a.body, 'strap', lambda p, z=z: abs(p.z - z) < .030, .034); o.data.materials.append(bpy.data.materials.get('strap') or mat('strap', (.62, .62, .60), .7))
    if hel: K92.helmet(a, trim)
    elif cap_: patka(a) if who == 'har' else cap(a, trim)
    return dress(a, bat_)
_f0 = K92.flag_png
def flag_png(k, w=900):
    if k != 'ind': return _f0(k, w)
    from PIL import Image, ImageDraw
    f = '/root/work/flag_ind.png'; h = w * 2 // 3; im = Image.new('RGB', (w, h), (255,) * 3); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, h / 3), fill=(255, 153, 51)); d.rectangle((0, h * 2 / 3, w, h), fill=(19, 136, 8)); c = (w / 2, h / 2); r = h * .15; B = (0, 0, 128); d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=B, width=8); d.ellipse((c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9), fill=B)
    for i in range(24): d.line((*c, c[0] + r * math.cos(i * PI / 12), c[1] + r * math.sin(i * PI / 12)), fill=B, width=3)
    t = f'{f}.{os.getpid()}.png'; im.save(t); os.replace(t, f); return f
K92.flag_png = flag_png
# ---------------------------------------------------------------- the ground at night
RB, RA, RS = 31., 33., 35.5      # rope, advertising boards, first row
def em(name, c, e): m = bpy.data.materials.get(name) or mat(name, c, .5, emit=e); return m
CROWD2 = 'pak'      # the other flag in the crowd
BOARDS = ('adsfin', ('JOHANNESBURG', 'T20 WORLD CUP', 'INDIA v PAKISTAN', 'WANDERERS', '24 SEPTEMBER', 'THE FINAL'))      # other words for shots that are not Durban: (tag, six texts)
def ringads(a0, a1, seg=6.):
    from PIL import Image, ImageDraw, ImageFont
    AD = [('DURBAN 2007', (14, 40, 120), (255,) * 3), ('T20 WORLD CUP', (235, 235, 235), (190, 20, 40)), ('INDIA v ENGLAND', (12, 12, 18), (250, 200, 60)), ('KINGSMEAD', (0, 95, 60), (255,) * 3), ('19 SEPTEMBER', (200, 30, 40), (255,) * 3), ('SUPER EIGHTS', (245, 180, 20), (20, 20, 40))]
    tag = 'ads07'
    if BOARDS: tag, w = BOARDS; AD = [(t,) + q[1:] for t, q in zip(w, AD)]
    f = f'/root/work/{tag}.png'; W, H = 900, 130; im = Image.new('RGB', (W * 6, H)); d = ImageDraw.Draw(im)
    for i, (s, b, c) in enumerate(AD):
        d.rectangle((i * W, 0, i * W + W, H), fill=b); k = 100
        while ImageFont.truetype(K92.FB, k).getlength(s) > W * .86: k -= 3
        d.text((i * W + W / 2, H / 2), s, c, ImageFont.truetype(K92.FB, k), anchor='mm')
    t_ = f'{f}.{os.getpid()}.png'; im.save(t_); os.replace(t_, f); m = bpy.data.materials.new('ads'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); p = m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(t.outputs[0], p.inputs['Base Color']); m.node_tree.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .10; p.inputs['Roughness'].default_value = .4
    n = max(1, int((a1 - a0) * RA / seg)); vs, fs, uvs = [], [], []
    for i in range(n):
        for j in range(4):      # seen from inside, so the text runs clockwise
            u0, u1 = (i + j / 4) / n, (i + (j + 1) / 4) / n; b = len(vs)
            for u in (u0, u1): w = a1 - (a1 - a0) * u; vs += [(RA * math.cos(w), RA * math.sin(w), GZ), (RA * math.cos(w), RA * math.sin(w), GZ + .95)]
            fs.append((b, b + 2, b + 3, b + 1)); q0, q1 = ((i % 6) + j / 4) / 6, ((i % 6) + (j + 1) / 4) / 6; uvs += [(q0, 0), (q1, 0), (q1, 1), (q0, 1)]
    o = mesh('ads', vs, fs, m); uv = o.data.uv_layers.new()
    for l, c in zip(uv.data, uvs): l.uv = c
def ringwall(r0, z0, r1, z1, a0, a1, m, n=90):
    vs = [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n), z) for r, z in ((r0, z0), (r1, z1)) for i in range(n + 1)]; return mesh('ring', vs, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], m)
def stands(N, a0, a1, rows=15, cheer_=1., seed=4, flags=6):
    """curved two-tier stand between two angles, filled with instanced people"""
    from cast import build_crowd
    c_ = '/root/work/crowd.blend'
    with bpy.data.libraries.load(c_) as (s, d): d.meshes = [m for m in s.meshes if m.startswith('sp')]
    ms = list(d.meshes); r = random.Random(seed); con = mat('conc', (.16, .165, .18), .9); dk = mat('tierdark', (.10, .11, .14), .8); lamp = em('ledstrip', (.75, .85, 1), .9); ph = em('phone', (.8, .9, 1), 14.); pv, pf = [], []; col = bpy.context.scene.collection; G_ = []; k_ = 0
    for i in range(36):      # people bounce in 36 shared rhythms
        e = bpy.data.objects.new(f'beat{seed}_{i}', None); col.objects.link(e); G_.append(e); p = r.randint(8, 14); f = -r.randint(0, p); h = r.uniform(.05, .20)
        while f < N + p: [(setattr(e.location, 'z', q), e.keyframe_insert('location', index=2, frame=f + g)) for g, q in ((0, 0), (p // 2, h))]; f += p
    for j in range(rows):
        up = j >= 8; R_ = RS + j * .85 + (1.6 if up else 0); z = GZ + .7 + j * .48 + (2.3 if up else 0); ringwall(R_ - .42, z, R_ + .43, z, a0, a1, con); ringwall(R_ - .42, z - .6, R_ - .42, z, a0, a1, con); n = int((a1 - a0) * R_ / .60)
        if j == 8: ringwall(R_ - .6, z - 2.6, R_ - .6, z + .55, a0, a1, dk); ringwall(R_ - .64, z - .15, R_ - .64, z + .02, a0, a1, lamp)
        for i in range(n):
            if i % 26 in (0, 1) or r.random() < .07: continue      # stairways and a few empty seats
            w = a0 + (a1 - a0) * (i + .5 + r.uniform(-.15, .15)) / n; k_ += 1; o = bpy.data.objects.new(f'p{seed}_{k_}', r.choice(ms)); col.objects.link(o); o.location = (R_ * math.cos(w), R_ * math.sin(w), z); o.rotation_euler.z = w - PI / 2 + r.uniform(-.3, .3); s = r.uniform(.93, 1.05); o.scale = (s,) * 3
            if r.random() < .5 * cheer_: o.parent = r.choice(G_)
            if r.random() < .035: b = len(pv); x, y, zz = R_ * math.cos(w) * .985, R_ * math.sin(w) * .985, z + 1.55 + r.uniform(-.2, .3); t = V((-math.sin(w), math.cos(w), 0)) * .035; pv += [(x - t.x, y - t.y, zz), (x + t.x, y + t.y, zz), (x + t.x, y + t.y, zz + .05), (x - t.x, y - t.y, zz + .05)]; pf.append((b, b + 1, b + 2, b + 3))
    if pf: mesh('phones', pv, pf, ph)
    Rb = RS + rows * .85 + 2.4; zb = GZ + 3.4 + rows * .48; ringwall(Rb, 0, Rb, zb + 2.6, a0, a1, dk); setattr(ringwall(Rb, zb + 2.6, Rb - 7.5, zb + 3.1, a0, a1, mat('roof', (.05, .055, .07), .6)), 'visible_shadow', False); ringwall(Rb - 7.5, zb + 2.88, Rb - 7.5, zb + 3.0, a0, a1, lamp)
    for i in range(flags): w = a0 + (a1 - a0) * (i + .5) / flags + r.uniform(-.03, .03); q = r.choice((3, 5, 6)); R_ = RS + q * .85 - .5; waving('ind' if i % 3 != 2 else CROWD2, 1.7, N, (R_ * math.cos(w), R_ * math.sin(w), GZ + 3.1 + q * .48), w - PI / 2, .10, .30)
def halo(c, size, e):
    """soft glow round a floodlight, always facing the camera"""
    m = bpy.data.materials.get(f'halo{e}')
    if not m:
        m = bpy.data.materials.new(f'halo{e}'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; tc = N('ShaderNodeTexCoord'); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(tc.outputs['Object'], ln.inputs[0]); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; L(ln.outputs['Value'], mr.inputs['Value']); mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0; pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.2; L(mr.outputs[0], pw.inputs[0]); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = e; L(pw.outputs[0], k.inputs[0]); em_ = N('ShaderNodeEmission'); em_.inputs[0].default_value = (.82, .90, 1, 1); L(k.outputs[0], em_.inputs[1]); tr = N('ShaderNodeBsdfTransparent'); ad = N('ShaderNodeAddShader'); L(em_.outputs[0], ad.inputs[0]); L(tr.outputs[0], ad.inputs[1]); L(ad.outputs[0], nt.nodes['Material Output'].inputs[0])
    o = mesh('halo', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m); o.location = c; o.scale = (size,) * 3; o['halo'] = 1
    for q in ('visible_shadow', 'visible_diffuse', 'visible_glossy'): setattr(o, q, False)
TW = [R(a) for a in (38, 142, 218, 322)]
def tower(w):
    x, y = 60 * math.cos(w), 60 * math.sin(w); K = mat('steel', (.10, .105, .12), .5, .6); L_ = em('lamps', (1, .98, .93), 60.); m = lathe('mast', [(0, 0), (.8, 0), (.42, 20.5), (0, 20.5)], K, 14); m.location = (x, y, 0); e = link(bpy.data.objects.new('rk', None)); e.location = (x, y, 23.); e.rotation_euler = (0, 0, w + PI / 2); bx = box('rack', (0, -.12, 0), (9.2, .3, 6.4), K, .02); bx.parent = e; vs, fs = [], []
    for i in range(9):
        for j in range(6): cx, cz = (i - 4) * .98, (j - 2.5) * 1.0; b = len(vs); vs += [(cx + .34 * math.cos(q * PI / 5), .1, cz + .34 * math.sin(q * PI / 5)) for q in range(10)]; fs.append(tuple(range(b, b + 10)))
    o = mesh('lm', vs, fs, L_); o.parent = e; halo((x * .985, y * .985, 22.9), 13., .085); halo((x * .98, y * .98, 22.9), 6.5, .30)
def kings(N=60, look=90, span=80, near=(0, -8, 4), grass=12000, wk=True, cheer_=1., key=1., rows=15, flags=6, tw=(-10.5, 11.5)):
    """look: compass angle of the view in degrees (90 = towards +y); only that part of the stand is built"""
    sc = bpy.context.scene; w = bpy.data.worlds.new('night'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; g = nt.nodes.new('ShaderNodeValToRGB'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], g.inputs[0]); nt.links.new(g.outputs[0], bg.inputs[0]); g.color_ramp.elements[0].color = (.030, .042, .085, 1); g.color_ramp.elements[1].color = (.0025, .004, .013, 1); g.color_ramp.elements[1].position = .55; bg.inputs[1].default_value = 1.
    for i, a in enumerate(TW):      # four towers, four shadows
        s = link(bpy.data.objects.new('flood', bpy.data.lights.new('flood', 'SUN'))); s.data.energy = (1.9, 1.35, 1.7, 1.2)[i] * key; s.data.angle = .035; s.data.color = ((1, .97, .92), (.93, .97, 1), (1, .98, .95), (.92, .96, 1))[i]; s.rotation_euler = V((math.cos(a) * 57, math.sin(a) * 57, 66)).to_track_quat('Z', 'Y').to_euler()
    gm = texmat('grass', 'Grass004', .55, tint=(.92, 1.18, .70), bump=1.2, sat=.95, val=1.05, rough=.85); nt = gm.node_tree; NN = nt.nodes.new; L = nt.links.new; p = nt.nodes['Principled BSDF']; p.inputs['Specular IOR Level'].default_value = .2; src = p.inputs['Base Color'].links[0].from_socket; tc = NN('ShaderNodeTexCoord'); wv = NN('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], wv.inputs[0]); s1 = NN('ShaderNodeMath'); s1.operation = 'MULTIPLY'; s1.inputs[1].default_value = PI / 3.2; L(wv.outputs[1], s1.inputs[0]); s2 = NN('ShaderNodeMath'); s2.operation = 'SINE'; L(s1.outputs[0], s2.inputs[0]); s3 = NN('ShaderNodeMapRange'); s3.inputs['From Min'].default_value = -.25; s3.inputs['From Max'].default_value = .25; s3.inputs['To Min'].default_value = .80; s3.inputs['To Max'].default_value = 1.12; L(s2.outputs[0], s3.inputs['Value']); x = NN('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; L(src, x.inputs['A']); L(s3.outputs[0], x.inputs['B']); L(x.outputs['Result'], p.inputs['Base Color']); multiply(gm, .5, .78, 1.10); multiply(gm, 5, .88, 1.08)
    n = 96; mesh('field', [(0, 0, GZ)] + [(RA * 1.06 * math.cos(2 * PI * i / n), RA * 1.06 * math.sin(2 * PI * i / n), GZ) for i in range(n)], [(0, i + 1, (i + 1) % n + 1) for i in range(n)], gm); mesh('apron', [(q * math.cos(2 * PI * i / n), q * math.sin(2 * PI * i / n), GZ - .01) for q in (0, 90) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat('apron', (.05, .052, .058), .9))
    z = GZ + .006; st = texmat('strip', 'Ground054', .35, tint=(1.0, .90, .70), bump=.35, val=1.45, sat=.6); box('strip', (0, 0, z), (2.9, 19.4, .012), st, 0); multiply(st, 1.6, .74, 1.10, stretch=(1, .45, 1)); multiply(st, 14, .86, 1.06)
    for y, sg in ((-8, 1), (8, -1)): line((-1.32, y), (1.32, y), z + .010, .045); line((-1.6, y + sg * 1.05), (1.6, y + sg * 1.05), z + .010, .045); [line((q, y - .9), (q, y + 1.05), z + .010, .045) for q in (-1.32, 1.32)]
    if grass: tufts(30, 30, GZ, grass, near=near, skip=lambda x, y: abs(x) < 1.5 and abs(y) < 9.8); multiply(bpy.data.materials['blade'], 1.1, .42, .95, stretch=(1, 1, .1))
    rp = lathe('rope', [(RB - .06, GZ + .02), (RB - .03, GZ + .10), (RB + .03, GZ + .10), (RB + .06, GZ + .02)], mat('rope', (.8, .8, .78), .7), 128); c, h = R(look), R(span)
    ringads(c - h, c + h); stands(N, c - h, c + h, rows, cheer_, flags=flags); [tower(c + R(q)) for q in ((-72, -24, 24, 72) if span > 170 else tw)]
    if wk: stumps(0, 8, GZ + .012); stumps(0, -8, GZ + .012) if wk == 2 else None
_c1 = cam
def cam(keys, dof=2.0, shake=.012, seed=1):
    """hand-held: the eased path is sampled every 3 frames with a little drift added; glows turn to the lens"""
    N = keys[-1][0]; K_ = []
    def ip(f):
        for a, b in zip(keys, keys[1:]):
            if f <= b[0]: u = smooth((f - a[0]) / max(1, b[0] - a[0])); u = u if len(keys) == 2 else (f - a[0]) / max(1, b[0] - a[0]); return V(a[1]).lerp(V(b[1]), u), V(a[2]).lerp(V(b[2]), u), a[3] + (b[3] - a[3]) * u
    for f in sorted({*range(1, N, 3), N}): p, t, l = ip(f); d = (t - p).length; n = V((NZ.noise(V((f * .045, seed, 0))), NZ.noise(V((f * .045, seed, 5))), NZ.noise(V((f * .045, seed, 9))))); K_.append((f, p + n * shake * 1.5, t + n.zxy * shake * d * .5, l))
    c, t = _c1(K_, (dof, None)); c.data.clip_start = .05
    for o in bpy.data.objects:
        if o.get('halo'): k = o.constraints.new('TRACK_TO'); k.target = c; k.track_axis = 'TRACK_Z'; k.up_axis = 'UP_Y'
    return c, t
def ball07(q, s=1.25, tr=True):
    o = whiteball(1.5); o.scale = (s,) * 3; path_ball(o, q); return o
def six(N, hit, v, k=1., spd=1., slow=1., who='yuv', inb=(-.10, 1, 0), kick=0.):
    """left-hander's big hit; ball comes in, leaves with velocity v (m/s) scaled by slow"""
    a = man07(who, True, True); P = strokeL(a, N, hit, 'six', k); c = P[hit - 1]['bat'] + V((-.02, .03, -.10)); u = V(inb).normalized()
    q = [c + u * (hit - f) * .62 * slow + V((0, 0, (.030 + kick) * (hit - f) * slow)) for f in range(1, hit + 1)] + [c + V(v) * ((f - hit) / 24 * slow) - V((0, 0, 4.9 * ((f - hit) / 24 * slow) ** 2)) for f in range(hit + 1, N + 1)]; ball07(q); return a, P, q, c
def main(T, G): H9.main(T, G)
