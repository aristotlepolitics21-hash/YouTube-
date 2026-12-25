"""Pitcher (or bowler with --bowl). Local frame: faces -Y toward the plate. Master slow-mo timeline, release at frame REL."""
import bpy,sys,os,math,numpy as np
from mathutils import Vector as V,Matrix
import char,scene as S
from scene import curve,rz,rx
REL=39; FPS=30; F0=-75; F1=165
BOWL='--bowl' in sys.argv
def t2(f): return (f-REL)/FPS
# seconds relative to release (5x slow motion)
PEL=curve([(-3.8,0,.25,.97,-88,2),(-3.0,0,.25,.985,-95,0),(-2.3,0,.2,.98,-108,-3),(-1.5,0,-.15,.93,-100,2),(-.85,.03,-.62,.86,-70,4),(-.4,.04,-.86,.83,-25,8),(0,.03,-1.0,.84,8,14),(.5,.0,-1.12,.86,26,24),(1.2,-.02,-1.2,.92,30,16),(4,-.02,-1.2,.95,22,8)])
CHS=curve([(-3.8,-88,4),(-3.0,-94,2),(-2.3,-108,0),(-1.5,-106,-2),(-.85,-98,-6),(-.4,-55,-8),(-.18,-22,2),(0,10,24),(.25,38,40),(.6,58,50),(1.2,56,34),(4,38,12)])
HEAD=curve([(-3.8,-18,4),(-1.5,-14,4),(-.4,-4,4),(0,8,12),(.5,8,12),(1.2,2,2),(4,0,0)])
LFT=curve([(-3.8,.0,-.05,0,-88,0),(-3.0,.0,-.05,0,-88,0),(-2.3,.02,.02,.62,-100,10),(-1.7,.05,-.35,.55,-90,10),(-1.0,.06,-1.15,.22,-50,-5),(-.62,.05,-1.52,0,-8,0),(4,.05,-1.52,0,-4,0)])
RFT=curve([(-3.8,0,.48,0,-90,0),(-.7,0,.46,0,-90,0),(-.35,.0,.40,.02,-55,35),(0,.0,.22,.05,-20,62),(.35,-.10,-.25,.34,-5,70),(.8,-.30,-1.0,.22,5,35),(1.3,-.34,-1.35,0,8,0),(4,-.34,-1.35,0,8,0)])
# right (ball) hand relative to chest frame centre, world axes ; glove hand
RH=curve([(-3.8,-.26,.18,1.22),(-2.3,-.22,.20,1.30),(-1.6,-.12,.32,1.10),(-1.1,-.02,.52,1.05),(-.75,-.03,.42,1.40),(-.42,-.16,-.12,1.62),(-.2,-.42,-.42,1.66),(0,-.40,-1.32,1.70),(.18,-.12,-1.78,1.30),(.45,.28,-1.72,.80),(.9,.34,-1.45,.72),(1.6,.10,-1.50,.98),(4,-.02,-1.45,1.05)] if not BOWL else
 [(-3.8,-.26,.18,1.22),(-2.3,-.22,.20,1.30),(-1.6,-.25,.45,.95),(-1.0,-.25,.38,.80),(-.6,-.28,.10,1.15),(-.3,-.26,-.40,1.80),(0,-.22,-1.05,2.02),(.2,-.10,-1.62,1.55),(.5,.22,-1.62,.80),(.9,.34,-1.45,.72),(1.6,.10,-1.5,.98),(4,-.02,-1.45,1.05)])
