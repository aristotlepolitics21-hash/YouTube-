import sys,bpy,os,env,time
fr,w,s,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[5] if len(sys.argv)>5 else 'work/scene.blend')); sc=bpy.context.scene
sc.render.resolution_x=w; sc.render.resolution_y=w*16//9; sc.cycles.samples=s; os.makedirs(out,exist_ok=True)
if len(sys.argv)>6:
    from mathutils import Vector as V
    v=list(map(float,sys.argv[6].split(','))); c=sc.camera.copy(); c.data=sc.camera.data.copy(); c.animation_data_clear(); c.data.animation_data_clear(); sc.collection.objects.link(c); c.rotation_mode='QUATERNION'; c.location=v[:3]; c.rotation_quaternion=(V(v[3:6])-V(v[:3])).to_track_quat('-Z','Y'); c.data.lens=v[6]; c.data.dof.use_dof=False; sc.camera=c
for f in map(int,fr.split(',')):
    p=os.path.abspath(f'{out}/{f:04d}.png')
    if os.path.exists(p): continue
    t=time.time(); sc.frame_set(f); sc.render.use_motion_blur=f>3; sc.render.filepath=p; bpy.ops.render.render(write_still=True); print('T',f,round(time.time()-t,1),flush=True)
