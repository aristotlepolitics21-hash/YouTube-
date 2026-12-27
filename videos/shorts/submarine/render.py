"""3D shots for "How a submarine dives and surfaces".
usage: python render.py OUT_DIR WIDTH SAMPLES START_FRAME END_FRAME [STEP] [OFFSET]   (24 fps, global frames; existing frames are skipped)"""
import bpy, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix
FPS=24
SHOTS=[("surface",0,5.2),("dip",5.2,7.75),("cutaway",7.75,15.2),("holes",15.2,21.6),("flood",21.6,27.5),("hover",27.5,35.4),
 ("prop",35.4,37.4),("planes",37.4,41.2),("deep",41.2,46.7),("blow",46.7,54.9),("rise",54.9,57.8),("breach",57.8,61.6)]
def sm(a,b,t):
    x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def mix(a,b,f): return a+(b-a)*f
def vm(a,b,f): return tuple(mix(x,y,f) for x,y in zip(a,b))
C=bpy.context
# ---------- shading ----------
class N:
    """tiny node-tree helper"""
    def __init__(s,tree): s.t=tree; s.n=tree.nodes; s.l=tree.links
    def __call__(s,kind,_op=None,**inp):
        n=s.n.new(kind)
        if _op:
            for k in ("operation","blend_type","data_type"):
                if hasattr(n,k) and k!="data_type":
                    setattr(n,k,_op); break
        for k,v in inp.items():
            key=int(k[1:]) if k[0]=="i" and k[1:].isdigit() else k.replace("_"," ")
            s.set(n.inputs[key],v)
        return n
    def set(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.l.new(v,sock)
        elif isinstance(v,bpy.types.Node): s.l.new(v.outputs[0],sock)
        else: sock.default_value=v
    def m(s,op,a,b=0.0,c=None):
        n=s("ShaderNodeMath",op,i0=a,i1=b)
        if c is not None: s.set(n.inputs[2],c)
        return n
    def step(s,v,lo,hi):
        n=s("ShaderNodeMapRange",i0=v,i1=lo,i2=hi); n.interpolation_type="SMOOTHSTEP"; return n
    def col(s,f,a,b): return s("ShaderNodeMixRGB","MIX",i0=f,i1=a,i2=b)
def c4(c): return (*c,1)
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global FOG,TIME; 
    s=C.scene; s.render.engine="CYCLES"; cy=s.cycles
    cy.samples=SAMPLES; cy.use_denoising=os.environ.get("DN","1")=="1"; cy.denoising_quality=os.environ.get("DQ","FAST"); cy.denoising_prefilter=os.environ.get("DP","FAST"); cy.max_bounces=2; cy.diffuse_bounces=1; cy.glossy_bounces=1; cy.transmission_bounces=1
    cy.transparent_max_bounces=12; cy.caustics_reflective=cy.caustics_refractive=False; cy.use_adaptive_sampling=False
    cy.sample_clamp_indirect=3; s.render.threads_mode="FIXED"; s.render.threads=THREADS
    s.render.resolution_x=WIDTH; s.render.resolution_y=WIDTH*16//9; s.render.image_settings.file_format="JPEG"; s.render.image_settings.quality=95
    s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"
    g=bpy.data.node_groups.new("Fog","ShaderNodeTree"); FOG=g
    g.interface.new_socket("S",in_out="INPUT",socket_type="NodeSocketShader"); g.interface.new_socket("S",in_out="OUTPUT",socket_type="NodeSocketShader")
    n=N(g); i=n("NodeGroupInput"); o=n("NodeGroupOutput")
    d=n("ShaderNodeCameraData").outputs["View Distance"]; k=n("ShaderNodeValue"); k.name="k"
    f=n.m("SUBTRACT",1.0,n.m("EXPONENT",n.m("MULTIPLY",n.m("MULTIPLY",d,k),-1.0)))
    f=n.m("MULTIPLY",f,n("ShaderNodeLightPath").outputs["Is Camera Ray"])
    z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeNewGeometry").outputs["Incoming"]).outputs[2]
    c=n.col(n.step(n.m("MULTIPLY",z,-1.0),-.6,.8),(0,0,0,1),(1,1,1,1)); c.name="c"
    e=n("ShaderNodeEmission",i0=c); mx=n("ShaderNodeMixShader",i0=f,i1=i.outputs[0],i2=e); g.links.new(mx.outputs[0],o.inputs[0])
    w=bpy.data.worlds.new("W"); s.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); n=N(w.node_tree)
    z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeTexCoord").outputs["Generated"]).outputs[2]
    c=n.col(n.step(z,-.6,.8),(0,0,0,1),(1,1,1,1)); c.name="c"; b=n("ShaderNodeBackground",i0=c); b.name="b"; n.l.new(b.outputs[0],n("ShaderNodeOutputWorld").inputs[0])
def env(lo,hi,k,strength=1.0,wlo=None,whi=None):
    FOG.nodes["k"].outputs[0].default_value=k
    FOG.nodes["c"].inputs[1].default_value=c4(lo); FOG.nodes["c"].inputs[2].default_value=c4(hi)
    w=C.scene.world.node_tree.nodes; w["c"].inputs[1].default_value=c4(wlo or lo); w["c"].inputs[2].default_value=c4(whi or hi); w["b"].inputs[1].default_value=strength
def mat(name,build,fog=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); n=N(m.node_tree)
    s=build(n); o=n("ShaderNodeOutputMaterial")
    if fog:
        g=n("ShaderNodeGroup"); g.node_tree=FOG; n.set(g.inputs[0],s.outputs[0]); s=g
    n.l.new(s.outputs[0],o.inputs[0]); return m
def simple(name,col,rough=.5,metal=0,emit=0,fog=True):
    def b(n):
        return n("ShaderNodeBsdfPrincipled",Base_Color=c4(col),Roughness=rough,Metallic=metal,Emission_Color=c4(col),Emission_Strength=emit)
    return mat(name,b,fog)
def glow(name,col,strength=1,alpha=1.0,fog=False):
    def b(n):
        e=n("ShaderNodeEmission",i0=c4(col),i1=strength)
        a=n("ShaderNodeMixShader",i0=alpha,i1=n("ShaderNodeBsdfTransparent"),i2=e); a.name="alpha"; return a
    return mat(name,b,fog)
def val(n,name,v=0.0):
    x=n("ShaderNodeValue"); x.name=name; x.outputs[0].default_value=v; return x
def setv(m,name,v): m.node_tree.nodes[name].outputs[0].default_value=v
# ---------- geometry ----------
def obj(name,v,f,m=None,smooth=True,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,x)) for x in v],[],f); me.validate(); me.update()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); C.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    o.parent=parent; return o
def empty(name="e",parent=None):
    o=bpy.data.objects.new(name,None); C.scene.collection.objects.link(o); o.parent=parent; return o
def loft(rings,cap=True):
    k=len(rings[0]); v=[p for r in rings for p in r]; f=[]
    for i in range(len(rings)-1):
        for j in range(k): f.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    if cap: f+= [tuple(range(k))[::-1],tuple(range((len(rings)-1)*k,len(rings)*k))]
    return v,f
