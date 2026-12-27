from scenes import *
def setup(shot,W,Hh,samples):
    dark=shot in('s4','s5','s6','s7');mats.reset(W,Hh,samples,hdr='farmland_overcast' if dark else 'belfast_open_field');mats.fast(samples,2);c=bpy.context.scene.cycles;c.transparent_max_bounces=14
    mats._c.clear();up=globals()[shot]()
    fog=(.30,.335,.37) if dark else (.62,.56,.47)
    fogify(fog,{'s1':620,'s2':130,'s3':150,'s4':75,'s5':80,'s6':130,'s7':80}[shot])
    return up
def bright(sun=3.2,l=.75): return world((.62,.56,.47),(.36,.42,.50),l,.35,(sun,(-.55,-.6,.55),(1,.86,.66),4))
def gloom(l=.95,sun=1.0): return world((.30,.335,.37),(.17,.195,.235),l,.55,(sun,(-.5,-.35,.75),(.75,.86,1),12))
def treeline(y,x0,x1,n,seed=5,dep=10): r=np.random.RandomState(seed);trees([(x0+(x1-x0)*(i+.6*r.rand())/n,y+dep*r.rand()) for i in range(n)],seed)
def marchset(c,K,ratio): return [deci(c.new(march(2*PI*k/K)),ratio) for k in range(K)]
SPEED=1.25;CYC=1.05        # m/s and seconds per full stride
def s1():
    bright();ground(size=1500);r=np.random.RandomState(1)
    trees([(x*9+r.randn()*.7,8+y*9+r.randn()*.7) for x in range(-6,7) for y in range(6)],1);treeline(150,-420,420,60,8,60)
    w=mats.pbr('river',(.06,.075,.08),.06,noise=0);t=np.linspace(-1,1,40);P=np.array([[[-88+18*math.sin(a*3)+s*17-22*a,a*330+60,.04] for s in(-1,1)] for a in t]);V,F=grid(P,False);link('river',to_mesh('river',V,F,np.zeros(len(F)),[w]))
    sp=Cast('sepoy');nw=Cast('nawab');K=8;ms=marchset(sp,2,.05);mn=marchset(nw,K,.05);cv=cavalry(3,ratio=.05);men=[];cavs=[]
    for i in range(80):
        for j in range(4): link('sp',ms[(i+j)%2],((i-39.5)*1.05,-6-j*1.6,0),0)
    for g in range(4): e=fieldgun();e.location=(-33+g*22,-15,0)
    for ring,(R0,nb) in enumerate(((78,17),(100,21),(124,25))):
        for b in range(nb):
            a=PI*(1.08+.84*b/(nb-1));c=np.array([R0*1.25*math.cos(a),R0*math.sin(a)-4]);d=np.array([-math.cos(a),-math.sin(a)]);sd=np.array([-d[1],d[0]]);cavb=(b+ring)%3==1;rz=math.atan2(d[1],d[0])+PI/2
            for i in range(13 if not cavb else 7):
                for j in range(9 if not cavb else 4):
                    s=(.95,1.25) if not cavb else (1.75,3.5);p=c+sd*(i-(6 if not cavb else 3))*s[0]-d*j*s[1]+r.randn(2)*.16
                    if cavb: cavs.append((link('cv',cv[(i+j)%3],(*p,0),rz),p,d))
                    else: men.append((link('nw',mn[0],(*p,0),rz+r.randn()*.06),p,d,r.randint(K)))
            if not cavb and b%2==0:
                f=mats.pbr('flag',((.35,.03,.02),(.05,.17,.07),(.55,.35,.06))[b%3],.8);V,F=tube([(0,0,0),(0,0,6)],.05,6);link('pole',to_mesh('pole',V,F,np.zeros(len(F)),[nw.mt[WOOD]]),(*c,0));V,F=grid(np.array([[[x*2.4,.22*math.sin(x*5),6-z*1.5-.35*x*z] for z in np.linspace(0,1,5)] for x in np.linspace(0,1,12)]),False);link('flag',to_mesh('flag',V,F,np.zeros(len(F)),[f]),(*c,0),.4)
    print('men',len(men),'cav',len(cavs))
    def up(t,T):
        for o,p,d,k in men: q=p+d*SPEED*t;o.location=(*q,0);o.data=mn[int(t/CYC*K+k*.13)%K]
        u=t/T;e=sm(.12+.88*u) if u<1 else 1;cam(lerp((-34,-190,34),(4,-121,9.5),e),lerp((0,-30,0),(0,-10,3.0),e),34)
    return up
