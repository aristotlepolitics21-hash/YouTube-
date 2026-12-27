"""Qsuite-style cabin + presenter, animated to the voiceover. Renders one shot.
usage: python scene.py SHOT OUTDIR [--frames 1,20] [--res 720x1280] [--spp 24] [--threads 2] [--step k/n]"""
import bpy, sys, os, json, math, argparse, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24
SHOTS = {"s1": (0.0, 2.84), "s2": (2.84, 6.32), "s3": (6.32, 9.2), "s4": (9.2, 10.88), "s5": (10.88, 12.3), "s6": (12.3, 15.3)}
ap = argparse.ArgumentParser(); ap.add_argument("shot"); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--res", default="720x1280")
ap.add_argument("--spp", type=int, default=24); ap.add_argument("--threads", type=int, default=2); ap.add_argument("--step", default="0/1")
A = ap.parse_args(); SHOT = A.shot; T0, T1 = SHOTS[SHOT]
F0, F1 = round(T0*FPS), round(T1*FPS); N = F1-F0          # local frames 1..N  <-> global F0+f-1
def fr(t): return (t-T0)*FPS+1                            # voiceover second -> local frame

bpy.ops.wm.open_mainfile(filepath=HERE+"/build/character.blend")
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, N; sc.render.fps = FPS
rig = bpy.data.objects["Rig"]; body = bpy.data.objects["Body"]
CHAR = [rig]+[bpy.data.objects[n] for n in ("Body","eyes","brows","lashes","teeth","tongue","hair","sweater")]

# ------------------------------------------------------------ materials
def mat(name, col, rough=.5, metal=0, bump=None, sheen=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Sheen Weight"].default_value = sheen
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if bump:
        L = nt.links.new; tc = nt.nodes.new("ShaderNodeTexCoord"); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump[2]
        bp.inputs["Distance"].default_value = .01
        if bump[0] == "quilt":     # diamond stitching from two crossed line sets
            prev = None
            sx = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sx.inputs[0])
            def M(op, a, b2=None):
                n = nt.nodes.new("ShaderNodeMath"); n.operation = op
                for i, v in enumerate((a, b2)):
                    if v is None: continue
                    if isinstance(v, (int, float)): n.inputs[i].default_value = v
                    else: L(v, n.inputs[i])
                return n.outputs[0]
            u = M("ADD", sx.outputs[0], sx.outputs[1]); v = sx.outputs[2]
            a1 = M("ABSOLUTE", M("SINE", M("MULTIPLY", M("ADD", u, v), bump[1]))); a2 = M("ABSOLUTE", M("SINE", M("MULTIPLY", M("SUBTRACT", u, v), bump[1])))
            L(M("POWER", M("MINIMUM", a1, a2), .45), bp.inputs["Height"])
        else:
            n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bump[1]; n.inputs["Detail"].default_value = 4
            L(tc.outputs["Object"], n.inputs["Vector"]); L(n.outputs[0], bp.inputs["Height"])
        L(bp.outputs[0], b.inputs["Normal"])
    return m
BURG = mat("burgundy_quilt", (.10, .010, .023), .6, bump=("quilt", 26, .55), sheen=.25)
BURGL = mat("burgundy_leather", (.115, .011, .026), .42, bump=("noise", 260, .12))
GREY = mat("oryx_fabric", (.36, .33, .31), .85, bump=("noise", 420, .3), sheen=.3)
SHELL = mat("shell", (.60, .56, .52), .38); DARK = mat("dark", (.03, .025, .03), .4)
ROSE = mat("rose_gold", (.78, .46, .33), .24, 1); CARPET = mat("carpet", (.07, .03, .045), .95, bump=("noise", 300, .5))
WHITE = mat("cabin_white", (.75, .73, .71), .5); LINEN = mat("linen", (.82, .80, .77), .9, bump=("noise", 350, .12), sheen=.2)
DUVET = mat("duvet", (.33, .27, .26), .95, bump=("noise", 350, .15), sheen=.3)
WOOD = mat("walnut", (.10, .045, .025), .28)
MOOD = mat("mood", (1, .55, .62), emit=2.2); WARM = mat("warm", (1, .72, .45), emit=9)
GLASS = mat("glass", (1, 1, 1), .02); GLASS.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1

def rbox(name, size, loc, m, bev=.02, seg=4, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc; o.rotation_euler = rot
    b = o.modifiers.new("b", "BEVEL"); b.width = min(bev, min(size)*.49); b.segments = seg
    for p in o.data.polygons: p.use_smooth = True
    o.modifiers.new("wn", "WEIGHTED_NORMAL"); o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); e.location = loc; sc.collection.objects.link(e); return e

