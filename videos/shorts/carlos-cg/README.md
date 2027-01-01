# Roberto Carlos free kick, Lyon 1997 (Force & Form)

`carlos-freekick-short.mp4`: 1080x1920, 24 fps, 61 s, Hindi voice, Roman-Hindi captions, opens on the cover for 0.4 s.
TRAP: the ball is going wide -> straight at goal from 35 m? -> the bend explained late (spin, then distance) -> Dhoni and Joginder next.

Sources: FourFourTwo (ball boy, post), Sky Sports (four-man wall, goalkeeper did not move), Physics World and the 2010
"spinning ball spiral" paper (why it bends more at the end), ESPN 2017 ("until this day I don't know how I did that").
The airflow and the 17 m comparison are simplified visual demonstrations. Players are generic 3D people, not likenesses.
Motion data: mocap.cs.cmu.edu, funded by NSF EIA-0196217. The last 5 s reuse the Dhoni scene of `yuvraj-cg`.

Build: `src/all.sh OUT 720 10` (resumable), then `src/finish.py out.mp4 OUT`. Needs the sibling toolkits named in `src/lyon97.py`.