def s2():
    bright(3.6);ground();treeline(9,-60,60,22,3,16);treeline(30,-90,90,26,4,20);grass((-14,14,-15,8),1260,3,1.0)
    kinds=[Cast('sepoy'),Cast('british')];V=4;ms=[[c.new(march(.0)) for _ in range(V)] for c in kinds];L=[];r=np.random.RandomState(2)
    for j in range(5):
        for i in range(13):
            b=0 if j or i not in(5,) else 0;L.append((link('m',ms[0][(i*3+j)%V],(0,0,0),r.randn()*.03,.97+.06*r.rand()),(i-6)*.92+r.randn()*.03,j*1.55+r.randn()*.05))
    off=[(link('of',ms[1][0]),-2.35,-2.1),(link('of2',ms[1][1]),3.5,-1.6)]
    def up(t,T):
        y=-2.2-SPEED*t
        for a,c in enumerate(kinds):
            for v in range(V): c.upd(ms[a][v],march(2*PI*t/CYC+(v-1.5)*.16))
        for o,x,dy in L+off: o.location=(x,y+dy+ (2.2),0)
        u=t/T;cam((lerp(-3.4,2.0,sm(u)),y-3.6-.6*u,lerp(.85,1.45,u)),(lerp(-.4,.35,u),y+2.0,1.12),32)
    return up
def s3():
    bright(3.0);ground();treeline(70,-120,120,30,3,20);grass((-10,10,-9,4),780,3,1.0);c=Cast('nawab');K=12;ch=[deci(c.new(cheer(k/K/1.1,0)),.16) for k in range(K)];cv=cavalry(3,ratio=.10);r=np.random.RandomState(6);L=[];V=5;hero=[c.new(cheer(0,v)) for v in range(V)]
    for j in range(26):
        for i in range(34):
            p=((i-16.5)*1.0+r.randn()*.13+(j%2)*.5,j*1.25+r.randn()*.13)
            if j<2: link('h',hero[(i*2+j*3)%V],(*p,0),r.randn()*.12,.95+.09*r.rand())
            else: L.append((link('c',ch[0],(*p,0),r.randn()*.15,.95+.1*r.rand()),r.randint(K)))
    for i in range(30):
        for j in range(4): link('cv',cv[(i+j)%3],((i-14.5)*2.1,36+j*4.2,0),r.randn()*.06)
    for g in(-1,1): e=fieldgun();e.location=(g*4.6,-3.2,0)
    for i in range(7):
        x=(i-3)*5+r.randn();y=8+6*(i%3);f=mats.pbr('flag',((.35,.03,.02),(.05,.17,.07),(.55,.35,.06))[i%3],.8);V_,F=tube([(0,0,0),(0,0,4.6)],.03,6);link('pole',to_mesh('pole',V_,F,np.zeros(len(F)),[c.mt[WOOD]]),(x,y,0));V_,F=grid(np.array([[[a*1.7,.0,4.6-z*1.1-.25*a*z] for z in np.linspace(0,1,5)] for a in np.linspace(0,1,14)]),False);me=to_mesh('flag',V_,F,np.zeros(len(F)),[f]);link('flag',me,(x,y,0),.3);L.append((me,V_.copy(),i))
    def up(t,T):
        for v in range(V): c.upd(hero[v],cheer(t,v*1.25))
        for q in L:
            if len(q)==3: P=q[1].copy();P[:,1]=.20*q[1][:,0]*np.sin(q[1][:,0]*4-t*9+q[2]);q[0].vertices.foreach_set('co',P.astype(np.float32).ravel());q[0].update()
            else: q[0].data=ch[int(t*1.1*K+q[1])%K]
        u=sm(t/T);cam(lerp((-3.0,-6.2,1.5),(2.2,-8.6,5.2),u),lerp((-.5,4,1.5),(0,14,1.2),u),30)
    return up