# ------------------------------------------------------------ cabin
rbox("floor", (6, 14, .1), (1.2, 2, -.05), CARPET, .001)
rbox("sidewall", (.06, 14, 2.4), (-.83, 2, 1.2), WHITE, .001)
rbox("ceiling", (6, 14, .05), (1.2, 2, 2.22), WHITE, .001)
rbox("bin", (.62, 13, .36), (-.5, 2, 1.95), WHITE, .12, 8)
rbox("bin_c", (1.1, 13, .34), (1.95, 2, 1.95), WHITE, .12, 8)
rbox("mood1", (.05, 13, .02), (-.15, 2, 2.17), MOOD, .005); rbox("mood2", (.05, 13, .02), (1.35, 2, 2.17), MOOD, .005)
rbox("mood3", (.012, 13, .02), (-.79, 2, 1.72), MOOD, .004)
rbox("farwall", (.06, 14, 2.4), (3.3, 2, 1.2), WHITE, .001); rbox("bin_r", (.62, 13, .36), (3.0, 2, 1.95), WHITE, .12, 8)
rbox("frontwall", (6, .1, 2.4), (1.2, -3.2, 1.1), SHELL, .01)
rbox("galley", (6, .1, 2.4), (1.2, 7, 1.1), SHELL, .01)
def sky():
    m = bpy.data.materials.new("sky"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); tc = nt.nodes.new("ShaderNodeTexCoord"); L(e.outputs[0], o.inputs[0])
    mp = nt.nodes.new("ShaderNodeMapping"); L(tc.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (1, 3, 9)
    for f, v in ((1, 0), (N, .06)): mp.inputs["Location"].default_value[1] = v; mp.inputs["Location"].keyframe_insert("default_value", frame=f)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 6; L(mp.outputs[0], n.inputs["Vector"])
    sx = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sx.inputs[0])
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = -2.2; L(sx.outputs[2], ma.inputs[0]); L(n.outputs[0], ma.inputs[2])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = (.16, .40, .85, 1)
    r.color_ramp.elements[1].position = .62; r.color_ramp.elements[1].color = (1, .95, .88, 1); L(ma.outputs[0], r.inputs[0]); L(r.outputs[0], e.inputs[0])
    e.inputs[1].default_value = 3.2 if SHOT != "s6" else .9
    return m
SKY = sky()
for y in (-1.25, -.72, -.19, .9, 1.45, 2.4, 2.95):
    rbox("wframe", (.05, .33, .46), (-.79, y, 1.12), WHITE, .13, 8); rbox("win", (.05, .245, .37), (-.772, y, 1.12), SKY, .115, 8)

# suite walls. x=-0.78 window side, x=+0.62 aisle side
for y in (-1.8, -1.25, -.72, -.19, .34, .9, 1.45):
    rbox("wf", (.05, .33, .46), (3.26, y, 1.42), WHITE, .13, 8); rbox("win", (.05, .245, .37), (3.242, y, 1.42), SKY, .115, 8)
def suite(y0, x0=-.78, x1=.62, detail=True):
    cx, w = (x0+x1)/2, x1-x0
    rbox("rear", (w, .07, 1.24), (cx, y0+.46, .62), SHELL, .03); rbox("rear_q", (w-.1, .02, .62), (cx, y0+.422, .87), BURG, .008)
    rbox("rear_t", (w+.01, .085, .014), (cx, y0+.46, 1.245), ROSE, .006)
    rbox("sideR", (.05, .46, 1.2), (x1, y0+.21, .6), SHELL, .02); rbox("sideRq", (.012, .40, .9), (x1-.03, y0+.21, .68), BURG, .005)
    rbox("sideRt", (.06, .46, .014), (x1, y0+.21, 1.205), ROSE, .006)
    rbox("sideF", (.05, 1.04, 1.2), (x1, y0-1.04, .6), SHELL, .02); rbox("sideFq", (.012, .98, .9), (x1-.03, y0-1.04, .68), BURG, .005)
    rbox("sideFt", (.06, 1.04, .014), (x1, y0-1.04, 1.205), ROSE, .006)
suite(0); suite(2.05); suite(4.1)
for y in (-1.2, .85, 2.9): # centre suites across the aisle
    rbox("c", (.06, 1.95, 1.2), (1.28, y, .6), SHELL, .02); rbox("cq", (.012, 1.8, .85), (1.245, y, .68), BURG, .005); rbox("ct", (.07, 1.95, .014), (1.28, y, 1.205), ROSE, .006)
    rbox("num", (.004, .10, .05), (1.236, y-.6, 1.02), ROSE, .002)
# monitor wall
rbox("front", (1.4, .07, 1.3), (-.08, -1.60, .65), SHELL, .03); rbox("front_t", (1.41, .085, .014), (-.08, -1.60, 1.305), ROSE, .006)
rbox("bezel", (.62, .03, .38), (-.06, -1.55, 1.02), DARK, .015)
scr = mat("screen", (.12, .02, .05), .2, emit=1.0); rbox("screen", (.58, .01, .335), (-.06, -1.533, 1.02), scr, .004)
def label(txt, loc, size, m, rot=(math.pi/2, 0, math.pi)):
    c = bpy.data.curves.new("t", "FONT"); c.body = txt; c.size = size; c.align_x = "CENTER"; c.extrude = .0005
    o = bpy.data.objects.new("t", c); o.location = loc; o.rotation_euler = rot; c.materials.append(m); sc.collection.objects.link(o); return o
