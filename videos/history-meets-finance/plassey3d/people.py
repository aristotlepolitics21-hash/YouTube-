"""Period soldiers for Plassey as numpy-skinned meshes. Char space: faces -Y, right hand at -X, metres."""
import bpy, sys, os, math, numpy as np
sys.path.insert(0,'/home/user/YouTube-/shorts3d')
B=os.path.expanduser('~/.cache/shorts3d/human_base_meshes_bundle.blend')
def rot(ax,deg):
    a=math.radians(deg);c,s=math.cos(a),math.sin(a)
    if isinstance(ax,str): ax={'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax]
    x,y,z=np.asarray(ax,float)/np.linalg.norm(ax);C=1-c
    return np.array([[x*x*C+c,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,y*y*C+c,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,z*z*C+c]])
def nrm(v): v=np.asarray(v,float); return v/max(np.linalg.norm(v),1e-9)
def align(a,b):
    a,b=nrm(a),nrm(b);c=np.cross(a,b);d=float(a@b);n=np.linalg.norm(c)
    if n<1e-6: return np.eye(3)
    return rot(c/n,math.degrees(math.atan2(n,d)))
CACHE=os.path.expanduser('~/pl/body.npz')
def extract():
    from shorts3d.rig import load_character
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c=load_character(B);bpy.context.view_layer.update();r=c['rig'];b=c['body']
    names=[x.name for x in r.data.bones]
    order=[]
    def add(x):
        order.append(x.name)
        for ch in x.children: add(ch)
    for x in r.data.bones:
        if not x.parent: add(x)
    H=np.array([r.data.bones[n].head_local[:] for n in order]);T=np.array([r.data.bones[n].tail_local[:] for n in order])
    par=np.array([order.index(r.data.bones[n].parent.name) if r.data.bones[n].parent else -1 for n in order])
    def geo(o):
        me=o.data;mw=np.array(o.matrix_world);V=np.array([v.co[:] for v in me.vertices]);V=V@mw[:3,:3].T+mw[:3,3]
        F=np.array([(list(p.vertices)+[-1])[:4] for p in me.polygons]);return V,F
    V,F=geo(b);W=np.zeros((len(V),len(order)))
    gi={g.index:order.index(g.name) for g in b.vertex_groups if g.name in order}
    for v in b.data.vertices:
        for g in v.groups:
            if g.group in gi: W[v.index,gi[g.group]]=g.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-9)
    fine=[]
    for m0 in list(b.modifiers): b.modifiers.remove(m0)
    mw=b.matrix_world.copy();sm=b.modifiers.new('s','SUBSURF');sm.subdivision_type='SIMPLE';sm.levels=2
    dg=bpy.context.evaluated_depsgraph_get();e=b.evaluated_get(dg);me=e.to_mesh();mwn=np.array(mw)
    V2=np.array([v.co[:] for v in me.vertices])@mwn[:3,:3].T+mwn[:3,3];F2=np.array([(list(p.vertices)+[-1])[:4] for p in me.polygons]);W2=np.zeros((len(V2),len(order)))
    for v in me.vertices:
        for g in v.groups:
            if g.group in gi: W2[v.index,gi[g.group]]=g.weight
    W2/=np.maximum(W2.sum(1,keepdims=True),1e-9)
    ey=[geo(o) for o in c['eyes']]
    np.savez(CACHE,V2=V2,F2=F2,W2=W2,V=V,F=F,W=W,H=H,T=T,par=par,names=np.array(order),e0=ey[0][0],f0=ey[0][1],e1=ey[1][0],f1=ey[1][1])
