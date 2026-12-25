import bpy,env,os,numpy as np
env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('work/master.blend'))
for c in('BATTER','PITCHER','BOWLER'):
    g={o.data.materials[0].name.split('.')[0].lstrip('p') if o.data.materials[0].name.startswith('pt') or o.data.materials[0].name.startswith('pp') else o.data.materials[0].name:o for o in bpy.data.collections[c].objects if o.type=='MESH' and 'restco' in o.data.attributes and 'vis' not in o.modifiers}
    t=[o for k,o in g.items() if 'top' in k][0]; p=[o for k,o in g.items() if 'ants' in k][0]
    hem=min(v.co.z for v in t.data.vertices if abs(v.co.x)<.25); z=hem+.045; vg=p.vertex_groups.new(name='showp'); ids=[v.index for v in p.data.vertices if v.co.z<z]; vg.add(ids,1,'REPLACE')
    m=p.modifiers.new('hemmask','MASK'); m.vertex_group='showp'; print('HEM',c,round(hem,3),round(max(v.co.z for v in p.data.vertices),3),len(p.data.vertices)-len(ids))
    # keep mask after armature/smooth but before subdivision
    with bpy.context.temp_override(object=p,active_object=p): bpy.ops.object.modifier_move_to_index(modifier='hemmask',index=len(p.modifiers)-2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/master.blend'))
