# s05 close-up only: tone down the orange subsurface glow between the hair roots
import cv2,numpy as np
def fix(bgr):
    im=bgr.astype(np.float32); h,s,v=cv2.split(cv2.cvtColor(bgr,cv2.COLOR_BGR2HSV).astype(np.float32))
    dark=(v<105).astype(np.uint8); dark[430:]=0
    near=cv2.dilate(dark,np.ones((13,13),np.uint8)).astype(np.float32); near[440:]=0
    m=near*((h<22)|(h>172))*np.clip((s-85)/35,0,1)*np.clip((v-60)/40,0,1)
    m[430:]=0
    # leave the brows, eyes and everything below the forehead alone
    m*=np.clip((MAXY-np.arange(bgr.shape[0]))/15,0,1)[:,None]
    m=cv2.GaussianBlur(cv2.dilate(m.astype(np.float32),np.ones((3,3))),(0,0),.7)[...,None]
    g=im.mean(2,keepdims=True); tgt=(g*.72+im*.10)*np.array([.93,.98,1.06],np.float32)
    return np.clip(im*(1-m)+tgt*m,0,255).astype(np.uint8)
MAXY=350

def lights(bgr):
    """s13: paint the floodlight bank out of the sky, it sits behind the title"""
    top=bgr[:250]; mn=top.min(2); m=cv2.dilate((mn>70).astype(np.uint8),np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m); keep=np.zeros_like(m)
    for i in range(1,n):
        if st[i,1]+st[i,3]<235: keep[lab==i]=1
    sky=np.median(np.where(keep[...,None]>0,np.nan,top.astype(np.float32)),axis=1) if not keep.any() else np.nanmedian(np.where(keep[...,None]>0,np.nan,top.astype(np.float32)),axis=1)
    a=cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.5)[...,None]; out=bgr.copy()
    out[:250]=np.clip(top*(1-a)+sky[:,None]*a,0,255); return out
