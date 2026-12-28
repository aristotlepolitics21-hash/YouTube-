# Kapil Dev's catch, World Cup final 1983: Hindi vertical short (3D CG)

About 55 s, 1080x1920, 24 fps, opening on the cover for 0.4 s. Own script on the TRAP plan (Tease, Re-hook, Answer late, Push to next), Hindi narration (Speko, Google voice "Charon"), captions, synthesised music and effects.
Characters are generic CG people, not likenesses. Ground, pavilion, strokes and gestures are a reconstruction; the West Indies flag is simplified. White clothing and a red ball, as in the 1983 World Cup.

    cd src
    python narrate.py raw.wav                   # pauses trimmed, caption timings -> ../audio
    ./all.sh /root/work/catchframes 576 8       # render every shot (resumable)
    python finish.py ../final/Kapil-Catch-1983-CG-Hindi.mp4

`lords83.py`: cast, Lord's, right-arm bowling, helpers. `catchshots.py`: shots. `catchtable.py`: timing. Uses the toolkits in `../kapil-cg/src`, `../maradona-cg/src`, `../zidane-cg/src`, `../akram-cg/src`, `../cronje-cg/src`, `../pele-cg/src`; see their READMEs for setup and credits.

Facts
- Scores, bowlers, dismissals, clothing: https://en.wikipedia.org/wiki/1983_Cricket_World_Cup_final , https://en.wikipedia.org/wiki/1983_Cricket_World_Cup
- 33 from the first 27 balls, Kapil running back, spectators on the field: https://www.thecricketmonthly.com/story/1174869/the-slaying-of-a-dragon
- 15 to 20 yards: Sportskeeda's account; an estimate, not a measurement.
- "One more over": Kapil Dev's own later account, reported by https://scroll.in/field/965624/scroll_in (seen as a search excerpt only; the page could not be opened). The Hindi line is a paraphrase.
- Next video (last ball rolled along the ground, 1 February 1981): https://en.wikipedia.org/wiki/Underarm_bowling_incident_of_1981
