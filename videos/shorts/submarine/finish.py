"""Soundtrack (synthesised), captions and labels, final mux.  usage: finish.py NARRATION.wav FRAMES_DIR WORK OUT.mp4 [audio|ass|all]"""
import sys,json,subprocess,os
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
nar,frames,work,out=sys.argv[1:5]; what=sys.argv[5] if len(sys.argv)>5 else "all"; HERE=os.path.dirname(os.path.abspath(__file__)); HI=os.environ.get("LANG_CODE")=="hi"
SR=48000; DUR=61.5; n=int(SR*DUR); rng=np.random.default_rng(1); CUTS=[5.2,7.75,15.2,21.6,27.5,35.4,37.4,41.2,46.7,54.9,57.8]
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),x)
def noise(s,lo,hi): x=bp(rng.standard_normal(int(s*SR)+4000),lo,hi)[4000:]; return x/np.abs(x).max()
T=np.arange(n)/SR; env=lambda pts: np.interp(T,*zip(*pts))
def audio():
    m=np.zeros((n,2))
    def put(x,at,g,pan=0):
        i=int(at*SR); x=x[:n-i]; m[i:i+len(x),0]+=x*g*(1-pan)**.5; m[i:i+len(x),1]+=x*g*(1+pan)**.5
    # beds: sea surface, underwater rumble
    surf=[(0,1),(5.1,1),(5.3,0),(57.7,0),(57.9,1),(DUR,.8)]; sw=.65+.35*np.sin(T*1.5)
    for c in(0,1): m[:,c]+=noise(DUR,250,3500)[:n]*env(surf)*sw*.10+noise(DUR,35,170)[:n]*(1-env(surf))*.16
    # music: slow minor pads with a pulse that drives from the dive onward
    roots=[55,55,43.65,49]; bar=3.84
    for b in range(int(DUR/bar)+1):
        t=np.arange(int(bar*1.25*SR))/SR; e=np.minimum(1,t/.8)*np.minimum(1,(bar*1.25-t)/.9); x=0
        for k,r in((1,1),(2,.6),(3,.45),(2.4 if roots[b%4]==55 else 2.52,.35),(4,.2)): x=x+r*(np.sin(2*np.pi*roots[b%4]*k*t)+np.sin(2*np.pi*roots[b%4]*k*1.004*t+1))
        put(x*np.clip(e,0,1),b*bar,.022)
        for q in range(8):
            at=b*bar+q*bar/8
            if at<21.6 or 45.9<at<49.1 or at>59.3: continue
            t=np.arange(int(.35*SR))/SR; f=roots[b%4]*(2 if q%4!=3 else 3); put(np.sin(2*np.pi*f*t+1.5*np.sin(2*np.pi*f*2*t)*np.exp(-t*14))*np.exp(-t*9),at,.055 if q%2==0 else .035,(-1)**q*.3)
            if q%4==0: put(np.sin(2*np.pi*(45*t+5*(1-np.exp(-t*30))))*np.exp(-t*11),at,.17)
    for c in CUTS:
        x=noise(.55,300,5000); t=np.arange(len(x))/SR; put(x*np.exp(-((t-.3)/.11)**2),c-.3,.10)
    def ping(at,g=.12):
        t=np.arange(int(2.2*SR))/SR
        for d in(0,.33,.66): put(np.sin(2*np.pi*1150*t)*np.exp(-t*3.2)*np.minimum(1,t*200),at+d,g*(.35**(d/.33)),(-1)**int(d*3)*.4)
    ping(7.9,.09); ping(41.3)
    def bubbles(a,b,rate,g):
        for at in np.arange(a,b,1/rate):
            at+=rng.random()/rate; f=rng.uniform(280,1100); d=rng.uniform(.03,.10); t=np.arange(int(d*SR))/SR; put(np.sin(2*np.pi*(f*t+f*3*t*t))*np.sin(np.pi*t/d)**2,at,g*rng.uniform(.3,1),rng.uniform(-.7,.7))
    bubbles(5.3,7.6,40,.06); bubbles(22.6,27.4,60,.07); bubbles(35.6,37.3,35,.05); bubbles(49.3,54.6,60,.06); bubbles(55,57.8,45,.07)
    def hiss(a,b,lo,hi,g,att=.08): x=noise(b-a,lo,hi); t=np.arange(len(x))/SR; put(x*np.minimum(1,t/att)*np.minimum(1,(b-a-t)/.5),a,g)
    def clunk(at,g=.35):
        t=np.arange(int(.5*SR))/SR; put((np.sin(2*np.pi*92*t)+.5*np.sin(2*np.pi*233*t)+.3*np.sin(2*np.pi*611*t))*np.exp(-t*13),at,g); put(noise(.05,800,5000),at,g*.4)
    clunk(8.7,.18); clunk(22.55); hiss(22.6,25.0,1200,9000,.13); hiss(23.4,27.4,90,900,.24,.8); clunk(48.2,.4); hiss(49.1,54.3,900,8000,.17,.05); hiss(49.8,54.6,80,700,.24,.4)
    t=np.arange(int(1.9*SR))/SR; put(np.sin(2*np.pi*48*t)*(.5+.5*np.sin(2*np.pi*(5*t+2*t*t)))*.9,35.45,.20)
    for at,f in((43.5,170),(44.6,130),(45.8,105)):  # hull groans
        t=np.arange(int(1.1*SR))/SR; ph=2*np.pi*np.cumsum(f*(1-.25*t)+9*np.sin(t*23))/SR; put(sum(np.sin(ph*k)/k for k in(1,2,3,5))*np.sin(np.pi*t/1.1)**2,at,.13)
    x=noise(2.9,60,1400); t=np.arange(len(x))/SR; put(x*(t/2.9)**2.2,54.95,.35)
    def splash(at,g,d): x=noise(d,120,6500); t=np.arange(len(x))/SR; put(x*np.minimum(1,t/.03)*np.exp(-t*3.2/d*1.4),at,g)
    splash(58.15,.40,2.2); splash(60.25,.60,1.25); t=np.arange(int(1.0*SR))/SR
    for at in(58.15,60.3): put(np.sin(2*np.pi*(38*t+6*(1-np.exp(-t*12))))*np.exp(-t*4),at,.5)
    sr,v=wavfile.read(nar48); v=v.astype(float)/32768; v=np.pad(v,(0,max(0,n-len(v))))[:n]
    e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same")); duck=1-.55*np.clip(e/.05,0,1); k=int(.12*SR); duck=np.convolve(duck,np.ones(k)/k,"same")
    m=m*duck[:,None]*.85+v[:,None]*1.15; m*=np.clip((DUR-T)/.35,0,1)[:,None]; m=np.tanh(m*.95)
    wavfile.write(work+"/mix.wav",SR,(m/np.abs(m).max()*.9*32767).astype(np.int16))
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
LAB=[(1.2,5.1,540,330,"7,000 TONS","W"),(10.3,12.4,540,1210,"BALLAST TANKS","C"),(12.5,15.1,540,1210,"FULL OF AIR","C"),(17.3,19.0,540,1400,"OPEN HOLES","O"),(19.6,21.5,540,300,"TRAPPED AIR","C"),
 (22.7,24.2,540,1090,"","O"),(25.0,27.0,540,300,"SEAWATER IN","O"),(28.8,35.3,0,0,"WEIGHT","O"),(30.4,35.3,0,0,"BUOYANCY","C"),(37.9,39.4,540,330,"DIVE PLANES","W"),(45.0,46.6,540,480,"300 TONS PER m²","O"),
 (48.2,49.1,540,330,"VENTS SHUT","O"),(49.6,51.6,540,330,"COMPRESSED AIR","W"),(52.0,54.3,540,330,"WATER OUT","O")]
