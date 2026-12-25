"""Lock clothes to the body: no cloth sim, volume-preserving skinning, wrinkles pinned to rest-pose coordinates."""
import bpy,env,os,numpy as np
env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('work/master_old.blend'))
bpy.data.objects.remove(bpy.data.objects['collider'])
G=('top','pants','ptop','ppants')
for c in('BATTER','PITCHER','BOWLER'):
    for o in bpy.data.collections[c].objects:
        if o.type!='MESH': continue
        for m in o.modifiers:
            if m.type=='ARMATURE': m.use_deform_preserve_volume=True
        mt=[m for m in o.data.materials if m]
        if not mt or mt[0].name.split('.')[0] not in G: continue
        for m in list(o.modifiers):
            if m.type in('CLOTH','SUBSURF'): o.modifiers.remove(m)
        me=o.data; a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a)
        at=me.attributes.new('restco','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',a)
        m=o.modifiers.new('fair','CORRECTIVE_SMOOTH'); m.iterations=6; m.factor=.5; m.smooth_type='LENGTH_WEIGHTED'; m.use_only_smooth=True
        m=o.modifiers.new('ss','SUBSURF'); m.levels=0; m.render_levels=1
        print('G',c,mt[0].name,[x.type for x in o.modifiers])
for m in bpy.data.materials:
    if m.name.split('.')[0] in G:
        nt=m.node_tree; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='restco'
        for l in list(nt.links):
            if l.from_node.type=='TEX_COORD': s=l.to_socket; nt.links.remove(l); nt.links.new(at.outputs['Vector'],s)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/master.blend'))
