"""Composite any missing clips (4 at a time), join them with the soundtrack, and check the result."""
import subprocess, os, sys; from concurrent.futures import ThreadPoolExecutor; from timeline import SHOTS, TOTAL, OUT, FPS
HI = os.environ.get("FILM_LANG") == "hi"; B = "build/hi" if HI else "build"
miss = [s for s in SHOTS if len([f for f in os.listdir(f"build/frames/{s}") if f.endswith(".png") and "tmp" not in f]) < SHOTS[s]["frames"]]
if miss: sys.exit(f"frames missing in {miss}")
todo = sorted((s for s in SHOTS if not os.path.exists(f"{B}/clips/{s}.mp4")), key=lambda s: -SHOTS[s]["frames"])
list(ThreadPoolExecutor(4).map(lambda s: subprocess.run([sys.executable, "src/compose.py", s], check=True), todo))
open(f"{B}/list.txt", "w").write("".join(f"file 'clips/{s}.mp4'\n" for s in SHOTS)); out = f"final/tunnel-boring-machine{'.hi' if HI else ''}.mp4"
subprocess.run(f"ffmpeg -v error -y -f concat -safe 0 -i {B}/list.txt -i {B}/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -maxrate 16M -bufsize 32M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart {out}", shell=True, check=True)
print(subprocess.run(f"ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -show_entries format=size -of compact {out}", shell=True, capture_output=True, text=True).stdout, "expected", TOTAL, sum(s["frames"] for s in SHOTS.values()) * OUT // FPS)
