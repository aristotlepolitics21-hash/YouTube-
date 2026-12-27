"""3D shots for "How a pressure cooker works" (Hindi Short). Reuses the helpers in ../submarine/render.py.
usage: render.py OUT_DIR WIDTH SAMPLES START_FRAME END_FRAME [STEP] [OFFSET]"""
import sys,os,math,random,importlib.util
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location("kit",HERE+"/../submarine/render.py"); K=importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
from mathutils import Vector
bpy,C,N=K.bpy,K.bpy.context,K.N
sm,mix,vm,obj,empty,loft,box,tube,ball,arrow,glow,simple,mat,val,setv,area,camera,Pts,env,c4=(getattr(K,k) for k in "sm mix vm obj empty loft box tube ball arrow glow simple mat val setv area camera Pts env c4".split())
FPS=24; END=61.7
SHOTS=[("hero",0,4.5),("top",4.5,7.7),("openpot",7.7,14.4),("seal",14.4,20.4),("steam",20.4,25.9),("hot",25.9,32.6),("dal",32.6,37.4),("lift",37.4,41.9),("blast",41.9,44.55),("notyet",44.55,48.3),("knob",48.3,51.0),("safety",51.0,56.5),("end",56.5,END)]
PI=math.pi
def rev(name,loop,m,cut=False,cap=None,parent=None,k=72,smooth=True):
    """revolve a closed (r,z) loop; cut=True keeps the back half and adds a flat cut face"""
    a=np.linspace(0,PI,k//2+1) if cut else np.linspace(0,2*PI,k,False); n=len(loop); na=len(a)
    v=[(r*math.cos(t),r*math.sin(t),z) for t in a for r,z in loop]; f=[]
    for i in range(na-1 if cut else na):
        for j in range(n): i2=(i+1)%na; j2=(j+1)%n; f.append((i*n+j,i2*n+j,i2*n+j2,i*n+j2))
    o=obj(name,v,f,m,False,parent)
    if smooth:
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.6)
    if cut:
        for s in (1,-1): obj(name+"cap",[(s*r,-.003,z) for r,z in loop],[tuple(range(n))],cap or m,False,parent)
    return o
def steel(name="ss",col=(.78,.78,.76),rough=.24):
    def b(n):
        oc=n("ShaderNodeTexCoord").outputs["Object"]; mp=n("ShaderNodeMapping",Vector=oc); mp.inputs["Scale"].default_value=(1.5,1.5,60)
        nz=n("ShaderNodeTexNoise",Vector=mp,Scale=2.0,Detail=3.0).outputs[0]
        return n("ShaderNodeBsdfPrincipled",Base_Color=n.col(nz,c4(tuple(x*.90 for x in col)),c4(col)),Metallic=.92,Roughness=n.m("ADD",rough-.06,n.m("MULTIPLY",nz,.14)))
    return mat(name,b,False)
def S(name,col,rough=.5,metal=0,emit=0): return simple(name,col,rough,metal,emit,False)
BODY=[(.0,0),(.99,0),(1.07,.03),(1.1,.1),(1.1,1.5),(1.03,1.5),(1.03,.12),(.98,.07),(0,.07)]
LID=[(.075,1.80),(.35,1.79),(.7,1.745),(1.0,1.67),(1.17,1.61),(1.215,1.56),(1.215,1.40),(1.165,1.40),(1.165,1.555),(1.12,1.592),(.98,1.61),(.7,1.68),(.35,1.725),(.075,1.735)]
GASK=[(1.095+.05*math.cos(a),1.546+.047*math.sin(a)) for a in np.linspace(0,2*PI,14,False)]
TUBE=[(.035,1.62),(.10,1.62),(.10,1.80),(.075,1.83),(.075,1.98),(.055,2.02),(.035,2.02)]
WT=[(0,1.965),(.034,2.022),(.10,2.022),(.10,1.90),(.20,1.90),(.215,1.93),(.215,2.30),(.19,2.36),(.10,2.39),(0,2.39)]
def handle(x0,x1,z,w,h,m,parent,sx=1):
    rs=[]
    for q,sc in((0,.75),(.06,.95),(.3,.8),(.6,1.0),(.92,1.05),(1,.7)):
        x=mix(x0,x1,q); rs.append([(sx*x,w*sc*np.sign(math.cos(a))*abs(math.cos(a))**.6,z+.05*q+h*sc*np.sign(math.sin(a))*abs(math.sin(a))**.6) for a in np.linspace(0,2*PI,20,False)])
    return obj("handle",*loft(rs),m,True,parent)
def cooker(cut=False,sx=1,lid=True):
    G=empty("cooker"); L=empty("lid",G); W=empty("weight",L); st=steel(); face=S("face",(.86,.80,.70),.45,.2,.12); blk=S("bak",(.018,.017,.018),.32); red=S("gasket",(.80,.045,.02),.45,0,.25); br=S("brass",(.80,.52,.16),.25,.9)
    rev("body",BODY,st,cut,face,G); handle(1.06,2.55,1.22,.17,.095,blk,G,sx)
    if not cut: handle(1.05,1.42,1.22,.2,.07,blk,G,-sx)
    if lid:
        rev("lid",LID,st,cut,face,L); rev("gask",GASK,red,cut,red,L); rev("tube",TUBE,br,cut,S("bface",(.95,.72,.32),.4,.2,.12),L); handle(1.16,2.5,1.55,.15,.075,blk,L,sx)
        rev("wt",WT,st,cut,face,W); rev("kn",[(0,2.37),(.13,2.39),(.17,2.46),(.15,2.55),(.08,2.60),(0,2.61)],blk,cut,S("kf",(.10,.09,.09),.5),W)
        if not cut:
            for i in range(8):
                a=i*PI/4+.2; tube("vh",(.20*math.cos(a),.20*math.sin(a),2.02),(.219*math.cos(a),.219*math.sin(a),2.02),.026,.026,blk,W)
            for z,r in((1.72,.12),(1.80,.085)): tube("sp",(-.35*sx,-.5,z),(-.35*sx,-.5,z+.07),r,r,br if z<1.75 else S("tin",(.7,.7,.72),.3,.8),L,6)
    return G,L,W
