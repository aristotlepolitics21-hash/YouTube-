# Wasim Akram, 1992 World Cup final: English vertical short (3D CG)

About 55 s, 1080x1920, 24 fps, opening on the cover for 0.4 s. Own script, English narration (ElevenLabs), captions, synthesised music and effects.
Characters are generic CG people, not likenesses. Kits follow the 1992 colours and shoulder bands, with country name and player names;
the flag on the chest is an added design choice, not confirmed as part of the original shirt.

    cd src
    python narrate.py                      # narration + word timings -> ../audio
    ./all.sh /root/work/aframes 576 8      # render every shot (resumable)
    python finish.py ../final/Akram-1992-CG-English.mp4
    python narrate_hi.py; python finish.py ../final/Akram-1992-CG-Hindi.mp4 --hi   # Hindi voice, same pictures

`kit92.py`: kits, flags, night ground, wicket, bowling and batting movement, ball paths. `ashots.py`: shots. `atable.py`: timing.
Uses the toolkits in `../pele-cg/src` and `../cronje-cg/src`; see their READMEs for setup and asset credits.
Extra CMU mocap clips: 124_01 124_07 (the `skeleton` files, baked with `mocap_bake.py`).

Facts: https://en.wikipedia.org/wiki/1992_Cricket_World_Cup_final ,
https://www.espncricinfo.com/series/benson-hedges-world-cup-1991-92-60924/england-vs-pakistan-final-65156/full-scorecard ,
https://www.wisden.com/cricket-news/wisdens-odi-spells-of-the-1990s-nos-5-2 ,
https://www.icc-cricket.com/news/classic-world-cup-kits-1992
