"""3D shots for "How an airplane flies" (Hindi Short). Reuses helpers from ../submarine and ../pressure-cooker.
The airflow in the wing shots is a real potential-flow solution (Joukowski aerofoil), so the air over the top really does arrive first.
usage: render.py OUT_DIR WIDTH SAMPLES START_FRAME END_FRAME [STEP] [OFFSET]"""
import sys,os,math,random,importlib.util
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location("pc",HERE+"/../pressure-cooker/render.py"); PC=importlib.util.module_from_spec(sp); sp.loader.exec_module(PC)
K=PC.K; Vector=PC.Vector; bpy,C,N=K.bpy,K.bpy.context,K.N
sm,mix,vm,obj,empty,loft,box,tube,ball,arrow,glow,simple,mat,val,setv,area,sun,camera,Pts,env,c4,foil=(getattr(K,k) for k in "sm mix vm obj empty loft box tube ball arrow glow simple mat val setv area sun camera Pts env c4 foil".split())
rev,Puffs,jet,cat,S,steel,arrows=(getattr(PC,k) for k in "rev Puffs jet cat S steel arrows".split())
FPS=24; END=54.4; PI=math.pi; rad=math.radians
SHOTS=[("hero",0,3.2),("wing",3.2,6.15),("engine",6.15,11.1),("speed",11.1,16.0),("foil",16.0,21.45),("lift",21.45,27.4),("takeoff",27.4,35.2),("turn",35.2,39.85),("off",39.85,44.3),("glide",44.3,50.5),("end",50.5,END)]
# ---------- airliner: 1 unit = 2 m, nose +x, span along y ----------
def fus(x):  # radius, centre height
    if x>6.2: q=(x-6.2)/3.2; r=max(.02,1-q**2.1)**.62; return r,-.22*q*q
    if x<-3.2: q=(-3.2-x)/6.2; return 1-.90*q**1.55,.62*q**1.5
    return 1.,0.
def skin(col2=(.02,.06,.22)):
    def b(n):
        x,y,z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeTexCoord").outputs["Object"]).outputs; band=lambda v,a,b_:n.m("MULTIPLY",n.m("GREATER_THAN",v,a),n.m("LESS_THAN",v,b_)); A=lambda a,b_:n.m("MULTIPLY",a,b_)
        fx=n.m("FRACT",n.m("MULTIPLY",x,3.6)); win=A(A(band(fx,.28,.72),band(z,.24,.46)),band(x,-5.6,5.9))
        ck=A(band(z,.24,.60),band(x,7.55,8.25)); ck=A(ck,n.m("GREATER_THAN",n.m("ABSOLUTE",n.m("SUBTRACT",n.m("FRACT",n.m("MULTIPLY",n.m("ABSOLUTE",y),2.6)),.5)),.05))
        door=n.m("MAXIMUM",A(band(x,6.35,6.40),band(z,-.35,.62)),n.m("MAXIMUM",A(band(x,6.85,6.90),band(z,-.35,.62)),A(band(x,6.35,6.90),band(z,.60,.63))))
        sw=n.m("ADD",x,n.m("MULTIPLY",z,1.1)); tail=n.m("LESS_THAN",sw,-5.2); st=band(sw,-5.2,-4.75); belly=n.m("LESS_THAN",z,-.45)
        c=n.col(belly,(.80,.81,.82,1),(.30,.33,.38,1)); c=n.col(tail,c,c4(col2)); c=n.col(st,c,(.95,.28,.02,1)); c=n.col(n.m("MULTIPLY",door,.6),c,(.2,.2,.2,1)); c=n.col(win,c,(.01,.014,.02,1)); c=n.col(ck,c,(.006,.008,.012,1))
        return n("ShaderNodeBsdfPrincipled",Base_Color=c,Roughness=n.m("SUBTRACT",.26,n.m("MULTIPLY",n.m("MAXIMUM",win,ck),.18)),Metallic=0.,Coat_Weight=.4)
    return mat("skin",b)
def surf(org,secs,m,parent,vert=False,th=.13):
    """secs: (span, x_mid, chord, height)"""
    rs=[]
    for s,x,c,h in secs:
        fo=foil(26,th/2); rs.append([(x+p[0]*c,(p[1]*c+h) if vert else s,s if vert else (p[1]*c+h)) for p in fo])
    o=obj("surf",*loft(rs),m,parent=parent); o.location=org; o.data.set_sharp_from_angle(angle=.9); return o
def blades(n,r0,r1,ch,tw,m,parent,z=0,th=.03):
    """radial blades around local z"""
    E=empty("bl",parent); E.location.z=z; first=None
    for i in range(n):
        if first is None:
            rs=[]
            for q in(0,.5,1):
                r=mix(r0,r1,q); a=tw*mix(.6,1,q); rs.append([(r,p[0]*ch*math.sin(a)+p[1]*th*8*math.cos(a),p[0]*ch*math.cos(a)-p[1]*th*8*math.sin(a)) for p in foil(10,.05)])
            first=obj("blade",*loft(rs),m,parent=E); o=first
        else: o=bpy.data.objects.new("blade",first.data); C.scene.collection.objects.link(o); o.parent=E
        o.rotation_euler.z=2*PI*i/n
    return E
