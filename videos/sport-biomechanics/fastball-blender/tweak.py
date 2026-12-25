import bpy,env,os
env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('work/master.blend'))
for c in('BATTER','PITCHER','BOWLER'):
    for o in bpy.data.collections[c].objects:
        if o.type!='MESH' or 'restco' not in o.data.attributes: continue
        n=o.data.materials[0].name.split('.')[0]; m=o.modifiers['fair']
        m.iterations=2 if 'pants' in n else 6
        if 'top' in n: # body skin under the shirt must never show: hide torso and arm skin beneath it
            bd=[x for x in bpy.data.collections[c].objects if x.type=='MESH' and 'vis' in x.modifiers][0]
            print('VIS',c,bd.modifiers['vis'].vertex_group,bd.modifiers['vis'].invert_vertex_group)
for m in bpy.data.objects['Human'].modifiers: print('MOD',m.name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/master.blend'))
