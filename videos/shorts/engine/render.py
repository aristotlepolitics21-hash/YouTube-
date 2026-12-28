"""3D shots for "How a motorbike engine works" (Hindi Short). Reuses helpers in ../submarine and ../pressure-cooker.
usage: render.py OUT_DIR WIDTH SAMPLES START_FRAME END_FRAME [STEP] [OFFSET]"""
import sys,os,math,random,importlib.util
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location("cook",HERE+"/../pressure-cooker/render.py"); Q=importlib.util.module_from_spec(sp); sp.loader.exec_module(Q)
from mathutils import Vector
K=Q.K; bpy,C,N=K.bpy,K.bpy.context,K.N
sm,mix,vm,obj,empty,loft,box,tube,ball,arrow,glow,mat,val,setv,area,camera,Pts,env,c4=(getattr(K,k) for k in "sm mix vm obj empty loft box tube ball arrow glow mat val setv area camera Pts env c4".split())
rev,steel,S,Puffs=Q.rev,Q.steel,Q.S,Q.Puffs
FPS=24; END=58.4; PI=math.pi; rad=math.radians; TAU=2*PI
SHOTS=[("hook",0,4.3),("fire",4.3,6.55),("alu",6.55,10.8),("notmelt",10.8,12.95),("dive",12.95,14.1),("intake",14.1,18.5),("comp",18.5,22.75),("spark",22.75,27.1),("push",27.1,29.2),("exhaust",29.2,33.3),("four",33.3,38.0),("fly",38.0,44.15),("secret",44.15,46.5),("ms",46.5,48.8),("heat",48.8,53.1),("end",53.1,END)]
BANG=25.95
# ---------- engine: bore radius 1, crank radius 1, crank axis = y, cut open at y=0 (camera at -y) ----------
ROD=3.4; CROWN=.6
def pinz(th): return math.cos(th)+math.sqrt(ROD*ROD-math.sin(th)**2)
def roof(x): return 5.62-.5*np.abs(x)
def extr(name,pts,y0,y1,m,face,parent):
    n=len(pts); v=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]
    obj(name,v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],m,False,parent); return obj(name+"f",[(x,y0-.002,z) for x,z in pts],[tuple(range(n))],face,False,parent)
def alloy(name,col=(.62,.63,.64),rough=.42):
    def b(n):
        nz=n("ShaderNodeTexNoise",Vector=n("ShaderNodeTexCoord").outputs["Object"],Scale=14.0,Detail=4.0).outputs[0]
        return n("ShaderNodeBsdfPrincipled",Base_Color=n.col(nz,c4(tuple(x*.75 for x in col)),c4(col)),Metallic=.75,Roughness=n.m("ADD",rough-.1,n.m("MULTIPLY",nz,.2)),Normal=n("ShaderNodeBump",Strength=.12,Distance=.02,Height=nz))
    return mat(name,b,False)
def bez(ps,k=8):
    p=np.array(ps,float); t=np.linspace(0,1,k)[:,None]; return [tuple(q) for q in (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]]
def pipe(name,path,r,m,parent=None,half=False,k=20,cap=False):
    P=[Vector(p) for p in path]; rs=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=Vector((0,1,0)); u=(u-d*u.dot(d)).normalized() if abs(d.y)<.95 else Vector((1,0,0)); w=d.cross(u); rr=r[i] if isinstance(r,(list,tuple)) else r
        rs.append([p+(u*math.sin(a)+w*math.cos(a))*rr for a in (np.linspace(0,PI,k) if half else np.linspace(0,TAU,k,False))])
    v,f=loft(rs,cap); 
    if half: f=[q for q in f if not(len(q)==4 and q[0]%k==k-1)]
    return obj(name,v,f,m,True,parent)
def heatmat(name,z0,z1,base=(.70,.71,.73)):
    """aluminium that glows from the top down when 'hot' rises"""
    def b(n):
        g=n("ShaderNodeTexCoord").outputs["Object"]; z=n("ShaderNodeSeparateXYZ",i0=g).outputs[2]; nz=n("ShaderNodeTexNoise",Vector=g,Scale=5.0,Detail=3.0).outputs[0]; h=val(n,"hot",0.)
        e=n.m("MULTIPLY",n.step(n.m("ADD",z,n.m("MULTIPLY",n.m("SUBTRACT",nz,.5),.35)),z0,z1),h); c=n.col(e,(.9,.012,.0,1),(1,.16,.004,1))
        return n("ShaderNodeBsdfPrincipled",Base_Color=n.col(n.m("MINIMUM",n.m("MULTIPLY",e,1.6),1.0),c4(base),(.10,.02,.01,1)),Metallic=.7,Roughness=.32,Emission_Color=c,Emission_Strength=n.m("MULTIPLY",e,1.15))
    return mat(name,b,False)
def make_piston(P,hm):
    prof=[(0,CROWN),(.90,CROWN),(.965,CROWN-.05)]
    for z in(.44,.30,.16): prof+=[(.965,z),(.905,z),(.905,z-.055),(.965,z-.055)]
    prof+=[(.965,-.50),(.86,-.52),(.86,-.1),(0,-.05)]; o=rev("piston",prof,hm,parent=P,k=64); ring=steel("ring",(.35,.36,.38),.2)
    for z in(.44,.30,.16): rev("ring",[(.90,z-.008),(.982,z-.008),(.982,z-.047),(.90,z-.047)],ring,parent=P,k=64)
    tube("pin",(0,-.99,0),(0,.95,0),.24,.24,steel("pinm",(.8,.8,.8),.15),P,28); tube("pinh",(0,-1.0,0),(0,-.9,0),.12,.12,S("dark",(.02,.02,.02),.6),P,20); return o
