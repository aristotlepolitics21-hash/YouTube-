import bpy,env,os,json,math,sys,numpy as np
from mathutils import Vector as V,Matrix
import scene as S
rng=np.random.default_rng(9)
env.init(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('work/final.blend')); sc=bpy.context.scene; root=sc.collection
def coll(n):
    c=bpy.data.collections.new(n); root.children.link(c); return c
def move(o,c):
    for k in list(o.users_collection): k.objects.unlink(o)
    c.objects.link(o)
cols={n:coll(n) for n in('ENVA','ENVB','BATTER','PITCHER','BOWLER','CRICKET','BALLS','MARKS')}
for o in list(sc.objects):
    n=o.name.split('.')[0]
    if n in('wall','crowd','stand','lamps'): move(o,cols['ENVA'])
    elif n in('grass','dirt','q','plate'): move(o,cols['CRICKET'] if 0 else cols['ENVB'])
    elif n in('ball','seam','Sphere'): move(o,cols['BALLS']); 
    elif o.type not in('CAMERA','LIGHT'): move(o,cols['BATTER'])
print('SUN',[o.name for o in cols['BALLS'].objects])
for fn,c in(('pitcher','PITCHER'),('bowler','BOWLER')):
    with bpy.data.libraries.load(os.path.abspath(f'work/{fn}.blend')) as (a,b): b.objects=[n for n in a.objects if n.startswith('P_') or n=='PITCH_ROOT']
    for o in b.objects:
        if o is None: continue
        if o.type in('LIGHT','CAMERA'): continue
        cols[c].objects.link(o)
        if o.name.startswith('PITCH_ROOT'): o.name=c+'_ROOT'; o.rotation_euler=(0,0,-math.pi/2); o.location=(18.57,-1.1,.25) if c=='PITCHER' else (18.9,-1.0,0)
bpy.context.view_layer.update()
def new(name,v,f,m,c,sm=False): o=S.mesh(name,v,f,m,sm); move(o,cols[c]); return o
M=bpy.data.materials; dirt=M['dirt']; chalk=M['chalk']
# diamond: home->first runs toward (+x,-y); basepaths, infield arc, mound
def disc(cx,cy,r,z,m,c,seg=64,dome=0):
    v=[(cx,cy,z+dome)]; f=[]; R=4
    for j in range(1,R+1):
        for i in range(seg): a=2*math.pi*i/seg; k=j/R; v.append((cx+r*k*math.cos(a),cy+r*k*math.sin(a),z+dome*(1-k*k)))
    f=[(0,1+i,1+(i+1)%seg) for i in range(seg)]+[(1+j*seg+i,1+(j+1)*seg+i,1+(j+1)*seg+(i+1)%seg,1+j*seg+(i+1)%seg) for j in range(R-1) for i in range(seg)]
    return new('disc',v,f,m,c,True)
H=V((.13,-1.31,0))
disc(18.57,-1.1,2.75,-.008,dirt,'ENVB',64,.262)
rub=S.mat('rubber',(.8,.8,.8),.5); new('rubber',[(18.5,-1.4,.262),(18.65,-1.4,.262),(18.65,-.8,.262),(18.5,-.8,.262)],[(0,1,2,3)],rub,'ENVB')
arc=[];seg=60
for i in range(seg+1):
    a=math.radians(-62+124*i/seg); c=V((18.57,-1.1,0)); arc+=[c+V((19*math.cos(a),19*math.sin(a),-.009)),c+V((28.9*math.cos(a),28.9*math.sin(a),-.009))]
new('infield',arc,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(seg)],dirt,'ENVB')
for s in(1,-1):
    d=V((math.cos(math.radians(45)),s*math.sin(math.radians(45)),0)); n=V((-d.y,d.x,0))
    new('path',[H+d*3.5-n*.9+V((0,0,-.010)),H+d*30-n*.9+V((0,0,-.010)),H+d*30+n*.9+V((0,0,-.010)),H+d*3.5+n*.9+V((0,0,-.010))],[(0,1,2,3)],dirt,'ENVB')
    new('foul',[H+d*1.6-n*.05+V((0,0,.007)),H+d*95-n*.05+V((0,0,.007)),H+d*95+n*.05+V((0,0,.007)),H+d*1.6+n*.05+V((0,0,.007))],[(0,1,2,3)],chalk,'ENVB')
