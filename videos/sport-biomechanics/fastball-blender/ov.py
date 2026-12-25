import json,math,numpy as np,shots
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; F='/usr/share/fonts/opentype/inter/'; _f={}
def ft(s,n='Inter-ExtraBold.otf'):
    if (s,n) not in _f: _f[s,n]=ImageFont.truetype(F+n,s)
    return _f[s,n]
OR,GR,RD,BL,WH=(255,98,31),(134,255,166),(255,104,104),(120,190,255),(255,255,255); PAN=(10,16,20,228)
FIX={'mile':'mile','4':'4'}
words=json.load(open('work/words.json')); caps=[]; cur=[]
def flush():
    global cur
    if cur: caps.append([' '.join(w[0] for w in cur).strip(',.?').lower().replace(' i ',' I '),cur[0][1],cur[-1][2]]); cur=[]
for i,w in enumerate(words):
    if cur and (len(cur)>=3 or sum(len(x[0])+1 for x in cur)+len(w[0])>15 or w[1]-cur[-1][2]>.25 or cur[-1][0][-1] in ',.?'): flush()
    cur.append(w)
flush()
for a,b in zip(caps,caps[1:]): a[2]=b[1] if b[1]-a[2]<.45 else a[2]+.15
ez=lambda k:1-(1-min(1,max(0,k)))**3
hp=(17.1448,-.6889,2.0309); con=(.36,-1.19,.87)
def ball(f):
    u=min(1,max(0,(f-39)/62.5)); return [hp[i]+(con[i]-hp[i])*u+(4*.21*u*(1-u) if i==2 else 0) for i in range(3)]
def proj(n,t,p):
    c=np.asarray(shots.S[n]['cam'](t),float); o=c[:3]; fw=c[3:6]-o; fw/=np.linalg.norm(fw); r=np.cross(fw,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,fw); d=np.array(p)-o; k=c[6]/36*H/(d@fw); return W/2+(d@r)*k,H/2-(d@u)*k
class L:
    def __init__(s): s.im=Image.new('RGBA',(W,H),(0,0,0,0)); s.d=ImageDraw.Draw(s.im)
def layer(dst,k,fn):
    if k<=0: return
    l=L(); fn(l.d)
    if k<1: l.im.putalpha(l.im.getchannel('A').point(lambda v:int(v*k)))
    dst.alpha_composite(l.im)
def card(im,t,t0,sm,big,col,y=1440):
    k=ez((t-t0)/.25)
    def fn(d):
        w=max(d.textlength(big,font=ft(60)),d.textlength(sm,font=ft(27,'Inter-SemiBold.otf')))/2+46; yy=y+int((1-k)*40)
        d.rounded_rectangle((W/2-w,yy,W/2+w,yy+154),16,fill=PAN); d.rectangle((W/2-w,yy+10,W/2-w+7,yy+144),fill=col)
        d.text((W/2,yy+39),sm,font=ft(27,'Inter-SemiBold.otf'),fill=(225,230,235),anchor='mm'); d.text((W/2,yy+99),big,font=ft(60),fill=col,anchor='mm')
    layer(im,k,fn)
def chip(im,t,t0,x,y,s,col=WH,sz=38):
    k=ez((t-t0)/.18)
    def fn(d):
        w=d.textlength(s,font=ft(sz))/2+26; h=sz*.5+17; d.rounded_rectangle((x-w,y-h,x+w,y+h),h,fill=PAN,outline=(*col,255),width=3); d.text((x,y),s,font=ft(sz),fill=col,anchor='mm')
    layer(im,k,fn)
def bars(im,t,t0,ms,hi=None,title=None,y=1400):
    k=ez((t-t0)/.25)
    def fn(d):
        d.rounded_rectangle((70,y,1010,y+230),20,fill=PAN); d.text((100,y+38),title or 'TIME SINCE RELEASE',font=ft(28,'Inter-SemiBold.otf'),fill=(215,222,228),anchor='lm')
        d.text((980,y+38),f'{int(round(ms))} ms',font=ft(40),fill=OR if ms>=412 else WH,anchor='rm'); X=lambda m:100+880*m/413
        for a,b,c,n,v in((0,100,BL,'SEE','≈ 0.10 s'),(100,213,OR,'DECIDE','≈ 0.11 s'),(213,413,GR,'SWING','≈ 0.20 s')):
            d.rounded_rectangle((X(a)+3,y+76,X(b)-3,y+150),9,fill=(40,48,56,255)); e=min(ms,b); dim=hi and n!=hi; al=95 if dim else 255
            if e>a+3: d.rounded_rectangle((X(a)+3,y+76,X(e)-3,y+150),9,fill=(*c,al))
            if ms>=b-1: d.text(((X(a)+X(b))/2,y+113),v,font=ft(32),fill=(10,14,18,al),anchor='mm')
            if ms>=a: d.text(((X(a)+X(b))/2,y+188),n,font=ft(32),fill=(*c,al),anchor='mm')
    layer(im,k,fn)