class Engine:
    def __init__(s,parent=None,case=True,gas=True,gs=1.0,fly=False,ports=True,webs=True):
        G=s.G=empty("eng",parent); al=alloy("alloy"); face=s.face=S("cutface",(.80,.40,.13),.5,.15,.10); dark=S("dk",(.05,.045,.045),.7); st=steel("est",(.72,.73,.75),.2)
        s.fin=heatmat("finm",0,.01,(.55,.56,.58)); s.wall=s.fin
        lp=[(1.0,1.65),(1.0,5.1),(1.25,5.1)]
        for i in range(8): z=4.86-i*.36; lp+=[(1.78,z),(1.78,z-.10),(1.22,z-.12)]
        lp+=[(1.22,1.65)]; rev("cyl",lp,s.fin,True,face,G,64,False)
        # head: two ports, pent roof, plug hole
        A=bez([(-.14,5.55),(-.30,5.95),(-.80,6.50),(-1.78,6.58)]); B=bez([(-.86,5.19),(-1.0,5.60),(-1.3,5.86),(-1.78,5.90)]); fl=lambda L:[(-x,z) for x,z in L]
        top=[(-1.78,6.95),(-1.45,6.95)]+[p for i in range(6) for p in((-1.45+i*.52,7.35),(-1.33+i*.52,7.35),(-1.33+i*.52,6.95),(-1.45+(i+1)*.52,6.95))][:-1]+[(1.78,6.95)]
        extr("hA",A+top+fl(A)[::-1]+[(0,5.62)],0,1.35,al,face,G)
        for L in(B,fl(B)): e=1 if L[0][0]>0 else -1; extr("hB",L+[(e*1.78,5.1),(e*1.0,5.1)],0,1.35,al,face,G)
        obj("hback",[(-1.75,1.0,5.05),(1.75,1.0,5.05),(1.75,1.0,6.9),(-1.75,1.0,6.9)],[(0,1,2,3)],dark,False,G)
        if ports:
            ip=[(-1.78,0,6.24),(-2.3,0,6.26),(-3.4,0,6.4)]; ep=[(1.78,0,6.24)]+[(x,0,z) for x,z in bez([(2.0,6.24),(2.9,6.2),(2.95,5.4),(2.95,4.4)],12)]+[(2.95,0,-3)]
            pipe("ip",ip,.36,S("rubber",(.03,.03,.035),.5),G,True); pipe("ep",ep,.36,steel("chrome",(.75,.62,.50),.18),G,True)
        s.V=[]
        for e in(-1,1):
            d=Vector((e*.447,0,.894)); o=empty("valve",G); s.V.append((o,d)); c=Vector((e*.5,0,5.37)); vm_=steel("vst",(.85,.80,.72),.18); q=lambda t:c+d*t
            tube("vh",q(0),q(.07),.40,.40,vm_,o,28); tube("vn",q(.07),q(.30),.36,.07,vm_,o,28); tube("vs",q(.25),q(2.15),.06,.06,vm_,o,14); tube("vc",q(2.12),q(2.24),.27,.27,vm_,o,20)
            hx=[q(1.72+.40*i/60)+Vector((math.cos(i*TAU/12)*.894*.2,math.sin(i*TAU/12)*.2,-e*math.cos(i*TAU/12)*.447*.2)) for i in range(61)]; pipe("sp",hx,.032,S("spring",(.85,.12,.03),.35,.3),G,k=8)
        w=S("ceram",(.93,.92,.88),.25); tube("pl",(0,-.02,5.66),(0,-.02,6.25),.13,.15,st,G); tube("plh",(0,-.02,6.25),(0,-.02,6.5),.25,.25,st,G,6); tube("plc",(0,-.02,6.5),(0,-.02,7.55),.14,.11,w,G); tube("plt",(0,-.02,7.55),(0,-.02,7.8),.08,.08,st,G); tube("ple",(0,-.02,5.46),(0,-.02,5.7),.03,.03,w,G,10); pipe("plg",[(.11,-.02,5.68),(.11,-.02,5.38),(.0,-.02,5.36)],.026,st,G,k=8)
        cb=[(0,-.02,7.75),(0,-.02,8.2),(-.25,.2,8.7),(-1.2,.6,9.1),(-3.4,1.2,9.0)]; pipe("cable",cb,.09,S("cab",(.02,.02,.022),.4),G,k=12)
        s.hm=heatmat("pist",.0,.62); P=s.P=empty("P",G); make_piston(P,s.hm)
        R=s.R=empty("R",G); rm=steel("rodm",(.62,.63,.66),.25); tube("big",(0,-.20,0),(0,.20,0),.46,.46,rm,R,36); tube("bigp",(0,-.42,0),(0,.42,0),.27,.27,steel("jp",(.88,.88,.88),.12),R,28)
        extr("shank",[(-.30,.2),(.30,.2),(.17,ROD-.2),(-.17,ROD-.2)],-.13,.13,rm,rm,R); extr("shg",[(-.14,.62),(.14,.62),(.07,ROD-.45),(-.07,ROD-.45)],-.145,-.10,S("shg",(.16,.16,.17),.4,.6),S("shg2",(.16,.16,.17),.4,.6),R); tube("sml",(0,-.16,ROD),(0,.16,ROD),.36,.36,rm,R,30)
        W=s.W=empty("W",G); wm=steel("web",(.42,.43,.46),.3)
        a=np.linspace(PI*.93,TAU+PI*.07,26); webp=[(1.38*math.cos(q),1.38*math.sin(q)) for q in a]+[(.42*math.cos(q),1+.42*math.sin(q)) for q in np.linspace(.2,PI-.2,14)]; extr("web",webp,.30,.62,wm,wm,W); tube("shaft",(0,.3,0),(0,3.2,0),.33,.33,wm,W,30)
        if case:
            a=np.linspace(PI/2+.62,TAU+PI/2-.62,60); o_=[(2.0*math.cos(q),2.0*math.sin(q)) for q in a]; i_=[(1.72*math.cos(q),1.72*math.sin(q)) for q in a[::-1]]; extr("case",o_+i_,0,1.5,al,face,G)
            obj("cback",[(1.9*math.cos(q),1.0,1.9*math.sin(q)) for q in np.linspace(0,TAU,60,False)],[tuple(range(60))],S("cb",(.10,.10,.11),.5,.4),False,G)
            a=np.linspace(PI+.75,TAU-.75,24); obj("oil",[(1.72*math.cos(q),-.004,1.72*math.sin(q)) for q in a],[tuple(range(24))],glow("oil",(.95,.42,.03),.55,.8),False,G)
        s.F=None
        if fly:
            F=s.F=empty("F",W); fm=alloy("flym",(.66,.68,.72),.34); rev("fly",[(.34,-.10),(1.9,-.10),(1.95,-.36),(2.75,-.36),(2.75,.36),(1.95,.36),(1.9,.10),(.34,.10)],fm,parent=F,k=96).rotation_euler=(PI/2,0,0); F.location=(0,2.1,0)
            for i in range(6): t_=i*TAU/6; tube("fh",(1.2*math.cos(t_),-.115,1.2*math.sin(t_)),(1.2*math.cos(t_),.115,1.2*math.sin(t_)),.34,.34,S("hole",(.008,.008,.01),.8),F,28)
            s.fg=glow("fg",(1,.17,.004),1.5); s.arc=[tube("a",(2.35*math.cos(q),-.39,2.35*math.sin(q)),(2.35*math.cos(q+.17),-.39,2.35*math.sin(q+.17)),.075,.075,s.fg,F,8) for q in np.linspace(0,TAU,36,False)]
        s.gas=gas; s.ports=ports
        if gas:
            s.n=420; r=np.random.default_rng(5); s.r=r.random((3,s.n,7)); s.air=Pts(s.n,(.052*gs,),glow("air",(.10,.50,1),1.1)); s.pet=Pts(s.n,(.046*gs,),glow("pet",(1,.62,.03),1.2)); s.exh=Pts(s.n,(.055,),glow("exh",(.42,.36,.33),.65))
            s.fm=s.flame(); s.lamp=K.bpy.data.lights.new("fl","POINT"); s.lamp.color=(1,.26,.05); s.lamp.shadow_soft_size=.4; o=bpy.data.objects.new("fl",s.lamp); o.parent=G; o.location=(0,-.9,5.0); C.scene.collection.objects.link(o); s.lo=o
        s.spk=glow("spk",(.65,.85,1),6); s.sp=[tube("sk",(0,0,0),(0,0,1),.016,.016,s.spk,G,6) for _ in range(6)]; s.sb=ball("sb",(0,-.03,5.41),.10,glow("sbm",(.55,.75,1),3,.55),G); s.spark(0,0)
    def flame(s):
        def b(n):
            p=n("ShaderNodeTexCoord").outputs["Object"]; x,y,z=n("ShaderNodeSeparateXYZ",i0=p).outputs; no=n("ShaderNodeTexNoise",Vector=n("ShaderNodeVectorMath","ADD",i0=p,i1=n("ShaderNodeCombineXYZ",i1=n.m("MULTIPLY",y,3.0),i2=n.m("MULTIPLY",val(n,"t"),-1.6))),Scale=2.3,Detail=4.0).outputs[0]
            dz=n.m("SUBTRACT",z,5.45); d=n.m("SQRT",n.m("ADD",n.m("MULTIPLY",x,x),n.m("MULTIPLY",dz,dz))); w=n.m("ADD",d,n.m("MULTIPLY",n.m("SUBTRACT",no,.5),1.1)); R_=val(n,"R")
            ins=n.m("SUBTRACT",1.0,n.step(w,n.m("SUBTRACT",R_,.35),R_)); above=n.m("GREATER_THAN",z,val(n,"crown")); h=n.step(n.m("ADD",no,n.m("MULTIPLY",d,-.10)),.28,.62)
            c=n.col(h,(.85,.018,.0,1),(1,.30,.012,1)); a=n.m("MULTIPLY",n.m("MULTIPLY",ins,above),n.m("MULTIPLY",val(n,"I"),n.m("ADD",.35,n.m("MULTIPLY",h,.6))))
            return n("ShaderNodeMixShader",i0=n.m("MINIMUM",a,.92),i1=n("ShaderNodeBsdfTransparent"),i2=n("ShaderNodeEmission",i0=c,i1=n.m("ADD",.55,n.m("MULTIPLY",n.m("POWER",h,2.0),1.9))))
        m=mat("flame",b,False)
        for y in(-.05,.18,.42,.66):
            w=math.sqrt(1-min(.9,y*y))*.995; o=obj("flm",[(-w,y,2.6),(w,y,2.6),(w,y,5.62-.5*w),(0,y,5.60),(-w,y,5.62-.5*w)],[(0,1,2,3,4)],m,False,s.G); o.visible_shadow=False
        return m
    def spark(s,k,t):
        s.sb.scale=(max(.001,k),)*3; s.sb.location=(0,-.03*(1-k),5.41*(1-k)); r=random.Random(int(t*24)+3)
        for i,o in enumerate(s.sp):
            if k<.02: o.scale=(.001,)*3; continue
            a=Vector((0,-.05,5.45)); b=Vector((r.uniform(-.35,.35),-.1-r.random()*.2,5.41+r.uniform(-.32,.12))) if i else Vector((0,-.05,5.37)); o.location=a; o.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler(); o.scale=(k*.55,k*.55,(b-a).length)
    def set(s,deg,t,I=None,Rf=None,hot=None,seed=0):
        th=rad(deg); c=deg%720; z=pinz(th); x0,z0=math.sin(th),math.cos(th); s.P.location=(0,0,z); s.W.rotation_euler=(0,th,0); s.R.location=(x0,0,z0); s.R.rotation_euler=(0,math.atan2(-x0,z-z0),0); cr=s.cr=z+CROWN
        li=.33*math.sin(rad(c))**.7 if 0<c<180 else 0; le=.33*math.sin(rad(c-540))**.7 if 540<c<720 else 0
        for (o,d),l in zip(s.V,(li,le)): o.location=-d*l
        if not s.gas: return
        burn=c-360 
        if I is None: I=(sm(-2,10,burn)*(1-.80*sm(70,175,burn))*(1-sm(180,230,burn))) if 355<c<600 else 0
        if Rf is None: Rf=mix(.1,4.0,sm(-4,55,burn))
        for k,v in(("t",t),("R",Rf),("I",I),("crown",cr+.02)): setv(s.fm,k,v)
        s.lamp.energy=170*I*(.85+.15*math.sin(t*43)); s.lo.location=(0,-.9,mix(cr,5.3,.6)); setv(s.hm,"hot",.75*I if hot is None else hot)
        def home(r):
            x=(r[:,0]*2-1)*.90; y=-.12+r[:,1]*.8*np.sqrt(np.clip(1-x*x,0,1)); h=np.maximum(.05,roof(x)-.14-cr-.06); zz=cr+.07+h*r[:,2]
            q=np.stack([x,y,zz],1); q[:,0]+=.03*np.sin(t*7+r[:,3]*40); q[:,2]+=np.minimum(.03,h*.2)*np.sin(t*9+r[:,4]*40); return q
        def via(r,e,a):  # a: 0 pipe end .. 1 cylinder place
            w=[np.array(p) for p in((e*(3.5 if e<0 else 2.95),0,6.4 if e<0 else 1.6),(e*(2.7 if e<0 else 2.93),0,6.3 if e<0 else 4.2),(e*(1.9 if e<0 else 2.5),0,6.24 if e<0 else 6.0),(e*1.0,0,6.02),(e*.62,0,5.62),(e*(.95 if (r is None) else .86),-.05,5.02))]; h=home(r); off=np.stack([(r[:,3]-.5)*.12,(r[:,4]-.4)*.42,(r[:,5]-.5)*.46],1); q=np.zeros((len(r),3)); u=np.clip(a,0,1)*6; k=np.minimum(u.astype(int),5); f=(u-k)[:,None]
            W_=np.array(w); sc=np.array([1,1,1,.8,.45,.6])[:,None]; A=W_[k]+off*sc[k]; kn=np.minimum(k+1,5); B=np.where((k==5)[:,None],h,W_[kn]+off*sc[kn]); return A*(1-f)+B*f
        emp=np.zeros((0,3)); out=[emp,emp,emp]
        for i,(cnt) in enumerate((420,150)):
            r=s.r[i][:cnt]
            if c<180:
                pr=c/180; a=(pr*1.42-r[:,6]*.9)/.42; q=via(r,-1,a); q[a<=0]=-99; out[i]=q
                lead=r[:,6]; 
            elif c<360+30: out[i]=home(r)
            if 360<=c<390: d=np.hypot(out[i][:,0],out[i][:,2]-5.45); out[i]=out[i][d>Rf]
        r=s.r[2]
        if c>=500: 
            q=home(r) if c<545 else via(r,1,1-((c-545)/175*1.35-r[:,6]*.95)/.40); gone=np.zeros(len(r),bool) if c<545 else ((c-545)/175*1.35-r[:,6]*.95)/.40>=1; q[gone]=-99; k=int(len(r)*sm(500,545,c)); out[2]=q[:k]
        if c<60: # last exhaust leaves the pipe
            pass
        for p,o in zip((s.air,s.pet,s.exh),out):
            if not s.ports: o=o[np.abs(o[:,0])<1.8]
            p.set([o]); p.o[0].parent=s.G