g=bpy.data.objects['grass']; 
for v,k in zip(g.data.vertices,((-150,-150),(200,-150),(200,150),(-150,150))): v.co=(*k,-.02)
# full bowl
C=V((38,0,0)); RX,RY=70,66; seg=140
def P(a,ex,z): return C+V(((RX+ex)*math.cos(a),(RY+ex)*math.sin(a),z))
wl=M['wall']; st=M['stand']
v=[]; 
for i in range(seg): a=2*math.pi*i/seg; v+=[P(a,0,-.05),P(a,0,2.6)]
new('bwall',v,[(2*i,(2*i+2)%(2*seg),(2*i+3)%(2*seg),2*i+1) for i in range(seg)],wl,'ENVB')
prof=((1,2.0),(19,11),(19.5,14.5),(38,26),(39,29)); v=[]
for i in range(seg): a=2*math.pi*i/seg; v+=[P(a,e,z) for e,z in prof]
K=len(prof); new('bstand',v,[(K*i+j,K*((i+1)%seg)+j,K*((i+1)%seg)+j+1,K*i+j+1) for i in range(seg) for j in range(K-1)],st,'ENVB')
pal=np.array([(.75,.75,.78),(.07,.12,.35),(.7,.17,.03),(.05,.05,.07),(.35,.38,.45),(.5,.08,.07),(.12,.22,.5)]); sk=np.array([(.5,.27,.17),(.3,.15,.09),(.62,.38,.27)])
v=[];f=[];cl=[]
for tier,(e0,z0,rows) in enumerate(((1.5,2.4,19),(20.5,15.2,18))):
    for r in range(rows):
        e=e0+r*.95; z=z0+r*(.475 if tier==0 else .6); n=int(2*math.pi*(68+e)/1.0); aa=np.arange(n)*2*math.pi/n+rng.normal(0,.002,n)
        for a in aa[rng.random(n)>.14]:
            p=P(a,e,z); ax=V((-math.sin(a),math.cos(a),0))
            for w,h,dz,c in((.36,.62,0,pal[rng.integers(7)]*rng.uniform(.55,1.1)),(.17,.32,.62,sk[rng.integers(3)])):
                i=len(v); q=p+V((0,0,dz)); v+=[q-ax*w,q+ax*w,q+ax*w+V((0,0,h)),q-ax*w+V((0,0,h))]; f.append((i,i+1,i+2,i+3)); cl+=[(*c,1)]*4
o=new('bcrowd',v,f,M['crowd'],'ENVB'); at=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.array(cl,np.float32).ravel())
v=[];f=[]
for k in range(12):
    a=2*math.pi*k/12+.12; c=P(a,40,38); ax=V((-math.sin(a),math.cos(a),0))
    for i in range(8):
        for j in range(4):
            p=c+ax*(i-3.5)*1.7+V((0,0,j*1.7)); b=len(v); v+=[p+ax*.62*math.cos(m*math.pi/4)+V((0,0,.62*math.sin(m*math.pi/4))) for m in range(8)]; f.append(tuple(range(b,b+8)))
new('blamps',v,f,M['lamp'],'ENVB')
# crowd / field light so distant areas read
for x,y,e in((38,-45,26000),(38,45,26000),(75,0,22000),(-15,0,9000)): S.light((x,y,34),(30,0,0),e,14,(.86,.93,1)); bpy.context.scene.collection.objects[-1].name='FIELD'
S.light((14.5,-4.2,4.5),(18,-1.1,1.4),420,1.8,(1,.92,.82)); S.light((21,2.5,4.5),(18,-1.1,1.5),500,1.2,(.7,.83,1)); S.light((21,-4,4),(18,-1.1,1.5),260,1,(.75,.86,1))
# ---- ball path
REL,CTF=39,101.5; sball=bpy.data.objects.get('Sphere') or [o for o in cols['BALLS'].objects if o.type=='MESH'][0]
hand=lambda n,r:{int(q[0]):r@V(q[1:]) for q in json.load(open(f'work/hand_{n}.json'))}
def rootM(n): return bpy.data.objects[n].matrix_world.copy()
hp=hand('pitch',rootM('PITCHER_ROOT')); hb=hand('bowl',rootM('BOWLER_ROOT')); con=S.ballpos(S.CT); con=V(con)
print('REL',hp[REL],'dist to plate',(hp[REL]-V((.35,-1.1,hp[REL].z))).length, 'bowl',hb[REL])
def path(u,p0=None): p0=p0 or hp[REL]; q=p0.lerp(con,u); q.z+=4*.21*u*(1-u); return q
def key(o,fn,a=-75,b=165,spin=9.):
    o.animation_data_clear(); o.rotation_mode='XYZ'
    for f in range(a,b+1):
        o.location=fn(f); o.rotation_euler=(.35,-max(0,f-REL)/30*spin,.4); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    ac=o.animation_data.action