NAC=[(.60,1.42),(.66,1.52),(.73,1.50),(.82,1.25),(.86,.7),(.82,-.2),(.70,-.95),(.655,-.97),(.70,-.2),(.70,.6),(.62,1.1)]
CORE=[(.20,.62),(.34,.45),(.42,.0),(.44,-.7),(.36,-1.5),(.27,-1.85),(.245,-1.84),(.32,-1.45),(.38,-.7),(.36,0),(.27,.45),(.19,.55)]
def engine(parent,cut=False,detail=False):
    E=empty("eng",parent); E.rotation_euler=(0,PI/2,0); w=simple("nac",(.78,.79,.80),.25); face=simple("nface",(.95,.62,.18),.4,.0,.25,False); mt=simple("emetal",(.50,.51,.53),.28,.9); dk=simple("edark",(.05,.05,.06),.4,.6)
    rev("nac",NAC,w,cut,face,E,60); rev("lip",[(.60,1.40),(.655,1.53),(.735,1.51),(.76,1.42),(.735,1.47),(.66,1.49)],mt,cut,mt,E,60); rev("core",CORE,mt,cut,simple("cface",(.55,.75,.90),.4,0,.2,False),E,60)
    F=empty("spin",E); blades(20,.14,.67,.30,.95,simple("fan",(.13,.14,.16),.25,.85),F,.75); rev("cone",[(0,1.15),(.05,1.10),(.12,.95),(.16,.75),(.16,.6),(0,.6)],dk,k=32,parent=F)
    obj("swirl",[(.055*math.cos(a)*q+.0,.055*math.sin(a)*q,1.13-.12*q) for a,q in((0,.4),(1,1.2),(2,1.9),(2.4,1.7),(1.2,.9),(.3,.3))],[(0,1,2,3,4,5)],glow("sw",(1,1,1),.9),False,F)
    rev("plug",[(0,-1.4),(.20,-1.4),(.15,-1.95),(.04,-2.35),(0,-2.36)],dk,k=32,parent=E)
    if detail:
        rev("shaft",[(0,.7),(.06,.7),(.06,-1.4),(0,-1.4)],mt,k=20,parent=F)
        for i,z in enumerate((.38,.24,.10,-.04)): blades(26,.07,.27+.02*i,.10,.8,mt,F,z,.02)
        for i,z in enumerate((-.98,-1.14,-1.30)): blades(26,.07,.33-.012*i,.11,-.8,simple("turb",(.60,.33,.15),.3,.8),F,z,.02)
        for s in(1,-1): rev("comb",[(s*.23+.085*math.cos(a),-.52+.24*math.sin(a)) for a in np.linspace(0,2*PI,16,False)],glow("fire",(1,.28,.03),2.2),k=48,parent=E,cut=cut) if s>0 else None
    else: rev("back",[(0,.30),(.70,.30),(.70,.26),(0,.26)],dk,k=40,parent=E)
    return E,F
def plane(gear=False,flaps=0.):
    A=empty("plane"); sk=skin(); wing=simple("wing",(.40,.43,.47),.30,.25); blue=simple("tailb",(.02,.06,.22),.28); org=simple("org",(.95,.28,.02),.35); dk=simple("gd",(.02,.02,.022),.6); mt=simple("strut",(.5,.5,.52),.3,.8)
    xs=np.concatenate([np.linspace(-9.35,-3.2,22),np.linspace(-2.6,6,12),6.2+3.18*np.sin(np.linspace(0,PI/2,26))]); th=np.linspace(0,2*PI,72,False)
    obj("fus",*loft([[(x,fus(x)[0]*math.cos(t),fus(x)[1]+fus(x)[0]*1.03*math.sin(t)) for t in th] for x in xs]),sk,parent=A)
    obj("belly",*loft([[(x,1.12*q*math.cos(t),-.62+.52*q*math.sin(t)) for t in np.linspace(0,2*PI,40,False)] for x,q in((-2.9,.05),(-2.5,.6),(-1.6,.95),(0,1.0),(1.6,.95),(2.6,.6),(3.1,.05))]),simple("bel",(.30,.33,.38),.3),parent=A)
    eng=[]
    for s in(1,-1):
        surf((0,0,0),[(s*.6,.35,3.5,-.62),(s*3.0,-.55,2.35,-.42),(s*6.2,-1.75,1.5,-.12),(s*8.4,-2.62,.92,.14),(s*8.75,-2.80,.74,.22)],wing,A)
        surf((0,0,0),[(s*8.72,-2.80,.74,.22),(s*8.95,-3.02,.62,.55),(s*9.02,-3.30,.36,1.22)],org,A,th=.10)
        surf((0,0,0),[(s*.25,-8.0,1.7,.72),(s*3.1,-9.25,.75,.98)],wing,A)
        if flaps: 
            f=surf((0,0,0),[(s*1.05,0,.75,0),(s*3.0,0,.62,0),(s*5.8,-1.05,.45,.28)],wing,A); f.location=(-1.75,0,-.72); f.rotation_euler=(0,-.45*flaps,0)
        E,F=engine(A); E.location=(1.55,s*2.85,-1.42); E.scale=(.98,)*3; eng.append((E,F)); box("pyl",(.55,s*2.85,-.62),(2.0,.13,.45),wing,A)
    surf((0,0,0),[(.55,-7.0,2.9,0),(1.6,-7.75,2.1,0),(3.55,-8.95,1.15,0),(3.65,-9.0,.95,0)],blue,A,True,.10); surf((0,0,0),[(2.3,-8.17,1.77,0),(2.65,-8.39,1.62,0)],org,A,True,.115)
    L=[]
    if gear:
        for x,y,r,z0 in((6.4,0,.20,-.85),(-.75,1.9,.31,-.55),(-.75,-1.9,.31,-.55)):
            g=empty("gear",A); g.location=(x,y,z0); zz=-2.62-z0+r-(-0.0); tube("leg",(0,0,.1),(0,0,zz),.07,.05,mt,g); wh=[]
            for d in(-.16,.16): w=empty("wh",g); w.location=(0,d,zz); tube("tyre",(0,-.085,0),(0,.085,0),r,r,dk,w,28); tube("hubw",(0,-.09,0),(0,.09,0),r*.45,r*.45,mt,w,12); [box("sp",(0,0,0),(r*.8,.185,.03),dk,w).rotation_euler.__setitem__(1,k*PI/3) for k in range(3)]; wh.append(w)
            L.append((g,wh))
    ln=ball("navr",(-2.9,8.85,.24),.05,glow("green",(.05,1,.2),3),A); ball("navl",(-2.9,-8.85,.24),.05,glow("redl",(1,.05,.02),3),A)
    return A,eng,L
