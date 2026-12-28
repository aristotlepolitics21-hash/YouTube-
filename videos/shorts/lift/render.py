"""3D shots for "What if every lift rope snaps?" (Hindi Short). Reuses helpers in ../submarine and ../pressure-cooker. Units: metres (governor and jaw close-ups are enlarged).
usage: render.py OUT_DIR WIDTH SAMPLES START_FRAME END_FRAME [STEP] [OFFSET]"""
import sys,os,math,random,json,importlib.util
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location("cook",HERE+"/../pressure-cooker/render.py"); Q=importlib.util.module_from_spec(sp); sp.loader.exec_module(Q)
from mathutils import Vector
K=Q.K; bpy,C,N=K.bpy,K.bpy.context,K.N
sm,mix,vm,obj,empty,loft,box,tube,ball,arrow,glow,mat,val,setv,area,camera,Pts,env,c4=(getattr(K,k) for k in "sm mix vm obj empty loft box tube ball arrow glow mat val setv area camera Pts env c4".split())
rev,steel,S=Q.rev,Q.steel,Q.S
FPS=24; PI=math.pi; TAU=2*PI; rad=math.radians
L=[q[0] for q in json.load(open(HERE+"/lines_hi.json"))]; E_=[q[1] for q in json.load(open(HERE+"/lines_hi.json"))]; END=round(E_[-1]+.9,2)
SNAP=L[3]-.10; ALL=L[10]+.35; LOCK=L[17]+1.85; GRIP=L[19]+.45; STOP=L[20]+.45
SHOTS=[(n,a,b) for n,a,b in zip("inside snap fall ropes allsnap jump who gov lock pull grip safe stuck".split(),[0,L[2]-.05,L[4]-.2,L[5]-.1,L[9]-.12,L[11]-.12,L[14]-.12,L[15]-.15,L[17]-.12,L[18]-.12,L[19]-.12,L[21]-.12,L[22]-.12],[L[2]-.05,L[4]-.2,L[5]-.1,L[9]-.12,L[11]-.12,L[14]-.12,L[15]-.15,L[17]-.12,L[18]-.12,L[19]-.12,L[21]-.12,L[22]-.12,END])]
def pbr(name,a,b,rough=.6,scale=6.,bump=.25,metal=0):
    def f(n):
        g=n("ShaderNodeTexCoord").outputs["Object"]; nz=n("ShaderNodeTexNoise",Vector=g,Scale=scale,Detail=6.0).outputs[0]
        return n("ShaderNodeBsdfPrincipled",Base_Color=n.col(n.step(nz,.3,.7),c4(a),c4(b)),Metallic=metal,Roughness=rough,Normal=n("ShaderNodeBump",Strength=bump,Distance=.02,Height=nz))
    return mat(name,f,False)
def ropemat(name="rope",k=170.,col=(.62,.62,.64)):
    def f(n):
        x,y,z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeTexCoord").outputs["Object"]).outputs; w=n.m("ADD",.5,n.m("MULTIPLY",.5,n.m("SINE",n.m("ADD",n.m("MULTIPLY",z,k),n.m("MULTIPLY",x,k*1.6)))))
        return n("ShaderNodeBsdfPrincipled",Base_Color=n.col(w,c4(tuple(q*.22 for q in col)),c4(col)),Metallic=.8,Roughness=.32,Normal=n("ShaderNodeBump",Strength=.6,Distance=.01,Height=w))
    return mat(name,f,False)
class Rope:
    def __init__(s,n,r,m,k=10,parent=None):
        s.n,s.k,s.r=n,k,r; v,f=loft([[(math.cos(a)*r,math.sin(a)*r,i) for a in np.linspace(0,TAU,k,False)] for i in range(n)]); s.o=obj("rope",v,f,m,True,parent)
    def set(s,p,r=None):
        p=np.asarray(p,float); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; u=np.cross(d,[0,1.,0]); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; w=np.cross(d,u); a=np.linspace(0,TAU,s.k,False)
        c=p[:,None]+(u[:,None]*np.cos(a)[None,:,None]+w[:,None]*np.sin(a)[None,:,None])*(r or s.r); s.o.data.vertices.foreach_set("co",c.astype(np.float32).ravel()); s.o.data.update()
def straight(a,b,n): return np.linspace(a,b,n)
def whip(a,b,n,t,up=1,seed=0,amp=.35):
    """broken rope: fixed at a, free end recoils and whips"""
    f=np.linspace(0,1,n)[:,None]; p=np.array(a)*(1-f)+np.array(b)*f; k=min(1,t*6)*math.exp(-t*.8); g=f[:,0]**1.6; p[:,0]+=amp*k*g*np.sin(9*f[:,0]+t*17+seed*2); p[:,1]-=amp*.6*k*g*np.abs(np.cos(7*f[:,0]+t*13+seed)); return p
class Streaks:
    """thin glowing quads along their velocity, facing the camera (y axis)"""
    def __init__(s,n,m):
        s.n=n; s.o=obj("stk",[(0,0,-99)]*4*n,[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)],m,False); s.o.visible_shadow=False
    def set(s,p,d,w):
        q=np.full((s.n,4,3),-99.,np.float32); k=min(s.n,len(p))
        if k:
            p,d=p[:k],d[:k]; u=np.stack([-d[:,2],0*d[:,0],d[:,0]],1); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; u*=w; q[:k,0]=p-u; q[:k,1]=p+u; q[:k,2]=p+d+u*.2; q[:k,3]=p+d-u*.2
        s.o.data.vertices.foreach_set("co",q.ravel()); s.o.data.update()
SR_=np.random.default_rng(4).random((900,6))
def sparks(t,o,on0,on1,rate=420,v=(0,0,5),spread=2.6,L_=.07,seed=0,g=6.):
    r=np.roll(SR_,seed*131,0)[:rate]; life=.18+.4*r[:,0]; a=(r[:,1]+t/life)%1*life; born=t-a; d0=(r[:,2:5]-.5)*2*spread; V0=np.array(v)*(.4+r[:,5:6])+d0; V0[:,1]=-np.abs(V0[:,1])*.6; p=np.array(o)+V0*a[:,None]; p[:,2]-=g*.5*a*a; V=V0.copy(); V[:,2]-=g*a; ok=(born>on0)&(born<on1); return p[ok],V[ok]*L_*.45
