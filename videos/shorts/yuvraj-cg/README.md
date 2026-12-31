# Yuvraj Singh: six sixes, Durban 2007 (free 3D Short)

Vertical 1080x1920 Short, about 58 s, Hindi narration with Roman-Hindi captions. Built with Blender only, no paid video credits.
It is a **reconstruction**: the people are generic models (nobody's real face is copied), and the exact kit colours and floodlight layout could not be confirmed.

## Files
- `src/yuvtable.py` shot times, `src/durban07.py` stadium and cast, `src/yuvshots.py` the 26 shots and cover
- `src/prev.sh` test frames, `src/all.sh OUT WIDTH SPP` full render (resumable), `src/finish.py OUT.mp4` sound, captions, six-ball tracker, grade
- `src/narrate.py` cleans the voice, `audio/` narration and caption times

Needs the sibling toolkits in `videos/shorts/` on branch `claude/keen-goodall-s8p9wq`: semi99-cg, catch-cg, kapil-cg, akram-cg, maradona-cg, zidane-cg, cronje-cg, pele-cg.

## Facts used
- 19 Sep 2007, Durban: India 218/4, England 200/6, India won by 18 runs. Yuvraj 58 off 16, fifty in 12 balls, 36 off Stuart Broad's 19th over (ESPNcricinfo scorecard 287873, CricketArchive, Dawn, RTE).
- Dimitri Mascarenhas hit Yuvraj for five sixes in an over a few weeks earlier; after the sixth six Yuvraj looked at Flintoff, then Mascarenhas (Gulf News).
- Flintoff exchange: wording differs between tellings, so the narration says "according to Yuvraj" (CricTracker).
- Final, 24 Sep 2007, Johannesburg: India beat Pakistan by 5 runs, Joginder Sharma bowled the last over.

## Credits
People: MakeHuman / MPFB (CC0). Grass, ground, sky: CC0 textures.
Motion: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
