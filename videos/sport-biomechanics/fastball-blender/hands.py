"""Realistic hands: solved contact grips, bony sculpt, creases, nails, palms, laced glove."""
import bpy,env,os,sys,math,numpy as np
from mathutils import Vector as V,Matrix,Quaternion as Q
from scipy.optimize import least_squares
import scene as S
env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('work/master_firm.blend')); sc=bpy.context.scene; D=bpy.data
N=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def rot(ax,a):
    x,y,z=N(ax); c,s=math.cos(a),math.sin(a); C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
FN=('index','middle','ring','pinky')
class Hand:
    def __init__(s,rig,sd):
        s.rig,s.sd=rig,sd; B=rig.data.bones; H=lambda n:np.array(B[n+'_'+sd].head_local); s.w=H('hand'); s.h=N(H('middle_01')-s.w); l=H('index_01')-H('pinky_01'); s.l=N(l-s.h*(l@s.h)); s.pm=N(np.cross(s.l,s.h) if sd=='r' else np.cross(s.h,s.l)); s.cax=np.cross(s.h,s.pm)
        s.J={f:[H(f'{f}_0{i}') for i in(1,2,3)]+[np.array(B[f'{f}_03_{sd}'].tail_local)] for f in FN+('thumb',)}
        for f in s.J: d=N(s.J[f][3]-s.J[f][2]); s.J[f][3]=s.J[f][2]+d*(.021 if f!='thumb' else .025)
    def P(s,h,l,p): return s.w+s.h*h+s.l*l+s.pm*p
    def fk(s,f,x):
        if f=='thumb': R=[rot(s.cax,x[3*i])@rot(s.pm,x[3*i+1])@rot(s.h,x[3*i+2]) for i in range(3)]
        else: sp=rot(s.pm,x[3]); R=[sp@rot(s.cax,x[i]) for i in range(3)]
        p=[s.J[f][0]]
        for i in range(3): p.append(p[-1]+R[i]@(s.J[f][i+1]-s.J[f][i]))
        return R,p
def seg(p,q,n=4): return [p+(q-p)*(i+.5)/n for i in range(n)]
def solve(H,f,dist,x0,wt=(.4,1,1),tgt=None,prior=.004,extra=None):
    x0=np.radians(x0)
    def res(x):
        R,p=H.fk(f,x); r=[]
        for i in range(3):
            for q in seg(p[i],p[i+1]): d=dist(q); r.append((d if d<0 else d*wt[i])*(3 if d<0 else 1))
        if tgt is not None: r+=list((p[3]-tgt)*1.0)
        r+=list((x-x0)*prior)
        if f!='thumb':
            a=x[1]-x[0]; b=x[2]-x[1]; r+=[.05*min(0,a-.05),.05*max(0,a-1.85),.05*min(0,b-.02),.05*max(0,b-1.25),.25*max(0,abs(x[3])-(.10 if f!='pinky' else .20)),.03*min(0,x[0]+.1)]
        if extra: r+=extra(p)
        return np.array(r)
    s=least_squares(res,x0,max_nfev=400); R,p=H.fk(f,s.x); dd=[dist(q)*1e3 for i in(1,2) for q in seg(p[i],p[i+1])]
    print('SOLVE',H.sd,f,np.degrees(s.x).round(0),'gap mm',np.round([min(dd),np.mean(dd),max(dd)],1)); return R,p
def write(H,Rs,frames,relax=None,rel=None):
    rig=H.rig; B=rig.data.bones
    def basis(Rs):
        o={}
        for f,R in Rs.items():
            for i in range(3):
                n=f'{f}_0{i+1}_{H.sd}'; b=B[n]; p=b.parent; Rp=p.matrix_local.to_3x3(); Rb=b.matrix_local.to_3x3(); Dp=Matrix(R[i-1].tolist()) if i else Matrix.Identity(3)
                o[n]=((Rp.inverted()@Rb).inverted()@((Dp@Rp).inverted()@(Matrix(R[i].tolist())@Rb))).to_quaternion()
        return o
    q0=basis(Rs); q1=basis(relax) if relax else None
    act=rig.animation_data.action; fcs=[c for ly in act.layers for st in ly.strips for bag in st.channelbags for c in bag.fcurves]; M={}
    for c in fcs:
        for n in q0:
            if c.data_path==f'pose.bones["{n}"].rotation_quaternion': M[n,c.array_index]=c
    for n in q0:
        for k in range(4):
            c=M[n,k]; m=len(c.keyframe_points); a=np.empty(m*2); c.keyframe_points.foreach_get('co',a); a=a.reshape(-1,2)
            for j in range(m):
                q=q0[n]
                if q1: q=q.slerp(q1[n],min(1,max(0,(a[j,0]-rel)/9)))
                a[j,1]=q[k]
            c.keyframe_points.foreach_set('co',a.ravel())
            for h in('handle_left','handle_right'): c.keyframe_points.foreach_set(h,a.ravel())
            c.update()