LH=curve([(-3.8,-.30,.08,1.22),(-2.3,-.26,.10,1.30),(-1.5,-.14,-.42,1.20),(-.85,-.05,-1.02,1.32),(-.45,.10,-1.18,1.30),(0,.26,-1.05,1.12),(.5,.32,-.95,1.0),(1.2,.28,-1.35,1.1),(4,.12,-1.48,1.08)])
def animate(rig):
    pbs=rig.pose.bones; R={b.name:b.matrix_local.copy() for b in rig.data.bones}; H={n:m.translation.copy() for n,m in R.items()}; upd=bpy.context.view_layer.update
    hid=[(m,m.show_viewport) for o in bpy.data.objects if o.type=='MESH' for m in o.modifiers]
    for m,_ in hid: m.show_viewport=False
    for p in pbs: p.rotation_mode='QUATERNION'
    def put(n,r,loc=None):
        M=(r@R[n].to_3x3()).to_4x4(); M.translation=loc if loc is not None else pbs[n].matrix.translation; pbs[n].matrix=M; upd()
    def aim(n,d,carry): D=(carry@R[n].to_3x3().col[1]).rotation_difference(d).to_matrix()@carry; put(n,D); return D
    L=lambda a,b:(H[a]-H[b]).length
    def ik(a,b,tgt,pole,la,lb,carry):
        s=pbs[a].matrix.translation.copy(); d=tgt-s; ln=min(d.length,(la+lb)*.995); d.normalize(); x=(la*la-lb*lb+ln*ln)/(2*ln); h=math.sqrt(max(la*la-x*x,0)); p=pole-d*pole.dot(d); p.normalize()
        e=s+d*x+p*h; D=aim(a,(e-s).normalized(),carry); return aim(b,(tgt-pbs[b].matrix.translation).normalized(),D)
    prev={}; balls=[]
    for f in range(F0,F1+1):
        t=t2(f); px,py,pz,yaw,ln=PEL(t); cy,cl=CHS(t); hy,hp=HEAD(t)
        put('pelvis',rz(yaw)@rx(ln),V((px,py,pz)))
        for i,n in enumerate(('spine_01','spine_02','spine_03')): w=(i+1)/3; put(n,rz(yaw+(cy-yaw)*w)@rx(ln+(cl-ln)*w))
        Dc=rz(cy)@rx(cl); put('neck_01',rz((cy+hy)/2)@rx((cl+hp)/2)); put('head',rz(hy)@rx(hp))
        for s,c in(('l',LFT(t)),('r',RFT(t))):
            x,y,z,fy,pt=c; Df=rz(fy)@rx(pt); an=V((x,y,H['foot_'+s].z+z)); 
            if s=='r' and pt>0 and z<.06: an=V((x,y,0))+rz(fy)@V((0,-.133,.014))+Df@V((0,.133,.062))
            ik('thigh_'+s,'calf_'+s,an,rz(fy)@V((0,-1,.15)),L('thigh_'+s,'calf_'+s),L('calf_'+s,'foot_'+s),rz(yaw+(fy-yaw)*.4)); put('foot_'+s,Df)
        for s,T in(('l',LH(t)),('r',RH(t))):
            tgt=V(T); cl_='clavicle_'+s; d0=Dc@(H['upperarm_'+s]-H[cl_]).normalized(); d1=(tgt-pbs[cl_].matrix.translation).normalized()
            Dcl=d0.rotation_difference(d0.lerp(d1,.25).normalized()).to_matrix()@Dc; put(cl_,Dcl); ua,la='upperarm_'+s,'lowerarm_'+s
            pole=(Dc@V((.5 if s=='l' else -1.0,.35,-.55 if s=='l' else (-.5 if t<-1 or t>.2 else .1))))
            Dl=ik(ua,la,tgt,pole,L(ua,la),L(la,'hand_'+s),Dcl)
            fl=0 if s=='l' else float(np.interp(t,[-.5,-.15,0,.2,1],[-35,-30,15,35,10])); ax=Dc@V((1,0,0)); Dh=Matrix.Rotation(math.radians(fl),3,ax)@Dl; put('hand_'+s,Dh)
            h=(H['middle_01_'+s]-H['hand_'+s]).normalized(); l=H['index_01_'+s]-H['pinky_01_'+s]; l=(l-h*l.dot(h)).normalized(); pm=(l.cross(h) if s=='r' else h.cross(l)).normalized()
            H1,PM,L1=Dh@h,Dh@pm,Dh@l; cax=H1.cross(PM)
            op=1 if t>.03 else 0
            for fn,c in(('index',(22,42,58)),('middle',(22,42,58)),('ring',(62,120,160)),('pinky',(66,125,165))):
                for i,a in enumerate(c): put(f'{fn}_0{i+1}_{s}',Matrix.Rotation(math.radians(a if s=='r' else 35+20*i),3,cax)@Dh)
            for i,dv in enumerate((PM*.75+L1*.55+H1*.45,PM*.45+H1*.8,H1*.95+PM*.05)): aim(f'thumb_0{i+1}_{s}',dv.normalized(),Dh)
            if s=='r': balls.append((f,pbs['hand_r'].matrix.translation+H1*.125+PM*.046))
        for p in pbs:
            q=p.rotation_quaternion.copy()
            if p.name in prev and prev[p.name].dot(q)<0: q=-q; p.rotation_quaternion=q
            prev[p.name]=q; p.keyframe_insert('rotation_quaternion',frame=f)
            if p.name=='pelvis': p.keyframe_insert('location',frame=f)
    for m,v in hid: m.show_viewport=v
    return balls
