"""frames -> graded 1080p with title, rain, sound. usage: post.py in_dir out.mp4 [--audio]"""
import sys,os,subprocess,numpy as np,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SR=48000;FPS=24;VO='/root/vo/06.wav';D='/root/pl/'
SH=[('s1',0,5.45),('s2',5.45,10.36),('s3',10.36,13.58),('s4',13.58,17.83),('s5',17.83,22.18),('s6',22.18,26.63),('s7',26.63,32.8)]
DUR=32.8;rng=np.random.RandomState(7);NS=int(DUR*SR)
def noise(n): return rng.randn(n)
def band(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1/(1+(lo/np.maximum(f,1))**4)*1/(1+(f/hi)**4);return np.fft.irfft(F,len(x))
def nz(x): return x/(abs(x).max()+1e-9)
def add(mix,x,t,g,pan=0):
    i=int(t*SR);
    if i>=NS: return
    x=x[:NS-i];mix[i:i+len(x),0]+=x*g*math.cos((pan+1)*math.pi/4);mix[i:i+len(x),1]+=x*g*math.sin((pan+1)*math.pi/4)
def seg(a,b,fi,fo):
    t=np.arange(NS)/SR;return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
def audio():
    m=np.zeros((NS,2));wide=lambda lo,hi:np.stack([nz(band(noise(NS),lo,hi)) for _ in(0,1)],1)
    wind=wide(120,500);lfo=1+.5*np.sin(2*np.pi*.17*np.arange(NS)/SR);m+=wind*.10*(seg(-1,DUR,1,1)*lfo)[:,None]
    m+=(wide(900,9000)*.13+wide(200,900)*.10)*seg(13.62,DUR,.25,1.2)[:,None]                           # rain
    def drum(f,l,g=1): t=np.arange(int(l*SR))/SR;return g*np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*28))/28*10))*np.exp(-t*7/l)+.12*band(noise(len(t)),200,2500)*np.exp(-t*50)
    for k in range(26):                                                                                     # war drums
        t=k*.525
        if t<13.4: add(m,drum(62 if k%4==0 else 88,.7),t,.26 if k%4==0 else .13,-.2+.4*(k%2))
    def boot(): n=int(.09*SR);return nz(band(noise(n),120,1400))*np.exp(-np.arange(n)/SR*55)
    for t in np.arange(5.5,10.3,.525):                                                                      # Company in step
        for _ in range(7): add(m,boot(),t+rng.rand()*.035,.06,rng.rand()*1.2-.6)
    crowd=sum(band(noise(NS),f*.86,f*1.16)*(1+.6*np.sin(2*np.pi*(1.1*np.arange(NS)/SR)+p)) for f,p in((330,0),(520,1),(760,2),(1150,.5)))
    m+=(nz(crowd)*.16*seg(10.2,13.75,.5,.4))[:,None]
    def boom(l=2.6,f=48): n=int(l*SR);t=np.arange(n)/SR;return nz(band(noise(n),25,420)*np.exp(-t*3)+.8*np.sin(2*np.pi*f*t)*np.exp(-t*5)+.4*band(noise(n),300,5000)*np.exp(-t*22))
    for t,g,p in((2.2,.16,-.5),(4.1,.13,.5),(16.6,.10,.7),(18.0,.08,-.8)): add(m,boom(),t,g,p)
    add(m,boom(4,38),13.62,.42);add(m,nz(band(noise(int(3*SR)),30,160))*np.exp(-np.arange(int(3*SR))/SR*1.2),13.7,.3)   # thunder
    for t in np.arange(13.9,17.2,.42): n=int(.3*SR);add(m,nz(band(noise(n),250,2600))*np.hanning(n),t+rng.rand()*.1,.07,rng.rand()-.5)   # tarpaulin
    for t0,l,g in((17.83+1.15,1.5,.24),(17.83+2.75,.8,.15)): n=int(l*SR);t=np.arange(n)/SR;add(m,nz(band(noise(n),2500,11000)*(1+.7*np.sign(noise(n))))*np.exp(-t*2.6)*np.clip(t/.03,0,1),t0,g,.1)  # fizzle
    for v in(.55,2.55):
        for i in range(56): n=int(.5*SR);t=np.arange(n)/SR;add(m,nz(band(noise(n),180,3800))*np.exp(-t*20),22.18+v+i*.006+.12*rng.rand()+.03,.05,-.7+1.4*i/56)
        add(m,boom(1.8,55),22.18+v,.14)
    for t in(23.4,25.6,29.8): n=int(.55*SR);tt=np.arange(n)/SR;add(m,nz(band(noise(n),500,2600)*(1+np.sin(2*np.pi*23*tt)))*np.exp(-tt*6)*np.clip(tt/.04,0,1),t,.09,.3)   # horse snort
    t=np.arange(NS)/SR;dr=sum(np.sin(2*np.pi*f*t+a) for f,a in((73.4,0),(110,1),(146.8,2),(174.6,.5)));m+=(nz(dr)*.05*seg(22.0,DUR,2.5,1.6))[:,None]       # low drone
    vo=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',VO,'-af','volume=6dB','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
    # first word starts .05 s in: silence trimmed from the clip front is measured against the word timings
    v=np.zeros(NS);v[:min(NS,len(vo))]=vo[:NS];env=np.convolve(abs(v),np.ones(4800)/4800,'same');duck=1-.45*np.clip(env/.03,0,1);duck=np.convolve(duck,np.ones(7200)/7200,'same')
    out=m*duck[:,None]*1.55+v[:,None];out*=np.clip((DUR-t)/.5,0,1)[:,None];out=np.tanh(out*1.05)
    return out
