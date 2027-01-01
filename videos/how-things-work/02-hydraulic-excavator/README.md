# How a hydraulic excavator works (Hindi, vertical, 58 s)

Blender (Cycles) model and animation, all generated from code in `src/`. Shares the geometry helpers in `../01-tunnel-boring-machine/src`.

1. `fetch_assets.py`: CC0 skies and ground textures; `bake_operator.py`: seated operator (needs the repo's CC0 human bundle)
2. `timing.py`: tightens `audio/voice.flac` and writes word times (needs `audio/words.json`, a whisper word-level transcript of it)
3. `render.py all --data`: label positions; `render_all.sh`: all 1,744 frames at 720x1280, 30 real frames a second (resumable, about 2 hours on 4 cores)
4. `sound.py`: effects, score and mix; `subs.py`: subtitles; `finish.py`: shimmer removal (`steady.py`), 1080x1920 clips with captions and labels, final join

Machine and arm linkage: `model.py`, `kin.py`. Cut-open pump, valve and cylinder: `inner.py`. Ground, falling earth, dust: `env.py`. Shots: `shots.py`; cut points: `timeline.py`. Dimensions follow a 22-tonne class machine (sources in `final/youtube.hi.md`).
