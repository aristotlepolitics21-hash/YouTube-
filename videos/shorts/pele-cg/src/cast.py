from people import *; from anim import *
import sets
Y, G, B, W = (.85, .52, .015), (.01, .16, .05), (.01, .05, .42), (.8, .8, .78)
RB, LB, K, RED = (.012, .035, .30), (.25, .52, .8), (.012, .012, .014), (.5, .015, .02)
AF, CA = dict(african=1., asian=0., caucasian=0.), dict(african=0., asian=0., caucasian=1.); MX = dict(african=.45, asian=.1, caucasian=.45)
SK = {'yaf': 'young_african_male/young_african_male.mhmat', 'maf': 'mindfront_skin_male_african_middleage/mindfront_skin_male_african_middleage.mhmat', 'ycm': 'young_caucasian_male/young_caucasian_male.mhmat',
      'mcm': 'middleage_caucasian_male/middleage_caucasian_male.mhmat', 'faf': 'middleage_african_female/middleage_african_female.mhmat', 'yam': 'young_asian_male/young_asian_male.mhmat', 'oaf': 'middleage_african_male/middleage_african_male.mhmat',
      'ycf': 'young_caucasian_female/young_caucasian_female.mhmat', 'yff': 'young_african_female/young_african_female.mhmat'}
def darken(parts, k):
    for m in parts['hair'].data.materials:
        nt = m.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = p.inputs['Base Color']
        if s.links:
            x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; src = s.links[0].from_socket
            nt.links.new(src, x.inputs['A']); x.inputs['B'].default_value = (*k, 1); nt.links.new(x.outputs['Result'], s)
        p.inputs['Roughness'].default_value = .75
def eyes(parts):
    im = bpy.data.images.load(f'{DATA}/eyes/materials/brown_eye.png', check_existing=True)
    for m in parts['eyes'].data.materials:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE': n.image = im
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Roughness'].default_value = .08
BASE = dict(gender=1., age=.5, muscle=.62, weight=.42, height=.5, proportions=.7)
def player(name, kit='yellow', num=10, skin='yaf', race=AF, hair='culturalibre_hair_02', hk=(.25, .25, .25), brow='eyebrow001', face=True, **mac):
    arm, body, parts, add = human(name, {**BASE, 'race': dict(race), **mac}, SK[skin], hair=hair, brow=brow)
    k = {'yellow': (Y, G, B, W, W, [(0, .018, G), (.018, .036, Y)], G), 'blue': (RB, W, W, None, W, [(0, .02, RB)], W), 'arg': (LB, W, K, None, K, [(0, .02, LB)], K), 'fra': (W, RB, W, None, W, [(0, .02, RB)], (.012, .03, .22)), 'ita': ((.010, .065, .42), W, W, None, (.010, .065, .42), [(0, .02, W)], (.80, .58, .20)), 'ref': ((.014, .014, .016), (.75, .62, .05), K, None, K, [(0, .02, W)], W), 'arg86': ((.030, .11, .56), (.9, .9, .9), K, None, W, None, (.72, .74, .78)), 'eng': (W, (.02, .04, .22), W, None, W, [(0, .02, (.02, .04, .22))], (.02, .04, .22)), 'gk86': ((.36, .39, .43), (.03, .10, .42), W, None, W, None, (.03, .06, .30)), 'keeper': ((.02, .22, .07), K, K, None, K, None, W),
         'old': ((.75, .72, .62), (.35, .02, .02), (.55, .53, .46), None, (.35, .02, .02), [(0, .02, W)], (.35, .02, .02))}[kit]
    sh = shirt(arm, add, k[0], k[1], num, k[6])
    if kit == 'arg':   # sky-blue and white vertical stripes
        a = sh.data.color_attributes['cloth']
        for v in sh.data.vertices:
            c = a.data[v.index].color
            if abs(c[0] - LB[0]) < .02 and int(math.floor((v.co.x + 5) / .055)) % 2: a.data[v.index].color = (*W, 1)
    if kit == 'arg86':   # two blues in vertical stripes, as bought in Mexico City
        a = sh.data.color_attributes['cloth']
        for v in sh.data.vertices:
            c = a.data[v.index].color
            if abs(c[2] - .56) < .03 and int(math.floor((v.co.x + 5) / .05)) % 2: a.data[v.index].color = (.010, .035, .25, 1)
    tr = trousers(arm, add, k[2], k[3]); boots(arm, add, sock=k[4]); unhide(body); bake_keys(body); socks(arm, body, k[4], k[5]); tuck(body, [sh, tr]); fin(parts, hk); 
    if face: expressions(body)
    a = Actor(arm); a.curl(.35); a.body = body; a.parts = parts; return a