col=lambda c:[o for o in D.collections[c].objects]
body=lambda c:[x for x in col(c) if x.type=='MESH' and 'vis' in x.modifiers][0]
rigs={c:body(c).parent for c in('BATTER','PITCHER','BOWLER')}
FR={'index':.0082,'middle':.0084,'ring':.0080,'pinky':.0071,'thumb':.0100}
relaxed=lambda H:{**{f:H.fk(f,np.radians([18+6*i,42+7*i,60+8*i,(3-2*i)*1.5]))[0] for i,f in enumerate(FN)}}
# ---- batter: both hands round the bat handle
rig=rigs['BATTER']; bat=D.objects['bat']
for sd in 'lr':
    H=Hand(rig,sd); A=[];G=[]
    for f in(5,40,70,90,101,115,140):
        sc.frame_set(f); M=rig.matrix_world@rig.pose.bones['hand_'+sd].matrix; Dh=M.to_3x3()@rig.data.bones['hand_'+sd].matrix_local.to_3x3().inverted(); a=Dh.inverted()@(bat.matrix_world.to_3x3()@V((0,0,1))); A.append(a); G.append(V(H.w)+Dh.inverted()@(bat.matrix_world.translation-M.translation))
    ax=N(np.mean(A,axis=0)); g=np.mean([np.array(x)+np.array(y)*(-(np.array(x)-H.w)@np.array(y)) for x,y in zip(G,A)],axis=0); print('AXIS',sd,'spread deg',max(math.degrees(V(ax).angle(a)) for a in A))
    line=lambda q:np.linalg.norm((q-g)-ax*((q-g)@ax)); Rs={}; pts={}
    for i,f in enumerate(FN): Rs[f],pts[f]=solve(H,f,lambda q:line(q)-.0142-FR[f],[62,135,190,(1-i)*2])
    idx=[q for f in('index','middle') for i in range(3) for q in seg(pts[f][i],pts[f][i+1])]
    sg=1 if ax@H.l>0 else -1; ti=(np.mean([pts['index'][2],pts['index'][3]],axis=0)-g)@ax
    best=None
    for x0 in([20,0,0,45,0,0,80,0,0],[40,20,0,60,30,0,100,30,0],[40,-20,0,60,-30,0,100,-30,0],[10,-35,0,30,-50,0,60,-60,0],[10,35,0,30,50,0,60,60,0]):
        r=solve(H,'thumb',lambda q:line(q)-.0142-.0105,x0,(0,.7,1),prior=.003,extra=lambda p:[2*min(0,np.linalg.norm(u-q)-.0178) for q in idx for i in(1,2) for u in seg(p[i],p[i+1],3)]+[1.2*((p[3]-g)@ax-ti-sg*.0165),.5*((p[2]-g)@ax-ti-sg*.021)]); p=r[1]
        # cost: gap + how far each joint strays from its straight rest line
        cg=np.mean([abs(line(q)-.0247) for i in(1,2) for q in seg(p[i],p[i+1])]); cl=min(np.linalg.norm(u-q) for q in idx for i in(1,2) for u in seg(p[i],p[i+1],3)); k=[math.acos(np.clip(N(p[i+1]-p[i])@N(p[i+2]-p[i+1]),-1,1)) for i in(0,1)]; c=cg*1e3+max(0,.0165-cl)*2e3+sum(max(0,q-1.1) for q in k)*20+abs((p[3]-g)@ax-ti-sg*.0165)*300
        if best is None or c<best[0]: best=(c,r[0],p)
    print('THUMB',sd,round(best[0],2)); Rs['thumb']=best[1]; write(H,Rs,None)
