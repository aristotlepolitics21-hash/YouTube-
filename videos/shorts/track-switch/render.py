"""Path-traced rebuild of the "how a train changes track" reel. Units: metres, rail top z=0, train runs toward +x, turnout toe at x=0, branch goes left (+y).
Look: procedural PBR textures + normal maps, golden-hour sun with a soft disc, path-traced AO/soft shadows/reflections, subsurface and translucent foliage,
real volume-scatter fog, bloom (compositor glare), shutter motion blur, ACES 1.3 output.
usage: render.py OUT WIDTH SAMPLES START END [STEP OFFSET]    ("labels" as OUT writes labels.json only)"""
import sys,os,math,random,json,importlib.util
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location("pc",HERE+"/../pressure-cooker/render.py"); PC=importlib.util.module_from_spec(sp); sp.loader.exec_module(PC)
K=PC.K; Vector=PC.Vector; bpy,C,N=K.bpy,K.bpy.context,K.N; from mathutils import Matrix
from bpy_extras.object_utils import world_to_camera_view
sm,mix,vm,obj,empty,loft,box,tube,ball,mat,val,setv,c4=(getattr(K,k) for k in "sm mix vm obj empty loft box tube ball mat val setv c4".split()); rev=PC.rev
FPS=24; END=38.0; PI=math.pi; rad=math.radians
SHOTS=[("hook",0,4.0),("wheel",4.0,11.0417),("turnout",11.0417,18.0),("motor",18.0,25.0),("flange",25.0,31.0),("end",31.0,END)]
G=1.676; RAD=190.; XE=46.   # gauge, branch radius, end of curve
SUN=Vector((.62,-.74,.27)).normalized()
# ---------- route ----------
def dv(x):
    x=np.asarray(x,float); return np.where(x<0,0,np.where(x<XE,x*x/(2*RAD),XE*XE/(2*RAD)+(x-XE)*XE/RAD))
def hd(x): x=np.asarray(x,float); return np.arctan(np.clip(x,0,XE)/RAD)
def route(s,div):
    """position on the centre line for a distance s from the toe"""
    if not div or s<=0: return Vector((s,0,0)),0.
    th=min(s/RAD,XE/RAD); x=s if s<XE else XE+(s-XE)*math.cos(math.atan(XE/RAD)); return Vector((x,float(dv(x)),0)),float(hd(x))
# ---------- texture maps (tileable, generated) ----------
IM={}
def field(n,beta,ax=1.,ay=1.,seed=0):
    r=np.random.default_rng(seed); fx=np.fft.fftfreq(n)*n*ax; fy=np.fft.fftfreq(n)*n*ay; f=np.sqrt(fx[:,None]**2+fy[None]**2); f[0,0]=1; a=np.fft.fft2(r.standard_normal((n,n)))*f**(-beta); a[0,0]=0; h=np.real(np.fft.ifft2(a)); return (h-h.mean())/h.std()
def image(name,px):
    n=px.shape[0]; im=bpy.data.images.new(name,n,n,alpha=False,float_buffer=False); im.colorspace_settings.name="Non-Color"; im.pixels.foreach_set(np.concatenate([px,np.ones((n,n,1))],2).astype(np.float32).transpose(1,0,2).ravel()); im.pack(); return im
def maps(name,h,amp):
    """height field -> tangent-space normal map + height/roughness map"""
    gx=(np.roll(h,-1,0)-np.roll(h,1,0))*amp; gy=(np.roll(h,-1,1)-np.roll(h,1,1))*amp; l=np.sqrt(gx*gx+gy*gy+1); IM[name]=(image(name+"_n",np.stack([-gx/l*.5+.5,-gy/l*.5+.5,1/l*.5+.5],2)),image(name+"_h",np.repeat(np.clip(h*.18+.5,0,1)[...,None],3,2)))
def make_maps():
    IM.clear(); n=512; g=field(n,1.5,1,14,1)+.5*field(n,1.2,1,40,2); maps("wood",g/g.std(),.55); maps("soil",field(n,1.25,seed=3),.55); maps("metal",field(n,.75,1,60,4)*.7+field(n,1.7,seed=5)*.6,.16); maps("cast",field(n,1.05,seed=6),.22); maps("paint",field(n,2.1,seed=7),.35)
def boxuv(o):
    me=o.data
    if me.uv_layers or not len(me.polygons): return o
    n=len(me.loops); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); vi=np.empty(n,np.int32); me.loops.foreach_get("vertex_index",vi); no=np.empty(len(me.polygons)*3,np.float32); me.polygons.foreach_get("normal",no); lt=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get("loop_total",lt); ax=np.repeat(np.abs(no.reshape(-1,3)).argmax(1),lt); p=co[vi]
    uv=np.where(ax[:,None]==0,p[:,[1,2]],np.where(ax[:,None]==1,p[:,[0,2]],p[:,[0,1]])); me.uv_layers.new(name="uv").data.foreach_set("uv",uv.astype(np.float32).ravel()); return o
def pbr(name,a,b,mp,scale,ro=(.3,.6),metal=0.,ns=1.,ao=.0,build=None,**kw):
    """image-mapped PBR: height drives colour + roughness, normal map drives relief, AO node darkens creases"""
    def f(n):
        uv=n("ShaderNodeTexCoord").outputs["UV"]; mpn=n("ShaderNodeMapping",Vector=uv); mpn.inputs["Scale"].default_value=(scale,)*3 if np.isscalar(scale) else (*scale,1)
        def tex(i): q=n("ShaderNodeTexImage",Vector=mpn); q.image=IM[mp][i]; return q.outputs[0]
        h=tex(1); nm=n("ShaderNodeNormalMap",Strength=ns,Color=tex(0)); nm.space="TANGENT"; hh=n.step(h,.25,.75); c=n.col(hh,c4(a),c4(b)); r=n.m("ADD",ro[0],n.m("MULTIPLY",hh,ro[1]-ro[0])); p=n("ShaderNodeBsdfPrincipled",Metallic=metal,Normal=nm)
        if build: c,r=build(n,c,r,p,hh)
        if ao:
            q=n("ShaderNodeAmbientOcclusion",Distance=ao); q.samples=1; c=n("ShaderNodeMixRGB","MULTIPLY",i0=.75,i1=c,i2=n.col(n.step(q.outputs["AO"],.15,.95),(.10,.085,.07,1),(1,1,1,1)))
        n.set(p.inputs["Base Color"],c); n.set(p.inputs["Roughness"],r)
        for k,v in kw.items(): n.set(p.inputs[k.replace("_"," ")],v)
        return p
    return mat(name,f,False)
def emit(name,col,s):
    return mat(name,lambda n:n("ShaderNodeEmission",i0=c4(col),i1=s),False)
def link(o,loc,rot=(0,0,0),sc=(1,1,1),parent=None):
    q=bpy.data.objects.new(o.name,o.data); C.scene.collection.objects.link(q); q.location=loc; q.rotation_euler=rot; q.scale=sc; q.parent=parent; return q