def capsule(a,b,r,n=12):
    d=(b-a); q=V((0,0,1)).rotation_difference(d.normalized()).to_matrix(); v=[];f=[]; pr=[(-r,.02*r),(-.7*r,.7*r),(0,r),(d.length,r),(d.length+.7*r,.7*r),(d.length+r,.02*r)]
    for z,rr in pr: v+=[a+q@V((rr*math.cos(2*math.pi*i/n),rr*math.sin(2*math.pi*i/n),z)) for i in range(n)]
    for j in range(5): f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    return v,f
def glove(rig):
    H=lambda n:rig.data.bones[n].head_local; w,m=H('hand_l'),H('middle_01_l'); h=(m-w).normalized(); l=(H('index_01_l')-H('pinky_01_l')); l=(l-h*l.dot(h)).normalized(); pm=h.cross(l)
    vs=[];fs=[]
    def add(a,b,r): v,f=capsule(a,b,r); k=len(vs); vs.extend(v); fs.extend([tuple(i+k for i in q) for q in f])
    for i in range(4): o=l*(-.055+.036*i); add(w+h*.05+o,w+h*.23+o*1.5+pm*.05,.026)
    add(w+h*.02+l*.05,w+h*.15+l*.14+pm*.06,.028); add(w-h*.01-l*.03,w-h*.01+l*.03,.045)
    for i in range(5): add(w+h*(.10+.022*i)+l*.06+pm*.03,w+h*(.10+.024*i)+l*.125+pm*.05,.013)
    mt=S.mat('leather',(.16,.055,.018),.5); S.bumps(mt,[(60,.4,.004)]); o=S.mesh('glove',vs,fs,mt); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.007; m=o.modifiers.new('s','SMOOTH'); m.iterations=6; m.factor=.6
    S.tobone(o,rig,'hand_l')
def cap(b,rig,col):
    sk=b.data.shape_keys.key_blocks; base=np.array([k.co for k in sk[0].data]); mix=base.copy()
    for k in sk[1:]: mix+=k.value*(np.array([q.co for q in k.data])-base)
    gi={b.vertex_groups[n].index for n in('body',)}; hz=rig.data.bones['head'].head_local.z; ids=[v.index for v in b.data.vertices if any(g.group in gi for g in v.groups) and mix[v.index][2]>hz]
    hd=mix[ids]; tz=hd[:,2].max(); band=hd[abs(hd[:,2]-(tz-.075))<.012]; hx=abs(band[:,0]).max()+.006; y0,y1=band[:,1].min()-.006,band[:,1].max()+.006; hy=(y1-y0)/2; c=V((0,(y0+y1)/2,tz-.078)); print('CAP',c,hx,hy)
    pr=S.mat('cap',col,.85,Specular_IOR_Level=.2); S.bumps(pr,[(700,.25,.0006)])
    U,W=48,12; v=[];f=[]
    for j in range(W+1):
        a=j/W*math.pi/2
        for i in range(U): p=2*math.pi*i/U; v.append(c+V((hx*math.cos(p)*math.cos(a)**.6,hy*math.sin(p)*math.cos(a)**.6,.096*math.sin(a))))
    for j in range(W): f+=[(j*U+i,j*U+(i+1)%U,(j+1)*U+(i+1)%U,(j+1)*U+i) for i in range(U)]
    o=S.mesh('cap',v,f,pr); S.tobone(o,rig,'head'); v=[];f=[]; n=24
    for j in range(7):
        for i in range(n+1): p=math.radians(200+140*i/n); k=j/6; e=.078*k*max(0,math.sin((i/n)*math.pi))**.5; v.append(c+V(((hx-.001)*math.cos(p),(hy-.001)*math.sin(p)-e,.004-.25*(e**1.5)*3*.3-.03*(math.cos(p))**2*k)))
    for j in range(6): f+=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for i in range(n)]
    o=S.mesh('brim',v,f,pr); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.004; S.tobone(o,rig,'head')
