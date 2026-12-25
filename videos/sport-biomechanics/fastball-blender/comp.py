import glob,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920; F='/usr/share/fonts/opentype/inter/'
ft=lambda n,s:ImageFont.truetype(F+n,s)
B,T,C,S=ft('Inter-ExtraBold.otf',58),ft('Inter-ExtraBold.otf',66),ft('Inter-ExtraBold.otf',84),ft('Inter-SemiBold.otf',26)
OR=(255,98,31); GR=(134,255,166)
words=[("here's",0,.58),("the",.58,.68),("problem",.68,1.0),("a",1.0,1.52),("major",1.52,1.8),("league",1.8,2.0),("swing",2.0,2.36),("takes",2.36,2.64),("about",2.64,2.86),("a",2.86,3.0),("fifth",3.0,3.28),("of a",3.28,3.56),("second",3.56,3.92),("from",3.92,4.38),("the",4.38,4.5),("moment",4.5,4.68),("it",4.68,4.86),("starts",4.86,5.3)]
G=[(0,2),(2,3),(3,5),(5,7),(7,9),(9,11),(11,13),(13,15),(15,17),(17,18)]
caps=[(' '.join(w[0] for w in words[a:b]),words[a][1],words[b][1] if b<len(words) else 5.5) for a,b in G]
def out(d,xy,t,f,c,anchor='mm',w=5): d.text(xy,t,font=f,fill=c,anchor=anchor,stroke_width=w,stroke_fill=(0,0,0,200))
def overlay(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for y in range(560): d.line([(0,y),(W,y)],fill=(0,4,14,int(150*(1-y/560)**.8)))
    d.text((60,172),'Physics Explained',font=ft('Inter-Medium.otf',32),fill=(255,255,255,200),anchor='lm')
    out(d,(W/2,296),'HITTING A 95 mph FASTBALL',B,(255,255,255)); out(d,(W/2,382),'YOU HAVE 0.4 SECONDS',T,OR)
    for s,a,b in caps:
        if a<=t<b:
            k=min(1,(t-a)/.09); f=ft('Inter-ExtraBold.otf',int(88*(.86+.14*k))); out(d,(W/2,1390),s,f,(255,255,255),w=7)
    if t>=1.7:
        k=min(1,(t-1.7)/.25); k=1-(1-k)**3; y=1560+int((1-k)*40); l=Image.new('RGBA',(W,H),(0,0,0,0)); e=ImageDraw.Draw(l)
        e.rounded_rectangle((290,y,790,y+150),16,fill=(10,16,20,225)); e.rectangle((290,y+8,297,y+142),fill=GR)
        e.text((W/2,y+38),'A MAJOR-LEAGUE SWING',font=S,fill=(225,230,235),anchor='mm'); e.text((W/2,y+96),'≈ 0.2 s',font=B,fill=GR,anchor='mm')
        l.putalpha(l.getchannel('A').point(lambda v:int(v*k))); im.alpha_composite(l)
    return im
def frame(p,f):
    a=Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,55,2))
    a=a.convert('RGBA'); a.alpha_composite(overlay((f-1)/30)); return a.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='one': frame(sys.argv[2],int(sys.argv[3])).save(sys.argv[4]); sys.exit()
    V='/root/.claude/uploads/c3380237-1a91-5c3d-80ed-2fa18d32ff84/780b2347-hitting_fastball_long_3d.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-ss','19.733','-t','5.5','-i',V,'-map','0:v','-map','1:a','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','afade=t=out:st=5.4:d=0.1','-movflags','+faststart','-shortest',sys.argv[2]],stdin=subprocess.PIPE)
    for f in range(1,166): p.stdin.write(frame(f'work/fr/{f:04d}.png',f).tobytes())
    p.stdin.close(); sys.exit(p.wait())