def lab():
    env((.012,.016,.030),(.05,.07,.12),0,1.1,(.010,.014,.030),(.10,.10,.16)); area((-5,-6,9),(0,0,4),900,4,(1,.88,.74)); area((6,-5,3),(0,0,3),380,4,(.45,.65,1)); area((0,5,9),(0,0,4),500,3,(1,.55,.30)); area((0,-7,-1),(0,0,2),160,4,(.8,.85,1))
# ---------- motorbike: wheel radius 1, forward +x, rider's right = -y ----------
class Bike:
    def __init__(s,col=(.62,.012,.012)):
        B=s.B=empty("bike"); L=s.L=empty("lean",B); rub=S("tyre",(.018,.018,.02),.62); chrome=steel("chr",(.86,.86,.88),.09); blk=S("fr",(.018,.018,.022),.28,.3); al=alloy("bal",(.60,.61,.63)); seat=S("seat",(.045,.022,.012),.55)
        def pb(n): return n("ShaderNodeBsdfPrincipled",Base_Color=c4(col),Metallic=.35,Roughness=.16,Coat_Weight=1.0,Coat_Roughness=.03)
        paint=mat("paint",pb,False); s.Wh=[]
        for x in(-2.15,2.15):
            w=empty("wh",L); w.location=(x,0,1); s.Wh.append(w); tr=.17 if x<0 else .14; a=np.linspace(0,TAU,17)[:-1]; o=rev("ty",[(1-tr+tr*math.cos(q),tr*math.sin(q)*(1.0)) for q in a],rub,parent=w,k=80); o.rotation_euler=(PI/2,0,0)
            for i in range(44):
                q=i*TAU/44; b=box("tr",(0,0,0),(.05,tr*1.35,.035),rub,w); b.location=(.992*math.cos(q),0,.992*math.sin(q)); b.rotation_euler=(0,-q,.35*(1 if i%2 else -1))
            rev("rim",[(.70,-.085),(.76,-.10),(.72,0),(.76,.10),(.70,.085),(.67,0)],chrome,parent=w,k=72).rotation_euler=(PI/2,0,0); tube("hub",(0,-.17,0),(0,.17,0),.17,.17,al,w,28)
            for i in range(28):
                q=i*TAU/28; e=1 if i%2 else -1; q2=q+e*.45; tube("spk",(.16*math.cos(q2),e*.13,.16*math.sin(q2)),(.70*math.cos(q),0,.70*math.sin(q)),.0085,.0085,chrome,w,5)
        for e in(-1,1): tube("fk",(2.15,e*.23,1),(1.62,e*.23,2.55),.065,.065,chrome,L); tube("fk2",(2.1,e*.23,1.15),(1.88,e*.23,1.8),.095,.09,al,L); tube("sw",(-2.15,e*.24,1),(-.45,e*.2,1.0),.06,.075,blk,L); tube("shk",(-1.85,e*.30,1.12),(-1.35,e*.30,2.3),.035,.035,chrome,L); pipe("spr",[Vector((-1.80+.40*i/90,e*.30,1.24+.94*i/90))+Vector((.09*math.cos(i*TAU/12),.09*math.sin(i*TAU/12),0)) for i in range(91)],.02,blk,L,k=6)
        def fend(x,a0,a1,r,w,m): 
            rs=[]
            for q in np.linspace(a0,a1,24): rs.append([(x+(r+.06*math.cos(u))*math.cos(q),w*math.sin(u),1+(r+.06*math.cos(u))*math.sin(q)) for u in np.linspace(-PI/2,PI/2,9)])
            obj("fend",*loft(rs,False),m,True,L)
        fend(2.15,.45,2.35,1.08,.2,paint); fend(-2.15,.75,3.0,1.12,.23,paint)
        P=lambda *p,r=.06,m=blk: pipe("ft",p,r,m,L,k=12)
        for e in(-1,1): P((1.45,e*.05,2.45),(.95,e*.2,1.5),(.75,e*.24,.75),(.2,e*.24,.45),(-.6,e*.24,.5),(-.75,e*.24,1.1),(-.75,e*.24,2.2),(-1.9,e*.24,2.42)); P((1.45,e*.05,2.65),(.3,e*.12,2.55),(-.75,e*.24,2.3))
        tube("hd",(1.42,0,2.8),(1.62,0,2.25),.11,.11,blk,L)
        rs=[] # tank
        for x,w,z,h in((-.55,.13,2.62,.12),(-.42,.24,2.68,.22),(-.05,.33,2.76,.31),(.45,.40,2.80,.36),(.9,.38,2.80,.34),(1.18,.26,2.76,.24),(1.28,.1,2.72,.10)): rs.append([(x,w*np.sign(math.cos(q))*abs(math.cos(q))**.75,z+h*np.sign(math.sin(q))*abs(math.sin(q))**.8) for q in np.linspace(0,TAU,36,False)])
        obj("tank",*loft(rs),paint,True,L); tube("cap",(.45,0,3.13),(.45,0,3.2),.12,.11,chrome,L)
        for e in(-1,1): obj("stripe",*loft([[(x,e*(w+.012),2.80+dz) for dz in(-.05,.05)] for x,w in((-.30,.29),(-.05,.33),(.45,.40),(.9,.38),(1.1,.30))],False),chrome,True,L)
        rs=[]
        for x,w,z,h in((-2.0,.16,2.74,.05),(-1.9,.24,2.74,.11),(-1.3,.28,2.66,.13),(-.8,.27,2.60,.12),(-.45,.2,2.62,.09)): rs.append([(x,w*np.sign(math.cos(q))*abs(math.cos(q))**.6,z+h*np.sign(math.sin(q))*abs(math.sin(q))**.6) for q in np.linspace(0,TAU,28,False)])
        obj("seat",*loft(rs),seat,True,L)
        for e in(-1,1): obj("side",*loft([[(x,e*y,z) for x,z in((-.72,1.55),(-.35,1.62),(-.30,2.25),(-.75,2.25))] for y in(.24,.31)]),paint,False,L)
        rev("hl",[(0,0),(.12,.0),(.24,.12),(.28,.28),(.25,.30),(0,.30)],blk,parent=L,k=36).matrix_local=(Vector((1,0,-.06)).to_track_quat("Z","Y").to_matrix().to_4x4()); h=[o for o in bpy.data.objects if o.name.startswith("hl")][-1]; h.location=(1.68,0,2.68); hg=rev("hg",[(0,.33),(.12,.325),(.235,.30),(0,.28)],glow("hlg",(1,.86,.62),3.2),parent=L,k=36); hg.rotation_euler=h.matrix_local.to_euler(); hg.location=(1.68,0,2.68)
        ball("tl",(-2.38,0,2.45),.10,glow("tlg",(1,.02,.01),2.2),L); pipe("bar",[(1.25,-.78,3.10),(1.35,-.55,3.12),(1.48,-.25,3.0),(1.5,0,2.95),(1.48,.25,3.0),(1.35,.55,3.12),(1.25,.78,3.10)],.035,chrome,L,k=10)
        for e in(-1,1): tube("grip",(1.23,e*.82,3.10),(1.36,e*.52,3.12),.055,.055,rub,L); tube("mst",(1.36,e*.5,3.12),(1.30,e*.66,3.5),.014,.014,chrome,L,8); tube("mir",(1.29,e*.68,3.56),(1.33,e*.68,3.56),.13,.14,blk,L,24)
        # engine
        E=s.E=empty("be",L); E.location=(.12,0,1.0); tube("cc",(0,-.36,0),(0,.36,0),.50,.50,al,E,48); tube("cv",(0,-.42,0),(0,-.36,0),.36,.44,chrome,E,48); tube("cvi",(0,-.435,0),(0,-.42,0),.20,.22,al,E,36); box("gb",(-.42,0,.0),(.75,.62,.62),al,E); tube("cv2",(-.52,-.35,.02),(-.52,-.30,.02),.27,.30,al,E,36)
        for i in range(7): q=i*TAU/7; ball("blt",(.40*math.cos(q),-.415,.40*math.sin(q)),.028,blk,E,8)
        Y=empty("cy",E); Y.rotation_euler=(0,rad(14),0); s.fm=glow("cg",(1,.10,.004),0.); s.core=tube("core",(0,0,.45),(0,0,1.18),.275,.275,s.fm,Y,32)
        for i in range(9): z=.50+i*.078; b=box("fin",(0,0,z),(.66,.66,.026),al,Y)
        box("head",(0,0,1.27),(.50,.50,.13),al,Y)
        for i in range(4): box("hf",(0,0,1.22+i*.07),(.64-.05*i,.60,.024),al,Y)
        tube("spc",(.02,-.27,1.3),(.10,-.48,1.36),.05,.04,S("cer",(.9,.88,.84),.3),Y,12); pipe("spw",[(.10,-.48,1.36),(.05,-.55,1.5),(-.35,-.38,1.62)],.025,blk,Y,k=8)
        tube("carb",(-.30,0,1.25),(-.75,0,1.25),.12,.14,blk,Y,20)
        ex=[(.62,-.10,2.15),(.90,-.2,2.2),(1.12,-.28,1.95),(1.05,-.32,1.35),(.75,-.36,.72),(.3,-.40,.52),(-.5,-.42,.52),(-.95,-.44,.62)]; q=[]; V=[Vector(p) for p in ex]
        for i in range(len(V)-1):
            p0,p1,p2,p3=V[max(0,i-1)],V[i],V[i+1],V[min(len(V)-1,i+2)]
            for f in np.linspace(0,1,6,False): q.append(.5*((2*p1)+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3))
        pipe("exh",q+[V[-1]],.075,chrome,L,k=18); pipe("muf",[(-.90,-.44,.60),(-1.05,-.45,.63),(-1.2,-.45,.66),(-2.55,-.47,.93),(-2.62,-.47,.945)],[.075,.13,.15,.15,.10],chrome,L,k=28,cap=True); tube("mufh",(-2.6,-.47,.94),(-2.632,-.47,.947),.07,.07,blk,L)
        # chain, on the rider's left (+y)
        s.cm=mat("chain",s.chain,False); r0,r1=.15,.36; a0=np.array([-.55,1.02]); a1=np.array([-2.15,1.0]); pts=[]
        for q in np.linspace(-PI/2,PI/2,8): pts.append(a0+r0*np.array([math.cos(q),math.sin(q)]))
        pts+= [mix(a0+[0,r0],a1+[0,r1],f) for f in np.linspace(.05,.95,26)]
        for q in np.linspace(PI/2,1.5*PI,14): pts.append(a1+r1*np.array([math.cos(q),math.sin(q)]))
        pts+= [mix(a1-[0,r1],a0-[0,r0],f)-np.array([0,.10*math.sin(PI*f)]) for f in np.linspace(.05,.95,26)]
        P2=np.array(pts); P2=np.vstack([P2,P2[:1]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P2,axis=0).T))]; s.cl=d[-1]; s.cp=(d,P2); s.links=[box("lk",(0,0,0),(.075,.05 if i%2 else .075,.05),s.cm,L) for i in range(74)]
        s.spr=[]
        for (c_,r_,n_) in((a1,.33,30),(a0,.13,13)):
            e=empty("spk",L); e.location=(c_[0],.36,c_[1]); s.spr.append(e); tube("sd",(0,-.02,0),(0,.02,0),r_,r_,steel("spm",(.5,.5,.52),.3),e,40)
            for i in range(n_): q=i*TAU/n_; b=box("tt",(0,0,0),(.05,.03,.03),blk,e); b.location=((r_+.015)*math.cos(q),0,(r_+.015)*math.sin(q)); b.rotation_euler=(0,-q,0)
        s.fl=bpy.data.lights.new("bf","POINT"); s.fl.color=(1,.24,.04); s.fl.shadow_soft_size=.2; o=bpy.data.objects.new("bf",s.fl); o.parent=L; o.location=(.35,-.75,2.0); C.scene.collection.objects.link(o)
    def chain(s,n):
        x=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeObjectInfo").outputs["Location"]).outputs[0]; e=n.m("MULTIPLY",n.step(x,n.m("SUBTRACT",val(n,"fx",9.),.10),n.m("ADD",val(n,"fx2",9.),.10)),val(n,"I"))
        return n("ShaderNodeBsdfPrincipled",Base_Color=(.30,.26,.20,1),Metallic=.8,Roughness=.3,Emission_Color=(1,.17,.004,1),Emission_Strength=n.m("MULTIPLY",e,1.7))
    def set(s,dist,flash=0,t=0):
        for w in s.Wh: w.rotation_euler=(0,dist,0)
        s.B.location.z=.012*math.sin(t*17)+.008*math.sin(t*29); s.fm.node_tree.nodes["Emission"].inputs[1].default_value=.12+2.4*flash; s.fl.energy=55*flash
        d,P=s.cp; k=len(s.links)
        for i,o in enumerate(s.links):
            u=(i/k*s.cl+dist*.36)%s.cl; a=[np.interp(u,d,P[:,j]) for j in(0,1)]; b=[np.interp((u+.05)%s.cl,d,P[:,j]) for j in(0,1)]; o.location=(a[0],.36,a[1]); o.rotation_euler=(0,-math.atan2(b[1]-a[1],b[0]-a[0]),0)
        s.spr[0].rotation_euler=(0,dist,0); s.spr[1].rotation_euler=(0,dist*.36/.15,0)
