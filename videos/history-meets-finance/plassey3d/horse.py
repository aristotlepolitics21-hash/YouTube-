"""Procedural riding horse: smooth-union capsules -> marching cubes -> capsule weights. Faces -Y."""
from people import *
import os
J={'pel':(0,.62,1.36),'loin':(0,.25,1.33),'rib':(0,-.15,1.30),'wither':(0,-.45,1.38),'chest':(0,-.62,1.22),'n1':(0,-.85,1.62),'poll':(0,-1.02,1.93),'muz':(0,-1.42,1.60),'dock':(0,.86,1.42)}
SEG=[]  # a,b,ra,rb,bone
def S(a,b,ra,rb,bn,k=1): SEG.append((np.array(a,float),np.array(b,float),ra,rb,bn))
S(J['pel'],J['loin'],.25,.245,'body');S(J['loin'],J['rib'],.25,.285,'body');S(J['rib'],J['chest'],.285,.21,'body');S((0,-.38,1.42),(0,-.5,1.38),.17,.19,'body');S((0,.72,1.36),(0,.62,1.30),.22,.24,'body')
S((0,-.60,1.38),J['n1'],.155,.095,'neck');S(J['n1'],(0,-.98,1.88),.095,.07,'neck');S((0,-.58,1.24),(0,-.84,1.54),.12,.08,'neck');S((0,-.42,1.50),(0,-.72,1.74),.06,.055,'neck')
S(J['poll'],(0,-1.12,1.85),.06,.082,'head');S((0,-1.12,1.85),(0,-1.36,1.63),.080,.050,'head');S((0,-1.36,1.63),(0,-1.45,1.55),.052,.050,'head');S((0,-1.07,1.76),(0,-1.24,1.655),.068,.035,'head');S((0,-1.40,1.55),(0,-1.42,1.52),.036,.034,'head')
for sx in(-1,1):
    t='LR'[sx<0]
    S((sx*.045,-1.0,1.98),(sx*.062,-1.03,2.10),.026,.006,'head')
    S((sx*.15,-.50,1.20),(sx*.17,-.44,.95),.15,.095,'fu'+t);S((sx*.17,-.44,.95),(sx*.165,-.46,.56),.088,.052,'fu'+t);S((sx*.165,-.46,.56),(sx*.165,-.46,.18),.05,.034,'fl'+t);S((sx*.165,-.46,.18),(sx*.165,-.52,.09),.038,.042,'fl'+t);S((sx*.165,-.52,.075),(sx*.165,-.55,.03),.052,.064,'fl'+t)
    S((sx*.14,.60,1.22),(sx*.17,.50,.95),.20,.13,'hu'+t);S((sx*.17,.50,.95),(sx*.165,.76,.60),.11,.055,'hu'+t);S((sx*.165,.76,.60),(sx*.165,.72,.18),.05,.036,'hl'+t);S((sx*.165,.72,.18),(sx*.165,.66,.09),.038,.042,'hl'+t);S((sx*.165,.66,.075),(sx*.165,.63,.03),.052,.064,'hl'+t)
