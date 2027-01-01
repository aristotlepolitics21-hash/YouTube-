"""python render.py SHOT[,SHOT] [--frames 0,10,20] [--res 960x540] [--spp 6] [--out build/frames] [--data]"""
import sys, os, time, json, argparse; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector as V
import geo; _n = geo._noise; geo._noise = lambda nt, sc, d=4, vec=None, rough=.6: _n(nt, sc, min(d, 4), vec, rough)
from stage import *; import model as T, shots as S; from timeline import SHOTS, FPS, OUT
ap = argparse.ArgumentParser(); ap.add_argument("shots"); ap.add_argument("--frames"); ap.add_argument("--res", default="960x540"); ap.add_argument("--spp", type=int, default=6); ap.add_argument("--out", default="build/frames"); ap.add_argument("--data", action="store_true"); ap.add_argument("--half", action="store_true", help="render the frames halfway between, for true 30 fps (use --out build/half)"); ap.add_argument("--step", default="0/1"); a = ap.parse_args()
w, h = map(int, a.res.split("x"))
for sid in (SHOTS if a.shots == "all" else a.shots.split(",")):
    t0 = time.time(); reset(); sc, cam = setup(w, h, a.spp); m = T.mats(); info = SHOTS[sid]; up, labels = S.ALL[sid](m, cam, info["dur"])
    if a.data:                              # project every overlay anchor for every output frame
        n = info["frames"] * OUT // FPS; rows = []
        for f in range(n):
            t = f / OUT; up(t); bpy.context.view_layer.update(); row = []
            for l in labels:
                q = {}
                for k in ("at", "a", "b"):
                    if k in l: p = l[k](t) if callable(l[k]) else l[k]; c = w2c(sc, cam, V(p)); q[k] = [round(c.x, 5), round(1 - c.y, 5), round(c.z, 3)]
                for k in ("fn", "speed", "press"):
                    if k in l: q[k] = l[k](t)
                row.append(q)
            rows.append(row)
        os.makedirs("build/overlay", exist_ok=True); json.dump(dict(labels=[{k: v for k, v in l.items() if not callable(v)} for l in labels], rows=rows), open(f"build/overlay/{sid}.json", "w"), default=lambda o: float(o) if hasattr(o, "item") else list(o)); print("DATA", sid, n, round(time.time() - t0, 1), flush=True); continue
    d = f"{a.out}/{sid}"; os.makedirs(d, exist_ok=True); i0, k = map(int, a.step.split("/")); fr = [int(x) if "." not in x else int(float(x) * (info["frames"] - 1)) for x in a.frames.split(",")] if a.frames else range(i0, info["frames"], k); done = 0; t1 = time.time()
    for f in fr:
        fp = f"{d}/{f:05d}.png"
        if os.path.exists(fp) and not a.frames: continue
        up((f + .5 * a.half) / FPS); sc.render.filepath = fp + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fp + ".tmp.png", fp); done += 1
    print("SHOT", sid, done, "frames", round((time.time() - t1) / max(1, done), 2), "s/frame, build", round(t1 - t0, 1), flush=True)
