"""Subtitle file: the same phrases as the on-screen captions."""
from compose import CAP
ts = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t * 1000) % 1000); ON = [g[0][1] for g in CAP]
open("final/hydraulic-excavator.hi.srt", "w").write("\n".join(f"{i + 1}\n{ts(max(0, g[0][1]))} --> {ts(min(g[-1], ON[i + 1] if i + 1 < len(ON) else 1e9))}\n{' '.join(w[0] for w in g[:-1])}\n" for i, g in enumerate(CAP)))