class Flames:
    def __init__(s,z=-.28,r=.52,n=28):
        def b(nn):
            u=nn("ShaderNodeSeparateXYZ",i0=nn("ShaderNodeTexCoord").outputs["Generated"]).outputs[2]; lw=nn("ShaderNodeLayerWeight",Blend=.5).outputs["Facing"]
            c=nn.col(nn.step(u,.15,.9),(.02,.16,1,1),(.25,.62,1,1)); a=nn.m("MULTIPLY",nn.m("SUBTRACT",1.0,nn.step(u,.35,1.0)),nn.m("ADD",.35,nn.m("MULTIPLY",lw,.6)))
            return nn("ShaderNodeMixShader",i0=a,i1=nn("ShaderNodeBsdfTransparent"),i2=nn("ShaderNodeEmission",i0=c,i1=2.6))
        m=mat("flame",b,False); s.f=[]; prof=[(.001,0),(.055,.06),(.075,.2),(.06,.42),(.03,.72),(.002,1)]
        base=rev("fl",prof+[(0,.5)],m,k=10); s.n=n; s.r=r; s.z=z
        for i in range(n):
            o=base if i==0 else bpy.data.objects.new("fl",base.data)
            if i: C.scene.collection.objects.link(o)
            s.f.append(o); o.visible_shadow=o.visible_diffuse=False
        l=bpy.data.lights.new("fl","POINT"); l.color=(.35,.55,1); l.shadow_soft_size=.4; s.l=bpy.data.objects.new("fl",l); s.l.location=(0,-.75,-.2); C.scene.collection.objects.link(s.l)
    def set(s,t,p):
        for i,o in enumerate(s.f):
            a=2*PI*i/s.n; k=1+.13*math.sin(t*23+i*2.4)+.1*math.sin(t*37+i*5.1); o.location=(s.r*math.cos(a),s.r*math.sin(a),s.z); o.rotation_euler=(0,mix(.35,.85,p),a); o.scale=(mix(.7,1.15,p),mix(.7,1.15,p),max(.01,mix(.13,.56,p)*k))
        s.l.data.energy=9*p+1
def stove(knob=False):
    blk=S("iron",(.02,.02,.022),.45,.3); rev("burn",[(0,-.42),(.5,-.42),(.54,-.36),(.52,-.27),(.40,-.25),(0,-.25)],S("burner",(.09,.085,.08),.4,.6)); rev("tray",[(.62,-.50),(1.15,-.50),(1.18,-.46),(1.15,-.47),(.64,-.48)],steel("tr"))
    for i in range(6):
        a=i*PI/3+.26; d=lambda r,z:(r*math.cos(a),r*math.sin(a),z); tube("gr",d(.42,-.04),d(1.45,-.04),.035,.035,blk,None,8); tube("gl",d(1.42,-.04),d(1.42,-.5),.035,.035,blk,None,8)
    box("top",(0,.1,-.56),(5.2,4.0,.12),steel("stt",(.62,.62,.62),.18)); box("front",(0,-1.95,-.85),(5.2,.12,.6),S("ff",(.05,.05,.055),.25,.4))
    KN=empty("knob"); KN.location=(0,-2.02,-.86); m=steel("kst"); ob=rev("kn",[(0,0),(.26,0),(.26,.05),(.2,.09),(.19,.2),(.15,.24),(0,.24)],m,parent=KN); ob.rotation_euler=(PI/2,0,0); box("km",(0,-.245,.10),(.035,.02,.16),S("mark",(1,.25,.03),.5,0,.9),KN); return KN
