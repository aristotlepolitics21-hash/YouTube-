"""Build one episode end to end: python3 make.py epNN [stage]
stages: tts, timing, fetch, preview, render, assemble, thumb, package, all"""
import os, sys, json, ssl, asyncio, subprocess, wave, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUTDIR = "/home/user/videos"
FPS, SR = 25, 48000
LEAD, GAP, TAIL = 0.45, 0.32, 0.75
VOICE = "en-GB-RyanNeural"


def spec_of(epdir):
    import importlib.util
    s = importlib.util.spec_from_file_location("ep", os.path.join(epdir, "spec.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def split(s):
    return s.split(" || ", 1) if " || " in s else (s, s)


def beats(m):
    return [(b[0], b[1], b[2] if len(b) > 2 else {}) for b in m.BEATS]


def fname(m):
    return f"Ep{m.EP['n']:02d}_{m.EP['name'].replace(' ', '_')}"


def tts(epdir, m):
    import edge_tts, edge_tts.communicate as c
    ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
    c._SSL_CTX = c.SSL_CTX = ctx
    try:
        import edge_tts.network as n
        n.SSL_CTX = ctx
    except ImportError:
        pass
    d = os.path.join(epdir, "tts"); os.makedirs(d, exist_ok=True)
    sem = asyncio.Semaphore(6)

    async def one(key, text):
        wav = f"{d}/{key}.wav"
        if os.path.exists(wav):
            return
        mp3 = f"{d}/{key}.mp3"
        async with sem:
            for a in range(5):
                try:
                    await edge_tts.Communicate(text, VOICE, rate="-4%").save(mp3); break
                except Exception:
                    await asyncio.sleep(2 + a * 3)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", str(SR), "-ac", "1", "-af",
                        "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse", wav], check=True)
        os.remove(mp3)

    async def main():
        await asyncio.gather(*[one(f"b{bi:02d}_s{si:02d}", split(s)[1]) for bi, (k, sents, p) in enumerate(beats(m)) for si, s in enumerate(sents)])
    asyncio.run(main())


