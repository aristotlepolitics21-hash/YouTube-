import sys, glob, json; from PIL import Image; import compose as C; from timeline import SHOTS
ids = sys.argv[1].split(","); out = []; 
for s in ids:
    for f in sorted(glob.glob(f"build/prev/{s}/*.png")):
        k = int(f[-9:-4]) * 2; im = Image.open(f).convert("RGB").resize((1920, 1080)); o = C.overlay(s, json.load(open(f"build/overlay/{s}.json")), k, SHOTS[s]["frames"] * 2)
        if o: im.paste(o, (0, 0), o)
        out.append(im.resize((800, 450), Image.LANCZOS))
S = Image.new("RGB", (1600, 450 * ((len(out) + 1) // 2))); [S.paste(x, (i % 2 * 800, i // 2 * 450)) for i, x in enumerate(out)]; S.save(sys.argv[2])