# ---------- world ----------
_r=np.random.default_rng(5)
def clouds(z=-6,L=120.,n=420,w=1,col=(.80,.81,.86)):
    """tiled billowy cloud deck; returns scroll(distance)"""
    m=300; g=np.arange(m)*L/m; X,Y=np.meshgrid(g,g,indexing="ij"); H=np.zeros((m,m))
    for r0,r1,cnt,am in((7,13,46,1.0),(2.6,5,260,.75),(1.1,2.1,1300,.62)):
        H0=H.copy()
        for i in range(cnt):
            cx,cy=_r.random(2)*L; r=_r.uniform(r0,r1); ix=np.arange(int((cx-r)/L*m),int((cx+r)/L*m)+2); iy=np.arange(int((cy-r)/L*m),int((cy+r)/L*m)+2); dx=ix*L/m-cx; dy=iy*L/m-cy; d2=(dx[:,None]**2+dy[None]**2)/r**2; b=np.clip(1-d2,0,1)**.85*r*am; I=np.ix_(ix%m,iy%m)
            H[I]=np.where(d2<1,np.maximum(H[I],(b*.55 if r0>5 else H0[I]+b*.7)),H[I])
    for _ in range(2): H=(2*H+np.roll(H,1,0)+np.roll(H,-1,0)+np.roll(H,1,1)+np.roll(H,-1,1))/6
    H=H*.66-.5; M=m+1; Xi=np.arange(M); co=np.stack([np.repeat(Xi*L/m,M),np.tile(Xi*L/m,M),H[np.ix_(Xi%m,Xi%m)].ravel()],1); f=[(i*M+j,(i+1)*M+j,(i+1)*M+j+1,i*M+j+1) for i in range(m) for j in range(m)]
    def b_(nn): return nn("ShaderNodeBsdfPrincipled",Base_Color=c4(col),Roughness=1.,Emission_Color=(.35,.48,.85,1),Emission_Strength=.16)
    mt=mat("cloud",b_); o=obj("deck",co,f,mt); T=[]
    for i in(-2,-1,0,1):
        for j in(-2,-1,0,1):
            q=o if not T else bpy.data.objects.new("deck",o.data)
            if T: C.scene.collection.objects.link(q)
            T.append((q,i,j))
    def up(d):
        for q,i,j in T: q.location=(i*L-(d%L)+L*.5,j*L,z)
    return up
def day(k=.0026,sun_e=4.8): env((.50,.64,.82),(.12,.34,.76),k*.8,.62,(.55,.66,.80),(.02,.14,.58)); sun(sun_e,(56,0,-52),(1,.86,.70),.03)
def dusk(k=.0030): env((1.0,.42,.16),(.26,.26,.52),k,.62,(1.0,.36,.10),(.04,.09,.36)); sun(5.2,(70,0,-60),(1,.60,.32),.04)
def wisps(n=26,al=.5):
    P=Puffs(n,.95,(1,.97,.95)); r=np.random.default_rng(9).random((n,5))
    def up(t,cam,v=46,box_=(90,26,5),z=1.5):
        x=((r[:,0]*box_[0]-v*t)%box_[0])-box_[0]*.5; y=5+r[:,1]*box_[1]; q=np.stack([x,y,z+(r[:,2]-.5)*box_[2]],1); d=np.linalg.norm(q-np.array(cam),axis=1); P.set(q,2+3.2*r[:,3],al*np.clip((d-3)/5,0,1)*np.clip((box_[0]*.5-np.abs(x))/12,0,1),cam)
    return up
def streaks(n,m,L=1.6,r=.012):
    p=Pts(n,(r,),m); p.o[0].children[0].scale=(L/r,1,1); return p
# ---------- aerofoil flow (Joukowski) ----------
AL=rad(9); MU=-.10+.17j; RR=abs(1-MU); BE=math.asin(MU.imag/RR); GA=4*PI*RR*math.sin(AL+BE)
def vel(z):  # complex position in circle plane -> dz/dt (wing frame) and map derivative
    q=z-MU; w=np.exp(-1j*AL)-RR**2*np.exp(1j*AL)/q**2+1j*GA/(2*PI*q); d=1-1/z**2; return np.conj(w/d),d
def zeta(p):
    s=np.sqrt(p-2)*np.sqrt(p+2); a=(p+s)/2; b=(p-s)/2; return np.where(np.abs(a-MU)>np.abs(b-MU),a,b)
