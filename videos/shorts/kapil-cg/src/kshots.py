"""python kshots.py <shot> [--frames 1,20] [--w 720] [--spp 16] [--out dir]"""
from kit83 import *
import shots as S
from ktable import SHOTS as T
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../akram-cg/src'))
import importlib; A = importlib.import_module('ashots'); aloft, runner, cup, spark, pole, warp_at = A.aloft, A.runner, A.cup, A.spark, A.pole, A.warp_at
PI = math.pi
def path_ball(o, pts, f0=1, spin=.6):
    for f, p in enumerate(pts, f0): o.location = p; o.rotation_euler = (-f * spin, .3, f * .1); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    linear(o)
def delivery(c, hit, N, n=12, k=.55):
    """ball arriving at c on frame hit, from the bowler's end"""
    return [c + V((.10, 1, 0)) * (hit - f) * k + V((0, 0, .02 * (hit - f) * (1 if hit - f < 5 else 1))) for f in range(1, hit + 1)]
def flight(c, v, n, g=9.8, dt=1 / 24): return [c + V(v) * (i * dt) - V((0, 0, .5 * g * (i * dt) ** 2)) for i in range(1, n + 1)]
def flagpole(k, w, N, x, y, h=3.1): waving(k, w, N, (x + .02, y, GZ + h), 0, .09, .30); pole(0, 0, (x, y, GZ))
_f = K92.flag_png
def flag_png(k, w=900):
    """India and a plain 'Zimbabwe' flag (1980 design without the bird emblem's detail)"""
    from PIL import Image, ImageDraw
    if k not in ('ind', 'zim'): return _f(k, w)
    f = f'/root/work/flag_{k}.png'; h = w * 2 // 3; im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
    if k == 'ind':
        d.rectangle((0, 0, w, h // 3), fill=(255, 130, 20)); d.rectangle((0, 2 * h // 3, w, h), fill=(10, 125, 20)); c = (w / 2, h / 2); r = h * .145; d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=(0, 0, 120), width=9); [d.line((c[0], c[1], c[0] + r * math.cos(i * PI / 12), c[1] + r * math.sin(i * PI / 12)), fill=(0, 0, 120), width=3) for i in range(24)]
    else:
        C = [(0, 110, 50), (255, 205, 0), (215, 25, 30), (15, 15, 15), (215, 25, 30), (255, 205, 0), (0, 110, 50)]; [d.rectangle((0, i * h / 7, w, (i + 1) * h / 7), fill=c) for i, c in enumerate(C)]; d.polygon([(0, 0), (h * .60, h / 2), (0, h)], fill=(255,) * 3, outline=(15, 15, 15)); d.line([(0, 0), (h * .60, h / 2), (0, h)], fill=(15, 15, 15), width=9); s = (h * .2, h / 2); d.polygon([(s[0] + (h * .15 if i % 2 == 0 else h * .06) * math.sin(i * PI / 5), s[1] - (h * .15 if i % 2 == 0 else h * .06) * math.cos(i * PI / 5)) for i in range(10)], fill=(215, 25, 30))
        d.ellipse((s[0] - h * .035, s[1] - h * .07, s[0] + h * .035, s[1] + h * .07), fill=(255, 205, 0))
    im.save(f); return f
K92.flag_png = flag_png
def crt(N, y=0):
    """1980s television on a table showing nothing but static"""
    Wd = mat('tvw', (.17, .075, .03), .4, bump=(12, .3), coat=.3); K = mat('tvk', (.012, .012, .013), .4); z = GZ + .72; box('tv', (0, y, z + .42), (1.20, .62, .84), Wd, .03); box('face', (-.13, y - .30, z + .42), (.84, .05, .70), K, .03); box('panel', (.45, y - .30, z + .42), (.24, .04, .70), mat('tvp', (.25, .24, .22), .35, .6), .01)
    for i in range(2): o = lathe('knob', [(0, 0), (.055, 0), (.05, .05), (0, .05)], K, 24); o.rotation_euler.x = PI / 2; o.location = (.45, y - .32, z + .62 - i * .17)
    box('tbl', (0, y, z - .04), (1.7, .8, .07), Wd, .01); [box('leg', (sx * .75, y + sy * .3, GZ + .33), (.07, .07, .68), Wd, .01) for sx in (-1, 1) for sy in (-1, 1)]
    for sx in (-1, 1): o = lathe('ant', [(0, 0), (.006, 0), (.004, .75), (0, .75)], mat('chr', (.8, .8, .8), .2, 1.), 8); o.location = (sx * .03, y, z + .84); o.rotation_euler.y = sx * .55
    m = bpy.data.materials.new('static'); m.use_nodes = True; nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexWhiteNoise'); n.noise_dimensions = '4D'; tc = nt.nodes.new('ShaderNodeTexCoord'); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SNAP'; v.inputs[1].default_value = (.009, 5, .009); em = nt.nodes.new('ShaderNodeEmission'); r = nt.nodes.new('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.inputs[1].default_value = .55; r.inputs[2].default_value = .04
    nt.links.new(tc.outputs['Object'], v.inputs[0]); nt.links.new(v.outputs[0], n.inputs['Vector']); nt.links.new(n.outputs['Value'], r.inputs[0]); nt.links.new(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.1; nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0])
    for f in range(1, N + 1): n.inputs['W'].default_value = f // 2 * 1.37; n.inputs['W'].keyframe_insert('default_value', frame=f)
    s = mesh('scr', [(-.37, 0, -.30), (.37, 0, -.30), (.37, 0, .30), (-.37, 0, .30)], [(0, 1, 2, 3)], m); s.location = (-.13, y - .327, z + .42); return z + .42
def batshot(N, hit, kind, k, who='kapil', near=(0, -8, 4), key_=1.2, ends=(), sides=(-1,), v=(0, 9, 5), n_out=None, trail_=True, x=-.45, face_=True, look=1., slow=1., grass=7000):
    """batsman plays one stroke; ball in and out. returns joints, ball points"""
    kent(N, near=near, ends=ends, sides=sides, key=(.85, .1, key_), wk=1 in ends, grass=grass); Wicket(); a = man83(who, True, face_); P = stroke(a, N, hit, kind, k, x=x, look=look); c = contact(P, hit); o = rball(); pts = delivery(c, hit, N, k=.42 * slow) + [c + V(v) * ((f - hit) / 24 * slow) - V((0, 0, 4.9 * ((f - hit) / 24 * slow) ** 2)) for f in range(hit + 1, N + 1)]
    pts = [V((p.x, p.y, max(p.z, GZ + .06))) for p in pts]; path_ball(o, pts); trail(pts, N, (1, .5, .06), r=.018, tail=1.8) if trail_ else None; return a, P, pts, c

def k01(N):   # TEASE: 17 for 5
    kent(N, near=(0, -9, 4), ends=(1,), key=(.85, .1, -.5)); Wicket(); a = man83('kapil', True, False); batter(a, N, ((1, 'stance'), (N, 'stance')), x=-.45)
    title('17', 1, (-1.35, 0, GZ + 4.6), 2.5, WT()); title('/5', 26, (1.25, 0, GZ + 4.6), 2.5, RT(), 3, 5); t = text('INDIA', (0, 0, GZ + 7.25), .95, WT(), .1); cam([(1, (.9, -14.2, 1.0), (.1, -4, 3.0), 34), (N, (.4, -12.9, .9), (.0, -4, 3.0), 34)])
def k02(N):   # ... then one man (slow motion hit)
    a, P, p, c = batshot(N, 26, 'six', 1.9, v=(1.8, 3.6, 2.2), slow=.5); face(a, 1, browdn=.6); face(a, 26, browdn=.8, open=.3); spark(c, 26, 18); cam([(1, (3.9, -4.4, 1.15), (-.25, -7.0, 1.15), 42), (N, (3.1, -4.9, 1.0), (-.15, -6.9, 1.25), 40)])
def k03(N):   # no camera has it
    kent(N, near=(0, -1, 4), wk=False, ends=(1,), key=(.85, .1, -.5)); z = crt(N, -1); cam([(1, (.5, -4.6, 1.75), (-.02, -1, z + .08), 40), (N, (-.1, -3.7, 1.55), (-.06, -1, z + .10), 40)]); title('NO VIDEO', 16, (0, .6, GZ + 2.45), .48, RT(), 1.2)
def k04(N):   # 18 June 1983
    kent(N, near=(0, -9, 4), ends=(1,), key=(.85, .1, -.5)); Wicket(); a = man83('in1', True, False); batter(a, N, ((1, 'stance'), (N, 'stance'))); b = man83('z1', face_=False); runner(b, N, .5, 11.5, travel=.3, speed=.5); flagpole('ind', 1.9, N, -4.4, 6, 4.0); flagpole('zim', 1.9, N, 2.3, 6, 4.0)
    title('18 JUNE', 10, (0, 9.6, GZ + 7.9), 1.15, WT(), 1.6); title('1983', 26, (0, 9.4, GZ + 5.85), 1.9, YT(), 1.6); cam([(1, (3.8, -19.0, 7.2), (0, 2, 3.6), 34), (N, (.5, -15.4, 3.3), (0, 4, 4.0), 34)])
def k05(N):   # Gavaskar 0, Srikkanth 0
    kent(N, near=(0, -3, 3), wk=False, key=(.85, .1, -.5)); zc = board83([(1, '0', '0'), (25, '0', '1'), (64, '6', '2')]); cam([(1, (1.2, -7.6, 1.8), (0, -.6, zc), 40), (N, (-.2, -6.5, 1.95), (0, -.6, zc), 40)])
def k06(N):   # half the side is gone
    kent(N, near=(0, -3, 3), wk=False, key=(.85, .1, -.5)); zc = board83([(1, '6', '3'), (12, '9', '4'), (34, '17', '5')], y=3.2)
    for w, x, y, t0 in (('in1', -.95, .3, 2.3), ('in2', .95, 1.1, 2.9)): a = man83(w, True, False); place(a, x, y); hold_bat(a, 'R', False); act(a, N, '82_11', t0, travel=t0 + 2.6, speed=.8, post=headdown(a)); a.curl(.6, 'L')
    cam([(1, (.3, -4.6, 1.6), (0, 1.5, 1.85), 38), (N, (-.1, -5.4, 1.6), (0, 1.5, 1.95), 38)])
def headdown(a, w=.35):
    def f(fr, p, fl):
        for b, k in (('neck02', .4), ('neck03', .7), ('head', 1)): p[0][b] = Q((1, 0, 0), w * k) @ p[0][b]
        return p
    return f
def k07(N):   # the captain walks out
    kent(N, near=(0, 1, 4), wk=False, key=(.85, .1, -.55)); a = man83('kapil', True); place(a, 0, 2.6); hold_bat(a, 'R', False); P = act(a, N, '82_11', 2.3, travel=5.3, speed=.85); face(a, 1, browdn=.45); blink(a, 22); blink(a, 50); y0, y1 = P[0]['spine02'].y, P[-1]['spine02'].y
    title('KAPIL DEV', 53, (0, 6.5, GZ + 4.75), .92, YT(), 1.5); title('CAPTAIN, 24', 30, (0, 6.4, GZ + 3.85), .58, WT(), 1.2); cam([(1, (.55, y0 - 2.5, 1.1), (0, y0, 1.35), 42), (N, (.0, y1 - 4.6, 1.0), (0, y1, 1.95), 38)])
def k08(N):   # RE-HOOK: 78 for 7
    kent(N, near=(0, 0, 4), wk=False, key=(.85, .1, -.5))
    for i, (w, x, y) in enumerate((('z1', 0, 2.8), ('z2', -1.1, 4.0), ('z3', 1.1, 4.2))): b = man83(w, face_=i == 0); runner(b, N, x, y, t0=.17 * i, speed=.55, post=aloft(b, (1, 10)), travel=.38); i == 0 and face(b, 1, smile=1, open=.7)
    title('78', 40, (-1.25, 6, GZ + 4.1), 2.0, WT(), 2.2); title('/7', 58, (1.05, 6, GZ + 4.1), 2.0, RT(), 2.2, 5); cam([(1, (.6, -3.4, 1.0), (0, 2.4, 1.7), 38), (N, (-.2, -4.7, .95), (0, 1.8, 2.35), 36)])
def k09(N):   # everything on one man
    kent(N, near=(0, -8, 5), ends=(-1,), sides=(-1, 1), wk=False, key=(.85, .1, PI + .5)); Wicket(); a = man83('kapil', True, False); batter(a, N, ((1, 'stance'), (N, 'stance'))); 
    for i, (w, ang, d) in enumerate((('z2', -.5, 3.0), ('z3', .25, 3.3), ('z1', 1.0, 3.2), ('z2', -1.25, 3.3), ('z3', PI + .35, 3.0))): b = man83(w, face_=False); x, y = -.4 + d * math.sin(ang), -7 - d * math.cos(ang); place(b, x, y, yaw=math.atan2(-(-.4 - x), (-7 - y)) + PI); act(b, N, '124_07', 7.0 + i * .2, speed=.3, post=K92.carry(b, dy=-.34, dz=-.30, w=.07))
    cam([(1, (2.0, -1.8, 3.9), (-.3, -7.4, .8), 40), (N, (.7, -1.2, 2.5), (-.3, -7.4, .95), 40)])
def k10(N):   # first, survive
    a, P, p, c = batshot(N, 15, 'block', 1.1, key_=1.9, ends=(-1,), v=(.5, 1.7, -.6), trail_=False); face(a, 1, browdn=.6); cam([(1, (1.7, -3.9, .75), (-.2, -7.0, 1.0), 44), (N, (1.5, -4.1, .75), (-.2, -7.0, 1.0), 44)])
def k11(N):   # then the storm
    a, P, p, c = batshot(N, 15, 'four', 1.0, v=(7.5, 6, .5)); face(a, 1, browdn=.7); face(a, 17, browdn=.8, open=.5); spark(c, 15); cam([(1, (4.3, -5.8, .85), (-.25, -7.0, 1.10), 42), (N, (3.9, -5.6, .8), (-.1, -6.95, 1.2), 42)])
def k12(N):   # four
    kent(N, near=(4, 4, 4), wk=False, key=(.85, .1, -.8), grass=9000); o = rball(1.7); p = [V((.5 + 3.2 * (f - 1) / N, -3 + 14.5 * (f - 1) / N, GZ + .07 + .10 * abs(math.sin(f * .55)) * (1 - f / N))) for f in range(1, N + 1)]; path_ball(o, p); trail(p, N, (1, .5, .06), r=.02, tail=2.5); W_ = mat('rope', (.9, .9, .88), .8); r = lathe('rope', [(0, -9), (.04, -9), (.04, 9), (0, 9)], W_, 12); r.rotation_euler.y = PI / 2; r.location = (0, 10.5, GZ + .05)
    title('4', 5, (1.9, 16.2, GZ + 2.7), 2.8, YT(), 2, 4); K_ = [(f, (q.x - .4, q.y - 2.6, .72), (q.x * .7 + .5, q.y + 5, 1.35), 36) for f, q in enumerate(p, 1) if f % 6 == 1 or f == N]; cam(K_)
def k13(N):   # six, straight into the crowd
    kent(N, near=(0, 8, 4), wk=False, key=(.85, .1, -.5), rows=5, cols=34); o = rball(1.9); p = [V((.2 + .5 * s, -4 + 21.2 * s, GZ + 1.2 + 15 * s * (1 - s) + 1.2 * s)) for s in [min(1, (f - 1) / 36) for f in range(1, N + 1)]]; path_ball(o, p); o.hide_render = False
    for g, h in ((37, False), (38, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=g)
    trail(p[:38] + [p[37]] * (N - 38), N, (1, .5, .06), r=.03, tail=5); spark(p[37], 38, 22, 4); title('6', 16, (0, 19.4, GZ + 4.3), 3.4, YT(), 2.4, 5)
    K_ = [(f, (q.x + .7 * (1 - f / N), min(q.y, 11) - 5.2, max(1.1, q.z * .75)), (q.x * .7, q.y + 4, q.z * .55 + 1.6), 36) for f, q in enumerate(p, 1) if f % 6 == 1 or f == N]; cam(K_)
def batup(a, side='R', f0=2, f1=14, to=(-.34, -.10, .42)):
    def f(fr, p, fl):
        W, P = a.fk(*p); k = smooth((fr - f0) / (f1 - f0)); return a.reach(*p, side, P[f'upperarm01.{side}'] + V(to) + V((0, 0, .02 * math.sin(fr * .4))), elbow=V((-.6, -.3, -.6)), hand=(V((-.75, -.25, .75)).normalized(), V((-.1, -1, -.35)).normalized()), w=k)
    return f
def k14(N):   # hundred
    kent(N, near=(0, 0, 4), wk=False, key=(.85, .1, -.5)); a = man83('kapil', True); place(a, 0, .3, yaw=.1); hold_bat(a, 'R', True); act(a, N, '113_21', 1., speed=.7, post=batup(a)); face(a, 1, smile=.2, open=.2); face(a, 14, smile=1, open=.6); face(a, 50, smile=.7); blink(a, 30); blink(a, 62)
    title('100', 7, (0, 5.0, GZ + 5.65), 1.9, YT(), 1.8); title("INDIA'S FIRST", 24, (0, 4.8, GZ + 4.9), .56, WT(), 1.2); title('ODI CENTURY', 34, (0, 4.7, GZ + 4.25), .56, WT(), 1.2); cam([(1, (.8, -4.0, 1.1), (0, .3, 1.7), 40), (N, (-.3, -5.1, .95), (0, .4, 2.65), 38)])
def k15(N):   # RE-HOOK: the real assault was still to come
    kent(N, near=(0, -8, 3), ends=(-1,), sides=(-1, 1), key=(.85, .1, PI - .7)); Wicket(); a = man83('kapil', True); P = batter(a, N, A.tap(N, 14, 16), x=-.45, look=1.25); face(a, 1, browdn=.7); face(a, 30, browdn=1.); blink(a, 18); h = P[0]['head']; cam([(1, (h.x + .42, h.y + 1.35, h.z + .02), (h.x + .02, h.y, h.z + .05), 58), (N, (h.x + .26, h.y + .92, h.z + .04), (h.x + .02, h.y, h.z + .06), 62)])
def k16(N):   # a new bat
    kent(N, near=(0, 0, 3), wk=False, key=(.85, .1, -.5), grass=4000); a = man83('kapil', True); place(a, .0, 0); b = bat(); f = K92.carry(a, dy=-.36, dz=-.20, w=.24); act(a, N, '113_21', 1., speed=.5, post=lambda fr, p, fl: headdown(a, .25 * (1 - smooth((fr - 12) / 10)))(fr, f(fr, p, fl), fl)); face(a, 1, browdn=.4); face(a, 22, browdn=.8, smile=.3)
    h = a.arm.location; b.rotation_mode = 'XYZ'; b.rotation_euler = (0, -PI / 2 + .02, 0); b.location = (-.36, -.47, GZ + 1.30); g = mat('new', (.78, .55, .30), .35, coat=.4); b.data.materials[0] = g; cam([(1, (.35, -2.7, 1.45), (0, 0, 1.40), 44), (N, (.1, -2.3, 1.5), (0, 0, 1.48), 46)])
def k17(N):   # and the match changed too
    a, P, p, c = batshot(N, 11, 'six', .9, v=(2, 9, 9)); face(a, 1, browdn=.8, open=.4); spark(c, 11, 22); cam([(1, (3.6, -4.2, .55), (-.25, -7.0, 1.15), 40), (N, (3.3, -4.6, .5), (-.1, -6.8, 1.55), 38)])
def k18(N):   # with Kirmani: 126
    kent(N, near=(0, 0, 4), wk=True, key=(.85, .1, -.55)); a = man83('kapil', True); hold_bat(a, 'R', True); P = runner(a, N, -.62, 4.6, speed=.72); face(a, 1, browdn=.5, open=.4); b = man83('kirmani', True, False); hold_bat(b, 'R', True); runner(b, N, .62, -2.4, yaw=PI, speed=.72)
    title('126 RUNS', 26, (0, 6.2, GZ + 4.5), .98, YT(), 1.5); title('9TH WICKET', 40, (0, 6.1, GZ + 3.6), .62, WT(), 1.2); y1 = P[-1]['root'].y; cam([(1, (.35, -5.4, 1.15), (0, 2.5, 1.6), 38), (N, (.05, -6.6, 1.1), (0, 1.5, 2.1), 38)])
def k19(N):   # 16 fours, 6 sixes
    a, P, p, c = batshot(N, 22, 'six', 1.0, v=(1, 9, 8), sides=(-1,), slow=.8); face(a, 1, browdn=.7, open=.3)
    t = [title(s, f, (0, 0, 0), z, m(), 1.) for s, f, z, m in (('16 FOURS', 5, .50, WT), ('6 SIXES', 30, .60, YT))]
    for o, (x, y, z) in zip(t, ((-2.4, -7.1, GZ + 3.35), (-2.4, -7.1, GZ + 2.62))):
        o.animation_data.action = o.animation_data.action; o.rotation_euler.z = PI / 2 - .10
        for cv_ in A.curves(o) if hasattr(A, 'curves') else []:
            if cv_.data_path == 'location': [setattr(k, 'co', (k.co[0], k.co[1] + (x, y, z)[cv_.array_index])) for k in cv_.keyframe_points]
    cam([(1, (4.6, -6.2, 1.1), (-.3, -7.0, 1.55), 40), (N, (5.0, -6.9, 1.0), (-.5, -7.0, 1.95), 38)])
def k20(N):   # ANSWER: 175 not out
    kent(N, near=(0, 0, 4), wk=False, key=(.85, .1, -.5), rows=4); a = man83('kapil', True); place(a, 0, .8); hold_bat(a, 'R', True); f = batup(a, 'R', 1, 8); g = aloft(a, (1, 9), w=.24, dz=.50)
    act(a, N, '79_69', 1.5, ref=1.5, speed=.5, post=lambda fr, p, fl: f(fr, g(fr, p, fl), fl)); face(a, 1, smile=.8, open=.8); title('175*', 3, (0, 4.6, GZ + 5.1), 2.15, YT(), 2.4, 4); title('NOT OUT', 22, (0, 4.4, GZ + 4.2), .80, WT(), 1.4, 5); A.confet(N, (0, -.4), 120); cam([(1, (.5, -3.4, .85), (0, .8, 1.9), 38), (N, (.1, -4.9, .85), (0, .8, 2.7), 38)])
def team(N, ws, y=.4):
    for i, (w, x, dy, c, t0) in enumerate(ws): b = man83(w); place(b, x, y + dy, yaw=-x * .12); act(b, N, c, t0, ref=0 if c == '22_16' else t0, speed=.6); face(b, 1, smile=1, open=.6)
def k21(N):   # won by 31
    kent(N, near=(0, 0, 4), wk=False, key=(.85, .1, -.5)); team(N, (('kapil', -.42, .0, '79_69', 1.5), ('kirmani', .5, .2, '79_69', 6.6), ('in1', -1.3, .8, '79_69', 2.4), ('in3', 1.35, .9, '79_69', 1.5))); flagpole('ind', 1.5, N, -2.4, 3.0, 3.3); title('INDIA WON', 4, (.1, 3.0, GZ + 4.75), .72, WT(), 1.4); title('BY 31 RUNS', 16, (.1, 2.9, GZ + 3.95), .72, YT(), 1.4); cam([(1, (.5, -5.4, 1.0), (0, .4, 1.9), 40), (N, (.1, -6.6, 1.05), (0, .4, 2.3), 40)])
def k22(N):   # champions
    kent(N, near=(0, 0, 4), wk=False, key=(.85, .1, -.5), rows=5); A.confet(N, (0, -.3), 170); a = man83('kapil'); place(a, 0, 0); P = act(a, N, '113_21', 1., speed=.6, post=overhead(a, w=.13, dz=.40, ramp=(1, 14))); face(a, 1, smile=.8); face(a, 14, smile=1, open=.6); c = trophy('cup', 1.25); follow(c, [q + V((0, -.02, -.02)) for q in mid(P)])
    for i, (w, x, y, t0) in enumerate((('in1', -.98, .5, 1.5), ('in2', .98, .6, 6.6))): b = man83(w); place(b, x, y, yaw=-x * .15); act(b, N, '79_69', t0, speed=.6); face(b, 1, smile=1, open=.6)
    flagpole('ind', 1.5, N, -2.9, 5.5, 2.6); title('WORLD CHAMPIONS', 24, (0, 2.2, GZ + 3.35), .44, YT(), 1.2); title('1983', 10, (0, 2.3, GZ + 3.95), .85, WT(), 1.2); cam([(1, (-.7, -4.4, 1.3), (0, .1, 1.7), 40), (N, (.1, -5.0, 1.15), (0, .1, 2.15), 40)])
def chasef(a, N, side='L', f0=40, f1=80):
    def f(fr, p, fl):
        k = smooth((fr - f0) / (f1 - f0)); W, P = a.fk(*p)
        for b, w in (('neck02', .4), ('neck03', .7), ('head', 1)): p[0][b] = Q((1, 0, 0), -.42 * w) @ p[0][b]
        for sd, s in (('L', 1), ('R', -1)): W, P = a.fk(*p); p = a.reach(*p, sd, (P['upperarm01.L'] + P['upperarm01.R']) / 2 + V((s * .085, -.40, .30)), elbow=V((s * .8, .1, -1)), hand=(V((-s * .15, -.55, .85)).normalized(), V((0, .85, .55)).normalized()), w=k)
        return p
    return f
def k23(N):   # PUSH: the final, a ball in the sky
    kent(N, near=(0, 2, 4), wk=False, key=(.85, .1, -.5), rows=5, cols=34); a = man83('kapil', False, False); P = runner(a, N, 0, 1.0, yaw=PI, speed=.8, post=chasef(a, N, f0=900, f1=950)); o = rball(2.2); p = [V((.9 - .7 * f / N, 1 + 7.5 * f / N, GZ + 3.1 + 1.5 * math.sin(PI * (.25 + .5 * f / N)))) for f in range(1, N + 1)]; path_ball(o, p); trail(p, N, (1, .5, .06), r=.022, tail=2.2); title('THE FINAL', 8, (0, 13, GZ + 7.4), 1.15, WT(), 1.6)
    y0, y1 = P[0]['root'].y, P[-1]['root'].y; cam([(1, (.5, y0 - 4.2, 1.0), (.1, y0 + 2, 2.9), 34), (N, (.2, y1 - 4.4, .9), (.1, y1 + 2, 3.0), 34)])
def k24(N):   # ... the catch: cut just before it lands
    kent(N, near=(0, -2, 4), wk=False, key=(.85, .1, -.5), rows=5); a = man83('kapil'); W_ = [min(1, (f - 1) / (N - 12)) for f in range(1, N + 1)]; P = runner(a, N, 0, 3.6, speed=.62, post=chasef(a, N, f0=8, f1=58)); face(a, 1, browdn=.3, open=.35, browup=.3); face(a, 60, browdn=.2, open=.7, browup=.6); E_ = (P[-1]['finger3-1.L'] + P[-1]['finger3-1.R']) / 2 + V((0, -.05, .34)); o = rball(1.7); p = [E_ + V((.7, 2.2, 0)) * (1 - w) + V((0, 0, 2.9 * (1 - w ** 1.7))) for w in W_]; path_ball(o, p); trail(p, N, (1, .5, .06), r=.018, tail=1.2)
    title('NEXT VIDEO', 40, (0, 5.4, GZ + 6.0), .82, WT(), 1.5); title('THE CATCH', 54, (0, 5.3, GZ + 5.0), .98, YT(), 1.5); y0, y1 = P[0]['root'].y, P[-1]['root'].y; cam([(1, (.8, y0 - 3.8, .95), (.05, y0, 1.75), 38), (N, (.15, y1 - 4.7, .8), (.03, y1, 2.55), 36)])
def cv(N):
    kent(N, near=(0, -4, 4), ends=(1,), key=(.85, .1, -.5), rows=4, wk=False); a = man83('kapil', True); place(a, 0, -.4, yaw=.12); hold_bat(a, 'R', True); act(a, N, '113_21', 1., post=batup(a, 'R', -20, -5)); face(a, 1, browdn=.6, open=.2)
    title('17/5', 1, (0, 4.6, GZ + 5.75), 1.9, RT()); title('PHIR KAPIL AAYA', 1, (0, 4.4, GZ + 4.85), .60, WT()); cam([(1, (.35, -4.8, .9), (0, -.3, 2.55), 38)])
if __name__ == '__main__':
    S.SHOTS = T
    for k in T: setattr(S, k, globals()[k])
    S.main()