HIN={"7,000 TONS":"7,000 टन","BALLAST TANKS":"बैलास्ट टैंक","FULL OF AIR":"हवा से भरे","OPEN HOLES":"खुले छेद","TRAPPED AIR":"फँसी हुई हवा","SEAWATER IN":"पानी अंदर","WEIGHT":"वज़न","BUOYANCY":"उछाल बल","DIVE PLANES":"डाइव प्लेन","300 TONS PER m²":"300 टन प्रति वर्ग मीटर","VENTS SHUT":"वेंट बंद","COMPRESSED AIR":"दबी हुई हवा","WATER OUT":"पानी बाहर"}
if HI: LAB=[(19.0,b,*q) if q[2]=="TRAPPED AIR" else (17.0,18.5,*q) if q[2]=="OPEN HOLES" else (a,b,*q) for a,b,*q in LAB]
XY={"WEIGHT":(690,1290),"BUOYANCY":(460,440)}
def ass():
    w=json.load(open(HERE+"/words"+("_hi" if HI else "")+".json")); W=[]
    for a,b,t in w:
        if t.startswith(",") and W: W[-1]=[W[-1][0],b,W[-1][2]+t]
        else: W.append([a,b,t])
    cues=[];cur=[]
    for i,x in enumerate(W):
        cur.append(x); L=len(" ".join(q[2] for q in cur)); nx=W[i+1] if i+1<len(W) else None
        if nx is None or x[2][-1] in ".,?।" or len(cur)==3 or L+len(nx[2])>18: cues.append(cur);cur=[]
    COL={"W":"&HFFFFFF&","C":"&HFFE36B&","O":"&H2E9BFF&"}
    o="[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Inter Display,104,&H00FFFFFF,&H00100800,&H80000000,-1,1,6,2,5,40,40,0,1\nStyle: L,Inter Display,90,&H00FFFFFF,&H00100800,&H80000000,-1,1,5,2,5,40,40,0,1\n[Events]\nFormat: Layer,Start,End,Style,Text\n"
    srt=""; 
    for i,c in enumerate(cues):
        end=min(c[-1][1]+.35,cues[i+1][0][0] if i+1<len(cues) else 61.2); srt+=f"{i+1}\n{ts(c[0][0]).replace('.',',')}0 --> {ts(end).replace('.',',')}0\n{' '.join(q[2] for q in c)}\n\n"
        for j,x in enumerate(c):
            e=c[j+1][0] if j+1<len(c) else end; tx=" ".join(("{\\c&H2ED9FF&}"+q[2]+"{\\c&HFFFFFF&}") if k==j else q[2] for k,q in enumerate(c)); pop="{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}" if j==0 else ""
            o+=f"Dialogue: 0,{ts(x[0])},{ts(e)},C,{{\\pos(540,1560)}}{pop}{tx}\n"
    for a,b,x,y,t,c in LAB:
        if not t: continue
        x,y=XY.get(t,(x,y)); o+=f"Dialogue: 1,{ts(a)},{ts(b)},L,{{\\pos({x},{y})\\c{COL[c]}\\fad(80,120)\\fscx70\\fscy70\\t(0,140,\\fscx100\\fscy100)}}{HIN[t] if HI else t}\n"
    for k in range(26):  # depth counter
        a=41.35+k*.055; d=round(300*(k/25)**.8); o+=f"Dialogue: 1,{ts(a)},{ts(a+.055 if k<25 else 46.6)},L,{{\\pos(540,340)\\fs120}}{d} {"मीटर" if HI else "m"}\n"
    if HI: o=o.replace("Inter Display","Mukta ExtraBold").replace("ExtraBold,104","ExtraBold,124").replace("ExtraBold,90","ExtraBold,112").replace(",-1,1,6,",",0,1,6,").replace(",-1,1,5,",",0,1,5,")
    open(work+"/subs.ass","w").write(o); open(HERE+"/captions"+("_hi" if HI else "")+".srt","w").write(srt)
nar48=work+"/nar48.wav"; subprocess.run(["ffmpeg","-v","error","-y","-i",nar,"-ar",str(SR),"-ac","1","-c:a","pcm_s16le",nar48],check=True)
if what in("audio","all"): audio()
ass()
if what=="all":
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-i",frames+"/%05d.jpg","-i",work+"/mix.wav","-vf",f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={work}/subs.ass:fontsdir={HERE}/fonts,format=yuv420p","-af","loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000","-c:v","libx264","-crf","17","-preset","medium","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",out],check=True)