def road(dist0=0):
    """dusk highway: wet asphalt, lamps and barriers slide past the bike"""
    env((.16,.055,.06),(.02,.03,.085),.018,1.0,(.55,.20,.10),(.02,.035,.11))
    def asp(n):
        g=n("ShaderNodeNewGeometry").outputs["Position"]; mv=n("ShaderNodeVectorMath","ADD",i0=g,i1=n("ShaderNodeCombineXYZ",i0=val(n,"d"))); x,y,z=n("ShaderNodeSeparateXYZ",i0=mv).outputs; no=n("ShaderNodeTexNoise",Vector=mv,Scale=.7,Detail=4.0).outputs[0]; f=n("ShaderNodeTexNoise",Vector=mv,Scale=22.0,Detail=3.0).outputs[0]
        dash=n.m("MULTIPLY",n.m("LESS_THAN",n.m("ABSOLUTE",n.m("SUBTRACT",n.m("ABSOLUTE",n.m("SUBTRACT",y,.0)),2.4)),.09),n.m("LESS_THAN",n.m("FRACT",n.m("DIVIDE",x,7.0)),.5))
        c=n.col(f,(.012,.012,.015,1),(.045,.045,.052,1)); c=n.col(dash,c,(.75,.70,.58,1)); return n("ShaderNodeBsdfPrincipled",Base_Color=c,Roughness=n.m("ADD",.10,n.m("MULTIPLY",n.step(no,.42,.62),.42)),Normal=n("ShaderNodeBump",Strength=.25,Distance=.01,Height=f))
    m=mat("asp",asp); obj("road",[(-90,-60,0),(90,-60,0),(90,60,0),(-90,60,0)],[(0,1,2,3)],m,False); ob=[]; pm=S("pole",(.05,.05,.06),.4,.4); lm=glow("lamp",(1,.55,.20),7,1.0); rl=glow("rail",(.9,.25,.08),.9); blu=glow("blu",(.12,.35,1),2.2); r=random.Random(3)
    for e in(-1,1):
        for i in range(8): o=empty("lp"); ob.append((o,i*11.,88.)); tube("p",(0,e*7.5,0),(0,e*7.5,6.5),.09,.06,pm,o,8); tube("p2",(0,e*7.5,6.5),(0,e*5.6,6.8),.05,.05,pm,o,8); box("lb",(0,e*5.6,6.75),(.55,1.0,.08),lm,o)
        for i in range(22): o=empty("br"); ob.append((o,i*4.,88.)); box("bp",(0,e*6.6,.4),(.12,.12,.8),pm,o); box("bf",(0,e*6.52,.75),(.28,.03,.10),rl,o)
        box("bar",(0,e*6.6,.62),(180,.06,.22),steel("bars",(.4,.4,.42),.3))
        for i in range(24):
            o=empty("bd"); ob.append((o,i*7.3,175.)); h=r.uniform(4,17); w=r.uniform(3,6); y=e*r.uniform(17,32); box("bl",(0,y,h/2),(w,4,h),S("bldg",(.012,.013,.022),.7),o)
            for _ in range(9): box("wi",(r.uniform(-.42,.42)*w,y-e*2.03,r.uniform(.12,.92)*h),(.35,.03,.45),lm if r.random()<.75 else blu,o)
    def up(d):
        setv(m,"d",d)
        for o,x,L_ in ob: o.location.x=(x-d)%L_-L_/2
    area((-3,-6,5),(0,0,1.5),420,3,(1,.72,.50)); area((4,-5,1.5),(0,0,1.5),150,2.5,(.45,.62,1)); area((-3,6,5),(0,0,1.5),420,3,(.5,.65,1)); area((4,5,3),(0,0,1.4),260,3,(1,.7,.45)); return up
