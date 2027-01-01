import sys, glob, os
from PIL import Image, ImageDraw
d, out, cols, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); ids = sys.argv[5].split(",")
fs = [(i, f) for i in ids for f in sorted(glob.glob(f"{d}/{i}/*.png")) if "tmp" not in f]; h = w * 9 // 16
S = Image.new("RGB", (cols * w, -(-len(fs) // cols) * h))
for k, (i, f) in enumerate(fs):
    im = Image.open(f).convert("RGB").resize((w, h)); ImageDraw.Draw(im).text((6, 4), i + " " + os.path.basename(f)[:5], fill=(255, 255, 0)); S.paste(im, (k % cols * w, k // cols * h))
S.save(out)