ROT=np.exp(-1j*AL)
def flow(h0,h1,n,T=15.,dt=.02,x0=-8.):
    """paths[step,line] in tunnel coordinates (wind to +x, wing nose-up)"""
    p=(x0+1j*np.linspace(h0,h1,n))/ROT; z=zeta(p); out=[(z+1/z)*ROT]
    def f(z): v,d=vel(z); return v/d
    for _ in range(int(T/dt)):
        k1=f(z);k2=f(z+dt/2*k1);k3=f(z+dt/2*k2);k4=f(z+dt*k3); s=dt/6*(k1+2*k2+2*k3+k4); a=np.abs(s); z=z+np.where(a>.12,s/np.maximum(a,1e-9)*.12,s); q=z-MU; z=np.where(np.abs(q)<RR*1.002,MU+q/np.abs(q)*RR*1.002,z); out.append((z+1/z)*ROT)
    return np.array(out),dt
def foilpts(n=120):
    c=MU+RR*np.exp(1j*np.linspace(-BE,2*PI-BE,n,False)); return (c+1/c)*ROT
class Tunnel:
    """wing slice with smoke; world = (-X,y,Z): wind blows toward -x so the nose points to +x like the aircraft"""
    def __init__(s,lines=42,press=True):
        s.lines=lines; w=foilpts(); sc=1.0; wm=simple("wskin",(.62,.65,.70),.25,.35,0,False); fm=simple("wface",(.92,.93,.95),.5,0,.25,False)
        obj("slab",*loft([[(-p.real*sc,y,p.imag*sc) for p in w] for y in(0,1.0,3.2,6)],False),wm); obj("face",[(-p.real,-.002,p.imag) for p in w],[tuple(range(len(w)))],fm,False)
        inn=[(p-(-.0+.12j))*.86+(.12j-.0) for p in w]; obj("rim",[(-p.real,-.006,p.imag) for p in w]+[(-p.real,-.006,p.imag) for p in inn],[(i,(i+1)%120,120+(i+1)%120,120+i) for i in range(120)],simple("rimm",(.30,.45,.62),.4,.2,.2,False),False)
        s.P,s.dt=flow(-4.9,5.3,lines); s.n=len(s.P); lm=glow("smoke",(.75,.92,1),.75,.20)
        # thin guide lines along each path
        v=[];f=[]
        for j in range(lines):
            p=s.P[::12,j]; p=p[np.abs(p.real)<7.5]; b0=len(v)
            for q in p: v+=[(-q.real,-.03,q.imag-.010),(-q.real,-.03,q.imag+.010)]
            f+=[(b0+2*i,b0+2*i+2,b0+2*i+3,b0+2*i+1) for i in range(len(p)-1)]
        obj("lines",v,f,lm,False); s.top=Pts(3000,(.045,),glow("ptop",(.10,.75,1),1.3)); s.bot=Pts(3000,(.045,),glow("pbot",(1,.42,.06),1.2))
        mid=[j for j in range(lines)]; yc=np.mean([p.imag for p in w if abs(p.real)<.15]); s.up=np.array([s.P[np.argmin(np.abs(s.P[:,j].real)),j].imag>yc for j in mid])
        if press:
            nx,nz=130,150; X=np.linspace(-6.5,6.5,nx); Z=np.linspace(-7.5,7.5,nz); g=(X[:,None]+1j*Z[None]).ravel()/ROT; z=zeta(g); vv,_=vel(z); cp=1-np.minimum(np.abs(vv)**2,9); cp=np.nan_to_num(cp); o=obj("cp",[(-x,.02,zz) for x in X for zz in Z],[(i*nz+j,(i+1)*nz+j,(i+1)*nz+j+1,i*nz+j+1) for i in range(nx-1) for j in range(nz-1)],None,False)
            o.data.attributes.new("cp","FLOAT","POINT").data.foreach_set("value",cp.astype(np.float32))
            def b(n):
                a=n("ShaderNodeAttribute"); a.attribute_name="cp"; c=a.outputs["Fac"]; col=n.col(n.m("GREATER_THAN",c,0),(.0,.28,1,1),(1,.12,.0,1)); k=n.m("ABSOLUTE",c); return n("ShaderNodeMixShader",i0=n.m("MULTIPLY",val(n,"amt"),n.m("MINIMUM",.62,n.m("MULTIPLY",k,.75))),i1=n("ShaderNodeBsdfTransparent"),i2=n("ShaderNodeEmission",i0=col,i1=.8))
            s.cp=mat("cpm",b,False); o.data.materials.append(s.cp)
    def set(s,t,speed=2.6,gap=.55,width=3,amt=0.,fade=1.0):
        """emits short vertical 'timelines' of smoke dots; every dot started at the same moment as its neighbours"""
        A=[];B=[]
        for k in range(int(s.n*s.dt/gap)+2):
            for w in range(width):
                a=(t*speed)%gap+k*gap-w*.045; i=a/s.dt
                if i<0 or i>=s.n-1: continue
                q=s.P[int(i)]*(1-i%1)+s.P[int(i)+1]*(i%1); p=np.stack([-q.real,np.full(s.lines,-.05),q.imag],1); p[np.abs(p[:,0])>7.4]=-99; A.append(p[s.up]);B.append(p[~s.up])
        s.top.set([np.concatenate(A)]); s.bot.set([np.concatenate(B)])
        if hasattr(s,"cp"): setv(s.cp,"amt",amt)
