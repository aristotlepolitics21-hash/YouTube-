import bpy,env,os,scene as S
env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('work/master.blend')); S.HAIRJ=.0065
b=bpy.data.objects['Human']; rig=b.parent if b.parent and b.parent.type=='ARMATURE' else [o for o in bpy.data.collections['BATTER'].objects if o.type=='ARMATURE'][0]
bpy.data.objects.remove(bpy.data.objects['hair']); o,_=S.hair(b,rig)
for c in list(o.users_collection): c.objects.unlink(o)
bpy.data.collections['BATTER'].objects.link(o); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/master.blend'))
