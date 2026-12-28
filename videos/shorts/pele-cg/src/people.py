"""Build realistic clothed humans with MPFB (MakeHuman, CC0 assets)."""
import os, bpy, bmesh, math, importlib, random
from mathutils import Vector as V
DATA = os.path.expanduser('~/.config/blender/5.3/extensions/.user/user_default/mpfb/data')

def services():
    import addon_utils
    addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
    H = importlib.import_module('bl_ext.user_default.mpfb.services.humanservice').HumanService
    T = importlib.import_module('bl_ext.user_default.mpfb.services.targetservice').TargetService
    return H, T

def fabric(name, col, trim=None, trim_z=(), stripes=None, rough=.8, number=None):
    """Knit fabric; trim: cuffs/collar colour by object-space mask baked to the colour attribute 'trim'."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes['Principled BSDF']; N = nt.nodes.new; L = nt.links.new
    p.inputs['Roughness'].default_value = rough
    p.inputs['Sheen Weight'].default_value = .25
    at = N('ShaderNodeAttribute'); at.attribute_name = 'cloth'
    L(at.outputs['Color'], p.inputs['Base Color'])
    tc = N('ShaderNodeTexCoord'); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 7; no.inputs['Detail'].default_value = 3
    no.inputs['Distortion'].default_value = 1.2
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, .55)
    L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], no.inputs['Vector'])
    b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = .02
    L(no.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    return m

def paint(o, fn):
    """per-corner colours from a function of rest-space world coordinate"""
    me = o.data
    a = me.color_attributes.get('cloth') or me.color_attributes.new('cloth', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices:
        c = fn(o.matrix_world @ v.co); a.data[v.index].color = (*c, 1)

def cut(o, keep):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(o.matrix_world @ v.co)], context='VERTS')
    bm.to_mesh(o.data); bm.free()

def from_body(body, name, keep, thick):
    """garment made of the body's own faces, so it deforms exactly with the body"""
    o = body.copy(); o.data = body.data.copy(); o.name = name
    bpy.context.collection.objects.link(o)
    if o.data.shape_keys:
        bpy.context.view_layer.objects.active = o
        o.shape_key_clear()
    for m in list(o.modifiers):
        if m.type not in ('ARMATURE',): o.modifiers.remove(m)
    bgi = o.vertex_groups['body'].index
    ok = {v.index for v in o.data.vertices if any(g.group == bgi for g in v.groups)}
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in ok or not keep(o.matrix_world @ v.co)], context='VERTS')
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * thick / o.scale.x
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear()
    s = o.modifiers.new('sub', 'SUBSURF'); s.levels = 1; s.render_levels = 1
    return o

def human(name, macro, skin, hair='short02', hair_col=(.012, .009, .007), brow='eyebrow001', height=1.75,
          targets=(), rig='default', outfit=None, smile=.0, sub=1):
    H, T = services()
    md = T.get_default_macro_info_dict()
    race = macro.pop('race', None)
    md.update(macro)
    if race: md['race'] = race
    body = H.create_human(macro_detail_dict=md, scale=.1)
    body.name = name
    for t, w in targets:
        T.load_target(body, T.target_full_path(t), weight=w, name=t)
    # bake shape keys so later garment extraction and rest poses are simple
    bpy.context.view_layer.update()
    arm = H.add_builtin_rig(body, rig, import_weights=True); arm.name = name + '_rig'
    H.set_character_skin(f'{DATA}/skins/{skin}', body, skin_type='ENHANCED_SSS', material_instances=False)
    def add(rel, kind, sub=1, mat='MAKESKIN'):
        return H.add_mhclo_asset(f'{DATA}/{rel}', body, asset_type=kind, subdiv_levels=sub, material_type=mat)
    parts = {}
    parts['eyes'] = add('eyes/high-poly/high-poly.mhclo', 'Eyes', 0)
    parts['brows'] = add(f'eyebrows/{brow}/{brow}.mhclo', 'Eyebrows', 0)
    parts['lashes'] = add('eyelashes/eyelashes02/eyelashes02.mhclo', 'Eyelashes', 0)
    parts['teeth'] = add('teeth/teeth_base/teeth_base.mhclo', 'Teeth', 0)
    if hair:
        parts['hair'] = add(f'hair/{hair}/{hair}.mhclo', 'Hair', 0)
    return arm, body, parts, add

