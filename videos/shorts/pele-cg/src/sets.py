import bpy, bmesh, math, random, os
from mathutils import Vector as V, Matrix as M
import numpy as np
TX = '/root/dl/tex'
def link(o, col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def mat(name, col, rough=.5, metal=0, emit=0, bump=None, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    if emit: p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = emit
    if bump:
        nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bump[0]; n.inputs['Detail'].default_value = 5
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump[1]; nt.links.new(n.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
    return m
def texmat(name, folder, scale=1, tint=None, bump=1.0, sat=1.0, val=1.0, rough=None):
    """tri-planar CC0 texture in object space"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes['Principled BSDF']
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; L(tc.outputs['Object'], mp.inputs[0])
    def im(k, nc):
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TX}/{folder}/{folder}_1K-JPG_{k}.jpg', check_existing=True); t.projection = 'BOX'; t.projection_blend = .3
        if nc: t.image.colorspace_settings.name = 'Non-Color'
        L(mp.outputs[0], t.inputs[0]); return t
    c = im('Color', 0); h = N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; L(c.outputs[0], h.inputs['Color']); out = h.outputs[0]
    if tint:
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; L(out, x.inputs['A']); x.inputs['B'].default_value = (*tint, 1); out = x.outputs['Result']
    L(out, p.inputs['Base Color'])
    if rough is None: L(im('Roughness', 1).outputs[0], p.inputs['Roughness'])
    else: p.inputs['Roughness'].default_value = rough
    d = im('Displacement', 1); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .05; L(d.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    return m
def mesh(name, verts, faces, m=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); o = link(bpy.data.objects.new(name, me))
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    return o
def box(name, c, s, m, bev=.01):
    x, y, z = [a / 2 for a in s]; vs = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    o = mesh(name, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m); o.location = c
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2
    return o
def lathe(name, prof, m, n=48):
    vs = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
    fs = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(prof) - 1) for i in range(n)]
    return mesh(name, vs, fs, m, True)

def world(sky_rot=0., strength=.75, sun=3.6, sun_rot=(.85, .12, -.65), warm=0.):
    sc = bpy.context.scene; w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes.new; L = nt.links.new
    e = N('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load('/root/dl/sky.exr', check_existing=True)
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, sky_rot); L(tc.outputs['Generated'], mp.inputs[0]); L(mp.outputs[0], e.inputs[0])
    cl = N('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs['Factor'].default_value = 1; L(e.outputs[0], cl.inputs['A']); cl.inputs['B'].default_value = (2.2, 2.2, 2.2, 1)
    hs = N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.25; L(cl.outputs['Result'], hs.inputs['Color'])
    out = hs.outputs[0]
    if warm:
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = warm; L(out, x.inputs['A']); x.inputs['B'].default_value = (1.25, .72, .5, 1); out = x.outputs['Result']
    bg = nt.nodes['Background']; L(out, bg.inputs[0]); bg.inputs[1].default_value = strength
    s = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))); s.data.energy = sun; s.data.angle = .03; s.rotation_euler = sun_rot; s.data.color = (1, .93 - .2 * warm, .84 - .4 * warm)
    return s

def grid_floor(z=0, cell=1.0, size=400):
    """the blue tile floor with white lines"""
    m = bpy.data.materials.new('grid'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes['Principled BSDF']
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0]); r = []
    def op(o, a, b=None):
        n = N('ShaderNodeMath'); n.operation = o; L(a, n.inputs[0])
        if b is not None:
            if hasattr(b, 'node'): L(b, n.inputs[1])
            else: n.inputs[1].default_value = b
        return n.outputs[0]
    for i in (0, 1): f = op('FRACT', op('DIVIDE', sp.outputs[i], cell)); r.append(op('LESS_THAN', op('ABSOLUTE', op('SUBTRACT', f, .5)), .018))
    ln = op('MAXIMUM', r[0], r[1])
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(ln, x.inputs['Factor']); x.inputs['A'].default_value = (.012, .27, .72, 1); x.inputs['B'].default_value = (.85, .92, .97, 1)
    L(x.outputs['Result'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .28
    o = mesh('floor', [(-size, -size, z), (size, -size, z), (size, size, z), (-size, size, z)], [(0, 1, 2, 3)], m); return o

def island(name, rx, ry, top, m, side, z=0, rim=0, rough=.12, seed=0, n=120, sq=2.0):
    """diorama slab with an irregular edge; rim>0 raises a lip like a crater"""
    rnd = np.random.RandomState(seed); ph = rnd.rand(6) * 6.28
    def rad(a):
        k = 1 + rough * sum(math.sin(a * q + ph[i]) / q for i, q in enumerate((2, 3, 5, 9, 14, 23)))
        c, s = abs(math.cos(a)), abs(math.sin(a)); return k / ((c / rx) ** sq + (s / ry) ** sq) ** (1 / sq)
    rings = [0, .2, .4, .6, .75, .84, .9, .95, .985, 1.0]; vs = [(0, 0, top)]; fs = []
    for q in rings[1:]:
        for i in range(n):
            a = 2 * math.pi * i / n; r = rad(a) * q; h = top + rim * math.exp(-((q - .93) / .05) ** 2) * (1 + .5 * math.sin(a * 7 + 1) * math.sin(a * 4)) - (.05 * top if q == 1 else 0)
            vs.append((r * math.cos(a), r * math.sin(a), h))
    k = len(rings) - 1
    for i in range(n): fs.append((0, 1 + i, 1 + (i + 1) % n))
    for a in range(k - 1):
        for i in range(n): j = (i + 1) % n; fs.append((1 + a * n + i, 1 + (a + 1) * n + i, 1 + (a + 1) * n + j, 1 + a * n + j))
    b = len(vs)
    for q, h in ((1.012, .6), (1.03, .0)):
        for i in range(n): a = 2 * math.pi * i / n; r = rad(a) * q * (1 + .008 * rnd.rand()); vs.append((r * math.cos(a), r * math.sin(a), top * h))
    s0 = len(fs)
    for a, b0 in ((1 + (k - 1) * n, b), (b, b + n)):
        for i in range(n): j = (i + 1) % n; fs.append((a + i, b0 + i, b0 + j, a + j))
    o = mesh(name, vs, fs, m, True); o.data.materials.append(side)
    for p in o.data.polygons[s0:]: p.material_index = 1
    o.location.z = z; return o

def grass_mat():
    m = texmat('grass', 'Grass004', .55, tint=(1.0, 1.25, .75), bump=1.2, sat=1.15, val=1.15, rough=.85)
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes['Principled BSDF']; src = p.inputs['Base Color'].links[0].from_socket
    tc = N('ShaderNodeTexCoord'); w = N('ShaderNodeTexChecker'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0, .5, 0); mp.inputs['Location'].default_value = (.1, .13, .1); L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], w.inputs[0]); w.inputs['Scale'].default_value = 1
    w.inputs['Color1'].default_value = (1.12, 1.12, 1.12, 1); w.inputs['Color2'].default_value = (.8, .8, .8, 1)
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; L(src, x.inputs['A']); L(w.outputs[0], x.inputs['B']); L(x.outputs['Result'], p.inputs['Base Color']); return m
def soil(): return texmat('soil', 'Ground054', .5, bump=1, val=.9)

def tufts(rx, ry, z, n=9000, seed=1, near=None, ymin=-99, skip=None):
    """real grass blades: instanced clumps, dense near the action"""
    g = mat('blade', (.07, .2, .025), .6); g.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0
    rnd = random.Random(seed); cl = []
    for k in range(4):
        vs, fs = [], []
        for i in range(26):
            a = rnd.random() * 6.28; r = rnd.random() ** .5 * .07; x, y = r * math.cos(a), r * math.sin(a); h = rnd.uniform(.018, .04); b = rnd.random() * 6.28; w = .0022; lx, ly = math.cos(b) * h * .5, math.sin(b) * h * .5
            j = len(vs); vs += [(x - w * math.sin(b), y + w * math.cos(b), 0), (x + w * math.sin(b), y - w * math.cos(b), 0), (x + lx * .4, y + ly * .4, h * .65), (x + lx, y + ly, h)]; fs += [(j, j + 1, j + 2), (j + 2, j + 3, j)]
        o = mesh(f'clump{k}', vs, fs, g); o.hide_render = True; cl.append(o.data)
    cx, cy, R = near or (0, 0, 4); P = []
    for i in range(n):
        while 1:
            a = rnd.random() * 6.28; r = R * rnd.random() ** .5; x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            if (abs(x) / rx) ** 2 + (abs(y) / ry) ** 2 < .9 or R <= 4: break
        if y > ymin and not (skip and skip(x, y)): P.append((x, y))
    # one joined mesh per chunk keeps the object count (and sync time) low
    V0 = [np.array([v.co[:] for v in d.vertices]) for d in cl]; F0 = [np.array([p.vertices[:] for p in d.polygons]) for d in cl]; vv, ff, off = [], [], 0
    for x, y in P:
        k = rnd.randrange(4); a = rnd.random() * 6.28; c, s = math.cos(a), math.sin(a); v = V0[k] @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) * rnd.uniform(.7, 1.3) + (x, y, z); vv.append(v); ff.append(F0[k] + off); off += len(v)
    return mesh('tufts', np.concatenate(vv).tolist(), np.concatenate(ff).tolist(), g)

def line(p0, p1, z, w=.06):
    a, b = V((*p0, 0)), V((*p1, 0)); d = (b - a).normalized() * 1; n = V((-d.y, d.x, 0)) * w / 2
    m = bpy.data.materials.get('chalk') or mat('chalk', (.85, .86, .84), .9)
    return mesh('line', [(*(a - n)[:2], z), (*(b - n)[:2], z), (*(b + n)[:2], z), (*(a + n)[:2], z)], [(0, 1, 2, 3)], m)
def arc(c, r, a0, a1, z, w=.06, n=64):
    m = bpy.data.materials.get('chalk') or mat('chalk', (.85, .86, .84), .9); vs = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for q in (r - w / 2, r + w / 2): vs.append((c[0] + q * math.cos(a), c[1] + q * math.sin(a), z))
    return mesh('arc', vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m)

def ball(name='ball', r=.11, old=False):
    """classic 32-panel ball (truncated icosahedron)"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    pent = [v.co.normalized() for v in bm.verts]; bm.free()
    g = (1 + 5 ** .5) / 2; F = []
    ico = [V(p).normalized() for p in pent]; 
    d0 = min((a - b).length for a in ico for b in ico if a != b)
    hexa = [(a + b + c).normalized() for i, a in enumerate(ico) for j, b in enumerate(ico) for k, c in enumerate(ico) if i < j < k and all(abs((x - y).length - d0) < .01 for x, y in ((a, b), (b, c), (a, c)))]
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); C = np.array([c[:] for c in ico + hexa]); w = np.array([1.0] * 12 + [1.0] * 20)
    # plane distances of the solid: hexagons sit a bit closer to the centre than pentagons
    H = np.array([.9393] * 12 + [.9149] * 20); me = bpy.data.meshes.new(name)
    vs = np.array([v.co[:] for v in bm.verts]); s = (vs @ C.T) / H; so = np.sort(s, 1); gap = so[:, -1] - so[:, -2]
    dep = np.clip(gap / .035, 0, 1) ** .5
    for v, k in zip(bm.verts, dep): v.co *= r * (.972 + .028 * k)
    ids = []
    for f in bm.faces: c = np.array(f.calc_center_median()[:]); c /= np.linalg.norm(c); f.material_index = int(np.argmax((C @ c) / H) < 12); f.smooth = True
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me))
    if old: a = mat('leather', (.30, .13, .045), .55, bump=(60, .3)); me.materials.append(a); me.materials.append(a)
    else: me.materials.append(mat('ballw', (.82, .82, .8), .35, bump=(80, .08))); me.materials.append(mat('ballb', (.012, .012, .014), .35))
    return o