SCRT = mat("scrtxt", (1, .92, .86), emit=2.5)
label("Welcome aboard", (-.06, -1.526, 1.06), .055, SCRT); label("Next stop: Doha", (-.06, -1.526, .97), .036, SCRT)
# side console, lamp, water
rbox("console", (.30, 1.25, .62), (-.61, -.42, .31), SHELL, .03); rbox("console_top", (.31, 1.25, .02), (-.61, -.42, .63), WOOD, .008); rbox("console_e", (.315, 1.255, .008), (-.61, -.42, .617), ROSE, .003)
def cyl(n, r, h, loc, m, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=r2 or r, depth=h, location=loc); o = bpy.context.object; o.name = n; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) < 5
    return o
cyl("glass", .028, .10, (-.60, -.55, .69), GLASS, .034); cyl("water", .026, .05, (-.60, -.55, .667), GLASS, .029)
cyl("lampbase", .035, .012, (-.70, .10, .646), ROSE); cyl("lampstem", .006, .22, (-.70, .10, .75), ROSE); cyl("lampshade", .06, .09, (-.70, .10, .88), WARM, .04)

# seat: slides forward and folds flat
seat = empty("seat"); back = empty("back", (0, .14, .47)); back.parent = seat
rbox("backc", (.60, .15, .78), (0, .055, .40), BURGL, .055, 6, back); rbox("backi", (.44, .03, .60), (0, -.022, .38), GREY, .014, 5, back)
rbox("headrest", (.36, .10, .20), (0, -.005, .73), GREY, .045, 6, back); rbox("hr_t", (.362, .02, .012), (0, -.05, .625), ROSE, .004, 3, back)
rbox("cush", (.60, .60, .15), (0, -.17, .40), BURGL, .055, 6, seat); rbox("cushi", (.44, .50, .03), (0, -.17, .468), GREY, .014, 5, seat)
leg = empty("leg", (0, -.46, .44)); leg.parent = seat; rbox("legc", (.56, .44, .10), (0, -.22, -.02), BURGL, .04, 6, leg)
rbox("otto", (.60, .36, .15), (0, -1.36, .40), BURGL, .05, 6); rbox("otto_b", (.56, .34, .34), (0, -1.37, .17), SHELL, .02)
for sx in (-1, 1): rbox("arm", (.09, .52, .10), (sx*.36, -.13, .60), BURGL, .035, 6)
def seat_state(k, f=None):    # 0 upright .. 1 bed
    seat.location.y = -.41*k; back.rotation_euler.x = math.radians(-9-81*k); leg.rotation_euler.x = math.radians(82*(1-k))
    back.location.z = .47-.0*k
    if f is not None:
        seat.keyframe_insert("location", frame=f); back.keyframe_insert("rotation_euler", frame=f); leg.keyframe_insert("rotation_euler", frame=f)
seat_state(0)
# sliding door
door = empty("door"); D = [rbox("d", (.03, .54, 1.18), (.585, -.27, .60), SHELL, .012, 4, door), rbox("dq", (.012, .46, .84), (.566, -.26, .70), BURG, .005, 3, door),
    rbox("dt", (.036, .54, .014), (.585, -.27, 1.195), ROSE, .005, 3, door), rbox("de", (.036, .014, 1.18), (.585, -.538, .60), ROSE, .005, 3, door), rbox("dh", (.03, .03, .22), (.552, -.50, .97), ROSE, .012, 5, door)]
door.location.y = .50   # open

# ------------------------------------------------------------ presenter
hide_bones = {"breast", "spine", "clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01", "pelvis", "root", "upperleg", "lowerleg", "foot", "toe"}
gi = {g.index: g.name for g in body.vertex_groups}; vis = body.vertex_groups.new(name="show")
bg = body.vertex_groups["body"].index; keep = []
bones = set(rig.data.bones.keys())
for v in body.data.vertices:
    ws = {gi[g.group]: g.weight for g in v.groups if g.weight > 0}
    if "body" not in ws: continue
    bw = {k: w for k, w in ws.items() if k in bones}
    top = max(bw, key=bw.get) if bw else ""
    if v.co.z > 1.335 or not any(top.startswith(h) for h in hide_bones): keep.append(v.index)
vis.add(keep, 1, "REPLACE")
for m in body.modifiers:
    if m.type == "MASK": m.vertex_group = "show"
ss = body.modifiers.new("ss", "SUBSURF"); ss.levels = ss.render_levels = 1
# cream knit instead of red
sw = bpy.data.objects["sweater"]; nt = sw.data.materials[0].node_tree
for p in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
    s = p.inputs["Base Color"]
    if s.is_linked:
        src = s.links[0].from_socket; bw = nt.nodes.new("ShaderNodeRGBToBW"); r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position = 0; r.color_ramp.elements[0].color = (.52, .45, .36, 1); r.color_ramp.elements[1].position = .13; r.color_ramp.elements[1].color = (.66, .59, .49, 1)
        nt.links.new(src, bw.inputs[0]); nt.links.new(bw.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], s)
    p.inputs["Roughness"].default_value = .9