# ---------- people ----------
class Man:
    J="hip chest neck shL elL shR elR hiL knL hiR knR".split()
    def __init__(s,parent,x,shirt=(.05,.22,.55),pants=(.025,.028,.045),hair=(.012,.009,.008),girl=False,skin=(.50,.25,.13)):
        k=S("skin",skin,.5); sh=S("shirt",shirt,.75); pa=S("pants",pants,.8); ha=S("hair",hair,.45); so=S("shoe",(.75,.74,.70) if not girl else (.45,.05,.05),.5); s.root=empty("man",parent); s.root.location=(x,0,0); s.x=x; s.e={}; e=s.e
        def j(n,p,loc): q=empty(n,p); q.location=loc; e[n]=q; return q
        def limb(p,a,b,r0,r1,m): 
            a,b=Vector(a),Vector(b); rs=[]; d=b-a
            for f,q in((-.06,.55),(-.02,.9),(.1,1.05),(.35,1.08),(.7,.98),(.95,.95),(1.03,.8),(1.06,.4)): c=a+d*f; r=mix(r0,r1,max(0,min(1,f)))*q; rs.append([(c.x+r*math.cos(t),c.y+r*math.sin(t),c.z) for t in np.linspace(0,TAU,18,False)])
            return obj("limb",*loft(rs),m,True,p)
        def body(p,secs,m): return obj("body",*loft([[(w*np.sign(math.cos(t))*abs(math.cos(t))**.85,dp*math.sin(t)+oy,z) for t in np.linspace(0,TAU,28,False)] for z,w,dp,oy in secs]),m,True,p)
        W=.9 if girl else 1.; H=j("hip",s.root,(0,0,.90)); body(H,[(-.10,.09,.07,0),(-.07,.155*W,.105,0),(0,.165,.115,0),(.09,.15*W,.10,0),(.13,.13,.09,0)],pa); T=j("chest",H,(0,0,.10)); body(T,[(-.03,.14*W,.10,0),(.08,.145*W,.10,0),(.25,.185*W,.12,0),(.36,.19*W,.115,.0),(.43,.13*W,.085,0),(.47,.06,.055,0)],sh)
        nk=j("neck",T,(0,0,.46)); tube("nk",(0,0,-.02),(0,-.005,.10),.052,.05,k,nk,18); hd=obj("head",*loft([[(.083*w*math.cos(t),.10*w*math.sin(t)-.012-.012*(1-w),.21+.128*h) for t in np.linspace(0,TAU,28,False)] for h,w in((-.99,.18),(-.92,.48),(-.75,.72),(-.45,.90),(-.1,1.),(.3,1.02),(.65,.84),(.88,.5),(.99,.12))]),k,True,nk)
        
        HP=[(-.99,.18),(-.92,.48),(-.75,.72),(-.45,.90),(-.1,1.),(.3,1.02),(.65,.84),(.88,.5),(.99,.12)]; hw=lambda z: float(np.interp((z-.21)/.128,*zip(*HP))); ring=[]
        for g in(0,.12,.35,.6,.8,.93,1):
            q=[]
            for t in np.linspace(0,TAU,36,False):
                b=math.sin(t); lo=mix(.272,(.02 if girl else .13),sm(-.55,.35,b)); z=mix(lo,.338,g); w=max(hw(z),.80 if girl and z<.2 else 0)*1.10+(.0 if g<1 else 0); q.append((.083*w*math.cos(t),.10*w*b-.006,z+.016*g))
            ring.append(q)
        obj("hair",*loft(ring),ha,True,nk); ew=S("eye",(.9,.9,.88),.3); eb=S("eyeb",(.008,.006,.005),.3); mo=S("mouth",(.12,.01,.01),.5)
        for q in(-1,1): ball("ey",(q*.034,-.098,.222),.0175,ew,nk,14); ball("pu",(q*.033,-.1125,.222),.0085,eb,nk,10); o=box("brow",(q*.036,-.108,.254),(.036,.012,.008),ha,nk)
        o=ball("mo",(0,-.101,.146),.018,mo,nk,14); s.mouth=o; ball("nose",(0,-.115,.20),.014,k,nk,10)
        for q in(-1,1): ball("ear",(q*.084,-.0,.21),.018,k,nk,10)
        s.tail=None
        if girl: s.tail=empty("tail",nk); s.tail.location=(0,.085,.10); limb(s.tail,(0,0,0),(0,.02,-.20),.070,.045,ha); 
        for q,n in((-1,"L"),(1,"R")):
            a=j("sh"+n,T,(q*.182*W,0,.385)); ball("dl",(0,0,0),.062,sh,a,18); limb(a,(0,0,0),(0,0,-.27),.052,.043,sh); b=j("el"+n,a,(0,0,-.28)); limb(b,(0,0,0),(0,0,-.23),.040,.028,k); obj("hand",*loft([[(.018*w*math.cos(t),.036*w*math.sin(t),z) for t in np.linspace(0,TAU,14,False)] for z,w in((-.23,.7),(-.26,1.05),(-.31,1.),(-.36,.7),(-.39,.3))]),k,True,b)
            c=j("hi"+n,H,(q*.085,0,-.04)); limb(c,(0,0,0),(0,0,-.40),.082,.058,pa); d=j("kn"+n,c,(0,0,-.41)); limb(d,(0,0,0),(0,0,-.38),.056,.042,pa); obj("shoe",*loft([[(.045*w*math.cos(t),y,-.415+.035*h*math.sin(t)+.0) for t in np.linspace(0,TAU,16,False)] for y,w,h in((.06,.6,.8),(.04,.95,1.2),(-.04,1.05,1.2),(-.12,1.05,.8),(-.17,.7,.5))]),so,True,d)
    def pose(s,**k):  # degrees: (pitch forward/back about x, spread about y, twist z)
        for n,e in s.e.items(): a=k.get(n,(0,0,0)); e.rotation_euler=[rad(q) for q in (tuple(a)+(0,0,0))[:3]]
        s.root.location=(s.x+k.get("dx",0),k.get("dy",0),k.get("z",0)); s.root.rotation_euler=[rad(q) for q in k.get("rot",(0,0,0))]
        if s.tail: s.tail.rotation_euler=(rad(k.get("hair",0)),0,0)
def blend(a,b,f):
    o={}
    for k in set(a)|set(b):
        d=0 if k in("dx","dy","z","hair") else (0,0,0); x,y=a.get(k,d),b.get(k,d); o[k]=mix(x,y,f) if not isinstance(x,tuple) else tuple(mix(p,q,f) for p,q in zip((x+(0,0,0))[:3],(y+(0,0,0))[:3]))
    return o