# ---------- scene ----------
def scene(fog=.0042,az=-50,el=15):
    global SUN
    SUN=Vector((math.cos(rad(az))*math.cos(rad(el)),math.sin(rad(az))*math.cos(rad(el)),math.sin(rad(el))))
    bpy.ops.wm.read_factory_settings(use_empty=True); s=C.scene; s.render.engine="CYCLES"; c=s.cycles; c.samples=SAMPLES; c.use_denoising=True; c.denoising_quality="HIGH"; c.denoising_prefilter="ACCURATE"; c.use_adaptive_sampling=False
    c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=3; c.transparent_max_bounces=12; c.volume_bounces=0; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=12; c.use_light_tree=False; c.light_sampling_threshold=.02
    r=s.render; r.threads_mode="FIXED"; r.threads=THREADS; r.use_persistent_data=True; r.resolution_x=WIDTH; r.resolution_y=WIDTH*16//9; r.fps=FPS; r.image_settings.file_format="JPEG"; r.image_settings.quality=96; r.use_motion_blur=True; r.motion_blur_shutter=.36
    s.view_settings.view_transform="ACES 1.3"; s.view_settings.exposure=.55
    g=bpy.data.node_groups.new("Comp","CompositorNodeTree"); s.compositing_node_group=g; g.interface.new_socket("Image",in_out="OUTPUT",socket_type="NodeSocketColor"); rl=g.nodes.new("CompositorNodeRLayers"); gl=g.nodes.new("CompositorNodeGlare"); out=g.nodes.new("NodeGroupOutput")
    for k,v in(("Type","Bloom"),("Quality","High"),("Threshold",1.1),("Smoothness",.5),("Maximum",8.),("Strength",.35),("Size",.55)): gl.inputs[k].default_value=v
    g.links.new(rl.outputs["Image"],gl.inputs["Image"]); g.links.new(gl.outputs["Image"],out.inputs[0]); r.use_compositing=True
    w=bpy.data.worlds.new("W"); s.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); n=N(w.node_tree); d=n("ShaderNodeTexCoord").outputs["Generated"]; x,y,z=n("ShaderNodeSeparateXYZ",i0=d).outputs
    dt=n("ShaderNodeVectorMath","DOT_PRODUCT",i0=d,i1=tuple(SUN)).outputs["Value"]; up=n.m("MAXIMUM",z,0.)
    c0=n.col(n.m("POWER",up,.55),(1.15,.68,.34,1),(.075,.30,.80,1)); glowf=n.m("POWER",n.m("MAXIMUM",dt,0.),7.); c0=n.col(n.m("MULTIPLY",glowf,.75),c0,(1.5,.78,.28,1))
    disc=n.m("MULTIPLY",n.step(dt,.99935,.9997),40.); halo=n.m("MULTIPLY",n.m("POWER",n.m("MAXIMUM",dt,0.),160.),2.2)
    pr=n("ShaderNodeCombineXYZ",i0=n.m("DIVIDE",x,n.m("ADD",up,.12)),i1=n.m("DIVIDE",y,n.m("ADD",up,.12))); mp=n("ShaderNodeMapping",Vector=pr); mp.inputs["Scale"].default_value=(.35,.9,1); no=n("ShaderNodeTexNoise",Vector=mp,Scale=1.1,Detail=7.0,Roughness=.58).outputs[0]
    cl=n.m("MULTIPLY",n.step(no,.50,.72),n.step(z,.02,.22)); c0=n.col(n.m("MULTIPLY",cl,.8),c0,n.col(n.step(dt,-.6,.8),(.95,.70,.50,1),(1.6,1.0,.62,1))); c0=n.col(n.m("LESS_THAN",z,-.01),c0,(.16,.13,.07,1)); c0=n("ShaderNodeMixRGB","ADD",i0=1.,i1=c0,i2=n.col(n.m("MULTIPLY",n.m("ADD",disc,halo),.02),(0,0,0,1),(50,31,12,1))); b=n("ShaderNodeBackground",i0=c0,i1=.72); n.l.new(b.outputs[0],n("ShaderNodeOutputWorld").inputs[0])
    l=bpy.data.lights.new("sun","SUN"); l.energy=15.; l.color=(1,.60,.29); l.angle=rad(1.6); o=bpy.data.objects.new("sun",l); o.rotation_euler=SUN.to_track_quat("Z","Y").to_euler(); C.scene.collection.objects.link(o)
    make_maps()
    if fog:
        fm=bpy.data.materials.new("fog"); fm.use_nodes=True; fm.node_tree.nodes.clear(); n=N(fm.node_tree); v=n("ShaderNodeVolumeScatter",Color=(1,.88,.72,1),Density=fog,Anisotropy=.45); n.l.new(v.outputs[0],n("ShaderNodeOutputMaterial").inputs["Volume"]); fo=box("fog",(20,0,9),(330,230,20.6),fm); fo.visible_shadow=True
    MOV.clear()
MOV=[]
def cam(lens):
    c=bpy.data.cameras.new("c"); c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.clip_end=900; c.clip_start=.02; o=bpy.data.objects.new("c",c); C.scene.collection.objects.link(o); C.scene.camera=o; MOV.append(o); st={}
    def look(p,t,roll=0,fd=None,fs=4.):
        p=Vector(p); o.location=p; q=((Vector(t)-p).to_track_quat("-Z","Y").to_matrix()@Matrix.Rotation(roll,3,"Z")).to_quaternion(); o.rotation_mode="QUATERNION"
        if "q" in st and q.dot(st["q"])<0: q.negate()
        st["q"]=q.copy(); o.rotation_quaternion=q; c.dof.use_dof=fd is not None; c.dof.focus_distance=fd or 1; c.dof.aperture_fstop=fs
    return look
# ---------- track ----------
RP=[(-.0745,-.172),(.0745,-.172),(.0745,-.160),(.022,-.146),(.009,-.128),(.009,-.052),(.022,-.040),(.036,-.032),(.036,-.010),(.028,-.002),(.012,0),(-.012,0),(-.028,-.002),(-.036,-.010),(-.036,-.032),(-.022,-.040),(-.009,-.052),(-.009,-.128),(-.022,-.146),(-.0745,-.160)]
def rail(name,xs,yf,m,parent=None,taper=None):
    rs=[]
    for x in xs:
        y=float(yf(x)); a=float(np.arctan((yf(x+.01)-yf(x-.01))/.02)); w,dz,side=taper(x) if taper else (1,0,0); rs.append([(x-math.sin(a)*(q*w+side),y+math.cos(a)*(q*w+side),z+(dz if z>-.1 else 0)) for q,z in RP])
    o=obj(name,*loft(rs),m,True,parent); o.data.set_sharp_from_angle(angle=.5); return boxuv(o)
def rail_mat():
    def b(n,c,r,p,h):
        g=n("ShaderNodeNewGeometry"); z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeTexCoord").outputs["Object"]).outputs[2]; nz=n("ShaderNodeSeparateXYZ",i0=g.outputs["Normal"]).outputs[2]; top=n.m("MULTIPLY",n.m("GREATER_THAN",z,-.0125),n.step(nz,.05,.35)); n.set(p.inputs["Metallic"],n.m("ADD",.25,n.m("MULTIPLY",top,.75)))
        return n.col(top,c,(.72,.70,.68,1)),n.m("ADD",n.m("MULTIPLY",r,n.m("SUBTRACT",1.0,top)),n.m("MULTIPLY",top,n.m("ADD",.10,n.m("MULTIPLY",h,.14))))
    return pbr("rail",(.075,.030,.014),(.21,.085,.035),"cast",2.2,(.55,.85),.25,.8,.10,b)
XF=math.sqrt(2*RAD*G)  # frog position
BL=8.5; THR=.125
def stones(seed,L=3.0,W=5.2,n=2900,r0=(.022,.052),zf=lambda x,y:-.235):
    r=np.random.default_rng(seed); import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); v0=np.array([q.co[:] for q in bm.verts]); f0=np.array([[q.index for q in f.verts] for f in bm.faces]); bm.free(); sh=[]
    for k in range(14):
        d=v0.copy()
        for _ in range(13): u=r.standard_normal(3); u/=np.linalg.norm(u); h=r.uniform(.38,.72); ex=np.maximum(0,d@u-h); d-=ex[:,None]*u   # planar chips -> angular ballast
        sh.append(d*r.uniform(.75,1.2,3))
    P=np.empty((n,len(v0),3)); 
    for i in range(n):
        q=r.standard_normal(4); q/=np.linalg.norm(q); a,b,c,d=q; M=np.array([[1-2*(c*c+d*d),2*(b*c-a*d),2*(b*d+a*c)],[2*(b*c+a*d),1-2*(b*b+d*d),2*(c*d-a*b)],[2*(b*d-a*c),2*(c*d+a*b),1-2*(b*b+c*c)]]); x,y=r.uniform(-L/2,L/2),r.uniform(-W/2,W/2); s=r.uniform(*r0); P[i]=sh[i%14]@M*s+(x,y,zf(x,y)+r.uniform(-.018,.012))
    F=(f0[None]+np.arange(n)[:,None,None]*len(v0)).reshape(-1,3); me=bpy.data.meshes.new("st"); me.vertices.add(n*len(v0)); me.vertices.foreach_set("co",P.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,3,dtype=np.int32)); me.update(); return me
