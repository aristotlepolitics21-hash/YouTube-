import sys,os,horse as hh,mats
from people import *
from mats import link,cam
import bpy,mathutils
FPS=24;PI=math.pi
SHOTS={'s1':(0,5.45),'s2':(5.45,10.36),'s3':(10.36,13.58),'s4':(13.58,17.83),'s5':(17.83,22.18),'s6':(22.18,26.63),'s7':(26.63,32.8)}
N={k:round(b*FPS)-round(a*FPS) for k,(a,b) in SHOTS.items()}
sm=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
lerp=lambda a,b,t:np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def fogify(col,D):
    """distance haze mixed in at the material output, so reflections fade as well"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith('puff'): continue
        nt=m.node_tree;L=nt.links.new;N_=nt.nodes.new;o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.inputs[0].links]
        if not o: continue
        o=o[0];sh=o.inputs[0].links[0].from_socket;al=None
        for n in nt.nodes:
            if n.type in('GROUP','BSDF_PRINCIPLED') and 'Alpha' in n.inputs and n.inputs['Alpha'].links: al=n.inputs['Alpha'].links[0].from_socket
        cd=N_('ShaderNodeCameraData');a=N_('ShaderNodeMath');a.operation='DIVIDE';a.inputs[1].default_value=-D;L(cd.outputs['View Distance'],a.inputs[0]);e=N_('ShaderNodeMath');e.operation='EXPONENT';L(a.outputs[0],e.inputs[0]);f=N_('ShaderNodeMath');f.operation='SUBTRACT';f.inputs[0].default_value=1;L(e.outputs[0],f.inputs[1]);k=f.outputs[0]
        lp=N_('ShaderNodeLightPath');q=N_('ShaderNodeMath');q.operation='MULTIPLY';L(k,q.inputs[0]);L(lp.outputs['Is Camera Ray'],q.inputs[1]);k=q.outputs[0]
        if al: q=N_('ShaderNodeMath');q.operation='MULTIPLY';L(k,q.inputs[0]);L(al,q.inputs[1]);k=q.outputs[0]
        em=N_('ShaderNodeEmission');em.inputs[0].default_value=(*col,1);mx=N_('ShaderNodeMixShader');L(k,mx.inputs[0]);L(sh,mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0])
def world(hor,zen,light=1.0,cloud=.5,sun=None):
    nt=bpy.context.scene.world.node_tree;L=nt.links.new;N_=nt.nodes.new;bg=nt.nodes['Background'];bg.inputs[1].default_value=light;out=[n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0]
    tc=N_('ShaderNodeTexCoord');sp=N_('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],sp.inputs[0])
    mp=N_('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,3.2);L(tc.outputs['Generated'],mp.inputs[0]);n=N_('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.6;n.inputs['Detail'].default_value=7;n.inputs['Distortion'].default_value=.5;L(mp.outputs[0],n.inputs['Vector'])
    cr=N_('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.36;cr.color_ramp.elements[1].position=.66;cr.color_ramp.elements[0].color=(*[c*(1-cloud) for c in zen],1);cr.color_ramp.elements[1].color=(*[min(1,c*(1+cloud)) for c in zen],1);L(n.outputs[0],cr.inputs[0])
    mr=N_('ShaderNodeMapRange');mr.inputs[1].default_value=.0;mr.inputs[2].default_value=.28;L(sp.outputs[2],mr.inputs[0]);mx=N_('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*hor,1);L(mr.outputs[0],mx.inputs[0]);L(cr.outputs[0],mx.inputs[7])
    b2=N_('ShaderNodeBackground');L(mx.outputs[2],b2.inputs[0]);lp=N_('ShaderNodeLightPath');ms=N_('ShaderNodeMixShader');L(lp.outputs['Is Camera Ray'],ms.inputs[0]);L(bg.outputs[0],ms.inputs[1]);L(b2.outputs[0],ms.inputs[2]);L(ms.outputs[0],out.inputs[0])
    if sun:
        d=bpy.data.lights.new('sun','SUN');d.energy=sun[0];d.angle=math.radians(sun[3]);d.color=sun[2];o=bpy.data.objects.new('sun',d);bpy.context.scene.collection.objects.link(o);o.rotation_euler=mathutils.Vector([-x for x in sun[1]]).to_track_quat('-Z','Y').to_euler();return d
def load(f,pick=None):
    with bpy.data.libraries.load(f'/root/pl/assets/{f}/{f}.blend') as (a,b): nm=[n for n in a.objects if pick is None or n in pick];b.objects=list(nm)
    return dict(zip(nm,b.objects))
def ground(wet=0,tex='brown_mud_03',size=900,green=(.10,.115,.035)):
    m=bpy.data.materials.new('ground');m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];L=nt.links.new;N_=nt.nodes.new;tc=N_('ShaderNodeTexCoord')
    fs=os.listdir(f'/root/pl/assets/{tex}/textures');g=lambda k:next((f'/root/pl/assets/{tex}/textures/{f}' for f in fs if k in f),None)
    mp=N_('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.33,)*3;L(tc.outputs['Object'],mp.inputs[0])
    im=N_('ShaderNodeTexImage');im.image=bpy.data.images.load(g('diff'));L(mp.outputs[0],im.inputs[0])
    n=N_('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.16;n.inputs['Detail'].default_value=8;L(tc.outputs['Object'],n.inputs['Vector']);cr=N_('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.42;cr.color_ramp.elements[1].position=.6;L(n.outputs[0],cr.inputs[0])
    gr=N_('ShaderNodeTexNoise');gr.inputs['Scale'].default_value=14;gr.inputs['Detail'].default_value=4;L(tc.outputs['Object'],gr.inputs['Vector']);gc=N_('ShaderNodeValToRGB');gc.color_ramp.elements[0].color=(*[c*.45 for c in green],1);gc.color_ramp.elements[1].color=(*[c*1.7 for c in green],1);gc.color_ramp.elements[0].position=.3;gc.color_ramp.elements[1].position=.72;L(gr.outputs[0],gc.inputs[0])
    mx=N_('ShaderNodeMix');mx.data_type='RGBA';L(cr.outputs[0],mx.inputs[0]);L(im.outputs[0],mx.inputs[6]);L(gc.outputs[0],mx.inputs[7]);h=N_('ShaderNodeHueSaturation');h.inputs['Value'].default_value=.8-.35*wet;L(mx.outputs[2],h.inputs['Color']);L(h.outputs[0],p.inputs['Base Color'])
    if wet:
        r=N_('ShaderNodeMapRange');r.inputs[1].default_value=.40;r.inputs[2].default_value=.50;r.inputs[3].default_value=.07;r.inputs[4].default_value=.62;L(n.outputs[0],r.inputs[0]);L(r.outputs[0],p.inputs['Roughness'])
    else: p.inputs['Roughness'].default_value=.9
    bn=N_('ShaderNodeBump');bn.inputs['Distance'].default_value=.05;bn.inputs['Strength'].default_value=.6-.35*wet;L(im.outputs[0],bn.inputs['Height']);L(bn.outputs[0],p.inputs['Normal'])
    s=size;link('ground',to_mesh('ground',np.array([[-s,-s,0],[s,-s,0],[s,s,0],[-s,s,0.]]),np.array([[0,1,2,3]]),np.zeros(1),[m]));return m
def trees(pts,seed=1,s0=2.3):
    r=np.random.RandomState(seed);o=load('island_tree_02',['island_tree_02_LOD1'])['island_tree_02_LOD1'];o2=load('island_tree_01',None);k=[q for n,q in o2.items() if n.endswith('LOD1') and 'leaves' not in n and 'branches' not in n and q.type=='MESH'];k=k[0] if k else o
    for p in pts:
        d=(o,k)[r.rand()<.4];h=max(d.dimensions.z,.1);link('tree',d.data,(p[0],p[1],-.05),r.rand()*6.3,(8.0+2.5*r.rand())*s0/2.3/ (h if h>1 else 3.4))
def grass(area,n,seed=2,s=1.0,avoid=None):
    r=np.random.RandomState(seed);o=[q for q in load('grass_medium_01').values() if q.type=='MESH' and q.name.split('.')[0].endswith('LOD1') and 'geo' not in q.name and any(k in q.name for k in('mid','large','small','tall'))];
    for i in range(n):
        x,y=area[0]+(area[1]-area[0])*r.rand(),area[2]+(area[3]-area[2])*r.rand()
        if avoid and avoid(x,y): continue
        link('gr',o[r.randint(len(o))].data,(x,y,-.02),r.rand()*6.3,s*(1.0+1.1*r.rand()))
def grass_check(): print({k:len(v.data.polygons) for k,v in load('grass_medium_01').items() if v.type=='MESH'})
class Cast:
    """one kind of person; .mesh(pose,gun) refreshes a reusable mesh in place"""
    def __init__(s,kind,wet=0): s.kind=kind;s.m=build(kind);s.mt=mats.palette(kind,wet);s.g=musket(bay=kind in('sepoy','british'));s.i=0
    def full(s,p):
        pose,g=p;V=skin(s.m,pose)
        if g is None: return V,s.m.F,s.m.M
        W=place(s.g,*g);return np.vstack([V,W]),np.vstack([s.m.F,np.where(s.g.F>=0,s.g.F+len(V),-1)]),np.concatenate([s.m.M,s.g.M])
    def new(s,p): s.i+=1;V,F,M=s.full(p);return to_mesh(f'{s.kind}{s.i}',V,F,M,s.mt)
    def upd(s,me,p): V,_,_=s.full(p);me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.update()
def deci(me,ratio):
    o=link('tmp',me);d=o.modifiers.new('d','DECIMATE');d.ratio=ratio;dg=bpy.context.evaluated_depsgraph_get();r=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return r
def merge(parts,mats_):
    V=[];F=[];M=[];n=0;k=0
    for v,f,m in parts: V.append(v);F.append(np.where(f>=0,f+n,-1));M.append(m);n+=len(v)
    return np.vstack(V),np.vstack(F),np.concatenate(M)
HP=None
def horsemats(coat=(.09,.035,.014),cl=(.30,.02,.03),vary=False,wet=0,sock=True):
    v=[(.09,.035,.014),(.03,.014,.008),(.17,.08,.03),(.35,.32,.28),(.06,.025,.012)] if vary else None
    c=mats.pbr('coat',coat,.55,noise=.3,bump=.1,vary=v,wet=wet);return [c,mats.pbr('mane',(.008,.006,.005),.5,noise=0),mats.pbr('cl',cl,.8,bump=.3),mats.pbr('sock',(.5,.47,.42),.6) if sock else c,mats.pbr('lea',(.10,.04,.015),.45),mats.pbr('go',(.75,.47,.12),.35,1)]
def rider(c,lo=None,arms=None,by=0,gun=None):
    legs={f'leg.{s}':((g*.37,-.12,.60),(g*.5,-1,.3)) for s,g in(('L',1),('R',-1))};loc=curl(curl(dict(lo or {}),'L',60),'R',60)
    ik={**legs,**(arms or {'arm.L':((.07,-.40,1.60),(.8,.6,-.6)),'arm.R':((-.12,-.36,1.60),(-.8,.6,-.6))})}
    return skin(c.m,fk(loc,ik,(0,0,.60+by),None,{'L':((-.3,-1,0),(-.6,0,-.8)),'R':((.3,-1,0),(.6,0,-.8))} if not arms else {'L':((-.3,-1,0),(-.6,0,-.8))}))
SPEAR=None
def spear():
    m=Mesh();V,F=tube([(0,0,0),(2.5,0,0)],.013,6);m.add(V,F,np.zeros((len(V),1)),WOOD);V,F=tube([(2.5,0,0),(2.56,0,0),(2.80,0,0)],[.016,.03,.002],6);m.add(V,F,np.zeros((len(V),1)),METAL);return m.done()
def cavalry(n=3,wet=0,ratio=.10,spears=True,pose=None):
    """decimated horse+rider meshes in idle poses"""
    h=hh.load();c=Cast('nawab',wet);HM=horsemats(vary=True,sock=False,wet=wet*.15);out=[];sp=spear()
    for i in range(n):
        v,_,_=hh.hpose(h,hh.idle(i*1.7,i) if pose is None else pose(i))
        arms={'arm.L':((.07,-.40,1.60),(.8,.6,-.6)),'arm.R':((-.30,-.30,1.62),(-.8,.6,-.6))};r=rider(c,{'head':rot('z',12*math.sin(i*2))},arms if spears else None)
        P=[(v,h.F,h.M),(r,c.m.F,c.m.M+6)]
        if spears: P.append((place(sp,(-.33,-.38,.85),(-.06,-.05,1),(0,-1,0)),sp.F,sp.M+6))
        out.append(deci(to_mesh('cav',*merge(P,None),HM+c.mt),ratio))
    return out
def fieldgun():
    e=bpy.data.objects.new('gun',None);bpy.context.scene.collection.objects.link(e);b=load('cannon_01',['cannon_01_barrel'])['cannon_01_barrel'];wd=mats.pbr('gwood',(.10,.045,.02),.6,bump=.4,scale=40);ir=mats.pbr('giron',(.05,.05,.055),.45,1)
    b2=link('barrel',b.data,(0,0,.98));b2.parent=e
    def add(V,F,m,loc=(0,0,0)): q=link('gp',to_mesh('gp',V,F,np.zeros(len(F)),[m]),loc);q.parent=e;return q
    for sx in(-1,1):
        t=np.linspace(0,2*PI,37);c=np.array([sx*.62,-.05,.68]);add(*tube(np.stack([0*t+c[0],c[1]+.63*np.cos(t),c[2]+.63*np.sin(t)],1),.045,8),wd);add(*tube(np.stack([0*t+c[0],c[1]+.675*np.cos(t),c[2]+.675*np.sin(t)],1),.02,6),ir);add(*tube([c-[.13,0,0],c+[.13,0,0]],[.10,.085],14),wd)
        for k in range(12): a=k*PI/6;add(*tube([c+[0,.06*math.cos(a),.06*math.sin(a)],c+[0,.61*math.cos(a),.61*math.sin(a)]],[.032,.022],6),wd)
        add(*boxm((sx*.20,.15,.86),(.08,1.1,.26)),wd)
        q=add(*boxm((0,0,0),(.09,2.0,.2)),wd,(sx*.17,1.45,.45));q.rotation_euler=(math.radians(-21),0,0)
    add(*tube([(-.6,-.05,.68),(.6,-.05,.68)],.05,10),ir);return e
def puffmat():
    ims=[]
    for k in range(3):
        n=128;r=np.random.RandomState(k);y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j];f=np.zeros((n,n))
        for o,a in((4,1),(8,.55),(16,.3),(32,.16)):
            g=r.rand(o+1,o+1);yy,xx=np.mgrid[0:o:n*1j,0:o:n*1j];i,j=np.minimum(yy.astype(int),o-1),np.minimum(xx.astype(int),o-1);u,v=yy-i,xx-j;u=u*u*(3-2*u);v=v*v*(3-2*v);f+=a*((g[i,j]*(1-u)+g[i+1,j]*u)*(1-v)+(g[i,j+1]*(1-u)+g[i+1,j+1]*u)*v)
        f/=2.01;al=np.clip((1-np.hypot(x,y))*1.5,0,1)*np.clip((f-.28)*2.6,0,1);sh=.55+.45*np.clip(f*.8+.35*y+.25,0,1);im=bpy.data.images.new(f'puff{k}',n,n,alpha=True,float_buffer=True);im.pixels.foreach_set(np.stack([sh,sh,sh,al],-1).astype(np.float32).ravel());im.pack();ims.append(im)
    out=[]
    for im in ims:
        m=bpy.data.materials.new('puff');m.use_nodes=True;nt=m.node_tree;L=nt.links.new;N_=nt.nodes.new;nt.nodes.remove(nt.nodes['Principled BSDF']);t=N_('ShaderNodeTexImage');t.image=im;oi=N_('ShaderNodeObjectInfo');a=N_('ShaderNodeMath');a.operation='MULTIPLY';L(t.outputs[1],a.inputs[0]);L(oi.outputs['Alpha'],a.inputs[1])
        em=N_('ShaderNodeEmission');mx=N_('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;L(t.outputs[0],mx.inputs[6]);L(oi.outputs['Color'],mx.inputs[7]);L(mx.outputs[2],em.inputs[0]);tr=N_('ShaderNodeBsdfTransparent');ms=N_('ShaderNodeMixShader');L(a.outputs[0],ms.inputs[0]);L(tr.outputs[0],ms.inputs[1]);L(em.outputs[0],ms.inputs[2]);L(ms.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]);out.append(m)
    return out
class Puffs:
    """camera-facing smoke: spawn(t0,pos,vel,size,life,colour)"""
    def __init__(s):
        s.m=puffmat();s.L=[];s.me=[]
        for m in s.m: me=to_mesh('pf',np.array([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0.]]),np.array([[0,1,2,3]]),np.zeros(1),[m]);uv=me.uv_layers.new();[setattr(uv.data[i],'uv',c) for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)])];s.me.append(me)
    def spawn(s,t0,pos,vel,size,life,col=(.6,.6,.6),a=.8,grow=2.5):
        o=link('pf',s.me[len(s.L)%3]);o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;s.L.append((o,t0,np.array(pos,float),np.array(vel,float),size,life,col,a,grow,len(s.L)*2.4))
    def step(s,t):
        q=bpy.context.scene.camera.rotation_euler.to_quaternion()
        for o,t0,p,v,sz,li,c,a,g,ph in s.L:
            u=(t-t0)/li;o.hide_render=not 0<=u<1
            if o.hide_render: continue
            o.location=p+v*li*(1-math.exp(-3*u))/3*1.0;o.scale=(sz*(1+g*(1-math.exp(-3*u))),)*3;o.rotation_euler=(q@mathutils.Quaternion((0,0,1),ph+.3*u)).to_euler();o.color=(*c,a*min(1,u*18)*(1-u)**1.2)
def flashmat():
    m=bpy.data.materials.new('puff_flash');m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(0,0,0,1);p.inputs['Emission Color'].default_value=(1,.55,.18,1);p.inputs['Emission Strength'].default_value=18;return m
def flash_mesh(): V,F=tube([(0,0,0),(0,-.15,0),(0,-.45,0),(0,-.8,0)],[.02,.12,.09,.005],8);return to_mesh('flash',V,F,np.zeros(len(F)),[flashmat()])
def cheer(t,ph):
    a=.5+.5*math.sin(2*PI*1.1*t+ph);legs,root=stance((.12,-.08),(-.13,.1),.02);loc=curl(curl({'spine2':rot('z',-8*a)@rot('x',-3-4*a),'head':rot('x',-8*a)},'L',50),'R',70)
    g=np.array([-.27,-.20,1.52+.30*a]);d=nrm((-.15,-.12,1));b=g-d*.62
    return fk(loc,{**legs,'arm.R':(g+np.array([-.02,.05,-.06]),(-1,.3,-.4)),'arm.L':((.30,-.16,1.0),(.9,.6,-.3))},root,None,{'R':((.3,-.4,.8),(.8,-.3,-.1))}),(b,d,(0,-1,0))
