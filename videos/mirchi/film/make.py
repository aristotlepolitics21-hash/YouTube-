"""Join rendered frames, title and sound. python make.py FRAMES_DIR OUT.mp4"""
import sys, os, subprocess, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
fr, out = sys.argv[1:3]; here = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; tmp = os.path.join(fr, "_cut"); os.makedirs(tmp, exist_ok=True)
DUR = dict(a1=3, a2=3, a3=3, a4=3, a5=3, b1=4, b2=3, b3=5, b4=3, c1=3, c2=4, c3a=1.7, c3b=2.3, c4=4, d1=2, d2=5, d3=3, d4=4); i = 0
for f in glob.glob(tmp + "/*"): os.remove(f)
for s, d in DUR.items():
    n = round(d * 24); have = [f"{fr}/{s}/{k:04d}.png" for k in range(n)]; miss = [h for h in have if not os.path.exists(h)]
    if miss: sys.exit(f"{s}: {len(miss)} frames missing")
    for h in have: os.symlink(os.path.abspath(h), f"{tmp}/{i:05d}.png"); i += 1
print("frames", i, i / 24)
# title: chilli-red letters with a gold edge, scaled in
font = next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", *glob.glob("/usr/share/fonts/**/*Bold.ttf", recursive=True)) if os.path.exists(p)); sz = fr0 = Image.open(f"{tmp}/00000.png").size
for k in range(39):
    im = Image.new("RGB", (W, H), (6, 3, 2)); z = 1 + .28 * max(0, 1 - k / 4) + .0012 * k; F = ImageFont.truetype(font, int(196 * z)); d = ImageDraw.Draw(im); bb = d.textbbox((0, 0), "MIRCHI", font=F, stroke_width=7); x, y = (W - bb[2] + bb[0]) / 2 - bb[0], H / 2 - (bb[3] + bb[1]) / 2
    g = Image.new("RGB", (W, H)); ImageDraw.Draw(g).text((x, y), "MIRCHI", font=F, fill=(190, 40, 8), stroke_width=16, stroke_fill=(130, 30, 5)); im = Image.blend(im, Image.composite(g.filter(ImageFilter.GaussianBlur(34)), im, Image.new("L", (W, H), 255)), .8); d = ImageDraw.Draw(im); d.text((x, y), "MIRCHI", font=F, fill=(214, 30, 12), stroke_width=7, stroke_fill=(244, 178, 66))
    r = max(0, min(1, (k - 5) / 8)) * 330; d.line([(W / 2 - r, H / 2 + 165), (W / 2 + r, H / 2 + 165)], fill=(244, 178, 66), width=4); im.resize(sz, Image.LANCZOS).save(f"{tmp}/{i:05d}.png"); i += 1
subprocess.run([sys.executable, f"{here}/sound.py", f"{tmp}/mix.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{tmp}/%05d.png", "-i", f"{tmp}/mix.wav", "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:.45,eq=gamma=1.16:saturation=1.10:contrast=1.03,vignette=PI/11,format=yuv420p", "-c:v", "libx264", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M", "-preset", "medium", "-af", "loudnorm=I=-14:TP=-2:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", out], check=True)