# ---------- shots ----------
def firing(t,f): p=(t*f)%1; return math.exp(-p*7)
def s_hook(T0,T1):
    up=road(); B=Bike(); look=camera(30)
    def u(t):
        f=(t-T0)/(T1-T0); d=t*9; up(d); q=sm(.9,3.4,t); B.set(d,firing(t,7)*mix(.35,1,q),t); B.L.rotation_euler.x=.03*math.sin(t*1.5); look(vm((4.9,-5.6,1.5),(1.35,-3.0,1.95),q),vm((.2,0,1.75),(.33,0,1.72),q),.03*(1-q),.012,t)
    return u
def s_fire(T0,T1):
    lab(); E=Engine(); look=camera(40)
    def u(t):
        f=(t-T0)/(T1-T0); deg=mix(368,452,f**.8); E.set(deg,t,I=min(1,.3+f*8),Rf=mix(.3,4,sm(0,.35,f)),hot=.55*sm(.1,.7,f)); look(vm((.6,-4.6,5.3),(.25,-5.8,4.9),sm(0,1,f)),(0,0,4.85),0,.02*(1-f),t)
    return u
def s_alu(T0,T1):
    lab(); hm=heatmat("pist",-.5,.62); P=empty("P"); make_piston(P,hm); look=camera(42); D=Pts(60,(.05,.075),glow("drip",(1,.16,.004),1.4)); r=np.random.default_rng(4).random((2,60,4)); area((-2,-3,3),(0,0,0),110,1.5)
    def u(t):
        f=(t-T0)/(T1-T0); h=sm(8.5,9.9,t); setv(hm,"hot",h*1.25); P.rotation_euler=(rad(22),0,-.9+.32*(t-T0)); P.location.z=mix(2.6,0,sm(T0-.1,T0+.45,t)); o=[]
        for i in range(2): b=r[i]; a=(b[:,0]+t*.9)%1*1.4; th=b[:,1]*TAU; q=np.stack([.97*np.cos(th),.97*np.sin(th)*.9,.2*b[:,2]-.45-1.9*a*a],1); q[(b[:,3]>.75*sm(9.3,10.2,t))]=-99; o.append(q)
        D.set(o); look(vm((0,-5.4,1.2),(0,-4.5,1.0),sm(0,1,f)),(0,0,.05))
    return u