def drape(gx,gy):
    b=lambda x0,y0,rx,ry,h:h*np.exp(-(np.abs((gx-x0)/rx)**4+np.abs((gy-y0)/ry)**4))
    return np.maximum.reduce([b(0,0,.34,1.35,1.22),b(-1.45,.55,.62,.55,1.02),b(-1.45,-.45,.55,.5,1.0),b(-.75,.1,.95,.9,.62),0*gx+.03])
def s4():
    gloom();ground(.95);treeline(8,-50,50,20,3,14);grass((-9,9,-7,7),660,3,.9,lambda x,y:abs(x)<3 and abs(y)<2.6);e=fieldgun();bs=load('wooden_barrels_01',['wooden_barrels_01_barrel01','wooden_barrels_01_barrel02']);bl=list(bs.values())
    for i,(x,y) in enumerate(((-1.55,.62),(-1.05,.4),(-1.45,-.35))): link('br',bl[i%2].data,(x,y,0),i*1.3)
    nx,ny=70,64;X,Y=np.meshgrid(np.linspace(-2.35,.85,nx),np.linspace(0,1,ny));tm=mats.pbr('tarp',(.22,.17,.095),.55,bump=.5,scale=120,noise=.35,wet=.5);V,F=grid(np.stack([X,Y,X*0],-1),False);me=to_mesh('tarp',V,F,np.zeros(len(F)),[tm]);so=link('tarp',me).modifiers.new('s','SOLIDIFY');so.thickness=.012
    A=[Cast('british',1),Cast('sepoy',1)];M=[A[0].new(march(0,False)),A[1].new(march(0,False)),A[0].new(ready())];O=[link('p',M[0]),link('p',M[1])]
    bg=[deci(A[1].new(ready(k-1)),.2) for k in range(3)];r=np.random.RandomState(4)
    for i in range(16):
        for j in range(2): link('b',bg[(i+j)%3],((i-7.5)*.95+r.randn()*.05,4.6+j*1.4,0),r.randn()*.08)
    def up(t,T):
        u=sm((t-.15)/(T*.70));edge=lerp(1.5,-1.75,u);bk=1.75;Yw=bk+(edge-bk)*Y;d=drape(X,Yw);k=np.clip((Yw-edge)/.75,0,1);k=k*k*(3-2*k);lift=(1-u)**.5*.95+.0
        hand=1.0*(1-sm((u-.86)/.14));sag=hand*(1-.18*np.sin(PI*(X+2.35)/3.2));Z=np.maximum(d*k+(1-k)*np.maximum(sag,.03),d*(Yw>edge+.0)*.98)+.03
        for _ in range(3): Z[1:-1,1:-1]=.25*(Z[:-2,1:-1]+Z[2:,1:-1]+Z[1:-1,:-2]+Z[1:-1,2:])
        Z+=.022*np.sin(X*9+Yw*4+t*7)*(1-.5*u)+.012*np.sin(X*21-t*11)*(1-k);me.vertices.foreach_set('co',np.stack([X,Yw,Z],-1).astype(np.float32).ravel());me.update()
        for i,x in enumerate((-2.42,.95)):
            ph=2*PI*t*1.05+i*2;mv=1-sm((u-.9)/.1);legs=16*math.sin(ph)*mv;cr=sm((u-.82)/.18);loc=curl(curl({'spine1':rot('x',10+22*cr),'spine2':rot('x',10+14*cr),'head':rot('x',4)@rot('z',(18,-18)[i])},'L',80),'R',80)
            for sd,s_ in(('L',1),('R',-1)): loc[f'thigh.{sd}']=rot('x',-14-34*cr+legs*s_);loc[f'shin.{sd}']=rot('x',22+58*cr+14*mv*max(0,s_*math.sin(ph+1)));loc[f'foot.{sd}']=rot('x',-8-24*cr)
            hz_=max(hand*1.0,.16);z=-.05-.30*cr;rz=PI*0
            ik={'arm.L':((.13,-.44,hz_+.06),(.8,.5,-.4)),'arm.R':((-.13,-.44,hz_+.06),(-.8,.5,-.4))}
            A[i].upd(M[i],(fk(loc,ik,(0,0,z),None,{'L':((-.2,-1,-.3),(0,-.2,1)),'R':((.2,-1,-.3),(0,-.2,1))}),None));O[i].location=(x+(.18,-.18)[i],edge-.42,0);O[i].rotation_euler=(0,0,PI+(-.25,.25)[i])
        v=t/T;cam(lerp((-4.6,-5.4,2.3),(-3.0,-5.0,1.75),sm(v)),lerp((-.6,.1,.75),(-.6,-.1,.75),v),34)
    return up
