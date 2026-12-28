# Kapil Dev 175*, 1983: Hindi vertical short (3D CG)

About 57 s, 1080x1920, 24 fps, opening on the cover for 0.4 s. Own script on the TRAP plan (Tease, Re-hook, Answer late, Push to next), Hindi narration (ElevenLabs), captions, synthesised music and effects.
Characters are generic CG people, not likenesses. The 1983 World Cup was played in white clothing with a red ball. Ground, scoreboard and strokes are a reconstruction: the innings was not filmed.

    cd src
    python narrate.py                      # narration + caption timings -> ../audio
    ./all.sh /root/work/kframes 576 8      # render every shot (resumable)
    python finish.py ../final/Kapil-1983-CG-Hindi.mp4

`kit83.py`: whites, ground, scoreboard, strokes. `kshots.py`: shots. `ktable.py`: timing. Uses the toolkits in `../akram-cg/src`, `../cronje-cg/src`, `../pele-cg/src`; see their READMEs for setup and credits.

Facts: https://i.imgci.com/db/ARCHIVE/WORLD_CUPS/WC83/GROUP-B/IND_ZIM_WC83_ODI20_18JUN1983.html ,
https://www.bcci.tv/news/article/the-knock-that-inspired-a-nation , https://en.wikipedia.org/wiki/1983_Cricket_World_Cup ,
https://inshorts.com/en/news/no-video-footage-available-of-indias-first-odi-century-1529312768147