def s_notmelt(T0,T1):
    lab(); E=Engine(); look=camera(38)
    def u(t):
        f=(t-T0)/(T1-T0); E.set((t-T0)*1150+300,t); look(vm((.3,-9.2,4.6),(.1,-7.2,4.6),f),(0,0,4.2),0,.03,t)
    return u
def s_dive(T0,T1):
    up=road(); B=Bike(); look=camera(30)
    def u(t):
        f=(t-T0)/(T1-T0); q=f**2.2; d=t*9; up(d); B.set(d,firing(t,7),t); look(vm((2.6,-5.4,2.0),(.42,-1.0,1.78),q),vm((.1,0,1.6),(.36,0,1.75),q),0,.01,t)
    return u
def eng(T0,T1,deg,cam,tgt,lens=36,arrows_=None,after=None):
    lab(); E=Engine(); look=camera(lens); A=[]
    for p,d,L,r_,m,on in(arrows_ or []): e=arrow("ar",m,L,r_); e.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler(); A.append((e,Vector(p),Vector(d).normalized(),on))
    def u(t):
        f=(t-T0)/(T1-T0); E.set(deg(t),t); look(cam(f,t),tgt(f,t),0,after(t) if after else 0,t)
        for e,p,d,on in A: k=on(t); e.scale=(max(.001,k),)*3; e.location=p+d*.07*math.sin(t*8)
    return u
