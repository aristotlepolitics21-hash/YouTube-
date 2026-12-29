"""Cast, sets and props for the Messi story, on top of the Ronaldo story toolkit. Generic CG people, not likenesses; no club or tournament logos."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../ronaldo-story-cg/src'))
from story import *
import story as ST_, cricket as CK
HAIR = dict(skin='mcm', hair='short04', hk=(.13, .09, .06), tone=(.93, .82, .74)); NAVY = lin(26, 36, 78); CLAR = lin(150, 16, 44)
#            shirt, trim, shorts, side, socks, sock band, text colour
KITS.update(club=(lin(20, 52, 150), CLAR, lin(20, 40, 110), CLAR, lin(20, 40, 110), CLAR, (255, 214, 60)), grey=((.55, .56, .58), GRY, GRY, IVO, (.5, .5, .52), GRY, (30, 34, 60)), bra=(lin(252, 208, 0), lin(0, 140, 66), lin(24, 70, 180), IVO, IVO, lin(0, 140, 66), (0, 110, 52)))
def note_png():
    from PIL import Image, ImageDraw, ImageFont
    f = '/root/work/note_usd.png'
    if not os.path.exists(f):
        im = Image.new('RGB', (640, 300), (120, 165, 120)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
        for i in range(0, 640, 7): d.line([(i, 0), (640 - i, 300)], fill=(100, 148, 105), width=1)
        d.rectangle((14, 14, 625, 285), outline=(35, 80, 45), width=6); d.ellipse((230, 40, 410, 260), fill=(190, 212, 180), outline=(35, 80, 45), width=5); d.text((320, 150), '$', (30, 75, 40), F(150), anchor='mm')
        for p in ((95, 75), (545, 225)): d.text(p, '100', (30, 75, 40), F(62), anchor='mm')
        t = f'{f}.{os.getpid()}.png'; im.save(t); os.replace(t, f)
    return f
CK.note_img = note_png
def leo(kit='club', num=10, stage='man', face_=True, tag='leo', **k): return foot(tag, kit, num, 'MESSI', stage, face_=face_, **{**HAIR, **(dict(height=.475, muscle=.60, weight=.44) if stage == 'man' else dict(height=.46, muscle=.54, weight=.38)), **k})
def child(tag='leo', c=None, trim=IVO, sh=NAVY, stage='boy', skin='mcm', race=IB, hair='short04', hk=(.13, .09, .06), tone=(.93, .82, .74), face_=True, **mac):
    """a street kid in a plain shirt"""
    arm, body, parts, add = human(tag, {**BASE, 'race': dict(race), **STAGE[stage], **mac}, SK[skin], hair=hair, brow='eyebrow001'); g = [shirt(arm, add, c or SKY, trim), trousers(arm, add, sh)]; boots(arm, add, (.5, .5, .48), sock=IVO); unhide(body); bake_keys(body); tuck_low(arm, body, g); fin(parts, hk)
    if face_: expr(body, race)
    a = Actor(arm); a.curl(.3); a.body = body; a.parts = parts; a.headup = .16; tone and skin_tone(a, tone); return a
BIG = [dict(c=CLAR, sh=(.05,) * 3, skin='ycm', hair='short01', hk=(.08,) * 3, tone=(.80, .66, .56)), dict(c=lin(230, 150, 30), sh=(.12, .09, .06), skin='maf', race=MX, hair='short02', hk=(.1,) * 3, tone=None), dict(c=FGRN, sh=NAVY, skin='ycm', hair='short04', hk=(.2, .14, .1), tone=(.86, .72, .62))]
def bigkid(i, stage='teen', **k): return child(f'big{i}', stage=stage, **{**BIG[i % 3], **k})
def arg(i, x, y, c='22_16', t0=.1, N=60, smile=1): 
    q = player(f'm{i}', 'arg', (4, 9, 5, 7, 11)[i], *((('ycm', CA, 'short04', (.3, .25, .2)), ('mcm', MX, 'short01', (.2,) * 3), ('ycm', MX, 'short02', (.15,) * 3), ('mcm', CA, 'short04', (.35, .25, .2)), ('ycm', CA, 'short01', (.2, .15, .1)))[i])); place(q, x, y, yaw=-x * .12); act(q, N, c, t0, ref=0, speed=.8); face(q, 1, smile=smile, open=.5 * smile); return q
def street(N, near=(0, 0, 4), sun=(.80, .10, -.75)):
    """a dirt road between low plastered houses, Rosario"""
    world(1.2, sun_rot=sun); grid_floor(); g = texmat('dirt', 'Ground054', .45, tint=(1.25, .95, .70), bump=1.1, val=1.4); island('yard', 11, 17, GZ, grass_mat(), soil(), rough=.05, seed=4); box('road', (0, -.5, GZ + .004), (4.4, 31, .012), g, 0); K = mat('kerb', (.46, .44, .40), .9, bump=(20, .3)); [box('kerb', (s * 2.32, -.5, GZ + .04), (.22, 31, .10), K, .02) for s in (-1, 1)]
    C = ((1.25, 1.22, 1.15), (1.25, .86, .52), (.62, .92, 1.15), (1.25, .70, .58))
    for i, y in enumerate((-4.0, .3, 4.6, 8.9)):
        for s in (-1, 1): j = (i * 2 + (s > 0) * 3) % 4; house((s * 4.75, y, GZ), R(90 * -s), wall=C[j], s=1.05, seed=j)
    house((-1.9, 13.4, GZ), 0, wall=C[0], s=1.2, seed=0); house((2.4, 13.6, GZ), .05, wall=C[1], s=1.2, seed=1); tree((3.05, 6.8, GZ), 3.4, 2, 1.2); tree((-3.05, 2.5, GZ), 3.1, 5, 1.1); tree((-3.0, 11.2, GZ), 3.8, 8, 1.4)
def clinic():
    world(0, strength=.22, sun=0); gloomy(.3, .8); box('floor', (0, 0, GZ - .05), (9, 9, .1), mat('tile', (.55, .68, .70), .25, coat=.3), 0); box('back', (0, 1.6, GZ + 1.7), (9, .1, 3.5), mat('wallh', (.20, .42, .47), .7), 0); box('band', (0, 1.54, GZ + 1.05), (9, .03, .07), mat('bnd', (.8, .84, .84), .5), 0)
    S_ = mat('stl', (.6, .62, .64), .25, 1.); box('col', (0, .5, GZ + .25), (1.3, .45, .48), S_, .02); box('mt', (0, .5, GZ + .53), (1.9, .62, .12), mat('mt', (.10, .34, .38), .6), .04)
    light('key', (1.8, -2.6, 2.9), (0, 0, 1.1), 62, 1.4, (1, .97, .92)); light('fill', (-2.2, -2.4, 2.0), (0, 0, 1.1), 22, 1.6, (.8, .92, 1)); light('rim', (-1.2, 1.3, 2.8), (0, 0, 1.2), 24, .8, (.8, .95, 1))
def gauge(N, x, y, z0, h, f0, f1, lo=.16):
    """a glass tube whose red level sinks"""
    G = mat('glass', (.80, .92, .95), .05, coat=1); p = G.node_tree.nodes['Principled BSDF']; p.inputs['Alpha'].default_value = .16; K = mat('cap', (.75, .76, .78), .25, 1.); r = .11
    o = lathe('tube', [(r, 0), (r, h)], G, 40); o.location = (x, y, z0); [setattr(lathe('cp', [(0, 0), (r + .03, 0), (r + .03, .05), (0, .05)], K, 40), 'location', (x, y, z0 + q)) for q in (-.05, h)]
    q = lathe('lvl', [(0, 0), (r * .86, 0), (r * .86, h), (0, h)], mat('lvl', lin(230, 24, 30), .3, emit=.7), 40); q.location = (x, y, z0); T_ = mat('tick', (.95, .95, .93), .5, emit=.2)
    for i in range(9): box('tk', (x + r + .06, y - .02, z0 + h * (i + .5) / 9), (.07 if i % 2 else .12, .012, .014), T_, 0)
    for f, k in ((1, .94), (f0, .94), (f1, lo), (f1 + 6, lo + .03), (f1 + 12, lo)): key(q, f, scale=(1, 1, k))
def syringe(s=1.):
    """local -Z is the needle; the plunger is returned to be animated along Z"""
    e = link(bpy.data.objects.new('syr', None)); G = mat('sglass', (.75, .88, .95), .06, coat=1); G.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .30; K = mat('splas', (.88, .90, .92), .35); L_ = mat('sliq', (.25, .70, .95), .15, emit=.25); S_ = mat('sst', (.75, .76, .78), .2, 1.)
    P = [lathe('b', [(.013, 0), (.013, .10)], G, 24), lathe('n', [(0, -.055), (.0012, -.05), (.0012, -.012)], S_, 8), lathe('h', [(0, -.016), (.004, -.016), (.006, 0), (.013, .002)], K, 20), lathe('f', [(.013, .098), (.026, .098), (.026, .103), (.013, .103)], K, 24)]; pl = lathe('pl', [(0, 0), (.0115, 0), (.0115, .008), (.004, .010), (.004, .11), (.019, .11), (.019, .115), (0, .115)], K, 24); lq = lathe('lq', [(0, 0), (.0115, 0), (.0115, 1), (0, 1)], L_, 24)
    for o in P + [pl, lq]: o.parent = e
    e.scale = (s,) * 3; return e, pl, lq
def plane(s=1.):
    """a plain white airliner flying towards +X"""
    e = link(bpy.data.objects.new('plane', None)); W_ = mat('pw', (.86, .87, .88), .3, coat=.5); B_ = mat('pb', lin(40, 110, 200), .35, coat=.4); D_ = mat('pd', (.02, .03, .05), .15, coat=.6); P = []
    b = lathe('body', [(0, -2.2), (.05, -2.15), (.16, -1.6), (.27, -.9), (.30, -.4), (.30, 1.35), (.27, 1.7), (.18, 1.98), (.08, 2.12), (0, 2.16)], W_, 40); b.rotation_euler.y = math.pi / 2; P.append(b)
    def slab(n, pts, th, m, ax='z'):
        v = [(x, y, z + q) if ax == 'z' else (x, y + q, z) for q in (-th / 2, th / 2) for x, y, z in pts]; k = len(pts); o = mesh(n, v, [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m); q = o.modifiers.new('b', 'BEVEL'); q.width = .012; q.segments = 2; P.append(o)
    for s_ in (-1, 1):
        slab('wing', [(.55, s_ * .2, -.12), (-.35, s_ * .2, -.12), (-1.0, s_ * 2.3, .06), (-.72, s_ * 2.3, .06)], .05, W_); slab('tail', [(-1.5, s_ * .08, .08), (-1.95, s_ * .08, .08), (-2.25, s_ * .85, .14), (-2.02, s_ * .85, .14)], .035, W_)
        q = lathe('eng', [(0, -.32), (.07, -.30), (.12, .1), (.12, .26), (.10, .28), (.09, .2), (0, .16)], B_, 28); q.rotation_euler.y = math.pi / 2; q.location = (.12, s_ * .85, -.24); P.append(q)
        for i in range(17): P.append(box('w', (1.35 - i * .145, s_ * .292, .075), (.055, .02, .075), D_, .008))
        P.append(box('cw', (1.86, s_ * .135, .13), (.13, .10, .055), D_, .01))
    slab('fin', [(-1.35, 0, .22), (-1.95, 0, .20), (-2.35, 0, 1.0), (-2.05, 0, 1.0)], .045, B_, 'y')
    for o in P: o.parent = e
    e.scale = (s,) * 3; return e
def stroke(pts, m, r=.0014, z=0.):
    cu = bpy.data.curves.new('ink', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 1; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); [setattr(p, 'co', (x, y, z, 1)) for p, (x, y) in zip(sp.points, pts)]; cu.materials.append(m); cu.bevel_factor_mapping_end = 'SPLINE'; o = link(bpy.data.objects.new('ink', cu)); return o
def spot(a, sd='R', at=None, el=None, hand=None):
    """keep one hand on a fixed world point (used for pen and syringe)"""
    s = 1 if sd == 'L' else -1
    def f(fr, p, fl): return a.reach(*p, sd, (at(fr) if callable(at) else V(at)) - a.arm.location - V((0, 0, fl)), elbow=V(el or (s, .4, -.4)), hand=hand or (V((0, -1, -.3)).normalized(), V((0, 0, -1))))
    return f
def chain(*fs):
    def f(fr, p, fl):
        for g in fs: p = g(fr, p, fl) or p
        return p
    return f
import duel as DU_
_drop = DU_.drop
def drop(o, f, to, h=2.5, d=9, squash=False):
    """as before, but nothing hangs in view while it waits to fall"""
    r = _drop(o, f, to, h, d, squash)
    for q in [o, *o.children]:
        for fr, v in ((0, True), (max(1, f - d), False)): q.hide_render = v; q.keyframe_insert('hide_render', frame=fr)
    return r
DU_.drop = drop