def shoulder(x,y): return -.225 if abs(y)<1.95 else -.225-(abs(y)-1.95)*.468
def track(x0,x1,near=(-999,999),detail=True):
    """whole turnout; ballast stones are real geometry between near[0] and near[1]"""
    rm=rail_mat(); xs=lambda a,b,st=.5:np.arange(a,b+st*.5,st); g=G/2; T={}
    rail("stockR",[x0,x1],lambda x:0*x-g-.036,rm); rail("stockL",np.concatenate([[x0],xs(0,XE,1.),[x1]]),lambda x:dv(x)+g+.036,rm)
    fl=.36; 
    def blade(name,f,side):
        tp=lambda x:(.16+.84*sm(0,5.2,x),-.022*(1-sm(0,2.6,x)),side*(.030*(1-sm(0,5.2,x)))); E=empty(name); E.location=(BL,float(f(BL)),0); o=rail(name,np.concatenate([xs(0,BL,.25)]),f,rm,None,tp); o.parent=E; o.location=(-BL,-float(f(BL)),0); MOV.append(E); return E
    T["L"]=blade("bladeL",lambda x:0*x+g+.036,-1); T["R"]=blade("bladeR",lambda x:dv(x)-g-.036,1)
    rail("closeL",[BL,XF-fl],lambda x:0*x+g+.036,rm); rail("closeL2",[XF+fl,x1],lambda x:0*x+g+.036,rm); rail("closeR",xs(BL,XF-fl,1.),lambda x:dv(x)-g-.036,rm); rail("closeR2",np.concatenate([xs(XF+fl,XE,1.),[x1]]),lambda x:dv(x)-g-.036,rm)
    nose=obj("nose",*loft([[(XF+.10,g+.03,z) for z in(-.17,-.17,0,0)]]+[[(x,g+.0,-.17),(x,float(dv(x))-g-.0,-.17),(x,float(dv(x))-g-.0,-.001),(x,g+.0,-.001)] for x in(XF+.6,XF+1.8,XF+3.0)]),rm); boxuv(nose)
    rail("wing1",xs(XF-1.7,XF+1.5,.4),lambda x:np.where(np.asarray(x)<XF-.2,0*np.asarray(x)+g+.036,g+.036-(np.asarray(x)-XF+.2)*.11)-.0,rm); rail("wing2",xs(XF-1.7,XF+1.5,.4),lambda x:np.where(np.asarray(x)<XF-.2,dv(x)-g-.036,dv(XF-.2)-g-.036+(np.asarray(x)-XF+.2)*.22),rm)
    rail("check1",xs(XF-2,XF+2,.5),lambda x:0*x-g+.080,rm); rail("check2",xs(XF-2,XF+2,.5),lambda x:dv(x)+g-.080,rm)
    # sleepers
    wd=pbr("sleeper",(.075,.036,.017),(.30,.165,.085),"wood",(1.9,.55),(.60,.92),0,1.3,.12,Subsurface_Weight=.05); proto=boxuv(box("slp",(0,0,-.27),(.25,2.0,.17),wd)); pl=pbr("plate",(.05,.035,.028),(.19,.14,.11),"cast",3.,(.45,.75),.5,1.,.05); pp=boxuv(box("pl",(0,0,-.178),(.17,.36,.022),pl)); cp=boxuv(tube("clip",(-.045,0,-.150),(.045,0,-.150),.016,.016,pl,None,8)); bt=boxuv(tube("bolt",(0,0,-.17),(0,0,-.128),.018,.018,pl,None,6)); mm=bpy.data.materials
    for o in(proto,pp,cp,bt): o.location.z=-50
    r=random.Random(3); x=math.ceil(x0/.62)*.62
    while x<x1:
        d=float(dv(x)); ys=[(0,2.75)] if d<.02 else [(d/2,2.75+d)] if d<2.75 else [(0,2.75),(d,2.75)]
        for yc,L in ys: link(proto,(x+r.uniform(-.012,.012),yc+r.uniform(-.02,.02),r.uniform(-.006,.0)),(0,0,r.uniform(-.012,.012)+(float(hd(x)) if yc>0 and d>2.75 else 0)),(r.uniform(.94,1.04),L/2.,1))
        rails=[-g-.036,d+g+.036]+([g+.036,d-g-.036] if x>.9 else [])
        for yy in rails:
            if x<BL and yy in(g+.036,d-g-.036): link(pp,(x,yy,-.004),(0,0,0),(1,.8,1)); continue
            link(pp,(x,yy,0))
            if near[0]-2<x<near[1]+2:
                for s in(-1,1): link(cp,(x,yy+s*.075,0)); link(bt,(x,yy+s*.125,0))
        x+=.62
    # ballast: coarse bed + real stones near the camera
    bed=pbr("bed",(.115,.098,.080),(.24,.205,.17),"soil",1.7,(.8,1.),0,1.6)
    for f,a in((lambda x:0*x,x0),(dv,0)):
        X=np.concatenate([[a],np.arange(max(a,0),XE+1,2.),[x1]]) if a<0 or f is dv else [a,x1]; X=np.unique(X); prof=[(-4.2,-1.0),(-3.1,-.80),(-1.95,-.262),(0,-.262),(1.95,-.262),(3.1,-.80),(4.2,-1.0)]; v=[(q,float(f(q))+y,z) for q in X for y,z in prof]; k=len(prof); boxuv(obj("bed",v,[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(len(X)-1) for j in range(k-1)],bed))
    def sb(n):
        ri=n("ShaderNodeNewGeometry").outputs["Random Per Island"]; tc=n("ShaderNodeTexCoord").outputs["Object"]; no=n("ShaderNodeTexNoise",Vector=tc,Scale=60.,Detail=4.).outputs[0]; bu=n("ShaderNodeBump",Strength=.45,Distance=.004,Height=no); c=n.col(ri,(.085,.072,.062,1),(.40,.36,.32,1)); c=n.col(n.step(n.m("FRACT",n.m("MULTIPLY",ri,7.3)),.72,.8),c,(.30,.17,.10,1)); c=n("ShaderNodeMixRGB","MULTIPLY",i0=.6,i1=c,i2=n.col(no,(.45,.42,.4,1),(1.25,1.2,1.15,1))); return n("ShaderNodeBsdfPrincipled",Base_Color=c,Roughness=.82,Normal=bu)
    sm_=mat("stone",sb,False); zf=lambda x,y:shoulder(x,y)-.015; var=[]
    for i in range(3): me=stones(10+i,3.0,7.4,5200,zf=zf); me.materials.append(sm_); var.append(me)
    r=random.Random(8); x=math.floor(max(x0,near[0])/3)*3+1.5
    while x<min(x1,near[1]):
        d=float(dv(x)); o=bpy.data.objects.new("st",r.choice(var)); C.scene.collection.objects.link(o); o.location=(x,0,0); o.rotation_euler.z=PI*r.randrange(2)
        if d>.25: o=bpy.data.objects.new("st",r.choice(var)); C.scene.collection.objects.link(o); o.location=(x,d,0); o.rotation_euler.z=PI*r.randrange(2)+float(hd(x))
        x+=3.0
    # stretcher bar + point machine (camera side, -y)
    stl=pbr("bar",(.16,.15,.15),(.42,.40,.38),"metal",1.2,(.28,.5),.85,.7,.06); E=empty("bar"); MOV.append(E); T["bar"]=E; boxuv(box("sb",(.36,0,-.105),(.075,G-.05,.030),stl,E)); boxuv(box("sb2",(1.60,0,-.105),(.07,G-.10,.028),stl,E))
    for y in(-.70,.70): boxuv(box("lug",(.36,y,-.095),(.14,.10,.075),stl,E)); tube("lb",(.36,y,-.06),(.36,y,-.03),.022,.022,stl,E,6)
    boxuv(tube("rod",(.36,-2.15,-.115),(.36,-.70,-.115),.021,.021,pbr("chrome",(.55,.55,.55),(.8,.8,.8),"metal",1.,(.08,.2),1.,.3),E))
    pm=pbr("pmach",(.055,.085,.085),(.11,.155,.15),"cast",1.6,(.35,.6),.1,.7,.12); rs=[[(q*sx,y,z) for q,z in((-.36,-.24),(.36,-.24),(.40,-.20),(.40,.02),(.34,.09),(-.34,.09),(-.40,.02),(-.40,-.20))] for y,sx in((-3.02,.94),(-2.98,1),(-2.12,1),(-2.08,.94))]; o=obj("pm",*loft(rs),pm); o.location.x=.36; o.data.set_sharp_from_angle(angle=.4); boxuv(o); boxuv(box("lid",(.36,-2.55,.105),(.60,.78,.035),pm)); boxuv(box("hinge",(.36,-2.13,.03),(.5,.03,.03),stl))
    for a in(-.24,.24):
        for b in(-2.86,-2.24): tube("bo",(.36+a,b,.12),(.36+a,b,.142),.022,.022,stl,None,6)
    boxuv(box("pmb",(.36,-2.55,-.30),(1.0,1.15,.12),pbr("conc",(.23,.21,.19),(.42,.39,.35),"soil",1.1,(.75,.95),0,.8,.1))); T["lamp"]=ball("lamp",(.60,-2.38,.135),.028,mat("lampm",lambda n:n("ShaderNodeEmission",i0=n.col(val(n,"on"),(1,.25,.02,1),(.05,1,.25,1)),i1=9.),False))
    def switch(k):
        """k=0 straight, k=1 diverging (left blade opens, right blade closes)"""
        T["L"].rotation_euler.z=(THR*k)/BL; T["R"].rotation_euler.z=-THR*(1-k)/BL; E.location.y=THR*(.5-k); setv(bpy.data.materials["lampm"],"on",1. if k>.98 or k<.02 else 0.)
    T["switch"]=switch; return T