# ---- pitcher / bowler: ball held out on the fingers
BR=.037; off={}
for c in('PITCHER','BOWLER'):
    H=Hand(rigs[c],'r'); k=H.P(0,0,0); mid=(H.J['index'][0]+H.J['middle'][0])/2; c0=H.w+H.h*((mid-H.w)@H.h+.030)+H.l*((mid-H.w)@H.l-.002)+H.pm*((mid-H.w)@H.pm+.040)
    sp=lambda q:np.linalg.norm(q-c0)-BR; Rs={}
    for f,x0,w in(('index',[20,55,85,5],(.6,1,1)),('middle',[20,55,85,-5],(.6,1,1)),('ring',[52,110,140,-4],(.1,.5,.8)),('pinky',[62,128,165,-6],(0,.05,.1))): Rs[f],_=solve(H,f,lambda q:sp(q)-FR[f],x0,w,prior=.006)
    tp=c0+N(H.pm*.86+H.l*.30-H.h*.30)*(BR+.0095); best=None
    for x0 in([30,0,0,50,0,0,60,0,0],[30,25,0,40,30,0,50,40,0],[30,-25,0,40,-30,0,50,-40,0]):
        r=solve(H,'thumb',lambda q:sp(q)-.0100,x0,(.1,.6,1),tgt=tp,prior=.003); p=r[1]; cst=np.linalg.norm(p[3]-tp)+sum(max(0,math.acos(np.clip(N(p[i+1]-p[i])@N(p[i+2]-p[i+1]),-1,1))-1.0) for i in(0,1))*.02
        if best is None or cst<best[0]: best=(cst,r[0])
    print('THUMBTIP',c,round(best[0]*1e3,1)); Rs['thumb']=best[1]; rx=relaxed(H); rx['thumb']=best[1]; write(H,Rs,None,rx,41); off[c]=V(c0-H.w)
    if c=='BOWLER': HL=Hand(rigs[c],'l'); r2=relaxed(HL); r2['thumb']=[np.eye(3)]*3; write(HL,r2,None)
# re-seat the balls in the new grip
def fcs(o): return [q for ly in o.animation_data.action.layers for st in ly.strips for bg in st.channelbags for q in bg.fcurves if q.data_path=='location']
new={}
for c in('PITCHER','BOWLER'):
    rg=rigs[c]; b=rg.data.bones['hand_r']; new[c]={}
    for f in range(-75,40): sc.frame_set(f); M=rg.matrix_world@rg.pose.bones['hand_r'].matrix; new[c][f]=M@(b.matrix_local.inverted()@(b.head_local+off[c]))
for n,c in(('BALL','PITCHER'),('CHANGE','PITCHER'),('CBALL','BOWLER')):
    F={q.array_index:q for q in fcs(D.objects[n])}; dl=[new[c][39][i]-F[i].evaluate(39) for i in range(3)]
    for i,q in F.items():
        for kp in q.keyframe_points:
            f=round(kp.co.x); kp.co.y=new[c][f][i] if f<=39 else kp.co.y+dl[i]*max(0,1-(f-39)/40)
            kp.handle_left.y=kp.handle_right.y=kp.co.y
        q.update()
    print('BALLSHIFT',n,[round(x*1e3) for x in dl])