def gold(): return bpy.data.materials.get('gold') or mat('gold', (1.0, .62, .16), .2, 1.0)
def trophy(name='cup', s=1.0):
    """a generic gold winners' cup, ~42 cm"""
    e = link(bpy.data.objects.new(name, None)); G = gold(); K = bpy.data.materials.get('plinth') or mat('plinth', (.01, .04, .05), .15, coat=.6)
    a = lathe('b', [(0, 0), (.085, 0), (.085, .05), (.078, .055), (.0, .055)], K)
    b = lathe('c', [(0, .055), (.07, .055), (.066, .07), (.035, .085), (.022, .12), (.02, .16), (.032, .175), (.02, .19), (.03, .21), (.07, .24), (.095, .29), (.106, .36), (.112, .42), (.106, .42), (.1, .36), (.088, .295), (0, .25)], G)
    for o in (a, b): o.parent = e
    for sg in (-1, 1):
        c = bpy.data.curves.new('h', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .008; c.bevel_resolution = 4; sp = c.splines.new('NURBS'); pts = [(.1, .385), (.17, .41), (.19, .33), (.13, .27), (.07, .245)]
        sp.points.add(len(pts) - 1); sp.use_endpoint_u = True
        for p, (x, z) in zip(sp.points, pts): p.co = (sg * x, 0, z, 1)
        h = link(bpy.data.objects.new('handle', c)); c.materials.append(G); h.parent = e
    e.scale = (s,) * 3; return e
def crown(name='crown', r=.098):
    n = 80; G = gold(); vs, fs = [], []
    for i in range(n):
        a = 2 * math.pi * i / n; k = abs(((i / n * 8) % 1) - .5) * 2; top = .035 + .055 * k ** 1.2
        for rr, z in ((r, 0), (r * 1.02, .02), (r * (1.05 + .1 * k), top)): vs.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(n):
        j = (i + 1) % n
        for b in (0, 1): fs.append((3 * i + b, 3 * j + b, 3 * j + b + 1, 3 * i + b + 1))
    o = mesh(name, vs, fs, G, True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .005; s.offset = 1
    ruby = mat('ruby', (.6, .005, .02), .08, coat=1); red = [ruby, mat('emer', (.0, .3, .08), .08, coat=1)]
    for i in range(8):
        a = 2 * math.pi * i / 8; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0095, location=(r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), .02)); q = bpy.context.object; q.data.materials.append(red[i % 2]); q.data.shade_smooth(); q.parent = o
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.009, location=(r * 1.16 * math.cos(a), r * 1.16 * math.sin(a), .094)); q = bpy.context.object; q.data.materials.append(G); q.data.shade_smooth(); q.parent = o
    return o

