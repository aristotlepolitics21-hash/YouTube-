"""Voice placement, soundtrack, Hindi captions/labels, final mux.  usage: finish.py NAR.wav WORDS.json FRAMES WORK OUT.mp4 [prep|all]
NAR.wav is the trimmed take; a 0.7 s lead-in and a 1.2 s hole for the whistle are inserted here."""
import sys,json,subprocess,os
import numpy as np
from scipy.signal import butter,sosfilt,lfilter
from scipy.io import wavfile
nar,wj,frames,work,out=sys.argv[1:6]; what=sys.argv[6] if len(sys.argv)>6 else "all"; HERE=os.path.dirname(os.path.abspath(__file__))
SR=48000; DUR=61.7; n=int(SR*DUR); T=np.arange(n)/SR; rng=np.random.default_rng(1); SPLIT=42.6; V=lambda t:t+(.7 if t<SPLIT else 1.9)
P=[(0,3.8,"आपकी रसोई में हर दिन, भाप की एक ताक़तवर मशीन चलती है।"),(3.8,6.95,"और इसकी सीटी का मतलब वो नहीं, जो आप सोचते हैं।"),(6.95,9.9,"खुले बर्तन में पानी सौ डिग्री पर उबल जाता है।"),(9.9,13.7,"फिर आँच कितनी भी बढ़ा लो, पानी इससे ज़्यादा गर्म नहीं होता।"),
(13.7,15.9,"प्रेशर कुकर यही नियम बदल देता है।"),(15.9,19.7,"ढक्कन में लगी रबर की रिंग, इसे पूरी तरह सील कर देती है।"),(19.7,23.1,"अब पानी भाप बनता है, पर भाप बाहर नहीं निकल पाती।"),(23.1,25.1,"अंदर दबाव बढ़ता जाता है।"),(25.1,27.6,"ये दबाव पानी को जल्दी उबलने नहीं देता।"),
(27.6,31.9,"इसलिए पानी सौ नहीं, क़रीब एक सौ बीस डिग्री तक गर्म हो जाता है।"),(31.9,36.7,"इतनी गर्मी दाल के अंदर तेज़ी से पहुँचती है, और दाल मिनटों में गल जाती है।"),(36.7,41.1,"फिर दबाव इतना बढ़ जाता है, कि भाप सीटी के वज़न को ऊपर उठा देती है।"),(41.1,42.6,"और सीटी बज उठती है!"),
(42.6,46.25,"यानी सीटी ये नहीं कहती कि खाना पक गया।"),(46.25,49.15,"वो कहती है, दबाव पूरा हो गया, अब आँच धीमी कर दो।"),(49.15,50.85,"और अगर सीटी जाम हो जाए?"),(50.85,54.6,"तब सेफ़्टी वॉल्व पिघल जाता है, और भाप को बाहर निकाल देता है।"),(54.6,57.1,"तो अगली बार सीटी बजे, तो याद रखना।"),(57.1,58.95,"ये क़ैद की हुई भाप का कमाल है।")]
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),x)
def noise(s,lo,hi): x=bp(rng.standard_normal(int(s*SR)+4000),lo,hi)[4000:]; return x/np.abs(x).max()
env=lambda p: np.interp(T,*zip(*p))
subprocess.run(["ffmpeg","-v","error","-y","-i",nar,"-ar",str(SR),"-ac","1","-c:a","pcm_s16le",work+"/n48.wav"],check=True); v=wavfile.read(work+"/n48.wav")[1].astype(float)/32768
def voice():
    o=np.zeros(n); k=int(SPLIT*SR); a,b=v[:k],v[k:]; i=int(.7*SR); o[i:i+len(a)]+=a; i=k+int(1.9*SR); b=b[:n-i]; o[i:i+len(b)]+=b; return o