def lab(): env((.006,.010,.025),(.02,.05,.11),0,1.0,(.006,.010,.025),(.03,.08,.17)); area((3,-7,6),(0,0,0),620,3,(1,.90,.75)); area((-6,-5,-2),(0,0,0),180,3,(.4,.65,1)); area((0,4,7),(0,2,0),420,3,(.7,.85,1))
# ---------- airfield / ground ----------
def airfield():
    def b(n):
        x,y,z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeNewGeometry").outputs["Position"]).outputs; dx=val(n,"d"); X=n.m("ADD",x,dx); ay=n.m("ABSOLUTE",y); fr=lambda v,p:n.m("FRACT",n.m("DIVIDE",v,p)); A=lambda a,b_:n.m("MULTIPLY",a,b_); lt=lambda a,b_:n.m("LESS_THAN",a,b_)
        v=n("ShaderNodeCombineXYZ",i0=X,i1=y); no=n("ShaderNodeTexNoise",Vector=v,Scale=.35,Detail=5.0).outputs[0]; n2=n("ShaderNodeTexNoise",Vector=v,Scale=6.0,Detail=3.0).outputs[0]
        grass=n.col(no,(.035,.075,.012,1),(.16,.15,.035,1)); tar=n.col(n2,(.035,.036,.04,1),(.075,.075,.08,1)); rub=A(lt(n.m("ABSOLUTE",n.m("SUBTRACT",ay,1.9)),.55),n.step(no,.35,.65)); tar=n.col(n.m("MULTIPLY",rub,.6),tar,(.015,.015,.016,1))
        ln=n.m("MAXIMUM",A(lt(ay,.22),lt(fr(X,18.),.55)),lt(n.m("ABSOLUTE",n.m("SUBTRACT",ay,10.2)),.22)); c=n.col(lt(ay,11.),grass,n.col(ln,tar,(.8,.8,.78,1))); return n("ShaderNodeBsdfPrincipled",Base_Color=c,Roughness=.75)
    m=mat("field",b); obj("ground",[(-260,-260,0),(260,-260,0),(260,260,0),(-260,260,0)],[(0,1,2,3)],m,False); r=np.random.default_rng(4)
    lamp=Pts(80,(.13,),glow("lamp",(1,.75,.35),3)); tm=simple("tree",(.03,.07,.018),.9); trees=[]
    for i in range(46): 
        o=ball("tree",(0,0,0),1,tm,None,10); o.scale=(r.uniform(2,4),r.uniform(2,4),r.uniform(1.8,3.6)); trees.append((o,r.random()*300,(1 if i%4 else -1)*r.uniform(40,75)))
    W=simple("bld",(.62,.56,.48),.7); G=simple("glass",(.03,.08,.12),.1,.3); bl=[]
    for i,(x,w,h) in enumerate(((20,46,6),(120,30,9),(210,38,5))): e=empty("b"); box("t",(0,0,h/2),(w,10,h),W,e); box("g",(0,-5.1,h*.55),(w*.94,.2,h*.45),G,e); bl.append((e,x,36))
    e=empty("tw"); tube("tt",(0,0,0),(0,0,15),1.3,1.0,W,e); tube("tc",(0,0,15),(0,0,17.5),2.0,2.7,G,e); tube("tr",(0,0,17.5),(0,0,18),2.9,2.6,W,e); bl.append((e,75,33))
    hm=simple("hill",(.10,.13,.17),1.)
    for i in range(14): o=ball("hill",(0,0,0),1,hm,None,14); o.location=(-230+i*36+r.uniform(-8,8),r.uniform(150,190),-4); o.scale=(r.uniform(28,45),18,r.uniform(12,26))
    def up(d):
        setv(m,"d",d%180.); wr=lambda x:((x-d+150)%300)-150
        x=np.array([wr(i*7.5) for i in range(40)]); lamp.set([np.concatenate([np.stack([x,x*0+11.2,x*0+.15],1),np.stack([x,x*0-11.2,x*0+.15],1)])])
        for o,x,y in trees: o.location=(wr(x),y,1)
        for o,x,y in bl: o.location=(wr(x),y,0)
    return up
# ---------- shots ----------
def spin(eng,t,w=22):
    for E,F in eng: F.rotation_euler.z=-t*w
def s_hero(T0,T1):
    day(); A,eng,L=plane(); cl=clouds(-9); wi=wisps(); look=camera(34)
    def u(t):
        f=(t-T0)/(T1-T0); cl(t*30+20); spin(eng,t); A.location=(0,0,.12*math.sin(t*1.7)); A.rotation_euler=(.05*math.sin(t*1.1)+.06,-.035,0); c=vm((25,-10.5,1.6),(19.5,-13.0,6.0),sm(0,1,f)); look(c,vm((.8,0,.2),(.4,0,-.2),f),.04*math.sin(t),.02,t); wi(t,c)
    return u
def s_wing(T0,T1):
    day(); A,eng,L=plane(); cl=clouds(-9); wi=wisps(20,.4); look=camera(30); st=streaks(60,glow("st",(.85,.95,1),1.2,.5),.9,.012); r=np.random.default_rng(3).random((60,4))
    def u(t):
        f=(t-T0)/(T1-T0); cl(t*30+60); spin(eng,t); A.rotation_euler=(-.05+.04*math.sin(t*1.3),-.03,0); c=vm((7.0,-3.4,5.6),(6.0,-9.6,4.6),sm(0,1,f)); look(c,vm((.0,-3.6,-.6),(-1.4,-4.9,-.3),sm(0,1,f)),0,.02,t); wi(t,c)
        a=(r[:,0]+t*(1.5+.6*r[:,1]))%1; x=4.5-9*a; y=-2.2-6*r[:,2]; z=-.35+.05*np.abs(y)+.34*np.exp(-((x+.35*np.abs(y)-.9)/1.3)**2)-.5*np.clip(-(x+.35*np.abs(y))/5,0,1)+.12*r[:,3]; st.set([np.stack([x,y,z],1)])
    return u