if not os.path.exists(CACHE): extract()
D=np.load(CACHE);NAMES=[str(n) for n in D['names']];IX={n:i for i,n in enumerate(NAMES)};H,T,PAR=D['H'],D['T'],D['par']
BV,BF,BW=D['V'],D['F'],D['W'];NB=len(NAMES)
def vnormals(V,F):
    N=np.zeros_like(V);a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];n=np.cross(b-a,c-a)
    for k in range(4):
        m=F[:,k]>=0;np.add.at(N,F[m,k],n[m])
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
V2,F2_,W2=D['V2'],D['F2'].astype(int),D['W2'];BN=vnormals(BV,BF);N2=vnormals(V2,F2_);DOM2=np.array(NAMES)[W2.argmax(1)];DOM=np.array([NAMES[i] for i in BW.argmax(1)]);EZ=(D['e0'].mean(0)+D['e1'].mean(0))/2
HEADTOP=BV[:,2].max()
class Mesh:
    def __init__(s): s.V=[];s.F=[];s.W=[];s.M=[];s.n=0
    def add(s,V,F,W,m):
        F=np.asarray(F);s.F.append(np.where(F>=0,F+s.n,-1));s.V.append(np.asarray(V,float));s.W.append(W)
        s.M.append(np.full(len(F),m) if np.isscalar(m) else m);s.n+=len(V)
    def done(s): s.V,s.F,s.W,s.M=np.vstack(s.V),np.vstack(s.F),np.vstack(s.W),np.concatenate(s.M);return s
def sub(mask,off=0.0,smooth=0,fine=False):
    BV,BF,BW,BN=(V2,F2_,W2,N2) if fine else (globals()[k] for k in('BV','BF','BW','BN'))
    keep=np.where(BF>=0,mask[BF],True).all(1);F=BF[keep];u=np.unique(F[F>=0]);mp=-np.ones(len(BV)+1,int);mp[u]=np.arange(len(u))
    V=BV[u]+BN[u]*(off if np.isscalar(off) else off[u][:,None]);F2=np.where(F>=0,mp[F],-1)
    if smooth:
        E=np.vstack([F2[:,[0,1]],F2[:,[1,2]],F2[:,[2,3]],F2[:,[3,0]]]);E=E[(E>=0).all(1)]
        for _ in range(smooth):
            S=np.zeros_like(V);C=np.zeros(len(V))
            np.add.at(S,E[:,0],V[E[:,1]]);np.add.at(S,E[:,1],V[E[:,0]]);np.add.at(C,E[:,0],1);np.add.at(C,E[:,1],1)
            V=.5*V+.5*S/np.maximum(C,1)[:,None]
    return V,F2,BW[u]
def bone(n,k): W=np.zeros((k,NB));W[:,IX[n]]=1;return W
def grid(P,cyc=True):
    R,C=P.shape[:2];F=[]
    for i in range(R-1):
        for j in range(C if cyc else C-1): F.append([i*C+j,i*C+(j+1)%C,(i+1)*C+(j+1)%C,(i+1)*C+j])
    return P.reshape(-1,3),np.array(F)
def tube(pts,r,n=8):
    pts=np.asarray(pts,float);P=[]
    for i,p in enumerate(pts):
        d=nrm(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]);a=nrm(np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]));b=np.cross(d,a);rr=r if np.isscalar(r) else r[i]
        P.append([p+rr*(math.cos(t)*a+math.sin(t)*b) for t in np.linspace(0,2*math.pi,n,endpoint=False)])
    return grid(np.array(P))
def boxm(c,s):
    c,s=np.array(c,float),np.array(s,float)/2
    V=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*s+c
    return V,np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
def skirt(z0,z1,r0,r1,gap=0,pleat=.012,npl=16,rows=12,cols=72):
    P=np.zeros((rows,cols,3));W=np.zeros((rows,cols,NB));c0=np.array([0,-.005])
    for i in range(rows):
        s=i/(rows-1)
        for j in range(cols):
            a=-math.pi/2+math.radians(gap)+(2*math.pi-2*math.radians(gap))*j/(cols if not gap else cols-1)
            f=s**.8;rx=r0[0]*(1-f)+r1[0]*f;ry=r0[1]*(1-f)+r1[1]*f;k=1+pleat*10*s*math.sin(a*npl+1.3*math.sin(a*3))
            P[i,j]=[c0[0]+rx*k*math.cos(a),c0[1]+ry*k*math.sin(a),z0+(z1-z0)*s]
            l=1/(1+math.exp(-math.cos(a)*5));h=1-.8*min(1,s*1.6)
            W[i,j,IX['hips']]=h;W[i,j,IX['thigh.L']]=(1-h)*l;W[i,j,IX['thigh.R']]=(1-h)*(1-l)
    V,F=grid(P,cyc=not gap);return V,F,W.reshape(-1,NB)
