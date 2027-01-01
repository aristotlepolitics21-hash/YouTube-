"""Remove shimmer, composite the clips that are missing or out of date, join them with the soundtrack, write the subtitles, and check the result."""
import subprocess, os, sys, glob; from concurrent.futures import ThreadPoolExecutor; from timeline import SHOTS, TOTAL
miss = {s: SHOTS[s]["frames"] - len(glob.glob(f"build/frames/{s}/[0-9][0-9][0-9][0-9][0-9].png")) for s in SHOTS}; miss = {s: n for s, n in miss.items() if n}
if miss: sys.exit(f"frames missing: {miss}")
pngs = lambda d, s: glob.glob(f"build/{d}/{s}/[0-9][0-9][0-9][0-9][0-9].png")
def rough(s): q = pngs("steady", s); return len(q) < SHOTS[s]["frames"] or min(map(os.path.getmtime, q)) < max(map(os.path.getmtime, pngs("frames", s)))
each = lambda script, L: list(ThreadPoolExecutor(4).map(lambda s: subprocess.run([sys.executable, f"src/{script}.py", s], check=True), sorted(L, key=lambda s: -SHOTS[s]["frames"])))
def old(s):
    c = f"build/clips/{s}.mp4"; return not os.path.exists(c) or os.path.getmtime(c) < max(map(os.path.getmtime, pngs("steady", s) + [f"build/overlay/{s}.json", "src/compose.py"]))
each("steady", filter(rough, SHOTS)); each("compose", filter(old, SHOTS))
open("build/list.txt", "w").write("".join(f"file 'clips/{s}.mp4'\n" for s in SHOTS)); out = "final/hydraulic-excavator.hi.mp4"
subprocess.run(f"ffmpeg -v error -y -f concat -safe 0 -i build/list.txt -i build/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -maxrate 18M -bufsize 36M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart {out}", shell=True, check=True)
print(subprocess.run(f"ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -show_entries format=size -of compact {out}", shell=True, capture_output=True, text=True).stdout, "expected", TOTAL, "s,", sum(s["frames"] for s in SHOTS.values()), "frames")