MESHES = [o for o in CHAR if o.type == "MESH" and o.data.shape_keys]
def key(name, val, f):
    for o in MESHES:
        k = o.data.shape_keys.key_blocks.get(name)
        if k: k.slider_max = 1.5; k.value = val; k.keyframe_insert("value", frame=f)
VIS = {"wait": "U E I DD", "my": "PP aa I", "plane": "PP E I nn", "seat": "SS I DD", "has": "aa SS", "a": "E", "door": "DD O RR", "okay": "O kk E I", "so": "SS O U", "this": "TH I SS", "is": "I SS",
 "qsuite": "kk U SS U I DD", "on": "aa nn", "qatar": "kk aa DD aa RR", "airways": "E RR U E SS", "you": "I U", "just": "CH aa SS", "slide": "SS aa I DD", "it": "I DD", "shut": "CH aa DD", "and": "aa nn", "it's": "I SS",
 "your": "U RR", "own": "O nn", "little": "nn I DD", "room": "RR U PP", "the": "TH E", "goes": "kk O SS", "fully": "FF U nn I", "flat": "FF aa DD", "into": "I nn U", "an": "aa nn", "actual": "aa kk CH U", "bed": "PP E DD",
 "doha": "DD O aa", "wake": "U E kk", "me": "PP I", "up": "aa PP", "when": "U E nn", "we": "U I", "land": "nn aa nn"}
AMP = dict(aa=.62, E=.6, I=.55, O=.75, U=.7, PP=.9, FF=.85, TH=.6, SS=.55, CH=.65, DD=.5, kk=.45, nn=.45, RR=.55)
def talk():
    ks = {}
    for w, a, b in json.load(open(HERE+"/words.json")):
        a, b = a/1000, b/1000
        if b < T0-.1 or a > T1+.1: continue
        vs = VIS[w.lower().strip("?!.,")].split(); d = (b-a)/len(vs)
        for i, v in enumerate(vs): ks.setdefault("viseme_"+v, []).append((a+d*i, a+d*(i+1), AMP[v]))
    for k, segs in ks.items():       # triangle-ish envelopes with coarticulation, sampled every frame
        for f in range(1, N+1):
            t = T0+(f-1)/FPS; v = 0
            for a, b, amp in segs:
                c, h = (a+b)/2, max((b-a)/2, .035)+.045; v = max(v, amp*max(0, math.cos(min(1, abs(t-c)/h)*math.pi/2))**1.2)
            key(k, v, f)
def curve(names, pts):
    for n in names:
        for t, v in pts: key(n, v, fr(t))
LR = lambda n: [n+"Left", n+"Right"]
def blink(*ts):
    pts = []
    for t in ts: pts += [(t-.08, 0), (t, 1), (t+.04, 1), (t+.16, 0)]
    curve(LR("eyeBlink"), pts)
def bone(name, eul, f):
    b = rig.pose.bones[name]; b.rotation_mode = "XYZ"; b.rotation_euler = [math.radians(x) for x in eul]; b.keyframe_insert("rotation_euler", frame=f)
def headmotion(base=(0, 0, 0), amp=1, pts=()):
    """neck+head: slow drift, plus nods [(t, x, y, z)] eased in degrees"""
    r = [.7, 1.9, 3.1]
    for f in range(1, N+1, 2):
        t = T0+(f-1)/FPS; e = [base[0]+amp*(1.3*math.sin(2.1*t+r[0])+.7*math.sin(5.3*t)), base[1]+amp*1.6*math.sin(1.5*t+r[1]), base[2]+amp*(1.5*math.sin(1.9*t+r[2])+.5*math.sin(4.1*t))]
        for (pt, x, y, z, w) in pts:
            g = math.exp(-((t-pt)/w)**2); e[0] += x*g; e[1] += y*g; e[2] += z*g
        bone("head", [v*.6 for v in e], f); bone("neck02", [v*.4 for v in e], f)
gaze = empty("gaze")
for s in "LR":
    c = rig.pose.bones["eye."+s].constraints.new("DAMPED_TRACK"); c.target = gaze; c.track_axis = "TRACK_Y"
def arm_ik(side, loc, elbow, rotobj=None):
    t = empty("ik"+side, loc); p = empty("pole"+side, elbow)
    b = rig.pose.bones["lowerarm02."+side]; c = b.constraints.new("IK"); c.target = t; c.chain_count = 4; c.pole_target = p; c.pole_angle = 0; c.iterations = 200
    for n in ("upperarm02.", "lowerarm02."):
        q = rig.pose.bones[n+side]; q.lock_ik_x = q.lock_ik_y = q.lock_ik_z = True
    # choose the pole angle that puts the elbow nearest the pole
    best = None
    for a in range(-180, 180, 20):
        c.pole_angle = math.radians(a); bpy.context.view_layer.update()
        d = (rig.matrix_world@rig.pose.bones["lowerarm01."+side].head-p.matrix_world.translation).length
        if best is None or d < best[0]: best = (d, a)
    c.pole_angle = math.radians(best[1]); bpy.context.view_layer.update()
    return t