def s5():
    gloom(.9,.9);ground(1.0);treeline(45,-70,70,24,6,20);grass((-9,9,-6,8),720,5,.9,lambda x,y:abs(x)<2 and abs(y)<2.4);e=fieldgun();e.rotation_euler=(0,0,.0);c=Cast('gunner',1);n=Cast('nawab',1);g=c.new((cheer(0,0)[0],None));o=link('g',g,(-.95,1.15,0),1.65);h=n.new(ready());ho=link('h',h,(1.35,1.75,0),-.5)
    st=to_mesh('lin',*[(lambda V,F:(V,F,np.zeros(len(F))))(*tube([(0,0,0),(1.0,0,0)],.013,8))][0],[n.mt[WOOD]]);so=link('lin',st);em=bpy.data.materials.new('puff_ember');em.use_nodes=True;p=em.node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(1,.3,.05,1);p.inputs['Emission Strength'].default_value=7;eb=link('emb',to_mesh('e',*(lambda V,F:(V,F,np.zeros(len(F))))(*tube([(-.02,0,0),(0,0,0),(.03,0,0)],[.008,.018,.004],8)),[em]))
    bg=[deci(n.new(ready(k-1)),.2) for k in range(3)];bw=[]
    r=np.random.RandomState(4)
    for i in range(22):
        for j in range(3): link('b',bg[(i+j)%3],((i-10.5)*1.05+r.randn()*.1,6.0+j*1.5+r.randn()*.1,0),r.randn()*.2)
    e2=fieldgun();e2.location=(5.0,2.2,0);pf=Puffs();vent=np.array([0,.42,1.17])
    for i in range(20): pf.spawn(1.15+i*.045,vent+np.array([.02*r.randn(),0,.02]),(.32*r.randn(),.12+.15*r.randn(),.55+.6*r.rand()),.03,.9+.5*r.rand(),(.60,.62,.64),.30,5)
    for i in range(8): pf.spawn(2.75+i*.05,vent,(.2*r.randn(),.1,.45),.025,.7,(.6,.62,.64),.25,4)
    R=np.array([[math.cos(1.65),-math.sin(1.65),0],[math.sin(1.65),math.cos(1.65),0],[0,0,1]]);base=np.array([-.95,1.15,0])
    def up(t,T):
        dip=sm((t-.35)/.6)*(1-sm((t-1.75)/.35))+sm((t-2.25)/.4)*(1-sm((t-3.2)/.4));look=sm((t-3.25)/.5);wob=.012*math.sin(t*17)*dip
        tip=lerp((-.25,.55,1.75),vent+np.array([0,0,.03]),dip)+wob;lh=(tip-base)@R;hand=np.array([-.16,-.42,1.22-.12*dip+.0]);hand=lerp(hand,(-.24,-.30,.98),look);d=nrm(lh-hand);tipl=hand+d*.95 
        legs,root=stance((.13,-.22),(-.13,.16),.05);loc=curl(curl({'spine1':rot('x',10*dip),'spine2':rot('x',8+10*dip-14*look),'head':rot('x',10*dip-24*look)@rot('z',10*math.sin(t*1.3))},'L',55-35*look),'R',75)
        c.upd(g,(fk(loc,{**legs,'arm.R':(hand-d*.07,(-1,.4,-.7)),'arm.L':(lerp((.24,-.32,1.18),(.34,-.30,1.22),look),(.9,.4,-.6))},root,None,{'R':(d,(.6,0,-.6)),'L':((.2,-1,.2),(0,0,1))}),None))
        a=R@hand+base;dw=R@d;so.location=a-dw*.12;so.rotation_euler=mathutils.Vector(dw).to_track_quat('X','Z').to_euler();eb.location=a+dw*.88;eb.rotation_euler=so.rotation_euler;p.inputs['Emission Strength'].default_value=7*(1-.93*sm((t-1.1)/.5))
        n.upd(h,ready(math.sin(t*1.2)*.8-look*1.2));u=t/T;cam(lerp((2.6,-2.3,2.25),(1.75,-1.55,2.12),sm(u)),lerp((-.1,.75,1.08),(-.25,.85,1.22),sm(u)),36);pf.step(t)
    return up
