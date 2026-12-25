"""python cshots.py <shot> [--frames 1,20] [--w 720] [--spp 16] [--out dir]"""
from cricket import *
import shots as S
from ctable import SHOTS as T
def raised(a, side='R', to=(-.16, -.12, .50), k0=(1, 12), hand=((0, -1, .35), (1, 0, 0)), elbow=(-.6, -.3, -.6), low=None):
    def f(fr, p, fl):
        W, P = a.fk(*p); k = max(0, min(1, (fr - k0[0]) / max(1, k0[1] - k0[0]))); k = k * k * (3 - 2 * k)
        return a.reach(*p, side, P[f'upperarm01.{side}'] + V(to) + V((0, 0, .015 * math.sin(fr * .5))), elbow=V(elbow), hand=(V(hand[0]).normalized(), V(hand[1])), w=k)
    return f
def both(*fs):
    def f(fr, p, fl):
        for g in fs: p = g(fr, p, fl) or p
        return p
    return f
def carry(a, dy=-.34, dz=-.16, w=.13, ramp=None):
    """two hands under something held in front of the chest"""
    def f(fr, p, fl):
        W, P = a.fk(*p); c = (P['upperarm01.L'] + P['upperarm01.R']) / 2 + V((0, dy, dz))
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, c + V((s * w, .06, 0)), elbow=V((s * .7, .4, -1)), hand=(V((-s * .35, -1, .05)).normalized(), V((0, 0, 1))))
        return p
    return f
def onear(a, side='R'):
    s = -1 if side == 'R' else 1
    def f(fr, p, fl):
        W, P = a.fk(*p); q = W['head'] @ a.rest['head'].inverted(); t = P['head'] + q @ V((s * .115, -.045, -.035)); return a.reach(*p, side, t, elbow=V((s * .8, -.35, -1)), hand=((q @ V((-s * .1, .25, 1))).normalized(), q @ V((-s, -.1, 0))))
    return f
def phone_at_ear(a, P, side='R'):
    s = -1 if side == 'R' else 1; o = phone(); o.rotation_mode = 'QUATERNION'; r = Q((0, 0, 1), s * -math.pi / 2) @ Q((0, 1, 0), 0); tip = Q((1, 0, 0), -.42)
    for f, q in enumerate(P, 1): o.location = q['head'] + q['headq'] @ V((s * .098, -.028, .035)); o.rotation_quaternion = q['headq'] @ tip @ r; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    return o
def sour(a, f, w=1.):
    for k in ('smile',): a.body.data.shape_keys.key_blocks[k].slider_min = -1
    face(a, f, smile=-.4 * w, browdn=.35 * w)
def rainwad(n, cx, cy, z0, f0, f1, spread=.7, seed=4, s=1.4):
    r = random.Random(seed)
    for i in range(n):
        o = wad((0, 0, 0), r.uniform(0, 6), s); f = f0 + (f1 - f0) * i / n; x, y = cx + r.gauss(0, spread * .5), cy + r.gauss(0, spread * .4); h = z0 + .012 * s
        for g, z, a in ((f - 13, h + 3.2, r.uniform(1, 3)), (f, h, 0), (f + 3, h + .07, .12), (f + 6, h, 0)): o.location = (x, y, z); o.rotation_euler = (a, a * .6, o.rotation_euler.z); o.keyframe_insert('location', frame=g); o.keyframe_insert('rotation_euler', frame=g)
        linear(o)
def flash(N, frames, loc=(1.2, -3.5, 2.0), e=260):
    l = link(bpy.data.objects.new('fl', bpy.data.lights.new('fl', 'AREA'))); l.data.size = .5; l.location = loc; l.rotation_euler = (math.radians(65), 0, math.radians(20)); l.data.energy = 0; l.data.keyframe_insert('energy', frame=1)
    for f in frames:
        for g, v in ((f - 1, 0), (f, e), (f + 2, 0)): l.data.energy = v; l.data.keyframe_insert('energy', frame=g)
def hero(wear='odi', cp=True, **k): return person('hero', wear, SACAP if cp else None, **k)