def goal(y, z, w=5.2, h=2.2, d=1.4):
    m = mat('post', (.85, .85, .85), .3); e = []
    for x in (-w / 2, w / 2): o = lathe('post', [(.055, 0), (.055, h)], m); o.location = (x, y, z); e.append(o)
    o = lathe('bar', [(.055, -w / 2 - .055), (.055, w / 2 + .055)], m); o.rotation_euler = (0, math.pi / 2, 0); o.location = (0, y, z + h)
    nm = mat('net', (.8, .8, .8), .8)
    def sheet(P, nu, nv):
        vs = [P(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; ed = [(j * (nu + 1) + i, j * (nu + 1) + i + 1) for j in range(nv + 1) for i in range(nu)] + [(j * (nu + 1) + i, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu + 1)]
        me = bpy.data.meshes.new('net'); me.from_pydata([(v[0], v[1], v[2]) for v in vs], ed, []); o = link(bpy.data.objects.new('net', me)); me.materials.append(nm); return o
    ob = [sheet(lambda u, v: ((u - .5) * w, y + d * (.55 + .45 * (1 - v)) * 1.0, z + h * v), 40, 17), sheet(lambda u, v: ((u - .5) * w, y + d * .55 * v, z + h), 40, 6)]
    for s in (-1, 1): ob.append(sheet(lambda u, v, s=s: (s * w / 2, y + u * d * (.55 + .45 * (1 - v)), z + h * v), 9, 17))
    return ob
def net_solid(ob, keys=None):
    """turn net edges into thin tubes (after shape keys are added)"""
    for o in ob:
        s = o.modifiers.new('skin', 'NODES'); ng = bpy.data.node_groups.get('tube')
        if not ng:
            ng = bpy.data.node_groups.new('tube', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry')
            N = ng.nodes.new; i, u = N('NodeGroupInput'), N('NodeGroupOutput'); a, b, c, sm = N('GeometryNodeMeshToCurve'), N('GeometryNodeCurveToMesh'), N('GeometryNodeCurvePrimitiveCircle'), N('GeometryNodeSetMaterial')
            c.inputs['Resolution'].default_value = 3; c.inputs['Radius'].default_value = .0045; sm.inputs['Material'].default_value = bpy.data.materials['net']; L = ng.links.new
            L(i.outputs[0], a.inputs[0]); L(a.outputs[0], b.inputs[0]); L(c.outputs[0], b.inputs[1]); L(b.outputs[0], sm.inputs[0]); L(sm.outputs[0], u.inputs[0])
        s.node_group = ng

def text(s, loc, size=1, m=None, depth=.08, rot=(math.pi / 2, 0, 0), font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = depth; c.bevel_depth = .012 * size; c.bevel_resolution = 2; c.align_x = 'CENTER'
    if os.path.exists(font): c.font = bpy.data.fonts.load(font, check_existing=True)
    o = link(bpy.data.objects.new('text', c)); o.location = loc; o.rotation_euler = rot; c.materials.append(m or mat('tw', (.9, .9, .9), .35)); return o

def house(loc, rot=0, wall=(1, .82, .55), s=1.0, seed=0):
    e = link(bpy.data.objects.new('house', None)); w = texmat(f'wall{seed}', 'PaintedPlaster017', .5, tint=wall, bump=.8); W, D, H = 3.6, 2.6, 2.3
    r = texmat('tiles', 'RoofingTiles013A', .8, bump=1.5); wood = mat(f'shut{seed}', [(.02, .16, .3), (.03, .2, .1), (.3, .06, .03)][seed % 3], .5, bump=(20, .3)); dark = mat('dark', (.012, .01, .008), .9)
    P = [box('w', (0, 0, H / 2), (W, D, H), w, .02), box('plinth', (0, 0, .12), (W + .06, D + .06, .24), mat('pl', (.25, .1, .05), .9, bump=(12, .4)), .02)]
    P.append(mesh('gable', [(-W / 2, -D / 2, H), (-W / 2, D / 2, H), (-W / 2, 0, H + .8), (W / 2, -D / 2, H), (W / 2, D / 2, H), (W / 2, 0, H + .8)], [(0, 1, 2), (3, 5, 4)], w))
    for sg in (-1, 1):
        o = box('roof', (0, sg * (D / 4 + .1), H + .4), (W + .5, 1.78, .09), r, .02); o.rotation_euler.x = -sg * .55; P.append(o)
    P += [box('door', (-.55, -D / 2 - .005, 1.0), (.8, .05, 2.0), dark, 0), box('leaf', (-1.13, -D / 2 - .2, 1.0), (.42, .05, 1.96), wood), box('win', (.95, -D / 2 - .005, 1.35), (.7, .05, .8), dark, 0)]
    for sg in (-1, 1): P.append(box('sh', (.95 + sg * .53, -D / 2 - .05, 1.35), (.35, .04, .84), wood))
    P.append(box('step', (-.55, -D / 2 - .25, .08), (1.1, .5, .16), mat('st', (.4, .36, .3), .9, bump=(10, .4))))
    for o in P: o.parent = e
    e.location = loc; e.rotation_euler.z = rot; e.scale = (s,) * 3; return e

def tree(loc, h=3.2, seed=0, r=1.3):
    rnd = random.Random(seed); bark = mat('bark', (.13, .075, .04), .9, bump=(25, .7)); leaf = mat('leaf', (.05, .16, .02), .55); e = link(bpy.data.objects.new('tree', None))
    def limb(a, b, ra, rb):
        c = bpy.data.curves.new('l', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 3; sp = c.splines.new('POLY'); n = 6; sp.points.add(n)
        for i, p in enumerate(sp.points): t = i / n; q = a.lerp(b, t) + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * .05 * (0 < i < n); p.co = (*q, 1); p.radius = ra + (rb - ra) * t
        o = link(bpy.data.objects.new('l', c)); c.materials.append(bark); o.parent = e
    top = V((.1, 0, h * .62)); limb(V((0, 0, -.1)), top, .13, .09); vs, fs = [], []
    for k in range(9):
        a = k * 2.4; q = top + V((math.cos(a) * r * .6, math.sin(a) * r * .6, h * .12 + rnd.random() * h * .28)); limb(top - V((0, 0, .1)), q, .06, .015)
        for i in range(620):
            d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, .7))).normalized() * r * .55 * rnd.random() ** .33; c = q + d; u = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, .5))).normalized(); v = u.orthogonal().normalized(); s = rnd.uniform(.05, .09); j = len(vs)
            vs += [c - u * s, c + v * s * .4, c + u * s, c - v * s * .4]; fs.append((j, j + 1, j + 2, j + 3))
    o = mesh('leaves', vs, fs, leaf); o.parent = e; e.location = loc; return e