# ------------------------------------------------------------------ football kit etc.
def bake_keys(o):
    if o.data.shape_keys:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.ops.object.shape_key_remove(all=True, apply_mix=True)

def bisect(o, co, no, clear_outer=True):
    """drop everything on the +no side of the plane, with a clean edge"""
    bm = bmesh.new(); bm.from_mesh(o.data); mi = o.matrix_world.inverted()
    n = (mi.to_3x3() @ V(no)).normalized()
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=mi @ V(co), plane_no=n, clear_outer=clear_outer)
    bm.to_mesh(o.data); bm.free()

def densify(o, n=1):
    """apply subdivision so painted trims have clean edges"""
    for m in list(o.modifiers):
        if m.type == 'SUBSURF': o.modifiers.remove(m)
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('d', 'SUBSURF'); m.levels = n
    while o.modifiers[0].name != m.name: bpy.ops.object.modifier_move_up(modifier=m.name)
    bpy.ops.object.modifier_apply(modifier=m.name)

def boundary(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    r = [o.matrix_world @ v.co for v in bm.verts if any(e.is_boundary for e in v.link_edges)]
    bm.free(); return r

def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0

def bone(arm, n, tail=False):
    b = arm.data.bones[n]; return arm.matrix_world @ (b.tail_local if tail else b.head_local)

def shirt(arm, add, col, trim, num=None, num_col=(.02, .12, .04)):
    from mathutils.kdtree import KDTree
    o = add('clothes/toigo_basic_tucked_t-shirt/toigo_basic_tucked_t-shirt.mhclo', 'Clothes', 0)
    densify(o, 2)
    bd = [p for p in boundary(o) if p.z > bone(arm, 'spine03').z]
    kd = KDTree(len(bd)); [kd.insert(p, i) for i, p in enumerate(bd)]; kd.balance()
    H = bone(arm, 'spine01').z - bone(arm, 'root').z
    w = H * .038
    paint(o, lambda p: trim if kd.find(p)[2] < w else col)
    m = fabric(o.name, col); setmat(o, m)
    if num:
        me = o.data; uv = me.uv_layers.new(name='num'); s = H * .72
        top = bone(arm, 'spine01').z
        for f in me.polygons:   # front or back is chosen per face, so no face stretches across the number
            back = (o.matrix_world @ f.center).y > bone(arm, 'spine02').y - .02; k = s if back else s * .55; zc = top - H * (.27 if back else .25)
            for li in f.loop_indices:
                p = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (min(max((p.x if not back else -p.x) / k + .5, 0), 1), min(max((p.z - zc) / k + .5, 0), 1))
        nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
        im = N('ShaderNodeTexImage'); im.image = number_img(num); im.extension = 'EXTEND'
        u = N('ShaderNodeUVMap'); u.uv_map = 'num'; L(u.outputs[0], im.inputs[0])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'
        p = nt.nodes['Principled BSDF']; src = p.inputs['Base Color'].links[0].from_socket
        L(im.outputs['Color'], mx.inputs['Factor']); L(src, mx.inputs['A']); mx.inputs['B'].default_value = (*num_col, 1)
        L(mx.outputs['Result'], p.inputs['Base Color'])
    return o

def number_img(n):
    from PIL import Image, ImageDraw, ImageFont
    f = f'/root/work/num_{n}.png'
    im = Image.new('L', (512, 512), 0); d = ImageDraw.Draw(im)
    fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 330)
    d.text((256, 256), str(n), 255, font=fo, anchor='mm'); im.save(f)
    i = bpy.data.images.load(f, check_existing=True); i.colorspace_settings.name = 'Non-Color'; i.pack(); return i

