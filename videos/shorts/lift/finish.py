"""Soundtrack, Hindi captions/labels, final mux.  usage: finish.py NAR FRAMES WORK OUT.mp4 [prep|all]   (NAR and lines_hi.json come from align.py)"""
import sys,json,subprocess,os,math
import numpy as np
from scipy.signal import butter,sosfilt,lfilter
from scipy.io import wavfile
nar,frames,work,out=sys.argv[1:5]; what=sys.argv[5] if len(sys.argv)>5 else "all"; HERE=os.path.dirname(os.path.abspath(__file__)); os.makedirs(work,exist_ok=True)
SR=48000; LINES=json.load(open(HERE+"/lines_hi.json")); L=[q[0] for q in LINES]; DUR=round(LINES[-1][1]+.9,2); n=int(SR*DUR); T=np.arange(n)/SR; rng=np.random.default_rng(1); TAU=2*np.pi
SNAP=L[3]-.10; ALL=L[10]+.35; LOCK=L[17]+1.85; GRIP=L[19]+.45; STOP=L[20]+.45   # same event times as render.py
CUTS=(L[9]-.12,L[11]-.12,L[14]-.12,L[15]-.15,L[17]-.12,L[18]-.12,L[19]-.12,L[21]-.12,L[22]-.12)
env=lambda p: np.interp(T,*zip(*p)); sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a))))
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),x)
def noise(s,lo,hi): x=bp(rng.standard_normal(int(s*SR)+4000),lo,hi)[4000:]; return x/np.abs(x).max()
def audio():
    subprocess.run(["ffmpeg","-v","error","-y","-i",nar,"-ar",str(SR),"-ac","1","-c:a","pcm_s16le",work+"/n48.wav"],check=True); v=wavfile.read(work+"/n48.wav")[1].astype(float)/32768; vo=np.zeros(n); vo[:min(n,len(v))]=v[:n]
    m=np.zeros((n,2))
    def put(x,at,g,pan=0):
        i=max(0,int(at*SR)); x=x[:max(0,n-i)]; m[i:i+len(x),0]+=x*g*(1-pan)**.5; m[i:i+len(x),1]+=x*g*(1+pan)**.5
    N1=lambda lo,hi: np.resize(noise(DUR+1,lo,hi),n)
    def boom(at,g,dec=4.5): t=np.arange(int(1.4*SR))/SR; put(np.sin(TAU*(38*t+70*(1-np.exp(-t*16))/16))*np.exp(-t*dec),at,g); y=noise(1.4,60,2600); put(y*np.exp(-t*6),at,g*.6)
    def tone(f0,d,k): t=np.arange(int(d*SR))/SR; return np.sin(TAU*f0*t)*np.exp(-t*k)
    def clang(at,g,f0=310): put(sum(a*tone(f0*r,1.1,k) for r,a,k in((1,1,5),(2.76,.7,7),(5.4,.5,10),(8.93,.35,14))),at,g*.5); z=noise(.08,1500,12000); put(z*np.exp(-np.arange(len(z))/SR*50),at,g)
    def twang(at,g,f0=95,pan=0): t=np.arange(int(.8*SR))/SR; f=f0*(1+2.2*np.exp(-t*9)); put(np.sign(np.sin(TAU*np.cumsum(f)/SR))*.4*np.exp(-t*6)+np.sin(TAU*np.cumsum(f*3.1)/SR)*.4*np.exp(-t*9),at,g,pan); z=noise(.12,1200,14000); put(z*np.exp(-np.arange(len(z))/SR*32),at,g*1.4,pan)
    # lift hum while it is safe, wind and rail rumble while it falls
    F0,F1=SNAP+.15,L[5]-.10; B0,B1=ALL+.1,L[15]-.15; J0,J1=L[18]-.12,STOP
    fall=[(0,0),(F0,0),(F0+.6,1),(F1-.02,1),(F1,0),(B0,0),(B0+.8,1),(B1-.05,1),(B1,.0),(J0,.0),(J0+.15,.9),(J1-1.2,.9),(J1,0),(DUR,0)]; w=env(fall); wob=.75+.25*np.sin(TAU*3.1*T)
    m+=np.stack([N1(180,1400)*w*wob,N1(200,1500)*w*(1.5-wob)],1)*.17+(N1(30,120)*w*.24)[:,None]
    hum=env([(0,.8),(SNAP,.8),(SNAP+.05,0),(L[5],0),(L[7],.5),(L[10],.5),(ALL,0),(L[15]-.15,0),(L[15],.7),(L[17]-.15,.7),(L[17],0),(L[21],0),(L[21]+.3,.25),(DUR,.3)]); m+=((np.sin(TAU*58*T)+.5*np.sin(TAU*116.5*T)+.2*np.sin(TAU*233*T))*hum*.05)[:,None]
    put(tone(1046,.8,5)+.6*tone(1318,.8,5),.05,.10)
    for q in range(9): at=1.75+.09*q; z=noise(.03,1800,9000); put(z*np.exp(-np.arange(len(z))/SR*120),at,.05+.02*q,(-1)**q*.3)
    twang(SNAP,.50); boom(SNAP,.9)
    put(noise(.12,300,3000)*np.exp(-np.arange(int(.12*SR))/SR*40),F1,.35); boom(F1,.45,8)
    for i in range(4): put(tone(520-40*i,.18,16),L[8]+.40+.07*i,.09)
    put(tone(880,.6,6)+.6*tone(1318,.6,6),L[8]+.8,.09)
    for i in range(5): twang(ALL-.55+.14*i,.30,88+9*i,(-1)**i*.5)
    boom(ALL,1.05)
    for k in range(4): boom(L[11]-.05+.62*k,.26,11); boom(L[11]+.13+.62*k,.16,13)
    put(noise(.3,300,2500)*np.hanning(int(.3*SR)),L[11]+.40,.14); put(tone(196,.6,6)+.7*tone(147,.6,6),L[12],.16)
    put(tone(660,.9,4)+.5*tone(990,.9,4),L[16],.11)
    # governor ratchet speeds up, then locks
    a=L[17]-.05
    while a<LOCK-.03: z=noise(.03,1500,9000); put(z*np.exp(-np.arange(len(z))/SR*130),a,.13); a+=float(np.interp(a,[L[17],LOCK],[.13,.035]))
    fr=np.interp(T,[L[17],LOCK],[120,520]); m+=(np.sin(TAU*np.cumsum(fr)/SR)*(T<LOCK)*env([(0,0),(L[17],0),(LOCK-.2,1),(DUR,1)])*.045)[:,None]
    clang(LOCK,.55); boom(LOCK,.7,6)
    for at in(L[18]+1.45,L[18]+1.9,L[18]+2.3): clang(at,.16,420)
    # jaws bite: screech that slows with the car
    on=(T>GRIP)&(T<STOP); u=np.clip((T-GRIP)/(STOP-GRIP),0,1); f=2300-1500*u**1.5+60*np.sin(TAU*31*T); ph=TAU*np.cumsum(f)/SR; sc=(np.sin(ph)+.6*np.sin(2.02*ph)+.4*np.sin(2.97*ph))*(.6+.4*N1(20,90)); m+=((sc*.035+N1(1500,9000)*.13+N1(60,300)*.18)*on*np.minimum(1,(T-GRIP).clip(0)/.05)*(1-.5*u))[:,None]
    clang(GRIP,.35,240); boom(GRIP,.4,7); boom(STOP,1.15); clang(STOP,.5,180)
    for i in range(5): put(tone(900-120*i,.08,40),STOP+.35+.13*i,.05)
    put(tone(784,1.,4)+.7*tone(1175,1.,4),L[21]+.05,.11)
    for k in range(4): x=tone(330,.22,3)*np.sign(np.sin(TAU*330*np.arange(int(.22*SR))/SR)); put(x,L[22]+1.6+.5*k,.05)
    boom(L[22]+1.6,.45,5)
    for c in CUTS: x=noise(.5,400,6000); t=np.arange(len(x))/SR; put(x*np.exp(-((t-.27)/.1)**2),c-.27,.09)
    # low tension pulse, silent on the beats that matter
    beat=60/112; prog=[(55.,220.,261.63,329.63),(55.,220.,261.63,349.23),(48.99,196.,246.94,293.66),(51.91,207.65,246.94,329.63)]; mp=[(0,.8),(SNAP-.35,.8),(SNAP-.3,0),(SNAP+.2,1),(F1-.05,1),(F1,0),(L[7],0),(L[7]+.2,.6),(L[9],.6),(L[9]+.2,.15),(ALL,.1),(ALL+.2,1),(L[12]-.05,.8),(L[12],0),(L[13]-.05,0),(L[13],.8),(L[14],.8),(L[14]+.8,.3),(L[15],.7),(LOCK-.1,1),(LOCK,0),(LOCK+.6,0),(L[18],.9),(STOP-.1,1),(STOP,0),(L[21]-.2,0),(L[21],.7),(L[22]-.1,.7),(L[22]+.1,.9),(DUR,.9)]; mu=env(mp); mg=lambda a:float(np.interp(a,*zip(*mp)))
    for q in range(int(DUR/(beat/4))):
        at=q*beat/4; c=prog[int(at/(beat*4))%4]; g=mg(at)
        if g<.05 or at>DUR-.6: continue
        t=np.arange(int(.16*SR))/SR; put((np.sin(TAU*c[0]*2*t)+.5*np.sign(np.sin(TAU*c[0]*2*t))*.5)*np.exp(-t*16),at,.085*g)
        if q%4==0: t=np.arange(int(.3*SR))/SR; put(np.sin(TAU*(50*t+55*(1-np.exp(-t*30))/30))*np.exp(-t*10),at,.24*g)
        if q%4==2: x=noise(.05,6000,14000); put(x*np.exp(-np.arange(len(x))/SR*90),at,.04*g,.25)
        if q%8 in(0,3,6): put(tone(c[1+(q//3)%3]*2,.35,9),at,.035*g,(-1)**q*.4)
    e=np.sqrt(np.convolve(vo**2,np.ones(4800)/4800,"same")); duck=1-.64*np.clip(e/.05,0,1); k=int(.10*SR); duck=np.convolve(duck,np.ones(k)/k,"same"); bed=m*duck[:,None]*.85
    r=lambda q:20*np.log10(np.sqrt((q[e>.03]**2).mean())); print("voice over bed: %.1f dB"%(r(vo*1.2)-r(bed.mean(1)))); m=bed+vo[:,None]*1.2; m*=np.clip((DUR-T)/.35,0,1)[:,None]; m=np.tanh(m*.95); wavfile.write(work+"/mix.wav",SR,(m/np.abs(m).max()*.9*32767).astype(np.int16))
def ts(t): c=int(round(t*100)); return f"{c//360000}:{c//6000%60:02d}:{c//100%60:02d}.{c%100:02d}"
O,Cy,Wh,Re,Ye,Gr="&H2E9BFF&","&HFFC35A&","&HFFFFFF&","&H4040FF&","&H2ED9FF&","&H5AF07A&"
LAB=[(0,SNAP-.05,540,300,"रस्सी टूटी तो?",Ye,150),(SNAP,L[4]-.2,540,300,"टूट गई!",Re,170),(L[4],L[5]-.12,540,300,"बचेंगे?",Ye,170),(L[7],L[8]-.1,540,300,"5 रस्सियाँ",Cy,140),(L[8]+.7,L[9]-.15,540,300,"1 ही काफ़ी",Gr,140),(ALL,L[11]-.15,540,300,"सब टूट गईं!",Re,160),
(L[11],L[12]-.05,540,300,"कूद जाएँ?",Ye,160),(L[12],L[13]-.05,540,300,"नहीं!",Re,200),(L[13]+.6,L[14]-.15,540,300,"एक ही रफ़्तार",Wh,130),(L[14],L[15]-.2,540,300,"कौन बचाएगा?",Ye,140),(L[16],L[17]-.15,540,300,"गवर्नर",O,180),(LOCK,L[18]-.15,540,300,"लॉक!",Re,200),
(L[18]+.95,L[19]-.15,540,300,"स्टील के जबड़े",O,140),(GRIP,STOP-.05,540,300,"पकड़ लिया!",O,150),(STOP,L[21]-.15,540,300,"रुक गई!",Gr,190),(L[21]+1.3,L[22]-.15,540,300,"सुरक्षित",Gr,170),(L[22]+1.6,L[23]-.05,540,300,"ये ग़लती मत करना",Re,122),(L[23],DUR-.05,540,300,"अगला वीडियो",O,150)]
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
    open(work+"/subs.ass","w").write(o); open(HERE+"/captions_hi.srt","w").write(srt)
ass()
if what in("prep","all"): audio()
if what=="all": subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-i",frames+"/%05d.jpg","-i",work+"/mix.wav","-vf",f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={work}/subs.ass:fontsdir={HERE}/../submarine/fonts,format=yuv420p","-af","loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000","-c:v","libx264","-crf","18","-preset","medium","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",out],check=True)
