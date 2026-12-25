"""Assemble final video. python build.py OUT.mp4 [t0 t1]. Frames: work/full/NNNNN.png (rendered every nth) + work/fr for the swing shot."""
import sys,os,subprocess,numpy as np,shots,ov
from multiprocessing import Pool
from PIL import Image,ImageFilter
SRC='/root/.claude/uploads/c3380237-1a91-5c3d-80ed-2fa18d32ff84/780b2347-hitting_fastball_long_3d.mp4'
import cv2,hairfix
_c={}
def rd(p):
    if p not in _c:
        if len(_c)>4: _c.clear()
        x=cv2.imread(p); q=int(p[-9:-4]); on=lambda n:round(shots.S[n]['a']*30)<=q<round(shots.S[n]['b']*30); _c[p]=hairfix.fix(x) if on('s05') else hairfix.lights(x) if on('s13') else x
    return _c[p]
def base(k):
    t=k/30
    n=[n for n,s in shots.S.items() if round(s['a']*30)<=k<round(s['b']*30)][0]; s=shots.S[n]; a=round(s['a']*30); b=round(s['b']*30); st=s['step']
    if os.path.exists(f'work/full/{k:05d}.png'): return rd(f'work/full/{k:05d}.png')
    i=a+(k-a)//st*st; j=i+st; A=rd(f'work/full/{i:05d}.png')
    if i==k: return A
    if j>=b: return A
    B=rd(f'work/full/{j:05d}.png'); u=(k-i)/st
    # bidirectional optical-flow in-between
    ga,gb=(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in(A,B)); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f=d.calc(ga,gb,None); r=d.calc(gb,ga,None)
    h,w=ga.shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    wa=cv2.remap(A,X-f[...,0]*u,Y-f[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); wb=cv2.remap(B,X-r[...,0]*(1-u),Y-r[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(wa,1-u,wb,u,0)
def frame(k):
    im=Image.fromarray(cv2.cvtColor(base(k),cv2.COLOR_BGR2RGB)).resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,55,2)).convert('RGBA')
    im.alpha_composite(ov.overlay(k/30)); return im.convert('RGB').tobytes()
if __name__=='__main__':
    out=sys.argv[1]; t0,t1=(float(x) for x in sys.argv[2:4]) if len(sys.argv)>3 else (0,121.0); a,b=round(t0*30),round(t1*30)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-ss',str(t0),'-t',str((b-a)/30),'-i',SRC,'-map','0:v','-map','1:a','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for x in q.imap(frame,range(a,b),chunksize=6): p.stdin.write(x)
    p.stdin.close(); sys.exit(p.wait())
