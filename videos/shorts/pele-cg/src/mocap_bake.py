"""CMU mocap skeleton GLBs -> npz of world rotations/positions at 24 fps sample times (60 Hz)."""
import bpy, glob, os, sys, numpy as np
for f in [f'/root/dl/mocap/{k}.glb' for k in sys.argv[1:]] or sorted(glob.glob('/root/dl/mocap/*.glb')):
    out = f[:-4] + '.npz'
    if os.path.exists(out): continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f)
    a = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if not a or not a.animation_data: print('NO SKELETON', f); continue
    end = a.animation_data.action.frame_range[1]; n = int(end / 24 * 60)
    names = [b.name for b in a.data.bones]; mw = a.matrix_world
    rest_q = [(mw @ b.matrix_local).to_quaternion()[:] for b in a.data.bones]; rest_p = [(mw @ b.head_local)[:] for b in a.data.bones]
    Q, P = [], []
    for i in range(n + 1):
        t = i / 60 * 24; bpy.context.scene.frame_set(int(t), subframe=t - int(t))
        ms = [mw @ a.pose.bones[k].matrix for k in names]
        Q.append([m.to_quaternion()[:] for m in ms]); P.append([m.translation[:] for m in ms])
    np.savez(out, names=names, rq=rest_q, rp=rest_p, q=np.array(Q), p=np.array(P)); print(os.path.basename(out), n)