def rain(n,dens,L,wid,a,sc,seed):
    r=np.random.RandomState(seed);W,H=960+200,540;im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    for _ in range(dens): x,y=r.rand()*W,r.rand()*(H+L)-L;l=L*(.6+.6*r.rand());d.line((x,y,x-l*.16,y+l),fill=int(a*(.4+.6*r.rand())),width=wid)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(sc)),float)/255
def grade(a,sh,t):
    x=a/255.;l=x.mean(2,keepdims=True)
    if sh in('s1','s2','s3'): x=np.clip((x-.10)/.80,0,1);x=x**1.10;x=x*np.array([1.03,1.0,.93]);sat=1.18
    else: x=np.clip((x-.06)/.84,0,1);x=x**1.06;x=x*np.array([.97,1.0,1.04]);sat=1.08
    g=x.mean(2,keepdims=True);x=g+(x-g)*sat;return np.clip(x,0,1)
def video(src,out):
    X,Y=np.meshgrid(np.linspace(-1,1,960),np.linspace(-1,1,540));vig=(1-.26*np.clip(X**2*.7+Y**2*.6,0,1.3))[...,None]
    R=[[rain(0,320,34,1,120,.5,i) for i in range(9)],[rain(0,55,95,2,95,1.3,50+i) for i in range(9)]]
    au=audio();au.astype(np.float32).tofile(D+'mix.f32')
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r',str(FPS),'-i','-','-f','f32le','-ar',str(SR),'-ac','2','-i',D+'mix.f32','-vf','scale=1920:1080:flags=lanczos,unsharp=5:5:0.5:5:5:0,noise=alls=3:allf=t','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-crf','19','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    fn=next(f for f in('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf') if os.path.exists(f));f1,f2=ImageFont.truetype(fn,58),ImageFont.truetype(fn,21);miss=0;last=np.full((540,960,3),90.)
    for sh,a,b in SH:
        for k in range(round(b*FPS)-round(a*FPS)):
            t=k/FPS;T=a+t;q=f'{src}/{sh}_{k:04d}.jpg'
            if os.path.exists(q): last=np.asarray(Image.open(q).convert('RGB'),float)
            else: miss+=1
            x=grade(last,sh,t)*vig
            if sh in('s4','s5','s6','s7'):
                n=int(T*FPS);amt=min(1,(T-13.62)/.4) if T>13.62 else 0
                for i,(L,sp) in enumerate(zip(R,(97,173))):
                    r=np.roll(L[n%9],(n*sp)%540,0)[:,(n*31)%180:(n*31)%180+960];x=x+(1-x)*(r*amt*(.42,.34)[i])[...,None]
                if sh=='s4' and .04<t<.20: x=np.clip(x*1.5+.12,0,1)                     # lightning
            im=Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8))
            if sh=='s1' and .4<t<4.9:
                al=int(255*min(1,(t-.4)/.6,(4.9-t)/.5));o=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(o);w=d.textlength('PLASSEY',f1,)+6*14;xx=480-w/2
                for blur in(1,0):
                    c=(0,0,0,int(al*.75)) if blur else (245,232,205,al);z=xx
                    for ch in 'PLASSEY': d.text((z,96),ch,font=f1,fill=c);z+=d.textlength(ch,f1)+14
                    d.text((480,176),'BENGAL  ·  23 JUNE 1757',font=f2,fill=c,anchor='mm')
                    if blur: o=o.filter(ImageFilter.GaussianBlur(4));d=ImageDraw.Draw(o)
                im=Image.alpha_composite(im.convert('RGBA'),o).convert('RGB')
            p.stdin.write(im.tobytes())
    p.stdin.close();p.wait();print('missing frames',miss)
if __name__=='__main__': video(sys.argv[1],sys.argv[2])
