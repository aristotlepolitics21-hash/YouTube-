"""Realism pass on top of edg99: cloth folds, ribbed pads and gloves, advertising boards, worn pitch, natural sky and grass, focus and motion blur, finer render settings."""
from edg99 import *
import edg99 as E99, types
from mathutils import noise as NZ
_man, _edg, _cam, _L83 = man99, edg, cam, L83
def attr(o, name, vals, kind='FLOAT'):
    a = o.data.attributes.get(name) or o.data.attributes.new(name, kind, 'POINT')
    for v, x in zip(a.data, vals): setattr(v, 'value' if kind == 'FLOAT' else 'vector', x)
def ridge(q, sh=2.0): return max(0., 1 - abs(NZ.noise(q)) * 2.6) ** sh
def gs(x, w): return math.exp(-(x / w) ** 2)
def sculpt(o, fn, dens=0):
    """move the rest mesh along its normals by fn(world point) metres; keep the height (creases get darker) and the rest position"""
    if dens: densify(o, dens)
    me = o.data; mw = o.matrix_world; mi = mw.inverted(); P = [mw @ v.co for v in me.vertices]; n3 = mw.to_3x3(); Nn = [(n3 @ v.normal).normalized() for v in me.vertices]; H = []
    for v, p, n in zip(me.vertices, P, Nn):
        r = fn(p, n); d, h, sh = r if len(r) == 3 else (*r, None); q = p + n * d + (sh or V()); v.co = mi @ q; H.append(h)
    attr(o, 'fold', H); attr(o, 'rest', P, 'FLOAT_VECTOR'); me.update()
def crease(m, lo=.55, fine=(260, .22), wr=(16, .35)):
    """colour darkens in the folds; fine weave and small wrinkles fixed to the cloth"""
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes['Principled BSDF']; f = N('ShaderNodeAttribute'); f.attribute_name = 'fold'; r = N('ShaderNodeMapRange'); r.inputs['To Min'].default_value = lo; r.inputs['To Max'].default_value = 1.06; L(f.outputs['Fac'], r.inputs['Value']); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1
    b = p.inputs['Base Color']
    if b.is_linked: L(b.links[0].from_socket, x.inputs['A'])
    else: x.inputs['A'].default_value = b.default_value
    L(r.outputs[0], x.inputs['B']); L(x.outputs['Result'], b); a = N('ShaderNodeAttribute'); a.attribute_name = 'rest'; prev = None
    for sc, st, ds in ((wr[0], wr[1], .012), (fine[0], fine[1], .0012)):
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 3; L(a.outputs['Vector'], n.inputs['Vector']); u = N('ShaderNodeBump'); u.inputs['Strength'].default_value = st; u.inputs['Distance'].default_value = ds; L(n.outputs[0], u.inputs['Height'])
        if prev: L(prev.outputs[0], u.inputs['Normal'])
        prev = u
    L(prev.outputs[0], p.inputs['Normal']); p.inputs['Sheen Weight'].default_value = .12; return m