def kitchen():
    env((.9,.72,.55),(.9,.72,.55),0,.5,(.55,.38,.26),(.80,.72,.62))
    def tile(n):
        g=n("ShaderNodeNewGeometry").outputs["Position"]; s=n("ShaderNodeSeparateXYZ",i0=g); br=n("ShaderNodeTexBrick",Vector=n("ShaderNodeCombineXYZ",i0=s.outputs[0],i1=s.outputs[2]),Color1=(.035,.21,.22,1),Color2=(.05,.27,.27,1),Mortar=(.45,.42,.36,1),Scale=1.0); br.offset=0
        for k,v in(("Mortar Size",.018),("Brick Width",.62),("Row Height",.62)): br.inputs[k].default_value=v
        return n("ShaderNodeBsdfPrincipled",Base_Color=br.outputs[0],Roughness=.22)
    obj("wall",[(-9,3.2,-3),(9,3.2,-3),(9,3.2,9),(-9,3.2,9)],[(0,1,2,3)],mat("tile",tile,False),False)
    def gran(n): return n("ShaderNodeBsdfPrincipled",Base_Color=n.col(n.step(n("ShaderNodeTexNoise",Vector=n("ShaderNodeNewGeometry").outputs["Position"],Scale=38.0,Detail=2.0).outputs[0],.5,.68),(.02,.02,.022,1),(.22,.20,.18,1)),Roughness=.16)
    box("cab",(0,-1.75,-3.9),(18,.2,6.0),S("cab",(.10,.045,.02),.4)); [box("cabl",(x,-1.87,-3.9),(.03,.02,6.0),S("cl",(.02,.01,.005),.6)) for x in(-2.2,0,2.2)]; box("counter",(0,.6,-.72),(18,5.4,.2),mat("gran",gran,False)); box("shelf",(0,2.75,3.35),(9,.9,.1),S("wood",(.23,.10,.04),.45))
    st=steel("dabba"); cols=[None,(.72,.20,.03),None,(.75,.47,.05),None,(.30,.36,.06),None]
    for i,c in enumerate(cols):
        x=-3.3+i*1.1; h=(1.0,.75)[i%2]; r=(.42,.36)[i%2]; rev("jar",[(0,3.4),(r,3.4),(r,3.4+h),(r*1.03,3.4+h),(r*1.03,3.4+h+.13),(.1,3.4+h+.17),(.1,3.4+h+.25),(0,3.4+h+.25)],st if c is None else S("jar",c,.35),k=32).location=(x,2.75,0)
    rev("lota",[(0,-.62),(.38,-.62),(.5,-.35),(.45,-.05),(.3,.1),(.42,.2),(.36,.2),(.25,.1),(0,.05)],S("copper",(.75,.30,.13),.22,.95),k=40).location=(-2.9,1.9,0)
    rev("bowl",[(0,-.62),(.3,-.62),(.62,-.2),(.58,-.2),(.28,-.55),(0,-.55)],st,k=40).location=(2.9,1.7,0)
    for i in range(3): ball("tom",(2.72+.33*i,1.62+.1*(i%2),-.18+.06*(i%2)),.22,S("tom",(.75,.035,.015),.25))
    area((-5,-3.5,6),(0,0,1),700,3,(1,.80,.58)); area((5,-4,3),(0,0,1),240,3,(.65,.82,1)); area((0,1.5,6.5),(0,1,0),260,3,(1,.88,.7)); area((3.5,2.2,4.5),(0,0,1.6),260,1.2,(1,.85,.65))
def studio(): 
    env((.02,.012,.022),(.12,.045,.035),0,1.4,(.015,.012,.03),(.17,.06,.04)); area((-4,-5,5),(0,0,1),420,3,(1,.86,.70)); area((5,-4,1),(0,0,1),170,3,(.55,.75,1)); area((0,4,5),(0,0,1.4),300,3,(1,.55,.3))
class Puffs:
    """soft camera-facing steam puffs"""
    def __init__(s,n,strength=.95,col=(1,.97,.93)):
        C.scene.cycles.transparent_max_bounces=160; s.n=n
        o=obj("puff",[(0,0,-99)]*4*n,[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)],None,False); s.o=o; q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float); s.q=q
        r=np.random.default_rng(12); o.data.attributes.new("puv","FLOAT_VECTOR","POINT"); s.uv=np.concatenate([np.tile(q,(n,1)),np.repeat(r.random(n)*50,4)[:,None]],1).astype(np.float32); o.data.attributes.new("pa","FLOAT","POINT")
        o.data.attributes["puv"].data.foreach_set("vector",s.uv.ravel()); s.rot=r.random(n)*6.28
        def b(nn):
            a=nn("ShaderNodeAttribute"); a.attribute_name="puv"; v=a.outputs["Vector"]; p=nn("ShaderNodeAttribute"); p.attribute_name="pa"; x=nn("ShaderNodeSeparateXYZ",i0=v)
            rr=nn.m("SQRT",nn.m("ADD",nn.m("MULTIPLY",x.outputs[0],x.outputs[0]),nn.m("MULTIPLY",x.outputs[1],x.outputs[1]))); no=nn("ShaderNodeTexNoise",Vector=v,Scale=1.7,Detail=2.0).outputs[0]
            f=nn.m("MULTIPLY",nn.m("SUBTRACT",1.0,nn.step(nn.m("ADD",rr,nn.m("MULTIPLY",nn.m("SUBTRACT",no,.5),1.1)),.15,.95)),nn.m("SUBTRACT",1.0,nn.step(rr,.6,1.0)))
            return nn("ShaderNodeMixShader",i0=nn.m("MULTIPLY",f,p.outputs["Fac"]),i1=nn("ShaderNodeBsdfTransparent"),i2=nn("ShaderNodeEmission",i0=c4(col),i1=strength))
        o.data.materials.append(mat("puff",b,False)); o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
    def set(s,pos,size,alpha,cam,spin=0):
        n=min(s.n,len(pos)); P=np.full((s.n,3),-99.); P[:n]=pos[:n]; Z=np.zeros(s.n); Z[:n]=size[:n]; A=np.zeros(s.n); A[:n]=alpha[:n]; Z[A<.004]=0
        d=np.array(cam)-P; d/=np.linalg.norm(d,axis=1)[:,None]; u=np.cross([0,0,1.],d); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; w=np.cross(d,u); c,sn=np.cos(s.rot),np.sin(s.rot)
        U=u*c[:,None]+w*sn[:,None]; V=-u*sn[:,None]+w*c[:,None]; co=(P[:,None]+Z[:,None,None]*(U[:,None]*s.q[None,:,:1]+V[:,None]*s.q[None,:,1:])).reshape(-1,3)
        s.o.data.vertices.foreach_set("co",co.astype(np.float32).ravel()); s.o.data.attributes["pa"].data.foreach_set("value",np.repeat(A,4).astype(np.float32)); s.o.data.update()