if __name__=='__main__':
    b,rig,parts=char.build(dict(gender=1.0,age=0.56,muscle=0.72,weight=0.5,proportions=0.75,height=0.72,race=dict(asian=.05,caucasian=.45,african=.5)),'middleage_african_male' if BOWL else 'young_african_male','eyebrow001'); 
    org,wh=(.80,.13,.015),(.72,.72,.70); base=wh if BOWL else org; trim=(.02,.05,.2) if BOWL else (.015,.015,.02)
    for k in('top','pants'):
        o=parts[k]
        for m in [m for m in o.modifiers if m.type=='SUBSURF']: o.modifiers.remove(m)
        m=o.modifiers.new('sub','SUBSURF'); m.levels=1; bpy.context.view_layer.objects.active=o
        with bpy.context.temp_override(object=o,active_object=o): bpy.ops.object.modifier_move_to_index(modifier='sub',index=0); bpy.ops.object.modifier_apply(modifier='sub')
    top=S.stripe_mat('ptop',base,trim,.85,[(5,.9,.05),(16,.7,.025),(900,.25,.0006)],.15); S.setmat(parts['top'],top)
    S.bone_attr(parts['top'],rig,[(f'upperarm_{s}',f'lowerarm_{s}',((1 if s=='l' else -1),0,1)) for s in 'lr']+[(f'lowerarm_{s}',f'hand_{s}',((1 if s=='l' else -1),0,1)) for s in 'lr'],('upperarm','lowerarm','hand'))
    pn=S.stripe_mat('ppants',(.66,.66,.66) if BOWL else (.62,.62,.63),trim if BOWL else org,.85,[(5,.9,.05),(16,.6,.02),(800,.2,.0005)],.15); S.setmat(parts['pants'],pn)
    S.bone_attr(parts['pants'],rig,[(f'thigh_{s}',f'calf_{s}',((1 if s=='l' else -1),0,0)) for s in 'lr']+[(f'calf_{s}',f'foot_{s}',((1 if s=='l' else -1),0,0)) for s in 'lr'],('thigh','calf','foot'))
    S.setmat(parts['shoes'],S.mat('pshoe',(.7,.7,.7) if BOWL else (.015,.015,.018),.45)); S.dress(b,rig,parts)
    for k in('top','pants'): parts[k].modifiers.new('ss','SUBSURF')
    if not BOWL: glove(rig)
    cap(b,rig,(.015,.05,.2) if BOWL else (.75,.12,.015))
    bl=animate(rig); import json; json.dump([(f,*p) for f,p in bl],open('work/hand_%s.json'%('bowl' if BOWL else 'pitch'),'w'))
    root=bpy.data.objects.new('PITCH_ROOT',None); bpy.context.scene.collection.objects.link(root); rig.parent=root
    for o in bpy.data.objects: 
        if o is not root: o.name='P_'+o.name
    out='work/bowler.blend' if BOWL else 'work/pitcher.blend'; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
    # quick look
    sc=bpy.context.scene; S.light((2.6,-4.2,3.4),(0,-.5,1.2),350,2,(1,.93,.85)); S.light((-2.5,2.4,3.6),(0,0,1.3),350,1,(.7,.8,1))
    w=bpy.data.worlds.new('w'); w.use_nodes=True; sc.world=w; w.node_tree.nodes['Background'].inputs[0].default_value=(.1,.13,.2,1)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.location=(-2.6,-6.2,1.5); cam.rotation_euler=(V((0,-.6,1.0))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=90
    sc.render.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=300,340
    for f in(-30,33,39,60): sc.frame_set(f); sc.render.filepath=os.path.abspath(f'work/pq/{f+100:04d}.png'); bpy.ops.render.render(write_still=True)
