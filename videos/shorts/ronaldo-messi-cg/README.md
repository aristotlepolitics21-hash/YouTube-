# Ronaldo vs Messi: English vertical short (3D CG)

About 49 s, 1080x1920, 24 fps, opening on the cover for 0.4 s. Six rounds, ending 3-3 so viewers pick. Own script, English narration (ElevenLabs), captions, live scoreboard, synthesised music and effects.
Characters are generic CG people, not likenesses. Kits and trophies are generic, with no real crests or logos.

    cd src
    python narrate.py                      # narration + word timings -> ../audio
    ./all.sh /root/work/rframes 576 8      # render every shot (resumable)
    python finish.py ../final/Ronaldo-vs-Messi-3D-Instagram.mp4

`duel.py`: players, kits, night ground, props. `rshots.py`: shots. `rtable.py`: timing.
Uses the toolkits in `../pele-cg`, `../cronje-cg`, `../akram-cg` (copied from branch `claude/keen-goodall-s8p9wq`); see their READMEs for setup and asset credits.
Mocap GLBs: huggingface.co/datasets/codepawl/cmu-mocap-glb, `skeleton` folder. Extra clips: 10_04 113_21.

## Facts (as of 26 December 2026)
| round | Ronaldo | Messi |
|---|---|---|
| Career goals | 992 | 937 |
| Ballon d'Or | 5 | 8 |
| Champions League titles | 5 | 4 |
| World Cup titles | 0 | 1 (2022) |
| International goals | 146 | 126 |
| World Cup goals | 11 | 21 |

Sources: https://messixronaldo.com/ , https://en.wikipedia.org/wiki/Messi%E2%80%93Ronaldo_rivalry ,
https://en.wikipedia.org/wiki/List_of_FIFA_World_Cup_top_goalscorers . Career and international goals change with every match: recheck before posting later.

## Hindi version
`src/narrate_hi.py` records the Hindi voice and places each line on the English film's timing; then, from `src`:
`python finish.py ../final/Ronaldo-vs-Messi-3D-Hindi-Instagram.mp4 --hi` (same frames, Hindi captions and round names; needs the Mukta ExtraBold font in `/root/.fonts`).
