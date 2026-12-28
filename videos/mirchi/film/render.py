"""python render.py SHOT [--still t,t,..] [--from f --to f] [--out DIR] [--pct N] [--samples N] [--threads N]"""
import sys, os, time, argparse; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import warnings; warnings.filterwarnings("ignore")
import shots; from shots import *
ap = argparse.ArgumentParser(); ap.add_argument("shot"); ap.add_argument("--still"); ap.add_argument("--from", dest="a", type=int); ap.add_argument("--to", dest="b", type=int); ap.add_argument("--out", default="/tmp/m/frames"); ap.add_argument("--pct", type=int, default=50); ap.add_argument("--samples", type=int, default=6); ap.add_argument("--threads", type=int, default=0); ap.add_argument("--step", type=int, default=1); a = ap.parse_args()
FPS = 24; reset(); light(); t0 = time.time(); dur, up, cam = getattr(shots, a.shot)(); n = round(dur * FPS); sc = bpy.context.scene; sc.frame_set(0)
fr = range(n) if not a.still else [min(n - 1, round(float(x) * FPS)) for x in a.still.split(",")]
if a.a is not None: fr = range(a.a, min(n, a.b))
fr = fr[::a.step]
cd = bpy.data.cameras.new("cam"); co = link(bpy.data.objects.new("cam", cd)); co.rotation_mode = "QUATERNION"; sc.camera = co; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 24; cd.clip_end = 3000; cd.clip_start = .02; pq = [None]
def ck(f, t):
    p, g, l, ap_ = cam(t); q = (g - p).to_track_quat("-Z", "Y")
    if pq[0]: q.make_compatible(pq[0])
    pq[0] = q; co.location = p; co.rotation_quaternion = q; cd.lens = l; co.keyframe_insert("location", frame=f); co.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
    if ap_: cd.dof.use_dof = True; cd.dof.focus_distance = (g - p).length * .97; cd.dof.aperture_fstop = l / 1000 / ap_ * 2.2; cd.dof.keyframe_insert("focus_distance", frame=f)
BAKE.append(ck)
bake(up, n, FPS)
r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.samples = a.samples; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 40; sc.world.cycles.sampling_method = 'NONE'; c.use_light_tree = False; sc.cycles_curves.shape = 'RIBBONS'; c.sample_clamp_indirect = 3; c.caustics_reflective = c.caustics_refractive = False; r.use_motion_blur = True; r.motion_blur_shutter = .38
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, a.pct; r.use_persistent_data = False; r.image_settings.file_format = "PNG"; r.image_settings.compression = 30; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .1
if a.threads: r.threads_mode = "FIXED"; r.threads = a.threads
os.makedirs(f"{a.out}/{a.shot}", exist_ok=True); print("built", a.shot, round(time.time() - t0, 1), flush=True)
for f in fr:
    p = f"{a.out}/{a.shot}/{f:04d}.png"
    if os.path.exists(p) and not a.still: continue
    t1 = time.time(); sc.frame_set(f); r.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("done", a.shot, f, round(time.time() - t1, 1), flush=True)
