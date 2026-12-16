"""Render one shot to a PNG sequence. Runs inside the Blender (bpy) environment.

  python -m shorts3d.render_shot --spec short.json --shot s04 --frames 120 --out frames/s04 \
      --bundle human_base_meshes_bundle.blend [--only 1,60,120]

Frames that already exist are skipped, so an interrupted render resumes.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import bpy

from .shots import BUILDERS


def write_overlay(scene, n_frames: int, dest: Path) -> None:
    """Screen positions of the 2D overlay labels (objects carrying "ovl_text") for every frame.
    Per frame: [x, y] in 0..1 from the top-left, the label's on-screen text height as a fraction of
    the frame height, and its pop-in scale."""
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    objs = [o for o in scene.objects if "ovl_text" in o]
    if not objs:
        if dest.exists():
            dest.unlink()
        return
    labels = [{"text": o["ovl_text"], "color": o["ovl_color"], "kind": o["ovl_kind"], "align": o["ovl_align"],
               "sub": o.get("ovl_sub"), "subcolor": o.get("ovl_subcolor"), "track": []} for o in objs]
    cam = scene.camera
    for f in range(1, n_frames + 1):
        scene.frame_set(f)
        up = cam.matrix_world.to_quaternion() @ Vector((0, 1, 0))
        for o, lab in zip(objs, labels):
            p = o.matrix_world.translation
            sc = o.matrix_world.to_scale().x
            a = world_to_camera_view(scene, cam, p)
            b = world_to_camera_view(scene, cam, p + up * o["ovl_size"])
            if a.z <= 0 or sc < 0.04:
                lab["track"].append(None)
                continue
            lab["track"].append([round(a.x, 4), round(1 - a.y, 4), round(abs(b.y - a.y), 4), round(sc, 3)])
    dest.write_text(json.dumps(labels))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--shot", required=True)
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--only", default="", help="comma-separated frame numbers (previews)")
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    ap.add_argument("--samples", type=int)
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    shot = next(s for s in spec["shots"] if s["id"] == a.shot)
    r = spec.get("render", {})
    ctx = {"bundle": a.bundle, "width": a.width or r.get("width", 540), "height": a.height or r.get("height", 960),
           "samples": a.samples or r.get("samples", 12), "fps": r.get("fps", 24), "spec": spec}
    scene = BUILDERS[shot["visual"]["type"]](shot["visual"], a.frames, ctx)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    write_overlay(scene, a.frames, out / "labels.json")
    frames = [int(x) for x in a.only.split(",") if x] or list(range(1, a.frames + 1))
    t0 = time.time()
    done = 0
    for f in frames:
        dest = out / f"{f:05d}.png"
        if dest.exists():
            continue
        scene.frame_set(f)
        scene.render.filepath = str(dest)
        bpy.ops.render.render(write_still=True)
        done += 1
    print(f"SHOT {a.shot}: rendered {done} frames in {time.time() - t0:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
