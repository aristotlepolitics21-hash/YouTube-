"""Place the Hindi take on the shot grid and time the caption words.  usage: hindi_align.py RAW.wav RAW_WORDS.json OUT.wav"""
import sys,json,os
import numpy as np
from scipy.io import wavfile
raw,wj,out=sys.argv[1:4]; sr,x=wavfile.read(raw); x=x.astype(np.float32)/32768; x=x if x.ndim==1 else x.mean(1)
# (raw start, raw end, video start, text)
P=[(0,3.2,.1,"सात हज़ार टन स्टील की ये पनडुब्बी तैरती कैसे है?"),(3.2,5.2,4.05,"अपनी मर्ज़ी से डूबती कैसे है,"),(5.2,7.2,5.95,"और वापस ऊपर कैसे आती है?"),
(7.2,10.6,7.85,"राज़ छिपा है इसके चारों ओर बने बैलास्ट टैंकों में।"),(10.6,14.4,11.4,"सतह पर इनमें हवा भरी होती है, और वही इसे तैराए रखती है।"),
(14.4,17.55,15.25,"अजीब बात ये है कि नीचे के छेद हमेशा खुले रहते हैं।"),(17.55,20.55,18.75,"सिर्फ़ अंदर फँसी हवा समुद्र को बाहर रोकती है।"),
(20.55,23.15,21.45,"गोता लगाने के लिए ऊपर के वेंट खुलते हैं।"),(23.15,27.3,23.95,"हवा बाहर निकलती है, और नीचे से समुद्र का पानी अंदर भर जाता है।"),
(27.3,31.17,28.1,"अब पनडुब्बी का वज़न उतना ही है, जितना उसके हटाए हुए पानी का।"),(31.17,33.43,31.95,"इसलिए वो न ऊपर जाती है, न नीचे।"),(33.43,35.2,34.15,"बस वहीं ठहर जाती है।"),
(35.2,39.2,35.45,"प्रोपेलर इसे आगे धकेलता है, और छोटे पंख इसे नीचे झुकाते हैं।"),(39.2,41.3,39.4,"मानो पानी के अंदर उड़ रही हो।"),
(41.3,46.28,41.2,"लेकिन तीन सौ मीटर की गहराई पर, हर वर्ग मीटर पर तीन सौ टन का दबाव होता है।"),
(46.28,50.95,46.75,"ऊपर आने के लिए क्रू वेंट बंद करता है, और टैंकों में दबी हुई हवा छोड़ता है।"),(50.95,53.8,51.3,"पानी उन्हीं छेदों से बाहर धकेल दिया जाता है।"),
(53.8,57.3,54.25,"अचानक पनडुब्बी आसपास के पानी से हल्की हो जाती है।"),(57.3,59.7,57.4,"और सात हज़ार टन स्टील,"),(59.7,61.5,59.2,"उड़ान भरता है।")]
w=json.load(open(wj)); o=np.zeros(int(61.5*sr),np.float32); W=[]
def quiet(t):  # snap a cut to the quietest 20 ms within 0.12 s
    if t<=0 or t*sr>=len(x)-sr*.2: return t
    k=int(.02*sr); c=[(float(np.sum(x[i:i+k]**2)),i/sr+.01) for i in range(int((t-.12)*sr),int((t+.12)*sr),k//2)]; return min(c)[1]
last=0
for a,b,v,txt in P:
    a2,b2=quiet(a),min(quiet(b),len(x)/sr); s=x[int(a2*sr):int(b2*sr)].copy(); f=int(.012*sr); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    voiced=np.where(np.abs(s)>.02)[0]; e0,e1=v+voiced[0]/sr,v+voiced[-1]/sr
    print(f"{e0:6.2f}-{e1:6.2f} gap {e0-last:5.2f} cut-energy {np.abs(x[int(b2*sr)-240:int(b2*sr)]).max():.3f}  {txt[:30]}"); last=e1
    i=int(v*sr); s=s[:len(o)-i]; o[i:i+len(s)]+=s
    r=[q for q in w if a-.1<=(q[0]+q[1])/2<b+.05]; cx=[0];ct=[max(r[0][0],a2)]; n=0; tot=sum(len(q[2]) for q in r)
    for q in r: n+=len(q[2]); cx.append(n/tot); ct.append(min(q[1],b2))
    ct[0]=a2+voiced[0]/sr; ct[-1]=a2+voiced[-1]/sr; ct=np.maximum.accumulate(ct)
    ws=txt.split(); T=sum(map(len,ws)); n=0
    for q in ws: s0=np.interp(n/T,cx,ct); n+=len(q); W.append((round(float(s0-a2+v),2),round(float(np.interp(n/T,cx,ct)-a2+v),2),q))
wavfile.write(out,sr,(np.clip(o,-1,1)*32767).astype(np.int16)); json.dump(W,open(os.path.dirname(os.path.abspath(__file__))+"/words_hi.json","w"),ensure_ascii=False)