def dress(a, padded):
    arm = a.arm; B = lambda n: bone(arm, n); hip, kn, an, sh = B('upperleg01.L'), B('lowerleg01.L'), B('foot.L'), B('upperarm01.L'); sd = hash(arm.name) % 97
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' and m.object == arm for m in o.modifiers)]:
        nm = o.name.lower()
        if 'polo' in nm:
            def f(p, n):
                s = 1 if p.x > 0 else -1; low = smooth((sh.z - .10 - p.z) / .45); q = V((p.x * 7 + sd, p.y * 7, p.z * 2.2)); w = NZ.noise(q * .7) * .5; a_ = ridge(q + V((w, w, 0)), 1.7); k = V(((p.x * s * .8 + p.z * .6) * 9, p.y * 6 + s * 5, (p.z * .8 - p.x * s * .6) * 2.5 + sd)); b_ = ridge(k, 1.6)
                arm_ = smooth((abs(p.x) - sh.x) / .05); h = a_ * low + b_ * (1 - low) * .8 + arm_ * .3 * ridge(V((p.x * 22, p.y * 9, p.z * 9))); return h * (.015 + .010 * low) + .004 * low, .25 + .75 * min(1, h)
            sculpt(o, f, 1); [crease(m) for m in o.data.materials]
        elif 'pants' in nm:
            def f(p, n):
                s = 1 if p.x > 0 else -1; t = max(0, min(1, (hip.z - p.z) / (hip.z - an.z))); cx = hip.x + (an.x - hip.x) * t; q = V((p.x * 10 + s * 4 + sd, p.y * 10, p.z * 2.0)); w = NZ.noise(q * .6) * .6; v_ = ridge(q + V((w, -w, 0)), 1.7)
                z_ = V((p.x * 5 + s * 9, p.y * 5, p.z * 21 + NZ.noise(p * 9) * 1.4)); g = ridge(z_, 1.4) * (gs(p.z - kn.z, .10) + gs(p.z - an.z - .08, .09) + .7 * gs(p.z - hip.z + .06, .07)); h = min(1, v_ * .8 + g)
                if padded and p.z < kn.z + .16: return -.004, .7, V((cx * s - p.x, 0, 0)) * .10 * smooth((kn.z + .16 - p.z) / .08)
                return h * .021 + .012 * smooth(t * 2.5), .25 + .75 * h
            sculpt(o, f, 0 if len(o.data.vertices) > 9000 else 1); [crease(m) for m in o.data.materials]
        elif nm.startswith('pads'):
            def f(p, n):
                s = 1 if p.x > 0 else -1; t = (p.z - an.z) / (kn.z - an.z); cx = (an.x + (kn.x - an.x) * t) * s; r = abs(math.sin(PI * (p.x - cx) / .034)) ** .6; k = smooth((p.z - kn.z + .07) / .02) * (1 - smooth((p.z - kn.z - .10) / .02)); c = abs(math.sin(PI * (p.z - kn.z) / .055)) ** .6; h = r * (1 - k) + c * k; return h * .010 + k * .008, h
            sculpt(o, f, 2); m = mat('padh', (.80, .79, .74), .55); crease(m, .42, (180, .15), (30, .12)); setmat(o, m)
        elif nm.startswith('glove'):
            w = B('wrist.' + nm[5].upper()); d = (B('finger3-1.' + nm[5].upper()) - w).normalized()
            def f(p, n): s = (p - w).dot(d); h = abs(math.sin(PI * s / .024)) ** .5 if s > .045 else .9 * abs(math.sin(PI * s / .045)) ** .5; return h * .0036, h
            sculpt(o, f, 1); m = mat('glvh', (.80, .79, .74), .6); crease(m, .40, (200, .15), (40, .15)); setmat(o, m)
        elif 'shoes' in nm: sculpt(o, lambda p, n: (0, 1)); [crease(m, 1, (300, .1), (40, .15)) for m in o.data.materials]
    return a
def man99(who, bat_=False, *k, **q): return dress(_man(who, bat_, *k, **q), bat_)
L83 = types.SimpleNamespace(man=lambda who, bat_=False, *k, **q: dress(_L83.man(who, bat_, *k, **q), bat_))
# ---------------------------------------------------------------- ground
AD = [('EDGBASTON', (12, 34, 92), (255, 255, 255)), ('WORLD CUP 1999', (245, 245, 240), (190, 20, 30)), ('SEMI-FINAL', (196, 24, 32), (255, 255, 255)), ('AUSTRALIA', (244, 196, 30), (0, 80, 45)), ('17 JUNE 1999', (20, 20, 24), (250, 210, 60)), ('SOUTH AFRICA', (0, 92, 52), (250, 200, 50))]
def boards(y0=15.62, half=11, ang=0.):
    from PIL import Image, ImageDraw, ImageFont
    f = '/root/work/ads99.png'; W, H = 700, 130; im = Image.new('RGB', (W * 6, H)); d = ImageDraw.Draw(im)
    for i, (s, b, c) in enumerate(AD):
        d.rectangle((i * W, 0, i * W + W, H), fill=b); k = 96
        while ImageFont.truetype(K92.FB, k).getlength(s) > W * .86: k -= 3
        d.text((i * W + W / 2, H / 2), s, c, ImageFont.truetype(K92.FB, k), anchor='mm'); d.line((i * W, 0, i * W, H), fill=(90, 90, 90), width=5)
    t_ = f'{f}.{os.getpid()}.png'; im.save(t_); os.replace(t_, f); m = bpy.data.materials.new('ads'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); p = m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .45
    o = mesh('ads', [(-half, y0, .27), (half, y0, .27), (half, y0, 1.0), (-half, y0, 1.0)], [(0, 1, 2, 3)], m); uv = o.data.uv_layers.new(); r = half * 2 / 3.94 / 6
    for l, c in zip(uv.data, ((0, 0), (r, 0), (r, 1), (0, 1))): l.uv = c
    o.rotation_euler.z = ang; return o