SKIN,CLOTH,CLOTH2,HAT,LEATHER,HAIR,METAL,WOOD,GOLD,EYEW,EYED,SASH=range(12)
hz=H[IX['head']][2]
def headshell(zmin,grow,mat_smooth=2):
    return sub((BV[:,2]>zmin)&np.isin(DOM,['head']),grow,mat_smooth)
def turban(m,big=1.0,plume=False,flat=False):
    c=np.array([0,BV[(BV[:,2]>EZ[2]+.05)][:,1].mean(),0]);z0=EZ[2]+.055
    hs=BV[(BV[:,2]>z0)&(BV[:,2]<z0+.03)];rx=(np.ptp(hs[:,0])/2)+.008;ry=(np.ptp(hs[:,1])/2)+.008
    rng=np.random.RandomState(4)
    for k in range(9):       # overlapping wraps, alternately tilted
        s=k/8;t=np.linspace(0,2*math.pi,40,endpoint=False);tilt=(.03 if k%2 else -.03)*(1-s*.5);g=1+.16*math.sin(math.pi*(s*.8+.15))*big-.45*max(0,s-.55)
        pts=np.stack([c[0]+rx*g*np.cos(t),c[1]+ry*g*np.sin(t),z0+.012+s*.095*big+tilt*np.cos(t)-.022*np.sin(t)*-1*(1-s)],1);P=[]
        for i in range(40):
            o=nrm([np.cos(t[i]),np.sin(t[i]),.25]);u=np.array([0,0,1.]);r1=.026*big**.5*(1+.08*math.sin(5*t[i]+k));P.append([pts[i]+o*r1*math.cos(q)*.9+u*r1*math.sin(q)*.85 for q in np.linspace(0,2*math.pi,9)[:-1]])
        P.append(P[0]);V,F=grid(np.array(P));m.add(V,F,bone('head',len(V)),HAT if k!=4 or not plume else SASH)
    t=np.linspace(0,2*math.pi,24,endpoint=False);P=np.array([[[c[0]+rx*math.cos(a)*math.cos(e),c[1]+ry*math.sin(a)*math.cos(e),z0+.05+.095*big*math.sin(e)] for a in t] for e in np.linspace(0,1.57,7)]);V,F=grid(P);m.add(V,F,bone('head',len(V)),HAT)
    if plume:
        b=np.array([.0,c[1]-ry-.035,z0+.07]);V,F=tube([b,b+[0,-.004,.03],b+[0,.0,.06]],[.016,.02,.004],10);m.add(V,F,bone('head',len(V)),GOLD)
        V,F=tube([b+[0,0,.05],b+[.004,.01,.11],b+[.012,.04,.16],b+[.02,.08,.18]],[.004,.018,.02,.003],8);m.add(V,F,bone('head',len(V)),EYEW)
def tricorne(m):
    z=EZ[2]+.062;c=BV[(BV[:,2]>EZ[2]+.05)][:,1].mean();hs=BV[(BV[:,2]>z)&(BV[:,2]<z+.03)];rx=np.ptp(hs[:,0])/2+.01;ry=np.ptp(hs[:,1])/2+.01
    t=np.linspace(0,2*math.pi,60,endpoint=False);P=[]
    for e in np.linspace(1.5,0,7): P.append([[rx*math.cos(a)*math.cos(e)**.5,c+ry*math.sin(a)*math.cos(e)**.5,z+.095*math.sin(e)] for a in t])
    for s in np.linspace(.12,1,7):
        P.append([[(rx+w*s*.6*(1.0+.5*(1-up)))*math.cos(a),c+(ry+w*s*.6*(1.0+.5*(1-up)))*math.sin(a),z+.105*up*s**1.2+.006] for a in t for up,w in [(abs(math.sin(1.5*(a+math.pi/2)))**.7,.11)]])
    V,F=grid(np.array(P));m.add(V,F,bone('head',len(V)),HAT)
    top=np.array(P[-1]);V,F=tube(np.vstack([top,top[:1]]),.0045,6);m.add(V,F,bone('head',len(V)),EYEW)