def timing(epdir, m):
    def rd(p):
        with wave.open(p) as w:
            return np.frombuffer(w.readframes(w.getnframes()), np.int16)
    os.makedirs(os.path.join(epdir, "audio"), exist_ok=True)
    out, tl = [], 0.0
    for bi, (kind, sents, p) in enumerate(beats(m)):
        segs, t, ch = [], LEAD, []
        for si, s in enumerate(sents):
            a = rd(f"{epdir}/tts/b{bi:02d}_s{si:02d}.wav"); d = len(a) / SR
            segs.append((t, a)); ch.append({"text": split(s)[0], "t0": t, "t1": t + d})
            t += d + GAP
        if sents:
            dur = t - GAP + TAIL + (1.0 if kind in ("chart", "bars") else 0) + p.get("hold", 0)
        else:
            dur = 3.5 if kind.startswith("act:") else 4.5 if kind == "title" else 7.0
        n = round(dur * FPS); dur = n / FPS
        buf = np.zeros(round(dur * SR), np.int16)
        for t0, a in segs:
            i = round(t0 * SR); buf[i:i + len(a)] = a[:len(buf) - i]
        with wave.open(f"{epdir}/audio/b{bi:02d}.wav", "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(buf.tobytes())
        out.append({"i": bi, "name": kind if kind.startswith("act:") else f"{kind}{bi}", "kind": "act" if kind.startswith("act:") else kind,
                    "p": p, "frames": n, "dur": dur, "start": tl, "sents": ch})
        tl += dur
    json.dump(out, open(f"{epdir}/timing.json", "w"), indent=1)
    return tl


def queries(m):
    qs = []
    for kind, sents, p in beats(m):
        qs += p.get("qs") or ([p["q"]] if p.get("q") else [])
        if p.get("bg", {}).get("q"):
            qs.append(p["bg"]["q"])
    if m.EP.get("thumb", {}).get("bg", {}).get("q"):
        qs.append(m.EP["thumb"]["bg"]["q"])
    return qs


def fetch(epdir, m):
    from media import find_photos
    return [q for q in queries(m) if not find_photos(q, 1)]


def credits(m):
    from media import find_photos
    seen, out = set(), []
    for q in queries(m):
        for r in find_photos(q, 1):
            if r["title"] not in seen:
                seen.add(r["title"]); out.append(r)
    return out


def render(epdir, workers=4):
    T = json.load(open(f"{epdir}/timing.json"))
    os.makedirs(f"{epdir}/clips", exist_ok=True)
    todo = [b for b in T if not os.path.exists(f"{epdir}/clips/b{b['i']:02d}.mp4")]
    wgt = lambda b: b["frames"] * (6 if b["kind"] == "fly" else 1)
    bins = [[] for _ in range(workers)]; load = [0] * workers
    for b in sorted(todo, key=lambda b: -wgt(b)):
        k = load.index(min(load)); bins[k].append(str(b["i"])); load[k] += wgt(b)
    procs = [subprocess.Popen([sys.executable, os.path.join(HERE, "engine.py"), epdir, ",".join(x)], stdout=open(f"{epdir}/render.log", "a"),
                              stderr=subprocess.STDOUT, cwd=HERE) for x in bins if x]
    for p in procs:
        p.wait()
    return [b["i"] for b in T if not os.path.exists(f"{epdir}/clips/b{b['i']:02d}.mp4")]


def music(epdir, dur, seed):
    from scipy.signal import butter, lfilter
    t = np.arange(int(dur * SR)) / SR
    hz = lambda m_: 440 * 2 ** ((m_ - 69) / 12)
    prog = [[[57, 64, 69, 72], [53, 60, 65, 69], [48, 55, 64, 67], [55, 62, 67, 71]],
            [[50, 57, 62, 65], [46, 53, 58, 62], [53, 60, 65, 69], [48, 55, 60, 64]],
            [[52, 59, 64, 67], [48, 55, 60, 64], [55, 62, 67, 71], [50, 57, 62, 66]]][seed % 3]
    L = 9.0; out = np.zeros(len(t))
    for k in range(int(dur / L) + 2):
        c = prog[k % 4]; t0 = k * L
        i0, i1 = int(max(0, t0 - 2) * SR), int(min(dur, t0 + L + 3) * SR)
        if i0 >= len(t):
            break
        tt = t[i0:i1] - t0
        env = np.clip((tt + 2) / 3, 0, 1) * np.clip((L + 3 - tt) / 3, 0, 1)
        sig = sum(np.sin(2 * np.pi * hz(m_ + dd) * tt + dd * 7) * (0.6 if dd else 1) for m_ in c for dd in (-0.12, 0, 0.12))
        out[i0:i1] += (sig + 0.9 * np.sin(2 * np.pi * hz(c[0] - 12) * tt)) * env
    b, a = butter(2, 900 / (SR / 2)); out = lfilter(b, a, out)
    out /= np.abs(out).max() + 1e-9
    out *= np.clip(t / 3, 0, 1) * np.clip((dur - t) / 4, 0, 1) * 0.9
    with wave.open(f"{epdir}/audio/music.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())


def assemble(epdir, m):
    T = json.load(open(f"{epdir}/timing.json"))
    music(epdir, T[-1]["start"] + T[-1]["dur"], m.EP["n"])
    open(f"{epdir}/clips.txt", "w").write("".join(f"file '{epdir}/clips/b{b['i']:02d}.mp4'\n" for b in T))
    open(f"{epdir}/audio.txt", "w").write("".join(f"file '{epdir}/audio/b{b['i']:02d}.wav'\n" for b in T))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{epdir}/audio.txt", "-c", "pcm_s16le", f"{epdir}/narration.wav"], check=True)
    os.makedirs(OUTDIR, exist_ok=True)
    out = f"{OUTDIR}/{fname(m)}.mp4"
    fc = ("[1:a]aformat=channel_layouts=mono,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume=1.6,asplit=2[v][sc];"
          "[2:a]volume=0.32[m];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=600[md];"
          "[v][md]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aformat=channel_layouts=stereo[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{epdir}/clips.txt", "-i", f"{epdir}/narration.wav", "-i", f"{epdir}/audio/music.wav",
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    return out


def thumb(epdir, m):
    from PIL import Image, ImageDraw
    from core import font
    from sat import sat_map
    import engine
    engine.EPMOD = m
    E, th = m.EP, m.EP["thumb"]
    TW, TH = 2560, 1440
    bg = th.get("bg", {"c": E["center"]})
    if bg.get("q") and engine.photo(bg["q"])[0] is not None:
        img = engine.photo(bg["q"])[0].resize((TW, TH), Image.LANCZOS)
        img = Image.fromarray((np.asarray(img).astype(np.float32) * bg.get("dim", 0.75)).astype(np.uint8))
    else:
        c = bg.get("c", E["center"])
        proj, im = sat_map(*c)
        engine.highlight(ImageDraw.Draw(im, "RGBA"), proj, E["a3"], tuple(E["accent"]), 1.0, 0.18, 6)
        img = im.resize((TW, TH), Image.LANCZOS)
    grad = np.clip(1 - np.linspace(0, 1, TW) * 1.4, 0, 1)[None, :, None] * 0.55
    img = Image.fromarray((np.asarray(img).astype(np.float32) * (1 - grad)).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    y = 110
    for txt, colr, size in th["lines"]:
        d.text((100, y), txt, font=font(size, "Black"), fill=tuple(colr), stroke_width=max(10, size // 18), stroke_fill=(0, 0, 0))
        y += int(size * 1.08)
    os.makedirs(f"{OUTDIR}/thumbnails", exist_ok=True)
    p = f"{OUTDIR}/thumbnails/{fname(m)}.png"
    img.resize((1280, 720), Image.LANCZOS).save(p, optimize=True)
    return p


def package(epdir, m):
    T = json.load(open(f"{epdir}/timing.json"))
    E = m.EP
    f = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
    total = f(T[-1]["start"] + T[-1]["dur"])
    ch = [f"0:00 {E['chap0']}"] + [f"{f(b['start'])} {b['name'].split(':', 2)[2]}" for b in T if b["kind"] == "act"]
    tease = [b for b in T if b["p"].get("tease")]
    if tease:
        ch.append(f"{f(tease[0]['start'])} Next episode")
    out = [f"# Ep {E['n']}: {E['name']} — Full Package", "", f"{E['logline']} Runtime {total}.", "", "## Title options", ""]
    out += [f"{i + 1}. {t}" for i, t in enumerate(E["titles"])]
    out += ["", "## Thumbnail", "", f"`thumbnails/{fname(m)}.png`: " + " / ".join(l[0] for l in E["thumb"]["lines"]), "",
            "## Description", "", E["desc"], "", f"Episode {E['n']} of our series on why wealth concentrates in certain places. Comment the country you want us to decode next.", "",
            "## Chapters", ""] + ch + ["", "## Tags", "", E["tags"], "", "## Script", ""]
    for kind, sents, p in beats(m):
        if kind.startswith("act:"):
            out += [f"### Act {kind.split(':')[1]}: {kind.split(':', 2)[2]}", ""]
        elif sents:
            out += [" ".join(split(s)[0] for s in sents), ""]
    out += ["## Credits (paste into the YouTube description)", ""]
    out += [f"- {r['title'].replace('File:', '')}: {r['artist']}, {r['license']}, Wikimedia Commons ({r['url']})" for r in credits(m)]
    out += ["- Satellite imagery: contains modified Copernicus Sentinel data (ESA); NASA Blue Marble and Black Marble (public domain)",
            "- Elevation: AWS Terrain Tiles (SRTM and other public-domain sources); borders: Natural Earth", "",
            "## Data sources and facts to verify", ""] + [f"- {s}" for s in E.get("sources", [])] + [""]
    p = f"{OUTDIR}/{fname(m)}_Package.md"
    open(p, "w").write("\n".join(out))
    return p


def cleanup(epdir):
    import shutil
    for d in ("clips",):
        shutil.rmtree(os.path.join(epdir, d), ignore_errors=True)


if __name__ == "__main__":
    epdir = os.path.join(HERE, sys.argv[1])
    m = spec_of(epdir)
    stage = sys.argv[2] if len(sys.argv) > 2 else "all"
    t0 = time.time()
    if stage in ("tts", "all"):
        tts(epdir, m)
    if stage in ("tts", "timing", "all"):
        print("duration", round(timing(epdir, m), 1), flush=True)
    if stage in ("fetch", "all"):
        print("missing photos:", fetch(epdir, m), round(time.time() - t0), flush=True)
    if stage in ("render", "all"):
        print("render missing:", render(epdir), round(time.time() - t0), flush=True)
    if stage in ("assemble", "all"):
        print(assemble(epdir, m), round(time.time() - t0), flush=True)
    if stage in ("thumb", "all"):
        print(thumb(epdir, m))
    if stage in ("package", "all"):
        print(package(epdir, m))