def c01(N):   # the golden boy raises his bat to the crowd
    oval(N, near=(0, -1.5, 3.4)); a = hero(); hold_bat(a); place(a, 0, -1.4); P = act(a, N, '79_69', .3, speed=.45, post=raised(a, k0=(1, 16))); face(a, 1, smile=.5); face(a, 22, smile=1, open=.25, browup=.3); blink(a, 34); blink(a, 70)
    confetti(150, (0, -1.0), 1, N + 50); t = text('SOUTH AFRICA', (0, 0, 0), .62, YM(), .09); drop(t, 26, (0, 2.2, GZ + 3.35), 4)
    cam([(1, (.7, -5.0, .75), (0, -1.4, 1.35), 42), (50, (.1, -4.9, .95), (0, -1.3, 1.62), 38), (N, (-.35, -4.7, 1.0), (0, -1.3, 1.66), 38)])
def c02(N):   # leading the team out
    oval(N, near=(0, .5, 4), rows=7); a = hero(); hold_bat(a, up=False); place(a, 0, 3.0); P = act(a, N, '82_11', 2.3, travel=5.3, speed=.95); face(a, 1, smile=.6); blink(a, 20); blink(a, 58)
    for i, (w, x, y, t0) in enumerate((('p1', -.95, 4.0, 2.05), ('p2', .95, 4.1, 2.45), ('p3', -1.8, 5.1, 2.2), ('p4', 1.8, 5.2, 2.5))): p = person(w, 'odi', SACAP if i % 2 else None, face=False); place(p, x, y); act(p, N, '82_11', t0, travel=5.3, speed=.95)
    y0, y1 = P[0]['spine02'].y, P[-1]['spine02'].y; cam([(1, (-1.1, y0 - 4.2, .75), (.0, y0, 1.25), 40), (N, (.5, y1 - 3.3, 1.15), (0, y1, 1.35), 40)])
def c03(N):   # the weakness: money
    oval(N, near=(0, -1.8, 3), stand=True, warm=.25); z = GZ + .012; rainwad(46, 0, -1.9, z, 6, 40, .62); L = pile((0, -1.9, z), 6, 1.4, base=(6, 5))
    for o, l in L:
        x, y, q = o.location; f = 26 + l * 3
        for g, h in ((f - 8, 2.6), (f, 0), (f + 2, .03), (f + 4, 0)): o.location.z = q + h; o.keyframe_insert('location', frame=g)
        linear(o)
    b = text('£', (0, 0, 0), 1.35, YM(), .16); drop(b, 42, (0, -1.0, GZ + .62), 3, 7)
    cam([(1, (.5, -5.2, .95), (0, -1.8, .85), 45), (44, (.1, -4.5, .65), (0, -1.8, .62), 45), (N, (-.1, -4.1, .6), (0, -1.8, .62), 45)])
def c04(N):   # a bookmaker opens a briefcase
    oval(N, near=(0, -1.8, 3), warm=.75, sky=2.2, sun=2.4, stand='empty'); k = person('bookie', 'suit'); place(k, -.52, -1.6, yaw=.62); K = act(k, N, '113_21', 1., post=carry(k, dy=-.33, dz=-.24, w=.17)); face(k, 1, smile=.4); face(k, 30, smile=1, browup=.4); blink(k, 24); blink(k, 66)
    e, lid = briefcase((0, 0, 0), 0); m = [(q['wrist.L'] + q['wrist.R']) / 2 for q in K]; d = V((math.sin(.62), -math.cos(.62), 0)); follow(e, [p + d * .13 + V((0, 0, .025)) for p in m]); e.rotation_euler.z = .62
    for f, v in ((8, 0), (24, -1.95), (28, -1.85)): lid.rotation_euler.x = v; lid.keyframe_insert('rotation_euler', frame=f)
    e.scale = (.92,) * 3
    a = hero('test', True); place(a, .55, -1.55, yaw=-.75); act(a, N, '18_08', 5.0, speed=.55); face(a, 1, smile=0); face(a, 34, browup=.8, open=.15); face(a, 60, smile=.55, browup=.4); blink(a, 44)
    cam([(1, (.6, -5.5, 2.1), (0, -1.6, 1.32), 42), (N, (.3, -4.4, 2.15), (.02, -1.6, 1.34), 42)])