def strands(m,n=1500,L=.05,mat=HAIR,seed=3):
    d=EZ[2]-V2[:,2];x=abs(V2[:,0]);f=np.isin(DOM2,['head','neck'])&(V2[:,1]<EZ[1]+.08)&(N2[:,1]<.4)
    low=(d>.088)&(d<.135)&(x<.07);side=(d>.04)&(d<=.10)&(x>.048+.10*np.maximum(.083-d,0))
    c=np.nonzero(f&(low|side))[0];rng=np.random.RandomState(seed);A=[];Fs=[];k=0
    for i in rng.choice(c,n):
        p=V2[i];nn=N2[i];l=L*(.35+.75*rng.rand())*(1.0 if d[i]>.085 else .4);j=rng.randn(3)*.12
        p1=p+(nn*.6+[0,-.1,-.6]+j)*l*.5;p2=p1+(nn*.12+[0,.0,-1.]+j)*l*.7+np.array([-p[0]*.25,0,0]);w=.0022
        t=nrm(np.cross(nn,[0,0,1])+j)*w;A+=[p-t,p+t,p1+t,p1-t,p2];Fs+=[[k,k+1,k+2,k+3],[k+3,k+2,k+4,-1]];k+=5
    m.add(np.array(A),np.array(Fs),bone('head',k),mat)
def facehair(m,beard=True,mous=True,mat=HAIR):
    d=EZ[2]-V2[:,2];x=abs(V2[:,0]);f=np.isin(DOM2,['head','neck'])&(V2[:,1]<EZ[1]+.085);rnd=np.random.RandomState(1).rand(len(V2));fr=N2[:,1]<.5
    arc=d+.022-.10*np.maximum(x-.035,0);m.add(*sub(f&(abs(arc)<.0055)&(x>.012)&(x<.055)&(N2[:,1]<0),.0025+.002*rnd,0,True),mat)
    if mous: m.add(*sub(f&(abs(d-.058-.25*np.maximum(x-.02,0))<.0075)&(x<.040)&(x>.002)&fr,.003+.005*rnd,0,True),mat)
    if beard: m.add(*sub(f&fr&(((d>.083)&(d<.14)&(x<.07))|((d>.045+.02*rnd)&(d<.135)&(x>.040+.12*np.maximum(.083-d,0)))),.006+.009*rnd,1,True),mat)