def curl(side, k):
    for i in range(2, 6):
        for j, a in ((1, 30), (2, 45), (3, 30)):
            b = rig.pose.bones[f"finger{i}-{j}.{side}"]; b.rotation_mode = "XYZ"; b.rotation_euler = (math.radians(a*k), 0, 0)
def sit():
    rig.location = (0, .03, -.27); rig.rotation_euler = (math.radians(-6), 0, 0); bpy.context.view_layer.update()

# ------------------------------------------------------------ phone camera
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_width = 36; cd.lens = 25; cd.clip_start = .02
def camera(pts, shake=1, lens=25, roll=0):
    """pts: [(t, location, look_at)]; smooth interpolation + handheld noise"""
    cd.lens = lens
    for f in range(1, N+1):
        t = T0+(f-1)/FPS; i = max(0, sum(p[0] <= t for p in pts)-1); a = pts[i]; b = pts[min(i+1, len(pts)-1)]
        u = 0 if b[0] == a[0] else min(1, max(0, (t-a[0])/(b[0]-a[0]))); u = u*u*(3-2*u)
        L, K = Vector(a[1]).lerp(Vector(b[1]), u), Vector(a[2]).lerp(Vector(b[2]), u)
        n = lambda s, q: math.sin(q*1.7*t+s)*.55+math.sin(q*3.9*t+s*2.3)*.3+math.sin(q*8.3*t+s*4.1)*.10
        L += Vector((n(1, 1), n(2, 1), n(3, 1.1)))*.009*shake; K += Vector((n(4, 1), n(5, 1), n(6, 1.2)))*.012*shake
        q = (K-L).to_track_quat("-Z", "Y").to_euler(); m = q.to_matrix()@Euler((0, 0, math.radians(roll+n(7, .8)*1.1*shake))).to_matrix()
        cam.location = L; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = m.to_quaternion(); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)

# ------------------------------------------------------------ light
def area(loc, look, e, size, col=(1, 1, 1), name="A"):
    l = bpy.data.lights.new(name, "AREA"); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new(name, l); o.location = loc
    o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); o.visible_camera = False; o.visible_glossy = False; return o
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .42, .42, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .25
HP = float(os.environ.get("HP", 20)); NIGHT = SHOT == "s6"
area((-.70, -.55, 1.25), (.05, -.2, 1.1), 9 if not NIGHT else 1.5, .55, (1, .95, .9), "window")
area((.3, -.6, 2.1), (0, -.2, .8), 9 if not NIGHT else 2.5, .9, (1, .88, .80), "ceil")
area((.95, .6, 2.1), (.9, .6, 0), 14, 1.6, (1, .82, .82), "aisle"); area((.9, 3, 2.1), (.9, 3, 0), 22, 2, (1, .8, .82), "aisle2")
lp = bpy.data.lights.new("lamp", "POINT"); lp.energy = 1.6; lp.color = (1, .7, .45); lp.shadow_soft_size = .05; lo = bpy.data.objects.new("lamp", lp); lo.location = (-.66, .02, .92); sc.collection.objects.link(lo)

if SHOT in ("s1", "s2"): area((0, -1.1, 1.45), (0, -.1, 1.15), 2.6, .7, (1, .93, .88), "fill")
def duvet(bodybump=False):
    """drop a sheet of cloth over the bed (and her, in the last shot) and freeze the drape"""
    cols = []
    def col(o):
        o.modifiers.new("c", "COLLISION"); o.collision.thickness_outer = .012; o.collision.cloth_friction = 25; cols.append(o)
    b = rbox("bedc", (.64, 1.9, .12), (0, -.55, .44), LINEN, .04); col(b)
    if bodybump:
        for loc, s in [((0, -.24, .60), (.235, .34, .165)), ((-.09, -.75, .54), (.09, .42, .085)), ((.09, -.75, .54), (.09, .42, .085))]:
            bpy.ops.mesh.primitive_uv_sphere_add(location=loc); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False); col(o)
    L = 1.45; bpy.ops.mesh.primitive_grid_add(x_subdivisions=70, y_subdivisions=100, size=1, location=(.02, -.03-L/2 if bodybump else -.30-L/2+.1, .78)); q = bpy.context.object; q.name = "duvet"
    q.scale = (1.0, L, 1); bpy.ops.object.transform_apply(location=False, rotation=False)
    random.seed(4)
    for v in q.data.vertices: v.co.z += .012*math.sin(v.co.x*9+v.co.y*5)+.01*math.sin(v.co.y*14-v.co.x*6)
    c = q.modifiers.new("cl", "CLOTH"); c.settings.quality = 6; c.settings.mass = .4; c.settings.tension_stiffness = 12; c.settings.bending_stiffness = 1.2; c.collision_settings.distance_min = .008; c.settings.shrink_min = -.07
    c.settings.uniform_pressure_force = 0; c.point_cache.frame_start = 1; c.point_cache.frame_end = 60; old = sc.frame_end; sc.frame_end = 60
    for f in range(1, 46): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(q.evaluated_get(dg)); q.modifiers.clear(); q.data = me; sc.frame_end = old
    for o in cols[(1 if not bodybump else 1):]: bpy.data.objects.remove(o)
    b.modifiers.remove(b.modifiers["c"]); b.dimensions = b.dimensions
    q.data.materials.clear(); q.data.materials.append(DUVET)
    tx = bpy.data.textures.new("wr", "CLOUDS"); tx.noise_scale = .20; tx.noise_depth = 2; d = q.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = .055; d.mid_level = .5; d.texture_coords = "GLOBAL"
    hem = max(v.co.y for v in q.data.vertices); q.data.materials.append(LINEN)
    for pg in q.data.polygons: pg.material_index = 1 if pg.center.y > hem-.17 else 0
    s = q.modifiers.new("s", "SOLIDIFY"); s.thickness = .022; s.offset = 1; ss = q.modifiers.new("ss", "SUBSURF"); ss.levels = ss.render_levels = 1
    for p in q.data.polygons: p.use_smooth = True
    sc.frame_set(1); return q