STAND=dict(shL=(0,7),shR=(0,-7),elL=(-12,0),elR=(-12,0))
PHONE=dict(shL=(-28,5),elL=(-95,-14),shR=(0,-7),elR=(-10,0),neck=(18,0,8))
SHOCK=dict(shL=(-30,75),shR=(-30,-75),elL=(-50,20),elR=(-50,-20),hiL=(-22,14),hiR=(-22,-14),knL=(38,0),knR=(38,0),neck=(-14,0),z=-.06)
FLOAT=dict(shL=(-25,128),shR=(-50,-52),elL=(-30,18),elR=(-34,-18),hiL=(-38,24),hiR=(-12,-7),knL=(62,0),knR=(48,0),neck=(-6,0,10),chest=(-8,0),z=.42,dx=-.09)
FLOAT2=dict(shL=(-48,46),shR=(-40,-132),elL=(-22,10),elR=(-20,-14),hiL=(-14,6),hiR=(-46,-22),knL=(44,0),knR=(70,0),neck=(-4,0,-10),chest=(6,0),z=.36,hair=75,dx=.09)
CROUCH=dict(shL=(28,12),shR=(28,-12),elL=(-40,0),elR=(-40,0),hip=(22,0),hiL=(-88,8),hiR=(-88,-8),knL=(96,0),knR=(96,0),neck=(-14,0),z=-.26)
JUMP=dict(shL=(-172,12),shR=(-172,-12),elL=(-10,0),elR=(-10,0),hiL=(-6,8),hiR=(-26,-8),knL=(20,0),knR=(60,0),neck=(-6,0),z=.50)
def alive(p,t,a=1.,s=0):
    q=dict(p)
    for i,k in enumerate(("shL","shR","elL","elR","hiL","hiR","knL","knR","neck","chest")): v=(tuple(q.get(k,(0,0,0)))+(0,0,0))[:3]; q[k]=(v[0]+a*9*math.sin(t*5.1+i*1.7+s),v[1]+a*6*math.sin(t*4.3+i*2.3+s),v[2])
    q["z"]=q.get("z",0)+a*.03*math.sin(t*4+s); return q
# ---------- lift ----------
FH=3.2
class Shaft:
    def __init__(s,lo=-4,hi=5,rails=True,back=True):
        s.G=empty("shaft"); con=pbr("con",(.10,.105,.115),(.19,.19,.195),.85,2.2); cut=pbr("cut",(.52,.27,.10),(.70,.40,.17),.7,9); st=steel("door",(.42,.45,.50),.28); fr=S("dfr",(.05,.055,.065),.4,.5); lamp=glow("lamp",(1,.62,.28),5); rm=steel("rail",(.70,.71,.73),.18); br=S("brk",(.12,.13,.15),.5,.5); s.lo,s.hi=lo,hi
        z0,z1=lo*FH,(hi+1)*FH; h=z1-z0; zc=(z0+z1)/2
        if back: box("bw",(0,1.45,zc),(3.4,.2,h),con)
        for e in(-1,1): box("sw",(e*1.75,.35,zc),(.16,2.3,h),con); box("sc",(e*1.99,-.80,zc),(.62,.02,h),cut)
        for i in range(lo,hi+1):
            z=i*FH; g=s.G; box("sl",(0,1.33,z-.12),(3.3,.06,.24),cut,g)
            for e in(-1,1): box("dr",(e*.42,1.33,z+1.05),(.82,.03,2.1),st,g); box("dj",(e*.90,1.32,z+1.08),(.10,.08,2.2),fr,g); box("bk",(e*1.52,.0,z+.8),(.32,.10,.10),br,g); box("bk",(e*1.52,.0,z+2.4),(.32,.10,.10),br,g); box("ln",(e*1.665,.55,z+1.6),(.02,.05,.9),lamp,g); box("se",(e*1.99,-.815,z-.12),(.62,.03,.10),S("se",(.20,.10,.05),.8),g)
            box("dt",(0,1.32,z+2.2),(1.9,.08,.12),fr,g); box("num",(0,1.29,z+2.42),(.34,.03,.16),lamp,g)
        if rails:
            for e in(-1,1): box("rl",(e*1.27,0,zc),(.18,.035,h),rm); box("rf",(e*1.37,0,zc),(.03,.16,h),rm)
            for i in range(lo,hi+1): 
                for e in(-1,1): box("fp",(e*1.352,0,i*FH+1.6),(.04,.13,.30),br,s.G)
    def set(s,d): s.G.location.z=d%FH
