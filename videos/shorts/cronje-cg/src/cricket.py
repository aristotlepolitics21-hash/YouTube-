"""Cricket cast and props on top of the Pele short's toolkit (../../pele-cg/src)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../pele-cg/src'))
from shots import *
import sets as _s
GRN, GLD, CRM, NVY = (.004, .11, .045), (.85, .5, .02), (.78, .76, .68), (.012, .03, .16)
def attach(o, a, bn):
    """rigidly follow one bone; o is modelled in the rig's rest space"""
    o.data.transform(o.matrix_basis); o.matrix_basis = M.Identity(4); g = o.vertex_groups.new(name=bn); g.add(range(len(o.data.vertices)), 1, 'REPLACE'); o.parent = a.arm; m = o.modifiers.new('arm', 'ARMATURE'); m.object = a.arm
    o.modifiers.move(len(o.modifiers) - 1, 0); return o
def cloth_tint(o, col, sat=0., k=1.):
    for m in o.data.materials:
        nt = m.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = p.inputs['Base Color']
        if not s.links: s.default_value = (*col, 1); continue
        h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = k; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; x.inputs['B'].default_value = (*col, 1)
        nt.links.new(s.links[0].from_socket, h.inputs['Color']); nt.links.new(h.outputs[0], x.inputs['A']); nt.links.new(x.outputs['Result'], s)
def headbox(a):
    """rest-space centre and half sizes of the skull at brow height"""
    b = a.body; e = [a.parts['eyes'].matrix_world @ v.co for v in a.parts['eyes'].data.vertices]; ze = sum(p.z for p in e) / len(e)
    g = b.vertex_groups['body'].index; P = [b.matrix_world @ v.co for v in b.data.vertices if any(q.group == g for q in v.groups)]; T = max(p.z for p in P); H = [p for p in P if p.z > ze + .035]
    x = max(abs(p.x) for p in H); y0, y1 = min(p.y for p in H), max(p.y for p in H); return V((0, (y0 + y1) / 2, ze)), x, (y1 - y0) / 2, T - ze