FAST=['index','middle','ring','little','thumb']
def is_hand(): return np.array([d.startswith('hand') or d[:5] in('index','middl','ring1','ring2','ring3','littl','thumb') for d in DOM])
HAND=is_hand()
def dom(*p): return np.array([any(d.startswith(q) for q in p) for d in DOM])
def build(kind):
    m=Mesh();z=BV[:,2];zc=1.0
    torso=dom('spine','shoulder','hips','neck');z2=V2[:,2];x2=V2[:,0];t2=np.char.startswith(DOM2,'spine')|np.char.startswith(DOM2,'shoulder')|np.char.startswith(DOM2,'hips');arms=dom('upper_arm','forearm');uarm=dom('upper_arm');legs=dom('thigh','shin');feet=dom('foot')
    neckcut=z<1.445+.42*(BV[:,1]+.05)
    if kind in('sepoy','british','clive','officer'):
        top=(torso|arms)&(z>.93)&neckcut
        bare=dom('head','neck','forearm')|HAND
        if kind=='sepoy':   # red jacket, short white drawers, bare legs, sandals
            m.add(*sub(bare|((z>1.36)&torso)|dom('thigh','shin','foot')),SKIN)
            m.add(*sub(top,.014,9),CLOTH);m.add(*sub((dom('hips','spine')&(z<1.07))|(dom('thigh')&(z>.56)),.022,4),CLOTH2)
            m.add(*skirt(1.02,.80,(.185,.14),(.215,.175),gap=14),CLOTH)
            m.add(*sub(feet&(z<.045),.006),LEATHER);turban(m,.92);facehair(m,beard=False)
        else:
            m.add(*sub(bare|((z>1.36)&torso)),SKIN);m.add(*sub(top,.018,9),CLOTH);m.add(*sub((dom('hips','spine')&(z<1.07))|(dom('thigh','shin')&(z>.44)),.012,3),CLOTH2)
            m.add(*sub(dom('thigh','shin','foot')&(z<.52)&(z>.09),.010,2),CLOTH2);m.add(*sub(feet|(dom('shin')&(z<.1)),.012,1),LEATHER)
            m.add(*skirt(1.03,.56,(.19,.145),(.27,.24),gap=34),CLOTH);tricorne(m)
            V,F,W=sub(dom('forearm')&(z<1.03)&~HAND,.024,2);m.add(V,F,W,CLOTH2)   # turned-back cuffs
            cz=z2-1.445-.42*(V2[:,1]+.05);m.add(*sub((cz>-.03)&(cz<.028)&np.isin(DOM2,['neck','spine2','head']),.016,3,True),EYEW);facehair(m,beard=False,mous=False)
        # crossbelts and waistbelt
        for s in(1,-1):
            q=abs(x2*s*.80-(z2-1.19)*.62)<.021;m.add(*sub(q&t2&(z2>.98)&(z2<1.42),.024,4,True),EYEW)
        m.add(*sub(t2&(abs(z2-1.02)<.026),.030,4,True),EYEW)
        V,F=boxm((-.19,.06,.92),(.05,.16,.12));m.add(V,F,bone('hips',len(V)),LEATHER)
    else:               # Nawab's men: jama robe, sash, turban
        rich=kind=='mirjafar'
        m.add(*sub(dom('head','neck')|((z>1.36)&torso)|HAND|dom('forearm','foot','shin')),SKIN)
        m.add(*sub((torso|arms)&(z>.95)&neckcut,.021 if not rich else .024,12),CLOTH)
        m.add(*sub(dom('hips','thigh','shin')&(z>.10)&(z<1.0),.016,3),CLOTH2)
        m.add(*skirt(1.05,.40 if not rich else .30,(.185,.15),(.33,.30),npl=20,pleat=.009),CLOTH)
        m.add(*sub(feet|(dom('shin')&(z<.09)),.009,1),LEATHER)
        m.add(*sub(torso&(abs(z-1.035)<.055),.034,2),SASH)
        V,F=tube([(.04,-.17,1.03),(.05,-.20,.92),(.045,-.215,.80),(.05,-.22,.70)],[.02,.03,.034,.038],8);m.add(V,F,bone('hips',len(V)),SASH)
        turban(m,1.25 if rich else 1.0+.0,plume=rich);facehair(m,beard=kind=='nawab' or rich);strands(m,2600,.075) if rich else None
        if rich:
            m.add(*sub((abs(x2)<.011)&(V2[:,1]<0)&t2&(z2>1.06)&(z2<1.41),.026,2,True),GOLD);m.add(*sub((abs(z2-1.445-.42*(V2[:,1]+.05)+.02)<.010)&t2,.024,2,True),GOLD)
            t=np.linspace(math.pi,2*math.pi,24)
            for k in range(3): V,F=tube(np.stack([.075*np.cos(t)*(1+.25*k),-.135-.03*k+0*t+.12*(1-np.abs(np.sin(t))),1.44+(.05+.055*k)*np.sin(t)],1),.0055,6);m.add(V,F,bone('spine2',len(V)),EYEW)
    for e,f in((D['e0'],D['f0']),(D['e1'],D['f1'])):
        c=e.mean(0);r=np.linalg.norm(e-c,axis=1).max();fc=np.array([e[[i for i in q if i>=0]].mean(0) for q in f])-c
        dark=(fc[:,1]<0)&(np.hypot(fc[:,0],fc[:,2])<r*.47);m.add(e,f,bone('head',len(e)),np.where(dark,EYED,EYEW))
        cc=e.mean(0);lv=cc+(e-cc)*1.07+[0,-.0006,0];zz=(lv[np.maximum(f,0)][:,:,2]*(f>=0)).sum(1)/(f>=0).sum(1)-cc[2]
        lk=np.where(zz>r*.22,zz,0)+np.where(zz<-r*.55,-zz,0)>0;m.add(lv,f[lk],bone('head',len(lv)),SKIN)      # upper and lower lids
    return m.done()