def cover():
    """duvet pulled up over her: a height field that follows the body, with soft folds"""
    rbox("bedc", (.64, 1.9, .12), (0, -.55, .44), LINEN, .04)
    nx, ny, y1, y0 = 90, 130, -.07, -1.5; vs, fs = [], []
    for j in range(ny+1):
        y = y1+(y0-y1)*j/ny; leg = min(1, max(0, (-.42-y)/.35)); leg = leg*leg*(3-2*leg); h = .35*(1-leg)+.16*leg
        for i in range(nx+1):
            x = -.50+1.0*i/nx; wd = .315*(1-leg)+.22*leg; z = .515+h*math.exp(-(abs(x)/wd)**3.2)
            z -= .22*max(0, (abs(x)-.31)/.19)**1.3
            z += .011*math.sin(9*x+13*y+1.5*math.sin(6*y))+.007*math.sin(23*x-17*y+2*math.sin(9*x))+.012*math.sin(31*y+4*math.sin(7*x))*math.exp(-((y+.2)/.2)**2)
            if j < 3: z -= (.024, .008, .001)[j]
            vs.append((x, y+.018*math.sin(8*x+1), z)); 
    for j in range(ny):
        for i in range(nx): a = j*(nx+1)+i; fs.append((a, a+nx+1, a+nx+2, a+1))
    me = bpy.data.meshes.new("cover"); me.from_pydata(vs, [], fs); q = bpy.data.objects.new("cover", me); sc.collection.objects.link(q)
    me.materials.append(DUVET); me.materials.append(LINEN)
    for pg in me.polygons: pg.use_smooth = True; pg.material_index = 1 if pg.index < nx*13 else 0
    so = q.modifiers.new("s", "SOLIDIFY"); so.thickness = .02; so.offset = -1; ss = q.modifiers.new("ss", "SUBSURF"); ss.levels = ss.render_levels = 1
def pillow(loc, rot=(0, 0, 0), s=(.50, .34, .13), m=LINEN):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False)
    su = o.modifiers.new("s", "SUBSURF"); su.levels = su.render_levels = 4
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode="OBJECT")
    for v in o.data.vertices:
        u, w2 = abs(v.co.x/s[0]*2), abs(v.co.y/s[1]*2); k = (1-u**3)*(1-w2**3); v.co.z *= .12+.95*max(0, k)**.5
    for p in o.data.polygons: p.use_smooth = True
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m); return o

# ------------------------------------------------------------ shots
EYE = Vector((0, -.215, 1.215))
if SHOT == "s1":
    sit(); talk(); door.location.y = .30
    arm_ik("R", (-.32, -.50, .86), (-.42, -.25, .75))
    camera([(0, (-.12, -.66, 1.27), (.03, 0, 1.165)), (1.4, (-.14, -.67, 1.29), (.07, 0, 1.165)), (2.84, (-.15, -.60, 1.29), (.05, 0, 1.18))], 1.2, 37)
    arm_ik("L", (.17, -.34, .62), (.40, .02, .72))
    headmotion((0, -6, 0), 1, [(1.45, 2, 30, 3, .38), (2.35, -4, 0, -3, .25)])
    curve(LR("eyeWide"), [(0, .5), (.5, .8), (1.2, .3), (2.0, .4), (2.2, .65), (2.84, .5)]); curve(["browInnerUp"], [(0, .4), (.4, .8), (1.2, .3), (2.0, .4), (2.2, 1), (2.84, .9)])
    curve([*LR("browOuterUp")], [(0, .3), (.4, .6), (1.2, .2), (2.2, .9), (2.84, .8)]); curve(LR("mouthSmile"), [(0, .3), (1.5, .4), (2.5, .7), (2.84, .9)]); curve(["jawOpen"], [(2.45, 0), (2.62, .28), (2.84, .24)])
    blink(1.05, 1.95)
    for t, l in [(0, (-.17, -.70, 1.31)), (1.02, (-.18, -.69, 1.32)), (1.14, (.30, -.62, 1.12)), (1.88, (.30, -.62, 1.12)), (2.02, (-.2, -.65, 1.33)), (2.84, (-.21, -.62, 1.34))]: gaze.location = l; gaze.keyframe_insert("location", frame=fr(t))