# ---------- landscape ----------
def ground_h(x,y):
    a=np.minimum(np.abs(y),np.abs(y-dv(x))); a=np.where((y>0)&(y<dv(x)),0,a); return -.95+.35*np.sin(x*.05+1)*np.cos(y*.06)*np.clip((a-5)/15,0,1)+np.clip((y-45)/60,0,1)**1.6*9+np.clip((-y-60)/60,0,1)**1.5*5
def grass_mesh(seed,n,L,h0,tuft):
    r=np.random.default_rng(seed); c=r.uniform(-L/2,L/2,(n//tuft,2)); p=np.repeat(c,tuft,0)+r.normal(0,.05,(n//tuft*tuft,2)); n=len(p); a=r.uniform(0,2*PI,n); h=h0*r.uniform(.45,1.15,n)*np.repeat(r.uniform(.6,1.2,n//tuft),tuft); ln=r.uniform(.15,.75,n)*h; b=r.uniform(0,2*PI,n); w=r.uniform(.004,.009,n); dx,dy=np.cos(a)*w,np.sin(a)*w; lx,ly=np.cos(b)*ln,np.sin(b)*ln; z=np.zeros(n); V=np.stack([np.stack([p[:,0]-dx,p[:,1]-dy,z],1),np.stack([p[:,0]+dx,p[:,1]+dy,z],1),np.stack([p[:,0]-dx*.7+lx*.35,p[:,1]-dy*.7+ly*.35,h*.6],1),np.stack([p[:,0]+dx*.7+lx*.35,p[:,1]+dy*.7+ly*.35,h*.6],1),np.stack([p[:,0]+lx,p[:,1]+ly,h],1)],1).reshape(-1,3); k=np.arange(n)[:,None]*5; F=np.concatenate([k+[0,1,3],k+[0,3,2],k+[2,3,4]],0)
    return tri_mesh("grass",V,F)
def tri_mesh(name,V,F):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co",V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,3,dtype=np.int32)); me.update(); return me
def leaf_mat(name,a,b,tip=None,sss=.35):
    """foliage: diffuse + translucency + subsurface so low sun glows through it"""
    def f(n):
        ri=n("ShaderNodeNewGeometry").outputs["Random Per Island"]; oi=n("ShaderNodeObjectInfo").outputs["Random"]; c=n.col(ri,c4(a),c4(b)); c=n("ShaderNodeMixRGB","MULTIPLY",i0=.5,i1=c,i2=n.col(oi,(.65,.75,.6,1),(1.3,1.15,1,1)))
        if tip: c=n.col(n.step(n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeTexCoord").outputs["Object"]).outputs[2],.12,.42),c,c4(tip))
        p=n("ShaderNodeBsdfPrincipled",Base_Color=c,Roughness=.55,Subsurface_Weight=sss,Subsurface_Radius=(.9,.6,.2),Subsurface_Scale=.02); return n("ShaderNodeMixShader",i0=.38,i1=p,i2=n("ShaderNodeBsdfTranslucent",Color=c))
    return mat(name,f,False)
def pine(seed):
    r=np.random.default_rng(seed); H=1.; V=[];F=[]
    for lv in range(58):
        q=lv/57; z=.10+.88*q; R=.235*(1-q)**.85+.012; nb=int(15-6*q)
        for b in range(nb):
            a=2*PI*(b+r.random()*.7)/nb+lv*.7; L=R*r.uniform(.72,1.12); u=np.array([math.cos(a),math.sin(a),0]); s=np.array([-u[1],u[0],0]); m=8
            for t in range(m):   # drooping sprays of needles along each branch
                f=(t+.6)/m; c=u*L*f+[0,0,z-.32*L*f*f+.02*L]; wd=L*.40*(1-f*.70); 
                for sd in(-1,1):
                    k=len(V); e=c+u*L*.20+s*sd*wd+[0,0,-.22*L*r.random()-.03*L]; V+=[c-u*L*.03,c+u*L*.15,e]; F.append((k,k+1,k+2))
            k=len(V); V+=[u*L*.0+[0,0,z],s*.004+[0,0,z+.003],u*L*1.05+[0,0,z-.32*L]]; F.append((k,k+1,k+2))
    return tri_mesh("pine",np.array(V,float),np.array(F))
def land(near,trees=90,shade=True,gr=1.0):
    n1=170; X=np.sign(np.linspace(-1,1,n1))*np.abs(np.linspace(-1,1,n1))**1.7*330+20; Y=np.sign(np.linspace(-1,1,n1))*np.abs(np.linspace(-1,1,n1))**1.7*330; XX,YY=np.meshgrid(X,Y,indexing="ij"); ZZ=ground_h(XX,YY); v=np.stack([XX,YY,ZZ],-1).reshape(-1,3); gm=pbr("ground",(.045,.050,.014),(.19,.155,.048),"soil",.16,(.85,1.),0,1.2)
    boxuv(obj("ground",v,[(i*n1+j,(i+1)*n1+j,(i+1)*n1+j+1,i*n1+j+1) for i in range(n1-1) for j in range(n1-1)],gm)); r=random.Random(5)
    lm=leaf_mat("grassm",(.075,.11,.018),(.24,.21,.045),(.62,.45,.13)); P=[]
    for i in range(3): me=grass_mesh(20+i,int(9000*gr),5.,.40,6); me.materials.append(lm); P.append(me)
    for i in range(int((near[0]-22)//4.4),int((near[1]+40)//4.4)+1):
        for j in range(-6,13):
            x,y=i*4.4+r.uniform(-.5,.5),j*4.4+r.uniform(-.5,.5); d=float(dv(x))
            if -6.7<y<d+6.7 and not (6.2<y<d-6.2): continue
            o=bpy.data.objects.new("gr",r.choice(P)); C.scene.collection.objects.link(o); o.location=(x,y,float(ground_h(np.array(x),np.array(y)))-.02); o.rotation_euler.z=r.uniform(0,6.28); s=r.uniform(.8,1.25); o.scale=(1.08,1.08,s)
    for i in range(int((near[0]-22)//4.6),int((near[1]+40)//4.6)+1):
        for sd in(-1,1):
            x=i*4.6+r.uniform(-.3,.3); y=-6.55 if sd<0 else float(dv(x))+6.55; o=bpy.data.objects.new("gr",r.choice(P)); C.scene.collection.objects.link(o); o.location=(x,y+sd*r.uniform(0,.5),float(ground_h(np.array(x),np.array(y)))-.02); o.rotation_euler.z=PI*r.randrange(2)+(float(hd(x)) if sd>0 else 0); o.scale=(1.05,1.05,r.uniform(.7,1.1))
    pm=leaf_mat("pinem",(.016,.045,.014),(.060,.115,.032),None,.2); tm=pbr("trunk",(.06,.035,.02),(.19,.11,.065),"wood",(3,1),(.8,1.),0,1.5); Q=[]
    for i in range(4): me=pine(30+i); me.materials.append(pm); Q.append(me)
    tk=tube("trk",(0,0,-.03),(0,0,.9),.016,.003,tm,None,8); boxuv(tk); tk.location.z=-60
    def tree(x,y,h): z=float(ground_h(np.array(float(x)),np.array(float(y)))); o=bpy.data.objects.new("pine",r.choice(Q)); C.scene.collection.objects.link(o); o.location=(x,y,z); o.scale=(h*r.uniform(.9,1.2),)*2+(h,); o.rotation_euler=(r.uniform(-.03,.03),r.uniform(-.03,.03),r.uniform(0,6.28)); link(tk,(x,y,z),(0,0,0),(h,h,h))
    for i in range(trees):
        x=r.uniform(-110,170); y=float(dv(x))+13+r.random()**1.5*75; tree(x,y,r.uniform(7,15))
    if shade:
        for i in range(26): tree(r.uniform(-120,170),-r.uniform(46,90),r.uniform(7,13))
    # bushes
    bm=leaf_mat("bush",(.06,.10,.02),(.20,.22,.05),None,.4); rr=np.random.default_rng(3); B=[]
    for i in range(2):
        c=rr.standard_normal((2600,3)); c/=np.linalg.norm(c,axis=1)[:,None]; c*=rr.uniform(.72,1.,(2600,1)); c[:,2]=np.abs(c[:,2])*.8; a=rr.standard_normal((2600,3))*.07; b=rr.standard_normal((2600,3))*.07; me=tri_mesh("bush",np.stack([c,c+a,c+b],1).reshape(-1,3),np.arange(7800).reshape(-1,3)); me.materials.append(bm); B.append(me)
    for i in range(46): x=r.uniform(-60,120); y=float(dv(x))+r.uniform(8,34); o=bpy.data.objects.new("bush",r.choice(B)); C.scene.collection.objects.link(o); s=r.uniform(.5,1.3); o.location=(x,y,float(ground_h(np.array(x),np.array(y)))-.1); o.scale=(s*1.3,s*1.2,s); o.rotation_euler.z=r.uniform(0,6)
    # layered hills
    for k,(d,h,c) in enumerate(((190,34,(.055,.075,.045)),(260,62,(.075,.085,.075)))):
        m=90; xs=np.linspace(-330,370,m); f=field(256,1.6,seed=40+k)[7]; hh=np.interp(np.linspace(0,150,m),np.arange(256),f); hh=h*(.62+.24*hh/np.abs(hh).max()+.15*np.sin(xs*.013+k*2)); obj("hill",[(x,d+q*70,-8+z*q) for x,z in zip(xs,hh) for q in(0,.5,1)],[(i*3+j,(i+1)*3+j,(i+1)*3+j+1,i*3+j+1) for i in range(m-1) for j in range(2)],mat("hill",lambda n:n("ShaderNodeBsdfDiffuse",Color=c4(c)),False))
def masts(x0,x1):
    gv=pbr("galv",(.17,.17,.165),(.36,.36,.35),"metal",.8,(.35,.6),.7,.6,.08); ins=pbr("ins",(.13,.045,.02),(.20,.07,.03),"paint",2,(.10,.22),0,.2); wr=mat("wire",lambda n:n("ShaderNodeBsdfPrincipled",Base_Color=(.03,.025,.02,1),Metallic=.6,Roughness=.4),False); X=list(range(x0,x1,24))
    for x in X:
        y0=float(dv(x))+3.5 if x>8 else 3.5
        for s in(-.10,.10): boxuv(box("m",(x+s,y0,2.95),(.03,.20,8.0),gv))
        for i in range(13): tube("lat",(x-.1,y0,-.8+i*.6),(x+.1,y0,-.5+i*.6),.014,.014,gv,None,6)
        boxuv(box("base",(x,y0,-.92),(.8,.8,.35),pbr("conc2",(.25,.23,.2),(.45,.42,.38),"soil",1.,(.8,1.),0,.8) if "conc2" not in bpy.data.materials else bpy.data.materials["conc2"])); yy=y0-3.4
        tube("arm",(x,y0,6.6),(x,yy,6.2),.028,.028,gv); tube("arm2",(x,y0,5.3),(x,yy+.3,6.2),.024,.024,gv); tube("reg",(x,y0-1.2,5.75),(x,yy,5.32),.016,.016,gv)
        for q in range(4): tube("in",(x,y0-.25-q*.07,6.57-q*.008),(x,y0-.28-q*.07,6.566-q*.008),.07,.05,ins)
    for a,b in zip(X,X[1:]):
        ya,yb=[(float(dv(q)) if q>8 else 0.) for q in(a,b)]; P=lambda f:(mix(a,b,f),mix(ya,yb,f)); 
        for i in range(8):
            f0,f1=i/8,(i+1)/8; sg=lambda f:6.2-1.0*4*f*(1-f)*.6; tube("w",(*P(f0),sg(f0)),(*P(f1),sg(f1)),.009,.009,wr,None,5); tube("d",(*P(f0),sg(f0)),(*P(f0),5.3),.005,.005,wr,None,4)
        tube("cw",(*P(0),5.3),(*P(1),5.3),.010,.010,wr,None,5)
# ---------- train ----------
WR=.4575
def wheel_mats():
    def b(n,c,r,p,h):
        x,y,z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeTexCoord").outputs["Object"]).outputs; d=n.m("SQRT",n.m("ADD",n.m("MULTIPLY",x,x),n.m("MULTIPLY",y,y))); t=n.step(d,.425,.445); n.set(p.inputs["Metallic"],n.m("ADD",.55,n.m("MULTIPLY",t,.45))); fl=n.m("GREATER_THAN",d,.4655); hi=n.m("MULTIPLY",fl,val(n,"hi")); c=n.col(t,c,(.66,.64,.62,1)); c=n.col(hi,c,(1,.32,.03,1)); n.set(p.inputs["Emission Color"],(1,.22,.01,1)); n.set(p.inputs["Emission Strength"],n.m("MULTIPLY",hi,.55))
        return c,n.m("ADD",n.m("MULTIPLY",r,n.m("SUBTRACT",1.0,t)),n.m("MULTIPLY",t,n.m("ADD",.14,n.m("MULTIPLY",h,.22))))
    return pbr("wheel",(.16,.12,.095),(.34,.27,.21),"metal",1.5,(.38,.62),.6,.6,.10,b)
# (radius, axial) with axial + pointing to the inside (flange side)
WP=[(.085,-.085),(.12,-.085),(.135,-.060),(.16,-.030),(.36,.012),(.392,-.040),(.40,-.064),(.436,-.066),(.4505,-.060),(.4545,-.03),(.4575,0),(.460,.020),(.466,.031),(.476,.037),(.4845,.046),(.4865,.052),(.4845,.060),(.474,.066),(.44,.068),(.402,.066),(.392,.045),(.36,.045),(.16,.012),(.13,.06),(.12,.085),(.085,.085)]
class Train:
    def __init__(s,ncar=3,plough=True):
        s.plough=plough; s.cars=[]; s.mw=wheel_mats(); s.dark=pbr("under",(.045,.044,.044),(.12,.108,.095),"cast",3.5,(.42,.75),.35,.18,.16); s.ax=pbr("axle",(.30,.29,.28),(.55,.53,.51),"metal",1.3,(.22,.42),.95,.5,.08); s.spr=pbr("spring",(.42,.03,.012),(.62,.06,.02),"paint",2.,(.30,.45),0,.4,.08); s.yel=pbr("yel",(.62,.34,.02),(.80,.48,.05),"paint",1.,(.3,.5),0,.4,.1); s.wproto=None
        for i in range(ncar):
            c={"b":empty("body"),"bg":[],"i":i}; MOV.append(c["b"]); s.body(c["b"],i==0,i)
            for k in(1,-1): c["bg"].append(s.bogie(i,k))
            s.cars.append(c)
    def bogie(s,i,k):
        E=empty("bog"); MOV.append(E); W=[]; b=lambda c,sz,m=None:boxuv(box("bf",c,sz,m or s.dark,E))
        for y in(-1.06,1.06):
            sg=1 if y>0 else -1; prof=[(-1.72,.50),(-1.60,.62),(-.62,.66),(-.45,.42),(.45,.42),(.62,.66),(1.60,.62),(1.72,.50),(1.72,.40),(1.45,.44),(.75,.50),(.50,.28),(-.50,.28),(-.75,.50),(-1.45,.44),(-1.72,.40)]; o=obj("sf",*loft([[(q,yy,z) for q,z in prof] for yy in(y-.07,y+.07)]),s.dark,False,E); boxuv(o)
            for x in(-1.25,1.25): b((x,y,WR),(.30,.22,.26)); boxuv(tube("cap",(x,y+sg*.11,WR),(x,y+sg*.15,WR),.10,.085,s.ax,E))
            for x in(-1.55,-.95,.95,1.55,-.18,.18): s.coil(E,(x,y,.60 if abs(x)>.5 else .50),.075 if abs(x)>.5 else .10,.20 if abs(x)>.5 else .34)
            b((0,y+sg*.02,.90),(.75,.26,.08))
        b((0,0,.52),(.42,2.0,.20)); b((0,0,.74),(.55,.55,.28))
        for x in(-1.25,1.25):
            A=empty("axl",E); A.location=(x,0,WR); MOV.append(A); W.append(A); boxuv(tube("ax",(0,-1.10,0),(0,1.10,0),.082,.082,s.ax,A,32)); boxuv(tube("gear",(0,.25,0),(0,.42,0),.24,.24,s.dark,A,40))
            for y in(-.62,): boxuv(tube("disc",(0,y+.22,0),(0,y+.30,0),.30,.30,s.ax,A,48))
            for sg in(1,-1):
                if s.wproto is None: s.wproto=boxuv(rev("wh",WP,s.mw,k=160)); o=s.wproto; o.parent=A
                else: o=link(s.wproto,(0,0,0),parent=A)
                # local +z (axial, flange side) must point to the track centre
                o.location=(0,sg*(G/2+.036-.004),0); o.rotation_euler=(PI/2*sg,0,0)
        return E,W,k*7.0
    def coil(s,E,p,r,h):
        if not hasattr(s,"cp"):
            rs=[]; n=110
            for i in range(n): a=i/n*2*PI*5; c=(math.cos(a),math.sin(a),i/n); rs.append([((1+.20*math.cos(q))*c[0],(1+.20*math.cos(q))*c[1],c[2]+.055*math.sin(q)) for q in np.linspace(0,2*PI,8,False)])
            s.cp=boxuv(obj("coil",*loft(rs),s.spr,True,E)); o=s.cp
        else: o=link(s.cp,(0,0,0),parent=E)
        o.location=(p[0],p[1],p[2]); o.scale=(r,r,h)
    def body(s,E,front,i):
        def sec(w,z0,z1,x,k=44,p=.28,pt=.42):
            r=[]; zc=z0+(z1-z0)*.42
            for a in np.linspace(0,2*PI,k,False): c,d=math.cos(a),math.sin(a); r.append((x,w*np.sign(c)*abs(c)**p,zc+((z1-zc)*abs(d)**pt if d>0 else -(zc-z0)*abs(d)**.22)))
            return r
        rs=[]; L=10.
        if front:
            xs=np.concatenate([np.linspace(-L,5.6,14),5.6+(1-np.cos(np.linspace(0.12,PI/2,26)))*0+np.linspace(.15,1,26)**.8*4.6])
        else: xs=np.linspace(-L,L,16)
        for x in xs:
            q=max(0,(x-5.6)/4.6) if front else 0; q=min(q,1.); w=1.50*(1-.42*q**2.6)*(1-.55*max(0,q-.93)/.07) ; zt=4.05-1.75*q**1.9-.55*max(0,q-.90)/.10; z0=.98+.02*q+.22*max(0,q-.88)/.12; pt=.36+.22*q; rs.append(sec(max(.25,w),z0,max(z0+.3,zt),x,pt=pt,p=.24+.16*q))
        def b(n,c,r,p,h):
            x,y,z=n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeTexCoord").outputs["Object"]).outputs; A=lambda *a:__import__("functools").reduce(lambda u,v:n.m("MULTIPLY",u,v),a); gt=lambda a,b_:n.m("GREATER_THAN",a,b_); lt=lambda a,b_:n.m("LESS_THAN",a,b_); ab=lambda v:n.m("ABSOLUTE",v); sy=gt(ab(y),1.28)
            lim=5.0 if front else 9.0; fx=n.m("SUBTRACT",n.m("MULTIPLY",n.m("FRACT",n.m("DIVIDE",n.m("ADD",x,20.95),1.9)),1.9),.95); dxx=n.m("MAXIMUM",n.m("SUBTRACT",ab(fx),.50),0.); dzz=n.m("MAXIMUM",n.m("SUBTRACT",ab(n.m("SUBTRACT",z,2.72)),.32),0.); rr=n.m("SQRT",n.m("ADD",n.m("MULTIPLY",dxx,dxx),n.m("MULTIPLY",dzz,dzz))); inx=A(lt(x,lim),gt(x,-9.3)); win=A(lt(rr,.10),sy,inx); fr=A(lt(rr,.145),sy,inx)
            ddoor=n.m("SUBTRACT",ab(n.m("ADD",x,2.85 if front else 0)),2.85 if not front else 2.85); dn=A(lt(ab(ddoor),.62),sy,lt(z,3.35),gt(z,1.12)); seam=A(dn,n.m("MAXIMUM",lt(ab(ddoor),.012),gt(ab(ddoor),.600)))
            o_=lt(z,n.m("ADD",1.92,n.m("MULTIPLY",n.step(x,5.6,10.2),.18))) if front else lt(z,1.92); st=A(gt(z,1.92),lt(z,2.0),lt(x,6.0)); cream=n.col(h,(.66,.58,.44,1),(.80,.72,.57,1)); org=n.col(h,(.62,.035,.006,1),(.74,.060,.010,1)); c=n.col(o_,cream,org); c=n.col(st,c,(.85,.83,.78,1)); roof=gt(z,3.72); c=n.col(A(roof,lt(x,6.4)),c,(.45,.44,.42,1)); c=n.col(seam,c,(.03,.028,.025,1)); c=n.col(A(fr,n.m("SUBTRACT",1.0,win)),c,(.035,.035,.037,1)); gl=win
            if front: ws=A(gt(x,6.95),gt(z,n.m("ADD",2.28,n.m("MULTIPLY",n.m("SUBTRACT",9.9,x),.03))),lt(ab(y),n.m("SUBTRACT",1.32,n.m("MULTIPLY",n.m("MAXIMUM",n.m("SUBTRACT",x,8.4),0),.18))),n.step(n("ShaderNodeSeparateXYZ",i0=n("ShaderNodeNewGeometry").outputs["Normal"]).outputs[0],.22,.24)); gl=n.m("MAXIMUM",win,ws)
            dust=n.m("MULTIPLY",n.step(z,1.9,1.0),n.m("ADD",.25,n.m("MULTIPLY",h,.35))); c=n.col(dust,c,(.16,.12,.085,1)); c=n.col(gl,c,(.012,.016,.022,1)); n.set(p.inputs["Emission Color"],(1,.62,.28,1)); inside=n("ShaderNodeTexNoise",Vector=n("ShaderNodeTexCoord").outputs["Object"],Scale=.55).outputs[0]; n.set(p.inputs["Emission Strength"],n.m("MULTIPLY",win,n.m("MULTIPLY",n.m("ADD",.35,n.step(inside,.3,.7)),.11))); n.set(p.inputs["Coat Weight"],.7); n.set(p.inputs["Coat Roughness"],.06)
            return c,n.m("ADD",n.m("MULTIPLY",r,n.m("SUBTRACT",1.0,gl)),n.m("MULTIPLY",gl,.045))
        m=pbr("paint%d"%front,(1,1,1),(1,1,1),"paint",.45,(.22,.40),0.,.16,.35,b) if "paint%d"%front not in bpy.data.materials else bpy.data.materials["paint%d"%front]
        o=obj("shell",*loft(rs),m,True,E); o.data.set_sharp_from_angle(angle=.7); boxuv(o)
        C.view_layer.update(); s.name(E,o,-.2 if front else 0.)
        b_=lambda c,sz,mm=None:boxuv(box("ub",c,sz,mm or s.dark,E)); b_((-.4 if front else 0,0,1.0),(18.6 if front else 19.6,2.5,.16)); r=random.Random(i)
        for x,l in((-3.4,1.7),(-1.2,1.9),(1.3,2.0),(3.5,1.5)):
            for y in(-.95,.95): b_((x,y,.70),(l,.62,.5+r.uniform(-.08,.05)))
        gm=pbr("roofu",(.42,.41,.39),(.60,.59,.56),"metal",.8,(.35,.6),.3,.5,.2) if "roofu" not in bpy.data.materials else bpy.data.materials["roofu"]
        for x in((-6.5,1.2) if front else (-5.5,5.5)):
            b_((x,0,4.12),(2.6,1.7,.28),gm)
            for q in(-.65,.65): boxuv(tube("fan",(x+q,0,4.26),(x+q,0,4.29),.44,.44,s.dark,E,40)); [boxuv(box("fb",(x+q,0,4.30),(.82,.05,.012),gm,E)).rotation_euler.__setitem__(2,0) for _ in(0,)]
        if i==0:
            for y in(-.5,.5): tube("pa",(-3.4,y,4.1),(-2.3,y*.7,4.72),.025,.025,s.ax,E); tube("pb",(-2.3,y*.7,4.72),(-3.2,y*.5,5.26),.02,.02,s.ax,E)
            tube("pc",(-3.2,-.95,5.27),(-3.2,.95,5.27),.03,.03,s.dark,E)
        if front:
            b_((9.75,0,.86),(.5,2.3,.22),s.yel); (b_((9.35,0,.62),(.10,2.2,.42)) if s.plough else None); boxuv(tube("coup",(9.8,0,.92),(10.55,0,.92),.10,.10,s.dark,E)); b_((10.55,0,.92),(.22,.34,.30))
            hit=lambda y,z:o.ray_cast(Vector((14,y,z)),Vector((-1,0,0)))[1].x
            for y in(-.80,.80):
                h=ball("hl",(hit(y,1.62)-.03,y,1.62),.125,mat("hl",lambda n:n("ShaderNodeEmission",i0=(1,.86,.62,1),i1=16.),False) if "hl" not in bpy.data.materials else bpy.data.materials["hl"],E); h.scale=(1,1,.8)
                boxuv(tube("bez",(hit(y,1.62)-.25,y,1.62),(hit(y,1.62)+.012,y,1.62),.165,.150,s.dark,E)); 
            for y in(-.80,.80): t=ball("tl",(hit(y,1.34)-.01,y,1.34),.06,mat("tl",lambda n:n("ShaderNodeEmission",i0=(1,.05,.02,1),i1=3.),False) if "tl" not in bpy.data.materials else bpy.data.materials["tl"],E)
        else:
            boxuv(tube("gang",(L-.05,0,2.4),(L+.45,0,2.4),1.15,1.15,s.dark,E,4)).rotation_euler.x=0
        if i>0: pass
    def name(s,E,shell,xc,txt="INDIAN RAILWAYS",width=6.5,z0=1.17):
        """coach lettering on both sides, each vertex projected on to the curved shell"""
        c=bpy.data.curves.new("name","FONT"); c.body=txt; c.font=bpy.data.fonts.load(HERE+"/../submarine/fonts/Mukta_800ExtraBold.ttf",check_existing=True); c.resolution_u=5; t=bpy.data.objects.new("name",c); C.scene.collection.objects.link(t); C.view_layer.update(); me=bpy.data.meshes.new_from_object(t.evaluated_get(C.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
        import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.12],cuts=3,use_grid_fill=False); bmesh.ops.triangulate(bm,faces=bm.faces[:]); V=np.array([v.co[:] for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); lo,hi=V.min(0),V.max(0); k=width/(hi[0]-lo[0])
        m=bpy.data.materials.get("letters") or pbr("letters",(.80,.78,.72),(.90,.88,.83),"paint",.45,(.25,.42),0,.16,.0)
        for sd in(-1,1):
            P=[]
            for v in V:
                x=xc+(-sd)*((v[0]-lo[0])*k-width/2); z=z0+(v[1]-lo[1])*k; ok,h,n_,_=shell.ray_cast(Vector((x,sd*4,z)),Vector((0,-sd,0))); P.append((x,h.y+sd*.008,z))
            q=bpy.data.objects.new("name",tri_mesh("name",np.array(P),F)); q.data.materials.append(m); C.scene.collection.objects.link(q); q.parent=E; boxuv(q)
    def set(s,x,div=True):
        """x: route position of the first car's centre"""
        for c in s.cars:
            xc=x-c["i"]*20.7; ps=[]
            for E,W,off in c["bg"]:
                a,h=route(xc+off,div); E.location=a; E.rotation_euler.z=h; ps.append(a)
                for A in W: A.rotation_euler.y=(xc+off)/WR
            m=(ps[0]+ps[1])/2; d=ps[0]-ps[1]; c["b"].location=m; c["b"].rotation_euler.z=math.atan2(d.y,d.x)
    def wheel(s,x,div,axle=8.25,side=-1):
        a,h=route(x+axle-(1.25 if axle>7 else 0)+(1.25 if axle>7 else 0),div); return Vector((a.x-math.sin(h)*side*G/2,a.y+math.cos(h)*side*G/2,WR)),h
def fill(loc,tgt,e,size,col=(1,.80,.60)):
    l=bpy.data.lights.new("a","AREA"); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new("a",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); C.scene.collection.objects.link(o); o.visible_camera=o.visible_glossy=False; MOV.append(o); return o
LABELS={}   # name -> function(t) -> world point or None
# ---------- shots ----------
def s_hook(T0,T1):
    scene(.0026,-122,17); T=track(-120,60,(-38,-2)); land((-60,10)); masts(-108,70); T["switch"](0); tr=Train(3); look=cam(32)
    def u(t):
        q=t-T0; x=-66+12.6*q; tr.set(x,False); f=sm(0,1,q/4); look(vm((-3.2,-2.75,.42),(-4.2,-2.95,.85),f),vm((-34,.6,1.5),(-14.5,.1,2.35),f*f),0,max(3.,abs(x+9+3.5)),5.6)
    return u
def s_wheel(T0,T1):
    scene(.0022,-62,14); T=track(-150,40,(-104,-52)); land((-104,-40),50); T["switch"](0); tr=Train(2,False); look=cam(34); L=fill((0,0,0),(1,0,0),150,1.2); L2=fill((0,0,0),(1,0,0),60,.8,(.75,.85,1))
    def u(t):
        q=t-T0; x=-104+4.6*q; tr.set(x,False); w,h=tr.wheel(x,False); f=sm(0,1,(q-.3)/5.2); setv(tr.mw,"hi",sm(8.0,8.8,t)*(.75+.25*math.sin((t-8)*4)))
        a=mix(-.06,.62,f); d=mix(2.05,1.50,f); c=w+Vector((d*math.cos(a),d*math.sin(a)+.06,mix(-.20,-.16,f))); look(c,w+vm((0,.02,-.12),(0,.03,-.17),f) if False else w+Vector(vm((0,.02,-.12),(.02,.02,-.20),f)),0,(c-w).length-.40,4.); L.location=w+Vector((2.3,-1.1,.5)); L.rotation_euler=(w-L.location).to_track_quat("-Z","Y").to_euler(); L2.location=w+Vector((1.4,1.5,-.1)); L2.rotation_euler=(w-L2.location).to_track_quat("-Z","Y").to_euler()
    LABELS["FLANGE"]=(8.3,10.9,lambda t:tr_point(t,T0),"&H209CFF&")
    def tr_point(t,T0): q=t-T0; w,_=route(-104+4.6*q+8.25,False); return Vector((w.x+.34,-G/2+.055,WR-.33))
    return u
def s_turnout(T0,T1):
    scene(.0020,29,11); T=track(-60,110,(-8,30)); land((-10,60)); masts(-36,130); T["switch"](0); look=cam(30)
    def u(t):
        f=sm(0,1,(t-T0)/(T1-T0)); T["switch"](0); look(vm((-7.5,-6.4,6.4),(-4.4,-4.0,3.0),f),vm((15,2.0,-.3),(5.0,.35,-.4),f),0,None)
    g=G/2; LABELS["STOCK RAIL"]=(11.6,17.8,lambda t:Vector((6.5,-g-.036,0)),"&H4AD8FF&"); LABELS["SWITCH BLADE"]=(12.6,17.8,lambda t:Vector((3.2,float(dv(3.2))-g+.05,0)),"&H209CFF&"); LABELS["FROG"]=(11.4,14.6,lambda t:Vector((XF,G/2,0)),"&HD0A0FF&"); return u
def s_motor(T0,T1):
    scene(.0022,52,14); T=track(-60,70,(-7,16)); land((-10,30),60); masts(-36,70); look=cam(34)
    def k(t): return sm(20.0,22.4,t)
    def u(t):
        T["switch"](k(t)); f=sm(0,1,(t-T0)/(T1-T0)); f=sm(0,1,(t-T0)/5.2)*.88+.12*(t-T0)/(T1-T0); look(vm((-3.9,-2.0,2.0),(-1.75,-.75,.72),f),vm((.55,-1.35,-.15),(1.1,-.10,-.12),f),0,mix(4.6,2.6,f),5.6)
    LABELS["POINT MACHINE"]=(18.3,20.4,lambda t:Vector((.36,-2.4,.13)),"&HFFD070&"); LABELS["STRETCHER BAR"]=(20.5,24.8,lambda t:Vector((.36,-.25,-.09)),"&H209CFF&"); return u
def s_flange(T0,T1):
    scene(.0022,-58,14); T=track(-70,90,(-14,30)); land((-12,40),60); T["switch"](1); tr=Train(2,False); look=cam(34); L=fill((0,0,0),(1,0,0),150,1.2); L2=fill((0,0,0),(1,0,0),60,.8,(.75,.85,1))
    def X(t): return -14.6+4.3*(t-T0)
    def u(t):
        x=X(t); tr.set(x,True); w,h=tr.wheel(x,True); f=sm(0,1,(t-T0)/(T1-T0)); a=h+mix(.30,.50,f); d=mix(2.0,1.65,f); setv(tr.mw,"hi",.8*sm(26.2,26.8,t)); c=w+Vector((d*math.cos(a),d*math.sin(a),mix(-.06,-.15,f))); look(c,w+Vector((.05,.03,-.20)),0,(c-w).length-.40,4.)
        for l,o in((L,(2.3,-1.1,.5)),(L2,(1.4,1.5,-.1))): l.location=w+Vector(o); l.rotation_euler=(w-l.location).to_track_quat("-Z","Y").to_euler()
    def P(t):
        a,h=route(X(t)+8.25,True); return Vector((a.x+.34*math.cos(h)+math.sin(h)*(G/2-.055),a.y+.34*math.sin(h)-math.cos(h)*(G/2-.055),WR-.33))
    LABELS["FLANGE"]=(26.4,30.8,P,"&H209CFF&"); return u
def s_end(T0,T1):
    scene(.0026,-42,15); T=track(-120,150,(-6,34)); land((-20,70)); masts(-108,150); T["switch"](1); tr=Train(3); look=cam(28)
    def u(t):
        q=t-T0; x=-13+9.6*q; tr.set(x,True); f=sm(0,1,q/7); v=4+3*math.log1p(math.exp((x+1)/3)); v=42*math.tanh(v/42); look(vm((10.5,-9.4,2.1),(3.5,-12.5,7.2),f),(v,float(dv(v))*.8,1.35),0,None)
    return u
def frame(upd,t,path):
    """keys every mover at the shutter's two ends so Cycles blurs the real motion"""
    s=C.scene
    for o in MOV:
        if o.animation_data: o.animation_data_clear()
    fr=100
    for d in(-.5,.5):
        upd(t+d/FPS)
        for o in MOV:
            o.keyframe_insert("location",frame=fr+d); o.keyframe_insert("rotation_quaternion" if o.rotation_mode=="QUATERNION" else "rotation_euler",frame=fr+d)
    for o in MOV:
        a=o.animation_data.action
        for lay in a.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation="LINEAR"
    s.frame_set(fr); s.render.filepath=path[:-4]+".part.jpg"; bpy.ops.render.render(write_still=True); os.rename(path[:-4]+".part.jpg",path)
if __name__=="__main__":
    out=sys.argv[1]; WIDTH,SAMPLES,a,b=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 1; off=int(sys.argv[7]) if len(sys.argv)>7 else 0; THREADS=int(os.environ.get("THREADS","4")); cur=None
    if out=="labels":
        J={}
        for name,t0,t1 in SHOTS:
            LABELS.clear(); u=globals()["s_"+name](t0,t1)
            for k,(p,q,fn,col) in list(LABELS.items()):
                L=[]
                for i in range(int(math.ceil(p*FPS)),int(q*FPS)):
                    t=i/FPS; u(t); C.view_layer.update(); v=world_to_camera_view(C.scene,C.scene.camera,fn(t)); L.append((i,round(v.x*1080,1),round((1-v.y)*1920,1),round(v.z,2)))
                J[name+":"+k]={"col":col,"pts":L}
        json.dump(J,open(HERE+"/labels.json","w")); sys.exit()
    os.makedirs(out,exist_ok=True)
    for fr in range(a+off,b,step):
        p=os.path.abspath(f"{out}/{fr:05d}.jpg")
        if os.path.exists(p): continue
        t=fr/FPS; name,t0,t1=next((s for s in SHOTS if s[1]<=t+1e-4<s[2]),SHOTS[-1])
        if name!=cur: upd=globals()["s_"+name](t0,t1); cur=name
        frame(upd,t,p)
