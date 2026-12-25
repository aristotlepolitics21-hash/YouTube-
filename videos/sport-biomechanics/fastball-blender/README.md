# 95 mph fastball Short: Blender version

Scripts that rebuild the 3D scenes for the 121 s fastball Short (Blender 5.3 `bpy`, MPFB add-on with its CC0 asset packs).

Order: `scene.py` -> `fin.py work/scene.blend work/final.blend` -> `pitcher.py` and `pitcher.py --bowl` -> `master.py` -> `rehair.py` -> `firm.py` (locks clothes to the body) -> `tweak.py` -> `fill.py` -> `hands.py` -> `hem.py` -> `run_full.sh` (resumable) -> `build.py OUT.mp4`.
`firm.py` reads `work/master_old.blend` and `hands.py` reads `work/master_firm.blend`; both are copies of `work/master.blend` taken just before that step.

- `shots.py`: camera, timing and framing for every shot
- `ov.py`: title, captions and physics graphics
- `words.json`: voiceover word timings (scripts expect it in `work/`)

Paths inside the scripts point at the original working folder and need changing. Rendered frames, .blend files and the source video are not stored here.