elif SHOT == "s2":
    sit(); talk(); door.location.y = .30
    arm_ik("L", (.42, -.52, 1.0), (.45, -.25, .75))
    h = arm_ik("R", (-.30, -.42, .80), (-.48, -.05, .78))
    for t, l in [(2.84, (-.27, -.32, .74)), (3.9, (-.27, -.32, .80)), (4.35, (-.26, -.33, 1.02)), (5.0, (-.25, -.34, .97)), (5.5, (-.28, -.32, 1.03)), (6.32, (-.24, -.32, .88))]: h.location = l; h.keyframe_insert("location", frame=fr(t))
    curl("R", .25)
    camera([(2.84, (.15, -.70, 1.30), (-.04, 0, 1.155)), (4.3, (.20, -.74, 1.33), (-.08, 0, 1.16)), (6.32, (.23, -.72, 1.34), (-.10, 0, 1.17))], 1.1, 35)
    headmotion((0, 10, 0), 1.2, [(3.2, 5, 0, 0, .16), (4.4, -3, -10, 4, .3), (5.2, 4, 0, 0, .18), (5.75, 3, 5, -4, .25)])
    curve(LR("mouthSmile"), [(2.84, .75), (4.2, .7), (6.1, .85), (6.32, 1)]); curve(LR("cheekSquint"), [(2.84, .3), (6.1, .4), (6.32, .6)]); curve(["browInnerUp"], [(2.84, .5), (3.4, .1), (4.3, .7), (4.9, .2), (5.6, .6), (6.32, .3)])
    blink(3.45, 4.95, 6.2); cp = (.19, -.73, 1.33)
    for t, l in [(2.84, cp), (4.15, cp), (4.27, (-.5, -.9, 1.1)), (4.62, (-.5, -.9, 1.1)), (4.74, cp), (6.32, cp)]: gaze.location = l; gaze.keyframe_insert("location", frame=fr(t))
elif SHOT == "s3":
    sit(); rig.rotation_euler.x = math.radians(4); rig.rotation_euler.z = math.radians(8); rig.location.x = .10; bpy.context.view_layer.update()
    for n in ("eyes", "brows", "lashes", "teeth", "tongue", "hair"): bpy.data.objects[n].hide_render = True
    vis.remove([v.index for v in body.data.vertices if v.co.z > 1.30])   # filmed from her own eyes: no head
    h = arm_ik("L", (.50, -.02, .93), (.42, .15, .65)); curl("L", .55)
    for t, k in [(6.32, 0), (6.68, 0.02), (7.42, 1), (7.50, .985), (9.2, .985)]:
        door.location.y = .50-.50*k; door.keyframe_insert("location", frame=fr(t))
    for t, k, off in [(6.32, 0, .0), (6.68, .02, 0), (7.42, 1, 0), (7.75, 1, 0), (8.35, 1, 1)]:
        h.location = Vector((.485, .03-.42*k, 1.0)).lerp(Vector((.25, -.40, .62)), off); h.keyframe_insert("location", frame=fr(t))
    camera([(6.32, (-.04, -.46, 1.28), (.62, -.20, .98)), (7.5, (-.24, -.40, 1.30), (.62, -.42, .95)), (8.0, (-.24, -.40, 1.30), (.60, -.50, .95)), (9.2, (-.16, -.12, 1.32), (.10, -1.5, .93))], 1.2, 21)
elif SHOT == "s4":
    door.location.y = 0
    for o in CHAR: o.hide_render = True
    for t, k in [(9.2, 0), (9.38, 0), (10.62, 1), (10.88, 1)]: seat_state(k, fr(t))
    camera([(9.2, (.30, -1.38, 1.52), (-.03, .05, .62)), (10.88, (.24, -1.46, 1.66), (-.03, -.25, .50))], 1.1, 21)
elif SHOT == "s5":
    door.location.y = 0; seat_state(1)
    for o in CHAR: o.hide_render = True
    duvet(); pillow((-.02, .22, .575), (math.radians(14), 0, .05)); pillow((.04, .08, .60), (math.radians(28), 0, -.12), (.36, .24, .11), BURGL)
    camera([(10.88, (.30, -1.46, 1.66), (-.02, -.25, .5)), (12.3, (.20, -1.05, 1.42), (-.02, -.05, .52))], 1.1, 21)