def main(f): return hp[f] if f<=REL else (path((f-REL)/(CTF-REL)) if f<=CTF else V(S.ballpos((f-1)/30)))
key(sball,main); sball.name='BALL'
seam=[o for o in cols['BALLS'].objects if o.type=='CURVE'][0]
def dup(name,m=None,c='BALLS'):
    a=sball.copy(); a.data=sball.data.copy(); a.name=name; a.animation_data_clear(); cols[c].objects.link(a); s=seam.copy(); s.data=seam.data.copy(); s.parent=a; s.name=name+'_seam'; cols[c].objects.link(s)
    if m: a.data.materials.clear(); a.data.materials.append(m)
    return a
# changeup: same release, 0.49 s instead of 0.413 s
och=S.mat('chg',(.95,.36,.10),.45); ch=dup('CHANGE',och); key(ch,lambda f: hp[f] if f<=REL else path(min(1.0,(f-REL)/(CTF-REL)*.413/.49)),spin=7)
gm=S.mat('ghost',(1,.12,.06),.4,Alpha=.55,Emission_Strength=.6); gm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.15,.08,1)
gh=dup('GHOST',gm); gh.location=con+V((-.42,0,-.012)); gh.rotation_euler=(.35,-1.2,.4)
# cricket ball bounces ~6 m before the batter
rd=S.mat('cricketball',(.33,.012,.015),.28); cb=dup('CBALL',rd,'CRICKET'); tb=V((6.2,-1.02,.037)); te=V((-.4,-.86,.95))
def cp(f):
    if f<=REL: return hb[f]
    u=(f-REL)/(CTF-REL); k=.68
    if u<=k: w=u/k; p=hb[REL].lerp(tb,w); p.z=hb[REL].z+(tb.z-hb[REL].z)*(.55*w+.45*w*w); return p
    w=(u-k)/(1-k); p=tb.lerp(te,min(w,1.6)); p.z=tb.z+(te.z-tb.z)*min(w,1.6)*(1.25-.25*w); return p
key(cb,cp)
pit=S.mat('pitchstrip',(.52,.42,.27),.95); S.bumps(pit,[(5,.4,.02),(90,.5,.004)])
new('strip',[(-1.6,-2.55,.012),(21,-2.55,.012),(21,.5,.012),(-1.6,.5,.012)],[(0,1,2,3)],pit,'CRICKET')
cg=bpy.data.objects['grass'].copy(); cg.data=cg.data.copy(); cg.name='cgrass'; cg.location.z=.011; cols['CRICKET'].objects.link(cg)
for x in(17.7,16.5): new('crease',[(x,-2.6,.016),(x+.06,-2.6,.016),(x+.06,.55,.016),(x,.55,.016)],[(0,1,2,3)],chalk,'CRICKET')
wd=M['bat']
for i in(-1,0,1):
    o=S.lathe('stump',[(0,.019),(.69,.019),(.711,.012),(.712,.001)],wd,20); o.location=(17.75,-1.55+i*.095-.0,0); move(o,cols['CRICKET'])
# ---- 3D graphics on the field
def glow(n,col,s): m=S.mat(n,col,.5,Emission_Strength=s); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(*col,1); return m
og=glow('mk_o',(1,.22,.02),3.5); gg=glow('mk_g',(.15,1,.3),2.2)
def bar(n,x0,x1,y,z,w,m): return new(n,[(x0,y-w,z),(x1,y-w,z),(x1,y+w,z),(x0,y+w,z)],[(0,1,2,3)],m,'MARKS')
R=hp[REL]; bar('MK17',.35,17.35,-1.95,.02,.045,og); 
for x in(.35,17.35): new('MK17',[(x-.05,-2.4,.02),(x+.05,-2.4,.02),(x+.05,-1.5,.02),(x-.05,-1.5,.02)],[(0,1,2,3)],og,'MARKS')
b7=path(1-7/(hp[REL].x-con.x)); 
for i in range(18): x=.5+i*(b7.x-.7)/18; bar('MK7',x,x+.22,-1.6,.02,.05,gg)
print('F7',REL+(1-7/(hp[REL].x-con.x))*(CTF-REL))
sc.frame_start=-75
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('work/master.blend'))