def s6():
    gloom(1.0,1.2);ground(.8);trees([(x*9,78+y*9) for x in range(-7,8) for y in range(3)],1);treeline(120,-220,220,40,8,40);grass((-13,13,-9,16),900,3,1.0);r=np.random.RandomState(9);h=hh.load();c=Cast('nawab',1);HM=horsemats(vary=True,sock=False,wet=.15);sp=spear();NV=5
    def hr(t,i): v,_,_=hh.hpose(h,hh.idle(t,i));a={'arm.L':((.07,-.40,1.60),(.8,.6,-.6)),'arm.R':((-.30,-.30,1.62),(-.8,.6,-.6))};q=rider(c,{'head':rot('z',10*math.sin(t*.8+i*2))},a);return merge([(v,h.F,h.M),(q,c.m.F,c.m.M+6),(place(sp,(-.33,-.38,.85),(-.06+.01*math.sin(t+i),-.05,1),(0,-1,0)),sp.F,sp.M+6)],None)
    H_=[to_mesh('hr',*hr(0,i),HM+c.mt) for i in range(NV)];cv=[deci(to_mesh('q',*hr(i*1.3,i),HM+c.mt),.12) for i in range(3)]
    for i in range(15):
        x=(i-7)*1.95+r.randn()*.15;link('hr',H_[i%NV],(x,r.randn()*.3,0),PI+r.randn()*.06)
        for j in range(1,3): link('cv',cv[(i+j)%3],(x*1.0+r.randn()*.2,4.3*j+r.randn()*.3,0),PI+r.randn()*.08)
    s=Cast('sepoy',1);am=deci(s.new(aim()),.08);K=8;run=[deci(c.new(march(2*PI*k/K,True,38)),.08) for k in range(K)];fl=flash_mesh();FL=[];pf=Puffs();RN=[]
    for i in range(56):                                   # Company line firing toward the fleeing centre
        for j in range(2): link('s',am,(-20+i*1.0,54+j*1.5,0),0)
        for vol in(.55,2.55):
            t0=vol+i*.006+.12*r.rand();f=link('f',fl,(-20+i*1.0-.13,54-1.75,1.4));f.scale=(1.5,)*3;FL.append((f,t0))
            if i%2==0: pf.spawn(t0,(-20+i,54-2.4,1.5),(.9*r.randn()+.8,-3.5,.5),.9,4.2,(.66,.68,.70),.9,2.8)
    for i in range(120): p=np.array([-20+56*r.rand(),27+15*r.rand()]);RN.append((link('r',run[0],(*p,0),0),p,np.array([.35*r.randn()+.5,-1])*(2.6+1.0*r.rand()),r.randint(K),1.0*r.rand()))
    lt=bpy.data.lights.new('fl','POINT');lt.color=(1,.6,.25);lt.shadow_soft_size=5;lo=bpy.data.objects.new('fl',lt);bpy.context.scene.collection.objects.link(lo);lo.location=(8,49,3)
    def up(t,T):
        for i in range(NV): H_[i].vertices.foreach_set('co',hr(t,i)[0].astype(np.float32).ravel());H_[i].update()
        for f,t0 in FL: f.hide_render=not 0<=t-t0<.09
        for o,p,v,k,t0 in RN:
            q=p+v*max(0,t-.3-t0*.5);o.location=(*q,0);o.rotation_euler=(0,0,math.atan2(v[1],v[0])+PI/2);o.data=run[int(t*1.7*K+k)%K]
        lt.energy=9000*max(math.exp(-max(0,t-v)*9)*(t>=v) for v in(.55,2.55));u=sm(t/T);cam(lerp((-4.6,-7.4,2.9),(1.2,-6.4,3.5),u),lerp((0,20,2.1),(3.5,30,1.9),u),32);pf.step(t)
    return up