def fin(parts, hk): 
    eyes(parts)
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.use_deform_preserve_volume = False
    if 'hair' in parts: darken(parts, hk)
def boy(name='boy'):
    arm, body, parts, add = human(name, {**BASE, 'race': dict(AF), 'age': .175, 'muscle': .5, 'weight': .38}, SK['yaf'], hair='culturalibre_hair_02')
    g = [shirt(arm, add, (.60, .50, .30), (.45, .36, .2)), trousers(arm, add, (.16, .11, .06))]; unhide(body); bake_keys(body); tuck(body, g); fin(parts, (.25,) * 3); expressions(body); a = Actor(arm); a.curl(.3); a.body = body; a.parts = parts; return a
def mother(name='mother'):
    arm, body, parts, add = human(name, {**BASE, 'race': dict(AF), 'gender': 0., 'age': .56, 'muscle': .45, 'weight': .55}, SK['faf'], hair='bob01', brow='eyebrow009')
    c = add('clothes/female_elegantsuit01/female_elegantsuit01.mhclo', 'Clothes'); add('clothes/shoes04/shoes04.mhclo', 'Clothes'); bake_keys(body); fin(parts, (.3,) * 3); expressions(body); a = Actor(arm); a.curl(.3); a.body = body; a.parts = parts; return a

def face(a, f, **k):
    """key expression weights"""
    for n, v in k.items():
        for q in ([n + '_l', n + '_r'] if n in ('blink', 'browup', 'browdn') else [n]):
            kb = a.body.data.shape_keys.key_blocks[q]; kb.slider_max = 2; kb.value = v * {'smile': 1.5, 'open': .6}.get(n, 1); kb.keyframe_insert('value', frame=f)
def blink(a, f):
    face(a, f - 2, blink=0); face(a, f, blink=1); face(a, f + 1, blink=1); face(a, f + 4, blink=0)

SPECT = [('yaf', AF, 'male_casualsuit06', 'short02', 1.), ('ycm', CA, 'male_casualsuit03', 'short04', 1.), ('mcm', CA, 'male_casualsuit01', 'short01', 1.), ('oaf', AF, 'male_casualsuit04', 'culturalibre_hair_02', 1.), ('ycf', CA, 'female_casualsuit01', 'ponytail01', 0.), ('yff', AF, 'female_elegantsuit01', 'bob01', 0.)]
TINT = [(1, 1, 1), (1, .9, .3), (.9, .3, .25), (.35, .8, .45), (.4, .55, 1), (1, .75, .5)]
def crowd(cols, rows, x0, y0, z0, dx=.62, dy=.8, dz=.42, seed=5, cache='/root/work/crowd.blend'):
    """terrace full of real (decimated) people in cheering poses"""
    if not os.path.exists(cache): build_crowd(cache)
    with bpy.data.libraries.load(cache) as (s, d): d.meshes = [m for m in s.meshes if m.startswith('sp')]
    ms = list(d.meshes); r = random.Random(seed); con = sets.mat('concrete', (.38, .37, .35), .9, bump=(8, .3))
    e = []
    for j in range(rows):
        sets.box('step', (x0, y0 + j * dy, z0 + (j + 1) * dz - dz / 2 - .5 + .0), (cols * dx + 1, dy, dz + 1.0), con, .01)
        for i in range(cols):
            if r.random() < .06: continue
            o = bpy.data.objects.new('p', r.choice(ms)); sets.link(o); x = x0 + (i - cols / 2 + .5) * dx + r.uniform(-.1, .1); z = z0 + (j + 1) * dz
            o.location = (x, y0 + j * dy, z); o.rotation_euler.z = r.uniform(-.3, .3); s = r.uniform(.94, 1.04); o.scale = (s, s, s); e.append((o, z, r.random()))
    return e