def cap(a, col, peak=None, badge=None):
    c, rx, ry, h = headbox(a); z0 = c.z + .043; H = h - .043 + .022; rx += .011; ry += .012; n, k = 40, 9; vs, fs = [], []
    for j in range(k + 1):
        t = j / k * math.pi / 2
        for i in range(n): u = 2 * math.pi * i / n; r = math.cos(t) ** .75 if j < k else 0; vs.append((rx * r * math.cos(u), c.y + ry * r * math.sin(u), z0 + H * math.sin(t)))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]
    o = mesh('cap', vs, fs, mat('cap', col, .85, bump=(300, .15)), True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .004; attach(o, a, 'head')
    pv, pf = [], []; m = 14
    for j in range(6):
        q = j / 5
        for i in range(m + 1): w = (i / m - .5) * 2.1; e = q * .068 * math.cos(w * .75) ** .6; pv.append(((rx + e * .35) * math.sin(w), c.y - (ry + e) * math.cos(w), z0 + .002 - .020 * q - .012 * q * (w / 1.05) ** 2 * 2))
    pf = [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(5) for i in range(m)]
    o = mesh('peak', pv, pf, mat('peak', peak or col, .7), True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .004; attach(o, a, 'head')
    if badge: o = lathe('badge', [(0, 0), (.016, 0), (.016, .004), (0, .005)], mat('badge', badge, .4), 20); o.matrix_basis = M.Translation((0, c.y - ry * .965, z0 + .035)) @ M.Rotation(math.pi / 2 - .25, 4, 'X'); attach(o, a, 'head')
    if 'hair' in a.parts: bisect(a.parts['hair'], (0, 0, z0 + .012), (0, 0, 1))
CAST = dict(hero=('ycm', CA, 'short02', (.16, .11, .07), .52), eng=('mcm', dict(african=.05, asian=.35, caucasian=.6), 'short04', (.05, .04, .04), .5), p1=('ycm', CA, 'short04', (.5, .36, .2), .45), p2=('yaf', AF, 'short01', (.15,) * 3, .47),
            p3=('mcm', CA, 'short01', (.25, .18, .12), .58), p4=('maf', AF, 'culturalibre_hair_02', (.15,) * 3, .5), bookie=('mcm', dict(african=.1, asian=.2, caucasian=.7), 'short04', (.04,) * 3, .62), cop=('yam', dict(african=.25, asian=.3, caucasian=.45), 'short04', (.03,) * 3, .55))
def expr(body, race):
    d = 'african' if race.get('african', 0) > .5 else 'caucasian'; expressions(body, d)
def tuck_low(arm, body, g):
    tuck(body, g); z = bone(arm, 'neck01').z - .06; body.vertex_groups['covered'].remove([v.index for v in body.data.vertices if (body.matrix_world @ v.co).z > z and abs((body.matrix_world @ v.co).x) < .11])
def person(who, wear='odi', capcol=None, num=None, face=True, name=None, **mac):
    sk, race, hair, hk, age = CAST[who]; arm, body, parts, add = human(name or who, {**BASE, 'race': dict(race), 'age': age, 'muscle': .58, **mac}, SK[sk], hair=hair); g = []; white = None
    if wear in ('odi', 'test', 'engtest'):
        c, t, l = {'odi': (GRN, GLD, GRN), 'test': (CRM, GRN, CRM), 'engtest': (CRM, NVY, CRM)}[wear]
        sh = add('clothes/namuhekam_male_polo_shirt/namuhekam_male_polo_shirt.mhclo', 'Clothes', 0); densify(sh, 1); bd = boundary(sh); lo, hi = bone(arm, 'root').z, bone(arm, 'spine01').z
        from mathutils.kdtree import KDTree
        E = [p for p in bd if p.z > lo + .12]; kd = KDTree(len(E)); [kd.insert(p, i) for i, p in enumerate(E)]; kd.balance(); xs = bone(arm, 'upperarm01.L').x
        side = lambda p: wear == 'odi' and abs(p.x) < xs and abs(p.y - bone(arm, 'spine03').y - .0) < .018 and p.z < bone(arm, 'spine02').z
        paint(sh, lambda p: t if kd.find(p)[2] < .013 or side(p) else c); setmat(sh, fabric(sh.name, c)); tr = trousers(arm, add, l, GLD if wear == 'odi' else None, shorts=False); boots(arm, add, (.75, .75, .73), (.5, .5, .48), sock=l); g = [sh, tr]
    elif wear == 'suit': g = [add('clothes/male_elegantsuit01/male_elegantsuit01.mhclo', 'Clothes')]; add('clothes/shoes04/shoes04.mhclo', 'Clothes')
    elif wear == 'khaki': o = add('clothes/male_casualsuit01/male_casualsuit01.mhclo', 'Clothes'); cloth_tint(o, (.62, .43, .22), 0, 2.2); g = [o]; add('clothes/shoes04/shoes04.mhclo', 'Clothes')
    elif wear == 'casual': g = [add('clothes/male_casualsuit03/male_casualsuit03.mhclo', 'Clothes')]; add('clothes/shoes04/shoes04.mhclo', 'Clothes')
    if wear in ('odi', 'test', 'engtest'): unhide(body)
    bake_keys(body); (tuck_low(arm, body, g) if wear in ('odi', 'test', 'engtest') else None); fin(parts, hk); expr(body, race) if face else None
    a = Actor(arm); a.curl(.35); a.body = body; a.parts = parts; a.add = add; a.headup = .16
    if capcol: cap(a, *capcol)
    return a
SACAP, ENGCAP = (GRN, GRN, GLD), (NVY, NVY, (.8, .8, .8))
# ---------------------------------------------------------------- props
def wood(): return bpy.data.materials.get('willow') or mat('willow', (.62, .40, .19), .5, bump=(14, .12), coat=.2)
def merge(name, obs):
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.update()
    for o in obs:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = obs[0]; bpy.ops.object.transform_apply(); o.select_set(False); o.name = name; return o
def bat(name='bat'):
    """origin at the middle of the grip, blade towards -z, face towards -y"""
    vs, fs = [], []; pr = [(-.70, .050, .012, .016), (-.69, .054, .015, .02), (-.50, .054, .016, .034), (-.35, .054, .016, .030), (-.17, .053, .014, .018), (-.135, .030, .014, .014), (-.125, .016, .014, .014)]
    for z, w, f, b in pr: vs += [(-w, -f * .8, z), (0, -f, z), (w, -f * .8, z), (w, b * .45, z), (0, b, z), (-w, b * .45, z)]
    for j in range(len(pr) - 1): fs += [(j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i) for i in range(6)]
    fs += [tuple(range(5, -1, -1)), tuple(range(len(vs) - 6, len(vs)))]; b = mesh('blade', vs, fs, wood()); q = b.modifiers.new('b', 'BEVEL'); q.width = .004; q.segments = 2; q.limit_method = 'ANGLE'
    h = lathe('grip', [(0, -.15), (.0155, -.15), (.0165, .13), (.019, .145), (0, .15)], mat('grip', (.01, .12, .05), .7, bump=(250, .4)), 16); st = box('sticker', (0, -.0165, -.27), (.07, .003, .11), mat('stick', GRN, .4), 0); s2 = box('sticker2', (0, -.0172, -.27), (.07, .003, .02), mat('stick2', GLD, .4), 0)
    return merge(name, [b, h, st, s2])
def hold_bat(a, side='R', up=True, tilt=0):
    """bat in the fist: grip through the palm, blade towards the thumb (up) or the little finger"""
    h = a.head; b = bat(); p = (h[f'finger3-1.{side}'] * .62 + h[f'finger3-2.{side}'] * .38); th = (h[f'finger2-1.{side}'] - h[f'finger5-1.{side}']).normalized(); f = (h[f'finger3-1.{side}'] - h[f'wrist.{side}']).normalized(); n = f.cross(th).normalized() * (-1 if side == 'R' else 1)
    z = -th if up else th; x = n.cross(z).normalized(); y = z.cross(x); b.matrix_basis = M.Translation(p + n * .028) @ M((x, y, z)).transposed().to_4x4() @ M.Rotation(tilt, 4, 'X'); a.curl(1.15, side); return attach(b, a, f'wrist.{side}')
def stumps(x, y, z=GZ, bails=True, fly=None):
    e = link(bpy.data.objects.new('wicket', None)); W = wood()
    for i in (-1, 0, 1): o = lathe('stump', [(0, 0), (.018, 0), (.018, .68), (.014, .70), (0, .705)], W, 18); o.location.x = i * .095; o.parent = e
    if bails:
        for i in (-.5, .5): o = lathe('bail', [(0, -.05), (.007, -.05), (.009, 0), (.007, .05), (0, .05)], W, 12); o.rotation_euler.y = math.pi / 2; o.location = (i * .097, 0, .712); o.parent = e
    e.location = (x, y, z); return e
def cball(loc=(0, 0, 0)):
    a = 'cball'; r = .036; m = mat('cleather', (.38, .012, .015), .28, bump=(90, .1), coat=.5); bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=r); o = bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); L = [o]
    for q in (-.004, 0, .004): t = lathe('seam', [(r + .0004, q - .0011), (r + .0011, q), (r + .0004, q + .0011)], mat('seam', (.75, .7, .6), .8), 60); L.append(t)
    o = merge(a, L); o.location = loc; return o