BONES=['body','neck','head','fuL','flL','huL','hlL','fuR','flR','huR','hlR','tail']
PIV={'body':(0,0,1.3),'neck':(0,-.55,1.35),'head':J['poll'],'tail':J['dock']}
for sx,t in((-1,'R'),(1,'L')): PIV.update({'fu'+t:(sx*.15,-.48,1.15),'fl'+t:(sx*.165,-.46,.56),'hu'+t:(sx*.15,.58,1.15),'hl'+t:(sx*.165,.76,.60)})
HP={'body':None,'neck':'body','head':'neck','tail':'body',**{a+t:'body' for a in('fu','hu') for t in 'LR'},**{'fl'+t:'fu'+t for t in 'LR'},**{'hl'+t:'hu'+t for t in 'LR'}}
def dist(P,s):
    a,b,ra,rb,_=s;ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def make():
    from skimage.measure import marching_cubes
    h=.022;lo=np.array([-.42,-1.6,-.06]);hi=np.array([.42,1.05,2.2]);ax=[np.arange(l,u,h) for l,u in zip(lo,hi)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    k=42.;acc=0
    for s in SEG: acc=acc+np.exp(-k*dist(G,s))
    f=-np.log(np.maximum(acc,1e-30))/k;V,F,_,_=marching_cubes(f,0);V=V*h+lo;F=F[:,::-1]
    W=np.zeros((len(V),len(BONES)))
    for s in SEG: W[:,BONES.index(s[4])]+=np.exp(-30*dist(V,s))
    W/=W.sum(1,keepdims=True);F=np.hstack([F,-np.ones((len(F),1),int)]);fc=V[F[:,:3]].mean(1)
    M=np.where((fc[:,2]<.075),1,np.where((fc[:,2]<.2),3,0))
    parts=[(V,F,W,M)]
    def b(n,k): w=np.zeros((k,len(BONES)));w[:,BONES.index(n)]=1;return w
    # eyes
    for sx in(-1,1):
        t=np.linspace(0,2*math.pi,14,endpoint=False);P=np.array([[[sx*.072+.022*math.cos(e)*math.cos(a),-1.165+.026*math.cos(e)*math.sin(a),1.845+.022*math.sin(e)] for a in t] for e in np.linspace(-1.5,1.5,8)]);v,f=grid(P);parts.append((v,f,b('head',len(v)),1))
    rng=np.random.RandomState(2)
    # mane and tail strands
    for i in range(150):
        s=rng.rand();p=np.array([0,-.46,1.545])*(1-s)+np.array([0,-1.0,1.985])*s;p[1]+=.0;q=.10+.10*rng.rand();sd=.10+.05*rng.rand()
        v,f=tube([p+[-.01,0,-.02],p+[.05,.02,.02],p+[sd,.03,-q*.7],p+[sd*1.02,.02+.03*rng.randn(),-q*1.9]],[.012,.014,.011,.002],5);w=b('neck',len(v))
        if s>.85: w=b('head',len(v))
        parts.append((v,f,w,1))
    for i in range(110):
        a=rng.randn(2)*.03;v,f=tube([(a[0]*.5,.84,1.45),(a[0],.95+a[1],1.38),(a[0]*1.8,1.0+a[1]*1.6,1.05),(a[0]*2.2,.98+a[1]*2,.62+.12*rng.randn())],[.014,.016,.013,.002],5);parts.append((v,f,b('tail',len(v)),1))
    # saddle cloth, saddle, girth, breast strap, bridle, reins
    n=70;P=[]
    for y in np.linspace(-.36,.42,16):
        row=[]
        for a in np.linspace(-1.12,1.12,28)*1.25:
            d=np.array([math.sin(a),0,math.cos(a)]);r=.2
            for _ in range(40):
                g=np.array([0,y,1.27])+d*r;e=-math.log(sum(math.exp(-k*float(dist(g,s))) for s in SEG))/k
                r-=e*.9
            row.append(np.array([0,y,1.27])+d*(r+.022))
        P.append(row)
    P=np.array(P);v,f=grid(P,False);nc=P.shape[1]-1;mt=np.array([5 if (i%nc in(0,1,nc-1,nc-2) or i//nc in(0,14)) else 2 for i in range(len(f))]);parts.append((v,f,b('body',len(v)),mt))
    P2=P[4:12,8:20]+np.array([0,0,.02]);P2[0,:,2]+=.09;P2[1,:,2]+=.04;P2[-1,:,2]+=.09;P2[-2,:,2]+=.04;v,f=grid(P2,False);parts.append((v,f,b('body',len(v)),4))
    t=np.linspace(0,2*math.pi,30);
    def ring(c,rx,rz,ty,bn,r=.012,m=4):
        pts=np.stack([c[0]+rx*np.cos(t),c[1]+ty*np.sin(t),c[2]+rz*np.sin(t)],1);v,f=tube(pts,r,6);parts.append((v,f,b(bn,len(v)),m))
    def wrap(c,nm,bn,r=.011,m=4,off=.004):      # strap shrink-wrapped on the body around plane normal nm
        nm=nrm(nm);a=nrm(np.cross(nm,[1,0,0]));q=np.cross(nm,a);pts=[]
        for th in np.linspace(0,2*math.pi,40):
            d=math.cos(th)*a+math.sin(th)*q;rr=.12
            for _ in range(40):
                g=np.array(c)+d*rr;rr+=-.8*(-math.log(sum(math.exp(-k*float(dist(g,s))) for s in SEG))/k)
            pts.append(np.array(c)+d*(rr+off))
        v,f=tube(pts,r,6);parts.append((v,f,b(bn,len(v)),m));return pts
    n1=wrap((0,-1.31,1.67),(0,-.74,-.67),'head');wrap((0,-1.10,1.84),(0,-.35,-.94),'head');wrap((0,-1.05,1.90),(0,-.95,.3),'head')
    wrap((0,-.60,1.28),(0,-.85,-.52),'body',.017,5);wrap((0,-.28,1.28),(0,1,0),'body',.02,4)
    for sx in(-1,1): v,f=tube([(sx*.065,-1.31,1.66),(sx*.13,-.95,1.60),(sx*.12,-.60,1.64),(sx*.05,-.42,1.68)],.007,6);w=b('neck',len(v));w[:6]=b('head',6);parts.append((v,f,w,4))
    m=Mesh()
    for v,f,w,mm in parts:
        f=np.asarray(f)
        m.add(v,f,w,mm)
    return m.done()
HC=os.path.expanduser('~/pl/horse.npz')
def load():
    if not os.path.exists(HC): m=make();np.savez(HC,V=m.V,F=m.F,W=m.W,M=m.M)
    d=np.load(HC);m=Mesh();m.V,m.F,m.W,m.M=d['V'],d['F'],d['W'],d['M'];return m
def hpose(m,loc,root=(0,0,0)):
    R={};P={};out=np.zeros_like(m.V)
    for b in ['body','neck','head','tail','fuL','huL','fuR','huR','flL','hlL','flR','hlR']:
        p=HP[b];pv=np.array(PIV[b],float)
        if p is None: R[b]=loc.get(b,np.eye(3));P[b]=pv+root
        else: R[b]=R[p]@loc.get(b,np.eye(3));P[b]=P[p]+R[p]@(pv-np.array(PIV[p],float))
        w=m.W[:,BONES.index(b)];i=np.nonzero(w>1e-4)[0];out[i]+=w[i,None]*((m.V[i]-pv)@R[b].T+P[b])
    return out,R,P
def idle(t,seed=0):
    s=lambda f,p=0:math.sin(2*math.pi*f*t+p+seed*2.1)
    return {'neck':rot('x',3.5*s(.23)+1.5*s(.61)),'head':rot('x',3*s(.31,1)+4*max(0,s(.4,2))**6)@rot('z',4*s(.17)),'tail':rot('y',9*s(.45))@rot('x',5*s(.3)),'body':rot('x',.4*s(.25))}
def gait(ph,amp=24):
    d={'neck':rot('x',3*math.sin(2*ph)),'tail':rot('x',8)}
    for n,o in(('fuL',0),('huR',.3),('fuR',math.pi),('huL',math.pi+.3)):
        q=ph+o;d[n]=rot('x',-amp*math.sin(q));k=max(0,math.cos(q))*(48 if n[0]=='f' else -34);d[n[0]+'l'+n[2]]=rot('x',k)
    return d
def seat(pose_fn=None): pass
