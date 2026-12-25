
import sys,os,bpy,env,scene as S
src,dst=sys.argv[1:3]; env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
b=bpy.data.objects['Human']; rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
o=bpy.data.objects['hair']; bpy.data.objects.remove(o); S.hair(b,rig)
sk=b.data.shape_keys.key_blocks; g=b.vertex_groups['visible']; bd=b.vertex_groups['body'].index
g.add([v.index for v in b.data.vertices if v.co.z>1.36 and abs(v.co.x)<.13 and any(x.group==bd for x in v.groups)],1,'REPLACE')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst))
from mathutils import Vector as V
sc=bpy.context.scene; cam=sc.camera
CM=S.curve([(0,1.10,-1.62,1.52,.0,-.05,1.60),(1.35,1.04,-1.58,1.51,.0,-.05,1.60),(2.4,1.80,-3.45,1.20,.02,-.15,1.16),(3.35,1.78,-3.40,1.15,.10,-.2,1.12),(3.75,1.76,-3.25,1.17,.14,-.15,1.16),(4.9,1.62,-1.95,1.50,.13,-.05,1.52),(5.5,1.60,-1.88,1.50,.13,-.05,1.54)])
for f in range(1,S.N+1):
    c=CM((f-1)/S.FPS); cam.location=c[:3]; cam.rotation_quaternion=(V(c[3:])-V(c[:3])).to_track_quat('-Z','Y'); cam.data.dof.focus_distance=(V((.05,-.12,1.6))-V(c[:3])).length
    cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f); cam.data.dof.keyframe_insert('focus_distance',frame=f)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst))
