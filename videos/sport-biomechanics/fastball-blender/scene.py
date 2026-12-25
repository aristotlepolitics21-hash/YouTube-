import bpy, math, os, sys, random
import numpy as np
from scipy.interpolate import PchipInterpolator as P
from scipy.spatial import cKDTree
from mathutils import Vector as V, Matrix, Quaternion as Q
import char
FPS=30; DUR=5.5; N=int(FPS*DUR)
rng=np.random.default_rng(4)
Z=V((0,0,1))
# ---------- materials
def mat(name,col,rough=.6,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def nd(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,v in k.items():
        if a in n.inputs: n.inputs[a].default_value=v
        else: setattr(n,a,v)
    return n
def lk(m,a,b): m.node_tree.links.new(a,b)
def bumps(m,layers):
    """layers: (scale, strength, distance)"""
    prev=None; co=nd(m,'ShaderNodeTexCoord')
    for s,st,d in layers:
        n=nd(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=3
        lk(m,co.outputs['Object'],n.inputs['Vector'])
        b=nd(m,'ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=d
        lk(m,n.outputs[0],b.inputs['Height'])
        if prev: lk(m,prev.outputs[0],b.inputs['Normal'])
        prev=b
    lk(m,prev.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Normal'])
def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m)
def stripe_mat(name,base,trim,rough,layers,sheen=.4):
    m=mat(name,base,rough,Sheen_Weight=sheen,Specular_IOR_Level=.18); bumps(m,layers); b=m.node_tree.nodes['Principled BSDF']
    a=nd(m,'ShaderNodeAttribute',attribute_name='stripe')
    r=nd(m,'ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
    seq=[(0,trim),(.30,base),(.42,(.8,.8,.8)),(.54,base)]
    e[0].position=0; e[0].color=(*trim,1); e[1].position=seq[1][0]; e[1].color=(*base,1)
    for p,c in seq[2:]: x=e.new(p); x.color=(*c,1)
    lk(m,a.outputs['Fac'],r.inputs[0]); lk(m,r.outputs[0],b.inputs['Base Color']); return m
def mesh(name,v,f,m,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],f); me.update()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def lathe(name,prof,m,seg=48):
    v=[];f=[]
    for z,r in prof:
        for i in range(seg): a=2*math.pi*i/seg; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(seg): k=(i+1)%seg; f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    return mesh(name,v,f,m)
# ---------- character dressing
def bone_attr(o,rig,pairs,limb):
    """stripe = distance (scaled) from the outer seam line running along the bones"""
    pts=np.array([v.co for v in o.data.vertices]); best=np.full(len(pts),9.)
    for a,b,out in pairs:
        A=np.array(rig.data.bones[a].head_local); B=np.array(rig.data.bones[b].head_local); d=B-A; L=np.linalg.norm(d); d/=L
        t=(pts-A)@d; rad=pts-A-np.outer(t,d); o0=np.array(out,float); o0-=d*(o0@d); o0/=np.linalg.norm(o0)
        s=np.cross(d,o0); ang=np.abs(np.arctan2(rad@s,rad@o0)); r=np.linalg.norm(rad,axis=1)
        dist=ang*r/ .040; ok=(t>-.04)&(t<L+.09)&(r<.16); best=np.where(ok,np.minimum(best,dist),best)
    if limb:
        names={g.index for g in o.vertex_groups if g.name.startswith(limb)}
        w=np.array([sum(g.weight for g in v.groups if g.group in names) for v in o.data.vertices]); best=np.where(w>.35,best,9)
    at=o.data.attributes.new('stripe','FLOAT','POINT'); at.data.foreach_set('value',best.astype(np.float32))
HAIRJ=.0025
def hair(b,rig):
    dg=bpy.context.evaluated_depsgraph_get(); ev=b.evaluated_get(dg)
    co=np.empty(len(b.data.vertices)*3); sk=b.data.shape_keys
    # mix shape keys by hand (rest pose, no armature)
    base=np.array([k.co for k in sk.key_blocks[0].data]); mix=base.copy()
    for k in sk.key_blocks[1:]:
        if k.value: mix+=k.value*(np.array([q.co for q in k.data])-base)
    gi=b.vertex_groups['scalp'].index; scalp={v.index for v in b.data.vertices if any(g.group==gi and g.weight>.5 for g in v.groups)}
    hd=np.array(rig.data.bones['head'].tail_local); tris=[]
    earI=[v.index for v in b.data.vertices if any(g.group==b.vertex_groups['ears'].index and g.weight>.5 for g in v.groups)]
    ear=mix[earI]; ex,ey,ez=np.abs(ear[:,0]).max(),ear[:,1].mean(),ear[:,2]; eT,eB=ez.max(),ez.min(); earset=set(earI)
    zt=max(mix[i][2] for i in scalp); front=min(mix[i][1] for i in scalp)
    print('EAR',ey.round(3),eB.round(3),eT.round(3),'top',zt.round(3),front.round(3))
    body={v.index for v in b.data.vertices if any(g.group==b.vertex_groups['head'].index and g.weight>.5 for g in v.groups)}
    def inhair(p):
        x,y,z=p
        if z>zt+.03 or y>.09: return False
        fr=(ey-y)/(ey-front)                # 0 at ear .. 1 at hairline front
        if fr<0: lim=eT-.012-min(1,-fr*1.4)*.062
        elif fr<.45: lim=eT-.022 if fr<.22 else eT+.012
        else: lim=eT+.012+(fr-.45)/.55*(zt-eT-.012)*.52+.004*(abs(x)/.07)**2
        return z>lim
    bodyv={v.index for v in b.data.vertices if any(g.group==b.vertex_groups['body'].index for g in v.groups)}
    for p in b.data.polygons:
        vs=list(p.vertices)
        if not all(i in bodyv and i not in earset for i in vs): continue
        if any(inhair(mix[i]) for i in vs):
            for i in range(1,len(vs)-1): tris.append((vs[0],vs[i],vs[i+1]))
    T=mix[np.array(tris)]; cr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(cr,axis=1); nrm=cr/ar[:,None]
    lo,hi=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); print('SCALP',len(tris),lo.round(3),hi.round(3))
    c=np.array([0,(lo[1]+hi[1])/2,hi[2]-.095])
    if ((T.mean(1)-c)*nrm).sum(1).mean()<0: nrm=-nrm
    n=80000; ti=rng.choice(len(T),n,p=ar/ar.sum()); u=rng.random((n,2)); fl=u.sum(1)>1; u[fl]=1-u[fl]
    root=T[ti,0]+u[:,:1]*(T[ti,1]-T[ti,0])+u[:,1:]*(T[ti,2]-T[ti,0])
    ok=np.array([inhair(p+np.array([0,0,j])) for p,j in zip(root,rng.normal(0,HAIRJ,n))]); root=root[ok]; n=len(root); print('SCALPROOTS',n)
    d=root-c; nn=d/np.linalg.norm(d,axis=1)[:,None]
    fy=(root[:,1]-lo[1])/(hi[1]-lo[1])            # 0 forehead .. 1 back
    top=np.clip((nn[:,2]-.38)/.34,0,1); top=top*top*(3-2*top)
    fq=np.clip((-.105-root[:,1])/.02,0,1)*np.clip((.066-np.abs(root[:,0]))/.018,0,1); top=np.maximum(top,fq)
    ln=.016+top*(.092*np.clip(1.15-fy,.36,1.0))
    ln*=1-.72*np.clip(np.abs(root[:,0])/.078,0,1)**2*top
    lift=rng.uniform(.5,1.5,n)
    ln*=rng.uniform(.8,1.08,n)
    back=np.array([0,1,0.]); up=np.array([0,0,1.])
    side=np.sign(root[:,0])[:,None]
    nx=nn*np.array([.35,1,1]); nt=np.where(top[:,None]>.4,nx,nn); d0=nt*(.22+.55*top[:,None])+up*(.55*top[:,None])+back*(.9*(1-top[:,None]))-up*(.55*(1-top[:,None]))+up*(.55*fq)[:,None]-nn*(.35*fq)[:,None]
    d1=back*1.25+nt*.10+up*(-.45*fy-.12)[:,None]-up*(.5*(1-top))[:,None]+np.array([.55,0,0])*top[:,None]
    K=9; pts=np.empty((n,K,3)); pts[:,0]=root-nn*.002; cur=pts[:,0].copy()
    for k in range(1,K):
        t=(k-.5)/(K-1); w=t**.55; D=d0*(1-w)+d1*w; D/=np.linalg.norm(D,axis=1)[:,None]; cur=cur+D*(ln/(K-1))[:,None]; pts[:,k]=cur
    # clumps
    for nc,st in((420,.78),(4200,.5)):
        g=rng.choice(n,nc,replace=False); _,ix=cKDTree(root[g]).query(root); tgt=pts[g[ix]]
        w=(np.linspace(0,1,K)**1.3*st)[None,:,None]*(.35+.65*top)[:,None,None]; pts=pts*(1-w)+tgt*w
    pts[:,1:]+=np.cumsum(rng.normal(0,.0005,(n,K-1,3)),axis=1)
    # keep strands on or above the skin
    sm=T[rng.choice(len(T),60000,p=ar/ar.sum())]; bw=rng.dirichlet((1,1,1),60000)[:,:,None]; surf=(sm*bw).sum(1)
    sn=np.cross(sm[:,1]-sm[:,0],sm[:,2]-sm[:,0]); sn/=np.linalg.norm(sn,axis=1)[:,None]; sn*=np.sign(((surf-c)*sn).sum(1))[:,None]; kt=cKDTree(surf)
    for k in range(1,K):
        for _ in range(2):
            _,ix=kt.query(pts[:,k],k=4); N_=sn[ix].mean(1); N_/=np.linalg.norm(N_,axis=1)[:,None]; off=((pts[:,k]-surf[ix].mean(1))*N_).sum(1)
            need=(.0012+.0035*k/K)*lift; pts[:,k]+=N_*np.clip(need-off,0,None)[:,None]
    dd=pts-c; 
    cv=bpy.data.hair_curves.new('hair'); cv.add_curves([K]*n); cv.position_data.foreach_set('vector',pts.astype(np.float32).ravel())
    r=np.tile(np.linspace(.00022,.00005,K),n).astype(np.float32)*1.25
    at=cv.attributes.get('radius') or cv.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',r)
    o=bpy.data.objects.new('hair',cv); bpy.context.scene.collection.objects.link(o)
    m=bpy.data.materials.new('hair'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    h=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; h.inputs['Color'].default_value=(.014,.011,.010,1)
    h.inputs['Roughness'].default_value=.32; h.inputs['Radial Roughness'].default_value=.45
    ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(h.outputs[0],ou.inputs[0]); cv.materials.append(m)
    tobone(o,rig,'head'); return o,scalp
def tobone(o,rig,bone):
    """bind to a bone at rest, keeping position"""
    o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone; pb=rig.data.bones[bone]
    o.matrix_parent_inverse=(rig.matrix_world@pb.matrix_local@Matrix.Translation((0,pb.length,0))).inverted()
def dress(b,rig,parts):
    # remove skin hidden by clothes so nothing pokes through
    keep=b.vertex_groups.new(name='visible'); nm={g.index:g.name for g in b.vertex_groups}
    LA={s:(np.array(rig.data.bones['lowerarm_'+s].head_local),np.array(rig.data.bones['hand_'+s].head_local)) for s in 'lr'}
    ids=[]
    for v in b.data.vertices:
        gs=[(g.weight,nm[g.group]) for g in v.groups if nm[g.group] in rig.data.bones]
        if not gs: continue
        w,n=max(gs); ok=n.startswith(('head','neck','hand','index','middle','ring','pinky','thumb')) or (v.co.z>1.36 and abs(v.co.x)<.13)
        if n.startswith('lowerarm'):
            A,B=LA[n[-1]]; ok=(np.array(v.co)-A)@(B-A)/((B-A)@(B-A))>.72
        if ok: ids.append(v.index)
    keep.add(ids,1,'REPLACE'); m=b.modifiers.new('vis','MASK'); m.vertex_group='visible'
    for k,d in(('top',.012),('pants',.011)):
        o=parts[k]; m=o.modifiers.new('puff','DISPLACE'); m.strength=d; m.mid_level=0
        if k=='pants':
            vg=o.vertex_groups.new(name='puffw')
            for v in o.data.vertices: vg.add([v.index],float(np.clip((.97-v.co.z)/.08,0,1)*np.clip((v.co.z-.08)/.08,.3,1)),'REPLACE')
            m.vertex_group='puffw'
        with bpy.context.temp_override(object=o): bpy.ops.object.modifier_move_to_index(modifier='puff',index=0)
def simulate(b,rig,parts):
    sc=bpy.context.scene; o=parts['top']; ar=[m.object for m in o.modifiers if m.type=='ARMATURE'][0]
    # collision body: full skin, without masks
    c=b.copy(); c.data=b.data.copy(); sc.collection.objects.link(c); c.name='collider'; c.hide_render=True
    for m in [m for m in c.modifiers if m.type=='MASK' and m.name!='Hide helpers']: c.modifiers.remove(m)
    c.modifiers.new('col','COLLISION'); c.collision.thickness_outer=.004; c.collision.cloth_friction=8
    co=np.array([v.co for v in o.data.vertices]); nm={g.index:g.name for g in o.vertex_groups}; pin=o.vertex_groups.new(name='pin')
    ec={}
    for p in o.data.polygons:
        for e in p.edge_keys: ec[e]=ec.get(e,0)+1
    bd=co[sorted({i for e,n in ec.items() if n==1 for i in e})]; d,_=cKDTree(bd).query(co)
    for i,x in enumerate(d):
        pin.add([i],float(np.clip(1.15-x/.05,.0,1)),'REPLACE')
    m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=7; s.mass=.25; s.tension_stiffness=s.compression_stiffness=18; s.shear_stiffness=6; s.bending_stiffness=.25
    s.tension_damping=s.compression_damping=12; s.air_damping=3; s.vertex_group_mass='pin'; s.pin_stiffness=1; s.shrink_min=-.09; s.effector_weights.gravity=.6
    m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.004; m.collision_settings.use_self_collision=False
    pc=m.point_cache; pc.frame_start=-18; pc.frame_end=N; sc.frame_start=-18
    q=o.modifiers.new('ss','SUBSURF'); q.levels=0; q.render_levels=1
    with bpy.context.temp_override(point_cache=pc,scene=sc,object=o): bpy.ops.ptcache.bake(bake=True)
    sc.frame_start=1; print('BAKED',pc.is_baked)
def hood(rig,m):
    U,W=72,16; v=[];f=[]; c=V((0,.012,1.545))
    for i in range(U):
        a=math.radians(-12)+math.radians(204)*i/(U-1); bk=max(0,math.sin(a)); bk2=bk**1.3; fr=max(0,-math.sin(a))**.6
        rx,ry=.074,.070
        for j in range(W+1):
            t=j/W; ph=t*math.pi*1.25
            out=.012+ (.030+.066*bk2)*math.sin(ph*.8)
            z=.012+.010*bk2+(.020+.056*bk2)*math.sin(ph)*1.0 - t*(.055+.16*bk2+.03*fr) -.050*fr -.035*bk2*(1-t)**3
            wr=.004*math.sin(5*a+7*t)*t+.003*math.sin(11*a-4*t)*t
            v.append(c+V(((rx+out+wr)*math.cos(a)*(1+.12*bk2*t),(ry+out+wr+.03*bk2*t)*math.sin(a),z)))
    for i in range(U-1):
        for j in range(W): k=i+1; f.append((i*(W+1)+j,k*(W+1)+j,k*(W+1)+j+1,i*(W+1)+j+1))
    o=mesh('hood',v,f,m); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.008; s.offset=0; s=o.modifiers.new('ss','SUBSURF'); s.levels=1; s.render_levels=1
    tobone(o,rig,'spine_03'); return o
# ---------- animation
def curve(keys): t=[k[0] for k in keys]; p=P(t,np.array([k[1:] for k in keys],float)); return lambda x:p(np.clip(x,t[0],t[-1]))
S0,CT=2.30,3.35
G=curve([(0,-.24,-.24,1.40),(.8,-.225,-.25,1.415),(1.5,-.24,-.24,1.40),(2.2,-.34,-.13,1.40),(2.65,-.24,-.30,1.27),(2.95,-.04,-.46,1.10),(3.18,.14,-.53,1.00),(CT,.27,-.54,.95),(3.6,.46,-.46,1.05),(3.95,.46,-.16,1.32),(4.4,.27,.02,1.47),(5.5,.25,.03,1.46)])
A=curve([(0,125,58),(.5,120,63),(1.0,128,56),(1.5,122,60),(2.2,112,52),(2.65,140,38),(2.95,186,10),(3.18,232,-8),(CT,274,-10),(3.6,338,0),(3.95,415,28),(4.4,482,8),(5.5,488,4)])
# pelvis x y z yaw tilt | chest yaw, lean(forward), head yaw, pitch
PE=curve([(0,-.04,.02,.93,-6),(.8,-.045,.02,.922,-7),(1.5,-.04,.02,.93,-6),(2.2,-.09,.02,.91,-18),(2.65,0,.02,.89,18),(2.95,.05,.02,.885,48),(CT,.09,.02,.90,76),(3.95,.12,.02,.93,92),(4.4,.12,.02,.945,96),(5.5,.12,.02,.95,95)])
CH=curve([(0,-14,16),(.8,-15,18),(1.5,-14,16),(2.2,-34,17),(2.65,-14,19),(2.95,18,20),(CT,58,15),(3.6,84,8),(3.95,108,2),(4.4,122,-2),(5.5,121,-1)])
HD=curve([(0,60,3),(.8,58,4),(1.5,60,3),(2.65,60,6),(3.1,42,15),(CT,24,21),(3.6,30,15),(3.95,58,2),(4.4,74,-7),(5.5,72,-8)])
LF=curve([(0,.30,-.02,0,8),(1.7,.30,-.02,0,8),(2.0,.35,-.03,.05,20),(2.35,.43,-.04,0,42),(5.5,.43,-.04,0,48)])  # x y lift yaw
RF=curve([(0,-.33,.02,0,-4),(2.35,-.33,.02,0,-2),(2.95,-.32,.02,28,34),(CT,-.30,.02,46,62),(3.95,-.28,.02,58,76),(5.5,-.28,.02,58,78)]) # x y heeldeg yaw
def rz(d): return Matrix.Rotation(math.radians(d),3,'Z')
def rx(d): return Matrix.Rotation(math.radians(d),3,'X')
def animate(rig,bat):
    hid=[(m,m.show_viewport) for o in bpy.data.objects if o.type=='MESH' for m in o.modifiers]
    for m,_ in hid: m.show_viewport=False
    pbs=rig.pose.bones; R={b.name:b.matrix_local.copy() for b in rig.data.bones}; upd=bpy.context.view_layer.update
    H={n:m.translation.copy() for n,m in R.items()}
    for p in pbs: p.rotation_mode='QUATERNION'
    def put(n,rot3,loc=None):
        """world delta rotation from rest, placed at current head (or loc)"""
        M=(rot3@R[n].to_3x3()).to_4x4(); M.translation=loc if loc is not None else pbs[n].matrix.translation; pbs[n].matrix=M; upd()
    def aim(n,d,carry):
        """carry: parent's delta rotation; then minimal swing to d"""
        r0=carry@(R[n].to_3x3().col[1]); 
        q=r0.rotation_difference(d); D=q.to_matrix()@carry; put(n,D); return D
    def ik(a,b,tgt,pole,la,lb,carry):
        s=pbs[a].matrix.translation.copy(); d=tgt-s; L=min(d.length,(la+lb)*.995); d.normalize()
        x=(la*la-lb*lb+L*L)/(2*L); h=math.sqrt(max(la*la-x*x,0)); p=pole-d*pole.dot(d); p.normalize(); e=s+d*x+p*h
        D=aim(a,(e-s).normalized(),carry); s2=pbs[b].matrix.translation.copy(); return D,aim(b,(tgt-s2).normalized(),D)
    L=lambda a,b:(H[a]-H[b]).length
    hands={}
    for s in 'lr':
        h=(H['middle_01_'+s]-H['hand_'+s]).normalized(); l=H['index_01_'+s]-H['pinky_01_'+s]; l=(l-h*l.dot(h)).normalized()
        pm=(l.cross(h) if s=='r' else h.cross(l)).normalized(); hands[s]=(h,l,pm)
        print('palm',s,[round(q,2) for q in pm])
    for f in range(1,N+1):
        t=(f-1)/FPS
        px,py,pz,pyaw=PE(t); cy,lean=CH(t); hy,hp=HD(t); br=.6*math.sin(t*2.6)
        D=rz(pyaw)@rx(6); put('pelvis',D,V((px,py+.03,pz)))
        for i,n in enumerate(('spine_01','spine_02','spine_03')):
            w=(i+1)/3; put(n,rz(pyaw+(cy-pyaw)*w)@rx(6+(lean-6+br)*w))
        Dc=rz(cy)@rx(lean+br)
        put('neck_01',rz(cy+(hy-cy)*.45)@rx(lean*.55+hp*.45)); put('head',rz(hy)@rx(hp))
        for s,(x,y,q,yaw) in (('l',LF(t)),('r',RF(t))):
            if s=='l': an=V((x,y,H['foot_l'].z+q)); Df=rz(yaw)
            else:
                ball=V((x,y,0))+rz(yaw)@V((0,-.133,.014)); Df=rz(yaw)@rx(q); an=ball+Df@V((0,.133,.062))
            Dk=ik('thigh_'+s,'calf_'+s,an,Df@V(((.25 if s=='l' else -.25),-1,.0)),L('thigh_'+s,'calf_'+s),L('calf_'+s,'foot_'+s),rz(pyaw+(yaw-pyaw)*.4))
            put('foot_'+s,Df)
            if s=='r': put('ball_r',rz(yaw)@rx(q*.15))
        g=V(G(t)); az,el=[math.radians(q) for q in A(t)]; a=V((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))
        # bat: knob .09 below grip centre
        q=Z.rotation_difference(a); M=q.to_matrix().to_4x4(); M.translation=g-a*.125
        bat.matrix_world=M; bat.rotation_mode='QUATERNION'
        for pth in('location','rotation_quaternion'): bat.keyframe_insert(pth,frame=f)
        for s,off in(('l',-.045),('r',.045)):
            # shoulders reach toward the bat
            gp=g+a*off; cl='clavicle_'+s; sh=pbs['upperarm_'+s].matrix.translation
            d0=Dc@(H['upperarm_'+s]-H[cl]).normalized(); d1=(gp-pbs[cl].matrix.translation).normalized()
            Dcl=d0.rotation_difference(d0.lerp(d1,.22).normalized()).to_matrix()@Dc; put(cl,Dcl)
            sh=pbs['upperarm_'+s].matrix.translation.copy()
            ap=gp-sh; h=(ap-a*ap.dot(a)*.75); h=(h-a*h.dot(a)*.7).normalized(); l=(a-h*a.dot(h)).normalized(); pm=(l.cross(h) if s=='r' else h.cross(l)).normalized()
            wr=gp-h*.085-pm*.032
            h0,l0,p0=hands[s]; B0=Matrix((h0,l0,p0)).transposed(); B1=Matrix((h,l,pm)).transposed(); Dh=B1@B0.transposed()
            pole=V((0,0,-1))+(Dc@V((.5 if s=='l' else -.7,.5,0)))
            ua,la='upperarm_'+s,'lowerarm_'+s
            _,Dl=ik(ua,la,wr,pole,L(ua,la),L(la,'hand_'+s),Dcl)
            # share wrist twist with the forearm
            ax=(Dl@R[la].to_3x3().col[1]).normalized(); dq=(Dh@Dl.transposed()).to_quaternion(); tw=2*math.atan2(V((dq.x,dq.y,dq.z)).dot(ax),dq.w); tw=(tw+math.pi)%(2*math.pi)-math.pi
            put(la,Matrix.Rotation(tw*.55,3,ax)@Dl); put('hand_'+s,Dh)
            cax=h.cross(pm)
            for fn in('index','middle','ring','pinky'):
                for i,an in enumerate((68,150,205)): put(f'{fn}_0{i+1}_{s}',Matrix.Rotation(math.radians(an),3,cax)@Dh)
            for i,dv in enumerate((pm*.75+l*.55+h*.35,pm*.75+h*.6+l*.15,h*1.0+pm*.05-l*.1)): aim(f'thumb_0{i+1}_{s}',dv.normalized(),Dh)
        for p in pbs:
            p.keyframe_insert('rotation_quaternion',frame=f)
            if p.name=='pelvis': p.keyframe_insert('location',frame=f)
        if f==1: prev={}
        for p in pbs: # quaternion continuity
            q=p.rotation_quaternion.copy()
            if p.name in prev and prev[p.name].dot(q)<0: p.rotation_quaternion=-q; p.keyframe_insert('rotation_quaternion',frame=f); q=-q
            prev[p.name]=q
    for m,v in hid: m.show_viewport=v
# ---------- stadium
def stadium():
    sc=bpy.context.scene
    g=mat('grass',(.05,.16,.035),.9); co=nd(g,'ShaderNodeTexCoord'); w=nd(g,'ShaderNodeTexWave'); w.inputs['Scale'].default_value=.12; w.inputs['Distortion'].default_value=.3
    n=nd(g,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=60; lk(g,co.outputs['Object'],n.inputs['Vector']); lk(g,co.outputs['Object'],w.inputs['Vector'])
    r=nd(g,'ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.022,.085,.018,1); r.color_ramp.elements[1].color=(.055,.16,.035,1)
    mx=nd(g,'ShaderNodeMath',operation='MULTIPLY_ADD'); mx.inputs[1].default_value=.45; lk(g,w.outputs['Fac'],mx.inputs[0]); lk(g,n.outputs[0],mx.inputs[2]); lk(g,mx.outputs[0],r.inputs[0]); lk(g,r.outputs[0],g.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    mesh('grass',[(-60,-60,-.02),(60,-60,-.02),(60,60,-.02),(-60,60,-.02)],[(0,1,2,3)],g,False)
    d=mat('dirt',(.24,.105,.05),.95); bumps(d,[(9,.5,.03),(120,.6,.006)])
    n=nd(d,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.5; n.inputs['Detail'].default_value=8; r=nd(d,'ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.13,.055,.028,1); r.color_ramp.elements[1].color=(.30,.145,.075,1); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
    lk(d,nd(d,'ShaderNodeTexCoord').outputs['Object'],n.inputs['Vector']); lk(d,n.outputs[0],r.inputs[0]); lk(d,r.outputs[0],d.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    o=lathe('dirt',[(-.004,4.6),(0,.001)],d,96); o.location=(.2,-.7,0)
    ch=mat('chalk',(.8,.8,.78),.9); bumps(ch,[(80,.4,.004)])
    zc=[.004]
    def quad(x0,y0,x1,y1):
        zc[0]+=.0004; z=zc[0]; mesh('q',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],ch,False)
    for x0,x1,y0,y1 in((-.95,.95,-.52,.72),(-.95,.95,-2.9,-1.66)):
        quad(x0,y0,x1,y0+.08); quad(x0,y1-.08,x1,y1); quad(x0,y0,x0+.08,y1); quad(x1-.08,y0,x1,y1)
    pl=[(.35,-.87),(.35,-1.31),(.13,-1.31),(-.09,-1.09),(.13,-.87)]; k=len(pl)
    v=[(x,y,.0) for x,y in pl]+[(x,y,.018) for x,y in pl]; o=mesh('plate',v,[tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mat('plate',(.8,.8,.8),.5),False)
    # wall + stands behind batter
    wall=mat('wall',(.012,.03,.075),.6); vs=[];fs=[]; seg=60
    for i in range(seg+1):
        a=math.radians(-15+210*i/seg); R=15; vs+=[(R*math.cos(a),R*math.sin(a),0),(R*math.cos(a),R*math.sin(a),1.5)]
    fs=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(seg)]; mesh('wall',vs,fs,wall)
    pal=np.array([(.75,.75,.78),(.07,.12,.35),(.7,.17,.03),(.05,.05,.07),(.35,.38,.45),(.5,.08,.07),(.12,.22,.5)]); skin=np.array([(.5,.27,.17),(.3,.15,.09),(.62,.38,.27)])
    vs=[];fs=[];cl=[]
    def card(p,ax,w,h,c):
        i=len(vs); vs.extend([p-ax*w,p+ax*w,p+ax*w+V((0,0,h)),p-ax*w+V((0,0,h))]); fs.append((i,i+1,i+2,i+3)); cl.extend([(*c,1)]*4)
    for row in range(26):
        R=16+row*.85; z=1.3+row*.46+(1.6 if row>12 else 0)
        for a in np.arange(-15,195,math.degrees(.62/R)):
            if rng.random()<.12: continue
            q=math.radians(a+rng.normal(0,.2)); p=V((R*math.cos(q),R*math.sin(q),z)); ax=V((-math.sin(q),math.cos(q),0))
            card(p,ax,.22,.55,pal[rng.integers(len(pal))]*rng.uniform(.6,1.1)); card(p+V((0,0,.56)),ax,.1,.22,skin[rng.integers(3)])
    cm=mat('crowd',(.5,.5,.5),.9); at=nd(cm,'ShaderNodeAttribute',attribute_name='col'); lk(cm,at.outputs['Color'],cm.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    o=mesh('crowd',vs,fs,cm,False); c=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.array(cl,np.float32).ravel())
    st=mat('stand',(.02,.025,.045),.9); vs=[];
    for i in range(seg+1):
        a=math.radians(-15+210*i/seg)
        for R,z in((15.6,1.1),(27,7.4),(27,9),(38,15)): vs.append((R*math.cos(a),R*math.sin(a),z))
    mesh('stand',vs,[(4*i+j,4*i+4+j,4*i+5+j,4*i+1+j) for i in range(seg) for j in range(3)],st)
    em=bpy.data.materials.new('lamp'); em.use_nodes=True; b=em.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.85,.93,1,1); b.inputs['Emission Strength'].default_value=45
    vs=[];fs=[]
    for a,z in((62,11.5),(100,12.5),(136,11.5),(165,12)):
        q=math.radians(a); C=V((30*math.cos(q),30*math.sin(q),z)); ax=V((-math.sin(q),math.cos(q),0))
        for i in range(6):
            for j in range(3):
                p=C+ax*(i-2.5)*.75+V((0,0,j*.75)); k=len(vs)
                for m in range(8): vs.append(p+ax*.24*math.cos(m*math.pi/4)+V((0,0,.24*math.sin(m*math.pi/4))))
                fs.append(tuple(range(k,k+8)))
    mesh('lamps',vs,fs,em,False)
    # dust in the lights + night sky
    w=bpy.data.worlds.new('w'); w.use_nodes=True; sc.world=w; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.012,.028,.075,1); bg.inputs[1].default_value=1.0
def light(loc,tgt,e,sz,col):
    l=bpy.data.objects.new('L',bpy.data.lights.new('L','AREA')); l.data.energy=e; l.data.size=sz; l.data.color=col; l.location=loc
    l.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(l)
def ballpos(t):
    c=V((.36,-1.19,.87)); s=t-CT   # 42 m/s slowed ~5x, same slow motion as the 0.2 s swing
    return c+V((-8.2*s,0,-.25*s)) if s<0 else c+V((9.5*s,-1.2*s,3.6*s-.2*s*s))
def make(cloth=False):
    b,rig,parts=char.build(); sc=bpy.context.scene; sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=N
    ho,_=hair(b,rig)
    blk=(.012,.013,.017); org=(.85,.16,.02)
    for k in('top','pants'):
        o=parts[k]
        for m in [m for m in o.modifiers if m.type=='SUBSURF']: o.modifiers.remove(m)
        m=o.modifiers.new('sub','SUBSURF'); m.levels=1; bpy.context.view_layer.objects.active=o
        with bpy.context.temp_override(object=o,active_object=o):
            bpy.ops.object.modifier_move_to_index(modifier='sub',index=0); 
            if o.data.shape_keys: o.shape_key_clear()
            bpy.ops.object.modifier_apply(modifier='sub')
    top=stripe_mat('top',blk,org,.85,[(7,.55,.03),(22,.35,.012),(900,.25,.0006)])
    bone_attr(parts['top'],rig,[(f'upperarm_{s}',f'lowerarm_{s}',(0 if 0 else (1 if s=='l' else -1),0,1)) for s in 'lr']+[(f'lowerarm_{s}',f'hand_{s}',((1 if s=='l' else -1),0,1)) for s in 'lr'],('upperarm','lowerarm','hand')); setmat(parts['top'],top)
    pn=stripe_mat('pants',(.50,.51,.54),org,.85,[(5,.9,.05),(16,.6,.02),(800,.2,.0005)],.15)
    bone_attr(parts['pants'],rig,[(f'thigh_{s}',f'calf_{s}',((1 if s=='l' else -1),0,0)) for s in 'lr']+[(f'calf_{s}',f'foot_{s}',((1 if s=='l' else -1),0,0)) for s in 'lr'],('thigh','calf','foot')); setmat(parts['pants'],pn)
    setmat(parts['shoes'],mat('shoe',(.015,.015,.018),.38))
    hd=mat('hood',blk,.85,Sheen_Weight=.25,Specular_IOR_Level=.18); bumps(hd,[(9,.5,.02),(900,.25,.0006)]); hood(rig,hd)
    wood=mat('bat',(.42,.2,.075),.28,Coat_Weight=.5); w=nd(wood,'ShaderNodeTexWave'); w.inputs['Scale'].default_value=9; w.inputs['Distortion'].default_value=5; w.inputs['Detail'].default_value=3
    mp=nd(wood,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.06); lk(wood,nd(wood,'ShaderNodeTexCoord').outputs['Object'],mp.inputs[0]); lk(wood,mp.outputs[0],w.inputs[0])
    r=nd(wood,'ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.30,.125,.04,1); r.color_ramp.elements[1].color=(.52,.27,.11,1); lk(wood,w.outputs['Fac'],r.inputs[0]); lk(wood,r.outputs[0],wood.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    bat=lathe('bat',[(-.02,.001),(-.02,.02),(-.012,.025),(0,.024),(.012,.0135),(.2,.0125),(.34,.0145),(.48,.021),(.62,.0295),(.72,.033),(.80,.033),(.83,.029),(.842,.015),(.845,.001)],wood)
    tape=mat('tape',(.02,.02,.022),.8); lathe('tape',[(.012,.0142),(.27,.0140),(.272,.0125)],tape).parent=bat
    dress(b,rig,parts); animate(rig,bat)
    if '--nocloth' not in sys.argv: simulate(b,rig,parts)
    else: 
        for k in('top',): parts[k].modifiers.new('ss','SUBSURF')
    # ball
    bm=mat('ball',(.82,.8,.76),.45); bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.037); ball=bpy.context.object; bpy.ops.object.shade_smooth(); setmat(ball,bm)
    sm=mat('seam',(.6,.02,.02),.6); cu=bpy.data.curves.new('seam','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0012; sp=cu.splines.new('POLY'); K=120; sp.points.add(K-1); sp.use_cyclic_u=True
    for i in range(K):
        u=2*math.pi*i/K; aa=.44; p=V((math.cos(u)*(1-aa)+math.cos(3*u)*aa,math.sin(u)*(1-aa)-math.sin(3*u)*aa,2*math.sqrt(aa*(1-aa))*math.sin(2*u+0)*1)); p=V((p.x,p.y,p.z)).normalized()*.0372; sp.points[i].co=(*p,1)
    so=bpy.data.objects.new('seam',cu); sc.collection.objects.link(so); so.parent=ball; cu.materials.append(sm)
    for f in range(1,N+1):
        t=(f-1)/FPS; ball.location=ballpos(t); ball.rotation_euler=(0,-t*9,.4); ball.keyframe_insert('location',frame=f); ball.keyframe_insert('rotation_euler',frame=f)
    stadium()
    light((2.6,-3.2,3.4),(0,0,1.3),230,1.6,(1,.90,.78)); light((-2.6,2.4,3.6),(0,0,1.3),420,1.0,(.62,.78,1)); light((2.8,2.6,3.2),(0,0,1.4),300,.8,(.75,.86,1)); light((-3,-3.5,2),(0,0,1.1),55,3,(.6,.75,1))
    # camera: starts as a waist-up portrait like the reference, pulls back for the swing
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
    CM=curve([(0,1.18,-1.75,1.50,.02,-.05,1.60),(1.35,1.12,-1.72,1.49,.02,-.05,1.60),(2.45,2.05,-4.15,1.22,.06,-.15,1.20),(3.35,2.0,-4.05,1.15,.10,-.2,1.17),(4.5,1.95,-3.7,1.2,.12,-.1,1.24),(5.5,1.93,-3.55,1.22,.12,-.1,1.27)])
    cam.data.lens=42; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=.75; cam.rotation_mode='QUATERNION'
    for f in range(1,N+1):
        c=CM((f-1)/FPS); cam.location=c[:3]; cam.rotation_quaternion=(V(c[3:])-V(c[:3])).to_track_quat('-Z','Y'); cam.data.dof.focus_distance=(V((c[3],c[4],1.5))-V(c[:3])).length
        for p in('location','rotation_quaternion'): cam.keyframe_insert(p,frame=f)
        cam.data.dof.keyframe_insert('focus_distance',frame=f)
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=24; c.use_adaptive_sampling=True; c.use_denoising=True; c.max_bounces=5; c.sample_clamp_indirect=4
    sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.45; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.use_persistent_data=False
    return b,rig,parts
if __name__=='__main__':
    make(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/fast.blend' if '--nocloth' in sys.argv else 'work/scene.blend'))
