"""Cast, sets and poses for the Ronaldo story, on top of the Ronaldo-Messi toolkit. Generic CG people, not likenesses; no club or tournament logos."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../ronaldo-messi-cg/src'))
from rshots import *
from mathutils.bvhtree import BVHTree
IVO, GRY = (.86, .86, .84), (.10, .11, .13); FGRN = lin(0, 122, 70)
def plate(tag, name, num, col, country=None, edge=None):
    from PIL import Image, ImageDraw, ImageFont
    out = []; F = lambda s: ImageFont.truetype(FO, s)
    for side in 'fb':
        im = Image.new('RGBA', (1400, 1400), (*col, 0)); d = ImageDraw.Draw(im); k = dict(stroke_width=12 if edge else 0, stroke_fill=(*(edge or col), 255))
        if side == 'b': name and d.text((700, 330), name, (*col, 255), F(210), anchor='mm', **k); d.text((700, 860), str(num), (*col, 255), F(760), anchor='mm', **k)
        else:
            if country: g = Image.open(flag_png('por')).resize((270, 180)); d.rectangle((915, 215, 1201, 411), fill=(255,) * 4); im.paste(g, (923, 223)); d.text((700, 590), country, (*col, 255), F(150), anchor='mm')
            d.text((700, 900 if country else 640), str(num), (*col, 255), F(420), anchor='mm', **k)
        f = f'/root/work/rsk_{tag}_{side}.png'; t = f'{f}.{os.getpid()}.png'; im.save(t); os.replace(t, f); out.append(f)
    return out
#        shirt, trim, shorts, side, socks, sock band, text colour
KITS = dict(por=(RED7, GRN7, GRN7, RED7, RED7, GRN7, (255, 236, 170)), red=(RED7, IVO, IVO, RED7, (.015,) * 3, RED7, (255, 255, 255)), white=(IVO, GRY, IVO, GRY, IVO, GRY, (30, 34, 60)), green=(FGRN, IVO, (.015,) * 3, IVO, FGRN, IVO, (255, 255, 255)), blue=(lin(24, 44, 130), IVO, lin(24, 44, 130), IVO, lin(200, 25, 35), IVO, (255, 255, 255)))
STAGE = dict(boy=dict(age=.195, muscle=.5, weight=.38), teen=dict(age=.315, muscle=.52, weight=.36, height=.55), young=dict(age=.40, muscle=.64, weight=.38, height=.60), man=dict(age=.52, muscle=.78, weight=.42, height=.60))
def foot(tag, kit='por', num=7, name='RONALDO', stage='man', skin='ycm', race=IB, hair='short02', hk=(.05,) * 3, tone=(.84, .70, .60), face_=True, bandage=False, **mac):
    """one footballer"""
    c, t, s, st, sk, sb, tx = KITS[kit]; arm, body, parts, add = human(tag, {**BASE, 'race': dict(race), **STAGE[stage], **mac}, SK[skin], hair=hair, brow='eyebrow001')
    sh = shirt(arm, add, c, t); print_on(sh, arm, plate(f'{tag}_{kit}_{num}', name, num, tx, 'PORTUGAL' if kit == 'por' else None)); tr = trousers(arm, add, s, st); boots(arm, add, (.8, .8, .78), sock=sk); unhide(body); bake_keys(body); socks(arm, body, sk, [(0, .025, sb)])
    if bandage:
        kn = bone(arm, 'lowerleg01.L'); b = from_body(body, 'bandage', lambda q: abs(q.z - kn.z) < .065 and q.x > .02, .008); b.data.materials.append(mat('band', (.85, .84, .80), .9, bump=(140, .4)))
    tuck_low(arm, body, [sh, tr]); fin(parts, hk)
    if face_: expr(body, race)
    a = Actor(arm); a.curl(.35); a.body = body; a.parts = parts; a.add = add; a.headup = .16
    if tone: skin_tone(a, tone)
    return a
MATES = [dict(skin='mcm', hair='short04', hk=(.16, .11, .08), tone=(.9, .78, .68)), dict(skin='yaf', race=AF, hair='short01', hk=(.15,) * 3, tone=None), dict(skin='ycm', hair='short01', hk=(.08,) * 3, tone=(.8, .66, .56)), dict(skin='maf', race=MX, hair='short02', hk=(.1,) * 3, tone=None)]
def mate(i, num, kit='por', **k): return foot(f'mate{i}', kit, num, None, face_=k.pop('face_', True), **MATES[i % 4], **k)
def plain(o, cl):
    """the MakeHuman suits carry a logo on the chest: cover it with cloth copied from the back panel"""
    from PIL import Image
    spot = dict(male_casualsuit04=((1139, 340), (350, 410)), female_casualsuit01=((1618, 471), (492, 471))).get(cl); D = bpy.utils.user_resource('EXTENSIONS', path='.user/user_default/mpfb/data/clothes/')
    for m in o.data.materials if spot else ():
        for n in m.node_tree.nodes:
            k = n.type == 'TEX_IMAGE' and n.image and next((k for k in ('diffuse', 'normal', 'ao') if f'{cl}_{k}' in n.image.name + n.image.filepath), None)
            if not k: continue
            f = f'/root/work/plain_{cl}_{k}.png'
            if not os.path.exists(f): p = Image.open(f'{D}/{cl}/{cl}_{k}.png').convert('RGB'); q = p.size[0] / 2048; (x, y), (u, v) = [[int(c * q) for c in z] for z in spot]; r = int(165 * q); p.paste(p.crop((u - r, v - r, u + r, v + r)), (x - r, y - r)); t = f'{f}.{os.getpid()}.png'; p.save(t); os.replace(t, f)
            cs = n.image.colorspace_settings.name; n.image = bpy.data.images.load(f, check_existing=True); n.image.colorspace_settings.name = cs
def civil(tag, cl, skin='mcm', race=IB, hair='short04', hk=(.08,) * 3, gender=1., age=.6, tint=None, k=1.6, capc=None, tone=(.86, .72, .62), **mac):
    arm, body, parts, add = human(tag, {**BASE, 'race': dict(race), 'gender': gender, 'age': age, 'muscle': .5, **mac}, SK[skin], hair=hair, brow='eyebrow009' if gender < .5 else 'eyebrow001')
    c = add(f'clothes/{cl}/{cl}.mhclo', 'Clothes'); add('clothes/shoes04/shoes04.mhclo', 'Clothes'); plain(c, cl); tint and cloth_tint(c, tint, 0, k); bake_keys(body); fin(parts, hk); expr(body, race); a = Actor(arm); a.curl(.3); a.body = body; a.parts = parts; a.headup = .16; tone and skin_tone(a, tone)
    if capc: cap(a, capc)
    return a
def kid(tag='kid'):
    arm, body, parts, add = human(tag, {**BASE, 'race': dict(IB), **STAGE['boy']}, SK['ycm'], hair='short02', brow='eyebrow001')
    g = [shirt(arm, add, lin(214, 60, 48), IVO), trousers(arm, add, lin(48, 62, 110))]; boots(arm, add, (.5, .5, .48), sock=IVO); unhide(body); bake_keys(body); tuck_low(arm, body, g); fin(parts, (.05,) * 3); expr(body, IB); a = Actor(arm); a.curl(.3); a.body = body; a.parts = parts; a.headup = .16; skin_tone(a, (.86, .72, .62)); return a
def sad(a, f, k=.5, **m):
    kb = a.body.data.shape_keys.key_blocks['smile']; kb.slider_min = -1; kb.value = -k; kb.keyframe_insert('value', frame=f); face(a, f, **m)
# ---------------------------------------------------------------- poses
XR = lambda d: Q((1, 0, 0), math.radians(d))
def sitting(a, zh, legs=((-86, -4), (-82, 4)), lean=(8, 26, 34), hands=None, sob=0.):
    """override a standing pose: hip height zh above ground, per leg (thigh, shin) pitch in degrees, spine/neck lean; hands: 'face', 'knee', 'lap'"""
    def f(fr, p, fl):
        R_ = p[0]; w = sob * math.sin(fr * .9) * (1 if sob else 0); L0, L1, L2 = lean
        for b in ('root', 'spine05', 'spine04'): R_[b] = XR(L0)
        for b in ('spine03', 'spine02'): R_[b] = XR((L0 + L1) / 2 + w * .5)
        for b in ('spine01', 'clavicle.L', 'clavicle.R', 'shoulder01.L', 'shoulder01.R'): R_[b] = XR(L1 + w)
        for b, k in (('neck01', .3), ('neck02', .5), ('neck03', .8), ('head', 1)): R_[b] = XR(L1 + (L2 - L1) * k + w * 1.4)
        for sd, (t, s), x in zip('LR', legs, (1, -1)):
            for b in ('upperleg01', 'upperleg02'): R_[f'{b}.{sd}'] = Q((0, 0, 1), x * .10) @ XR(t)
            for b in ('lowerleg01', 'lowerleg02'): R_[f'{b}.{sd}'] = XR(s)
            R_[f'foot.{sd}'] = XR(min(0, s * .8))
        h = V((0, 0, zh - fl)); W_, P = a.fk(R_, h); H = P['head'] + (P['head'] - P['neck03']).normalized() * .055; n = XR(L2) @ V((0, -1, 0)); p = (R_, h)
        for sd, s in (('L', 1), ('R', -1)):
            if hands == 'face': p = a.reach(*p, sd, H + n * .115 + V((s * .055, 0, -.02)), elbow=V((s * .5, .1, -1)), hand=((V((-s * .10, 0, 1)) + n * -.05).normalized(), -n))
            elif hands == 'knee': K = P['lowerleg01.L']; p = a.reach(*p, sd, K + V((s * .10, .03, .09)), elbow=V((s, .3, -.2)), hand=(V((-s * .5, -.7, -.5)).normalized(), V((0, 0, -1))))
            elif hands == 'lap': K = P[f'lowerleg01.{sd}']; p = a.reach(*p, sd, K + V((-s * .02, .12, .09)), elbow=V((s, .3, -.2)), hand=(V((-s * .2, -1, -.1)).normalized(), V((0, 0, -1))))
        return p
    return f
def chest(a, ramp=(1, 8), lean=.32, side='R', both=False):
    """hand pressed on the heart, body folding forward"""
    def f(fr, p, fl):
        k = smooth((fr - ramp[0]) / (ramp[1] - ramp[0])); ax = p[0]['spine03'] @ V((1, 0, 0))
        for b, w in (('spine02', .5), ('spine01', 1), ('clavicle.L', 1), ('clavicle.R', 1), ('shoulder01.L', 1), ('shoulder01.R', 1), ('neck01', 1), ('neck02', 1.1), ('neck03', 1.3), ('head', 1.5)): p[0][b] = Q(ax, lean * w * k) @ p[0][b]
        W_, P = a.fk(*p); fw = (P['upperarm01.L'] - P['upperarm01.R']).normalized(); up = (P['neck01'] - P['spine03']).normalized(); n = fw.cross(up); n = n if n.y < 0 else -n; C = P['spine01'] * .55 + P['neck01'] * .45
        for sd in ('LR' if both else side): s = 1 if sd == 'L' else -1; p = a.reach(*p, sd, C + n * .185 + fw * (s * .09 + .02) - up * .06, elbow=fw * s - up * .8, hand=((fw * -s + up * .25).normalized(), -n), w=k)
        return p
    return f
def lift(a, w=.085, dz=.38, h0=-.60, ramp=(1, 20)):
    """a cup held low in front, then raised above the head"""
    def f(fr, p, fl):
        W_, P = a.fk(*p); k = smooth((fr - ramp[0]) / (ramp[1] - ramp[0])); fw = P['upperarm01.L'] - P['upperarm01.R']; fw.z = 0; fw.normalize(); c = V((P['spine01'].x, P['spine02'].y - .32 * (1 - k) - .22 * math.sin(math.pi * k) - .04, P['shoulder01.L'].z + h0 + k * (dz + .07 - h0)))
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, c + fw * w * s, elbow=V((s * .9, -.5 * k + .4 * (1 - k), -.3)), hand=(V((-s * .35, -.15 - .4 * (1 - k), 1)).normalized(), V((-s, 0, 0))))
        return p
    return f
def urge(a, f0=1, rate=.42):
    """one arm drives the team on, the other claps down"""
    def f(fr, p, fl):
        W_, P = a.fk(*p); fw = P['upperarm01.L'] - P['upperarm01.R']; fw.z = 0; fw.normalize(); n = V((fw.y, -fw.x, 0)); k = smooth((fr - f0) / 8); q = math.sin(fr * rate)
        p = a.reach(*p, 'R', P['upperarm01.R'] + n * (.30 + .14 * q) - fw * .20 + V((0, 0, .34 + .14 * q)), elbow=-fw + V((0, 0, -.6)), hand=((n + V((0, 0, .9))).normalized(), n + V((0, 0, -.6))), w=k)
        return a.reach(*p, 'L', P['upperarm01.L'] + n * (.30 - .06 * q) + fw * .16 + V((0, 0, -.12 - .10 * q)), elbow=fw + V((0, 0, -.8)), hand=((n + V((0, 0, .2))).normalized(), V((0, 0, 1))), w=k)
    return f
def grips(a, x=.27, z=.80, dy=.08):
    def f(fr, p, fl):
        W_, P = a.fk(*p)
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, V((s * x, P['root'].y + dy, z - fl + .07)), elbow=V((s * .6, 1, -.2)), hand=(V((0, -.35, -1)).normalized(), V((-s, 0, 0))))
        return p
    return f
def tears(a, P, N, n=3, t0=1, every=16, slow=30):
    """drops that run down the cheeks; positions come from a ray onto the face in the rest pose"""
    b = a.body; g = b.vertex_groups['body'].index; vs = [b.matrix_world @ v.co for v in b.data.vertices]; ok = {v.index for v in b.data.vertices if any(q.group == g for q in v.groups)}; T = BVHTree.FromPolygons(vs, [tuple(f.vertices) for f in b.data.polygons if all(i in ok for i in f.vertices)])
    e = [a.parts['eyes'].matrix_world @ v.co for v in a.parts['eyes'].data.vertices]; h0 = a.head['head']; M_ = mat('tear', (.75, .88, 1), .03, coat=1); M_.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 1.; M_.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.8, .9, 1, 1); M_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .25
    for sd in (1, -1):
        E = [p for p in e if p.x * sd > 0]; cx = sum(p.x for p in E) / len(E); cz = sum(p.z for p in E) / len(E)
        for i in range(n):
            o = lathe('tear', [(0, -.0042), (.0030, -.0034), (.0038, -.0010), (.0028, .0026), (.0010, .0068), (0, .0085)], M_, 14); o.rotation_mode = 'QUATERNION'; f0 = t0 + i * every + (5 if sd < 0 else 0) - every
            for f in range(1, N + 1):
                u = max(0, min(1, (f - f0) / slow)); z = cz - .014 - .078 * u ** 1.4; x = cx * (1 + .16 * u); hit = T.ray_cast(V((x, -2, z)), V((0, 1, 0)))[0] or V((x, -.1, z)); q = P[f - 1]; o.location = q['head'] + q['headq'] @ (hit - h0 + V((0, -.0012, 0))); o.rotation_quaternion = q['headq']; s = 0 if u <= 0 or u >= 1 else min(1, u * 6, (1 - u) * 8); o.scale = (s,) * 3
                for d in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(d, frame=f)
            linear(o)
# ---------------------------------------------------------------- sets and props
def sea(): return mat('sea', (.004, .10, .20), .12, bump=(2.2, .35), coat=.4)
def madeira(N, near=(0, -1, 3)):
    """a small green island with white houses and orange roofs"""
    world(1.2, sun_rot=(.85, .12, -.5)); mesh('sea', [(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [(0, 1, 2, 3)], sea()); g = texmat('dirt', 'Ground054', .45, tint=(1.30, .98, .70), bump=1.1, val=1.5)
    island('yard', 9.5, 10.5, GZ + .25, grass_mat(), soil(), rim=.10, rough=.12, seed=4); box('path', (0, -3.4, GZ + .255), (3.4, 9.6, .012), g, 0)
    for x, y, r_, s, c in ((-1.9, 2.0, .16, 1., 0), (2.3, 2.5, -.2, .95, 1), (.2, 4.0, .02, 1.1, 2), (-3.9, 3.0, .3, .75, 2)): house((x, y, GZ + .25), r_, wall=((1.25, 1.22, 1.15), (1.25, 1.18, 1.0), (1.1, 1.2, 1.25))[c], s=s, seed=c)
    for m in {o.data.materials[0].name: o for o in bpy.data.objects if o.name.startswith('roof')}.values(): cloth_tint(m, (1.0, .30, .12), .2, 3.2)
    tree((3.9, .9, GZ + .25), 3.4, 2, 1.2); tree((-4.0, .6, GZ + .25), 3.0, 5, 1.0)
    H = mat('hill', (.03, .10, .03), .9, bump=(3, 1.)); [lathe('hill', [(r * R_, z * R_ * .72) for r, z in ((1, 0), (.8, .18), (.55, .5), (.32, .78), (.12, .97), (0, 1))], H, 40).__setattr__('location', (x, y, 0)) for x, y, R_ in ((-9, 26, 9), (4, 30, 13), (15, 27, 8))]
GM = GZ + .25
def room(warm=False, strength=.12):
    """a bare dormitory at night"""
    world(0, strength=strength, sun=0); gloomy(.9, .3); fl = texmat('wood', 'WoodFloor051', .7, bump=.3); box('floor', (0, 0, GZ - .05), (6, 5, .1), fl, 0); w = texmat('plaster', 'PaintedPlaster017', .5, tint=(.50, .60, .78), bump=.5); box('back', (0, 1.6, GZ + 1.6), (6, .1, 3.3), w, 0); box('side', (-2.1, 0, GZ + 1.6), (.1, 5, 3.3), w, 0)
    K = mat('frame', (.75, .74, .7), .5); G = mat('moonwin', (.10, .20, .48), .3, emit=.5); box('win', (.75, 1.54, GZ + 2.0), (1.0, .03, 1.1), G, 0); [box('fr', (.75 + x, 1.51, GZ + 2.0 + z), s, K, .005) for x, z, s in ((-.52, 0, (.06, .06, 1.2)), (.52, 0, (.06, .06, 1.2)), (0, .56, (1.1, .06, .06)), (0, -.56, (1.1, .06, .06)), (0, 0, (.04, .05, 1.1)), (0, 0, (1.0, .05, .04)))]
    mo = lathe('moon', [(0, 0), (.13, 0), (.13, .01), (0, .012)], mat('moon', (1, .96, .85), .4, emit=5), 40); mo.rotation_euler.x = math.pi / 2; mo.location = (.98, 1.52, GZ + 2.26)
    light('key', (1.6, -1.6, 2.9), (0, 0, .8), 95, 1.0, (.62, .76, 1)); light('rim', (.9, 1.35, 2.3), (0, 0, 1), 60, .8, (.45, .62, 1)); light('low', (-1.6, -1.8, 1.2), (0, 0, .8), 16, .8, (1, .75, .5))
def light(n, at, to, e, size, col):
    o = link(bpy.data.objects.new(n, bpy.data.lights.new(n, 'AREA'))); o.data.energy = e; o.data.size = size; o.data.color = col; o.location = V(at) + V((0, 0, GZ)); o.rotation_euler = (V(to) - V(at)).to_track_quat('-Z', 'Y').to_euler(); return o
def bed(x, y, rz=0):
    e = link(bpy.data.objects.new('bed', None)); W_ = mat('bedwood', (.20, .10, .045), .5, bump=(12, .2)); S_ = mat('sheet', (.66, .68, .72), .9, bump=(7, .5)); B_ = mat('blanket', (.05, .12, .30), .95, bump=(60, .3))
    for o in (box('fr', (0, 0, .22), (2.0, .92, .12), W_, .01), box('m', (0, 0, .36), (1.94, .88, .18), S_, .06), box('b', (.32, -.01, .375), (1.28, .93, .175), B_, .06), box('p', (-.70, 0, .49), (.42, .66, .13), S_, .06), box('h', (-1.0, 0, .45), (.06, .92, .9), W_, .02), *[box('leg', (x_, y_, .1), (.07, .07, .2), W_, .01) for x_ in (-.94, .94) for y_ in (-.4, .4)]): o.parent = e
    e.location = (x, y, GZ); e.rotation_euler.z = rz; return e
def heart(s=1.):
    """smooth heart made of shrinking outline rings"""
    n, k = 72, 14; vs = []
    for j in range(-k, k + 1):
        v = j / k * math.pi / 2; r = math.cos(v) ** .62 if abs(j) < k else 0
        for i in range(n): t = 2 * math.pi * i / n; vs.append((16 * math.sin(t) ** 3 / 17 * r, math.sin(v) * .46, ((13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17 + .1) * r - .1))
    fs = [((j * n + i), (j * n + (i + 1) % n), ((j + 1) * n + (i + 1) % n), ((j + 1) * n + i)) for j in range(2 * k) for i in range(n)]; o = mesh('heart', vs, fs, mat('heart', (.62, .006, .012), .18, emit=.30, coat=.9, bump=(3, .12)), True); m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1; o.scale = (s,) * 3; return o
def suitcase():
    e = link(bpy.data.objects.new('case', None)); L_ = mat('case', (.22, .10, .04), .45, bump=(90, .3), coat=.2); K = mat('caseb', (.03, .02, .015), .5); [setattr(o, 'parent', e) for o in (box('c', (0, 0, -.25), (.15, .50, .34), L_, .025), box('s1', (0, -.14, -.25), (.158, .035, .348), K, .004), box('s2', (0, .14, -.25), (.158, .035, .348), K, .004), box('h', (0, 0, -.045), (.03, .14, .025), K, .01), box('ha', (0, -.06, -.062), (.03, .02, .05), K, .004), box('hb', (0, .06, -.062), (.03, .02, .05), K, .004))]; return e
def silver_cup(s=1.0, name='scup'):
    """a generic tall silver cup"""
    e = trophy(name, s); S_ = bpy.data.materials.get('silver') or mat('silver', (.92, .93, .96), .34, 1.)
    for c in e.children:
        for i, m in enumerate(c.data.materials):
            if m.name.startswith('gold'): c.data.materials[i] = S_
    e.scale = (s, s, s * 1.2); return e
PED = lambda: bpy.data.materials.get('ped') or mat('ped', (.02, .02, .025), .2, coat=.6)
