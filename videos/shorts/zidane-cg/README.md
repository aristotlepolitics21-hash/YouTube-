# Zidane's headbutt, World Cup final 2006: Hindi vertical short (3D CG)

About 65 s, 1080x1920, 24 fps, opening on the cover for 0.4 s. TRAP plan (Tease, Re-hook, Answer late, Push to next), Hindi narration (ElevenLabs), captions, synthesised music and effects.
Generic CG people, not likenesses; no real badges. The stadium and player positions are a reconstruction.

    cd src
    python narrate.py                      # narration + caption timings -> ../audio
    ./all.sh /root/work/zframes 576 8      # render every shot (resumable)
    python finish.py ../final/Zidane-2006-CG-Hindi.mp4

`kit06.py`: kits, stadium, walking, the headbutt. `zshots.py`: shots. `ztable.py`: timing. Uses the toolkits in the other `*-cg/src` folders; see their READMEs for setup and credits.

Facts: https://en.wikipedia.org/wiki/2006_FIFA_World_Cup_final , https://www.aljazeera.com/news/2006/7/20/zidane-suspended-over-head-butt ,
https://www.espn.com.au/football/story/_/id/37479167/mentioned-sister (what was said, in Materazzi's own account) , https://www.dawn.com/news/201050 (fourth official)