def s_intake(T0,T1):
    w=glow("aw",(1,1,1),1.1); return eng(T0,T1,lambda t:mix(2,180,sm(14.9,18.3,t)),lambda f,t:vm((-.9,-13.6,4.3),(-.5,-11.6,4.4),sm(0,1,f)),lambda f,t:(-.35,0,3.65),36,[((1.45,-1.2,4.4),(0,0,-1),1.5,.10,w,lambda t:sm(15.1,15.4,t)*(1-sm(17.4,17.9,t)))])
def s_comp(T0,T1):
    w=glow("aw",(1,1,1),1.1); return eng(T0,T1,lambda t:mix(182,352,sm(19.4,22.3,t)),lambda f,t:vm((.5,-11.8,4.2),(.2,-7.4,4.95),sm(.25,1,f)),lambda f,t:vm((0,0,3.7),(0,0,4.75),sm(.25,1,f)),36,[((1.45,-1.2,3.0),(0,0,1),1.5,.10,w,lambda t:sm(19.5,19.8,t)*(1-sm(21.0,21.5,t)))])
def s_spark(T0,T1):
    lab(); E=Engine(gs=.6); look=camera(40)
    def u(t):
        k=1.0 if 24.75<t<BANG+.05 and math.sin(t*50)>-.5 else 0; b=t-BANG; deg=352+4*sm(T0,BANG,t)+(4 if b<0 else 4+95*(1-math.exp(-b*1.1))); E.set(deg,t,I=0 if b<0 else min(1,b*9),Rf=.05 if b<0 else .15+7*b,hot=0 if b<0 else .7*sm(0,.6,b)); E.spark(k*(.6+.4*sm(24.75,25.4,t)),t)
        q=sm(T0,24.7,t); c=vm((.7,-4.4,5.6),(.25,-2.55,5.42),q); c=vm(c,(.1,-6.4,4.9),sm(0,.45,b)); look(c,vm((0,0,5.35),(0,0,4.75),sm(0,.45,b)),0,.07*math.exp(-b*3.2) if b>0 else 0,t)
    return u
def s_push(T0,T1):
    m=glow("ao",(1,.18,.005),1.3); return eng(T0,T1,lambda t:mix(385,535,sm(T0-.3,T1-.15,t)),lambda f,t:vm((.8,-12.8,3.3),(.4,-11.4,3.2),f),lambda f,t:(0,0,2.9),36,[((-1.5,-1.2,4.6),(0,0,-1),1.7,.13,m,lambda t:sm(27.2,27.4,t)),((1.5,-1.2,4.6),(0,0,-1),1.7,.13,m,lambda t:sm(27.2,27.4,t))])
def s_exhaust(T0,T1):
    w=glow("aw",(1,1,1),1.1); return eng(T0,T1,lambda t:mix(541,718,sm(30.1,32.9,t)),lambda f,t:vm((.9,-13.2,4.3),(.75,-11.8,4.4),sm(0,1,f)),lambda f,t:(.45,0,3.75),36,[((-1.45,-1.2,3.0),(0,0,1),1.5,.10,w,lambda t:sm(30.3,30.6,t)*(1-sm(32.2,32.7,t)))])