def s7():
    gloom(1.0,1.6);ground(.8);treeline(55,-70,70,24,6,20);grass((-8,8,-6,9),600,5,.9);r=np.random.RandomState(3);h=hh.load();c=Cast('mirjafar',.6);HM=horsemats((.30,.27,.24),(.04,.14,.09),wet=.12);n=Cast('gunner',1);cv=cavalry(3,1,.16)
    for i in range(16):
        for j in range(3): link('cv',cv[(i+j)%3],((i-7.5)*2.0+r.randn()*.2,4.6+j*4+r.randn()*.3,0),r.randn()*.08)
    def mj(t,T):
        turn=sm((t-2.6)/1.1);d=hh.idle(t,1);v,R,P=hh.hpose(h,d);lo={'head':rot('z',-34*(1-turn)*sm((t-.5)/.6)+38*turn)@rot('x',9*(1-turn)*sm((t-.5)/.6)-2*turn),'spine2':rot('z',-7*(1-turn)+8*turn),'spine1':rot('x',1.5*math.sin(t*1.6))};return merge([(v,h.F,h.M),(rider(c,lo),c.m.F,c.m.M+6)],None)
    me=to_mesh('mj',*mj(0,1),HM+c.mt);link('mj',me,(0,0,0),0);m2=n.new(march(0,False));o=link('msg',m2)
    def up(t,T):
        me.vertices.foreach_set('co',mj(t,T)[0].astype(np.float32).ravel());me.update()
        a=sm(t/1.0);pos=lerp((-2.9,-1.9,0),(-1.18,-.78,0),min(1,t/1.0) if t<1 else 1);rz=lerp(.0,0,0);g=sm((t-.95)/.4);ph=2*PI*t*1.5
        if t<1.0: ps=march(ph,False,36);yaw=PI*.62
        else:
            b=math.sin(2*PI*.95*(t-1));dn=sm((t-4.2)/.9);legs,root=stance((.13,-.16),(-.12,.12),.05+.03*b*(1-dn));lo=curl(curl({'spine2':rot('x',-6+5*b*(1-dn)+16*dn),'head':rot('x',-20+3*b+38*dn)},'L',18),'R',18)
            hr=lerp((-.20,-.44,1.42+.10*b),(-.30,-.10,.92),dn);hl=lerp((.22,-.44,1.40-.07*b),(.30,-.10,.92),dn);ps=(fk(lo,{**legs,'arm.R':(hr,(-1,.5,-.8)),'arm.L':(hl,(1,.5,-.8))},root,None,{'R':(lerp((.1,-.7,.7),(0,-.1,-1),dn),lerp((.2,.4,1),(1,0,0),dn)),'L':(lerp((-.1,-.7,.7),(0,-.1,-1),dn),lerp((-.2,.4,1),(-1,0,0),dn))}),None);yaw=PI*.72
        n.upd(m2,ps);o.location=pos;o.rotation_euler=(0,0,yaw)
        u=sm((t-.3)/(T-.6));cam(lerp((1.1,-4.7,1.75),(1.0,-2.15,2.32),u),lerp((-.35,-.3,1.62),(.0,-.15,2.22),u),lerp(32,44,u))
    return up
if __name__=='__main__':
    a=sys.argv;shot=a[1];W,Hh,S_=int(a[2]),int(a[3]),int(a[4]);S_=S_ if shot in('s4','s7') else min(S_,4);out=a[5];st,step=int(a[6]),int(a[7]);th=int(a[8]) if len(a)>8 else 0;os.makedirs(out,exist_ok=True);up=setup(shot,W,Hh,S_);n=N[shot];r=bpy.context.scene.render
    if th: r.threads_mode='FIXED';r.threads=th
    for f in range(st,n,step):
        p=f'{out}/{shot}_{f:04d}.jpg'
        if os.path.exists(p): continue
        up(f/FPS,n/FPS);mats.render(p[:-4]+'.tmp.jpg');os.rename(p[:-4]+'.tmp.jpg',p)