R=np.random.default_rng(21).random((1200,6))
def jet(t,o,d,n,life=.9,L=2.2,spread=.35,s0=.06,s1=.55,alpha=.5,on=lambda b:1.0,rise=.5,seed=0,wind=.0):
    """stateless jet: returns pos,size,alpha"""
    r=np.roll(R,seed*97,0)[:n]; a=(r[:,0]+t/life)%1; born=t-a*life; g=np.array([on(b) for b in born]); d=np.array(d,float); d/=np.linalg.norm(d); u=np.cross(d,[.3,.9,.2]); u/=np.linalg.norm(u); w=np.cross(d,u); th=r[:,1]*2*PI; q=np.sqrt(r[:,2])*spread; s=1-(1-a)**1.8
    p=np.array(o)+d*(s*L*(.65+.5*r[:,3]))[:,None]+(u*np.cos(th)[:,None]+w*np.sin(th)[:,None])*(q*s*L)[:,None]; p[:,2]+=rise*a*a; p[:,0]+=wind*a*a+.06*np.sin(a*9+r[:,4]*6)*a
    return p,s0+s1*a**.8*(.7+.6*r[:,5]),alpha*g*np.minimum(1,a*12)*(1-a)**1.25
def cat(*js): return [np.concatenate(q) for q in zip(*js)]
def ring(t,z,n,on,seed=0,L=1.3,al=.45,r=.2,k=6,up=.35):  # whistle blast: sideways jets below the weight
    return cat(*[jet(t,(r*math.cos(a),r*math.sin(a),z),(math.cos(a),math.sin(a),up),n//k,.75,L,.30,.03,.38,al,on,.75,seed+i) for i,a in enumerate(np.linspace(.3,2*PI+.3,k,False))])
# ---------- section contents ----------
class Inside:
    def __init__(s,dal=420,mol=360):
        def b(n):
            z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeNewGeometry").outputs["Position"]); lv=val(n,"level",.85); t=val(n,"t"); am=val(n,"amp",.01)
            wv=n.m("MULTIPLY",n.m("ADD",n.m("SINE",n.m("ADD",n.m("MULTIPLY",z.outputs[0],7.0),n.m("MULTIPLY",t,9.0))),n.m("SINE",n.m("SUBTRACT",n.m("MULTIPLY",z.outputs[0],13.0),n.m("MULTIPLY",t,14.0)))),am)
            d=n.m("SUBTRACT",n.m("ADD",lv,wv),z.outputs[2]); c=n.col(n.step(d,0,.8),(.10,.50,.72,1),(.02,.20,.42,1)); c=n.col(val(n,"heat"),c,(.62,.16,.05,1)); c=n.col(n.m("LESS_THAN",d,.02),c,(.75,1,1,1))
            return n("ShaderNodeMixShader",i0=n.m("MULTIPLY",n.m("GREATER_THAN",d,0),n.m("ADD",.42,n.m("MULTIPLY",.5,n.m("LESS_THAN",d,.02)))),i1=n("ShaderNodeBsdfTransparent"),i2=n("ShaderNodeEmission",i0=c,i1=.9))
        s.w=mat("water",b,False); obj("ws",[(-1.03,-.02,.07),(1.03,-.02,.07),(1.03,-.02,1.4),(-1.03,-.02,1.4)],[(0,1,2,3)],s.w,False)
        a=np.linspace(0,PI,40); s.top=obj("wt",[(1.02*math.cos(x),1.02*math.sin(x),0) for x in a],[tuple(range(40))],glow("wtop",(.15,.55,.75),.8,.55),False)
        s.dal=Pts(dal,(.052,),S("dal",(.95,.55,.06),.5,0,.12)); s.dal.o[0].children[0].scale=(1,1,.55); r=np.random.default_rng(3); x=(r.random(dal)*2-1)*.96; y=r.random(dal)*np.sqrt(np.clip(.97-x*x,0,1)); s.dp=np.stack([x,y,.11+.26*r.random(dal)**1.3],1); s.dr=r.random((dal,3))
        s.mol=Pts(mol,(.024,),glow("mol",(1,.36,.07),1.0)); s.mr=r.random((mol,6)); s.mv=(r.random((mol,3))*.6+.5)*np.array([1.0,.7,1.3]); s.bub=Pts(260,(.022,.036,.055),K.bubble_mat()); s.br=r.random((3,260,4))
    def set(s,t,level=.85,boil=0,mol=0,phase=0,heat=0,ztop=1.62):
        for k,v in(("level",level),("t",t),("amp",.004+.018*boil),("heat",heat)): setv(s.w,k,v)
        s.top.location.z=level; q=s.dp.copy(); q[:,2]+=(.05+.42*s.dr[:,0]**2)*boil*(.5+.5*np.sin(t*(3+3*s.dr[:,1])+s.dr[:,2]*6)); q[:,0]+=.05*boil*np.sin(t*4+s.dr[:,1]*9); q[:,0]=np.clip(q[:,0],-.97,.97); s.dal.set([q])
        n=int(len(s.mr)*mol); tri=lambda v:np.abs((v%2)-1); x=(tri(s.mr[:,0]*2+phase*s.mv[:,0])*2-1)*.95; top=ztop-.30*np.abs(x)**2.2; y=.05+tri(s.mr[:,1]*2+phase*s.mv[:,1])*np.sqrt(np.clip(.9-x*x,0.001,1)); z=level+.05+tri(s.mr[:,2]*2+phase*s.mv[:,2])*(top-level-.1); s.mol.set([np.stack([x,y,z],1)[:n]])
        out=[]
        for i in range(3):
            b=s.br[i]; a=(b[:,3]+t*(1.3+.4*i))%1; x=(b[:,0]*2-1)*.95; out.append(np.stack([x+.03*np.sin(a*15+b[:,1]*6),b[:,2]*np.sqrt(np.clip(.95-x*x,0,1))*.6,.12+a*(level-.12)],1)[:int(260*boil)])
        s.bub.set(out)
class Thermo:
    def __init__(s,x=1.62,y=-.25,z0=.15,h=1.75):
        s.z0,s.h=z0,h; tube("glass",(x,y,z0),(x,y,z0+h),.085,.085,glow("gl",(.8,.9,1),.5,.16)); s.m=glow("merc",(1,.02,.01),1.0); ball("bulb",(x,y,z0-.06),.15,s.m); s.c=tube("col",(0,0,0),(0,0,1),.045,.045,s.m); s.c.location=(x,y,z0)
        w=glow("tick",(1,1,1),1.0); y2=glow("tick2",(1,.75,.1),1.3)
        for T in range(20,121,10): z=z0+h*(T-10)/115; box("tk",(x+.17,y,z),(.16 if T in(100,120) else .08,.02,.022),y2 if T in(100,120) else w)
        ball("cap",(x,y,z0+h),.086,w)
    def set(s,T): s.c.scale.z=max(.02,s.h*(T-10)/115)
def arrows(m,L,r,ps): 
    A=[]
    for p,d in ps: e=arrow("ar",m,L,r); e.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler(); A.append((e,Vector(p),Vector(d).normalized()))
    def set(s,t):
        for i,(e,p,d) in enumerate(A): e.scale=(max(.001,s),)*3; e.location=p+d*(.04*math.sin(t*9+i))
    return set
# ---------- shots ----------
def s_hero(T0,T1):
    kitchen(); stove(); F=Flames(); G,L,W=cooker(); G.rotation_euler.z=-.75; P=Puffs(620); look=camera(32); on=lambda b:sm(-.6,-.4,b)*(1-.75*sm(1.0,1.6,b))
    def u(t):
        f=(t-T0)/(T1-T0); F.set(t,.95); k=on(t); W.location=(.012*k*math.sin(t*90),0,.07*k+.012*k*math.sin(t*70)); c=vm((3.0,-7.6,2.9),(1.7,-6.2,2.45),sm(0,1,f)); look(c,vm((.1,0,1.65),(.05,0,1.75),f),0,.012*k,t); P.set(*cat(ring(t,1.95,264,on,0,1.5,.55),jet(t,(0,0,2.1),(0,0,1),90,1.3,2.2,.35,.1,.75,.36,on)),c)
    return u
def s_top(T0,T1):
    kitchen(); stove(); F=Flames(); G,L,W=cooker(); G.rotation_euler.z=-.75; P=Puffs(260); look=camera(40)
    def u(t):
        f=(t-T0)/(T1-T0); F.set(t,.95); k=.35+.25*math.sin(t*5); W.location=(.006*math.sin(t*60),0,.015*k); W.rotation_euler=(0,0,.5*f); a=mix(-.5,.35,f); c=(4.0*math.sin(a),-4.0*math.cos(a),2.9); look(c,(0,0,2.05)); P.set(*ring(t,1.94,240,lambda b:.5,3,.6,.30,.2,6,.6),c)
    return u
def s_openpot(T0,T1):
    studio(); F=Flames(); stove_mini(); cooker(True,-1,False); I=Inside(); Th=Thermo(); P=Puffs(200); look=camera(36)
    def u(t):
        f=(t-T0)/(T1-T0); hi=sm(11.4,12.4,t); b=sm(8.3,9.7,t); F.set(t,mix(.45,1.0,hi)); I.set(t,.95,b*(.55+.45*hi)); Th.set(mix(60,100,sm(7.7,9.6,t))+.35*math.sin(t*14)*b); c=vm((.9,-7.4,2.2),(.55,-6.2,1.9),sm(0,1,f)); look(c,(.32,0,.9)); P.set(*jet(t,(0,.3,1.05),(0,0,1),110,1.5,1.7,.5,.18,.5,.40,lambda x:sm(8.5,9.7,x)*(.6+.6*hi),.2),c)
    return u
def stove_mini():
    blk=S("iron",(.05,.05,.055),.4,.4); rev("burn",[(0,-.42),(.5,-.42),(.54,-.36),(.52,-.27),(.40,-.25),(0,-.25)],S("burner",(.16,.15,.14),.4,.6))
    for i in range(6): a=i*PI/3+.26; d=lambda r,z:(r*math.cos(a),r*math.sin(a),z); tube("gr",d(.42,-.04),d(1.35,-.04),.035,.035,blk,None,8)
def s_seal(T0,T1):
    studio(); F=Flames(); stove_mini(); G,L,W=cooker(True,-1); I=Inside(); look=camera(36); P=Puffs(160); gm=bpy.data.materials["gasket"].node_tree.nodes; gb=next(n for n in gm if n.type=="BSDF_PRINCIPLED")
    def u(t):
        q=sm(14.9,16.5,t); L.location.z=1.9*(1-q); L.rotation_euler.z=0; F.set(t,.8); b=mix(.7,.35,q); I.set(t,.95,b,0); gl=sm(17.0,17.5,t); gb.inputs["Emission Strength"].default_value=.25+1.1*gl*(.7+.3*math.sin(t*7)); a=sm(16.7,18.0,t); d=sm(19.3,20.4,t)*.35; a2=a*(1-d)
        c=vm((.5,-7.8,2.7),(1.55,-3.0,2.0),a2); look(c,vm((0,0,1.35),(.98,0,1.52),a2)); P.set(*jet(t,(0,.3,1.05),(0,0,1),160,1.4,1.3,.5,.18,.45,.25,lambda x:1-sm(15.3,16.2,x),.2),c)
    return u
def s_steam(T0,T1):
    studio(); F=Flames(); stove_mini(); cooker(True,-1); I=Inside(); look=camera(36); m=glow("po",(1,.12,.0),1.0); ps=[]
    for a in(-62,-34,-10,10,34,62): r=1.0; ps.append(((.62*math.sin(rad(a)),-.07,1.18+.16*math.cos(rad(a))),(math.sin(rad(a)),0,math.cos(rad(a))*.9)))
    A=arrows(m,.42,.035,ps)
    def u(t):
        f=(t-T0)/(T1-T0); F.set(t,.95); I.set(t,.85,.75*(1-.3*f),sm(20.6,25.2,t),(t-T0)*(1.0)+.32*(t-T0)**2); A(sm(24.0,24.5,t)*(1+.25*sm(24.5,25.9,t)),t); c=vm((.3,-6.9,1.9),(.0,-5.0,1.75),sm(0,1,f)); look(c,(.0,0,mix(1.05,1.2,f)),0,.008*sm(24,25.9,t),t)
    return u
rad=math.radians
def s_hot(T0,T1):
    studio(); F=Flames(); stove_mini(); cooker(True,-1); I=Inside(); Th=Thermo(); look=camera(36); A=arrows(glow("po",(1,.12,.0),1.0),.36,.034,[((x,-.07,1.36-.10*abs(x)),(0,0,-1)) for x in(-.75,-.45,-.15,.15,.45,.75)])
    def u(t):
        f=(t-T0)/(T1-T0); F.set(t,.95); h=sm(28.9,31.6,t); I.set(t,.85,.6*(1-sm(26.3,27.6,t))+.03,1,40+3.0*(t-T0),.75*h); Th.set(mix(100,120,h)); A(sm(26.0,26.5,t)*(1-.35*sm(28.6,29.2,t)),t); c=vm((.75,-6.5,1.9),(.6,-6.0,1.7),sm(0,1,f)); look(c,(.34,0,.95))
    return u
def s_dal(T0,T1):
    env((.035,.010,.006),(.20,.07,.02),.06,1.0); area((-4,-4,5),(0,0,0),420,3,(1,.8,.55)); area((4,-3,-2),(0,0,0),200,3,(1,.4,.15)); area((0,4,3),(0,0,0),300,2,(1,.75,.4)); look=camera(38)
    def b(n):
        p=n("ShaderNodeTexCoord").outputs["Object"]; no=n("ShaderNodeTexNoise",Vector=p,Scale=5.0,Detail=5.0).outputs[0]; q=val(n,"cook"); lw=n("ShaderNodeLayerWeight",Blend=.5).outputs["Facing"]
        c=n.col(n.m("MULTIPLY",q,.8),(.80,.40,.015,1),(.90,.56,.06,1)); front=n.m("SUBTRACT",1.0,n.step(n.m("ADD",n.m("SUBTRACT",1.0,lw),n.m("MULTIPLY",n.m("SUBTRACT",no,.5),.5)),n.m("SUBTRACT",val(n,"front",-.3),.12),n.m("ADD",val(n,"front2",-.3),.12)))
        bu=n("ShaderNodeBump",Strength=.4,Distance=.06,Height=no); return n("ShaderNodeBsdfPrincipled",Base_Color=c,Roughness=.42,Normal=bu,Emission_Color=(1,.16,.01,1),Emission_Strength=n.m("MULTIPLY",front,val(n,"glow",.8)))
    m=mat("grain",b); r=random.Random(4); g=[]; 
    pos=[(0,0,.15,.95),(-1.25,.9,1.25,.7),(1.2,.8,-1.05,.75),(-1.05,.4,-1.25,.62),(1.15,1.1,1.5,.66),(.1,2.0,2.5,.7),(-.1,1.7,-2.4,.7),(-2.2,2.2,.1,.7),(2.3,2.4,.3,.7),(-1.5,2.4,2.9,.6),(1.6,2.2,-2.9,.6)]
    base=[]
    for x,y,z,s in pos:
        e=empty("g"); e.location=(x,y,z); e.scale=(s,)*3; rot=(r.uniform(-.5,.5),r.uniform(-.6,.6),r.uniform(0,6)); hs=[]
        for sd in(1,-1):
            v=[];n1,n2=36,16
            for i in range(n2+1):
                ph=PI/2*i/n2
                for j in range(n1): th=2*PI*j/n1; v.append((math.cos(ph)*math.cos(th),math.cos(ph)*math.sin(th),sd*.55*math.sin(ph)))
            f=[(i*n1+j,i*n1+(j+1)%n1,(i+1)*n1+(j+1)%n1,(i+1)*n1+j) for i in range(n2) for j in range(n1)]+[tuple(range(n1))]
            o=obj("half",v,f,m,True,e); o.data.set_sharp_from_angle(angle=.9); hs.append((o,np.array(v)))
        g.append((e,rot,hs,r.random()*6)); base.append((x,y,z))
    H=Pts(300,(.022,.034),glow("heat",(1,.14,.01),1.1)); hr=np.random.default_rng(8).random((2,300,4))
    def u(t):
        f=(t-T0)/(T1-T0); h=sm(33.0,34.9,t); ck=sm(35.0,36.8,t)
        for k in("front","front2"): setv(m,k,mix(-.35,1.35,h))
        setv(m,"glow",.42*(1-.9*ck)); setv(m,"cook",ck)
        for (e,rot,hs,p),b0 in zip(g,base):
            e.location=(b0[0]+.04*math.sin(t*1.2+p),b0[1],b0[2]+.06*math.sin(t*1.5+p)); e.rotation_euler=(rot[0]+.12*math.sin(t+p),rot[1]+1.25+.1*math.sin(t*.8+p),rot[2]+.12*t)
            for i,(o,v) in enumerate(hs):
                q=v.copy(); w=1+ck*(.13+.045*np.sin(v[:,0]*5+p)*np.cos(v[:,1]*4+p)+.03*np.sin(v[:,0]*19+v[:,1]*23)*np.sin(v[:,1]*17+p)); q*=w[:,None]; sd=1 if i==0 else -1; q[:,2]+=sd*(.02+.14*ck); q[:,2]+=sd*ck*.22*np.maximum(0,v[:,0]); o.data.vertices.foreach_set("co",q.astype(np.float32).ravel()); o.data.update()
        o_=[]
        for i in range(2):
            b=hr[i]; a=(b[:,3]+t*.8)%1; th=b[:,0]*2*PI; cz=b[:,1]*2-1; d=np.stack([np.sqrt(1-cz*cz)*np.cos(th),np.sqrt(1-cz*cz)*np.sin(th),cz],1); o_.append((np.array([0,0,.15])+d*(2.6-1.75*a)[:,None])[:int(300*sm(32.6,33.2,t)*(1-sm(35.2,36.2,t)))])
        H.set(o_); look(vm((.7,-6.4,.8),(-.4,-4.9,.35),sm(0,1,f)),(0,0,.1))
    return u
def s_lift(T0,T1):
    studio(); G,L,W=cooker(True,-1); I=Inside(100,360); look=camera(40); P=Puffs(420); fl=Pts(150,(.012,.018),glow("mol2",(1,.36,.07),1.0)); r=np.random.default_rng(6).random((2,150,4)); up=arrows(glow("po",(1,.12,.0),1.0),.30,.028,[((0,-.09,1.62),(0,0,1))]); on=lambda b:sm(40.55,40.8,b)
    dn=arrows(glow("wd",(.0,.5,1),.9),.30,.028,[((-.42,-.05,2.42),(0,0,-1)),((.42,-.05,2.42),(0,0,-1))])
    def u(t):
        f=(t-T0)/(T1-T0); k=on(t); W.location=(.010*k*math.sin(t*85),0,.10*k+.018*k*math.sin(t*66)); I.set(t,.85,.05,1,90+3.5*(t-T0),.7); up(sm(38.6,39.1,t)*(.75+.2*k),t); dn(sm(38.0,38.4,t)*(1-sm(40.4,40.7,t)),t); o=[]
        for i in range(2): b=r[i]; a=(b[:,3]+t*1.7)%1; o.append(np.stack([(b[:,0]-.5)*.055*(1+4*np.clip(.35-a,0,1)*2),b[:,1]*.03,1.45+a*.55],1)[:int(150*mix(.55,1,k))])
        fl.set(o); c=vm((.5,-5.6,2.5),(.35,-3.0,2.25),sm(37.4,38.9,t)); look(c,vm((0,0,1.7),(0,0,2.05),sm(37.4,38.9,t)),0,.008*k,t)
        js=[jet(t,(s*.16,.02,1.93),(s,-.05,-.12),105,.55,1.1,.22,.02,.24,.6,on,.55,i+3) for i,s in enumerate((1,-1))]+[jet(t,(.1*s,.17,1.93),(s*.6,.8,.1),70,.6,1.0,.3,.03,.3,.4,on,.6,i+7) for i,s in enumerate((1,-1))]; P.set(*cat(*js),c)
    return u
def s_blast(T0,T1):
    kitchen(); stove(); F=Flames(); G,L,W=cooker(); G.rotation_euler.z=-.75; P=Puffs(760); look=camera(30); on=lambda b:1-.85*sm(44.0,44.4,b)
    def u(t):
        f=(t-T0)/(T1-T0); F.set(t,.95); W.location=(.016*math.sin(t*90),.01*math.sin(t*77),.09+.018*math.sin(t*70)); W.rotation_euler.z=t*2; a=mix(-.35,.35,f); d=mix(4.6,5.4,f); c=(d*math.sin(a),-d*math.cos(a),1.75); look(c,(0,0,2.35),.03*math.sin(t*3),.02,t); P.set(*cat(ring(t,1.96,320,on,2,1.9,.6,.2,8,.25),jet(t,(0,0,2.15),(0,0,1),120,1.2,2.8,.33,.12,.85,.42,on)),c)
    return u
def s_notyet(T0,T1):
    kitchen(); stove(); F=Flames(); G,L,W=cooker(); G.rotation_euler.z=-.75; P=Puffs(300); look=camera(34); on=lambda b:.35+.65*(1 if (b%1.3)<.35 else 0)
    def u(t):
        f=(t-T0)/(T1-T0); F.set(t,.95); k=on(t); W.location=(.01*k*math.sin(t*80),0,.05*k); a=mix(.55,.1,sm(0,1,f)); d=mix(7.4,6.6,f); c=(d*math.sin(a),-d*math.cos(a),2.3); look(c,(.1,0,1.5)); P.set(*ring(t,1.95,180,on,5,1.0,.42),c)
    return u
def s_knob(T0,T1):
    kitchen(); KN=stove(); F=Flames(); G,L,W=cooker(); G.rotation_euler.z=-.75; look=camera(34); P=Puffs(150)
    def u(t):
        f=(t-T0)/(T1-T0); q=sm(49.7,50.6,t); F.set(t,mix(.98,.16,q)); KN.rotation_euler=(0,-mix(1.57,-.6,q),0); c=vm((.9,-6.6,.55),(.35,-5.6,.15),sm(0,1,f)); look(c,vm((0,-.8,.25),(0,-.8,-.15),f)); P.set(*ring(t,1.95,150,lambda b:.5*(1-q),5,.6,.3),c)
    return u
def s_safety(T0,T1):
    studio(); st=steel(); face=S("face",(.86,.80,.70),.45,.2,.12); br=S("brass",(.80,.52,.16),.25,.9); bf=S("bface",(.95,.68,.26),.4,.2,.15); look=camera(38); area((0,-4,3),(0,0,0),120,2)
    rev("plate",[(.30,-.09),(2.6,-.09),(2.6,.09),(.30,.09)],st,True,face); rev("plug",[(.12,-.34),(.42,-.34),(.42,-.10),(.29,-.10),(.29,.10),(.46,.10),(.46,.40),(.36,.46),(.12,.46)],br,True,bf)
    def b(n): h=val(n,"heat"); return n("ShaderNodeBsdfPrincipled",Base_Color=n.col(h,(.62,.66,.72,1),(1,.35,.05,1)),Metallic=.4,Roughness=.3,Emission_Color=(1,.22,.02,1),Emission_Strength=n.m("MULTIPLY",h,1.6))
    fm=mat("fuse",b,False); CO=rev("core",[(0,-.30),(.12,-.30),(.12,.40),(.09,.43),(0,.43)],fm,True,fm); caps=[o for o in bpy.data.objects if o.name.startswith("corecap")]; drops=Pts(90,(.03,.05),glow("drop",(1,.16,.01),1.1)); dr=np.random.default_rng(2).random((2,90,5))
    mo=Pts(420,(.045,),glow("mol",(1,.36,.07),1.0)); mr=np.random.default_rng(3).random((420,6)); P=Puffs(460); on=lambda x:sm(54.35,54.6,x); A=arrows(glow("po",(1,.12,.0),1.0),.55,.05,[((x,-.2,-1.0),(0,0,1)) for x in(-1.0,-.0,1.0)])
    def u(t):
        f=(t-T0)/(T1-T0); h=sm(52.6,54.0,t); g=sm(53.7,54.4,t); setv(fm,"heat",h); 
        for o in [CO]+caps: o.scale=(1,1,max(.001,1-g)); o.location.z=.43*g*.9
        tri=lambda v:np.abs((v%2)-1); s=(t-T0)*(1.6+.25*(t-T0)); k=on(t); x=(tri(mr[:,0]*2+s*(.5+mr[:,3]*.5))*2-1)*1.9; z=-.42-tri(mr[:,2]*2+s*(.5+mr[:,4]*.6))*2.2; y=tri(mr[:,1]*2+s*.4)*1.2; q=np.stack([x,y,z],1); e=mr[:,5]<.35*k
        a=(mr[:,4]+t*1.8)%1; q[e]=np.stack([(mr[:,0]-.5)*.18*(1+3*(1-a)),mr[:,1]*.09,-1.3+2.0*a],1)[e]; mo.set([q]); A(sm(51.9,52.4,t)*(1-.6*k),t)
        o=[]
        for i in range(2):
            b_=dr[i]; t0=53.9+.7*b_[:,0]; a=t-t0; p=np.stack([(b_[:,1]-.5)*2.4*a,-.05-(b_[:,2])*.8*a,.45+(2.2+2.5*b_[:,3])*a-3.2*a*a],1); p[(a<0)|(a>1.6)]=-99; o.append(p)
        drops.set(o); c=vm((.9,-7.2,1.5),(.5,-5.6,.9),sm(0,.6,f)); c=vm(c,(.5,-7.4,1.2),sm(54.3,55.2,t)); look(c,vm((0,0,.0),(0,0,.75),sm(54.2,55.2,t)),0,.012*k,t); P.set(*jet(t,(0,.04,.5),(0,0,1),240,.8,3.6,.16,.07,.6,.6,on,.2,4),c)
    return u
def s_end(T0,T1):
    kitchen(); stove(); F=Flames(); G,L,W=cooker(); G.rotation_euler.z=-.75; P=Puffs(560); look=camera(32); on=lambda b:.12+.88*sm(58.9,59.2,b)*(1-.6*sm(60.6,61.2,b))
    def u(t):
        f=(t-T0)/(T1-T0); F.set(t,.35); k=on(t); W.location=(.012*k*math.sin(t*90),0,.07*k); a=mix(-.55,.38,sm(0,1,f)); d=mix(5.6,7.8,f); c=(d*math.sin(a),-d*math.cos(a),mix(2.5,2.9,f)); look(c,(.1,0,1.7)); P.set(*cat(ring(t,1.95,240,on,1,1.4,.55),jet(t,(0,0,2.1),(0,0,1),90,1.3,2.2,.35,.1,.75,.36,on)),c)
    return u
if __name__=="__main__":
    out=sys.argv[1]; K.WIDTH,K.SAMPLES,a,b=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1; off=int(sys.argv[7]) if len(sys.argv)>7 else 0; K.THREADS=int(os.environ.get("THREADS","4")); os.makedirs(out,exist_ok=True); cur=None
    for fr in range(a+off,b,step):
        p=os.path.abspath(f"{out}/{fr:05d}.jpg")
        if os.path.exists(p): continue
        t=fr/FPS; name,t0,t1=next((s for s in SHOTS if s[1]<=t+1e-6<s[2]),SHOTS[-1])
        if name!=cur: K.new_scene(); upd=globals()["s_"+name](t0,t1); cur=name
        upd(t); C.scene.render.filepath=p[:-4]+".part.jpg"; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+".part.jpg",p)
