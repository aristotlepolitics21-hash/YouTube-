# Messi: why did he quit? (Hindi, 3D, vertical)

A one-minute life story built and rendered in Blender (Cycles, `bpy`), in the TRAP order: tease, re-hook, answer late, push to next.
Everyone on screen is a generic CG person, not a likeness. No club or tournament logos.

- `src/barrio.py` cast, kits, sets, props; `src/mshots.py` the 26 shots and the cover; `src/mtable.py` shot lengths, from the narration
- `src/narrate.txt` the script and voice settings; `src/finish.py` captions, synthesised music and sound, final mp4
- Uses `../ronaldo-story-cg` and the toolkits it builds on (set-up steps are in the Pele README)

```
./all.sh /root/work/mframes 576 4        # renders every frame, keeps existing ones
python finish.py ../final/messi-story-hindi.mp4
```

## Facts used
- 26 June 2016, Copa America final: 0-0 v Chile, lost 4-2 on penalties, Messi missed his and wept, then said "the national team is over for me" (Sky Sports, NPR, FIFA). He reversed the decision in August 2016 (FIFA). He retired from the national team again on 31 August 2026, so the cover and first caption say 2016.
- Finals lost by then: Copa 2007, World Cup 2014, Copa 2015, Copa 2016.
- Born 1987 in Rosario. Growth hormone deficiency found at about 10-11 (sources differ), injections in the legs every night, roughly 900-1,000 US dollars a month. Barcelona's napkin promise is dated 14 December 2000, when he was 13 (Sports Illustrated, ESPN).
- 91 goals in 2012 (Guinness World Records); eight Ballons d'Or.
- Copa America 2021 (1-0 v Brazil) was his first major senior trophy with Argentina. World Cup final 2022: 3-3 v France, two Messi goals, 4-2 on penalties.
- 937 official career goals as of 26 December 2026. Update the number if posting later.
- Not mentioned: Argentina lost the 2026 final 1-0 to Spain, so the script does not call him the current champion.