def trousers(arm, add, col, stripe=None, shorts=True, len_=.45):
    o = add('clothes/toigo_wool_pants/toigo_wool_pants.mhclo', 'Clothes', 0)
    hip, knee = bone(arm, 'upperleg01.L'), bone(arm, 'lowerleg01.L')
    if shorts:
        z = hip.z + (knee.z - hip.z) * len_ * 1.5
        densify(o, 1)
        bisect(o, (0, 0, z), (0, 0, -1))
        me = o.data
        zt = hip.z - (hip.z - z) * .12
        for v in me.vertices:   # loosen the legs towards the hem
            p = o.matrix_world @ v.co
            if p.z < zt:
                t = min((zt - p.z) / (zt - z), 1); s = 1 if p.x > 0 else -1
                cx = hip.x + (knee.x - hip.x) * (hip.z - p.z) / (hip.z - knee.z)
                k = 1 + .17 * t
                x = abs(p.x); x = max(cx + (x - cx) * k, .004)
                cy = hip.y - .01
                p = V((s * x, cy + (p.y - cy) * k, p.z)); v.co = o.matrix_world.inverted() @ p
        densify(o, 1)
    xo = max(abs((o.matrix_world @ v.co).x) for v in o.data.vertices)
    def f(p):
        if stripe:
            cx = hip.x + (knee.x - hip.x) * max(0, hip.z - p.z) / (hip.z - knee.z)
            if abs(p.y - hip.y) < .014 and abs(p.x) > cx: return stripe
        return col
    paint(o, f); setmat(o, fabric(o.name, col)); 
    s = o.modifiers.new('thick', 'SOLIDIFY'); s.thickness = .004; s.offset = 0
    return o

def socks(arm, body, col=(.8, .8, .78), bands=None):
    kn, an = bone(arm, 'lowerleg01.L').z, bone(arm, 'foot.L').z
    top = an + (kn - an) * .80
    o = from_body(body, body.name + '.socks', lambda p: p.z < top + .06 and p.z > an - .03, .006)
    bisect(o, (0, 0, top), (0, 0, 1))
    densify(o, 1)
    def f(p):
        if bands:
            h = (top - p.z)
            for a, b, c in bands:
                if a <= h < b: return c
        return col
    paint(o, f); setmat(o, fabric(o.name, col)); return o

def boots(arm, add, col=(.012, .012, .013), sole=(.35, .33, .3), sock=(.8, .8, .78)):
    o = add('clothes/shoes05/shoes05.mhclo', 'Clothes', 0); densify(o, 1)
    an = bone(arm, 'foot.L').z; lo = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    paint(o, lambda p: sock if p.z > an + .012 else (sole if p.z < lo + .014 else col))
    setmat(o, fabric(o.name, col, rough=.38)); return o

def unhide(body):
    for m in list(body.modifiers):
        if m.type == 'MASK' and m.name.startswith('Delete') and 'shoes' not in m.name and 'shirt' not in m.name: body.modifiers.remove(m)

EXPR = dict(smile='mouth-corner-puller', open='mouth-open', browup_l='eyebrows-left-up', browup_r='eyebrows-right-up',
            blink_l='eye-left-closure', blink_r='eye-right-closure', part='mouth-parling', upper='mouth-upward-retraction', browdn_l='eyebrows-left-down', browdn_r='eyebrows-right-down')
def expressions(body, race='african'):
    import glob
    H, T = services()
    root = glob.glob(os.path.expanduser('~/.config/blender/5.3/extensions/user_default/mpfb/data/targets/expression/units/'))[0]
    for k, f in EXPR.items(): T.load_target(body, f'{root}{race}/{f}.target.gz', weight=0, name=k)

def tuck(body, garments, near=.03):
    """mask skin that is safely covered by cloth so it can never poke through"""
    from mathutils.kdtree import KDTree
    keep = set()
    for g in garments:
        P = [g.matrix_world @ v.co for v in g.data.vertices]; k = KDTree(len(P)); [k.insert(p, i) for i, p in enumerate(P)]; k.balance()
        E = boundary(g); e = KDTree(len(E)); [e.insert(p, i) for i, p in enumerate(E)]; e.balance()
        for v in body.data.vertices:
            p = body.matrix_world @ v.co
            if k.find(p)[2] < near and e.find(p)[2] > .035: keep.add(v.index)
    g = body.vertex_groups.new(name='covered'); g.add(list(keep), 1, 'REPLACE')
    m = body.modifiers.new('covered', 'MASK'); m.vertex_group = 'covered'; m.invert_vertex_group = True
