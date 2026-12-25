import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
import env
UD=open('ud.txt').read().strip()
def build(macro=None,skin='young_asian_male',brow='eyebrow009'):
    env.init()
    from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
    m=T.get_default_macro_info_dict()
    m.update(gender=1.0,age=0.5,muscle=0.68,weight=0.45,proportions=0.8,height=0.62)
    m['race']=dict(asian=0.45,caucasian=0.55,african=0.0)
    if macro: m.update(macro)
    b=H.create_human(macro_detail_dict=m)
    # stylise: larger eyes, softer face, slightly bigger head
    root=os.path.join(os.path.dirname(sys.modules[H.__module__].__file__),'..','data','targets')
    for frag,w in [('eyes/l-eye-scale-incr',.8),('eyes/r-eye-scale-incr',.8),('head/head-scale-depth-incr',.15),
                   ('head/head-scale-horiz-incr',.25),('head/head-scale-vert-incr',.1),('nose/nose-scale-horiz-decr',.25),
                   ('chin/chin-width-decr',.2)]:
        p=os.path.join(root,frag+'.target.gz')
        if os.path.exists(p): T.load_target(b,p,weight=w)
        else: print('MISSING',frag)
    rig=H.add_builtin_rig(b,'game_engine')
    H.set_character_skin(f'{UD}/skins/{skin}/{skin}.mhmat',b,skin_type='ENHANCED_SSS')
    parts={}
    def add(k,path,t):
        o=H.add_mhclo_asset(f'{UD}/{path}',b,asset_type=t,subdiv_levels=1); parts[k]=o; return o
    add('eyes','eyes/high-poly/high-poly.mhclo','Eyes')
    add('brows',f'eyebrows/{brow}/{brow}.mhclo','Eyebrows')
    add('lashes','eyelashes/eyelashes02/eyelashes02.mhclo','Eyelashes')
    add('teeth','teeth/teeth_base/teeth_base.mhclo','Teeth')
    add('top','clothes/toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo','Clothes')
    add('pants','clothes/toigo_wool_pants/toigo_wool_pants.mhclo','Clothes')
    add('shoes','clothes/shoes05/shoes05.mhclo','Clothes')
    return b,rig,parts
if __name__=='__main__':
    b,rig,parts=build()
    print('BODY',len(b.data.vertices),[m.name+':'+m.type for m in b.modifiers], tuple(b.dimensions))
    for k,o in parts.items(): print(k,len(o.data.vertices),[m.name+':'+m.type for m in o.modifiers],[x.name for x in o.data.materials])
    print([g.name for g in b.vertex_groups if any(s in g.name.lower() for s in('scalp','hair','head','ear'))])
    for n in ['pelvis','spine_01','head','upperarm_l','hand_l','middle_01_l','thigh_l','calf_l','foot_l','ball_l']:
        q=rig.data.bones[n]; print(n,[round(x,3) for x in q.head_local],[round(x,3) for x in q.tail_local])
    print([k.name+':%.2f'%k.value for k in b.data.shape_keys.key_blocks])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/char.blend'))
    s=bpy.context.scene
    def cam(loc,tgt,lens):
        c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location=loc
        c.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; return c
    for loc,e,sz in [((1.5,-2.5,3),150,1.5),((-2,-1.5,2),50,2),((0.5,2,2.5),150,1)]:
        l=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA')); l.data.energy=e; l.data.size=sz; l.location=loc
        l.rotation_euler=(Vector((0,0,1.4))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(l)
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.15,.2,.3,1)
    s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True
    s.view_settings.view_transform='AgX'
    for n,l,t,le,r in [('face',(.35,-1.0,1.72),(0,0,1.64),70,(480,560)),('full',(.8,-4,1.3),(0,0,.92),50,(400,700))]:
        s.camera=cam(l,t,le); s.render.resolution_x,s.render.resolution_y=r; s.render.filepath=os.path.abspath(f'work/{n}.png'); bpy.ops.render.render(write_still=True)