def s_engine(T0,T1):
    env((.006,.010,.025),(.03,.06,.12),0,1.1,(.006,.010,.025),(.05,.10,.19)); area((3,-6,5),(0,0,0),260,3,(1,.92,.8)); area((-4,-5,-2),(0,0,0),90,3,(.4,.65,1)); area((4,2,2),(0,0,0),120,2,(.8,.9,1)); E,F=engine(None,True,True); look=camera(38)
    ci=Pts(500,(.022,),glow("cin",(.08,.62,1),1.4)); ho=Pts(420,(.022,),glow("hot",(1,.22,.02),1.7)); r=np.random.default_rng(2).random((900,5)); fl=bpy.data.lights.new("f","POINT"); fl.energy=16; fl.color=(1,.4,.1); fo=bpy.data.objects.new("f",fl); fo.location=(-.5,-.05,0); C.scene.collection.objects.link(fo)
    back=arrows(glow("ab",(1,.12,0),1.0),.9,.055,[((-2.1,-.35,.0),(-1,0,0))]); fwd=arrows(glow("af",(.05,.9,.25),1.0),1.1,.075,[((.1,-.45,1.35),(1,0,0))])
    xb=np.array([3.4,1.6,.8,-.95,-3.6]); rb=np.array([1.15,.60,.55,.57,.62]); xc=np.array([3.4,1.6,.7,.4,-.2,-.9,-1.6,-3.6]); rc=np.array([.55,.30,.22,.17,.24,.24,.25,.30])
    def u(t):
        f=(t-T0)/(T1-T0); F.rotation_euler.z=-t*7; g=1
        th=PI*(r[:,1]*1.0); a=(r[:,0]+t*.62)%1; x=3.3-6.9*a**1.0; by=r[:,2]<.62; R=np.where(by,np.interp(-x,-xb,rb)*(.86+.22*r[:,3]),np.interp(-x,-xc,rc)*(.7+.6*r[:,3])); q=np.stack([x,R*np.sin(th),R*np.cos(th)],1); q[:,1]=np.where(r[:,4]<.35,-.02-.03*r[:,3],q[:,1]); 
        core=~by; hot=core&(x<-.45); ci.set([q[~hot][:500]]); ho.set([q[hot]]); fl.energy=14+4*math.sin(t*31)
        back(sm(8.2,8.7,t)*1.0,t); fwd(sm(9.45,9.95,t)*1.1,t); s=.5*sm(9.4,11.1,t); E.location.x=s; c=vm((3.9,-5.4,1.2),(.6,-7.0,.9),sm(0,.62,f)); look(c,vm((.5,0,0),(-.2,0,.12),sm(0,.6,f)),0,.006,t)
    return u
def runway_env(): env((.88,.70,.55),(.45,.52,.66),.0050,.85,(1.0,.72,.48),(.16,.30,.60)); sun(4.8,(60,0,-48),(1,.80,.58),.03)
GZ=2.62  # aircraft height when standing on its wheels
def s_speed(T0,T1):
    runway_env(); A,eng,L=plane(True,1.); up=airfield(); look=camera(30); st=streaks(170,glow("st",(.75,.95,1),1.4,.75),1.1,.014); r=np.random.default_rng(3).random((170,5))
    def u(t):
        q=t-T0; d=3*q+5.2*q*q; v=(3+10.4*q)/50; up(d+40); spin(eng,t,20); A.location=(0,0,GZ+.015*math.sin(t*23)*v)
        for g,wh in L:
            for w in wh: w.rotation_euler.y=d/.31
        a=(r[:,0]+q*.35+q*q*.22)%1; x=6-12*a; y=-1.7-6.6*r[:,1]; ov=r[:,2]<.5; xl=x+.33*(np.abs(y)-1.7); bump=np.exp(-((xl-.7)/1.5)**2); down=.75*np.clip(-(xl+.6)/5,0,1); z=GZ-.55+.05*(np.abs(y)-.6)+np.where(ov,.18+.42*bump+.5*r[:,3],-.28-.10*bump-.35*r[:,3])-down; k=int(170*sm(12.0,13.4,t)); st.set([np.stack([x,y,z],1)[:k]])
        c=vm((9.5,-9.5,1.1),(8.5,-14.5,5.4),sm(0,1,(t-T0)/(T1-T0))); look(c,vm((1.2,-1.5,2.3),(-.6,-3.4,1.9),sm(0,1,(t-T0)/(T1-T0))),0,.02*v,t)
    return u
def s_foil(T0,T1):
    lab(); TN=Tunnel(); look=camera(36); dn=arrows(glow("dn",(1,.55,.0),1.0),1.5,.065,[((-3.1,-.25,.35),(-.45,0,-1)),((-4.2,-.25,.0),(-.45,0,-1))])
    def u(t):
        f=(t-T0)/(T1-T0); TN.set(t,1.55,.8,3,0.); dn(sm(19.6,20.1,t),t); c=vm((5.5,-9.6,2.6),(-.9,-13.2,.9),sm(0,.55,f)); look(c,vm((1.1,0,.3),(-.9,0,-.1),sm(0,.55,f)))
    return u
def s_lift(T0,T1):
    lab(); TN=Tunnel(); look=camera(36); dn=arrows(glow("dn",(1,.72,.05),1.0),1.2,.075,[((x,-.25,-.65),(-.25,0,-1)) for x in(-1.1,.1,1.2)]); up_=arrows(glow("upm",(.05,.95,.25),1.0),2.1,.14,[((.35,-.35,.75),(0,0,1))])
    def u(t):
        f=(t-T0)/(T1-T0); TN.set(t,1.55,.8,3,sm(24.6,25.2,t)); dn(sm(21.6,22.0,t)*(1-sm(24.5,24.9,t)),t); up_(sm(23.2,23.7,t)*(1+.12*sm(26,27,t)),t); c=vm((-.6,-12.2,.9),(.9,-10.4,1.1),sm(0,1,f)); look(c,(.0,0,.45))
    return u
