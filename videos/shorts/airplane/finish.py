"""Voice placement, soundtrack, Hindi captions/labels, final mux.  usage: finish.py NAR.wav WORDS.json FRAMES WORK OUT.mp4 [prep|all]
NAR.wav is the trimmed take; a 0.3 s lead-in and a 1.6 s hole for the take-off roar are inserted here."""
import sys,json,subprocess,os
import numpy as np
from scipy.signal import butter,sosfilt,lfilter
from scipy.io import wavfile
nar,wj,frames,work,out=sys.argv[1:6]; what=sys.argv[6] if len(sys.argv)>6 else "all"; HERE=os.path.dirname(os.path.abspath(__file__))
SR=48000; DUR=54.4; n=int(SR*DUR); T=np.arange(n)/SR; rng=np.random.default_rng(1); SPLIT=33.05; V=lambda t:t+(.3 if t<SPLIT else 1.9)
P=[(0,2.95,"अस्सी टन का ये जहाज़ हवा में टिका कैसे रहता है?"),(2.95,5.7,"जवाब इंजन में नहीं, पंखों में छिपा है।"),(5.7,7.5,"इंजन का काम बस इतना है।"),(7.5,10.6,"हवा को पीछे फेंकना, और जहाज़ को आगे धकेलना।"),
(10.6,15.5,"जैसे-जैसे रफ़्तार बढ़ती है, पंखों के ऊपर और नीचे से तेज़ हवा गुज़रती है।"),(15.5,18.5,"पंख थोड़ा मुड़ा हुआ, और थोड़ा झुका हुआ होता है।"),(18.5,20.95,"इसलिए वो हवा को नीचे की ओर मोड़ देता है।"),(20.95,24.3,"पंख हवा को नीचे धकेलता है, और हवा पंख को ऊपर।"),(24.3,26.9,"ऊपर दबाव कम, नीचे दबाव ज़्यादा।"),
(26.9,30.4,"क़रीब ढाई सौ की रफ़्तार पर, पायलट नाक ऊपर उठाता है।"),(30.4,33.05,"और अस्सी टन, ज़मीन छोड़ देते हैं!"),(33.05,35.5,"मुड़ने के लिए जहाज़ एक तरफ़ झुकता है।"),(35.5,37.8,"एक पंख ऊपर, दूसरा नीचे।"),(37.8,39.85,"और अगर दोनों इंजन बंद हो जाएँ?"),(39.85,42.2,"तब भी जहाज़ पत्थर की तरह नहीं गिरता।"),
(42.2,43.55,"वो ग्लाइडर बन जाता है।"),(43.55,48.4,"दस किलोमीटर की ऊँचाई से, वो क़रीब डेढ़ सौ किलोमीटर दूर तक जा सकता है।"),(48.4,51.3,"क्योंकि उसे इंजन नहीं, हवा थामे रखती है।")]
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),x)
def noise(s,lo,hi): x=bp(rng.standard_normal(int(s*SR)+4000),lo,hi)[4000:]; return x/np.abs(x).max()
env=lambda p: np.interp(T,*zip(*p))
subprocess.run(["ffmpeg","-v","error","-y","-i",nar,"-ar",str(SR),"-ac","1","-c:a","pcm_s16le",work+"/n48.wav"],check=True); v=wavfile.read(work+"/n48.wav")[1].astype(float)/32768
def voice():
    o=np.zeros(n); k=int(SPLIT*SR); a,b=v[:k],v[k:]; i=int(.3*SR); o[i:i+len(a)]+=a; i=k+int(1.9*SR); b=b[:n-i]; o[i:i+len(b)]+=b; return o
