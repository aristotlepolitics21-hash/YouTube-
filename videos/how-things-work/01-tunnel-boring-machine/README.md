# How a tunnel boring machine works

Blender (Cycles) model and animation, all generated from code in `src/`.

1. `bake_people.py`: scale figures (needs the repo's CC0 human bundle)
2. `render.py all --res 1120x630 --spp 4`: frames at 15 fps (resumable); `render.py all --data`: label positions
   - Fast shots only: `render.py <shot,shot,...> --half --out build/half --res 1120x630 --spp 4` renders the in-between frames, so those shots run at a true 30 fps; the others are motion-interpolated from 15 fps
3. `align.py`, `subs.py`: word timings and subtitles; `sound.py`: score, effects and mix
4. `finish.py`: 30 fps 1080p clips, final join and checks
5. Hindi version (same frames and timing): `align_hi.py 1,2,...,13`, `place_hi.py` (sentences from `script_hi.py` set on the action), then `FILM_LANG=hi sound.py` and `FILM_LANG=hi finish.py`. On-screen text is in `labels_hi.py`; font Mukta (OFL) in `src/fonts/`

Shot timing lives in `timeline.py`, the script in `script.py`, the shots in `shots.py`, the machine in `model.py`.