def s_takeoff(T0,T1):
    runway_env(); A,eng,L=plane(True,1.); up=airfield(); look=camera(30); P=Puffs(60,.8,(1,.95,.9)); piv=-.75
    def u(t):
        q=t-T0; d=34*q; up(d+90); spin(eng,t,24); ro=sm(30.6,32.2,t); lift=max(0,t-31.95); h=2.2*lift**1.75; th=rad(10.5)*ro+rad(4)*sm(32.2,34,t); A.rotation_euler=(0,-th,0); A.location=(piv-piv*math.cos(th)+7.5*sm(33.0,35.2,t),0,GZ+h+(.0-piv)*math.sin(th)*.98*(1-sm(31.9,32.6,t))*1.0)
        for i,(g,wh) in enumerate(L):
            for w in wh: w.rotation_euler.y=d/.31
            k=sm(33.6,35.0,t); g.rotation_euler=(-k*1.45*(1 if i==1 else -1 if i==2 else 0),k*1.5 if i==0 else 0,0)
        c=vm((31,-10.5,1.1),(24,-13.5,1.5),sm(27.4,31.5,t)); c=vm(c,(25,-11.0,1.2),sm(32.0,35.0,t)); look(c,(mix(.6,3.0,sm(32,35,t)),0,GZ+.6+h*.93),0,.03+.05*sm(31.5,33.5,t)*(1-sm(34,35.2,t)),t)
        r=PC.R[:60]; a=(r[:,0]+t*1.2)%1; x=-1.0-12*a; P.set(np.stack([x,np.where(r[:,1]>.5,1,-1)*1.9+(r[:,2]-.5)*2*a,.2+.7*a*r[:,3]],1),.25+1.1*a,.20*(1-a)*(1-sm(31.8,32.3,t))*np.ones(60),c)
    return u
def s_turn(T0,T1):
    dusk(); A,eng,L=plane(); cl=clouds(-11); wi=wisps(20,.4); look=camera(32); tr=[streaks(1,glow("x",(1,1,1),1),1)]; 
    lf=arrows(glow("upm",(.0,.9,.15),1.0),6.0,.32,[((0,0,1.1),(0,0,1))]); LF=[o for o in bpy.data.objects if o.name.startswith("ar") and o.type=="EMPTY"]
    for o in LF: o.parent=A
    def u(t):
        f=(t-T0)/(T1-T0); b=rad(38)*sm(35.5,37.2,t); cl(t*30); spin(eng,t); A.rotation_euler=(b,-.05,.25*sm(36,39.8,t)); lf(sm(37.3,37.9,t)*.9,t); a=mix(.10,-.42,sm(0,1,f)); d=mix(29,31,f); c=(d*math.cos(a),d*math.sin(a)-2,mix(3.4,2.6,f)); look(c,(0,.3,.5),0,.02,t); wi(t,c)
    return u
def s_off(T0,T1):
    dusk(); A,eng,L=plane(); cl=clouds(-9); wi=wisps(20,.4); look=camera(32); P=Puffs(70,.75,(.62,.60,.62)); G=glow("exh",(1,.35,.05),2.0,.7); ex=[]
    for E,F in eng: ex.append(rev("ex",[(0,-1.86),(.30,-1.86),(.22,-2.6),(0,-3.1)],G,k=24,parent=E))
    ph=lambda t:22*(t-T0) if t<40.9 else 22*(40.9-T0)+22*1.1*(1-math.exp(-(t-40.9)/1.1))
    def u(t):
        f=(t-T0)/(T1-T0); cl(t*30+15)
        for E,F in eng: F.rotation_euler.z=-ph(t)-.5*(t-T0)
        k=1-sm(40.8,41.5,t); k*=(1 if t<40.7 else .6+.4*math.sin(t*60))
        for o in ex: o.scale=(max(.001,k),)*3 if k>.01 else (.001,)*3; o.location=(0,0,-1.86*(1-max(.001,k)))
        A.rotation_euler=(.03*math.sin(t*1.2),mix(-.04,.045,sm(41.8,44,t)),0); A.location.z=-.8*sm(42,44.3,t); c=vm((7.4,-5.6,-1.5),(23.0,-16.0,4.2),sm(41.6,44.0,t)); look(c,vm((1.6,-2.4,-1.3),(0,0,0),sm(41.6,44.0,t)),0,.015,t); wi(t,c)
        r=PC.R[100:170]; a=(r[:,0]+t*1.1)%1; P.set(np.stack([-.6-9*a,np.where(r[:,1]>.5,1,-1)*2.85+(r[:,2]-.5)*.8*a,-1.4+(r[:,3]-.5)*.6*a+A.location.z],1),.2+.75*a,.30*(1-a)*sm(40.8,41.1,t)*(1-sm(42.6,43.8,t))*np.minimum(1,a*8),c)
    return u
