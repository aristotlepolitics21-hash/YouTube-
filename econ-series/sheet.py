import sys
from PIL import Image
fs = sys.argv[2:]; w, h = 960, 540
s = Image.new("RGB", (w * 2, h * ((len(fs) + 1) // 2)))
for i, f in enumerate(fs):
    s.paste(Image.open(f).resize((w, h)), ((i % 2) * w, (i // 2) * h))
s.save(sys.argv[1], quality=82)