def eye(im,t,t0,y=1400):
    k=ez((t-t0)/.25)
    def fn(d):
        d.rounded_rectangle((70,y,1010,y+230),20,fill=PAN); d.text((W/2,y+40),'≈ 0.1 s TO PROCESS',font=ft(38),fill=OR,anchor='mm'); cy=y+128
        d.ellipse((170,cy-42,320,cy+42),outline=WH,width=5); d.ellipse((215,cy-30,275,cy+30),fill=BL); d.ellipse((233,cy-12,257,cy+12),fill=(10,16,20))
        for i in range(20): d.line((345+i*20,cy,355+i*20,cy),fill=(170,180,190),width=4)
        u=((t-t0)*.55)%1; x=345+400*u; d.ellipse((x-13,cy-13,x+13,cy+13),fill=OR)
        P=(255,150,170); g=ez(1-abs(u-1)*4) if u>.75 else 0
        for bx,by,r in((800,-8,34),(836,-24,32),(874,-14,34),(890,14,28),(850,18,32),(812,20,26)): d.ellipse((bx-r,cy+by-r,bx+r,cy+by+r),fill=(int(190+60*g),int(90+60*g),int(115+55*g)),outline=P,width=4)
        d.text((245,y+200),'EYE',font=ft(28),fill=BL,anchor='mm'); d.text((848,y+200),'BRAIN',font=ft(28),fill=P,anchor='mm')
    layer(im,k,fn)
def physics(im,t):
    k=ez((t-50.35)/.25)
    def b(d): d.rounded_rectangle((W/2-190,462,W/2+190,526),14,fill=PAN); d.text((W/2,493),'THE PHYSICS',font=ft(38),fill=WH,anchor='mm'); d.line((W/2-120,524,W/2+120,524),fill=OR,width=5)
    layer(im,k,b)
    if t<62.63 and t>51.8:
        def p(d): d.rounded_rectangle((110,1395,970,1650),20,fill=PAN)
        layer(im,ez((t-51.85)/.25),p)
        for t0,s,z,c,y in((51.95,'t = d ÷ v',74,OR,1455),(53.5,'17 m ÷ 42.5 m/s ≈ 0.40 s',50,WH,1535),(59.8,'WITH AIR DRAG: ≈ 0.41 s',46,OR,1602)): layer(im,ez((t-t0)/.3),lambda d:d.text((W/2,y),s,font=ft(z),fill=c,anchor='mm'))
def arrival(im,t,y=1400):
    k=ez((t-93.6)/.25); g=min(1,max(0,(t-94.0)/2.6))*.49
    def fn(d):
        d.rounded_rectangle((70,y,1010,y+230),20,fill=PAN)
        for i,(n,v,c) in enumerate((('FASTBALL ≈ 95 mph',.413,WH),('CHANGEUP ≈ 80 mph',.49,OR))):
            yy=y+34+i*100; d.text((100,yy),n,font=ft(30),fill=(225,230,235),anchor='lm'); e=min(g,v); d.rounded_rectangle((100,yy+24,100+max(8,680*e/.49),yy+62),8,fill=c)
            if g>=v-.001: d.text((980,yy+42),f'{v:.2f} s',font=ft(42),fill=c,anchor='rm')
    layer(im,k,fn)