def s_glide(T0,T1):
    env((.50,.62,.76),(.22,.44,.78),.0026,.75,(.70,.72,.74),(.05,.22,.64)); sun(4.4,(52,0,-60),(1,.84,.66),.03); A,eng,L=plane(); look=camera(30); wi=wisps(14,.4)
    def b(n):
        g=n("ShaderNodeNewGeometry").outputs["Position"]; x,y,z=n("ShaderNodeSeparateXYZ",i0=g).outputs; d=val(n,"d"); v=n("ShaderNodeCombineXYZ",i0=n.m("ADD",x,d),i1=y); vo=n("ShaderNodeTexVoronoi",Vector=v,Scale=.11); vo.distance="CHEBYCHEV"; cs=n("ShaderNodeSeparateXYZ",i0=vo.outputs["Color"]).outputs
        c=n.col(cs[0],(.03,.13,.015,1),(.34,.25,.04,1)); c=n.col(n.m("MULTIPLY",cs[1],.5),c,(.10,.20,.04,1)); no=n("ShaderNodeTexNoise",Vector=v,Scale=.05,Detail=5.0).outputs[0]; c=n.col(n.step(no,.55,.60),c,(.02,.055,.02,1)); rv=n.m("ABSOLUTE",n.m("SUBTRACT",n("ShaderNodeTexNoise",Vector=v,Scale=.018,Detail=2.0).outputs[0],.47)); c=n.col(n.m("LESS_THAN",rv,.008),c,(.01,.10,.24,1)); return n("ShaderNodeBsdfPrincipled",Base_Color=c,Roughness=.85)
    gm=mat("land",b); GZ_=-24; obj("land",[(-300,-300,GZ_),(390,-300,GZ_),(390,300,GZ_),(-300,300,GZ_)],[(0,1,2,3)],gm,False)
    RX=140; tar=simple("tar",(.05,.05,.055),.7); wh=glow("wh",(1,1,1),1.3); box("rw",(RX,0,GZ_+.1),(46,7,.2),tar); [box("cl",(RX-20+i*5,0,GZ_+.25),(2.6,.5,.1),wh) for i in range(9)]; [box("th",(RX-22,y,GZ_+.25),(2.5,.45,.1),wh) for y in(-2.6,-1.6,1.6,2.6)]
    pm=glow("path",(1,.45,.0),1.4); n_=46; p0=Vector((9.8,0,-.6)); p1=Vector((RX-20,0,GZ_+.5)); D=[]
    for i in range(n_): q=i/(n_-1); e=box("dash",(0,0,0),(2.2,.45+1.9*q,.14),pm); e.location=p0.lerp(p1,q); e.rotation_euler.y=math.atan2(p0.z-p1.z,p1.x-p0.x); D.append(e)
    rg=rev("ring",[(9+1.1*math.cos(a),1.1*math.sin(a)) for a in np.linspace(0,2*PI,8,False)],glow("tgt",(.05,1,.3),1.6),k=40); rg.location=(RX-20,0,GZ_+1)
    def u(t):
        f=(t-T0)/(T1-T0); setv(gm,"d",t*3.); A.rotation_euler=(.05*math.sin(t*1.1),.05,0); A.location=(0,0,.15*math.sin(t*1.3)); s=sm(46.7,48.9,t)
        for i,o in enumerate(D): k=min(1,max(0,s*n_*1.05-i)); o.scale=(max(.001,k),)*3
        k=sm(48.6,49.0,t); rg.scale=(max(.001,k*(1+.12*math.sin(t*8))),)*2+(max(.001,k),); a=mix(-2.45,-2.93,sm(0,.45,f)); c=(24*math.cos(a)-3*f,24*math.sin(a),mix(3.0,11.5,sm(0,.5,f))); look(c,vm((-3,0,-.5),(24,0,-4.6),sm(0,.5,f)),0,.01,t); wi(t,c,20,(90,60,8),-6)
    return u
def s_end(T0,T1):
    dusk(); A,eng,L=plane(); cl=clouds(-9); wi=wisps(); look=camera(34); st=streaks(130,glow("st",(.95,.95,1),1.2,.6),1.2,.014); r=np.random.default_rng(3).random((130,5))
    def u(t):
        f=(t-T0)/(T1-T0); cl(t*30); spin(eng,t); A.rotation_euler=(.05*math.sin(t*1.2),-.04,0); a=mix(-.70,-.36,sm(0,1,f)); d=mix(25,31,f); c=(d*math.cos(a),d*math.sin(a),mix(1.6,5.5,f)); look(c,(0,0,-.1),0,.015,t); wi(t,c)
        sd=np.where(r[:,4]>.5,1,-1); a=(r[:,0]+t*1.3)%1; x=5.5-13*a; y=1.6+6.8*r[:,1]; ov=r[:,2]<.5; xl=x+.33*(y-1.7); bump=np.exp(-((xl-.7)/1.5)**2); z=-.55+.07*(y-.6)+np.where(ov,.16+.42*bump+.35*r[:,3],-.28-.35*r[:,3])-.8*np.clip(-(xl+.6)/5,0,1); st.set([np.stack([x,y*sd,z],1)[:int(130*sm(51.9,52.6,t))]])
    return u
if __name__=="__main__":
    out=sys.argv[1]; K.WIDTH,K.SAMPLES,a,b=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1; off=int(sys.argv[7]) if len(sys.argv)>7 else 0; K.THREADS=int(os.environ.get("THREADS","4")); os.makedirs(out,exist_ok=True); cur=None
    for fr in range(a+off,b,step):
        p=os.path.abspath(f"{out}/{fr:05d}.jpg")
        if os.path.exists(p): continue
        t=fr/FPS; name,t0,t1=next((s for s in SHOTS if s[1]<=t+1e-6<s[2]),SHOTS[-1])
        if name!=cur: K.new_scene(); upd=globals()["s_"+name](t0,t1); cur=name
        upd(t); C.scene.render.filepath=p[:-4]+".part.jpg"; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+".part.jpg",p)
