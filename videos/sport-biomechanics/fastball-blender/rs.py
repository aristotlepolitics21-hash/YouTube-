"""python rs.py <shot> <width> <samples> <outdir> [t1,t2..|a:b:part/parts]"""
import sys,os,bpy,env,json,time,math,numpy as np
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as w2c
import shots
def setup():
    env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('work/master.blend'))
    for n in('ptop','ppants'):
        for m in bpy.data.materials:
            if m.name.split('.')[0]==n:
                bs=[x for x in m.node_tree.nodes if x.type=='BUMP']; bs[0].inputs['Strength'].default_value=.35; bs[1].inputs['Strength'].default_value=.25
    for o in bpy.data.objects:
        if o.name.startswith('FIELD'): o.data.energy*=.30
        if o.name.split('.')[0]=='hood':
            for v in o.data.vertices:
                if v.co.y>.085: v.co.y=.085+(v.co.y-.085)*.5
        if o.name.split('.')[0]=='dirt':
            m=min(v.co.z for v in o.data.vertices)
            for v in o.data.vertices:
                if v.co.z<=m+1e-5: v.co.z=-.024
    at=bpy.data.objects['bcrowd'].data.color_attributes['col']; q=np.empty(len(at.data)*4,np.float32); at.data.foreach_get('color',q); q=q.reshape(-1,4); q[:,:3]=q[:,:3]*.55+.02; at.data.foreach_set('color',q.ravel())
    sc=bpy.context.scene; cam=bpy.data.objects.new('shotcam',sc.camera.data.copy()); cam.data.animation_data_clear(); sc.collection.objects.link(cam); sc.camera=cam; cam.rotation_mode='QUATERNION'; return sc,cam
def conf(sc,cam,n):
    s=shots.S[n]
    for c in('ENVA','ENVB','BATTER','PITCHER','BOWLER','CRICKET'): bpy.data.collections[c].hide_render=c not in s['cols']
    bpy.data.collections['BALLS'].hide_render=False; bpy.data.collections['MARKS'].hide_render=False
    ck='CRICKET' in s['cols']
    for o in bpy.data.collections['ENVB'].objects:
        if o.name.split('.')[0] in('grass','disc','path','infield','foul','q','plate','dirt','rubber'): o.hide_render=ck
    cam.data.dof.aperture_fstop=s['fs']; cam.data.clip_start=.02; cam.data.clip_end=600; return s
def vis(sc,s,t):
    want={x.split('@')[0]:float(x.split('@')[1]) if '@' in x else -1 for x in s['show']}
    for o in list(bpy.data.collections['BALLS'].objects)+list(bpy.data.collections['MARKS'].objects)+[x for x in bpy.data.collections['CRICKET'].objects if x.name.startswith('CBALL')]:
        k=o.name.split('.')[0].replace('_seam',''); k='BALL' if k=='seam' else k; o.hide_render=not(k in want and t>=want[k])
def pose(sc,cam,n,s,t):
    f=s['tl'](t); i=math.floor(f); sc.frame_set(i,subframe=f-i); dg=bpy.context.evaluated_depsgraph_get()
    bp=lambda k:bpy.data.objects[k].evaluated_get(dg).matrix_world.translation.copy()
    if s['cam']: c=s['cam'](t)
    elif n=='s10c': b=bp('BALL'); k=(t-s['a']); c=[b.x-.42,b.y+.30-.10*k,b.z+.10,b.x+.02,b.y,b.z,62]
    else: b=bp('BALL'); k=(t-s['a']); c=[b.x-.20,b.y-.13+.03*k,b.z+.05,b.x,b.y,b.z,62]
    # fix camera and focus (motion blur comes from subjects, not camera moves)
    cam.location=c[:3]; cam.rotation_quaternion=(V(c[3:6])-V(c[:3])).to_track_quat('-Z','Y'); cam.data.lens=c[6]
    fo=bp(s['focus']) if isinstance(s['focus'],str) else V(s['focus']); d=(fo-V(c[:3])); fw=(V(c[3:6])-V(c[:3])).normalized(); cam.data.dof.focus_distance=max(.12,d.dot(fw))
    bpy.context.view_layer.update(); return bp
def proj(sc,cam,p): q=w2c(sc,cam,V(p)); return (round(q.x*1080,1),round((1-q.y)*1920,1))
if __name__=='__main__':
    n,w,smp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; sc,cam=setup()
    sc.render.resolution_x=w; sc.render.resolution_y=w*16//9; sc.cycles.samples=smp; sc.render.use_persistent_data=os.environ.get('PD')=='1'; os.makedirs(out,exist_ok=True)
    for n in n.split(','):
        s=conf(sc,cam,n); a,b=round(s['a']*30),round(s['b']*30); fr=[k for k in range(a,b) if (k-a)%s['step']==0]
        arg=sys.argv[5] if len(sys.argv)>5 else '0/1'
        if arg[0]=='@': fl,pt=arg[1:].split(':'); i,m=map(int,pt.split('/')); fr=json.load(open(fl)).get(n,[])[i::m]
        elif '/' in arg: i,m=map(int,arg.split('/')); fr=fr[i::m]
        else: fr=[round(float(x)*30) for x in arg.split(',')] if arg!='mid' else [round((a+b)/2)]
        for k in fr:
            p=os.path.abspath(f'{out}/{k:05d}.jpg') if w<400 else os.path.abspath(f'{out}/{k:05d}.png')
            if os.path.exists(p): continue
            t0=time.time(); vis(sc,s,k/30); pose(sc,cam,n,s,k/30); f=s['tl'](k/30); sp=min(1,abs(s['tl'](k/30+1/30)-f)); sc.render.use_motion_blur=bool(s['mb'] and f>4 and sp>.3 and n not in('s08','s10d','s01b')); sc.render.motion_blur_shutter=.45*sp
            sc.render.image_settings.file_format='JPEG' if w<400 else 'PNG'; sc.render.filepath=p; bpy.ops.render.render(write_still=True); print('T',n,k,round(time.time()-t0,1),flush=True)
