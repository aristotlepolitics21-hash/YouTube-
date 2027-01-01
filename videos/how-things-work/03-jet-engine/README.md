# How a jet engine works (Hindi, vertical, 60 s)

Blender (Cycles) model and animation, all generated from code in `src/`. Shares the geometry helpers in `../01-tunnel-boring-machine/src`.

1. `fetch_assets.py`: CC0 skies and runway texture
2. `timing.py`: tightens `audio/voice.flac` and writes word times (needs `audio/words.json`)
3. `render.py all --data`: label positions; `render_all.sh`: all frames at 720x1280, 30 real frames a second (resumable, about 2.5 hours on 4 cores)
4. `sound.py`: effects, score and mix; `subs.py`: subtitles; `finish.py`: shimmer removal (`steady.py`), 1080x1920 clips with captions and labels, final join

Engine, moving air, flame and aircraft: `model.py`. Shots, cooled turbine blade: `shots.py`; cut points: `timeline.py`. Sizes and stage counts follow the CFM56-7B class (sources in `final/youtube.hi.md`).