def confetti(n, cx, f0, f1, spread=(3, 2.5), top=4.5, z0=.3, seed=3, fall=1.3, fps=24):
    rnd = random.Random(seed); ms = [mat(f'cf{i}', c, .4) for i, c in enumerate([(.95, .6, .02), (.02, .4, .1), (.03, .12, .7), (.9, .9, .9)])]
    for i in range(n):
        s = .018; o = mesh('cf', [(-s, -s * 1.6, 0), (s, -s * 1.6, 0), (s, s * 1.6, .004), (-s, s * 1.6, .004)], [(0, 1, 2, 3)], ms[i % 4])
        x, y = cx[0] + rnd.uniform(-1, 1) * spread[0], cx[1] + rnd.uniform(-1, 1) * spread[1]; H = rnd.uniform(1.0, top + 1.5); v = fall * rnd.uniform(.7, 1.2); T = (f1 - f0) / fps
        for f, z in ((f0, z0 + H + (0)), (f1, z0 + H - v * T)): o.location = (x + rnd.uniform(-.2, .2), y, z); o.rotation_euler = [rnd.uniform(-1, 1) * 14 for _ in 'xyz']; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        linear(o)
def curves(o):
    ad = o.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    return [c for l in a.layers for st in l.strips for bag in st.channelbags if bag.slot_handle == ad.action_slot_handle for c in bag.fcurves]
def linear(o, kind='LINEAR'):
    for c in curves(o):
        for k in c.keyframe_points: k.interpolation = kind
