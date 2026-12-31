# The 1999 World Cup semi-final tie, Australia v South Africa: Hindi vertical short (3D CG)

About 52 s, 1080x1920, 24 fps, opening on the cover for 0.4 s. Own script on the TRAP plan (Tease, Re-hook, Answer late, Push to next), Hindi narration (Speko, Google voice "Charon"), captions, synthesised music and effects.
Characters are generic CG people, not likenesses. Ground, kits, strokes and gestures are a reconstruction, and the kit colours (Australia yellow, South Africa green) come from general knowledge, not from a page listed below.

    cd src
    python narrate.py raw.wav                 # pauses trimmed, caption timings -> ../audio
    ./all.sh /root/work/semiframes 576 8      # render every shot (resumable)
    python finish.py ../final/SA-1999-Semi-Final-CG-Hindi.mp4

`edg99.py`: cast, kits, flags, scoreboard, left-handed batting, helpers. `semishots.py`: shots. `semitable.py`: timing. Uses the toolkits of the earlier shorts next to this folder; see their READMEs for setup and credits.

Facts
- 17 June 1999, Edgbaston; 213 v 213; Warne 4/29; nine to win off the last over with one wicket left; two fours, then the run-out with Donald's bat dropped; both sides on 6 Super Six points, Australia second, South Africa third: https://en.wikipedia.org/wiki/1999_Cricket_World_Cup_2nd_semi-final
- Ball before: Donald well short of the crease, Lehmann's throw missed; Fleming rolled the ball to Gilchrist: https://www.cricket.com.au/news/3283198/
- Australia through by finishing higher in the Super Six table: John Polack's CricInfo report, https://i.imgci.com/db/ARCHIVE/WORLD_CUPS/WC99/SCORECARDS/FINALS/AUS_RSA_WC99_ODI-SEMI2_17JUN1999_CI_MR.html
- Why he did not run: writers' accounts (watching the ball, crowd noise: Wikipedia; The Cricket Monthly, seen as a search excerpt only). No quote from Donald saying this was found.
- Next video (last ball rolled along the ground, 1 February 1981): https://en.wikipedia.org/wiki/Underarm_bowling_incident_of_1981
