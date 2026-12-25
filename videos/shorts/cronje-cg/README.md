# Hansie Cronje: Hindi vertical short (3D CG)

About 60 s, 1080x1920, 24 fps. Own script, Hindi narration (ElevenLabs), Hinglish captions, synthesised music and effects.
Characters are generic CG people, not likenesses; kits carry no real badges.

    cd src
    python narrate.py                      # narration + word timings -> ../audio
    ./all.sh /root/work/cframes 576 8      # render every shot (resumable)
    python finish.py ../final/Cronje-CG-Hindi.mp4

Uses the toolkit in `../pele-cg/src` (people, animation, sets) and its setup; see that README for asset credits.
Extra CMU mocap clips: 82_11 105_13 18_08 19_08 113_21 (the `skeleton` files, baked with `mocap_bake.py`).