# ---- weapons: local +X from butt to muzzle, +Z up
def musket(L=1.45,bay=True):
    m=Mesh();o=lambda V:np.zeros((len(V),1))
    P=[];
    for x,h,w,zc in[(0,.115,.04,-.055),(.03,.12,.042,-.055),(.2,.075,.038,-.028),(.30,.045,.034,-.006),(.36,.05,.036,.0),(.55,.05,.036,-.002),(.8,.035,.03,-.004),(L-.12,.026,.026,-.002)]:
        P.append([[x,w/2*math.cos(a),zc+h/2*math.sin(a)] for a in np.linspace(0,2*math.pi,10,endpoint=False)])
    V,F=grid(np.array(P));m.add(V,F,o(V),WOOD);V,F=boxm((-.003,0,-.055),(.012,.038,.11));m.add(V,F,o(V),METAL)
    V,F=tube([(.40,0,.022),(L,0,.016)],[.014,.011],10);m.add(V,F,o(V),METAL);V,F=boxm((.40,-.022,.012),(.13,.01,.03));m.add(V,F,o(V),METAL)
    V,F=tube([(.40,-.026,.02),(.375,-.03,.05),(.40,-.03,.07)],.006,6);m.add(V,F,o(V),METAL)
    if bay: V,F=tube([(L-.05,0,-.01),(L+.05,0,-.028),(L+.40,0,-.018)],[.008,.009,.002],6);m.add(V,F,o(V),METAL)
    return m.done()
def place(m,pos,d,u=(0,0,1)):
    d=nrm(d);y=nrm(np.cross(u,d));z=np.cross(d,y);return m.V@np.stack([d,y,z])+np.asarray(pos)
# ---- posing
REST=T-H
def frame(h,n): h=nrm(h);n=np.asarray(n,float);n=nrm(n-h*(n@h));return np.stack([h,n,np.cross(h,n)],1)
PALM={}
for _s in 'LR':
    _k=nrm(H[IX[f'index1.{_s}']]-H[IX[f'little1.{_s}']]);_n=nrm(np.cross(REST[IX[f'hand.{_s}']],_k));PALM[_s]=_n if _n[0]*(1 if _s=='R' else -1)>0 else -_n
def fk(loc=None,ik=None,root=(0,0,0),rR=None,hands=None):
    """loc:{bone:3x3 in char axes relative to parent}; ik:{'arm.R':(target,pole),'leg.L':...}"""
    loc=loc or {};ik=ik or {};hands=hands or {};R=[None]*NB;P=np.zeros((NB,3));rR=np.eye(3) if rR is None else rR
    chain={'upper_arm':('arm','forearm','hand'),'thigh':('leg','shin','foot')}
    for i,n in enumerate(NAMES):
        p=PAR[i]
        if p<0: P[i]=H[i]+np.asarray(root);R[i]=rR@loc.get(n,np.eye(3));continue
        P[i]=P[p]+R[p]@(H[i]-H[p])
        if R[i] is not None: continue
        R[i]=R[p]@loc.get(n,np.eye(3));b=n.split('.')
        if b[0] in chain and chain[b[0]][0]+'.'+b[1] in ik:
            tgt,pole=ik[chain[b[0]][0]+'.'+b[1]];j,k=IX[chain[b[0]][1]+'.'+b[1]],IX[chain[b[0]][2]+'.'+b[1]]
            a,c=np.linalg.norm(H[j]-H[i]),np.linalg.norm(H[k]-H[j]);v=np.asarray(tgt,float)-P[i];d=min(np.linalg.norm(v),(a+c)*.999);v=nrm(v)
            x=(a*a-c*c+d*d)/(2*d);h=math.sqrt(max(a*a-x*x,0));pl=np.asarray(pole,float);pl=nrm(pl-v*(pl@v));E=P[i]+v*x+pl*h;W=P[i]+v*d
            R[i]=align(R[p]@(H[j]-H[i]),E-P[i])@R[p];R[j]=align(R[i]@(H[k]-H[j]),W-E)@R[i]
            hd=hands.get(n[-1])
            if hd is not None and b[0]=='upper_arm': R[k]=frame(*hd)@frame(REST[k],PALM[n[-1]]).T
            if b[0]=='thigh': R[k]=rR.copy()
    return np.array(R),P
