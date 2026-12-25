import cv2,numpy as np,shots,json
from multiprocessing import Pool
cv2.setNumThreads(1)
def chk(a):
    n,i,st=a; A,B=(cv2.imread(f'work/full/{x:05d}.png') for x in(i,i+st))
    ga,gb=(cv2.cvtColor(x,6) for x in(A,B)); d=cv2.DISOpticalFlow_create(1); f=d.calc(ga,gb,None); r=d.calc(gb,ga,None)
    h,w=ga.shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); L=cv2.INTER_LINEAR
    wa=cv2.remap(A,X-f[...,0]/2,Y-f[...,1]/2,L,borderMode=1); wb=cv2.remap(B,X-r[...,0]/2,Y-r[...,1]/2,L,borderMode=1)
    e=cv2.blur(cv2.absdiff(wa,wb).max(2).astype(np.float32),(9,9)); return n,i,st,int((e>45).sum())
P=[(n,i,s['step']) for n,s in shots.S.items() if s['step']>1 for i in range(round(s['a']*30),round(s['b']*30)-s['step'],s['step'])]
with Pool(4) as q: R=q.map(chk,P,chunksize=8)
json.dump(R,open('work/flow.json','w'))
for n in shots.S:
    v=[(i,c) for m,i,s,c in R if m==n]
    if v: print(n,shots.S[n]['step'],'pairs',len(v),'>400px:',sum(c>400 for _,c in v),'>1500:',sum(c>1500 for _,c in v),'worst',sorted(v,key=lambda z:-z[1])[:4])
