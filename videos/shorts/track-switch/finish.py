"""finish.py FRAMES_DIR SOURCE_REEL OUT [NARRATION] : 1080p upscale, captions + tags, original soundtrack, peaks below -1 dBTP.
With NARRATION (narration_hi.mp3, already placed on the shot grid) captions and tags are Hindi and the soundtrack ducks under the voice."""
import sys,json,os,subprocess
H=os.path.dirname(os.path.abspath(__file__)); fr,src,out=sys.argv[1:4]; nar=sys.argv[4] if len(sys.argv)>4 else None
CAP=[(0,4.0,"Train ka steering wheel hota\\Nhi nahi. Phir ye track kaise\\Nbadalti hai?"),(4.0,11.0417,"Pahiye flat nahi hote. Kinare\\Npar ubhaar hota hai: flange."),(11.0417,18.0,"Jahan track alag hota hai,\\Nwahan do nukeeli patriyan\\Nhoti hain: switch rails."),(18.0,25.0,"Ek motor in dono ko side\\Nmein dhakelti hai."),(25.0,31.0,"Flange chipki rail ke saath\\Nchalta hai, aur train mud\\Njaati hai."),(31.0,38.0,"Train ko kisi ne mod diya nahi.\\NTrack ne raasta dikhaya.")]
HI=["ट्रेन का स्टीयरिंग व्हील\\Nहोता ही नहीं। फिर ये\\Nट्रैक कैसे बदलती है?","पहिये फ़्लैट नहीं होते। किनारे\\Nपर उभार होता है: फ़्लैंज।","जहाँ ट्रैक अलग होता है,\\Nवहाँ दो नुकीली पटरियाँ\\Nहोती हैं: स्विच रेल्स।","एक मोटर इन दोनों को\\Nसाइड में धकेलती है।","फ़्लैंज चिपकी रेल के साथ\\Nचलता है, और ट्रेन\\Nमुड़ जाती है।","ट्रेन को किसी ने मोड़ा नहीं।\\Nट्रैक ने रास्ता दिखाया।"]
LAB={"FLANGE":"फ़्लैंज","SWITCH BLADE":"स्विच ब्लेड","STOCK RAIL":"स्टॉक रेल","STRETCHER BAR":"स्ट्रेचर बार","FROG":"फ़्रॉग","POINT MACHINE":"पॉइंट मशीन"} if nar else {}
if nar: CAP=[(a,b,h) for (a,b,_),h in zip(CAP,HI)]
T=lambda t:"%d:%02d:%05.2f"%(t//3600,t//60%60,t%60)
E=[f"Dialogue: 2,{T(a)},{T(b)},Cap,,0,0,0,,{{\\fad({0 if a==0 else 120},0)}}{x}" for a,b,x in CAP]
for k,v in json.load(open(H+"/labels.json")).items():
    name=k.split(":")[1]; name=LAB[name] if nar else name; P=v["pts"]; n=len(P)
    for j,(i,x,y,z) in enumerate(P):
        al=min(1,(j+1)/6,(n-j)/5); w=len(name)*21+44; ok=z>0 and -40<x<1120 and 40<y<1240
        if not ok: continue
        ly=max(190,y-120); lx=min(max(x,w/2+40),1040-w/2); a="&H%02X&"%int(255*(1-al)); t=f"{T(i/24)},{T((i+1)/24)}"; c=v["col"]
        E.append(f"Dialogue: 0,{t},Lab,,0,0,0,,{{\\an7\\pos(0,0)\\bord0\\shad0\\alpha{a}\\1c{c}\\p1}}m {x-2:.0f} {y:.0f} l {lx-2:.0f} {ly+26:.0f} l {lx+2:.0f} {ly+26:.0f} l {x+2:.0f} {y:.0f} m {x-8:.0f} {y:.0f} b {x-8:.0f} {y-11:.0f} {x+8:.0f} {y-11:.0f} {x+8:.0f} {y:.0f} b {x+8:.0f} {y+11:.0f} {x-8:.0f} {y+11:.0f} {x-8:.0f} {y:.0f}")
        E.append(f"Dialogue: 1,{t},Lab,,0,0,0,,{{\\an5\\pos({lx:.1f},{ly:.1f})\\alpha{a}\\1c{c}}}{name}")
ass=f"{out}.ass"; open(ass,"w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Mukta ExtraBold,78,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,0,0,1,5,2,8,60,60,1262,1
Style: Lab,Mukta ExtraBold,40,&H00FFFFFF,&H00FFFFFF,&H30101010,&H30101010,0,0,0,0,100,100,1,0,3,12,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(E)+"\n")
# Plain gain + oversampled limiter. The default AAC coder overshot the sharp effects to +4.5 dBTP; the fast coder does not.
af="aresample=48000,volume=5dB,aresample=192000,alimiter=limit=0.7:level=0:attack=2:release=60,aresample=48000"
vf=f"scale=1080:1920:flags=lanczos,unsharp=5:5:.45:5:5:0,ass={ass}:fontsdir={H}/../submarine/fonts,format=yuv420p"
au=["-map","0:v","-map","1:a","-af",af]
if nar: au=["-i",nar,"-filter_complex","[2:a]aresample=48000,volume=3dB,pan=stereo|c0=c0|c1=c0,asplit[v][k];[1:a]aresample=48000,volume=2dB[m];[m][k]sidechaincompress=threshold=.02:ratio=6:attack=15:release=350[d];[d][v]amix=2:normalize=0,"+af.replace("volume=5dB,","")+"[a]","-map","0:v","-map","[a]"]
if nar: a=open(ass).read(); open(ass,"w").write(a.replace("Style: Lab,Mukta ExtraBold,40,","Style: Lab,Mukta ExtraBold,50,").replace("100,100,1,0,3,12","100,100,0,0,3,12"))  # letter spacing breaks Devanagari joins
subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-i",fr+"/%05d.jpg","-i",src,*au,"-vf",vf,"-c:v","libx264","-preset",os.environ.get("PRESET","slow"),"-crf","17","-c:a","aac","-aac_coder","fast","-b:a","256k","-t","38","-movflags","+faststart",out],check=True)
