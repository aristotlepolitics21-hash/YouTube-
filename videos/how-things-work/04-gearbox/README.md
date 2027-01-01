# How a manual gearbox works (Hindi, vertical, 59 s)

Blender (Cycles) model and animation, all generated from code in `src/`. Shares the geometry helpers in `../01-tunnel-boring-machine/src`.

1. `fetch_assets.py`: CC0 studio light
2. `timing.py`: tightens `audio/voice.flac` and writes word times (needs `audio/words.json`)
3. `render.py all --data`: label positions; `render_all.sh`: all frames at 720x1280, 30 real frames a second (resumable)
4. `sound.py`: effects, score and mix; `subs.py`: subtitles; `finish.py`: shimmer removal (`steady.py`), 1080x1920 clips with captions and labels, final join

Gearbox: `model.py`, a three-shaft constant-mesh five-speed with helical gears, sliding sleeves and brass blocker rings. Teeth, main shaft / lower shaft: input 22/34, 3rd 26/29, 2nd 31/23, 1st 34/15, 5th 20/37, giving 3.50, 2.08, 1.39, 1.00 and 0.84. `shots.py` holds the shots and `Drive`, which works out every rotation from the tooth counts and lines the teeth up before a sleeve goes in. Reverse and the clutch are left out. Cut points: `timeline.py`. Sources: `final/youtube.hi.md`.