def note_img():
    from PIL import Image, ImageDraw, ImageFont
    f = '/root/work/note.png'
    if not os.path.exists(f):
        im = Image.new('RGB', (640, 300), (120, 165, 120)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
        for i in range(0, 640, 7): d.line([(i, 0), (640 - i, 300)], fill=(100, 148, 105), width=1)
        d.rectangle((14, 14, 625, 285), outline=(35, 80, 45), width=6); d.ellipse((230, 40, 410, 260), fill=(190, 212, 180), outline=(35, 80, 45), width=5); d.text((320, 150), '£', (30, 75, 40), F(130), anchor='mm'); d.text((110, 90), '50', (30, 75, 40), F(80), anchor='mm'); d.text((530, 215), '50', (30, 75, 40), F(80), anchor='mm'); im.save(f)
    return f
def wad_mesh():
    """a banded bundle of notes, 16 x 7.5 x 2 cm"""
    if 'wad' in bpy.data.meshes: return bpy.data.meshes['wad']
    top = bpy.data.materials.new('note'); top.use_nodes = True; nt = top.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(note_img()); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    ed = bpy.data.materials.new('edge'); ed.use_nodes = True; nt = ed.node_tree; w = nt.nodes.new('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 90; w.inputs['Distortion'].default_value = 1.5; c = nt.nodes.new('ShaderNodeTexCoord'); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.18, .27, .17, 1); r.color_ramp.elements[1].color = (.62, .68, .55, 1)
    nt.links.new(c.outputs['Object'], w.inputs[0]); nt.links.new(w.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    x, y, z = .08, .0375, .011; vs = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    k = .018; e = .0008; n = len(vs); vs += [(s * k, q * (y + e), h * (z + e)) for s, q, h in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; F += [tuple(i + n for i in q) for q in (F[0], F[1], F[2], F[4])]
    o = mesh('wad', vs, F, top); me = o.data; me.name = 'wad'; me.materials.append(ed); me.materials.append(mat('band', (.8, .78, .7), .7)); uv = me.uv_layers.new()
    for p in me.polygons:
        p.material_index = 0 if p.index < 2 else 1 if p.index < 6 else 2
        for l in p.loop_indices: v = me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv = (v.x / .16 + .5, v.y / .075 + .5)
    bpy.data.objects.remove(o); return me
def wad(loc=(0, 0, 0), rz=0., s=1.): o = link(bpy.data.objects.new('wad', wad_mesh())); o.location = loc; o.rotation_euler.z = rz; o.scale = (s,) * 3; return o
def pile(loc, layers, s=1., seed=1, base=(4, 3)):
    """pyramid of bundles; returns [(object, layer)]"""
    r = random.Random(seed); out = []
    for l in range(layers):
        nx, ny = base[0] - l, base[1] - l * .6
        for i in range(max(1, nx)):
            for j in range(max(1, round(ny))): out.append((wad((loc[0] + (i - (max(1, nx) - 1) / 2) * .172 * s, loc[1] + (j - (max(1, round(ny)) - 1) / 2) * .084 * s, loc[2] + (.011 + l * .0225) * s), r.uniform(-.13, .13), s), l))
    return out
def briefcase(loc, rz=0, open_=1.9, s=1.):
    e = link(bpy.data.objects.new('case', None)); L = mat('caseleather', (.05, .022, .012), .4, bump=(120, .25), coat=.3); I = mat('lining', (.25, .02, .03), .8); W, D, H = .46, .34, .07; P = []
    P += [box('b', (0, 0, .005), (W, D, .01), L, .002), box('f', (0, -D / 2, H / 2), (W, .012, H), L, .003), box('k', (0, D / 2, H / 2), (W, .012, H), L, .003), box('l', (-W / 2, 0, H / 2), (.012, D, H), L, .003), box('r', (W / 2, 0, H / 2), (.012, D, H), L, .003)]
    for i in (-.13, .13): P.append(box('lock', (i, -D / 2 - .008, H - .018), (.04, .006, .022), gold(), .002))
    lid = link(bpy.data.objects.new('lid', None)); lid.location = (0, D / 2, H); lid.parent = e
    for o in [box('lt', (0, -D / 2, .045), (W, D, .01), L, .003), box('li', (0, -D / 2, .037), (W - .02, D - .02, .006), I, 0), box('lf', (0, -D, .022), (W, .012, .045), L, .003), box('ls', (-W / 2, -D / 2, .022), (.012, D, .045), L, .003), box('lr', (W / 2, -D / 2, .022), (.012, D, .045), L, .003)]: o.parent = lid
    lid.rotation_euler.x = -open_
    for l in range(2):
        for i in (-1.28, 0, 1.28):
            for j in (-1, 0, 1): o = wad((i * .13 if 0 else i * .117, j * .09, .022 + l * .0225), 0, .92 if 0 else .9); o.parent = e
    for o in P: o.parent = e
    e.location = loc; e.rotation_euler.z = rz; e.scale = (s,) * 3; return e, lid
def phone(name='phone', s=1.0, lit=1.2):
    """turn-of-the-century mobile; origin at its middle, screen towards -y, 13 cm tall"""
    K = mat('pbody', (.018, .022, .035), .35, coat=.4); L = [box('p', (0, 0, 0), (.048, .022, .125), K, .008), box('s', (0, -.0112, .028), (.034, .002, .032), mat('pscreen', (.25, .75, .18), .3, emit=lit), .001), lathe('ant', [(0, .06), (.0055, .06), (.005, .092), (0, .094)], K, 12)]; L[2].location = (.016, .002, 0)
    B = mat('pkey', (.55, .58, .6), .5)
    for r_ in range(4):
        for c in (-1, 0, 1): L.append(box('k', (c * .0125, -.0115, -.008 - r_ * .0115), (.0095, .003, .007), B, .001))
    o = merge(name, L); o.scale = (s,) * 3; return o
def headphones(a):
    c, rx, ry, h = headbox(a); K = mat('hp', (.015, .015, .018), .4, coat=.3); G = mat('hpm', (.5, .5, .52), .25, 1.); z = c.z - .01; R = rx + .016; vs, fs = [], []; n = 26
    for i in range(n + 1):
        t = math.pi * i / n; k = (h + .03) / 1.0
        for y in (-.013, .013):
            for d in (0, .006): vs.append(((R + d) * math.cos(t), c.y + .012 + y, z + .02 + (k - .012 + d) * abs(math.sin(t)) ** .8))
    for i in range(n): b = i * 4; fs += [(b, b + 4, b + 6, b + 2), (b + 1, b + 3, b + 7, b + 5), (b, b + 1, b + 5, b + 4), (b + 2, b + 6, b + 7, b + 3)]
    attach(mesh('band', vs, fs, G, True), a, 'head')
    for sg in (-1, 1): o = lathe('cup', [(0, 0), (.036, 0), (.041, .008), (.041, .022), (.03, .032), (0, .034)], K, 28); o.matrix_basis = M.Translation((sg * (R - .008), c.y + .012, z - .002)) @ M.Rotation(sg * math.pi / 2, 4, 'Y'); attach(o, a, 'head')
def recorder(loc, N, s=1.):
    """open-reel tape machine; the reels turn"""
    e = link(bpy.data.objects.new('tape', None)); K = mat('tbody', (.12, .125, .13), .35, .6); D = mat('tdark', (.012, .012, .014), .5); Rm = mat('reel', (.55, .55, .57), .25, 1.); T = mat('tapeb', (.06, .025, .015), .35); P = [box('t', (0, 0, .20), (.50, .16, .40), K, .012), box('panel', (0, -.082, .07), (.46, .006, .10), D, .003)]
    for i, sg in enumerate((-1, 1)):
        q = link(bpy.data.objects.new('spool', None)); q.location = (sg * .118, -.09, .265); q.rotation_euler = (math.pi / 2, 0, 0); q.parent = e; r = .075 if i == 0 else .055
        for o in [lathe('tp', [(0, 0), (r, 0), (r, .012), (0, .012)], T, 48), lathe('hub', [(0, .012), (.024, .012), (.024, .02), (0, .02)], Rm, 24)] + [box('sp', (.055 * math.cos(k * 2.094), .055 * math.sin(k * 2.094), .015), (.10, .022, .004), Rm, .002) for k in range(3)]:
            if o.name.startswith('sp'): o.rotation_euler.z = [0, 2.094, 4.189][int(o.name[-1]) % 3 if '.' in o.name else 0]
            o.parent = q
        rim = lathe('rim', [(.098, .010), (.106, .010), (.106, .016), (.098, .016), (.098, .010)], Rm, 48); rim.parent = q
        for f, v in ((1, 0), (N, -N * .16)): q.rotation_euler = (math.pi / 2, v, 0); q.rotation_mode = 'XZY'; q.keyframe_insert('rotation_euler', frame=f)
        linear(q)
    for i in range(4): o = lathe('kn', [(0, 0), (.014, 0), (.012, .016), (0, .016)], Rm, 20); o.rotation_euler.x = math.pi / 2; o.location = (-.19 + i * .045, -.085, .07); P.append(o)
    P.append(box('vu', (.09, -.086, .072), (.11, .004, .055), mat('vu', (.9, .75, .4), .4, emit=1.0), .002)); nd = box('ndl', (0, 0, .021), (.003, .003, .042), mat('ndl', (.5, .01, .01), .4), 0); nd.location = (.09, -.089, .05); nd.data.transform(M.Translation((0, 0, .021))); P.append(nd); r = random.Random(2)
    for f in range(1, N + 1, 3): nd.rotation_euler.y = r.uniform(-.75, .75); nd.keyframe_insert('rotation_euler', frame=f)
    led = box('rec', (.20, -.087, .072), (.016, .006, .016), mat('rec', (1, .02, .01), .3, emit=6), .003); P.append(led)
    for o in P: o.parent = e
    e.location = loc; e.scale = (s,) * 3; return e
def desk(loc, w=1.7, d=.75, h=.78, col=(.16, .07, .03), front=True):
    m = mat('desk', col, .4, bump=(9, .12), coat=.3); x, y, z = loc; box('dtop', (x, y, z + h - .02), (w, d, .045), m, .008)
    if front: box('dfr', (x, y - d / 2 + .05, z + h / 2 - .03), (w - .08, .03, h - .06), m, .006)
    for s in (-1, 1): box('dsd', (x + s * (w / 2 - .06), y, z + h / 2 - .03), (.03, d - .08, h - .06), m, .006)
    return z + h
def mic(loc, lean=(0, 0), col=(.02, .02, .02), h=.24):
    K = mat('mstem', (.05, .05, .055), .35, .8); e = link(bpy.data.objects.new('mic', None)); L = [lathe('mb', [(0, 0), (.045, 0), (.042, .012), (0, .014)], K, 24), lathe('ms', [(0, .01), (.005, .01), (.005, h - .06), (0, h - .06)], K, 10), lathe('mh', [(0, h - .075), (.012, h - .075), (.015, h - .02), (0, h - .02)], K, 16), lathe('foam', [(0, h - .03), (.017, h - .028), (.025, h - .005), (.025, h + .015), (.016, h + .034), (0, h + .04)], mat('foam', col, .95, bump=(300, .8)), 24)]
    for o in L: o.parent = e
    e.location = loc; e.rotation_euler = (lean[0], lean[1], 0); return e
def rain(N, n=2600, area=(9, 9), c=(0, 3.5), top=8, speed=.42, seed=1):
    m = bpy.data.materials.new('rain'); m.use_nodes = True; nt = m.node_tree; o_ = nt.nodes['Material Output']; t = nt.nodes.new('ShaderNodeBsdfTransparent'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.75, .83, .92, 1); e.inputs[1].default_value = .9; x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .38
    nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o_.inputs[0]); r = random.Random(seed); vs, fs = [], []; H = top + N * speed
    for i in range(int(n * H / top)):
        a, b, z = c[0] + r.uniform(-1, 1) * area[0], c[1] + r.uniform(-1, 1) * area[1], r.uniform(0, H); j = len(vs); l = r.uniform(.18, .34); w = .0022; vs += [(a - w, b, z), (a + w, b, z), (a + w + .03, b, z + l), (a - w + .03, b, z + l)]; fs.append((j, j + 1, j + 2, j + 3))
    o = mesh('rain', vs, fs, m); o.visible_shadow = False
    for f, z in ((1, 0), (N, -(N - 1) * speed)): o.location.z = z; o.keyframe_insert('location', frame=f)
    linear(o)
def gloomy(sat=.25, val=.5):
    """overcast version of the same sky"""
    nt = bpy.context.scene.world.node_tree
    for n in nt.nodes:
        if n.type == 'HUE_SAT': n.inputs['Saturation'].default_value = sat; n.inputs['Value'].default_value = val
def oval(N=60, near=(0, -2, 4), warm=0, sky=0., grass=9000, stand=True, gloom=False, wk=(), rows=7, cols=26, sun=None):
    """cricket ground diorama: outfield, clay strip along y, creases"""
    kw = dict(warm=warm, sun_rot=(.85, .12, -.65) if not warm else (1.12, .1, -.8)); kw.update(dict(sun=sun) if sun is not None else {}); world(sky, **kw); grid_floor()
    if gloom: gloomy()
    isl = island('field', 7.6, 8.1, GZ, grass_mat(), soil(), rough=.03, sq=3.2, seed=2); isl.location.y = 3.0; z = GZ + .006
    st = texmat('strip', 'Ground054', .35, tint=(1.05, .92, .68), bump=.35, val=1.9, sat=.65); box('strip', (0, 2.6, z), (2.3, 11.6, .012), st, 0)
    for y, sg in ((-2.2, 1), (7.4, -1)): line((-.95, y), (.95, y), z + .010, .045); line((-1.1, y + sg * .85), (1.1, y + sg * .85), z + .010, .045); [line((x, y - .7), (x, y + .85), z + .010, .045) for x in (-.95, .95)]
    if grass: tufts(7, 11, GZ, grass, near=near, ymin=-4.6, skip=lambda x, y: abs(x) < 1.2 and -3.3 < y < 8.5)
    for x, y in wk: stumps(x, y, GZ + .012)
    if stand == 'empty':
        con = mat('concrete', (.38, .37, .35), .9, bump=(8, .3)); seat = mat('seat', (.02, .13, .07), .5)
        for j in range(rows): box('step', (0, 13.6 + j * .8, -.2 + j * .42 - .29), (cols * .62 + 1, .8, 1.42), con, .01); [box('seat', ((i - cols / 2 + .5) * .62, 13.75 + j * .8, .52 + j * .42), (.46, .06, .5), seat, .02) for i in range(cols)]
    elif stand: cheer(crowd(cols, rows, 0, 13.6, -.2), 1, N)
YM = lambda: bpy.data.materials.get('tx') or mat('tx', (.95, .55, .01), .35)
RM = lambda: bpy.data.materials.get('txr') or mat('txr', (.75, .012, .012), .35)
WM = lambda: bpy.data.materials.get('txw') or mat('txw', (.88, .88, .86), .35)

def level(a, clip, post=None, nod=None):
    """that performer stands with a crooked neck: keep the head on the torso heading. nod(frame) -> radians, + looks down"""
    if clip != '113_21' and not nod: return post
    def f(fr, p, fl):
        d = p[0]['spine01'] @ V((0, -1, 0)); q = Q((0, 0, 1), math.atan2(d.x, -d.y)); n = (nod(fr) if nod else 0) + .02 * math.sin(fr * .11); sway = Q((0, 0, 1), .05 * math.sin(fr * .07))
        for b, w in (('neck01', .3), ('neck02', .55), ('neck03', .8), ('head', 1)): p[0][b] = q @ sway @ Q((1, 0, 0), n * w + .06 * (1 - w))
        return post(fr, p, fl) if post else p
    return f
_act = act
def act(a, N, clip, t0, post=None, nod=None, **k): return _act(a, N, clip, t0, post=level(a, clip, post, nod), **k)

def skin_tone(a, col):
    seen = set()
    def go(nt):
        if nt in seen: return
        seen.add(nt)
        for n in list(nt.nodes):
            if n.type == 'GROUP' and n.node_tree: go(n.node_tree)
            if n.type == 'BSDF_PRINCIPLED':
                s = n.inputs['Base Color']; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; x.inputs['B'].default_value = (*col, 1)
                if s.links: nt.links.new(s.links[0].from_socket, x.inputs['A'])
                else: x.inputs['A'].default_value = s.default_value
                nt.links.new(x.outputs['Result'], s)
    for m in a.body.data.materials: go(m.node_tree)
