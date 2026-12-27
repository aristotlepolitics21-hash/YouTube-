import bpy,math,mathutils,time
from people import *
FOG=None
def reset(w,h,s,hdr='belfast_open_field',strength=1.0,rotz=0):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=w,h
    c=sc.cycles;c.samples=s;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transparent_max_bounces=10;c.use_adaptive_sampling=True;c.adaptive_threshold=.05;c.caustics_reflective=c.caustics_refractive=False
    r.use_persistent_data=True;r.threads_mode='AUTO';sc.view_settings.view_transform='AgX'
    try: sc.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;nt=wd.node_tree;bg=nt.nodes['Background'];e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(f'/root/pl/assets/{hdr}.hdr');mp=nt.nodes.new('ShaderNodeMapping');tc=nt.nodes.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value[2]=rotz
    nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=strength
def pbr(name,col,rough=.6,metal=0,bump=0,scale=300,vary=None,noise=.25,wet=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    L=nt.links.new;N=nt.nodes.new;rgb=N('ShaderNodeRGB');rgb.outputs[0].default_value=(*col,1);src=rgb.outputs[0]
    if vary:
        oi=N('ShaderNodeObjectInfo');cr=N('ShaderNodeValToRGB');cr.color_ramp.interpolation='CONSTANT';el=cr.color_ramp.elements
        while len(el)<len(vary): el.new(.5)
        for i,c in enumerate(vary): el[i].position=i/len(vary);el[i].color=(*c,1)
        L(oi.outputs['Random'],cr.inputs[0]);src=cr.outputs[0]
    tc=N('ShaderNodeTexCoord')
    if noise:   # grime: large soft patches darken the base
        n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=7;n.inputs['Detail'].default_value=5;L(tc.outputs['Object'],n.inputs['Vector']);mr=N('ShaderNodeMapRange');mr.inputs[1].default_value=.35;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=1-noise;mr.inputs[4].default_value=1.08;L(n.outputs[0],mr.inputs[0])
        h=N('ShaderNodeHueSaturation');L(mr.outputs[0],h.inputs['Value']);L(src,h.inputs['Color']);src=h.outputs[0]
    L(src,p.inputs['Base Color'])
    if bump:
        n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2;L(tc.outputs['Object'],n.inputs['Vector']);b=N('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.004;L(n.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
    if wet: p.inputs['Coat Weight'].default_value=wet;p.inputs['Coat Roughness'].default_value=.15
    return m
_c={}
def palette(kind,wet=0):
    key=(kind,wet)
    try:
        if key in _c: _c[key][0].name;return _c[key]
    except ReferenceError: _c.clear()
    red=(.42,.018,.018);wh=(.62,.57,.47);br=(.17,.075,.035)
    skin={'british':(.55,.30,.21),'clive':(.58,.33,.24),'officer':(.55,.30,.21),'mirjafar':(.30,.15,.08)}.get(kind,br)
    cl={'sepoy':red,'british':red,'clive':red,'officer':red,'mirjafar':(.015,.14,.075)}.get(kind)
    var=[(.60,.54,.42),(.50,.36,.16),(.62,.58,.50),(.40,.13,.05),(.55,.47,.33),(.10,.14,.22),(.58,.52,.42),(.36,.27,.12)]
    hv=[(.55,.10,.05),(.62,.58,.5),(.55,.38,.08),(.6,.55,.45),(.07,.16,.10),(.6,.56,.48)]
    hat={'sepoy':(.02,.035,.10),'british':(.012,.012,.014),'clive':(.012,.012,.014),'officer':(.012,.012,.014),'mirjafar':(.62,.55,.42)}.get(kind)
    s=pbr('skin',skin,.48,bump=.12,scale=400,noise=.12,wet=wet);s.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.12;s.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.01,.004,.002)
    r=.85-.3*wet
    P=[s,pbr('cloth',cl or (0,0,0),r,bump=.35,vary=None if cl else var,wet=wet*.3),pbr('cloth2',wh,r,bump=.35,wet=wet*.3),pbr('hat',hat or (0,0,0),r,bump=.3,vary=None if hat else hv),
       pbr('leather',(.07,.03,.015),.5,bump=.2,scale=90),pbr('hair',(.45,.43,.40) if kind=='mirjafar' else (.012,.009,.008),.6,bump=.8,scale=500,noise=0),pbr('steel',(.42,.42,.44),.33,1,noise=.4),pbr('wood',(.12,.045,.018),.42,bump=.2,scale=60),
       pbr('gold',(.8,.5,.13),.28,1,noise=.15),pbr('white',(.72,.69,.62),.6,noise=.15),pbr('dark',(.01,.007,.006),.08,noise=0),pbr('sash',(.36,.03,.04) if kind!='mirjafar' else (.55,.30,.05),r,bump=.35)]
    _c[key]=P;return P
def fast(samples=8,b=2):
    c=bpy.context.scene.cycles;c.samples=samples;c.max_bounces=b;c.diffuse_bounces=1;c.glossy_bounces=1;c.denoising_quality='FAST';c.denoising_prefilter='FAST'
def link(name,me,loc=(0,0,0),rz=0,s=1):
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(0,0,rz);o.scale=(s,)*3;return o
def floor():
    me=to_mesh('fl',np.array([[-60,-60,0],[60,-60,0],[60,60,0],[-60,60,0.]]),np.array([[0,1,2,3]]),np.zeros(1),[pbr('g',(.1,.08,.05),.9)]);link('fl',me)
def cam(p,t,lens=35):
    sc=bpy.context.scene;c=sc.camera
    if not c: d=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',d);sc.collection.objects.link(c);sc.camera=c;d.clip_end=3000
    c.location=p;c.rotation_euler=(mathutils.Vector(t)-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;return c
def render(f):
    t=time.time();r=bpy.context.scene.render;r.filepath=f if f[0]=='/' else '/root/pl/'+f;r.image_settings.file_format='JPEG' if f.endswith('jpg') else 'PNG';r.image_settings.quality=95;bpy.ops.render.render(write_still=True);print('render',f,round(time.time()-t,1),flush=True)