def c05(N):   # he puts the offer to the whole team
    oval(N, near=(0, -1.4, 4), sky=1.2, stand='empty'); a = hero('test', True); place(a, .66, -2.0, yaw=-(math.pi - .75)); P = act(a, N, '18_08', 2.0, speed=.8, post=raised(a, 'L', (.10, -.34, -.08), (1, 14), ((0, -1, .2), (0, 0, 1)), (.6, .2, -1))); face(a, 1, open=.15); follow_wad = [wad() for _ in range(3)]
    for i, o in enumerate(follow_wad): follow(o, [q['finger3-1.L'] + V((0, .02, .035 + i * .023)) for q in P]); o.rotation_euler.z = .4 + i * .12
    for i, (w, x, y, c, t0) in enumerate((('p1', -1.12, -1.35, '18_08', 9.), ('p2', -.62, -.62, '113_21', 2.), ('p3', .05, -.35, '19_08', 6.), ('p4', .72, -.45, '113_21', 7.))):
        p = person(w, 'test', SACAP if i in (1, 3) else None); place(p, x, y, yaw=math.atan2(.66 - x, 2.0 + y) * .8); act(p, N, c, t0, speed=.8, ref=t0); face(p, 1, browup=.2); face(p, 34 + 5 * i, browup=.2 if i == 1 else .9, open=.35 if i % 2 == 0 else .1); face(p, 62 + 4 * i, browup=0); sour(p, 70 + 4 * i); blink(p, 20 + 9 * i); blink(p, 80 + 4 * i)
    q = text('?', (0, 0, 0), 1.1, RM(), .13); drop(q, 60, (0, .6, GZ + 2.25), 3)
    cam([(1, (-.7, -6.9, 2.0), (-.12, -1.2, 1.35), 42), (N, (-.35, -6.0, 1.8), (-.12, -1.1, 1.5), 42)])
def c06(N):   # Centurion, January 2000, washed out
    oval(N, near=(0, -1.5, 5), gloom=True, sun=.6, stand='empty', wk=((0, -2.2), (0, 7.4))); rain(N, 3600, (8, 8), (0, 2.5), 9); cv = mat('tarp', (.02, .10, .42), .3, bump=(5, .5), coat=.5); box('cover', (0, 3.0, GZ + .06), (2.9, 6.8, .07), cv, .02)
    t = text('2000', (0, 0, 0), 1.7, YM(), .2); drop(t, 10, (0, 3.4, GZ + 3.0), 5); u = text('CENTURION', (0, 0, 0), .55, WM(), .07); drop(u, 30, (0, 3.2, GZ + 2.35), 5)
    cam([(1, (2.4, -10.5, 4.2), (0, 1.5, 1.9), 40), (N, (.9, -8.6, 2.7), (0, 1.5, 2.05), 40)])
def c07(N):   # two captains look at the sky
    oval(N, near=(0, -1.5, 3.4), gloom=True, sun=.6, stand='empty', wk=((0, -2.2),)); rain(N, 3000, (4, 4.5), (0, 2.3), 7); a = hero('test', True); place(a, .48, -1.2, yaw=-.12); act(a, N, '113_21', 1.6, speed=.4, nod=lambda f: -.42 + .30 * max(0, min(1, (f - 60) / 14))); sour(a, 1, .7); blink(a, 22); blink(a, 63)
    b = person('eng', 'engtest', ENGCAP); place(b, -.5, -1.05, yaw=.15); act(b, N, '113_21', .6, speed=.45, nod=lambda f: -.40 + .28 * max(0, min(1, (f - 68) / 14))); sour(b, 1, .8); blink(b, 40); blink(b, 81); cball((.18, -2.75, GZ + .05))
    cam([(1, (.35, -4.3, .45), (.05, -1.4, .55), 36), (40, (.25, -4.9, .7), (0, -1.3, 1.25), 40), (N, (.12, -4.7, .85), (.08, -1.2, 1.4), 39)])