def audio():
    m=np.zeros((n,2))
    def put(x,at,g,pan=0):
        i=int(at*SR); x=x[:max(0,n-i)]; m[i:i+len(x),0]+=x*g*(1-pan)**.5; m[i:i+len(x),1]+=x*g*(1+pan)**.5
    N1=lambda lo,hi: np.resize(noise(DUR+1,lo,hi),n)
    # jet: low roar + fan whine; "power" follows the picture
    pw=env([(0,.55),(3.2,.45),(6.0,.45),(6.2,.8),(11,.75),(11.15,.35),(16,.95),(16.05,.0),(27.35,.0),(27.45,.8),(32,1.0),(33.6,1.5),(35.1,.75),(35.3,.42),(39.8,.45),(39.9,.85),(40.8,.85),(41.9,.0),(DUR,.0)])
    m+=(N1(45,420)*pw*.26)[:,None]; m[:,0]+=N1(500,3800)*pw*.055; m[:,1]+=N1(500,3800)*pw*.055
    f=np.interp(T,[0,6.2,11.1,16,27.4,32,35.2,39.9,40.8,43.0,DUR],[620,700,700,980,980,1150,820,760,760,120,120]); ph=2*np.pi*np.cumsum(f)/SR; m+=((np.sin(ph)+.5*np.sin(2.01*ph)+.3*np.sin(3.02*ph))*pw*.010)[:,None]
    wind=env([(0,.6),(6,.6),(6.1,.1),(11.1,.1),(16,.6),(16.1,.30),(27.3,.30),(27.4,.4),(35,.6),(39.8,.6),(41,.5),(42.5,1),(44.3,.9),(50.5,.8),(DUR,.6)]); m+=(N1(250,1500)*wind*(.75+.25*np.sin(T*1.7))*.055)[:,None]
    def tone(f0,d,k): t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*f0*t)*np.exp(-t*k)
    def boom(at,g): t=np.arange(int(.7*SR))/SR; put(np.sin(2*np.pi*(46*t+36*(1-np.exp(-t*18))/18))*np.exp(-t*6),at,g)
    # misfire thuds as the engines stop
    for at in(40.78,41.05): boom(at,.35); x=noise(.35,80,1400); put(x*np.exp(-np.arange(len(x))/SR*14),at,.22)
    # touch of tyre rumble on the runway, and it stops at lift-off
    m+=(N1(25,110)*env([(0,0),(11.1,0),(11.3,.25),(16,.9),(16.05,0),(27.4,0),(27.5,.9),(31.9,1),(32.05,0),(DUR,0)])*.16)[:,None]
    # music: 100 bpm arpeggio in D, soft kick, pads; it drops out for lift-off and when the engines stop
    beat=.6; prog=[(146.83,220.0,293.66,369.99),(123.47,185.0,246.94,293.66),(98.0,196.0,246.94,293.66),(110.0,164.81,220.0,277.18)]
    def pluck(f,d=1.0):
        N=int(SR/f); x=np.zeros(int(d*SR)); x[:N]=rng.uniform(-1,1,N); a=np.zeros(N+2); a[0]=1; a[N]=-.498; a[N+1]=-.498; y=lfilter([1],a,x); return y/np.abs(y).max()
    pl={f:pluck(f*2) for c in prog for f in c}; mu=env([(0,.8),(26,1),(30.4,1),(31.4,.2),(33.0,.3),(35.2,1),(39.6,1),(40.5,0),(44.0,.0),(44.6,.8),(50,1),(DUR,1)])
    for q in range(int(DUR/(beat/4))):
        at=q*beat/4; c=prog[int(at/(beat*4))%4]; g=float(np.interp(at,T[::4800],mu[::4800]))
        if g<.05 or at>DUR-1: continue
        if q%2==0: put(pl[c[(0,2,1,3,2,3,1,2)[(q//2)%8]]],at,.075*g,(-1)**(q//2)*.4)
        if q%8==0: t=np.arange(int(.3*SR))/SR; put(np.sin(2*np.pi*(50*t+55*(1-np.exp(-t*30))/30))*np.exp(-t*10),at,.26*g)
        if q%4==2: x=noise(.05,6000,14000); put(x*np.exp(-np.arange(len(x))/SR*90),at,.035*g,.25)
    pad=np.zeros(n)
    for i in range(int(DUR/(beat*4))+1):
        a=int(i*beat*4*SR); b=min(n,a+int(beat*4*SR)); 
        if a>=n: break
        t=T[a:b]; e=np.minimum(1,np.minimum((t-t[0])/.25,(t[-1]-t)/.25+.02)); pad[a:b]=sum(np.sin(2*np.pi*f_*t)+.4*np.sin(2*np.pi*f_*1.003*t) for f_ in prog[i%4])*e
    m+=(pad*.011*np.maximum(mu,.25))[:,None]
    for c in(3.2,6.15,11.1,16.0,21.45,27.4,35.2,39.85,44.3,50.5): x=noise(.5,400,6000); t=np.arange(len(x))/SR; put(x*np.exp(-((t-.27)/.1)**2),c-.27,.085)
    for at in(8.2,9.5,19.65,21.7,23.3,24.75,37.4): put(tone(660,.3,14)+.5*tone(990,.3,16),at,.07)
    boom(31.98,.55); boom(24.7,.3)
    for i in range(22): put(tone(520+34*i,.06,50),46.7+i*.1,.045)
    put(tone(880,.6,7)+.6*tone(1318,.6,7),48.75,.10)
    vo=voice(); e=np.sqrt(np.convolve(vo**2,np.ones(4800)/4800,"same")); duck=1-.62*np.clip(e/.05,0,1); k=int(.10*SR); duck=np.convolve(duck,np.ones(k)/k,"same"); m=m*duck[:,None]*.85+vo[:,None]*1.2; m*=np.clip((DUR-T)/.4,0,1)[:,None]; m=np.tanh(m*.95); wavfile.write(work+"/mix.wav",SR,(m/np.abs(m).max()*.9*32767).astype(np.int16))
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
O,Cy,Wh,Re="&H2E9BFF&","&HFFE36B&","&HFFFFFF&","&H4040FF&"
Gr="&H60E040&"
LAB=[(8.25,9.45,540,420,"हवा पीछे",O),(9.6,11.0,540,420,"जहाज़ आगे",Gr),(16.25,18.6,540,330,"मुड़ा और झुका पंख",Wh),(19.7,21.4,540,330,"हवा नीचे मुड़ी",O),(21.75,23.2,540,1330,"हवा नीचे",O),(23.35,24.6,540,330,"पंख ऊपर",Gr),(24.85,27.3,540,330,"कम दबाव",Cy),(25.95,27.3,540,1330,"ज़्यादा दबाव",Wh),
(37.5,39.7,540,430,"मुड़ने वाली ताक़त",Gr),(40.95,42.6,540,330,"इंजन बंद!",Re),(44.55,45.75,540,330,"अब ये ग्लाइडर है",Wh),(45.95,47.3,540,330,"ऊँचाई: 10 km",Cy)]
def ass():
    w=json.load(open(wj)); x=v; W=[]
    for a,b,txt in P:
        s=np.where(np.abs(x[int(a*SR):int(b*SR)])>.02)[0]; e0,e1=a+s[0]/SR,a+s[-1]/SR; r=[q for q in w if a-.05<=(q[0]+q[1])/2<b]; tot=sum(len(q[2]) for q in r); cx=[0];ct=[e0];c=0
        for q in r: c+=len(q[2]); cx.append(c/tot); ct.append(min(max(q[1],e0),e1))
        ct[-1]=e1; ct=np.maximum.accumulate(ct); ws=txt.split(); L=sum(map(len,ws)); c=0
        for q in ws: s0=float(np.interp(c/L,cx,ct)); c+=len(q); off=V(a+.01)-(a+.01); W.append((s0+off,float(np.interp(c/L,cx,ct))+off,q))
    cues=[];cur=[]
    for i,q in enumerate(W):
        cur.append(q); nx=W[i+1] if i+1<len(W) else None
        if nx is None or q[2][-1] in ",।?!" or len(cur)==3 or len(" ".join(z[2] for z in cur))+len(nx[2])>18: cues.append(cur);cur=[]
    o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Mukta ExtraBold,124,&H00FFFFFF,&H00100800,&H80000000,0,1,6,2,5,40,40,0,1\nStyle: L,Mukta ExtraBold,112,&H00FFFFFF,&H00100800,&H80000000,0,1,5,2,5,40,40,0,1\n[Events]\nFormat: Layer,Start,End,Style,Text\n"; srt=""
    for i,c in enumerate(cues):
        end=min(c[-1][1]+.35,cues[i+1][0][0] if i+1<len(cues) else DUR-.4); srt+=f"{i+1}\n0{ts(c[0][0]).replace('.',',')}0 --> 0{ts(end).replace('.',',')}0\n{' '.join(z[2] for z in c)}\n\n"
        for j,q in enumerate(c):
            e=c[j+1][0] if j+1<len(c) else end; tx=" ".join("{\\c&H2ED9FF&}"+z[2]+"{\\c&HFFFFFF&}" if k==j else z[2] for k,z in enumerate(c)); o+=f"Dialogue: 0,{ts(q[0])},{ts(e)},C,{{\\pos(540,1560)}}{'{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}' if j==0 else ''}{tx}\n"
    pop="\\fad(80,120)\\fscx70\\fscy70\\t(0,140,\\fscx100\\fscy100)"
    for a,b,x_,y,t,c in LAB: o+=f"Dialogue: 1,{ts(a)},{ts(b)},L,{{\\pos({x_},{y})\\c{c}{pop}}}{t}\n"
    def temp(a,b,f,c,step=.08):
        nonlocal o; t=a; last=None; st=a
        while t<b+1e-6:
            d=f(t)
            if d!=last:
                if last is not None: o+=f"Dialogue: 1,{ts(st)},{ts(t)},L,{{\\pos(540,340)\\fs150\\c{c}}}{last} km/h\n"
                last=d; st=t
            t+=step
        o+=f"Dialogue: 1,{ts(st)},{ts(b)},L,{{\\pos(540,340)\\fs150\\c{c}}}{last} km/h\n"
    ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a)))); temp(12.0,15.9,lambda t:round(20+170*ss(11.4,16.4,t)),Wh,.05); temp(27.6,31.2,lambda t:round(190+60*ss(27.4,29.4,t)),O,.05)
    o2=o; o=""; temp(47.4,50.4,lambda t:round(150*ss(46.8,48.9,t)),O,.05); o=o2+o.replace(" km/h"," km दूर")
    open(work+"/subs.ass","w").write(o); open(HERE+"/captions_hi.srt","w").write(srt)
ass()
if what in("prep","all"): audio()
if what=="all": subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-i",frames+"/%05d.jpg","-i",work+"/mix.wav","-vf",f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={work}/subs.ass:fontsdir={HERE}/../submarine/fonts,format=yuv420p","-af","loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000","-c:v","libx264","-crf","18","-preset","medium","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",out],check=True)
