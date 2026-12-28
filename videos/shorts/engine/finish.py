"""Soundtrack, Hindi captions/labels, final mux.  usage: finish.py NAR FRAMES WORK OUT.mp4 [prep|all]   (NAR and lines_hi.json come from align.py)"""
import sys,json,subprocess,os,math
import numpy as np
from scipy.signal import butter,sosfilt,lfilter
from scipy.io import wavfile
nar,frames,work,out=sys.argv[1:5]; what=sys.argv[5] if len(sys.argv)>5 else "all"; HERE=os.path.dirname(os.path.abspath(__file__)); os.makedirs(work,exist_ok=True)
SR=48000; DUR=58.4; n=int(SR*DUR); T=np.arange(n)/SR; rng=np.random.default_rng(1); BANG=25.95; LINES=json.load(open(HERE+"/lines_hi.json"))
CUTS=(4.3,6.55,10.8,12.95,14.1,18.5,22.75,27.1,29.2,33.3,38.0,44.15,46.5,48.8,53.1)
env=lambda p: np.interp(T,*zip(*p)); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a))))
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),x)
def noise(s,lo,hi): x=bp(rng.standard_normal(int(s*SR)+4000),lo,hi)[4000:]; return x/np.abs(x).max()
def audio():
    subprocess.run(["ffmpeg","-v","error","-y","-i",nar,"-ar",str(SR),"-ac","1","-c:a","pcm_s16le",work+"/n48.wav"],check=True); v=wavfile.read(work+"/n48.wav")[1].astype(float)/32768; vo=np.zeros(n); vo[:min(n,len(v))]=v[:n]
    m=np.zeros((n,2))
    def put(x,at,g,pan=0):
        i=max(0,int(at*SR)); x=x[:max(0,n-i)]; m[i:i+len(x),0]+=x*g*(1-pan)**.5; m[i:i+len(x),1]+=x*g*(1+pan)**.5
    # engine note: one exhaust pulse per firing; rate and level follow the picture
    f=np.interp(T,[0,4.3,4.31,10.7,10.8,12.9,14.1,53,54,56,DUR],[38,50,50,50,22,34,50,42,46,50,44]); lv=env([(0,.8),(4.2,1),(4.4,.0),(10.75,.0),(10.85,.7),(12.9,.8),(14.0,1),(14.15,0),(53.0,0),(53.2,.7),(57.6,.8),(DUR,.4)])
    ph=np.cumsum(f)/SR; k=np.where(np.diff(np.floor(ph))>0)[0]; imp=np.zeros(n); imp[k]=1+.25*rng.standard_normal(len(k)); d=int(.05*SR); e=np.arange(d)/SR; pop=(np.sin(TAU*92*e)*np.exp(-e*60)+.5*np.sin(TAU*190*e)*np.exp(-e*85)+.35*noise(.05,200,2600)[:d]*np.exp(-e*110)); x=np.convolve(imp,pop)[:n]; x=np.tanh(x*1.4); m+=(x*lv*.20)[:,None]
    N1=lambda lo,hi: np.resize(noise(DUR+1,lo,hi),n); m+=(N1(250,1500)*env([(0,.7),(4.25,.8),(4.35,0),(12.9,0),(13.0,1),(14.1,.6),(14.2,0),(53,0),(53.2,.6),(DUR,.6)])*.05)[:,None]
    def boom(at,g,dec=4.5): t=np.arange(int(1.4*SR))/SR; put(np.sin(TAU*(38*t+70*(1-np.exp(-t*16))/16))*np.exp(-t*dec),at,g); y=noise(1.4,60,2600); put(y*np.exp(-t*6),at,g*.6)
    def tone(f0,d,k): t=np.arange(int(d*SR))/SR; return np.sin(TAU*f0*t)*np.exp(-t*k)
    fire=N1(70,900); m+=(fire*env([(4.3,0),(4.4,1),(6.5,.7),(6.56,0),(25.95,0),(26.0,1),(27.1,.6),(29.0,.2),(29.2,0),(44.15,0),(44.2,.7),(46.4,.7),(46.5,1),(47.2,.7),(48.3,0),(DUR,0)])*.16)[:,None]
    boom(4.32,.45,6); boom(BANG,1.15); boom(46.5,.6,6); boom(27.1,.35,7)
    for i in range(3): boom(10.95+i*.62,.30,9)
    for at in np.arange(24.75,25.95,.126): z=noise(.05,2500,12000); put(z*np.exp(-np.arange(len(z))/SR*60),at,.10)
    # gas in, squeeze, gas out
    m+=(N1(500,3500)*env([(14.8,0),(15.5,1),(17.6,.9),(18.4,0),(DUR,0)])*.10+N1(250,1800)*env([(30.0,0),(30.5,1),(32.4,.9),(33.1,0),(DUR,0)])*.12+N1(900,5000)*env([(50.4,0),(51.4,.8),(52.8,.7),(53.1,0),(DUR,0)])*.05)[:,None]
    sq=(T>19.4)&(T<22.4); fr=np.interp(T,[19.4,22.4],[110,420]); m+=(np.sin(TAU*np.cumsum(fr)/SR)*sq*env([(19.4,0),(20,.4),(22.2,1),(22.4,0)])*.05)[:,None]
    m+=(N1(30,140)*env([(37.9,0),(38.2,1),(44,1),(44.2,0),(DUR,0)])*(.6+.4*np.sin(TAU*.92*T))*.18)[:,None]
    for c in CUTS: x=noise(.5,400,6000); t=np.arange(len(x))/SR; put(x*np.exp(-((t-.27)/.1)**2),c-.27,.09)
    for at in(14.25,18.65,22.9,29.35): put(tone(660,.35,12)+.5*tone(990,.35,14),at,.12)
    for i in range(16): put(tone(300+40*i,.06,50),4.55+i*.09,.05); put(tone(300+22*i,.06,50),8.6+i*.09,.05)
    put(tone(880,.7,6)+.6*tone(1318,.7,6),46.75,.10); put(tone(740,.4,9)+.6*tone(554,.4,9),36.6,.10)
    # stop-and-listen gap at "par rukiye", then a driving 104 bpm pulse
    beat=60/104; prog=[(110.,220.,261.63,329.63),(87.31,174.61,261.63,349.23),(130.81,196.,261.63,329.63),(98.,196.,246.94,293.66)]
    def pluck(f,d=1.0):
        N=int(SR/f); x=np.zeros(int(d*SR)); x[:N]=rng.uniform(-1,1,N); a=np.zeros(N+2); a[0]=1; a[N]=-.498; a[N+1]=-.498; y=lfilter([1],a,x); return y/np.abs(y).max()
    pl={f:pluck(f*2) for c in prog for f in c}; mp=[(0,.7),(4,.8),(12.3,.8),(13.9,.4),(14.3,1),(24.5,1),(25.2,.1),(26.6,.1),(27.2,1),(33.1,1),(33.4,0),(34.3,0),(34.6,.8),(44,1),(44.3,.35),(46.4,.35),(46.8,1),(55.4,1),(DUR,1)]; mu=env(mp); mg=lambda a:float(np.interp(a,*zip(*mp)))
    for q in range(int(DUR/(beat/4))):
        at=q*beat/4; c=prog[int(at/(beat*4))%4]; g=mg(at)
        if g<.05 or at>DUR-.8: continue
        if q%2==0: put(pl[c[(0,2,1,3,2,3,1,2)[(q//2)%8]]],at,.075*g,(-1)**(q//2)*.4)
        if q%4==0: t=np.arange(int(.3*SR))/SR; put(np.sin(TAU*(50*t+55*(1-np.exp(-t*30))/30))*np.exp(-t*10),at,.22*g)
        if q%4==2: x=noise(.05,6000,14000); put(x*np.exp(-np.arange(len(x))/SR*90),at,.04*g,.25)
    pad=np.zeros(n)
    for i in range(int(DUR/(beat*4))+1):
        a=int(i*beat*4*SR); b=min(n,a+int(beat*4*SR))
        if a>=n: break
        t=T[a:b]; e=np.minimum(1,np.minimum((t-t[0])/.25,(t[-1]-t)/.25+.02)); pad[a:b]=sum(np.sin(TAU*f_*t)+.4*np.sin(TAU*f_*1.003*t) for f_ in prog[i%4])*e
    m+=(pad*.012*np.maximum(mu,.2))[:,None]
    e=np.sqrt(np.convolve(vo**2,np.ones(4800)/4800,"same")); duck=1-.64*np.clip(e/.05,0,1); k=int(.10*SR); duck=np.convolve(duck,np.ones(k)/k,"same"); bed=m*duck[:,None]*.85
    r=lambda q:20*np.log10(np.sqrt((q[e>.03]**2).mean())); print("voice over bed: %.1f dB"%(r(vo*1.2)-r(bed.mean(1)))); m=bed+vo[:,None]*1.2; m*=np.clip((DUR-T)/.35,0,1)[:,None]; m=np.tanh(m*.95); wavfile.write(work+"/mix.wav",SR,(m/np.abs(m).max()*.9*32767).astype(np.int16))
TAU=2*np.pi
def ts(t): c=int(round(t*100)); return f"{c//360000}:{c//6000%60:02d}:{c//100%60:02d}.{c%100:02d}"
O,Cy,Wh,Re,Ye="&H2E9BFF&","&HFFC35A&","&HFFFFFF&","&H4040FF&","&H2ED9FF&"
LAB=[(1.95,4.2,540,330,"50 धमाके / सेकंड",O,112),(6.75,8.55,540,360,"पिस्टन",Wh,130),(12.35,12.95,540,360,"क्यों?",Ye,170),(14.2,18.4,540,215,"1. हवा अंदर",Cy,112),(16.6,18.4,270,560,"हवा + पेट्रोल",Ye,88),(18.62,22.65,540,215,"2. दबाव",Wh,112),(22.86,25.9,540,215,"3. धमाका",O,112),(23.95,25.4,790,560,"स्पार्क प्लग",Wh,92),
(27.2,29.1,540,215,"ताक़त!",O,120),(29.3,33.2,540,215,"4. गैस बाहर",Wh,112),(34.95,36.4,540,1735,"सिर्फ़ 1 में ताक़त",O,96),(36.55,37.95,540,1735,"बाक़ी 3 ?",Cy,96),(38.9,44.0,540,1735,"फ़्लाईव्हील",O,120),(45.0,46.45,540,215,"पिघलता क्यों नहीं?",Ye,104),
(49.1,50.4,540,215,"गर्मी सिलेंडर में",O,100),(50.6,53.0,540,215,"गर्मी हवा में",Cy,104),(54.0,55.8,540,250,"ताक़त पहिये तक?",Ye,104),(56.0,58.3,540,250,"अगला वीडियो",O,120)]
def ass():
    cues=[]; cur=[]
    subprocess.run(["ffmpeg","-v","error","-y","-i",nar,"-ar","16000","-ac","1",work+"/n16.wav"],check=True); x=wavfile.read(work+"/n16.wav")[1]/32768.
    for li,(a,b,txt) in enumerate(LINES):
        # words spread over the voiced part of each line, so inner pauses are skipped
        h=160; fr=np.array([np.sqrt((x[int(a*16000)+i*h:int(a*16000)+(i+1)*h]**2).mean()+1e-12) for i in range(int((b-a)*100))]); act=np.cumsum(fr>.012).astype(float); act/=act[-1]; tm=a+(np.arange(len(fr))+1)/100
        ws=txt.split(); L=sum(len(w) for w in ws); c=0; W=[]
        for w in ws: s0=float(tm[np.searchsorted(act,c/L+1e-9)]) if c else a; c+=len(w); W.append([s0,float(tm[min(len(tm)-1,np.searchsorted(act,min(1,c/L)-1e-9))]),w])
        for i,q in enumerate(W):
            cur.append(q); nx=W[i+1] if i+1<len(W) else None
            if nx is None or q[2][-1] in ",।?!" or len(cur)==3 or len(" ".join(z[2] for z in cur))+len(nx[2])>18: cues.append(cur); cur=[]
    o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Mukta ExtraBold,124,&H00FFFFFF,&H00100800,&H80000000,0,1,6,2,5,40,40,0,1\nStyle: L,Mukta ExtraBold,112,&H00FFFFFF,&H00100800,&H80000000,0,1,5,2,5,40,40,0,1\n[Events]\nFormat: Layer,Start,End,Style,Text\n"; srt=""
    for i,c in enumerate(cues):
        end=min(c[-1][1]+.35,cues[i+1][0][0] if i+1<len(cues) else DUR-.1); f=lambda t:"0"+ts(t).replace(".",",")+"0"; srt+=f"{i+1}\n{f(c[0][0])} --> {f(end)}\n{' '.join(z[2] for z in c)}\n\n"
        for j,q in enumerate(c):
            e=c[j+1][0] if j+1<len(c) else end; tx=" ".join("{\\c&H2ED9FF&}"+z[2]+"{\\c&HFFFFFF&}" if k==j else z[2] for k,z in enumerate(c)); o+=f"Dialogue: 0,{ts(q[0])},{ts(e)},C,{{\\pos(540,1560)}}{'{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}' if j==0 else ''}{tx}\n"
    pop="\\fad(80,120)\\fscx70\\fscy70\\t(0,140,\\fscx100\\fscy100)"
    for a,b,x_,y,t,c,fs in LAB: o+=f"Dialogue: 1,{ts(a)},{ts(b)},L,{{\\pos({x_},{y})\\fs{fs}\\c{c}{pop}}}{t}\n"
    def count(a,b,f,unit,c,y=330,fs=170):
        nonlocal o; t=a; last=None; st=a
        while t<b:
            d=f(t)
            if d!=last:
                if last is not None: o+=f"Dialogue: 1,{ts(st)},{ts(t)},L,{{\\pos(540,{y})\\fs{fs}\\c{c}}}{last}{unit}\n"
                last=d; st=t
            t+=.06
        o+=f"Dialogue: 1,{ts(st)},{ts(b)},L,{{\\pos(540,{y})\\fs{fs}\\c{c}}}{last}{unit}\n"
    count(4.4,6.5,lambda t:int(round(2000*sm(4.4,5.6,t),-1)),"°C",O); count(8.6,10.75,lambda t:int(round(660*sm(8.6,9.9,t),-1)),"°C",Re); count(46.6,48.75,lambda t:int(5*min(1,max(0,(t-46.6)/1.6))+.5)," ms",Ye)
    open(work+"/subs.ass","w").write(o); open(HERE+"/captions_hi.srt","w").write(srt)
ass()
if what in("prep","all"): audio()
if what=="all": subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-i",frames+"/%05d.jpg","-i",work+"/mix.wav","-vf",f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={work}/subs.ass:fontsdir={HERE}/../submarine/fonts,format=yuv420p","-af","loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000","-c:v","libx264","-crf","18","-preset","medium","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",out],check=True)