def c08(N):   # the proposal
    oval(N, near=(0, -1.5, 3.4), sky=2.6, wk=((0, 7.4),)); a = hero('test', True); place(a, .46, -1.5, yaw=-1.0); act(a, N, '18_08', 3.2, speed=.9); face(a, 1, smile=.4)
    for f in range(4, N, 7): face(a, f, open=.35 if (f // 7) % 2 else .05)
    b = person('eng', 'engtest', ENGCAP); place(b, -.48, -1.45, yaw=.95); act(b, N, '113_21', 2., speed=.8); face(b, 1, browup=0); face(b, 34, browup=.9, open=.12); face(b, 60, browup=.5, smile=.5); blink(b, 18); blink(b, 48); blink(a, 30)
    cam([(1, (-.75, -4.7, 1.7), (.02, -1.5, 1.52), 48), (N, (.1, -4.2, 1.66), (.05, -1.5, 1.57), 48)])
def c09(N):   # one innings each, thrown away
    oval(N, near=(0, -1.5, 4), sky=1.2); K = mat('board', (.012, .022, .018), .6, bump=(60, .1)); fr = mat('bframe', (.75, .75, .72), .5); y = -.6; box('bd', (0, y, GZ + 1.75), (2.5, .08, 1.9), K, .01)
    for z in (.78, 2.72): box('f', (0, y - .02, GZ + z), (2.62, .12, .06), fr, .01)
    for x in (-1.28, 1.28): box('f', (x, y - .02, GZ + 1.36), (.07, .12, 2.76), fr, .01)
    box('f', (0, y - .045, GZ + 1.75), (2.4, .02, .02), fr, 0)
    for i, (n, s, f) in enumerate((('ENGLAND', '1st INNINGS', 14), ('SOUTH AFRICA', '2nd INNINGS', 32))):
        z = GZ + 2.45 - i * .97; text(n, (0, y - .05, z), .27, WM(), .008); text(s, (0, y - .05, z - .25), .19, YM(), .006); st = link(bpy.data.objects.new('st', None)); q = text('FORFEITED', (0, 0, 0), .33, RM(), .02); q.parent = st; st.rotation_euler.y = -.05
        for g, d, k in ((f - 6, -2.6, 2.2), (f, -.075, 1), (f + 2, -.12, 1.05), (f + 4, -.075, 1)): st.location = (0, y + d, z - .60); st.scale = (k,) * 3; st.keyframe_insert('location', frame=g); st.keyframe_insert('scale', frame=g)
        for g, h in ((1, True), (f - 7, True), (f - 6, False)): q.hide_render = h; q.keyframe_insert('hide_render', frame=g)
        linear(st)
    cam([(1, (.8, -6.6, 1.5), (0, y, GZ + 1.62), 40), (N, (-.3, -6.1, 1.75), (0, y, GZ + 1.62), 40)])
def c10(N):   # England win; the world applauds
    oval(N, near=(0, -1.8, 4), sky=.6, wk=((0, 7.4),)); 
    for i, (w, x, y, c, t0) in enumerate((('eng', -.55, -1.6, '79_69', 1.5), ('p1', .22, -1.0, '22_16', 1.95), ('p3', -1.1, -.5, '79_69', 6.6))): p = person(w, 'engtest', ENGCAP if i != 1 else None, name=f'e{i}'); place(p, x, y, yaw=-x * .1); act(p, N, c, t0, ref=0 if c == '22_16' else t0, speed=.45); face(p, 1, smile=1, open=.5)
    a = hero('test', True); place(a, .82, -1.75, yaw=-.35)
    def clap(fr, p, fl):
        W, P = a.fk(*p); c = (P['upperarm01.L'] + P['upperarm01.R']) / 2 + V((0, -.32, -.14)); g = .055 + .075 * abs(math.sin(fr * .42))
        for sd, s in (('L', 1), ('R', -1)): p = a.reach(*p, sd, c + V((s * g, .05, 0)), elbow=V((s * .8, .3, -1)), hand=(V((-s * .12, -1, .5)).normalized(), V((-s, 0, 0))))
        return p
    act(a, N, '113_21', 5., speed=.7, post=clap); face(a, 1, smile=.8); blink(a, 30); blink(a, 74); confetti(170, (0, -1.3), 1, N + 50); t = text('ENGLAND WIN', (0, 0, 0), .62, YM(), .09); drop(t, 12, (0, 1.4, GZ + 2.95), 4)
    cam([(1, (.5, -7.0, .9), (.05, -1.4, 1.5), 42), (N, (.15, -6.3, 1.05), (.08, -1.4, 1.5), 42)])
def c11(N):   # but the truth?
    oval(N, near=(0, 0, 2), grass=0, warm=.8, sky=2.2, sun=2.0, stand='empty'); a = hero('test', True); place(a, 0, 0, yaw=.0); P = act(a, N, '113_21', 7., speed=.6); face(a, 1, smile=.9); face(a, 14, smile=.9); face(a, 28, smile=.0, browdn=0); sour(a, 38, .8); blink(a, 22); blink(a, 46)
    h = P[0]['head']; h1 = P[-1]['head']; cam([(1, (h.x + .5, h.y - 1.75, h.z + .02), (h.x, h.y, h.z + .04), 56), (N, (h1.x + .16, h1.y - 1.25, h1.z + .05), (h1.x, h1.y, h1.z + .045), 56)], (4, None))
def c12(N):   # about 5,000 pounds and a leather jacket
    oval(N, near=(0, -1.6, 3), warm=.4, sky=1.8); w = mat('ped', (.8, .8, .78), .3, coat=.4); z = GZ + .72
    for x in (-.62, .62): box('ped', (x, -1.8, GZ + .36), (.86, .7, .72), w, .02)
    for o, l in pile((-.62, -1.85, z), 5, 1.15, base=(4, 5)):
        q = o.location.z; f = 5 + l * 3
        for g, h in ((f - 7, 2.2), (f, 0), (f + 2, .02), (f + 4, 0)): o.location.z = q + h; o.keyframe_insert('location', frame=g)
        linear(o)
    t = text('£5,000', (-.62, -1.8 - .355, GZ + .30), .21, YM(), .02); arm, body, parts, add = human('dummy', {**BASE, 'race': dict(CA)}, SK['ycm'], hair=None); j = add('clothes/male_casualsuit05/male_casualsuit05.mhclo', 'Clothes'); unhide(body); bake_keys(body); a = Actor(arm); a.sole = lambda p: 0; zc = bone(arm, 'root').z - .10
    bisect(j, (0, 0, zc), (0, 0, -1)); cloth_tint(j, (.30, .115, .035), 0, 2.6)
    for m in j.data.materials: m.node_tree.nodes; [setattr(n.inputs['Roughness'], 'default_value', .5) for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']; [n.inputs['Roughness'].links and m.node_tree.links.remove(n.inputs['Roughness'].links[0]) for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    for o in [body, *parts.values()]: o.hide_render = True
    a.key(1, a.play('113_21', 5., 5.)); base = z - zc + .22; F = 48; K = mat('stand', (.03, .03, .035), .3, .8); pl = [lathe('pole', [(.0, 0), (.13, 0), (.13, .015), (.014, .02), (.014, .95), (0, .95)], K, 24)]; pl[0].location = (.62, -1.8, z)
    key(arm, 1, location=(.62, -1.8, base + 2.4)); [key(arm, g, location=(.62, -1.8, base + h)) for g, h in ((F - 8, 2.4), (F, 0), (F + 3, .06), (F + 6, 0))]; linear(arm); text('JACKET', (.62, -1.8 - .355, GZ + .30), .17, YM(), .02)
    cam([(1, (-.9, -6.2, 1.5), (-.45, -1.8, 1.2), 44), (34, (-.6, -6.0, 1.45), (-.4, -1.8, 1.2), 44), (52, (.15, -7.7, 1.45), (0, -1.8, 1.35), 44), (N, (.08, -7.4, 1.45), (0, -1.8, 1.35), 44)])
def night(): 
    nt = bpy.context.scene.world.node_tree; [setattr(n.inputs['Value'], 'default_value', .45) for n in nt.nodes if n.type == 'HUE_SAT']
def c13(N):   # Delhi Police are listening
    world(1.4, sun=1.6, sun_rot=(.9, .1, -.7), warm=.3); gloomy(.6, .55); grid_floor(); island('plot', 3.6, 3.2, GZ, texmat('dirt', 'Ground037', .5, val=1.2), soil(), rough=.06, seed=6); wl = texmat('owall', 'PaintedPlaster017', .5, tint=(.95, .88, .62), bump=.7); box('wall', (0, 1.0, GZ + 1.5), (5.2, .14, 3.0), wl, .01); box('dado', (0, .92, GZ + .5), (5.2, .04, 1.0), mat('dado', (.09, .02, .015), .5), 0)
    top = desk((0, -1.1, GZ), 2.0, .8, .78); a = person('cop', 'khaki'); skin_tone(a, (.62, .46, .36)); headphones(a); place(a, .34, -.55, z=GZ - .30, yaw=-.2)
    def lst(fr, p, fl):
        W, P = a.fk(*p); q = W['head'] @ a.rest['head'].inverted(); return a.reach(*p, 'R', P['head'] + q @ V((-.15, -.03, -.03)), elbow=V((-.8, -.5, -1)), hand=(V((.25, .1, 1)).normalized(), V((1, 0, 0))))
    P = act(a, N, '113_21', 2., speed=.7, post=lst); face(a, 1, browdn=.5); face(a, 30, browdn=.5); face(a, 44, browup=1, browdn=0, open=.2); blink(a, 16); blink(a, 56); recorder((-.52, -1.12, top), N, .95); text('DELHI POLICE', (0, -1.1 - .39, GZ + .38), .20, YM(), .02);
    l = link(bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'AREA'))); l.data.energy = 45; l.data.size = .4; l.data.color = (1, .78, .5); l.location = (.9, -2.4, 2.9); l.rotation_euler = (.75, .25, 0); cam([(1, (-1.1, -5.0, 1.5), (-.12, -1.0, 1.22), 42), (N, (-.15, -4.2, 1.55), (-.02, -.9, 1.25), 42)])
def c14(N):   # the voice at the other end
    oval(N, near=(0, 0, 2), grass=0, warm=.7, sky=2.2, sun=2.2, stand='empty'); a = hero('test', True); place(a, 0, 0, yaw=.38); P = act(a, N, '113_21', .8, speed=.5, post=onear(a)); phone_at_ear(a, P); a.curl(.8, 'R'); face(a, 1, smile=.15)
    for f in range(3, 40, 5): face(a, f, open=.4 if (f // 5) % 2 else .05)
    face(a, 46, open=0, browup=.2); face(a, 54, browup=.9, open=.25); blink(a, 20); blink(a, 50); h = P[0]['head']; cam([(1, (h.x - .5, h.y - 2.2, h.z + .0), (h.x - .02, h.y, h.z - .05), 52), (N, (h.x + .1, h.y - 1.6, h.z + .04), (h.x - .02, h.y, h.z), 52)], (4.5, None))
def c15(N):   # denial, then confession
    world(.6, sun=2.4, warm=.1); grid_floor(); island('plot', 3.6, 3.2, GZ, texmat('dirt', 'Ground037', .5, val=1.2), soil(), rough=.06, seed=6); box('bk', (0, .4, GZ + 1.5), (4.6, .1, 3.0), mat('bk', (.012, .05, .16), .7, bump=(40, .1)), .01); [box('bs', (0, .34, GZ + z), (4.6, .02, .05), mat('bs', GLD, .4), 0) for z in (.9, 2.75)]
    top = desk((0, -1.1, GZ), 2.1, .7, .80, (.09, .04, .02)); a = person('hero', 'suit'); place(a, 0, -.55, z=GZ - .28); P = act(a, N, '113_21', 6., speed=.6, nod=lambda f: .02 + .36 * max(0, min(1, (f - 30) / 12)))
    for f, v in ((1, 0), (30, 0), (44, 1)): sour(a, f, .5 + .5 * v); face(a, f, browup=.0)
    for f in (6, 11, 16, 21): face(a, f, open=.3 if f % 2 else .02)
    face(a, 28, open=0); blink(a, 12); face(a, 34, blink=0); face(a, 42, blink=.55); face(a, N, blink=.6)
    for i, c in enumerate(((.5, .02, .02), (.02, .02, .02), (.02, .12, .5), (.75, .45, .02), (.02, .3, .08))): x = (i - 2) * .115; mic((x, -1.18 - .04 * abs(i - 2) * 0, top), (-.32, -x * 1.2), c, .27)
    flash(N, (4, 9, 13, 24, 31, 36, 47), e=140); h = P[0]['head']; cam([(1, (.55, -3.5, 1.65), (0, -.6, h.z - .10), 46), (N, (.08, -2.6, 1.62), (0, -.6, h.z - .04), 46)])
def c16(N):   # banned for life
    oval(N, near=(0, -1.2, 3.4), gloom=True, sun=1.4, stand='empty', wk=((0, 1.2),)); a = hero('test', False); place(a, 0, -.6); act(a, N, '113_21', 8., speed=.6, nod=lambda f: .05 + .25 * max(0, min(1, (f - 38) / 8))); sour(a, 1); blink(a, 18)
    t = link(bpy.data.objects.new('ban', None)); p = text('LIFE BAN', (0, 0, 0), .52, RM(), .10); p.parent = t; b = box('bb', (0, .13, .17), (2.45, .05, .74), mat('bbk', (.85, .85, .82), .5), .02); b.parent = t; b2 = box('bb2', (0, .15, .17), (2.57, .04, .86), RM(), .02); b2.parent = t; t.rotation_euler.y = -.07; t.scale = (.68,) * 3; drop(t, 38, (0, -1.35, GZ + .62), 4, 8)
    cam([(1, (.3, -5.0, 1.5), (0, -.7, 1.35), 48), (34, (.1, -4.7, 1.45), (0, -.7, 1.3), 48), (40, (.1, -5.1, 1.4), (0, -.8, 1.18), 46), (N, (.05, -5.0, 1.4), (0, -.8, 1.18), 46)])
def c17(N):   # in memory: bat against the wicket, cap on top, evening
    oval(N, near=(0, -2.3, 3), warm=1.0, sky=3.5, sun=2.6, stand=False, grass=14000); stumps(0, -2.2, GZ + .012); b = bat(); b.matrix_basis = M.Translation((.20, -2.33, GZ + .735)) @ M.Rotation(-.17, 4, 'Y') @ M.Rotation(-.10, 4, 'X'); cball((-.24, -2.42, GZ + .05))
    n, k = 40, 9; z0 = .72; H = .125; rx, ry = .088, .104; vs = [(rx * (math.cos(j / k * 1.571) ** .75 if j < k else 0) * math.cos(6.2832 * i / n), ry * (math.cos(j / k * 1.571) ** .75 if j < k else 0) * math.sin(6.2832 * i / n), H * math.sin(j / k * 1.571)) for j in range(k + 1) for i in range(n)]
    o = mesh('capm', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], mat('cap', GRN, .85, bump=(300, .15)), True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .004; m = 14; pv = [((rx + q * .025) * math.sin(w), -(ry + q * .068 * math.cos(w * .75) ** .6) * math.cos(w), .004 - .02 * q) for q in [j / 5 for j in range(6)] for w in [(i / m - .5) * 2.1 for i in range(m + 1)]]
    pk = mesh('peakm', pv, [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(5) for i in range(m)], bpy.data.materials['cap'], True); s = pk.modifiers.new('s', 'SOLIDIFY'); s.thickness = .004; bd = lathe('badge', [(0, 0), (.016, 0), (.016, .004), (0, .005)], mat('badge', GLD, .4), 20); bd.location = (0, -ry * .97, .035); bd.rotation_euler.x = math.pi / 2 - .25
    e = link(bpy.data.objects.new('ce', None)); [setattr(q, 'parent', e) for q in (o, pk, bd)]; e.location = (0, -2.2, GZ + .645); e.rotation_euler = (.10, 0, .25); t = text('1969 – 2002', (0, 0, 0), .56, YM(), .07); drop(t, 76, (0, 1.2, GZ + 2.1), 3, 12)
    cam([(1, (.55, -4.0, .75), (.03, -2.2, .68), 50), (70, (.2, -5.0, .85), (.02, -2.2, .95), 46), (N, (-.1, -6.2, .95), (0, -2.0, 1.25), 44)])
def c18(N):   # he walks away; one phone call
    oval(N, near=(0, -2.6, 3.4), warm=.8, sky=3.5, sun=2.4, stand='empty', grass=12000, wk=((0, 7.4),)); a = hero('test', False); place(a, -.15, -1.6, yaw=math.pi); P = act(a, N, '105_13', 2.0, travel=6.5, speed=.85); a.headup = 0
    p = phone(s=2.6, lit=2.2); st = p; f0 = 50; zp = GZ + .19; y = -3.55
    for f in range(1, N + 1):
        k = max(0, (f0 - f) / 9); z = zp + (3 * min(k, 1) ** 1 if f < f0 else 0); b = math.sin(f * 2.6) * .05 * (f > f0 + 4 and (f - f0) % 24 < 14); p.location = (.20, y, z); p.rotation_euler = (-.12, b, .18 + b * .5); p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
    e = bpy.data.materials['pscreen'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f in range(f0, N + 1, 12): e.default_value = 5 if (f - f0) // 12 % 2 == 0 else 1.; e.keyframe_insert('default_value', frame=f)
    cam([(1, (.1, -4.4, 1.35), (0, .0, 1.25), 40), (44, (.0, -5.0, 1.0), (0, .5, 1.1), 40), (N, (.12, -5.6, .62), (.05, 0, .92), 40)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()