def multiply(m, sc, lo, hi, a=.35, b=.65, stretch=(1, 1, 1)):
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes['Principled BSDF']; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 6; r = N('ShaderNodeMapRange'); L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector']); L(n.outputs[0], r.inputs['Value'])
    for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, lo, hi)): r.inputs[k].default_value = v
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; s = p.inputs['Base Color']; L(s.links[0].from_socket, x.inputs['A']) if s.is_linked else setattr(x.inputs['A'], 'default_value', s.default_value); L(r.outputs[0], x.inputs['B']); L(x.outputs['Result'], s)
def edg(N=60, near=(0, -8, 4), grass=8000, ends=(1,), sides=(), **k):
    _edg(N, near=near, grass=int(grass * 1.7), ends=ends, sides=sides, **k)
    for e in ends: boards(ang=0 if e == 1 else PI)
    for s in sides: boards(ang=-PI / 2 if s == 1 else PI / 2)
    M_ = bpy.data.materials
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == 'HUE_SAT': n.inputs['Saturation'].default_value = .86
    s = bpy.data.objects['sun']; s.data.energy *= 1.22; s.data.angle = .012; s.data.color = (1, .90, .77)
    if 'strip' in M_: multiply(M_['strip'], 1.6, .74, 1.10, stretch=(1, .45, 1)); multiply(M_['strip'], 14, .86, 1.06)
    multiply(M_['grass'], .8, .72, 1.12); multiply(M_['blade'], 1.1, .42, .95, stretch=(1, 1, .1))
    for n in M_['grass'].node_tree.nodes:
        if n.type == 'HUE_SAT': n.inputs['Saturation'].default_value = .95
    for q in ('tleaf', 'tleaf2'):
        if q in M_: p = M_[q].node_tree.nodes['Principled BSDF']; c = p.inputs['Base Color'].default_value; p.inputs['Base Color'].default_value = (c[0] * .85, c[1] * .68, c[2] * .9, 1); p.inputs['Transmission Weight'].default_value = 0
# ---------------------------------------------------------------- lens, ball, titles
FST = 2.0
def cam(keys, dof=None, shake=0): return _cam(keys, dof or (FST, None), shake)
def whiteball(s=1.5): return E99.whiteball(1.12 + max(0, s - 1.5) * .4)
def flying(o, q): path_ball(o, q); trail(q, len(q), (1, .93, .80), r=.0075, e=1.1, tail=1.0)
YT = lambda: mat('ty', (.92, .47, .015), .22, emit=.12, coat=.6); WT = lambda: mat('tw_', (.88, .88, .86), .22, emit=.10, coat=.6); RT2 = lambda: mat('tr2', (.72, .008, .008), .22, emit=.12, coat=.6)
def main(T, G):
    import argparse, time; p = argparse.ArgumentParser(); p.add_argument('shot'); p.add_argument('--frames'); p.add_argument('--w', type=int, default=864); p.add_argument('--spp', type=int, default=12); p.add_argument('--out', default='/root/work/hq'); p.add_argument('--threads', type=int, default=2); p.add_argument('--noblur', action='store_true'); g = p.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True); a, b = T[g.shot]; N = b - a; sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, N; t = time.time(); G[g.shot](N); sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = g.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_quality = os.environ.get('DQ', 'BALANCED'); c.denoising_prefilter = 'FAST'; sc.render.use_persistent_data = True
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.seed = 1
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'; sc.view_settings.exposure = .40
    sc.render.use_motion_blur = not g.noblur and g.shot != 'cv'; sc.render.motion_blur_shutter = .4
    sc.render.resolution_x = g.w; sc.render.resolution_y = g.w * 16 // 9; sc.render.image_settings.file_format = 'PNG'; sc.render.threads_mode = 'FIXED'; sc.render.threads = g.threads
    print('BUILD', g.shot, N, round(time.time() - t, 1), flush=True); os.makedirs(f'{g.out}/{g.shot}', exist_ok=True); t = time.time(); k = 0
    for f in ([int(x) for x in g.frames.split(',')] if g.frames else range(1, N + 1)):
        q = f'{g.out}/{g.shot}/{f:04d}.png'
        if os.path.exists(q): continue
        sc.frame_set(f); sc.render.filepath = q[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(q[:-4] + '.part.png', q); k += 1; print('F', g.shot, f, round(time.time() - t, 1), flush=True)
    print('DONE', g.shot, k, round((time.time() - t) / max(k, 1), 2), 's/frame', flush=True)