elif SHOT == "s6":
    door.location.y = 0; seat_state(1); cover(); pillow((0, .23, .545), (math.radians(8), 0, 0), (.58, .38, .14))
    rig.rotation_euler = (math.radians(-86), 0, 0); rig.location = (0, -1.27, .595); bpy.context.view_layer.update()
    for s in "LR":
        rig.pose.bones["upperarm01."+s].rotation_mode = "XYZ"
    talk(); hd = rig.matrix_world@rig.pose.bones["head"].head; print("HEAD", hd)
    g_ = sw.vertex_groups.new(name="under"); arm_ = {i.index for i in sw.vertex_groups if i.name in ("upperarm02.L", "lowerarm01.L", "lowerarm02.L", "wrist.L")}
    g_.add([v.index for v in sw.data.vertices if sum(x.weight for x in v.groups if x.group in arm_) > .4 or (v.co.z < 1.19 and v.co.x > -.15)], 1, "REPLACE")
    mk = sw.modifiers.new("under", "MASK"); mk.vertex_group = "under"; mk.invert_vertex_group = True     # that arm is under the duvet
    vis.remove([v.index for v in body.data.vertices if v.co.x > .22])
    arm_ik("R", (-.36, .10, 1.06), (-.45, .05, .75)); arm_ik("L", (.10, -.46, .60), (.27, -.30, .50))
    camera([(12.3, (-.08, -.03, 1.27), (.0, .10, .72)), (15.3, (-.05, -.03, 1.33), (.0, .08, .72))], .9, 27, roll=6)
    headmotion((HP, 0, 0), .8, [(12.7, 4, 0, 0, .18), (13.3, 0, -6, 5, .3), (14.3, 3, 0, 4, .3), (15.1, 0, 14, 6, .45)])
    curve(LR("mouthSmile"), [(12.3, .75), (13.6, .65), (14.6, .95), (15.3, .9)]); curve(LR("cheekSquint"), [(12.3, .3), (14.6, .6)]); curve(["browInnerUp"], [(12.3, .3), (13.1, .7), (13.6, .2), (14.4, .5), (15.0, 0)])
    curve(LR("eyeBlink"), [(12.86, 0), (12.94, 1), (12.98, 1), (13.1, 0), (14.45, 0), (14.75, 1), (15.3, 1)])
    curve(LR("eyeLookDown"), [(12.3, .25)]); gaze.location = (-.06, -.03, 1.30); bpy.context.view_layer.update()
    for f_ in (1, 30):
        sc.frame_set(f_); eb = rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones["eye.L"]; m_ = rig.matrix_world@eb.matrix; print("HEAD eye", m_.translation, m_.col[1][:3], (gaze.location-m_.translation).normalized())
    for n, e2 in (("ceil", (2.5, .5)), ("window", (1.5, .3))):
        l = bpy.data.lights[n]
        l.energy = e2[0]*2.4; l.keyframe_insert("energy", frame=fr(14.55)); l.energy = e2[1]*1.6; l.keyframe_insert("energy", frame=fr(14.95))

# ------------------------------------------------------------ render
FAST = os.environ.get("FAST", "tgl")
for m in bpy.data.materials:
    if "s" in FAST and m.use_nodes:
        def strip(nt):
            for n in nt.nodes:
                if n.type == "GROUP" and n.node_tree: strip(n.node_tree)
                if n.type == "BSDF_PRINCIPLED":
                    i = n.inputs["Subsurface Weight"]
                    for l in list(i.links): nt.links.remove(l)
                    i.default_value = 0
        strip(m.node_tree)
if "h" in FAST:
    for n in ("hair", "sweater", "teeth", "tongue"):
        for md in bpy.data.objects[n].modifiers:
            if md.type == "SUBSURF" and n != "sweater": md.render_levels = 0
if SHOT in ("s4",): cam.data.dof.use_dof = False
else: cam.data.dof.use_dof = SHOT in ("s1", "s2"); cam.data.dof.focus_distance = .55; cam.data.dof.aperture_fstop = 5.6
x, y = map(int, A.res.split("x")); r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = x, y; r.use_motion_blur = SHOT in ("s3", "s4"); r.motion_blur_shutter = .35
c = sc.cycles; c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03 if "a" not in FAST else .08; c.use_denoising = "n" not in FAST; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 12 if "t" not in FAST else 5; c.sample_clamp_indirect = 3; c.caustics_reflective = c.caustics_refractive = False
if "b" in FAST: c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 3
if "g" in FAST: c.use_fast_gi = True; c.fast_gi_method = "REPLACE"; c.ao_bounces_render = 1; w.light_settings.distance = 1.2; w.light_settings.ao_factor = .8
if "l" in FAST: c.use_light_tree = False
r.threads_mode = "FIXED"; r.threads = A.threads; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .45
os.makedirs(A.out, exist_ok=True); r.image_settings.file_format = "PNG"
k, n = map(int, A.step.split("/"))
todo = [int(v) for v in A.frames.split(",")] if A.frames else list(range(1, N+1))[k::n]
import time
for f in todo:
    p = os.path.join(A.out, f"{F0+f-1:05d}.png")
    if not A.frames and os.path.exists(p): continue
    t = time.time(); sc.frame_set(min(f, N)); r.filepath = p; bpy.ops.render.render(write_still=True); print("FRAME", SHOT, f, round(time.time()-t, 1), flush=True)
