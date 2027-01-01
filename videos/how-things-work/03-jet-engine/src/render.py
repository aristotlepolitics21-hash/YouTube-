"""python render.py SHOT[,SHOT]|all [--frames 0,0.5,0.99] [--res 720x1280] [--spp 8] [--out build/frames] [--data]"""
import sys, os, time, json, argparse; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../../01-tunnel-boring-machine/src")]
import bpy; from bpy_extras.object_utils import world_to_camera_view as w2c; from mathutils import Vector as V
from stage2 import *; import model as T, shots as S; from timeline import SHOTS, FPS
ap = argparse.ArgumentParser(); ap.add_argument("shots"); ap.add_argument("--frames"); ap.add_argument("--res", default="720x1280"); ap.add_argument("--spp", type=int, default=8); ap.add_argument("--out", default="build/frames"); ap.add_argument("--data", action="store_true"); ap.add_argument("--step", default="0/1"); ap.add_argument("--persist", action="store_true"); ap.add_argument("--threads", type=int, default=0); a = ap.parse_args(); w, h = map(int, a.res.split("x"))
for sid in (SHOTS if a.shots == "all" else a.shots.split(",")):
    t0 = time.time(); reset2(); T.FIRE.clear(); sc, cam = setup(w, h, a.spp); sc.cycles.transparent_max_bounces = 128; sc.cycles.max_bounces = sc.cycles.glossy_bounces = 2; sc.cycles.use_light_tree = False; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 24; m = T.mats(); info = SHOTS[sid]; up, labels = S.ALL[sid](m, cam, info["dur"])
    if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
    sc.render.use_persistent_data = a.persist
    wd = sc.world; wd.cycles.sampling_method = "MANUAL"; wd.cycles.sample_map_resolution = 1024
    if a.data:
        rows = []
        for f in range(info["frames"]):
            t = f / FPS; up(t); bpy.context.view_layer.update(); row = []
            for l in labels:
                q = {}
                for k in ("at", "a", "b"):
                    if k in l: p = l[k](t) if callable(l[k]) else l[k]; c = w2c(sc, cam, V(p)); q[k] = [round(c.x, 5), round(1 - c.y, 5), round(c.z, 3)]
                row.append(q)
            rows.append(row)
        os.makedirs("build/overlay", exist_ok=True); json.dump(dict(labels=[{k: v for k, v in l.items() if k not in ("at", "a", "b") and not callable(v)} for l in labels], rows=rows), open(f"build/overlay/{sid}.json", "w"), default=float); print("DATA", sid, round(time.time() - t0, 1), flush=True); continue
    d = f"{a.out}/{sid}"; os.makedirs(d, exist_ok=True); i0, k = map(int, a.step.split("/")); fr = [int(x) if "." not in x else int(float(x) * (info["frames"] - 1)) for x in a.frames.split(",")] if a.frames else range(i0, info["frames"], k); n = 0; t1 = time.time()
    for f in fr:
        fp = f"{d}/{f:05d}.png"
        if os.path.exists(fp) and not a.frames: continue
        up(f / FPS); sc.render.filepath = fp + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fp + ".tmp.png", fp); n += 1
    print("SHOT", sid, n, "frames", round((time.time() - t1) / max(1, n), 2), "s/frame, build", round(t1 - t0, 1), flush=True)