def overlay(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for y in range(560): d.line([(0,y),(W,y)],fill=(0,4,14,int(150*(1-y/560)**.8)))
    for y in range(1250,1920): d.line([(0,y),(W,y)],fill=(0,4,10,int(80*min(1,(y-1250)/250))))
    o=lambda y,s,z,c,w=5:d.text((W/2,y),s,font=ft(z),fill=c,anchor='mm',stroke_width=w,stroke_fill=(0,0,0,210))
    d.text((60,172),'Physics Explained',font=ft(32,'Inter-Medium.otf'),fill=(255,255,255,215),anchor='lm',stroke_width=2,stroke_fill=(0,0,0,150)); o(296,'HITTING A 95 mph FASTBALL',58,WH); o(382,'YOU HAVE 0.4 SECONDS',66,OR)
    tl=lambda n:shots.S[n]['tl'](t)
    if .9<=t<6.4:
        ms=min(413,max(0,(t-.9)/3.4*413)); card(im,t,.9,'TIME SINCE RELEASE',f'{ms:.0f} ms',OR if ms>=412 else WH)
    if 11.1<=t<19.7333:
        x,y=proj('s02',t,(7.5,-1.95,.02)); chip(im,t,13.0,x+20,y-46,'≈ 17 m',OR,46)
        if t>=15: card(im,t,15,'95 mph','≈ 42 m EVERY SECOND',OR)
    if 21.4<=t<27.5667: card(im,t,21.4,'A MAJOR-LEAGUE SWING','≈ 0.2 s',GR)
    if 27.5667<=t<33.9667:
        if t>28.6: x,y=proj('s04',t,ball(tl('s04'))); layer(im,ez((t-28.6)/.25),lambda d:d.line((x,y-62,x,y-120),fill=GR,width=4)); chip(im,t,28.6,min(x,430),y-150,'START THE SWING HERE',GR,34)
        if t>30.7: card(im,t,30.7,'BALL IS STILL','≈ 7 m AWAY',GR)
    if 33.9667<=t<43.3:
        if t<40.1: eye(im,t,34.8)
        else: bars(im,t,40.1,min(100,(t-40.1)/1.6*100),None,'THE BATTER’S TIME BUDGET')
    if 43.3<=t<50.1667:
        bars(im,t,43.2,100+min(113,max(0,(t-43.5)/2*113)),'DECIDE','THE BATTER’S TIME BUDGET')
        for t0,s,y in((46.76,'SWING OR NOT?',560),(47.8,'FASTBALL OR CURVE?',650),(49.14,'HIGH OR LOW?',740)): chip(im,t,t0,W/2,y,s,OR if t0<47 else WH,42)
    if 50.1667<=t<71.9: physics(im,t)
    if 62.6333<=t<71.9: bars(im,t,62.8,min(413,max(0,(t-62.9)/7*413)))
    if 74.4<=t<82.4:
        if t>=76:
            a=proj('s09',t,con); b=proj('s09',t,(con[0]-.42,con[1],con[2]-.012)); k=ez((t-76)/.4); layer(im,k,lambda d:d.line((a[0]+(b[0]-a[0])*.12,a[1]+(b[1]-a[1])*.12,a[0]+(b[0]-a[0])*(.12+.73*k),a[1]+(b[1]-a[1])*(.12+.73*k)),fill=RD,width=7)); chip(im,t,76.1,max(150,b[0]-10),b[1]-72,'10 ms LATE',RD,36)
            card(im,t,77.4,'10 ms LATE','= 42 cm',RD)
    if 85.86<=t<92.6667:
        card(im,t,85.86,"THEY DON'T REACT",'THEY PREDICT',GR)
        for t0,s,x in((87.3,'ARM',230),(88.1,'GRIP',480),(89.1,'SEAM SPIN',800)): chip(im,t,t0,x,1660,s,WH,36)
    if 92.6667<=t<97: arrival(im,t)
    if 97.6<=t<99.9333: card(im,t,97.6,'SWING TIMED FOR THE FASTBALL','TOO EARLY',RD)
    if 102.7<=t<110.0333:
        card(im,t,102.7,'CRICKET · 160 km/h','< 0.5 s TO THE BATTER',OR); chip(im,t,107.9,W/2,1660,'BOUNCE + SWERVE',WH,36)
    if 113<=t<116.7: card(im,t,113,'A PHYSICS PROBLEM','SOLVED IN A BLINK',OR)
    if 117.9<=t: card(im,t,117.9,'COULD YOU HIT ONE?','TELL ME IN THE COMMENTS',OR)
    for s,a,b in caps:
        if a<=t<b: o(1310,s,int(86*(.86+.14*min(1,(t-a)/.09))),WH,7)
    return im
if __name__=='__main__':
    import sys,glob
    for i,(p,t) in enumerate((q.split('@') for q in sys.argv[1:])):
        b=Image.open(p).convert('RGBA').resize((W,H),3); b.alpha_composite(overlay(float(t))); b.convert('RGB').resize((432,768)).save(f'work/ov{i}.jpg')
    print(len(caps),[c[0] for c in caps][:60])