def box(name,c,s,m,parent=None):
    x,y,z=[q/2 for q in s]; v=[(c[0]+a*x,c[1]+b*y,c[2]+d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)]
    return obj(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False,parent)
def tube(name,a,b,r0,r1,m,parent=None,k=20):
    a=Vector(a);b=Vector(b);d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u)
    ring=lambda c,r:[c+(u*math.cos(t)+w*math.sin(t))*r for t in np.linspace(0,2*math.pi,k,False)]
    return obj(name,*loft([ring(a,r0),ring(b,r1)]),m,False,parent)
def ball(name,c,r,m,parent=None,k=16):
    v,f=loft([[(c[0]+r*math.sin(p)*math.cos(t),c[1]+r*math.sin(p)*math.sin(t),c[2]+r*math.cos(p)) for t in np.linspace(0,2*math.pi,k,False)] for p in np.linspace(.02,math.pi-.02,k//2+1)])
    return obj(name,v,f,m,True,parent)
def foil(n=20,th=.16):
    t=np.linspace(0,2*math.pi,n,False); x=.5*np.cos(t); y=th*np.sin(t)*(.75+.5*np.cos(t)); return np.stack([x,y],1)
def arrow(name,m,L=1.6,r=.09,parent=None):
    e=empty(name,parent); tube(name+"s",(0,0,0),(0,0,L*.68),r,r,m,e); tube(name+"h",(0,0,L*.66),(0,0,L),r*2.6,.002,m,e); return e
# ---------- submarine (axis x, bow +x, outer radius 1, length 13) ----------
def prof(x):
    if x>3.8: q=(x-3.8)/2.7; return math.sqrt(max(0,1-q**2.3))
    if x<-2: q=(-2-x)/4.5; return max(.0,1-.93*q**1.9)
    return 1.0
def sub_material():
    def b(n):
        oc=n("ShaderNodeTexCoord").outputs["Object"]; sp=n("ShaderNodeSeparateXYZ",i0=oc); x,y,z=sp.outputs
        nz=n("ShaderNodeTexNoise",Vector=oc,Scale=3.0,Detail=5.0).outputs[0]
        z2=n.m("ADD",z,n.m("MULTIPLY",n.m("SUBTRACT",nz,.5),.03))
        c=n.col(n.step(z2,-.22,-.20),(.20,.022,.016,1),(.035,.042,.05,1))
        c=n.col(n.m("MULTIPLY",n.step(nz,.35,.75),.45),c,(.09,.10,.11,1))
        # plate seams + limber holes along the flank
        fx=n.m("FRACT",n.m("MULTIPLY",x,1.25)); seam=n.m("LESS_THAN",fx,.022)
        ang=n.m("FRACT",n.m("MULTIPLY",n.m("ARCTAN2",y,z),2.55)); seam=n.m("MAXIMUM",seam,n.m("LESS_THAN",ang,.022))
        c=n.col(n.m("MULTIPLY",seam,.6),c,(.004,.004,.005,1))
        hx=n.m("FRACT",n.m("MULTIPLY",x,3.0)); hole=n.m("MULTIPLY",n.m("LESS_THAN",hx,.62),n.m("LESS_THAN",n.m("ABSOLUTE",n.m("ADD",z,.80)),.045))
        hole=n.m("MULTIPLY",hole,n.m("LESS_THAN",n.m("ABSOLUTE",x),4.2)); c=n.col(hole,c,(0,0,0,1))
        # light caustics from above
        t=val(n,"t"); mp=n("ShaderNodeVectorMath","ADD",i0=oc,i1=n("ShaderNodeCombineXYZ",i0=n.m("MULTIPLY",t,.3),i2=n.m("MULTIPLY",t,.35)))
        vo=n("ShaderNodeTexVoronoi",Vector=mp,Scale=2.2); vo.feature="SMOOTH_F1"; ca=n.m("POWER",vo.outputs[0],3.0)
        up=n.step(n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeNewGeometry").outputs["Normal"]).outputs[2],.0,.9)
        em=n.m("MULTIPLY",n.m("MULTIPLY",ca,up),val(n,"caustic"))
        bu=n("ShaderNodeBump",Strength=.25,Distance=.02,Height=n.m("SUBTRACT",nz,seam))
        p=n("ShaderNodeBsdfPrincipled",Base_Color=c,Roughness=n.m("ADD",.28,n.m("MULTIPLY",nz,.25)),Metallic=.25,Normal=bu,Emission_Color=(.35,.8,1,1),Emission_Strength=em)
        # cutaway window on the camera side (y<0)
        cut=val(n,"cut"); inn=n.m("MULTIPLY",n.m("LESS_THAN",y,-.02),n.m("LESS_THAN",n.m("ABSOLUTE",n.m("SUBTRACT",x,.2)),cut)); inn=n.m("MULTIPLY",inn,n.m("LESS_THAN",n.m("ABSOLUTE",z),2.0))
        edge=n.m("LESS_THAN",n.m("ABSOLUTE",n.m("SUBTRACT",n.m("ABSOLUTE",n.m("SUBTRACT",x,.2)),cut)),.035); edge=n.m("MULTIPLY",edge,n.m("MULTIPLY",n.m("LESS_THAN",y,0),n.m("GREATER_THAN",cut,.05)))
        s=n("ShaderNodeMixShader",i0=edge,i1=p,i2=n("ShaderNodeEmission",i0=(.3,.9,1,1),i1=2.0))
        return n("ShaderNodeMixShader",i0=inn,i1=s,i2=n("ShaderNodeBsdfTransparent"))
    return mat("sub",b)
def make_sub(cut=False):
    S=empty("sub"); M=sub_material(); steel=simple("steel",(.03,.035,.042),.35,.4); bronze=simple("bronze",(.55,.30,.09),.25,.9)
    xs=np.concatenate([np.linspace(-6.5,-2,24),np.linspace(-1.8,3.6,10),3.8+2.7*np.sin(np.linspace(0,math.pi/2,26))]); th=np.linspace(0,2*math.pi,64,False)
    v,f=loft([[(x,max(.004,prof(x))*math.cos(t),max(.004,prof(x))*math.sin(t)) for t in th] for x in xs]); H=obj("hull",v,f,M,parent=S)
    fo=foil(28,.15); rings=[]
    for z,sc in [(.8,1.08),(1.0,1.03),(1.15,1),(1.75,.97),(1.86,.94),(1.92,.85),(1.94,.6)]: rings.append([(1.9+p[0]*2.3*sc,p[1]*1.75*sc,z) for p in fo])
    obj("sail",*loft(rings),steel,parent=S)
    for i,(dx,h,r) in enumerate([(.5,2.75,.035),(.25,2.5,.05),(-.1,2.95,.028)]): tube(f"mast{i}",(1.9+dx,0,1.85),(1.9+dx,0,h),r,r,steel,S); ball(f"mh{i}",(1.9+dx,0,h),r*1.5,steel,S)
    def fin(name,org,span,ch0,ch1,ax,parent):
        fo=foil(20,.07); rs=[]
        for q in (0,.5,.92,1):
            ch=mix(ch0,ch1,q)*(1 if q<1 else .85); rs.append([(p[0]*ch-.25*q*ch0,p[1]*ch*ax[2]+span*q*ax[1],p[1]*ch*ax[1]*(1 if ax[1] else 0)+span*q*ax[2]) for p in fo])
        o=obj(name,*loft(rs),steel,parent=parent); o.location=org; return o
    S["x"]=1; planes=[fin("pl",(2.35,.2,1.45),1.15,.75,.5,(0,1,0),S),fin("pr",(2.35,-.2,1.45),-1.15,.75,.5,(0,1,0),S)]
    stern=[fin("sl",(-5.3,.2,0),1.15,1.1,.65,(0,1,0),S),fin("sr",(-5.3,-.2,0),-1.15,1.1,.65,(0,1,0),S)]
    fin("ru",(-5.3,0,.2),1.25,1.1,.7,(0,0,1),S); fin("rd",(-5.3,0,-.2),-1.15,1.1,.7,(0,0,1),S)
    P=empty("prop",S); P.location=(-6.62,0,0); tube("hub",(-.35,0,0),(.2,0,0),.04,.15,bronze,P)
    for b in range(7):
        rs=[]
        for q in np.linspace(0,1,9):
            r=mix(.1,.95,q); ch=.34*math.sin(math.pi*min(1,.22+.75*q))**.7*(1-.4*q**5); tw=mix(1.05,.42,q); sk=.75*q*q+b*2*math.pi/7
            ring=[]
            for p in foil(12,.05):
                a=p[0]*ch*math.cos(tw)/r+sk; ring.append((p[0]*ch*math.sin(tw)+p[1]*.5,r*math.cos(a),r*math.sin(a)))
            rs.append(ring)
        obj(f"b{b}",*loft(rs),bronze,parent=P)
    if cut:
        inner=simple("inner",(.42,.44,.46),.4,.3); th=np.linspace(0,2*math.pi,48,False)
        obj("ph",*loft([[(x,.72*math.cos(t),.72*math.sin(t)) for t in th] for x in np.linspace(-3,3.6,14)]),inner,parent=S)
        air=glow("air",(.25,.85,1),1.5,.35); S["air"]=1
        for i in range(5):  # air tanks as glowing half-shells
            x0=-2.75+i*1.22; v,f=loft([[(x,.93*math.cos(t),.93*math.sin(t)) for t in np.linspace(math.pi*.55,math.pi*1.92,40)] for x in (x0,x0+1.02)],False)
            f=[q for q in f if not (q[0]%40==39)]; obj(f"tank{i}",v,f,air,parent=S)
            rib=[[(x0+1.12+dx,r*math.cos(t),r*math.sin(t)) for r in (.72,)for t in th] for dx in(0,)]
            v=[(x0+1.12,r*math.cos(t),r*math.sin(t)) for t in th for r in(.72,.985)]; n_=len(th); obj(f"rib{i}",v,[(2*j,2*j+1,2*((j+1)%n_)+1,2*((j+1)%n_)) for j in range(n_)],inner,parent=S)
        S["airmat"]="air"
    return S,M,planes,stern,P
# ---------- water ----------
WAVES=[(random.Random(i).uniform(-1,1)*1.1,random.Random(i+50).uniform(.35,2.6)*(1+.12*i),random.Random(i+90).uniform(0,6)) for i in range(16)]
def wave_h(x,y,t,amp):
    h=0
    for a,k,p in WAVES: h=h+amp/k**1.15*np.sin(k*(x*math.cos(a)+y*math.sin(a))+math.sqrt(9.8*k)*.55*t+p)*.42
    return h
def ocean(size=70,n=260,under=False):
    s=np.linspace(-1,1,n); s=np.sign(s)*np.abs(s)**1.8*size; X,Y=np.meshgrid(s,s,indexing="ij"); co=np.stack([X,Y,X*0],-1).reshape(-1,3)
    f=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)]
    def b(nn):
        t=val(nn,"t"); g=nn("ShaderNodeNewGeometry"); no=nn("ShaderNodeTexNoise",Vector=g.outputs["Position"],Scale=1.6,Detail=5.0); no.noise_dimensions="4D"; nn.set(no.inputs["W"],nn.m("MULTIPLY",t,.5))
        bu=nn("ShaderNodeBump",Strength=.35,Distance=.12,Height=no.outputs[0])
        z=nn("ShaderNodeSeparateXYZ",i0=g.outputs["Position"]).outputs[2]
        crest=nn.m("MULTIPLY",nn.step(z,.30,.62),nn.step(nn("ShaderNodeTexNoise",Vector=g.outputs["Position"],Scale=7.0,Detail=6.0).outputs[0],.52,.62))
        if under:
            lw=nn("ShaderNodeLayerWeight",Blend=.35,Normal=bu); c=nn.col(nn.m("POWER",lw.outputs["Facing"],1.3),(.75,1.15,1.2,1),(.01,.10,.19,1))
            return nn("ShaderNodeEmission",i0=c,i1=1.3)
        p=nn("ShaderNodeBsdfPrincipled",Base_Color=nn.col(crest,(.004,.035,.055,1),(.75,.85,.88,1)),Roughness=nn.m("ADD",.07,nn.m("MULTIPLY",crest,.5)),IOR=1.33,Normal=bu,Emission_Color=(.0,.10,.13,1),Emission_Strength=.22)
        return p
    o=obj("sea",co,f,mat("sea",b)); o["n"]=n
    def up(t,amp,dz=0):
        c=co.copy(); c[:,2]=wave_h(c[:,0],c[:,1],t,amp)+dz; o.data.vertices.foreach_set("co",c.astype(np.float32).ravel()); o.data.update(); setv(o.data.materials[0],"t",t)
    return o,up
class Pts:
    """cloud of small spheres in 3 sizes, positions set each frame"""
    def __init__(s,n,sizes,m):
        s.o=[]; s.n=n
        for i,r in enumerate(sizes):
            p=obj("pts",[(0,0,-99)]*n,[]); b=ball("pt",(0,0,0),r,m,p,10 if r>.02 else 6); p.instance_type="VERTS"; s.o.append(p)
    def set(s,arrs):
        for o,a in zip(s.o,arrs):
            a=np.asarray(a,np.float32).reshape(-1,3); q=np.full((s.n,3),-99,np.float32); q[:len(a)]=a[:s.n]; o.data.vertices.foreach_set("co",q.ravel()); o.data.update()
def bubble_mat():
    def b(n):
        lw=n("ShaderNodeLayerWeight",Blend=.35).outputs["Facing"]
        e=n("ShaderNodeEmission",i0=(.7,.95,1,1),i1=1.2); g=n("ShaderNodeBsdfGlossy",Roughness=.05)
        return n("ShaderNodeMixShader",i0=n.m("ADD",.12,n.m("MULTIPLY",n.m("POWER",lw,1.6),.8)),i1=n("ShaderNodeBsdfTransparent"),i2=n("ShaderNodeAddShader",i0=e,i1=g))
    return mat("bub",b)
def snow(center,span,n=260):
    r=np.random.default_rng(3); P=Pts(n,(.012,),glow("snow",(.6,.85,.95),.7)); base=r.random((n,3)); span=np.array(span)
    def up(t,cam,v=(0,0,-.08)):
        q=(base*span+np.array(v)*t-np.array(cam)+span/2)%span-span/2+np.array(cam); d=np.linalg.norm(q-np.array(cam),axis=1); q[d<1.2]=-99; P.set([q])
    return up
def rays(z=6,n=9,span=16,y=7,strength=.35):
    def b(nn):
        u=nn("ShaderNodeSeparateXYZ",i0=nn("ShaderNodeAttribute").outputs["Vector"]); [setattr(q,"attribute_name","ruv") for q in nn.n if q.type=="ATTRIBUTE"]; oi=nn("ShaderNodeObjectInfo").outputs["Random"]; t=val(nn,"t")
        a=nn.m("SINE",nn.m("MULTIPLY",u.outputs[0],math.pi)); a=nn.m("POWER",a,2.0); a=nn.m("MULTIPLY",a,nn.m("MULTIPLY",nn.m("POWER",u.outputs[1],1.3),nn.step(nn.m("SUBTRACT",1.0,u.outputs[1]),0,.3)))
        fl=nn.m("ADD",.55,nn.m("MULTIPLY",.45,nn.m("SINE",nn.m("ADD",nn.m("MULTIPLY",t,1.1),nn.m("MULTIPLY",oi,20.0)))))
        return nn("ShaderNodeAddShader",i0=nn("ShaderNodeBsdfTransparent"),i1=nn("ShaderNodeEmission",i0=(.35,.85,1,1),i1=nn.m("MULTIPLY",nn.m("MULTIPLY",a,fl),strength)))
    m=mat("ray",b,False); r=random.Random(5)
    for i in range(n):
        x=-span/2+span*i/(n-1)+r.uniform(-.8,.8); w=r.uniform(.35,1.1); yy=y+r.uniform(-2,4); L=14
        v=[];uv=[];K=8
        for a in range(K+1):
            for b_ in range(K+1): q=a/K; h=b_/K; ww=w*(1+1.2*q); v.append((x+4*q+ww*(2*h-1),yy,z-L*q)); uv.append((h,1-q,0))
        o=obj("ray",v,[(a*(K+1)+b_,a*(K+1)+b_+1,(a+1)*(K+1)+b_+1,(a+1)*(K+1)+b_) for a in range(K) for b_ in range(K)],m,False)
        o.data.attributes.new("ruv","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.array(uv,np.float32).ravel())
    return m
# ---------- lights / camera ----------
def sun(e,rot,col=(1,1,1),ang=.05):
    l=bpy.data.lights.new("sun","SUN"); l.energy=e; l.color=col; l.angle=ang; o=bpy.data.objects.new("sun",l); o.rotation_euler=[math.radians(a) for a in rot]; C.scene.collection.objects.link(o); return o
def area(loc,tgt,e,size,col=(1,1,1)):
    l=bpy.data.lights.new("a","AREA"); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new("a",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); C.scene.collection.objects.link(o); return o
def camera(lens=35):
    c=bpy.data.cameras.new("c"); c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.clip_end=400; o=bpy.data.objects.new("c",c); C.scene.collection.objects.link(o); C.scene.camera=o
    def look(p,t,roll=0,shake=0,time=0):
        p=Vector(p); 
        if shake: p+=Vector((math.sin(time*31),math.sin(time*27+1),math.sin(time*37+2)))*shake
        o.location=p; q=(Vector(t)-p).to_track_quat("-Z","Y"); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,"Z")).to_euler()
    return look
SKY=((.50,.62,.70),(.10,.27,.52)); SEA=((.0015,.018,.045),(.03,.30,.42))
def surface_env(): env((.42,.52,.60),(.42,.52,.60),.0035,.75,(.72,.62,.52),(.06,.20,.46)); sun(6.0,(58,0,48),(1,.80,.58))
def under_env(k=.045): env(*SEA,k,1.0); sun(3.2,(18,12,0),(.65,.92,1),.4)
# ---------- shots: each returns update(t) with t = global seconds ----------
def s_surface(T0,T1):
    surface_env(); S,M,pl,st,P=make_sub(); o,up=ocean(); look=camera(30); r=np.random.default_rng(1); foam=Pts(2500,(.010,.018),glow("foam",(.9,.96,1),.9)); B=r.random((5000,4))
    def u(t):
        f=(t-T0)/(T1-T0); up(t,.30); S.location=(0,0,-.32+.05*math.sin(t*1.3)); S.rotation_euler=(.02*math.sin(t),.012*math.sin(t*1.1),0)
        look(vm((13.0,-5.6,2.6),(9.9,-3.9,1.5),sm(0,1,f)),vm((1.6,0,.45),(2.2,0,.6),f))
        a=(B[:,3]+t*.7)%1; side=np.where(B[:,0]>.5,1,-1); x=6.3-a*7-B[:,1]*.4; y=side*(np.sqrt(np.clip(1-np.clip((x-3.8)/2.7,0,1)**2.3,0,1))*.95+a*.5+.12*B[:,2]); z=wave_h(x,y,t,.30)+.03+.18*np.maximum(0,.25-a)*B[:,1]*4
        q=np.stack([x,y,z],1); foam.set([q[::2],q[1::2]])
    return u
def s_dip(T0,T1):
    under_env(.04); S,M,pl,st,P=make_sub(); o,up=ocean(under=True); setv(M,"caustic",.5); R=rays(3,9,18,5,.4); look=camera(26); sn=snow((0,0,-5),(16,16,12)); bu=Pts(400,(.03,.06,.1),bubble_mat()); r=np.random.default_rng(2); B=r.random((3,400,4))
    def u(t):
        up(t,.3); setv(R,"t",t); setv(M,"t",t); d=sm(5.25,6.35,t)-.95*sm(6.55,7.7,t); S.location=(0,0,-.3-4.2*d); S.rotation_euler=(0,.16*math.sin(d*3)*(1 if t<6.4 else -1),.35); P.rotation_euler=(t*9,0,0)
        c=(10.2,-8.2,-7.2); look(c,(1,0,-2.2-.8*d)); sn(t,c)
        out=[]
        for i in range(3):
            a=(B[i,:,3]+t*.9)%1; x=(B[i,:,0]-.5)*9; out.append(np.stack([x+.35*0,(B[i,:,1]-.5)*1.3,-.3-4.2*d+.9+a*3.5],1)[:int(330*sm(5.3,5.8,t))]); q=out[-1]; q[q[:,2]>-.05]=-99
        bu.set(out)
    return u
def s_cutaway(T0,T1):
    under_env(.03); S,M,pl,st,P=make_sub(True); S.rotation_euler=(0,0,0)
    env((.0015,.02,.05),(.06,.33,.44),.022,1.0,(.0015,.02,.05),(.20,.42,.60)); area((3,-7,5),(0,0,0),500,4,(.9,.97,1)); area((-6,-6,-3),(0,0,0),160,4,(.3,.7,1))
    o,up=ocean(under=True); am=bpy.data.materials["air"]; look=camera(34)
    def u(t):
        up(t,.16,.55); setv(M,"t",t); setv(M,"caustic",.25); S.location=(0,0,.04*math.sin(t*1.4)); setv(M,"cut",3.0*sm(8.7,9.9,t))
        a=am.node_tree.nodes["alpha"]; pulse=sm(10.3,10.8,t); a.inputs[0].default_value=.10+.42*pulse*(1-.25*math.sin(t*5)*sm(11.2,12,t))
        f=(t-T0)/(T1-T0); a=mix(-1.2,-.62,f); d=mix(12.5,9.6,f); look((1+d*math.sin(-a),-d*math.cos(a),-1.0+.3*f),(mix(1.6,.6,f),0,-.05))
    return u
# --- section model: slice across the hull; plane y=0 faces the camera, outer radius 2 ---
RO,RI=2.0,1.38; HOLE=(math.radians(200),math.radians(216)); 
def arc(name,r0,r1,a0,a1,y0,y1,m,parent=None,k=None):
    k=k or max(3,int((a1-a0)*22)); th=np.linspace(a0,a1,k); g=[[(r*math.sin(t),y,r*math.cos(t)) for t in th] for r,y in((r0,y0),(r1,y0),(r1,y1),(r0,y1))]
    v=[p for q in g for p in q]; f=[]
    for a in range(4):
        b=(a+1)%4
        for j in range(k-1): f.append((a*k+j,a*k+j+1,b*k+j+1,b*k+j))
    f+=[(0,k,2*k,3*k),(k-1,4*k-1,3*k-1,2*k-1)]; return obj(name,v,f,m,False,parent)
# angles from top (0) clockwise; holes at 180±(12..30), vents at ±(10..20)
rad=math.radians
def section():
    hull=simple("shull",(.05,.06,.07),.35,.5); cutm=simple("cutface",(.62,.65,.68),.35,.6); ph=simple("ph",(.42,.45,.48),.35,.5); warm=simple("warm",(.72,.62,.48),.7); dark=simple("dk",(.10,.12,.14),.5); scr=glow("scr",(.2,1,.75),2.2); lamp=glow("lamp",(1,.82,.55),7); suit=simple("suit",(.05,.12,.30),.8); skin=simple("skin",(.75,.48,.33),.6); red=simple("vent",(.85,.16,.05),.35,.2,.25)
    for a0,a1 in ((rad(-10),rad(10)),(rad(20),rad(150)),(rad(168),rad(192)),(rad(210),rad(340))):
        arc("oh",RO-.09,RO,a0,a1,0,5,hull); arc("of",RO-.09,RO,a0,a1,-.012,0,cutm)
    arc("of2",RO-.09,RO,rad(150),rad(168),.8,5,hull); arc("of2",RO-.09,RO,rad(192),rad(210),.8,5,hull); arc("v2",RO-.09,RO,rad(10),rad(20),.8,5,hull); arc("v2",RO-.09,RO,rad(340),rad(350),.8,5,hull)
    arc("ph",RI-.10,RI,0,2*math.pi,0,5,ph,k=120); arc("pf",RI-.10,RI,0,2*math.pi,-.012,0,cutm,k=120)
    for a in (0,180): arc("web",RI,RO-.05,rad(a-1.5),rad(a+1.5),0,5,ph); arc("wf",RI,RO-.05,rad(a-1.5),rad(a+1.5),-.012,0,cutm)
    arc("tb",RI,RO-.05,0,2*math.pi,1.6,1.65,simple("tb",(.10,.13,.16),.5,.3),k=100)
    # crew spaces
    r=RI-.1; v=[(r*math.sin(t),1.5,r*math.cos(t)) for t in np.linspace(0,2*math.pi,80,False)]; obj("bw",v,[tuple(range(80))],warm,False)
    for z in (-.42,.38):
        w=math.sqrt(r*r-z*z)*.995; box("deck",(0,.75,z),(2*w,1.5,.05),ph); 
    for z in (.33,-.47): 
        for x in(-.55,.55): box("lamp",(x,.7,z-.02),(.35,.7,.02),lamp)
    box("lamp",(0,.7,1.12),(.4,.7,.02),lamp)
    for x,z,w,h in ((-.85,.0,.35,.65),(-.45,-.05,.35,.5),(.85,.0,.36,.65),(-.4,.7,.6,.55),(.55,.6,.4,.36),(-.45,-.78,.6,.55),(.35,-.85,.8,.4)): 
        box("con",(x,1.15,z-.03),(w,.5,h),dark); box("scr",(x,.89,z+h*.16),(w*.7,.02,h*.28),scr if abs(x)<.8 else lamp)
    for x,z in ((.25,-.39),(-.1,-.39),(.1,.41)):
        tube("leg",(x,.55,z),(x,.55,z+.24),.055,.07,suit); tube("bod",(x,.55,z+.22),(x,.55,z+.45),.075,.085,suit); ball("hd",(x,.55,z+.53),.062,skin)
        for s in(-1,1): tube("arm",(x+s*.09,.55,z+.42),(x+s*.12,.42,z+.27),.026,.022,suit)
    flaps=[]
    for s in(1,-1):
        e=empty("fl"); a=rad(20*s); e.location=((RO-.03)*math.sin(a),0,(RO-.03)*math.cos(a)); 
        q=[(RO*math.sin(rad(d*s)),RO*math.cos(rad(d*s))) for d in(9,20)]; L=math.dist(*q); o=box("flap",(-s*L/2,.4,.0),(L,.8,.07),red,e); e["s"]=s; e["b"]=rad(15*s); flaps.append(e)
    # water in the tank (front sheet) + sea outside
    def wm(inside):
        def b(n):
            sp=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeNewGeometry").outputs["Position"]); x,y,z=sp.outputs; lv=val(n,"level",-9); t=val(n,"t")
            wv=n.m("MULTIPLY",n.m("SINE",n.m("ADD",n.m("MULTIPLY",x,5.0 if inside else 1.6),n.m("MULTIPLY",t,4.0))),.022 if inside else .05)
            d=n.m("SUBTRACT",n.m("ADD",lv,wv),z); no=n("ShaderNodeTexNoise",Vector=n("ShaderNodeCombineXYZ",i0=x,i1=t,i2=z),Scale=1.8 if inside else .7,Detail=3.0).outputs[0]
            if inside: c=n.col(n.step(n.m("ADD",d,n.m("MULTIPLY",no,.8)),0,2.4),(.05,.62,.85,1),(.005,.16,.36,1))
            else: c=n.col(n.step(n.m("ADD",d,n.m("MULTIPLY",no,1.6)),0,6.5),(.02,.33,.47,1),(.001,.03,.09,1))
            c=n.col(n.m("LESS_THAN",d,.035),c,(.65,1,1,1)); a=n.m("MULTIPLY",n.m("GREATER_THAN",d,0),.80 if inside else .97)
            if not inside:
                rr=n.m("SQRT",n.m("ADD",n.m("MULTIPLY",x,x),n.m("MULTIPLY",z,z))); a=n.m("MULTIPLY",a,n.m("GREATER_THAN",rr,RO-.05))
            return n("ShaderNodeMixShader",i0=a,i1=n("ShaderNodeBsdfTransparent"),i2=n("ShaderNodeEmission",i0=c,i1=1.0))
        return mat("w",b,False)
    wi,wo=wm(True),wm(False); arc("wi",RI,RO-.04,0,2*math.pi,.02,.03,wi,k=140); obj("wo",[(-30,.05,-30),(30,.05,-30),(30,.05,30),(-30,.05,30)],[(0,1,2,3)],wo,False)
    env((.02,.10,.16),(.35,.55,.70),.0,.55); area((-3,-6,5),(0,0,0),420,3); area((5,-6,-2),(0,0,0),160,3,(.5,.8,1))
    bs=[]
    for z in (.3,-.5): 
        l=bpy.data.lights.new("p","POINT"); l.energy=14; l.color=(1,.8,.55); l.shadow_soft_size=.2; o=bpy.data.objects.new("p",l); o.location=(.0,.35,z); C.scene.collection.objects.link(o)
    def setw(level,sea,t,op):
        setv(wi,"level",level); setv(wi,"t",t); setv(wo,"level",sea); setv(wo,"t",t)
        for e in flaps: e.rotation_euler=(0,e["b"]+e["s"]*op*1.25,0)
    return setw
HP=[(1.95*math.sin(rad(159)),1.95*math.cos(rad(159))),(1.95*math.sin(rad(201)),1.95*math.cos(rad(201)))]; VP=[(1.98*math.sin(rad(15)),1.98*math.cos(rad(15))),(1.98*math.sin(rad(-15)),1.98*math.cos(rad(-15)))]
def s_holes(T0,T1):
    setw=section(); look=camera(40); am=glow("ar",(1,.42,.0),1.0); ars=[arrow("a",am,.75,.045) for _ in HP]; bl=Pts(60,(.025,.04),bubble_mat()); r=np.random.default_rng(4); B=r.random((2,60,3))
    cy=glow("cy",(.0,.8,1),1.0); aa=[arrow("d",cy,.5,.035) for _ in range(6)]
    def u(t):
        lv=-1.64+.03*math.sin(t*2.2); setw(lv,.75+.05*math.sin(t*1.2),t,0)
        a=sm(15.3,17.2,t); b=sm(19.0,19.8,t); p=vm((1.6,-13,1.2),(.9,-6.6,-1.5),a); p=vm(p,(1.4,-9.6,-.5),b); tg=vm((0,0,0),(.0,0,-1.62),a); tg=vm(tg,(0,0,-.55),b); look(p,tg)
        for i,e in enumerate(ars):
            s=sm(17.1,17.5,t)*(1-.0*b); e.scale=(s or .001,)*3; e.location=(HP[i][0]*1.0,-.12,HP[i][1]-.95+.08*math.sin(t*6))
        for i,e in enumerate(aa):  # trapped air pressing down on the water
            sd=1 if i<3 else -1; ang=rad((108,124,139)[i%3]); q=1.66; s=sm(19.3+.1*(i%3),19.7+.1*(i%3),t); e.scale=(s or .001,)*3; e.location=(sd*q*math.sin(ang),-.12,q*math.cos(ang)+.06*math.sin(t*6)); e.rotation_euler=(0,math.pi-sd*(ang-math.pi)*-0.0+sd*rad((14,34,50)[i%3]),0)
    return u
def s_flood(T0,T1):
    setw=section(); look=camera(40); bu=Pts(500,(.03,.055,.09),bubble_mat()); r=np.random.default_rng(5); B=r.random((3,500,4)); jm=glow("jet",(1,.42,.0),1.0); ars=[arrow("a",jm,.8,.06) for _ in HP]
    def u(t):
        op=sm(22.5,22.9,t); f=sm(23.3,27.2,t); lv=mix(-1.64,1.9,f); sea=.75+3.2*sm(23.6,26.8,t)+6*sm(26.4,27.5,t); setw(lv,sea,t,op)
        a=sm(21.7,22.6,t); b=sm(23.9,25.2,t); p=vm((1.4,-9.6,-.5),(1.0,-6.5,2.6),a); p=vm(p,(1.2,-12.5,.6),b); tg=vm((0,0,-.55),(0,0,1.75),a); tg=vm(tg,(0,0,0),b); look(p,tg)
        out=[]
        for i in range(3):
            n=int(500*(sm(22.6,23.1,t)*(1-.9*sm(26.9,27.5,t)))); a_=(B[i,:,3]+t*1.1)%1; w=np.where(B[i,:,0]>.5,1,-1); x=w*(VP[0][0]+(B[i,:,1]-.5)*(.25+a_*1.1)); z=VP[0][1]+.05+a_*2.6+.0*a_; q=np.stack([x+.06*np.sin(a_*14+B[i,:,2]*6),-.1+.7*B[i,:,2],z],1)
            q=q[:n//2]
            # bubbles rising inside the tank too
            m=n//4; aa=B[i,-250:,3]; ang=(aa*0+1)*np.pi*(1-((B[i,-250:,0]+t*.35)%1)*.9); rr=RI+.12+.38*B[i,-250:,1]; w2=np.where(B[i,-250:,2]>.5,1,-1); g=np.stack([w2*rr*np.sin(ang),0*rr-.02,rr*np.cos(ang)],1); g=g[g[:,2]<lv-.05][:m//2]
            out.append(np.concatenate([q,g]))
        bu.set(out)
        for i,e in enumerate(ars): s=sm(24.6,25.0,t)*(1-sm(26.8,27.2,t)); e.scale=(s or .001,)*3; e.location=(HP[i][0],-.12,HP[i][1]-.75+.12*math.sin(t*7))
    return u
def s_hover(T0,T1):
    under_env(.038); area((6,-8,5),(0,0,0),350,4,(.8,.95,1)); S,M,pl,st,P=make_sub(); setv(M,"caustic",.9); R=rays(7,10,20,6,.45); look=camera(33); sn=snow((0,0,0),(18,18,16),320)
    A=arrow("up",glow("u",(.0,.75,1),1.0),2.3,.17); B=arrow("dn",glow("d",(1,.20,.0),1.0),2.3,.17); B.rotation_euler=(math.pi,0,0)
    def u(t):
        setv(M,"t",t); setv(R,"t",t); w=math.exp(-(t-T0)*.5); S.location=(0,0,.5*w*math.cos((t-T0)*2.4)+.04*math.sin(t)); S.rotation_euler=(0,.05*w*math.sin(t*2),0); f=(t-T0)/(T1-T0)
        a=mix(.75,1.12,sm(0,1,f)); d=mix(14.5,12.8,f); c=(d*math.sin(a),-d*math.cos(a),mix(2.8,-.4,f)); look(c,(.4,0,.1)); sn(t,c)
        z=S.location.z; s1=sm(30.0,30.5,t); s2=sm(28.4,28.9,t); k=1+.06*math.sin(t*4); gu=1+.25*sm(31.6,31.9,t)*(1-sm(32.4,32.7,t)); gd=1+.25*sm(33.0,33.3,t)*(1-sm(33.8,34.1,t))
        A.location=(-.6,-.0,z+1.12); A.scale=(s1*k*gu or .001,)*3; B.location=(-.6,0,z-1.12); B.scale=(s2*k*gd or .001,)*3
    return u
def s_prop(T0,T1):
    under_env(.035); area((-9,-5,3),(-6,0,0),300,2,(1,.93,.8)); area((-10,4,-2),(-6,0,0),140,2,(.3,.7,1)); S,M,pl,st,P=make_sub(); setv(M,"caustic",.7); R=rays(6,9,20,8,.4); look=camera(35); sn=snow((0,0,0),(12,12,12)); bu=Pts(300,(.015,.03),bubble_mat()); r=np.random.default_rng(6); B=r.random((2,300,4))
    def u(t):
        f=(t-T0)/(T1-T0); setv(M,"t",t); setv(R,"t",t); P.rotation_euler=(3.2*(t-T0)+2.2*(t-T0)**2,0,0); S.location=(.9*f*f,0,0); c=vm((-10.6,-3.4,.9),(-10.2,-2.4,.5),f); look(c,(-6.1+.6*f,0,.05)); sn(t,c,(-1.2,0,0))
        o=[]
        for i in range(2):
            a=(B[i,:,3]+t*1.3)%1; b=np.floor(B[i,:,0]*7)*2*math.pi/7+P.rotation_euler[0]-a*5+.75; o.append(np.stack([S.location.x-6.65-a*2.6,.92*np.cos(b)*(1-.15*a),.92*np.sin(b)*(1-.15*a)],1)[:int(300*sm(0,.5,f))])
        bu.set(o)
    return u
def s_planes(T0,T1):
    under_env(.035); area((8,-7,5),(2,0,0),350,3,(.85,.96,1)); S,M,pl,st,P=make_sub(); setv(M,"caustic",.9); R=rays(8,10,24,7,.45); look=camera(30); sn=snow((0,0,0),(16,16,16),350)
    def u(t):
        f=(t-T0)/(T1-T0); setv(M,"t",t); setv(R,"t",t); P.rotation_euler=(t*14,0,0); q=sm(37.7,38.4,t); pt=.42*sm(38.2,39.9,t); 
        for o in pl: o.rotation_euler=(0,.5*q,0)
        for o in st: o.rotation_euler=(0,-.4*q,0)
        S.rotation_euler=(.10*math.sin(t*1.3)*pt*2,pt,0); g=max(0,t-38.4); S.location=(1.1*g*g*.55+.3*f,0,-.55*g*g*.55)
        w=S.matrix_basis; C.view_layer.update(); fo=S.matrix_world@Vector((2.2,0,.9)); b=sm(38.9,40.6,t); c=vm((6.6,-4.6,2.7),(12.2,-6.5,-1.0),b); look(c,vm(tuple(fo),tuple(S.location+Vector((1.0,0,0))),b)); sn(t,c,(-.9,0,.2))
    return u
def s_deep(T0,T1):
    env((.0008,.006,.018),(.004,.04,.08),.03,1.6); S,M,pl,st,P=make_sub(); setv(M,"caustic",0); area((3,-6,7),(1,0,0),1500,3,(.45,.78,1)); area((-8,5,2),(0,0,0),900,3,(.25,.6,1)); area((9,-5,-4),(3,0,0),260,2,(1,.35,.15)); look=camera(33); sn=snow((0,0,0),(18,18,16),420)
    m=glow("pr",(1,.07,.0),1.1); A=[]
    for x in(-2.6,-.7,1.0,2.7,4.4):
        for k in range(8):
            a=k*math.pi/4+.39; e=arrow("p",m,1.0,.055,S); d=Vector((0,-math.cos(a),-math.sin(a))); e.rotation_euler=d.to_track_quat("Z","Y").to_euler(); e["x"]=x; e["a"]=a; A.append(e)
    def u(t):
        f=(t-T0)/(T1-T0); P.rotation_euler=(t*7,0,0); S.location=(0,0,0); S.rotation_euler=(.004*math.sin(t*40)*sm(43.4,44,t),.0,0)
        for i,e in enumerate(A):
            s=sm(42.7+.12*(e["x"]+2.6)/1.8,43.1+.12*(e["x"]+2.6)/1.8,t); r=prof(e["x"])+1.12+.16*math.sin(t*7+e["x"])+1.2*(1-s); e.scale=(s or .001,)*3; e.location=(e["x"],r*math.cos(e["a"]),r*math.sin(e["a"]))
        a=mix(1.12,.9,sm(0,1,f)); d=mix(14.5,12,f); c=(d*math.sin(a)+1,-d*math.cos(a),mix(1.2,2.0,f)); look(c,(.8,0,.1),0,.012*sm(43.4,44,t),t); sn(t,c)
    return u
def s_blow(T0,T1):
    setw=section(); look=camera(40); bu=Pts(520,(.03,.05,.08),bubble_mat()); r=np.random.default_rng(7); B=r.random((3,520,4)); wat=Pts(420,(.03,.05),glow("wt",(.15,.7,1),1.5)); W=r.random((2,420,4))
    pip=simple("pipe",(.95,.75,.12),.3,.5,.15); noz=[]
    for s in(1,-1):
        ps=[(s*.42,-.05,.95),(s*.62,-.05,1.12),(s*.72,-.05,1.36),(s*.80,-.05,1.55)]
        for a,b in zip(ps,ps[1:]): tube("pi",a,b,.05,.05,pip); ball("j",b,.055,pip)
        tube("bt",(s*.36,-.05,.55),(s*.36,-.05,.95),.12,.12,pip); ball("bt",(s*.36,-.05,.95),.12,pip); ball("bt",(s*.36,-.05,.55),.12,pip)
    ars=[arrow("a",glow("jet",(1,.42,.0),1.0),.95,.07) for _ in HP]
    for e in ars: e.rotation_euler=(math.pi,0,0)
    def u(t):
        op=1-sm(47.7,48.3,t); f=sm(49.4,54.2,t); lv=mix(1.9,-1.66,f); setw(lv,14,t,op)
        a=sm(46.8,47.7,t); b=sm(49.0,50.6,t); c_=sm(51.6,52.6,t); p=vm((1.2,-11.5,.6),(1.0,-6.6,2.4),a); p=vm(p,(1.2,-9.6,.4),b); p=vm(p,(1.1,-9.6,-1.8),c_); tg=vm((0,0,0),(0,0,1.45),a); tg=vm(tg,(0,0,-.1),b); tg=vm(tg,(0,0,-.75),c_); look(p,tg,0,.02*sm(49.1,49.4,t)*(1-sm(50.5,51.5,t)),t)
        out=[]; on=sm(49.1,49.5,t)*(1-sm(54.2,54.9,t))
        for i in range(3):  # air jets fan out from the nozzles through the tank
            a_=(B[i,:,3]+t*1.6)%1; w=np.where(B[i,:,0]>.5,1,-1); ang=rad(27)+a_**.8*rad(70)*(.25+.75*B[i,:,1]); rr=RI+.17+.3*np.clip(a_*2,0,1)*B[i,:,2]; q=np.stack([w*rr*np.sin(ang),0*rr-.08,rr*np.cos(ang)],1); out.append(q[:int(260*on)])
        bu.set(out); o2=[]; n=int(420*sm(49.9,50.4,t)*(1-sm(54.2,54.7,t)))
        for i in range(2):
            a_=(W[i,:,3]+t*1.5)%1; w=np.where(W[i,:,0]>.5,1,-1); o2.append(np.stack([w*(HP[0][0]+a_*.45+(W[i,:,1]-.5)*(.45+a_*1.0)),-.05+.5*W[i,:,2],HP[0][1]+.1-a_*2.6],1)[:n])
        wat.set(o2)
        for i,e in enumerate(ars): s=sm(51.8,52.2,t)*(1-sm(54.3,54.7,t)); e.scale=(s or .001,)*3; e.location=(HP[i][0],-.2,HP[i][1]-.15-.12*math.sin(t*7))
    return u
def s_rise(T0,T1):
    under_env(.034); S,M,pl,st,P=make_sub(); setv(M,"caustic",1.0); o,up=ocean(under=True); R=rays(9,10,24,6,.55); look=camera(24); sn=snow((0,0,0),(18,18,18),300); bu=Pts(500,(.04,.07,.12),bubble_mat()); r=np.random.default_rng(8); B=r.random((3,500,4))
    def u(t):
        f=(t-T0)/(T1-T0); up(t,.4,9.0); setv(M,"t",t); setv(R,"t",t); P.rotation_euler=(t*16,0,0); q=f**1.7; pt=-mix(.12,.6,sm(0,.8,f)); S.rotation_euler=(0,pt,0); S.location=(-3+4.2*q,0,-3.2+10.0*q)
        c=(9.0,-6.5,-1.8+2.8*f); look(c,(S.location.x+1.2,0,S.location.z*.9+.3)); sn(t,c,(0,0,-1)); C.view_layer.update(); out=[]
        for i in range(3):
            a=(B[i,:,3]+t*.8)%1; x=(B[i,:,0]-.55)*8; an=B[i,:,1]*2*math.pi; loc=np.stack([x-a*2.0,(1.0+.5*a*B[i,:,2])*np.cos(an),(1.0+.5*a*B[i,:,2])*np.sin(an)],1); mw=np.array(S.matrix_world); w=loc@mw[:3,:3].T+mw[:3,3]; w[:,2]-=a*2.2*f; out.append(w[:330])
        bu.set(out)
    return u
def s_breach(T0,T1):
    surface_env(); S,M,pl,st,P=make_sub(); o,up=ocean(); look=camera(30); foam=Pts(9000,(.010,.018,.034),glow("foam",(.88,.95,1),1.0)); r=np.random.default_rng(9); B=r.random((3,9000,6))
    def u(t):
        up(t,.34); f=t-T0; z=-7.0+8.3*math.sin(min(1,f/1.65)*math.pi/2) if f<1.65 else 1.3-1.6*min(1,(f-1.65)/1.05)**2; 
        if f>2.7: z=-.30+.35*math.exp(-(f-2.7)*1.5)*-math.sin((f-2.7)*4)+.2*sm(2.7,3.6,f)
        pt=-.66+.08*f if f<1.65 else mix(-.53,0,min(1,(f-1.65)/1.05)**1.6); x=-4.2+2.0*f; S.location=(x,0,z); S.rotation_euler=(.06*f,pt,0); P.rotation_euler=(t*12,0,0)
        c=vm((11.5,-9.0,1.5),(11.2,-9.2,2.6),sm(1.2,3.4,f)); look(c,(mix(1.4,x+2.7,sm(1.2,2.4,f)),0,mix(.8,2.7,sm(.1,1.3,f))-1.6*sm(1.8,2.9,f)),0,.035*sm(2.6,2.75,f)*(1-sm(3.0,3.7,f)),t)
        out=[]; g=6.0
        for i in range(3):
            b=B[i]; slam=b[:,5]>.74; t0=np.where(slam,2.35+.45*b[:,0],.42+1.5*b[:,0]); a=f-t0; an=b[:,1]*2*math.pi; sp=np.where(slam,1.0+3.2*b[:,2],.8+2.4*b[:,2]); vz=np.where(slam,1.0+2.9*b[:,3],1.8+4.8*b[:,3])
            xh=-4.2+2.0*t0+np.where(slam,(b[:,4]-.35)*9.5,1.4+1.2*b[:,4]*0); sy=np.where(np.sin(an)>0,1,-1); y0=np.where(slam,sy*.95,np.sin(an)*1.0); x0=np.where(slam,xh,xh+np.cos(an)*1.3)
            vx=np.where(slam,.5*np.cos(an),np.cos(an)*sp*.6); vy=np.where(slam,sy*sp,np.sin(an)*sp); q=np.stack([x0+vx*a,y0+vy*a,vz*a-.5*g*a*a],1); q[(a<0)]=-99; h=wave_h(q[:,0],q[:,1],t,.34); la=(q[:,2]<h)&(a>0); q[la,2]=h[la]+.02; q[(a>2.6)]=-99; tl=2*vz/g; ex=np.where(la,(a-tl)*.75,0); q[la,0]-=vx[la]*ex[la]; q[la,1]-=vy[la]*ex[la]; out.append(q)
        foam.set(out)
    return u
if __name__=="__main__":
    out,WIDTH,SAMPLES,a,b=sys.argv[1],*map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1; off=int(sys.argv[7]) if len(sys.argv)>7 else 0; THREADS=int(os.environ.get("THREADS","4")); os.makedirs(out,exist_ok=True); cur=None
    for fr in range(a+off,b,step):
        p=os.path.abspath(f"{out}/{fr:05d}.jpg")
        if os.path.exists(p): continue
        t=fr/FPS; name,t0,t1=next((s for s in SHOTS if s[1]<=t+1e-6<s[2]),SHOTS[-1])
        if name!=cur: new_scene(); upd=globals()["s_"+name](t0,t1); cur=name
        upd(t); C.scene.render.filepath=p[:-4]+".part.jpg"; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+".part.jpg",p)