def cheer(e, f0, f1, amp=.16, fps=24):
    for o, z, p in e:
        if p < .55: continue
        f = f0 - int(p * 20)
        while f < f1 + 12:
            for df, h in ((0, 0), (5, amp * p), (10, 0)): o.location.z = z + h; o.keyframe_insert('location', index=2, frame=f + df)
            f += 11 + int(p * 7)
def hue(o):
    """every spectator gets a different clothing colour"""
    for m in o.data.materials:
        nt = m.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = p.inputs['Base Color']
        if not s.links: continue
        i = nt.nodes.new('ShaderNodeObjectInfo'); h = nt.nodes.new('ShaderNodeHueSaturation'); w = nt.nodes.new('ShaderNodeMix'); w.data_type = 'RGBA'; w.blend_type = 'MULTIPLY'; w.inputs['Factor'].default_value = .8
        r = nt.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = 'CONSTANT'; C = [(1, .75, .08), (.9, .9, .9), (.1, .55, .2), (1, .3, .2), (.95, .9, .8), (.25, .4, 1), (1, .8, .1), (.8, .8, .85)]
        while len(cr.elements) < len(C): cr.elements.new(.5)
        for k, (e, c) in enumerate(zip(cr.elements, C)): e.position = k / len(C); e.color = (*c, 1)
        nt.links.new(i.outputs['Random'], r.inputs[0]); h.inputs['Saturation'].default_value = .25; h.inputs['Value'].default_value = 2.2
        nt.links.new(s.links[0].from_socket, h.inputs['Color']); nt.links.new(h.outputs[0], w.inputs['A']); nt.links.new(r.outputs[0], w.inputs['B']); nt.links.new(w.outputs['Result'], s)
def build_crowd(cache):
    out = []; poses = [('79_69', 2.27), ('22_16', 2.4), ('79_69', 7.94), ('140_06', 1.0), ('22_16', 2.55), ('79_69', 2.6)]
    for i, (sk, race, cl, hair, gen) in enumerate(SPECT):
        arm, body, parts, add = human(f's{i}', {**BASE, 'race': dict(race), 'gender': gen, 'age': .5 + .05 * (i % 3)}, SK[sk], hair=hair)
        hue(add(f'clothes/{cl}/{cl}.mhclo', 'Clothes', 0)); add('clothes/shoes04/shoes04.mhclo', 'Clothes', 0); bake_keys(body); a = Actor(arm)
        for t in ('lashes', 'teeth'): bpy.data.objects.remove(parts.pop(t))
        for k in (i % 6, (i + 1) % 6, (i + 3) % 6):
            c, t = poses[k]; p = a.play(c, t, t); a.key(1, p, floor=-a.sole(p)); bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get(); obs = []
            for o in [o for o in arm.children if o.type == 'MESH']:
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = sets.link(bpy.data.objects.new('tmp', me)); q.matrix_world = o.matrix_world; obs.append(q)
                if o is body:
                    dm = q.modifiers.new('d', 'DECIMATE'); dm.ratio = .3
            bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
            for q in obs:
                if q.modifiers: me = bpy.data.meshes.new_from_object(q.evaluated_get(dg)); q.modifiers.clear(); q.data = me
            bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); bpy.ops.object.transform_apply()
            obs[0].data.name = f'sp{i}{k}'; out.append(obs[0].data); 
            for m in out[-1].materials:   # spectators do not need subsurface skin
                for n in m.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED': n.inputs['Subsurface Weight'].default_value = 0
        a.arm.animation_data_clear()
    for im in bpy.data.images:
        if im.size[0] > 512: im.scale(512, 512 * im.size[1] // im.size[0]); im.pack()
    bpy.data.libraries.write(cache, set(out)); bpy.ops.wm.read_factory_settings(use_empty=True)