class Car:
    def __init__(s,ropes=5,gov=True):
        G=s.G=empty("car"); p=steel("panel",(.60,.58,.55),.26); fr=S("frame",(.70,.33,.02),.45,.2); dk=S("dk",(.05,.05,.055),.5,.4); fl=pbr("floor",(.10,.05,.03),(.20,.10,.055),.35,9,.05); s.light=glow("cl",(1,.93,.80),4.)
        box("fl",(0,0,-.05),(2.0,1.7,.10),fl,G); box("fle",(0,-.86,-.05),(2.0,.02,.10),fr,G); box("bw",(0,.86,1.2),(2.0,.04,2.4),p,G); box("ds",(0,.835,1.1),(.015,.01,2.2),dk,G); box("hr",(0,.80,.95),(1.7,.03,.05),steel("hr",(.85,.85,.85),.12),G)
        for e in(-1,1): box("cs",(e*.99,.05,1.2),(.03,1.62,2.4),p,G); box("fe",(e*.99,-.80,1.2),(.05,.06,2.4),dk,G); box("sty",(e*1.07,0,1.25),(.09,.22,3.0),fr,G); box("shoe",(e*1.17,0,2.62),(.12,.16,.18),dk,G); box("saf",(e*1.17,0,-.30),(.17,.24,.26),S("saf",(.75,.04,.02),.4,.2),G)
        box("ce",(0,0,2.43),(2.0,1.7,.07),p,G); box("li",(0,-.05,2.385),(1.2,.8,.02),s.light,G); box("top",(0,0,2.78),(2.24,.22,.20),fr,G); box("bot",(0,0,-.22),(2.2,.22,.18),fr,G); box("hit",(0,0,2.93),(.5,.18,.12),dk,G); box("pan",(.965,-.45,1.25),(.02,.16,.6),dk,G)
        for i in range(8): ball("bt",(.95,-.49+.08*(i%2),1.05+.10*(i//2)),.018,glow("btn",(1,.7,.3),2.5),G,8)
        cu=bpy.data.curves.new("num","FONT"); cu.body="20"; cu.size=.26; cu.align_x="CENTER"; cu.extrude=.004; o=s.num=bpy.data.objects.new("num",cu); C.scene.collection.objects.link(o); o.parent=G; o.location=(0,.80,2.10); o.rotation_euler=(PI/2,0,0); s.nm=glow("nm",(1,.12,.02),3.); cu.materials.append(s.nm); box("scr",(0,.83,2.19),(.56,.02,.32),S("scr",(.004,.004,.005),.2),G)
        l=s.l=bpy.data.lights.new("cl","AREA"); l.size=1.1; l.energy=32; l.color=(1,.90,.76); q=bpy.data.objects.new("cl",l); q.parent=G; q.location=(0,-.05,2.36); C.scene.collection.objects.link(q)
        s.rm=ropemat(); s.rx=[(i-(ropes-1)/2)*.09 for i in range(ropes)]; s.R=[Rope(60,.017,s.rm) for _ in s.rx]
        if gov: s.gr=[tube("gr",(1.50,y,-14),(1.50,y,20),.011,.011,s.rm) for y in(-.30,)]
    def lit(s,k,red=0): s.l.energy=32*k+14*red; s.l.color=(1,.90,.76) if red<.5 else (1,.10,.05); e=s.light.node_tree.nodes["Emission"]; e.inputs[0].default_value=(1,.93,.80,1) if red<.5 else (1,.04,.02,1); e.inputs[1].default_value=4*k+3*red
    def ropes(s,zc,top=17,snap=None,t=0,which=None):
        for i,(R,x) in enumerate(zip(s.R,s.rx)):
            z0=zc+2.98
            if snap is not None and t>snap[i]: d=t-snap[i]; R.set(whip((x,0,z0),(x+.2*math.sin(i*3),-.05,z0+1.4),60,d,seed=i,amp=.30))
            else: R.set(straight((x,0,z0),(x,0,top),60))
def lights(k=1.,warm=True):
    env((.015,.018,.03),(.03,.035,.06),0,1.0); area((-3.5,-6,4.5),(0,0,1.2),330*k,2.5,(1,.86,.70)); area((4,-5.5,.5),(0,0,1.2),150*k,2.5,(.45,.62,1)); area((0,-5,-4),(0,0,0),80*k,3,(.5,.6,1))
def windm(): return glow("wind",(.55,.75,1),1.1,.55)
def rush(W,t,v=14,n=110):
    r=np.roll(SR_,77,0)[:n]; z=((r[:,0]*16+t*v*(.8+.5*r[:,1]))%16)-7; x=np.where(r[:,2]<.5,-1,1)*(1.12+.5*r[:,3]); y=-.75+1.2*r[:,4]; W.set(np.stack([x,y,z],1),np.stack([0*x,0*x,.5+.7*r[:,5]],1),.0045)
# ---------- shots ----------
def two(car): return Man(car.G,-.42),Man(car.G,.42,(.62,.10,.05),(.03,.035,.07),girl=True)
def s_inside(T0,T1):
    lights(); H=Shaft(); c=Car(); a,b=two(c); look=camera(30)
    def u(t):
        f=(t-T0)/(T1-T0); H.set(-t*1.1); c.ropes(0); a.pose(**alive(PHONE,t,.12)); b.pose(**alive(STAND,t,.15,2)); look(vm((.55,-6.4,1.75),(.35,-4.3,1.45),sm(-.2,1.1,f)),vm((0,0,1.45),(0,0,1.32),f))
    return u
def s_snap(T0,T1):
    lights(); H=Shaft(); c=Car(); a,b=two(c); look=camera(34); W=Streaks(900,glow("spk",(1,.45,.10),7))
    fr=[Rope(26,.0035,c.rm,6) for _ in range(12)]; sn=[SNAP+.03*i for i in range(5)]
    def u(t):
        d=max(0,t-SNAP-.10); z=-.5*9.8*d*d*.8; c.G.location.z=z; H.set(0); a.pose(**STAND); b.pose(**STAND); wob=sm(T0,SNAP,t)
        for i,(R,x) in enumerate(zip(c.R,c.rx)):
            z0=z+2.98
            if t>sn[i]: q=t-sn[i]; R.set(whip((x,0,z0),(x+.25*math.sin(i*2.6),-.12,z0+1.15),60,q,seed=i,amp=.34))
            else: p=straight((x,0,z0),(x,0,17),60); p[:,0]+=.006*wob*np.sin(t*90+i); R.set(p,.017*(1-.12*wob))
        for i,F in enumerate(fr):
            x=c.rx[i%5]; k=sm(T0+.1,SNAP,t)*(1 if t<sn[i%5] else 0); g=np.linspace(0,1,26); s=1 if i%2 else -1; an=i*2.1; F.set(np.stack([x+math.cos(an)*(.016+.10*k*g**1.5),-.02-abs(math.sin(an))*(.0+.10*k*g**1.5),4.05+s*(.03+.17*g)],1),.0035 if k>.02 else .0002)
        p,v=sparks(t,(0,-.05,4.05),SNAP-.02,SNAP+.22,420,(0,0,1),3.4,.10); W.set(p,v,.006); q=sm(SNAP+.12,SNAP+.75,t); look(vm(vm((.45,-2.5,4.3),(.30,-1.9,4.15),sm(T0,SNAP,t)),(.9,-6.6,3.6),q),vm((0,0,4.05),(0,0,1.2),q),0,.05*math.exp(-abs(t-SNAP)*5)*(t>SNAP),t)
    return u
def falling(T0,T1,cam,tgt,pose,lens=30,v=13,hud=True):
    lights(.8); H=Shaft(); c=Car(); a,b=two(c); look=camera(lens); W=Streaks(200,windm()); c.gr[0].hide_render=False
    def u(t):
        f=(t-T0)/(T1-T0); H.set(t*v); c.ropes(0,snap=[-3]*5,t=t); fl=.25 if math.sin(t*37)*math.sin(t*23)>.2 else 1; c.lit(.55*fl,0); c.num.data.body=str(max(1,int(18-(t-T0)*4))); pose(a,b,t); rush(W,t); c.G.rotation_euler=(0,rad(.7)*math.sin(t*19),0); look(cam(f),tgt(f),.03*math.sin(t*4),.016,t)
    return u
def s_fall(T0,T1): return falling(T0,T1,lambda f:vm((.5,-4.4,.7),(.2,-3.7,1.0),f),lambda f:(0,0,1.32),lambda a,b,t:(a.pose(**alive(blend(SHOCK,FLOAT,sm(T0,T0+.5,t)),t)),b.pose(**alive(blend(SHOCK,FLOAT2,sm(T0,T0+.45,t)),t,1,2))))
def s_who(T0,T1): return falling(T0,T1,lambda f:vm((.7,-4.6,7.2),(.45,-3.4,9.2),f),lambda f:vm((0,0,1.6),(0,0,3.8),f),lambda a,b,t:(a.pose(**alive(FLOAT,t)),b.pose(**alive(FLOAT2,t,1,2))),30)
def machine(gov=True):
    """machine room above the shaft: floor at z=0"""
    st=steel("sh",(.62,.63,.66),.2); con=pbr("con2",(.14,.14,.15),(.25,.25,.255),.85,2.2); box("fl",(0,.6,-.12),(7,3.2,.24),con); box("bw",(0,2.3,2),(9,.1,5),con); box("ed",(0,-1.01,-.12),(7,.02,.24),pbr("cut2",(.52,.27,.10),(.70,.40,.17),.7,9)); W=empty("sheave"); W.location=(0,0,.95); a=rev("shv",[(.10,-.24),(.62,-.24)]+[p for i in range(5) for p in((.62,-.225+i*.09),(.575,-.19+i*.09),(.62,-.155+i*.09))]+[(.62,.24),(.10,.24)],st,parent=W,k=90); a.rotation_euler=(PI/2,0,0)
    for i in range(6): q=i*TAU/6; tube("ho",(.35*math.cos(q),-.25,.35*math.sin(q)),(.35*math.cos(q),-.235,.35*math.sin(q)),.10,.10,S("hol",(.01,.01,.012),.8),W,24)
    tube("sf",(0,-.34,0),(0,1.1,0),.09,.09,steel("sf",(.8,.8,.8),.12),W); og=S("mot",(.03,.16,.30),.4,.3); tube("mt",(0,.6,.95),(0,1.6,.95),.48,.48,og,None,48); box("mb",(0,1.05,.28),(1.0,1.1,.52),og); [box("bs",(e*.5,.05,.40),(.12,.9,.80),S("bs",(.70,.33,.02),.45,.2)) for e in(-1,1)]
    for i in range(14): q=i*TAU/14; b=box("fin",(0,0,0),(.03,.9,.07),og); b.location=(.5*math.cos(q),1.1,.95+.5*math.sin(q)); b.rotation_euler=(0,-q,0)
    return W
def s_ropes(T0,T1):
    # "rukiye": the fall freezes; then close on the bundle; then a single rope holds the car
    lights(); H=Shaft(); c=Car(); a,b=two(c); look=camera(32); T8=L[8]; gm=ropemat("grope",170.,(.10,.75,.22)); gg=glow("gg",(.06,1,.25),1.0,.35); hal=Rope(60,.034,gg); hal.o.visible_shadow=False
    def u(t):
        H.set(0); one=sm(T8+.55,T8+1.0,t); a.pose(**alive(STAND,t,.12)); b.pose(**alive(STAND,t,.12,2)); c.ropes(0)
        for i,R in enumerate(c.R):
            if i!=2: x=c.rx[i]; k=sm(T8+.35+.06*i,T8+.75+.06*i,t); 
            if i!=2 and k>0: g=np.linspace(0,1,60); p=straight((x,0,2.98+k*9),(x,0,17+k*9),60); R.set(p)
        hal.set(straight((0,0,2.98),(0,0,17),60) if one>.01 else np.full((60,3),-99.)+np.arange(60)[:,None]*.001,.034*one+.0001)
        q=sm(L[6]-.15,L[7]+.3,t); q2=sm(T8,T8+1.1,t); p=vm((.5,-4.9,1.5),(.50,-1.35,3.95),q); g=vm((0,0,1.3),(0,0,3.75),q); look(vm(p,(.7,-7.4,2.9),q2),vm(g,(0,0,2.25),q2))
    return u
def s_allsnap(T0,T1):
    lights(); H=Shaft(); c=Car(); a,b=two(c); look=camera(30); W=Streaks(900,glow("spk",(1,.45,.10),7)); sn=[ALL-.55+.14*i for i in range(5)]; o_=[0,4,1,3,2]; sn=[sn[o_.index(i)] for i in range(5)]
    def u(t):
        d=max(0,t-ALL-.05); z=-.5*9.8*d*d; H.set(-z if d<9 else 0); c.G.rotation_euler=(0,rad(1.5)*math.sin(t*22)*sm(ALL-.55,ALL,t)*(1-sm(ALL+.3,ALL+.8,t)),0); a.pose(**alive(blend(STAND,blend(SHOCK,FLOAT,sm(ALL+.25,ALL+.8,t)),sm(ALL-.5,ALL-.2,t)),t,.4)); b.pose(**alive(blend(STAND,blend(SHOCK,FLOAT2,sm(ALL+.25,ALL+.8,t)),sm(ALL-.45,ALL-.15,t)),t,.4,2))
        for i,(R,x) in enumerate(zip(c.R,c.rx)):
            if t>sn[i]: R.set(whip((x,0,2.98),(x+.25*math.sin(i*2.6),-.12,4.2),60,t-sn[i],seed=i,amp=.34))
            else: R.set(straight((x,0,2.98),(x,0,17),60))
        P=[sparks(t,(c.rx[i],-.05,4.2),sn[i]-.02,sn[i]+.12,150,(0,0,1),3.,.10,i) for i in range(5)]; W.set(np.concatenate([q[0] for q in P]),np.concatenate([q[1] for q in P]),.006); q=sm(ALL,ALL+.9,t); look(vm((.75,-5.9,3.6),(.35,-4.6,.6),q),vm((0,0,2.7),(0,0,1.4),q),0,.04*sm(ALL-.55,ALL,t)*math.exp(-max(0,t-ALL)*2),t)
    return u
def s_jump(T0,T1):
    lights(.9); H=Shaft(); c=Car(); a=Man(c.G,0); look=camera(30); W=Streaks(200,windm()); m=glow("rv",(1,.07,.01),1.5); A=[]
    for x,z in((-.80,1.0),(.80,1.0),(0,-.02)): e=arrow("ar",m,.85,.045); e.rotation_euler=(PI,0,0); A.append((e,x,z))
    J=L[11]+.45; T13=L[13]
    def u(t):
        f=(t-T0)/(T1-T0); H.set(t*13); c.ropes(0,snap=[-3]*5,t=t); c.lit(.8,0); c.num.data.body=str(max(1,int(9-(t-T0)*1.3))); p=blend(blend(STAND,CROUCH,sm(T0,J-.12,t)),JUMP,sm(J-.12,J+.20,t)); p=blend(p,dict(FLOAT,shR=(-15,-128),hiR=(-10,-24),dx=0,neck=(-4,0)),sm(T13-.2,T13+.5,t)); a.pose(**alive(p,t,.5)); rush(W,t); k=sm(T13+.25,T13+.55,t)
        for e,x,z in A: y=-.95 if x else -.62; e.location=(x,y,(z if x else .62+.42)+.06*math.sin(t*9)); e.scale=(max(.001,k*(1 if x else .62)),)*3
        look(vm((.35,-4.3,.9),(.1,-4.9,1.25),sm(.2,.7,f)),(0,0,1.32),.02*math.sin(t*4),.012,t)
    return u
# ---------- governor (enlarged: wheel radius 1) ----------
class Governor:
    def __init__(s):
        st=steel("gw",(.66,.67,.70),.2); red=S("fly",(.80,.05,.02),.35,.2); br=S("gbr",(.85,.55,.15),.25,.8); dk=S("gdk",(.05,.055,.065),.45,.5); s.W=empty("gov"); o=rev("wh",[(.10,-.10),(.84,-.10),(.86,-.20),(1.06,-.20),(.95,0),(1.06,.20),(.86,.20),(.84,.10),(.10,.10)],st,parent=s.W,k=110); o.rotation_euler=(PI/2,0,0)
        for i in range(5): q=i*TAU/5+.3; tube("gh",(.52*math.cos(q),-.104,.52*math.sin(q)),(.52*math.cos(q),.104,.52*math.sin(q)),.15,.15,S("gho",(.01,.01,.013),.8),s.W,28)
        tube("ax",(0,-.45,0),(0,.7,0),.10,.10,br,s.W,28); s.F=[]
        for k in(0,1):
            e=empty("piv",s.W); a=k*PI; e.location=(.58*math.cos(a),-.30,.58*math.sin(a)); e.rotation_euler=(0,-a,0); q=empty("arm",e); s.F.append(q); P=[(.0,.10),(.10,.0),(.11,-.35),(.02,-.72),(-.12,-.80),(-.24,-.66),(-.16,-.3),(-.11,.0)]; n=len(P); v=[(x,y,z) for y in(-.07,.07) for x,z in P]; obj("fw",v,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],red,False,q); tube("pn",(0,-.11,0),(0,.2,0),.055,.055,br,q,20); box("cl",(.12,0,-.70),(.16,.13,.10),red,q)
        s.sp=Rope(90,.022,br,8,s.W)
        # fixed toothed ring behind the wheel rim
        T=[]; nt=18
        for i in range(nt): q0=i*TAU/nt; T+=[(1.18*math.cos(q0),1.18*math.sin(q0)),(1.36*math.cos(q0+.03),1.36*math.sin(q0+.03)),(1.36*math.cos(q0+TAU/nt-.03),1.36*math.sin(q0+TAU/nt-.03))]
        n=len(T); O=[(1.52*math.cos(math.atan2(z,x)),1.52*math.sin(math.atan2(z,x))) for x,z in T]; v=[(x,y,z) for y in(.24,.40) for x,z in T+O]; f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[(2*n+i,2*n+(i+1)%n,3*n+(i+1)%n,3*n+i)[::-1] for i in range(n)]+[(i,(i+1)%n,2*n+(i+1)%n,2*n+i) for i in range(n)]; s.ring=obj("ring",v,f,S("tooth",(.62,.30,.03),.4,.4),False)
        box("base",(0,.55,-1.75),(3.4,1.4,.16),dk); [box("leg",(e*1.15,.55,-1.15),(.16,.5,1.2),dk) for e in(-1,1)]; s.rm=ropemat("gr",60.,(.70,.70,.72)); s.R=Rope(120,.075,s.rm,14); s.js=empty("jaw"); [box("jw",(e*.17,0,0),(.18,.34,.42),red,s.js) for e in(-1,1)]; s.js.location=(1.0,-.02,-.75); s.lt=glow("al",(1,.05,.01),0.); ball("al",(-1.35,.3,-1.45),.12,s.lt)
    def set(s,ang,out,clamp=0,slip=0):
        s.W.rotation_euler=(0,ang,0)
        for q in s.F: q.rotation_euler=(0,-out*.62,0)
        th=np.linspace(0,1,90); a=np.array([-.38,-.40,.35]); b=-a; b[1]=-.40; e=out*.18; a=a+np.array([-e,0,e*.4]); b=b+np.array([e,0,-e*.4]); p=a[None]*(1-th[:,None])+b[None]*th[:,None]; p[:,0]+=.035*np.sin(th*TAU*11); p[:,2]+=.05*np.sin(th*TAU*11); s.sp.set(p)
        a=np.linspace(PI,0,60); arc=np.stack([.985*np.cos(a),0*a,.985*np.sin(a)],1); s.R.set(np.concatenate([straight((-.985,0,-6),(-.985,0,-.05),30),arc,straight((.985,0,-.05),(.985,0,-6),30)]))
        for i,o in enumerate(s.js.children): o.location.x=(1 if i else -1)*mix(.12,0,clamp)
        s.lt.node_tree.nodes["Emission"].inputs[1].default_value=6*clamp
def s_gov(T0,T1):
    env((.02,.022,.035),(.06,.06,.09),0,1.0); area((-4,-6,5),(0,0,.4),520,2.5,(1,.86,.68)); area((5,-4,1),(1.5,0,.6),260,2,(.45,.65,1)); area((0,-2,4.5),(1.5,0,.5),180,2,(1,.75,.5)); W=machine(); G=Governor(); g=empty("gs")
    for o in list(bpy.data.objects):
        if o.parent is None and o.name.split(".")[0] in("gov","ring","base","leg","rope","jaw","al"): o.parent=g
    g.scale=(.36,)*3; g.location=(1.75,-.35,.68); rm=ropemat("mr"); [tube("mr",(x*.62,-.18+i*.09,-3),(x*.62,-.18+i*.09,.95),.017,.017,rm) for i in range(5) for x in(-1,1)]; look=camera(34)
    def u(t):
        W.rotation_euler=(0,0,0); G.set(t*7,.10+.03*math.sin(t*5)); q=sm(T0+.1,L[16]+.05,t); look(vm((-.2,-7.2,2.3),(1.95,-2.5,1.0),q),vm((.5,0,1.0),(1.75,-.3,.72),q))
    return u
def govlights(): env((.02,.022,.035),(.06,.06,.09),0,1.1); area((-4,-6,5),(0,0,0),560,2.5,(1,.86,.70)); area((5,-4,1),(0,0,0),280,2.5,(.45,.62,1)); area((0,4,5),(0,0,0),260,2,(1,.55,.3)); box("bk",(0,3.2,0),(16,.1,16),pbr("bk",(.03,.034,.045),(.06,.064,.08),.8,1.5))
def s_lock(T0,T1):
    govlights(); G=Governor(); look=camera(36); W=Streaks(900,glow("spk",(1,.45,.10),6)); stop=[None]
    A=lambda t:9*(t-T0)+11*max(0,t-T0-.2)**2; aL=A(LOCK); aL=math.ceil(aL/PI)*PI+.35
    def u(t):
        a=A(t)*aL/A(LOCK) if t<LOCK else aL+.10*math.exp(-(t-LOCK)*7)*math.sin((t-LOCK)*45); o=sm(T0+.5,LOCK-.05,t)*(.85+.15*math.sin(t*20)*(t<LOCK)); G.set(a,.1+.9*o,sm(LOCK-.02,LOCK+.12,t)); P=[sparks(t,(1.22*math.cos(q),-.1,1.22*math.sin(q)),LOCK-.05,LOCK+.25,300,(0,0,1.),4.2,.10,i) for i,q in enumerate((.6,.6+PI))]; W.set(np.concatenate([p[0] for p in P]),np.concatenate([p[1] for p in P]),.008)
        f=(t-T0)/(T1-T0); look(vm((1.4,-8.0,1.2),(.5,-6.2,.5),sm(0,.75,f)),(0,0,-.05),0,.09*math.exp(-(t-LOCK)*6) if t>LOCK else .006*sm(T0,LOCK,t),t)
    return u
# ---------- safety gear (enlarged corner under the car) ----------
class Jaws:
    def __init__(s):
        def rb(n):
            x,y,z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeTexCoord").outputs["Object"]).outputs; zz=n.m("SUBTRACT",z,val(n,"d")); no=n("ShaderNodeTexNoise",Vector=n("ShaderNodeCombineXYZ",i0=n.m("MULTIPLY",x,9.),i1=y,i2=n.m("MULTIPLY",zz,.8)),Scale=3.0,Detail=4.0).outputs[0]; j=n.m("LESS_THAN",n.m("FRACT",n.m("DIVIDE",zz,3.0)),.02)
            h=n.m("MULTIPLY",n.m("MULTIPLY",n.step(z,-1.2,.1),n.m("SUBTRACT",1.0,n.step(z,.7,3.2))),val(n,"hot")); return n("ShaderNodeBsdfPrincipled",Base_Color=n.col(j,n.col(no,(.32,.33,.35,1),(.80,.80,.82,1)),(.03,.03,.03,1)),Metallic=.8,Roughness=.25,Emission_Color=(1,.13,.005,1),Emission_Strength=n.m("MULTIPLY",h,1.4))
        s.rm=mat("railb",rb,False); box("rail",(0,0,0),(.34,.5,30),s.rm); box("railf",(0,.42,0),(1.3,.18,30),s.rm); G=s.G=empty("jg"); red=S("hous",(.72,.035,.015),.38,.25); blk=S("jb",(.05,.055,.065),.45,.5); wm=steel("wm",(.85,.70,.42),.25); fr=S("yf",(.70,.33,.02),.45,.2); s.w=[]
        for e in(-1,1):
            P=[(.42,-1.15),(1.45,-1.15),(1.45,1.15),(.78,1.15)] ; P=[(1.45,-1.15),(1.45,1.15),(.62,1.15),(1.02,-1.15)]; n=4; v=[(e*x,y,z) for y in(-.42,.36) for x,z in P]; obj("ho",v,[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],red,False,G); [tube("bo",(e*1.26,-.47,z),(e*1.26,-.42,z),.085,.085,steel("bo",(.7,.7,.7),.2),G,6) for z in(-.9,0,.9)]
            q=empty("wd",G); P=[(0,-.95),(.60,-.95),(.32,.65),(0,.65)]; v=[(e*x,y,z) for y in(-.34,.28) for x,z in P]; obj("we",v,[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],wm,False,q); [box("gv",(e*.012,-.03,-.85+i*.115),(.03,.60,.05),blk,q) for i in range(13)]; s.w.append((e,q))
        box("cb",(0,-.05,1.62),(6,.62,.62),fr,G); box("cf",(0,.1,2.35),(6.4,1.2,.26),S("cfl",(.14,.07,.04),.5),G); s.bar=box("bar",(0,-.40,0),(1.5,.10,.13),blk,G); s.link=tube("lk",(1.95,-.40,0),(1.95,-.40,9),.055,.055,ropemat("lk",60.),G); s.lev=box("lev",(1.35,-.40,0),(1.35,.11,.13),blk,G); s.hd=ball("hd",(1.95,-.40,0),.13,S("hd",(.85,.55,.15),.25,.8),G)
    def set(s,up,d,hot=0):
        setv(s.rm,"d",d); setv(s.rm,"hot",hot)
        for e,q in s.w: q.location=(e*mix(.40,.175,up),0,mix(-1.02,-.30,up))
        z=mix(-2.12,-1.40,up); s.bar.location.z=s.lev.location.z=s.hd.location.z=s.link.location.z=z
def jawlights(): env((.02,.022,.035),(.05,.05,.08),0,1.1); area((-5,-7,4),(0,0,0),700,2.5,(1,.86,.70)); area((6,-5,-1),(0,0,0),380,2.5,(.45,.62,1)); box("bk",(0,3.6,0),(18,.1,24),pbr("bk",(.03,.034,.045),(.06,.064,.08),.8,1.2))
def s_pull(T0,T1):
    jawlights(); J=Jaws(); look=camera(36); W=Streaks(200,windm()); m=glow("ua",(.10,1,.25),1.4); A=arrow("ar",m,1.5,.09)
    def u(t):
        up=.80*sm(L[18]+1.45,L[18]+2.35,t); J.set(up,t*26); r=np.roll(SR_,9,0)[:90]; z=((r[:,0]*16+t*26)%16)-8; W.set(np.stack([(r[:,1]-.5)*8,1.+r[:,2],z],1),np.stack([0*z,0*z,1+r[:,3]],1),.012); k=sm(L[18]+1.3,L[18]+1.55,t); A.scale=(max(.001,k),)*3; A.location=(1.55,-.75,-1.1+.12*math.sin(t*10)); f=(t-T0)/(T1-T0); look(vm((2.2,-11.5,-2.6),(.9,-8.6,-1.0),sm(0,.7,f)),vm((0,0,.6),(.25,0,-.25),sm(0,.7,f)),0,.012,t)
    return u
def s_grip(T0,T1):
    jawlights(); J=Jaws(); look=camera(36); W=Streaks(900,glow("spk",(1,.40,.06),6)); W2=Streaks(900,glow("spk2",(1,.75,.35),8)); l=bpy.data.lights.new("gl","POINT"); l.color=(1,.42,.10); l.shadow_soft_size=.3; o=bpy.data.objects.new("gl",l); o.location=(0,-1.6,0); C.scene.collection.objects.link(o); ds=0.; tab=[]; dt=1/240
    for i in range(int((T1-T0+1)*240)): t=T0+i*dt; tab.append(ds); ds+=dt*26*(1-sm(GRIP,STOP,t))
    def u(t):
        d=T0*26+tab[int((t-T0)*240)]; v=1-sm(GRIP,STOP,t); J.set(.80+.20*sm(GRIP-.3,GRIP,t),d,sm(GRIP,STOP-.2,t)*(1-.45*sm(STOP,STOP+1.4,t))); P=[sparks(t,(e*.2,-.30,.35),GRIP-.05,STOP-.05,430,(e*1.2,0,11),4.5,.085,i,9) for i,e in enumerate((-1,1))]; W.set(P[0][0],P[0][1],.016); W2.set(P[1][0],P[1][1],.014); l.energy=(260*v+60)*sm(GRIP-.05,GRIP+.1,t)*(.75+.25*math.sin(t*61))*(1 if t<STOP else math.exp(-(t-STOP)*4)); on=GRIP<t<STOP; f=(t-T0)/(T1-T0); look(vm((.9,-8.6,-1.0),(-.5,-7.0,-.1),sm(0,1,f)),vm((.25,0,-.25),(0,0,.15),f),0,.05*v if on else .13*math.exp(-(t-STOP)*7)*(t>STOP),t)
    return u
def s_safe(T0,T1):
    lights(1.1); H=Shaft(); c=Car(); a,b=two(c); look=camera(30); g=glow("ok",(.06,1,.28),1.7); [box("okb",(e*1.17,-.16,-.30),(.20,.10,.30),g,c.G) for e in(-1,1)]; l=bpy.data.lights.new("gl","POINT"); l.color=(.1,1,.3); l.energy=10; o=bpy.data.objects.new("gl",l); o.location=(0,-1.2,-.5); C.scene.collection.objects.link(o)
    def u(t):
        f=(t-T0)/(T1-T0); H.set(1.1); c.ropes(0,snap=[t-1.6-.1*i for i in range(5)],t=t); g.node_tree.nodes["Emission"].inputs[1].default_value=1.4+.7*math.sin(t*8); c.num.data.body="7"; q=sm(T0,T0+.9,t); a.pose(**alive(blend(CROUCH,STAND,q),t,.15)); b.pose(**alive(blend(SHOCK,STAND,q),t,.15,2)); look(vm((.6,-4.4,.3),(.9,-7.6,2.4),sm(0,1,f)),vm((0,0,.8),(0,0,1.75),sm(0,1,f)))
    return u
def s_stuck(T0,T1):
    lights(.42); H=Shaft(); c=Car(); a=Man(c.G,-.18); look=camera(30); red=glow("rg",(1,.03,.01),1.); GP=box("gap",(0,1.20,-.62),(1.66,.02,1.0),red); l=bpy.data.lights.new("rl","POINT"); l.color=(1,.05,.02); o=bpy.data.objects.new("rl",l); o.location=(0,.1,-1.0); C.scene.collection.objects.link(o)
    PRY=dict(shL=(-82,14),shR=(-82,-14),elL=(-22,0),elR=(-22,0),hip=(10,0),hiL=(-14,8),hiR=(12,-8),knL=(14,0),knR=(14,0),neck=(4,0),rot=(0,0,180),dy=.20)
    dl=box("dl",(0,0,0),(.98,.03,2.2),steel("dl",(.48,.50,.55),.25),c.G); dr=box("dr2",(0,0,0),(.98,.03,2.2),steel("dl2",(.48,.50,.55),.25),c.G); gap=box("gp",(0,.838,1.1),(1.0,.006,2.15),S("void",(.002,.002,.003),1.),c.G)
    def u(t):
        f=(t-T0)/(T1-T0); H.set(1.45); c.ropes(0); k=.5+.5*math.sin(t*7); fl=1 if math.sin(t*31)*math.sin(t*13)>-.45 else .3; c.lit(.38*fl,0); c.num.data.body="--"; op=.42*sm(L[22]+1.2,L[22]+2.9,t); a.pose(**alive(blend(blend(STAND,dict(rot=(0,0,180),dy=.1,shL=(-60,5),elL=(-40,0),shR=(-60,-5),elR=(-40,0)),sm(T0,T0+.9,t)),PRY,sm(T0+.7,T0+1.4,t)),t,.2)); dl.location=(-.49-op,.822,1.1); dr.location=(.49+op,.822,1.1); r=sm(L[22]+1.6,L[22]+2.4,t); red.node_tree.nodes["Emission"].inputs[1].default_value=(.3+1.5*k)*r+.02; l.energy=(8+30*k)*r; look(vm((.9,-6.6,2.2),(.45,-4.9,.4),sm(0,.8,f)),vm((0,0,1.5),(0,0,.75),sm(0,.8,f)))
    return u
if __name__=="__main__":
    out=sys.argv[1]; K.WIDTH,K.SAMPLES,a,b=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1; off=int(sys.argv[7]) if len(sys.argv)>7 else 0; K.THREADS=int(os.environ.get("THREADS","4")); os.makedirs(out,exist_ok=True); cur=None; pick=[int(q) for q in os.environ["FR"].split(",")] if "FR" in os.environ else range(a+off,min(b,int(END*FPS)),step)
    for fr in pick:
        p=os.path.abspath(f"{out}/{fr:05d}.jpg")
        if os.path.exists(p): continue
        t=fr/FPS; name,t0,t1=next((s for s in SHOTS if s[1]<=t+1e-6<s[2]),SHOTS[-1])
        if name!=cur: K.new_scene(); C.scene.cycles.transparent_max_bounces=16; upd=globals()["s_"+name](t0,t1); cur=name
        upd(t); C.scene.render.filepath=p[:-4]+".part.jpg"; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+".part.jpg",p)
