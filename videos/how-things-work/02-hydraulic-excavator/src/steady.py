"""steady.py SHOT[,SHOT] : removes shimmer left by the render denoiser. Each frame is averaged with its four neighbours after optical-flow
alignment, only where they agree, so moving parts, falling earth and edges keep their own pixels. build/frames -> build/steady"""
import sys, os, glob; import numpy as np, cv2; cv2.setNumThreads(1)
def run(sid, lo=0, hi=None):
    P = sorted(glob.glob(f"build/frames/{sid}/[0-9]*[0-9].png")); hi = len(P) if hi is None else hi; os.makedirs(f"build/steady/{sid}", exist_ok=True); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); mem = {}
    def get(i):
        if i not in mem: im = cv2.imread(P[i]); mem[i] = (im.astype(np.float32), cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); [mem.pop(k) for k in list(mem) if k < i - 5]
        return mem[i]
    h, w = get(lo)[1].shape; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    for i in range(lo, hi):
        out = f"build/steady/{sid}/{os.path.basename(P[i])}"; c, g = get(i); acc = c.copy(); W = np.ones((h, w, 1), np.float32)
        for j in (i - 2, i - 1, i + 1, i + 2):
            if not 0 <= j < len(P): continue
            n, gn = get(j); f = dis.calc(g, gn, None); q = cv2.remap(n, gx + f[..., 0], gy + f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            d = cv2.GaussianBlur(np.abs(q - c).max(2), (0, 0), 1.6); k = np.exp(-(d / 11)**2)[..., None] * (1 if abs(j - i) == 1 else .7); acc += q * k; W += k
        cv2.imwrite(out + ".tmp.png", np.clip(acc / W + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); os.replace(out + ".tmp.png", out)
if __name__ == "__main__":
    for s in sys.argv[1].split(","): run(s, *map(int, sys.argv[2:4]))