# ---- sculpt + per-vertex data for the skin shader
for c in('BATTER','PITCHER','BOWLER'):
    b=body(c); me=b.data; n=len(me.vertices); sk=me.shape_keys.key_blocks; base=np.array([k.co for k in sk[0].data]); mix=base.copy()
    for k in sk[1:]: mix+=k.value*(np.array([q.co for q in k.data])-base)
    nr=np.zeros((n,3))
    for p in me.polygons:
        v=p.vertices; q=np.cross(mix[v[1]]-mix[v[0]],mix[v[2]]-mix[v[0]]) if len(v)==3 else np.cross(mix[v[2]]-mix[v[0]],mix[v[3]]-mix[v[1]])
        for i in v: nr[i]+=q
    nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-12; vg={g.index:g.name for g in b.vertex_groups}; W=[{vg[g.group]:g.weight for g in v.groups} for v in me.vertices]
    fj=np.full((n,3),9.,np.float32); hd=np.zeros((n,3),np.float32); dis=np.zeros((n,3)); bodyv=b.vertex_groups['body'].index
    for sd in 'lr':
        H=Hand(rigs[c],sd); names={f'{f}_0{i}_{sd}' for f in FN+('thumb',) for i in(1,2,3)}|{'hand_'+sd}
        for i in range(n):
            w=W[i]
            if 'body' not in w and 'fingernails' not in w: continue
            hm=sum(w.get(k,0) for k in names)
            if hm<.02: continue
            x=mix[i]; fw={f:sum(w.get(f'{f}_0{j}_{sd}',0) for j in(1,2,3)) for f in FN+('thumb',)}; f=max(fw,key=fw.get); nail='fingernails' in w; ds=float(nr[i]@-H.pm); td=0
            if fw[f]>.45:
                J=H.J[f]; e=min(range(3),key=lambda j:np.linalg.norm(x-(J[j]+(J[j+1]-J[j])*np.clip((x-J[j])@(J[j+1]-J[j])/((J[j+1]-J[j])@(J[j+1]-J[j])),0,1)))); a=N(J[e+1]-J[e]); L=[np.linalg.norm(J[j+1]-J[j]) for j in range(3)]
                pos=sum(L[:e])+(x-J[e])@a; do=-H.pm if f!='thumb' else N(H.l*.55-H.pm*.6); do=N(do-a*(do@a)); ds=float(nr[i]@do); j1,j2=L[0],L[0]+L[1]; fj[i]=[(pos-j1)*100,(pos-j2)*100,pos*100]
                rad=(x-J[e])-a*((x-J[e])@a); g=lambda d,s:math.exp(-(d/s)**2); jn=g(pos-j1,.0075)+.8*g(pos-j2,.006)
                k=(-.13+.17*jn) if not nail else -.07
                if pos<.012: k*=np.clip((pos+.004)/.016,0,1)
                dis[i]+=rad*k*fw[f]; 
                if not nail: dis[i]+=nr[i]*max(0,ds)*(.0011*g(pos-j1,.006)+.0006*g(pos-j2,.005))*fw[f]
            else:
                for q in FN:
                    A,B2=H.w,H.J[q][0]; a=B2-A; t=(x-A)@a/(a@a); dd=np.linalg.norm((x-A)-a*np.clip(t,0,1.05)-(-H.pm)*((x-A)@-H.pm-(a*np.clip(t,0,1.05))@-H.pm)); td=max(td,math.exp(-(dd/.0042)**2)*np.clip((t-.25)/.3,0,1)*(1 if t<1.1 else 0)); kn=math.exp(-(np.linalg.norm(x-B2-(-H.pm)*((x-B2)@-H.pm))/.0085)**2); dis[i]+=nr[i]*max(0,ds)*.0022*kn*hm; fj[i,2]=min(fj[i,2],9-9*kn)
                t=(x-H.w)@H.h/((H.J['middle'][0]-H.w)@H.h); dis[i]+=nr[i]*max(0,ds)*(.0012*td-.0009*(1-td)*np.clip((t-.35)/.3,0,1)*(t<1))*hm
            hd[i]=[hm,ds,td]
    k=b.shape_key_add(name='bony',from_mix=False); k.value=1; k.data.foreach_set('co',(base+dis).astype(np.float32).ravel()); print('SCULPT',c,'max mm',(np.linalg.norm(dis,axis=1).max()*1e3).round(1),(hd[:,0]>.5).sum())
    for nm,a in(('fj',fj),('hd',hd),('restco',mix.astype(np.float32))): at=me.attributes.new(nm,'FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',a.ravel())
    m=b.modifiers.new('ss','SUBSURF'); m.levels=0; m.render_levels=1
    dark=c!='BATTER'
    for mat in me.materials:
        g=[x for x in mat.node_tree.nodes if x.type=='GROUP'][0]
        if 'fingernails' in mat.name:
            g.inputs['colorMixIn'].default_value=(.62,.36,.29,1) if dark else (.93,.66,.60,1); g.inputs['colorMixInStrength'].default_value=.62; g.inputs['Roughness'].default_value=.24; g.inputs['Clearcoat'].default_value=.25
        if mat.name.split('.')[1]!='body': continue
        g.node_tree=g.node_tree.copy(); nt=g.node_tree; bs=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; nw=nt.nodes.new; lk=nt.links.new
        def M(op,a,b_=None,c_=None):
            x=nw('ShaderNodeMath'); x.operation=op
            for i,v in enumerate((a,b_,c_)):
                if v is None: continue
                if hasattr(v,'node'): lk(v,x.inputs[i])
                else: x.inputs[i].default_value=v
            return x.outputs[0]
        def at(nm): a=nw('ShaderNodeAttribute'); a.attribute_name=nm; s=nw('ShaderNodeSeparateXYZ'); lk(a.outputs['Vector'],s.inputs[0]); return a.outputs['Vector'],s.outputs
        _,j=at('fj'); _,h=at('hd'); rc,_=at('restco')
        no=nw('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=260; lk(rc,no.inputs['Vector']); nz=no.outputs[0]
        ga=lambda x,s:M('EXPONENT',M('MULTIPLY',M('MULTIPLY',x,x),-1/s**2))
        dor=M('MAXIMUM',h[1],0.); pal=M('MAXIMUM',M('MULTIPLY',h[1],-1.),0.)
        wr=lambda x,s,per:M('MULTIPLY',ga(x,s),M('SINE',M('ADD',M('MULTIPLY',x,6.283/per),M('MULTIPLY',nz,5.))))
        hgt=M('MULTIPLY',dor,M('ADD',wr(j[0],.55,.17),M('MULTIPLY',wr(j[1],.35,.13),.8)))
        pc=M('MULTIPLY',pal,M('MULTIPLY',M('ADD',ga(j[0],.06),M('ADD',ga(j[1],.06),ga(M('SUBTRACT',j[0],.22),.05))),-1.6)); hgt=M('ADD',hgt,pc)
        vo=nw('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=900; vo.feature='DISTANCE_TO_EDGE'; lk(rc,vo.inputs['Vector']); hgt=M('ADD',hgt,M('MULTIPLY',vo.outputs[0],.9)); hgt=M('MULTIPLY',hgt,h[0])
        bp=nw('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.0006; lk(hgt,bp.inputs['Height'])
        l=[x for x in nt.links if x.to_node==bs and x.to_socket.name=='Normal']
        if l: lk(l[0].from_socket,bp.inputs['Normal'])
        lk(bp.outputs[0],bs.inputs['Normal'])
        def mixc(col_in,rgb,fac,bl='MIX'):
            x=nw('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=bl; lk(fac,x.inputs[0]); lk(col_in,x.inputs[6]); x.inputs[7].default_value=(*rgb,1); return x.outputs[2]
        src=[x for x in nt.links if x.to_node==bs and x.to_socket.name=='Base Color'][0].from_socket
        kn=M('MULTIPLY',M('MULTIPLY',dor,h[0]),M('MINIMUM',M('ADD',ga(j[0],.5),M('ADD',M('MULTIPLY',ga(j[1],.35),.8),M('MULTIPLY',ga(M('MINIMUM',j[2],9.),1.),.7))),1.))
        tip=M('MULTIPLY',h[0],M('MULTIPLY',M('SMOOTHSTEP',.8,2.) if False else M('MINIMUM',M('MAXIMUM',M('SUBTRACT',j[1],.9),0.),1.),M('LESS_THAN',j[1],5.)))
        x=mixc(src,(.62,.50,.46) if dark else (1.0,.62,.54),M('MULTIPLY',kn,.75),'MULTIPLY'); x=mixc(x,(1.,.78,.72),M('MULTIPLY',tip,.6),'MULTIPLY')
        x=mixc(x,(.46,.26,.185) if dark else (.80,.47,.38),M('MULTIPLY',M('MULTIPLY',pal,h[0]),.62 if dark else .30)); x=mixc(x,(.45,.35,.33) if dark else (.75,.50,.45),M('MULTIPLY',M('MULTIPLY',pal,h[0]),M('MULTIPLY',M('ADD',ga(j[0],.05),ga(j[1],.05)),.6)),'MULTIPLY'); lk(x,bs.inputs['Base Color'])
        rl=[q for q in nt.links if q.to_node==bs and q.to_socket.name=='Roughness']; r0=rl[0].from_socket if rl else bs.inputs['Roughness'].default_value; lk(M('ADD',r0,M('MULTIPLY',h[0],.13)),bs.inputs['Roughness'])
# ---- glove
b=body('PITCHER'); rg=rigs['PITCHER']; g=b.vertex_groups['visible']; ln={x.index for x in b.vertex_groups if x.name.endswith('_l') and (x.name.startswith('hand') or x.name[:-5] in FN+('thumb',))}
g.remove([v.index for v in b.data.vertices if sum(q.weight for q in v.groups if q.group in ln)>.6])
old=[o for o in col('PITCHER') if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='leather'][0]; H=Hand(rg,'l'); P=H.P
vs=[];fs=[]
def tube(pts,rs,sx=1.,n=14,up=None):
    k0=len(vs); up=H.pm if up is None else up
    for i,(p,r) in enumerate(zip(pts,rs)):
        a=N(np.array(pts[min(i+1,len(pts)-1)])-np.array(pts[max(i-1,0)])); u=N(up-a*(up@a)); s_=np.cross(a,u); vs.extend([V(p+s_*(r*sx*math.cos(q))+u*(r*math.sin(q))) for q in np.arange(n)*2*math.pi/n])
    m=len(pts); fs.extend([(k0+j*n+i,k0+j*n+(i+1)%n,k0+(j+1)*n+(i+1)%n,k0+(j+1)*n+i) for j in range(m-1) for i in range(n)]); fs.append(tuple(k0+i for i in reversed(range(n)))); fs.append(tuple(k0+(m-1)*n+i for i in range(n)))
tips=[]; ths=np.linspace(0,1,9)
for i,(l0,l1,ln_) in enumerate(((-.040,-.078,.200),(-.016,-.034,.222),(.010,.012,.226),(.034,.055,.212))):
    c=[P(.055+(ln_-.055)*t,l0+(l1-l0)*t,.012+.062*t**2.2) for t in ths]; tube(c,[.021,.022,.0225,.022,.0215,.021,.020,.017,.008],1.0); tips.append(c)
th=[P(.030+.150*t,.045+.085*math.sin(t*1.5),.018+.070*t**1.5) for t in ths]; tube(th,[.022,.025,.026,.025,.024,.022,.020,.017,.008])
for t in np.linspace(0,1,7): tube([P(.0+.10*t,-.050,.010),P(.0+.10*t,.0,-.002),P(.0+.10*t,.050,.012)],[.020]*3) # palm
tube([P(-.015,-.045,.0),P(-.018,0,-.012),P(-.015,.045,.0)],[.022,.024,.022])
lea=old.data.materials[0]; bs=lea.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=(.20,.075,.026,1); bs.inputs['Roughness'].default_value=.62; bs.inputs['Specular IOR Level'].default_value=.3
new_=S.mesh('gloveN',vs,fs,lea); m=new_.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.0035; m=new_.modifiers.new('s','SMOOTH'); m.iterations=5; m.factor=.5
lace=S.mat('lace',(.42,.27,.13),.7); vs=[];fs=[]
ix=tips[3]
for k in range(6): t=.30+.115*k; q=int(t*8); a=np.array(ix[q])+H.pm*.004; b_=np.array(th[min(q,8)])+H.pm*.004; tube([a+(b_-a)*u+H.pm*(.010*math.sin(u*math.pi)) for u in np.linspace(0,1,7)],[.0042]*7,1.6,8)
for k in(.25,.5,.75): tube([np.array(ix[j])*(1-k)+np.array(th[j])*k+H.pm*(.012) for j in range(2,8)],[.0036]*6,1.5,8)
for i in range(3): # tip laces between fingers
    for q in(5,6): a=np.array(tips[i][q]);b_=np.array(tips[i+1][q]); tube([a-H.pm*.012,(a+b_)/2-H.pm*.016,b_-H.pm*.012],[.0028]*3,1.4,8)
for i,cc in enumerate(tips+[th]): tube([np.array(p)-H.pm*(.0215 if j<6 else .018) for j,p in enumerate(cc[:7])],[.0016]*7,1.3,6)
lc=S.mesh('laceN',vs,fs,lace)
for o in(new_,lc):
    pb=rg.data.bones['hand_l']; o.parent=rg; o.parent_type='BONE'; o.parent_bone='hand_l'; o.matrix_parent_inverse=(pb.matrix_local@Matrix.Translation((0,pb.length,0))).inverted()
    for c_ in list(o.users_collection): c_.objects.unlink(o)
    D.collections['PITCHER'].objects.link(o)
D.objects.remove(old)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/master.blend')); print('DONE')
