# Ronaldo: why did he cry? (Hindi, 3D, vertical)

A one-minute life story built and rendered in Blender (Cycles, `bpy`), in the TRAP order: tease, re-hook, answer late, push to next.
Everyone on screen is a generic CG person, not a likeness. No club or tournament logos.

- `src/story.py` cast, kits, sets, poses; `src/pshots.py` the 25 shots and the cover; `src/ptable.py` shot lengths, from the narration
- `src/narrate.txt` the script and voice settings; `src/finish.py` captions, synthesised music and sound, final mp4
- Uses the toolkits in `../ronaldo-messi-cg`, `../cronje-cg`, `../akram-cg` and `../pele-cg` (set-up steps are in the Pele README)

```
./all.sh /root/work/pframes 576 5        # renders every frame, keeps existing ones
python finish.py ../final/ronaldo-story-hindi.mp4
```

## Facts used
- Born 1985 in Funchal, Madeira; mother a cook, father a gardener. Joined Sporting in Lisbon in 1997, aged 12 by club records (he has said 11), and says he cried almost every day (The Players' Tribune, 2017, as quoted by Sky Sports and others).
- Racing heart found at 15, laser operation, training again some days later (his mother's 2009 account).
- Manchester United at 18 (August 2003); Real Madrid in 2009 for GBP 80 million; five Ballons d'Or; five Champions Leagues.
- Euro 2016 final: off injured and in tears after 25 minutes, came back before extra time to encourage the team; Eder scored in the 109th minute; 1-0, Portugal's first major title.
- 992 official career goals as of 26 December 2026. Update the number if posting later.