def audio():
    m=np.zeros((n,2))
    def put(x,at,g,pan=0):
        i=int(at*SR); x=x[:max(0,n-i)]; m[i:i+len(x),0]+=x*g*(1-pan)**.5; m[i:i+len(x),1]+=x*g*(1+pan)**.5
    def whistle(at,d,g):
        t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/.10)*np.minimum(1,np.maximum(0,(d-t))/.35); rat=.72+.28*np.sin(2*np.pi*(17*t+.6*np.sin(5*t))); f=2350+420*np.minimum(1,t/.35)+45*np.sin(2*np.pi*7.3*t); ph=2*np.pi*np.cumsum(f)/SR
        x=(.42*np.sin(ph)+.20*np.sin(2.003*ph)+.10*np.sin(1.49*ph))*rat+.75*noise(d,1800,11000)[:len(t)]*(.8+.2*rat); put(x*e,at,g)
        for q in np.arange(0,d-.3,.061): tt=np.arange(int(.03*SR))/SR; put(np.sin(2*np.pi*rng.uniform(2600,4200)*tt)*np.exp(-tt*160),at+q+rng.random()*.02,g*.35,rng.uniform(-.4,.4))
    whistle(0,1.7,.42); whistle(40.6+.35,1.3,.13); whistle(41.95,2.5,.46); whistle(58.95,2.7,.20)
    for a,d,g in((4.5,3.1,.05),(44.6,3.7,.05),(48.3,2.1,.04)): x=noise(d,2500,10000); t=np.arange(len(x))/SR; put(x*(.55+.45*np.sin(2*np.pi*.8*t)**2)*np.minimum(1,t/.1),a,g)
    fl=noise(DUR,70,520)[:n]; m+=(fl*env([(0,.10),(7.7,.09),(11.4,.09),(12.4,.17),(14.4,.10),(32.5,.09),(32.7,.0),(37.3,0),(37.5,.03),(41.9,.10),(49.7,.11),(50.6,.02),(51,0),(56.4,0),(56.6,.05),(DUR,.05)]))[:,None]
    boil=env([(0,0),(8.2,0),(9.7,.8),(11.4,.8),(12.4,1),(14.4,1),(16.5,.45),(25.9,.5),(27.6,.06),(32.5,.06),(32.7,0),(DUR,0)]); m+=(noise(DUR,160,900)[:n]*boil*.13*(.7+.3*np.sin(T*19)*np.sin(T*7.3)))[:,None]
    for at in np.arange(8.4,27.4,.021):
        if rng.random()<np.interp(at,T[::4800],boil[::4800])*.75: d=rng.uniform(.02,.06); f=rng.uniform(250,1000); t=np.arange(int(d*SR))/SR; put(np.sin(2*np.pi*(f*t+f*4*t*t))*np.sin(np.pi*t/d)**2,at,.055*rng.uniform(.3,1),rng.uniform(-.6,.6))
    # plucked strings + tabla-like drum, 96 bpm; drops out for the whistle and the jam question
    beat=60/96; sc=[146.83,164.81,185.0,220.0,246.94,293.66,329.63,370.0]; pat=[0,3,5,4,3,2,3,1, 0,3,4,5,7,5,4,3]
    def pluck(f,d=1.1):
        N=int(SR/f); x=np.zeros(int(d*SR)); x[:N]=rng.uniform(-1,1,N); a=np.zeros(N+2); a[0]=1; a[N]=-.4975; a[N+1]=-.4975; y=lfilter([1],a,x); return y/np.abs(y).max()
    pl=[pluck(f) for f in sc]
    def tab(f,d,b): t=np.arange(int(.4*SR))/SR; return np.sin(2*np.pi*(f*t+b*(1-np.exp(-t*25))/25))*np.exp(-t*d)
    for q in range(int(DUR/(beat/2))):
        at=.0+q*beat/2
        if at<1.8 or 40.9<at<44.6 or 51.0<at<52.7 or at>60.6: continue
        put(pl[pat[q%16]],at,.105 if q%4==0 else .07,(-1)**q*.35)
        if q%8 in(0,3,6): put(tab(82,9,60),at,.24)
        if q%8 in(2,4,5,7): put(tab(310,26,20),at,.07,.2)
    for r in(73.42,110.0): t=T; m+=(np.sin(2*np.pi*r*t)*.014*env([(0,0),(3,1),(40.8,1),(41.5,0),(44.6,0),(46,1),(60,1),(DUR,0)]))[:,None]
    for c in(7.7,14.4,20.4,25.9,32.6,37.4,48.3,51.0,56.5): x=noise(.5,400,6000); t=np.arange(len(x))/SR; put(x*np.exp(-((t-.27)/.1)**2),c-.27,.085)
    def clank(at,g): t=np.arange(int(.6*SR))/SR; put(sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in((420,12),(1130,9),(2210,14),(3370,18))),at,g)
    clank(16.45,.11); t=np.arange(int(.25*SR))/SR; put(np.sin(2*np.pi*180*t)*np.exp(-t*28),17.2,.25)
    x=noise(2.0,50,260); t=np.arange(len(x))/SR; put(x*(t/2)**2,23.9,.25)
    for i in range(20): t=np.arange(int(.05*SR))/SR; put(np.sin(2*np.pi*(600+55*i)*t)*np.sin(np.pi*t/.05),28.9+i*.135,.035)
    for q in range(5): t=np.arange(int(.02*SR))/SR; put(np.sin(2*np.pi*1900*t)*np.exp(-t*220),49.75+q*.16,.13)
    x=noise(3.0,60,300); t=np.arange(len(x))/SR; put(x*np.minimum(1,t/2.6),51.4,.20); x=noise(2.2,700,9500); t=np.arange(len(x))/SR; put(x*np.minimum(1,t/.05)*np.minimum(1,(2.2-t)/.5),54.35,.34); clank(54.3,.06)
    vo=voice(); e=np.sqrt(np.convolve(vo**2,np.ones(4800)/4800,"same")); duck=1-.62*np.clip(e/.05,0,1); k=int(.10*SR); duck=np.convolve(duck,np.ones(k)/k,"same"); m=m*duck[:,None]*.85+vo[:,None]*1.2; m*=np.clip((DUR-T)/.4,0,1)[:,None]; m=np.tanh(m*.95); wavfile.write(work+"/mix.wav",SR,(m/np.abs(m).max()*.9*32767).astype(np.int16))
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
O,Cy,Wh,Re="&H2E9BFF&","&HFFE36B&","&HFFFFFF&","&H4040FF&"
LAB=[(17.5,20.2,540,330,"रबर की रिंग",O),(21.0,23.7,540,330,"क़ैद भाप",O),(24.0,25.8,540,330,"दबाव बढ़ा",Re),(26.2,28.5,540,330,"दबाव उबाल रोकता है",O),(38.2,40.4,540,430,"सीटी का वज़न",Cy),(40.7,41.85,540,430,"भाप की ताक़त",O),(49.8,50.95,540,330,"आँच धीमी",O),(51.3,53.0,540,430,"सेफ़्टी वॉल्व",Cy),(53.1,54.3,540,430,"पिघल रहा है",O)]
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
    o+=f"Dialogue: 1,{ts(45.6)},{ts(48.2)},L,{{\\pos(540,300)\\fs160\\fad(80,120)}}खाना पक गया\n"
    # red strike-through grows over "food is cooked"
    o+=f"Dialogue: 2,{ts(46.3)},{ts(48.2)},L,{{\\pos(540,305)\\an5\\frz7\\c{Re}\\bord2\\p1\\fscx5\\t(0,220,\\fscx100)}}m 0 0 l 760 0 760 12 0 12\n"
    def temp(a,b,f,c,step=.08):
        nonlocal o; t=a; last=None; st=a
        while t<b+1e-6:
            d=f(t)
            if d!=last:
                if last is not None: o+=f"Dialogue: 1,{ts(st)},{ts(t)},L,{{\\pos(540,340)\\fs150\\c{c}}}{last}°C\n"
                last=d; st=t
            t+=step
        o+=f"Dialogue: 1,{ts(st)},{ts(b)},L,{{\\pos(540,340)\\fs150\\c{c}}}{last}°C\n"
    ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a)))); temp(7.8,14.3,lambda t:round(60+40*ss(7.7,9.6,t)),Wh); temp(28.7,32.5,lambda t:round(100+20*ss(28.9,31.6,t)),O)
    open(work+"/subs.ass","w").write(o); open(HERE+"/captions_hi.srt","w").write(srt)
ass()
if what in("prep","all"): audio()
if what=="all": subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-i",frames+"/%05d.jpg","-i",work+"/mix.wav","-vf",f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={work}/subs.ass:fontsdir={HERE}/../submarine/fonts,format=yuv420p","-af","loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000","-c:v","libx264","-crf","18","-preset","medium","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",out],check=True)
