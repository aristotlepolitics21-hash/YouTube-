"""Two generic footballers (red 7, sky-blue striped 10), a floodlit ground and the props for the head-to-head."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../akram-cg/src'))
from kit92 import *
import kit92 as K9, sets as ST
RED7, GRN7, SKY = lin(196, 18, 34), lin(0, 104, 62), lin(108, 184, 236); BLK = (.012, .012, .016)
def flag_png(k, w=900):
    from PIL import Image, ImageDraw
    f = f'/root/work/flag_{k}.png'; h = w * 2 // 3; im = Image.new('RGB', (w, h), (255,) * 3); d = ImageDraw.Draw(im)
    if k == 'por':
        x = w * 2 // 5; d.rectangle((0, 0, x, h), fill=(0, 102, 51)); d.rectangle((x, 0, w, h), fill=(218, 20, 30)); r = h * .24; c = h / 2
        d.ellipse((x - r, c - r, x + r, c + r), outline=(255, 214, 0), width=16); d.ellipse((x - r * .45, c - r, x + r * .45, c + r), outline=(255, 214, 0), width=9); d.line((x - r, c, x + r, c), fill=(255, 214, 0), width=9)
        q = r * .58; d.polygon([(x - q, c - q), (x + q, c - q), (x + q, c + q * .3), (x, c + q * 1.25), (x - q, c + q * .3)], fill=(218, 20, 30)); q *= .66; d.polygon([(x - q, c - q), (x + q, c - q), (x + q, c + q * .3), (x, c + q * 1.2), (x - q, c + q * .3)], fill=(255,) * 3)
        for i, j in ((0, -.55), (0, 0), (0, .55), (-.55, 0), (.55, 0)): d.rectangle((x + i * q - 7, c + j * q - 7, x + i * q + 7, c + j * q + 7), fill=(0, 51, 153))
    else:
        d.rectangle((0, 0, w, h / 3), fill=(116, 172, 223)); d.rectangle((0, h * 2 / 3, w, h), fill=(116, 172, 223)); cx, cy, r = w / 2, h / 2, h * .075
        for i in range(32): a = i * math.pi / 16; d.line((cx, cy, cx + math.cos(a) * r * 2, cy + math.sin(a) * r * 2), fill=(246, 180, 14), width=6)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(246, 180, 14), outline=(133, 52, 10), width=3)
    im.save(f); return f
K9.flag_png = flag_png
FO = '/root/.fonts/OpenSans-ExtraBold.ttf'
def decals(who, name, num, country, team, col):
    """front: flag, country, small number; back: name over a big number. 40 cm square, transparent"""
    from PIL import Image, ImageDraw, ImageFont
    out = []
    for side in 'fb':
        im = Image.new('RGBA', (1400, 1400), (*col, 0)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(FO, s)
        if side == 'b': d.text((700, 330), name, (*col, 255), F(210 if len(name) > 5 else 250), anchor='mm', stroke_width=5 if who == 'cr' else 12, stroke_fill=(*col, 255) if who == 'cr' else (255,) * 4); d.text((700, 860), str(num), (*col, 255), F(760), anchor='mm', stroke_width=0 if who == 'cr' else 22, stroke_fill=(255,) * 4)
        else:
            g = Image.open(flag_png(team)).resize((270, 180)); d.rectangle((915, 215, 1201, 411), fill=(255,) * 4); im.paste(g, (923, 223))
            d.text((700, 590), country, (*col, 255), F(150), anchor='mm', stroke_width=3 if who == 'cr' else 14, stroke_fill=(*col, 255) if who == 'cr' else (255,) * 4); d.text((700, 900), str(num), (*col, 255), F(420), anchor='mm', stroke_width=0 if who == 'cr' else 16, stroke_fill=(255,) * 4)
        f = f'/root/work/kit_{who}_{side}.png'; im.save(f); out.append(f)
    return out
def print_on(o, arm, files):
    """project the front and back artwork onto a painted shirt"""
    me = o.data; S = bone(arm, 'upperarm01.L'); yc = bone(arm, 'spine02').y - .01; H = S.z - bone(arm, 'root').z; zc = S.z - H * .46; w = H * .92; F = me.attributes.new('dec', 'FLOAT_VECTOR', 'POINT')
    for v in me.vertices: p = o.matrix_world @ v.co; F.data[v.index].vector = (p.x / w, (p.z - zc) / w, 1 if p.y < yc else 0)
    m = o.data.materials[0]; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = nt.nodes['Principled BSDF']; out = bs.inputs['Base Color'].links[0].from_socket
    def ma(op, a, b):
        n = N('ShaderNodeMath'); n.operation = op; L(a, n.inputs[0]); n.inputs[1].default_value = b if isinstance(b, (int, float)) else 0
        if not isinstance(b, (int, float)): L(b, n.inputs[1])
        return n.outputs[0]
    at = N('ShaderNodeAttribute'); at.attribute_name = 'dec'; sp = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], sp.inputs[0])
    for f, sg in zip(files, (1, -1)):
        c = N('ShaderNodeCombineXYZ'); L(ma('ADD', ma('MULTIPLY', sp.outputs[0], sg), .5), c.inputs[0]); L(ma('ADD', sp.outputs[1], .5), c.inputs[1]); t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.extension = 'CLIP'; L(c.outputs[0], t.inputs[0])
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(ma('MULTIPLY', t.outputs['Alpha'], ma('GREATER_THAN' if sg > 0 else 'LESS_THAN', sp.outputs[2], .5)), x.inputs['Factor']); L(out, x.inputs['A']); L(t.outputs['Color'], x.inputs['B']); out = x.outputs['Result']
    L(out, bs.inputs['Base Color'])
IB = dict(african=.0, asian=.12, caucasian=.88)
def star(who, face_=True, plain=False, tag=''):
    """cr: tall and muscular in red/green 7; lm: shorter, light build in sky-blue/white stripes 10. Generic CG people, not likenesses."""
    cr = who == 'cr'; mac = dict(height=.60, muscle=.78, weight=.42, age=.52) if cr else dict(height=.475, muscle=.60, weight=.44, age=.52)
    arm, body, parts, add = human(who + tag, {**BASE, 'race': dict(IB), **mac}, SK['ycm' if cr else 'mcm'], hair='short02' if cr else 'short04', brow='eyebrow001')
    sh = shirt(arm, add, RED7 if cr else SKY, GRN7 if cr else W)
    if not cr:
        a = sh.data.color_attributes['cloth']; densx = bone(arm, 'upperarm01.L').x / 2.5
        for v in sh.data.vertices:
            c = a.data[v.index].color; x = abs((sh.matrix_world @ v.co).x)
            if abs(c[0] - SKY[0]) < .02 and int(x / densx + .5) % 2: a.data[v.index].color = (*W, 1)
    if not plain: print_on(sh, arm, decals(who, *(('RONALDO', 7, 'PORTUGAL', 'por', (255, 236, 170)) if cr else ('MESSI', 10, 'ARGENTINA', 'arg', (18, 24, 60)))))
    tr = trousers(arm, add, GRN7 if cr else BLK, RED7 if cr else W); sk = RED7 if cr else W; boots(arm, add, (.8, .8, .78) if cr else (.75, .5, .06), sock=sk); unhide(body); bake_keys(body); socks(arm, body, sk, [(0, .025, GRN7 if cr else SKY)]); tuck_low(arm, body, [sh, tr]); fin(parts, (.05,) * 3 if cr else (.13, .09, .06))
    if face_: expr(body, IB)
    a = Actor(arm); a.curl(.35); a.body = body; a.parts = parts; a.headup = .16; skin_tone(a, (.84, .70, .60) if cr else (.93, .82, .74)); return a
def rival(name, kit='blue', skin=('mcm', CA, 'short01', (.3, .25, .2)), num=4):
    return player(name, kit, num, *skin, face=False)
def keeper_(name='gk'): return player(name, 'keeper', None, 'ycm', CA, 'short02', (.4, .3, .2), face=False)

def night(N=60, near=(0, 0, 4), goal_=True, ends=(1,), grass=8000, key=(.8, .1, -.6), rows=8, fill=1., cols=34):
    """floodlit pitch, goal at y = 9, stands at the ends"""
    world(0., strength=.75, sun=3.2, sun_rot=key); gloomy(.95, .075); sc = bpy.context.scene
    for n, e, an, col, rot in (('sun2', 2.2 * fill, .02, (.80, .88, 1), (key[0] - .2, 0, key[2] + 2.5)), ('fill', .7 * fill, 1.2, (1, 1, 1), (.5, 0, key[2] - 1.2))):
        s = link(bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN'))); s.data.energy = e; s.data.angle = an; s.data.color = col; s.rotation_euler = rot
    bpy.data.objects['sun'].data.color = (1, .97, .92); grid_floor(); g = bpy.data.materials['grid'].node_tree.nodes; g['Principled BSDF'].inputs['Specular IOR Level'].default_value = .2
    for n in g:
        if n.type == 'MIX': n.inputs['A'].default_value = (.001, .010, .034, 1); n.inputs['B'].default_value = (.012, .03, .07, 1)
    isl = island('pitch', 9.5, 14.6, GZ, grass_mat(), soil(), rough=.02, sq=3.4, seed=2, n=160); z = GZ + .006
    for a, b in (((-7, -11), (-7, 9)), ((7, -11), (7, 9)), ((-7, 9), (7, 9)), ((-7, -1), (7, -1)), ((-4.6, 9), (-4.6, 5)), ((4.6, 9), (4.6, 5)), ((-4.6, 5), (4.6, 5))): line(a, b, z)
    arc((0, -1), 2.6, 0, 6.283, z)
    if grass: tufts(9, 14, GZ, int(grass * 1.8), near=(near[0], near[1] - 1.2, near[2] + 1.6), ymin=-14)
    for e in ends: stand(e, rows=rows, cols=cols, N=N)
    towers(ends); ob = None
    if goal_: ob = goal(9, GZ); net_solid(ob) if goal_ is True else None
    return ob
def RT(): return bpy.data.materials.get('tred') or mat('tred', lin(205, 8, 22), .4, emit=.12)
def BT(): return bpy.data.materials.get('tsky') or mat('tsky', lin(28, 130, 235), .4, emit=.15)
def GT(): return bpy.data.materials.get('tgold') or mat('tgold', (.95, .36, .003), .35, emit=.05)
def WW(): return bpy.data.materials.get('twht') or mat('twht', (.9, .9, .88), .35, emit=.25)
def title(s, m, size, at, f=None, h=3, rot=0):
    t = text(s, at, size, m, .09 * size, rot=(math.pi / 2, 0, rot), font=FO); f and drop(t, f, at, h); return t
def gball(s=1.0, name='gball'):
    """a golden football on a small rock-like base"""
    e = link(bpy.data.objects.new(name, None)); o = ball(name + 'b', r=.11); G = gold(); o.data.materials.clear(); [o.data.materials.append(G) for _ in (0, 1)]; o.location.z = .165; b = lathe('base', [(0, 0), (.075, 0), (.08, .02), (.055, .045), (.045, .062), (0, .066)], bpy.data.materials.get('plinth') or mat('plinth', (.01, .04, .05), .15, coat=.6), 28)
    for q in (o, b): q.parent = e
    e.scale = (s,) * 3; return e
def clone(e):
    q = link(bpy.data.objects.new(e.name, None)); q.scale = e.scale
    for c in e.children: d = link(c.copy()); d.parent = q
    return q
def bigears(s=1.0, name='ears'):
    """a generic tall silver cup with two big handles"""
    e = trophy(name, s); S_ = bpy.data.materials.get('silver') or mat('silver', (.86, .88, .92), .14, 1.)
    for c in e.children:
        for i, m in enumerate(c.data.materials):
            if m.name.startswith('gold'): c.data.materials[i] = S_
    e.scale = (s * 1.12, s * 1.12, s * 1.25); return e
def flash(N, n=14, seed=1):
    """camera flashes in the stand"""
    r = random.Random(seed); m = mat('fl', (1, 1, 1), .4, emit=60)
    for i in range(n):
        o = lathe('fl', [(0, -.06), (.06, 0), (0, .06)], m, 8); o.location = (r.uniform(-9, 9), 16 + r.uniform(0, 5), 0); o.location.z = 1.6 + (o.location.y - 16) * .5; f = r.randrange(1, max(N, 2)); 
        for a, s in ((0, 0), (f, 0), (f + 1, 1), (f + 3, 0)): o.scale = (s,) * 3; o.keyframe_insert('scale', frame=a)
        linear(o)