def curl(loc,s,deg):
    ax=nrm(H[IX[f'index1.{s}']]-H[IX[f'little1.{s}']])*(1 if s=='R' else -1)
    for f in FAST[:4]:
        for k,q in((1,.9),(2,1),(3,.7)): loc[f'{f}{k}.{s}']=rot(ax,deg*q)
    for k in(1,2): loc[f'thumb{k}.{s}']=rot(ax,deg*.35)
    return loc
def skin(m,pose):
    R,P=pose;out=np.zeros_like(m.V)
    for b in range(NB):
        w=m.W[:,b];i=np.nonzero(w>1e-4)[0]
        if len(i): out[i]+=w[i,None]*((m.V[i]-H[b])@R[b].T+P[b])
    return out
def to_mesh(name,V,F,M,mats,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],[[int(i) for i in f if i>=0] for f in F]);
    for a in mats: me.materials.append(a)
    me.polygons.foreach_set('material_index',M.astype(np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update();return me
# pose library: returns (pose, musket placement or None)
def P_gun(loc,butt,d,root=(0,0,0),legs=None,g=(.34,.80),u=(0,0,1),rR=None,poleR=(-1,.4,-.6),poleL=(.6,.1,-1)):
    d=nrm(d);curl(loc,'R',62);curl(loc,'L',58);ik=dict(legs or {})
    butt=np.asarray(butt,float);y=nrm(np.cross(u,d));up=np.cross(d,y)   # y = gun's left (+X when level, facing -Y)
    hR,nR=nrm(d*.8-up*.45),y;hL,nL=nrm(-y*.75+d*.55),up
    gR=butt+d*g[0]-up*.03;gL=butt+d*g[1]-up*.035
    ik['arm.R']=(gR-hR*.085-nR*.035,poleR);ik['arm.L']=(gL-hL*.075-nL*.03,poleL)
    return fk(loc,ik,root,rR,{'R':(hR,nR),'L':(hL,nL)}),(butt,d,u)
def stance(l=(.12,-.10),r=(-.13,.16),drop=.03):
    return {'leg.L':((l[0],l[1],H[IX['foot.L']][2]),(0.1,-1,0)),'leg.R':((r[0],r[1],H[IX['foot.R']][2]),(-.1,-1,0))},(0,0,-drop)
def aim(t=0,kick=0,breath=0):
    legs,root=stance();loc={'spine2':rot('z',-22)@rot('x',4-7*kick),'head':rot('z',20)@rot('y',-12)@rot('x',10)}
    return P_gun(loc,(-.13,-.15+.05*kick,1.355+.004*breath),(.03,-1,.02+.10*kick),root,legs)
def ready(sway=0):
    legs,root=stance((.11,-.05),(-.12,.06),.015)
    return P_gun({'spine2':rot('z',5*sway),'head':rot('z',14*sway)},(-.22,-.17,.93),(.55,-.08,.83),root,legs,g=(.30,.68),u=(0,-1,0))
def march(ph,gun=True,amp=26):
    s=math.sin(ph);loc={}
    def leg(q): return amp*math.sin(q),max(0,math.sin(q+1.15))*46+6
    for sd,q in(('L',ph),('R',ph+math.pi)):
        f,k=leg(q);loc[f'thigh.{sd}']=rot('x',-f-4);loc[f'shin.{sd}']=rot('x',k);loc[f'foot.{sd}']=rot('x',-k*.25+f*.3)
    loc['spine2']=rot('z',-5*s)@rot('x',3);root=(0,0,-.02-.018*math.cos(2*ph))
    if gun:   # shouldered on the left, right arm swings
        curl(loc,'R',45);curl(loc,'L',70);loc['upper_arm.R']=rot('x',22*-s)@rot('y',-22);loc['forearm.R']=rot('x',-14)
        b=np.array([.17,-.20,.93+root[2]]);d=nrm((-.02,.42,1));return fk(loc,{'arm.L':(b+np.array([.02,.03,.02]),(.5,1,-.3))},root),(b,d,(0,-1,.4))
    for sd,g in(('R',-1),('L',1)): loc[f'upper_arm.{sd}']=rot('x',26*s*(-1 if sd=='R' else 1)*-1*-1)@rot('y',g*20);loc[f'forearm.{sd}']=rot('x',-22);curl(loc,sd,40)
    return fk(loc,{},root),None
