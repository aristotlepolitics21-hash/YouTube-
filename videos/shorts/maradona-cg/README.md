# Maradona and the "Hand of God", 1986: Hindi vertical short (3D CG)

About 62 s, 1080x1920, 24 fps, opening on the cover for 0.4 s. TRAP plan (Tease, Re-hook, Answer late, Push to next), Hindi narration (Speko, Google voice "Charon"), captions, synthesised music and effects.
Generic CG people, not likenesses; no real badges. Player positions, the stadium and England's shorts and socks are a reconstruction.

    cd src
    python narrate.py --text               # the script, to synthesise as raw.wav
    python narrate.py raw.wav              # pauses, tempo, caption timings -> ../audio (needs faster-whisper)
    ./all.sh /root/work/mframes 576 8      # render every shot (resumable)
    python finish.py ../final/Maradona-1986-CG-Hindi.mp4

`kit86.py`: kits, flags, the leap, the run. `mshots.py`: shots. `mtable.py`: timing. Uses the toolkits in the other `*-cg/src` folders; see their READMEs for setup and credits.

Facts: https://en.wikipedia.org/wiki/The_Hand_of_God , https://en.wikipedia.org/wiki/Argentina_v_England_(1986_FIFA_World_Cup) ,
https://www.fourfourtwo.com/news/referee-ali-bin-nasser-recalls-maradonas-hand-of-god-goal-applying-fifas-instructions-i-was-obliged-to-give-the-goal (the referee's doubt) ,
https://www.uefa.com/uefaeuro/history/news/0253-0d818e7ae229-235c7915f403-1000--30-years-on-maradonas-hand-of-god/ ("Come and hug me")