def s_four(T0,T1):
    lab(); area((-5,-9,-7),(0,0,-3),1300,5,(1,.88,.74)); area((6,-9,-6),(0,0,-3),600,5,(.6,.75,1)); Es=[]; look=camera(36); fr=[]
    for i,(x,z) in enumerate(((-2.75,5.3),(2.75,5.3),(-2.75,-5.6),(2.75,-5.6))):
        G=empty("g"); G.location=(x,0,z); E=Engine(G,True,True,ports=False); E.lamp.energy=0; Es.append(E); m=mat(f"f{i}",lambda n:n("ShaderNodeEmission",i0=((1,.33,.03,1) if i==2 else (.25,.5,.9,1)),i1=val(n,"k",.3)),False); fr.append(m)
        for a,b in(((-2.55,-2.35),(2.55,-2.35)),((2.55,-2.35),(2.55,8.05)),((2.55,8.05),(-2.55,8.05)),((-2.55,8.05),(-2.55,-2.35))): tube("fr",(a[0],-.1,a[1]),(b[0],-.1,b[1]),.055,.055,m,G,8)
    for o in list(bpy.data.objects):
        if o.name.startswith("cable") or o.name.startswith("plt"): bpy.data.objects.remove(o)
    def u(t):
        f=(t-T0)/(T1-T0); on=sm(34.9,35.4,t)*(1-.75*sm(36.5,36.8,t))
        for i,E in enumerate(Es): E.set(i*180+8+164*((t-T0)*.42%1 if i!=2 else (t-T0)*.42%1),t); setv(fr[i],"k",mix(.35,2.2,on) if i==2 else mix(.35,1.6,sm(36.5,36.9,t)*(.6+.4*math.sin(t*9))))
        look(vm((0,-26.5,1.0),(0,-25.0,1.0),f),(0,0,1.0))
    return u
def s_fly(T0,T1):
    lab(); E=Engine(case=False,fly=True,gas=True,ports=False); look=camera(36); area((5,-3,1),(0,2,0),420,2,(1,.85,.65))
    def u(t):
        f=(t-T0)/(T1-T0); e=t-T0; deg=360+e*330; E.set(deg,t); c=deg%720; ch=sm(362,470,c) if 360<=c else 0; ch=ch*(1-.0*c) if c>=360 else 1-.75*c/360; ch=ch if 360<=c<540 else (1-.12*(c-540)/180 if c>=540 else .88-.75*c/360); n=len(E.arc)
        for i,o in enumerate(E.arc): o.scale=(1,1,1) if i/n<ch else (.001,)*3
        q=sm(0,.45,f); look(vm((5.2,-8.8,3.0),(7.4,-7.4,2.0),q),vm((.6,.9,1.7),(.75,1.1,.7),q))
    return u
def s_secret(T0,T1):
    lab(); E=Engine(); look=camera(42)
    def u(t):
        f=(t-T0)/(T1-T0); E.set(412+18*f,t,I=.95,Rf=4,hot=.8+.2*math.sin(t*6)); a=mix(-.55,.35,f); look((5.2*math.sin(a),-5.2*math.cos(a),5.5),(0,0,4.55))
    return u
def s_ms(T0,T1):
    lab(); E=Engine(); look=camera(40)
    def u(t):
        f=(t-T0)/(T1-T0); g=sm(47.0,48.3,t); E.set(364+110*sm(46.6,48.7,t),t,I=sm(46.5,46.6,t)*(1-g),Rf=.2+7*max(0,t-46.55),hot=.8*(1-g)); look(vm((.4,-5.6,5.0),(.2,-6.6,4.6),f),(0,0,4.55))
    return u
def s_heat(T0,T1):
    lab(); E=Engine(ports=False); look=camera(38); H=Pts(520,(.045,),glow("ht",(1,.09,.003),1.3)); r=np.random.default_rng(9).random((520,6)); W=Pts(700,(.030,),glow("wind",(.35,.72,1),1.1)); w=np.random.default_rng(10).random((700,5)); fm=E.fin
    def u(t):
        f=(t-T0)/(T1-T0); E.set(505,t,I=0,hot=.75*(1-.75*sm(49.4,52.2,t))); setv(fm,"hot",.32*sm(50.0,51.2,t)*(1-.4*sm(52,53,t))); a=(r[:,0]+t*.55)%1; e=np.where(r[:,1]<.5,-1,1); z0=E.cr-.02-.55*r[:,2]; x=e*np.interp(a,[0,.3,.45,1],[.35,.97,1.2,2.75]); z=z0+np.interp(a,[0,.4,1],[0,(0),0])+(r[:,3]-.5)*np.interp(a,[0,.35,.6,1],[0,.6,2.6,3.4]); y=-.05-.1*r[:,4]; q=np.stack([x,np.broadcast_to(y,x.shape),z+.35*np.maximum(0,a-.6)],1); q[(a>np.clip((t-49.0)*.55,0,1))]=-99; H.set([q])
        b=(w[:,0]+t*(.5+.2*w[:,1]))%1; e=np.where(w[:,2]<.5,-1,1); X=e*(1.38+1.5*w[:,3]**1.5); Z=1.4+b*4.4; Y=-.35-.9*w[:,4]; q=np.stack([X+e*.25*b*b,np.broadcast_to(Y,X.shape),Z],1); q[w[:,1]>sm(50.6,51.6,t)]=-99; W.set([q]); look(vm((.4,-9.4,4.2),(.2,-9.9,4.0),f),(0,0,3.75))
    return u
def s_end(T0,T1):
    up=road(); B=Bike(); look=camera(32)
    def u(t):
        f=(t-T0)/(T1-T0); d=t*9; up(d); B.set(d,firing(t,7)*.6,t); h=mix(-.3,-2.75,sm(53.9,55.3,t)); setv(B.cm,"fx",h); setv(B.cm,"fx2",h); setv(B.cm,"I",sm(53.8,54.0,t)*(1-.5*sm(56.4,57.5,t))); q=sm(56.0,58.2,t); p=vm((-.2,4.4,1.35),(-2.4,3.6,1.15),sm(53.3,55.5,t)); look(vm(p,(-5.8,7.2,1.9),q),vm(vm((-.5,0,1.35),(-1.7,0,1.15),sm(53.3,55.5,t)),(0,0,1.75),q),0,.010,t)
    return u
if __name__=="__main__":
    out=sys.argv[1]; K.WIDTH,K.SAMPLES,a,b=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1; off=int(sys.argv[7]) if len(sys.argv)>7 else 0; K.THREADS=int(os.environ.get("THREADS","4")); os.makedirs(out,exist_ok=True); cur=None; pick=[int(q) for q in os.environ["FR"].split(",")] if "FR" in os.environ else range(a+off,b,step)
    for fr in pick:
        p=os.path.abspath(f"{out}/{fr:05d}.jpg")
        if os.path.exists(p): continue
        t=fr/FPS; name,t0,t1=next((s for s in SHOTS if s[1]<=t+1e-6<s[2]),SHOTS[-1])
        if name!=cur: K.new_scene(); C.scene.cycles.transparent_max_bounces=24; upd=globals()["s_"+name](t0,t1); cur=name
        upd(t); C.scene.render.filepath=p[:-4]+".part.jpg"; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+".part.jpg",p)
