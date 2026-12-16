"""Make an animated 3D Short from a short.json spec.

  python -m shorts3d.make_short videos/shorts/<name>/short.json [--preview] [--only-shots s01,s02]

Runs in the DocForge environment (Piper, Whisper, Pillow, FFmpeg). Each shot is
rendered by Blender in a separate process (the Blender Python environment given by
SHORTS3D_BLENDER_PYTHON, default /home/user/blender-venv/bin/python). Everything is
resumable: narration lines, rendered frames and encoded shots are reused when their
inputs haven't changed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

from docforge import media
from docforge.editor.audio import RATE, _pad_section, mood_family, whoosh
from docforge.subtitles.subtitles import align, load_16k, _whisper
from docforge.voiceover.tts import Kokoro, Piper

HERE = Path(__file__).resolve().parent
BLENDER_PY = os.environ.get("SHORTS3D_BLENDER_PYTHON", "/home/user/blender-venv/bin/python")
DEFAULT_BUNDLE = os.environ.get(
    "SHORTS3D_HUMAN_BUNDLE", str(Path("~/.cache/shorts3d/human_base_meshes_bundle.blend").expanduser()))
BUNDLE_URL = ("https://download.blender.org/demo/asset-bundles/human-base-meshes/"
              "human-base-meshes-bundle-v1.4.1.zip")


# ----------------------------------------------------------------- assets
def ensure_bundle(path: str) -> str:
    p = Path(path)
    if p.exists():
        return str(p)
    import io
    import zipfile
    import requests
    p.parent.mkdir(parents=True, exist_ok=True)
    print("downloading Blender Human Base Meshes bundle (CC0, ~50 MB)...", flush=True)
    r = requests.get(BUNDLE_URL, timeout=600)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        name = next(n for n in z.namelist() if n.endswith(".blend"))
        p.write_bytes(z.read(name))
    return str(p)


# ------------------------------------------------------------- narration
def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def read_pcm(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def narrate(spec: dict, work: Path) -> list[dict]:
    v = spec.get("voice", {})
    tts = None
    out = []
    for shot in spec["shots"]:
        text = shot["line"]
        key = hashlib.sha1(repr((text, v)).encode()).hexdigest()[:10]
        dest = work / "voice" / f"{shot['id']}_{key}.wav"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            if tts is None and v.get("engine") == "kokoro":
                tts = Kokoro(v.get("kokoro_voice", "am_michael"), v.get("dir", "~/.cache/docforge/voices"),
                             float(v.get("speed", 1.0)))
            tts = tts or Piper(v.get("piper_voice", "en_US-ryan-high"), v.get("dir", "~/.cache/docforge/voices"),
                               float(v.get("length_scale", 0.95)), float(v.get("sentence_silence", 0.15)))
            spoken = text
            for a, b in (v.get("pronunciations") or {}).items():
                spoken = spoken.replace(a, b)
            tts.synth(spoken, dest)
        out.append({"id": shot["id"], "wav": dest, "seconds": wav_seconds(dest)})
    return out


def timeline(spec: dict, voice: list[dict]) -> list[dict]:
    fps = spec.get("render", {}).get("fps", 24)
    gap = spec.get("gap_seconds", 0.12)
    lead = spec.get("lead_seconds", 0.25)
    chapter_gap = spec.get("chapter_gap_seconds", 0.8)
    t, plan = 0.0, []
    for i, (shot, v) in enumerate(zip(spec["shots"], voice)):
        start = t
        audio_at = start + (lead if i == 0 else chapter_gap if shot.get("chapter") else 0)
        end = audio_at + v["seconds"] + gap + shot.get("hold", 0)
        frames = max(12, round((end - start) * fps))
        end = start + frames / fps
        plan.append({"id": shot["id"], "start": start, "end": end, "frames": frames, "audio_at": audio_at,
                     "wav": str(v["wav"]), "seconds": v["seconds"], "still": bool(shot.get("still")),
                     "chapter": shot.get("chapter")})
        t = end
    return plan


# ---------------------------------------------------------------- render
def render_shots(spec_path: Path, spec: dict, plan: list[dict], work: Path, bundle: str, preview: bool,
                 only: set[str]) -> None:
    for p in plan:
        if only and p["id"] not in only:
            continue
        shot = next(s for s in spec["shots"] if s["id"] == p["id"])
        still = p["still"]
        hr = spec.get("still_render", {"width": 1920, "height": 1080, "samples": 16}) if still else {}
        sig = hashlib.sha1(json.dumps([shot["visual"], p["frames"], spec.get("render", {}), still, hr],
                                      sort_keys=True).encode()).hexdigest()[:10]
        out = work / "frames" / f"{p['id']}_{sig}"
        p["frames_dir"] = str(out)
        args = [BLENDER_PY, "-m", "shorts3d.render_shot", "--spec", str(spec_path), "--shot", p["id"],
                "--frames", str(p["frames"]), "--out", str(out), "--bundle", bundle]
        if still:
            p["still_frame"] = max(1, int(p["frames"] * shot.get("still_at", 0.6)))
            args += ["--width", str(hr["width"]), "--height", str(hr["height"]), "--samples", str(hr["samples"])]
        if preview:
            pick = [p["still_frame"]] if still else [1, max(1, p['frames'] // 2), p['frames']]
            args += ["--only", ",".join(map(str, pick))]
        elif still:
            if (out / f"{p['still_frame']:05d}.png").exists():
                continue
            args += ["--only", str(p["still_frame"])]
        elif out.exists() and len(list(out.glob("*.png"))) >= p["frames"]:
            continue
        env = {**os.environ, "PYTHONPATH": str(HERE.parent)}
        print(f"rendering {p['id']} ({p['frames']} frames{' preview' if preview else ''})...", flush=True)
        proc = subprocess.run(args, env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"Blender failed on {p['id']}:\n{proc.stderr[-2500:]}")
        print([l for l in proc.stdout.splitlines() if l.startswith("SHOT")][-1], flush=True)


def out_size(spec: dict) -> tuple[int, int]:
    return (1920, 1080) if spec.get("format") == "long" else (1080, 1920)


def encode_shots(spec: dict, plan: list[dict], work: Path) -> Path:
    fps = spec.get("render", {}).get("fps", 24)
    out_fps = spec.get("output_fps", 24)
    W, H = out_size(spec)
    parts = []
    for i, p in enumerate(plan):
        src = Path(p["frames_dir"])
        dest = work / "clips" / f"{src.name}.mp4"
        dest.parent.mkdir(parents=True, exist_ok=True)
        seconds = p["frames"] / fps
        n_out = max(1, round(seconds * out_fps))
        enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(out_fps),
               "-frames:v", str(n_out)]
        if p.get("still"):
            img = src / f"{p['still_frame']:05d}.png"
            if not img.exists():
                raise RuntimeError(f"{p['id']}: still frame not rendered")
            if not dest.exists():
                # slow push in or out, alternating, with a slight drift
                z = "1+0.07*on/{n}".format(n=n_out) if i % 2 == 0 else "1.07-0.07*on/{n}".format(n=n_out)
                dx = ("+" if i % 4 < 2 else "-") + "0.02*iw*on/{n}".format(n=n_out)
                media.run(["-i", str(img), "-vf",
                           f"scale={W * 2}:{H * 2}:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2){dx}/zoom':"
                           f"y='ih/2-(ih/zoom/2)':d={n_out}:s={W}x{H}:fps={out_fps},format=yuv420p", *enc, str(dest)])
            parts.append(dest)
            continue
        n = len(list(src.glob("*.png")))
        if n < p["frames"]:
            raise RuntimeError(f"{p['id']} has {n}/{p['frames']} frames rendered")
        if not dest.exists():
            vf = f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,format=yuv420p"
            if out_fps != fps:  # motion-interpolate the low-frame-rate render
                # minterpolate cannot synthesise frames past the last input, so each clip came out
                # ~3 output frames short and the picture drifted ahead of the voice; pad the tail.
                vf = (f"tpad=stop_mode=clone:stop=2,"
                      f"minterpolate=fps={out_fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,") + vf
            media.run(["-framerate", str(fps), "-i", str(src / "%05d.png"), "-vf", vf, *enc, str(dest)])
        parts.append(dest)
    lst = work / "clips.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    picture = work / "picture.mp4"
    media.run(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(picture)])
    return picture


# ---------------------------------------------------------------- audio
def _crack(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(0.09 * RATE)
    t = np.arange(n) / RATE
    click = rng.standard_normal(n) * np.exp(-t * 90)
    knock = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40) * 0.6
    x = (click * 0.8 + knock)
    return np.stack([x, x], 1) / np.abs(x).max() * 0.9


def _pop() -> np.ndarray:
    n = int(0.35 * RATE)
    t = np.arange(n) / RATE
    f = 220 * np.exp(-t * 9) + 60
    body = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 14)
    snap = np.random.default_rng(3).standard_normal(n) * np.exp(-t * 120) * 0.7
    x = body + snap
    return np.stack([x, x], 1) / np.abs(x).max() * 0.95


def _chime() -> np.ndarray:
    n = int(1.6 * RATE)
    t = np.arange(n) / RATE
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a
            for f, d, a in ((880, 3, 1), (1320, 4, 0.5), (1760, 5, 0.3), (2640, 7, 0.15)))
    return np.stack([x, x * 0.9], 1) / np.abs(x).max() * 0.6


def _noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same")


def _st(x, peak=0.9):
    return np.stack([x, x], 1) / (np.abs(x).max() + 1e-9) * peak


def _thunder(seed=1) -> np.ndarray:
    n = int(3.2 * RATE)
    t = np.arange(n) / RATE
    crack = _noise(n, seed) * np.exp(-t * 18)
    rumble = _lowpass(_lowpass(_noise(n, seed + 1), 60), 60) * 30
    rumble *= np.exp(-t * 0.9) * (1 + 0.5 * np.sin(2 * np.pi * 1.7 * t))
    return _st(crack * 0.7 + rumble, 0.95)


def _zap(seconds=0.6, seed=2) -> np.ndarray:
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.4 + np.sin(2 * np.pi * 240 * t) * 0.3
    crackle = _noise(n, seed) * (np.random.default_rng(seed).random(n) > 0.985) * 2
    env = np.minimum(1, t * 40) * np.minimum(1, (seconds - t) * 12)
    return _st((buzz + crackle) * env, 0.6)


def _heartbeat() -> np.ndarray:
    n = int(0.5 * RATE)
    t = np.arange(n) / RATE
    def thump(at, f):
        d = np.clip(t - at, 0, None)
        return np.sin(2 * np.pi * f * d) * np.exp(-d * 28) * (t >= at)
    return _st(thump(0, 55) + 0.7 * thump(0.17, 48), 0.95)


def _beep(seconds=0.12, f=1000) -> np.ndarray:
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    env = np.minimum(1, t * 200) * np.minimum(1, (seconds - t) * 200)
    return _st(np.sin(2 * np.pi * f * t) * env, 0.35)


def _rain(seconds) -> np.ndarray:
    n = int(seconds * RATE)
    x = _noise(n, 9) - _lowpass(_noise(n, 9), 8)
    drops = _noise(n, 10) * (np.random.default_rng(11).random(n) > 0.997) * 3
    env = np.minimum(1, np.arange(n) / RATE * 4) * np.minimum(1, (seconds - np.arange(n) / RATE) * 4)
    return _st((x * 0.6 + drops) * env, 0.5)


def _tick(f=2400, seconds=0.03) -> np.ndarray:
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 300) + _noise(n, 3) * np.exp(-t * 500) * 0.4
    return _st(x, 0.5)


def _thud() -> np.ndarray:
    n = int(0.4 * RATE)
    t = np.arange(n) / RATE
    x = np.sin(2 * np.pi * (90 * np.exp(-t * 6) + 40) * t) * np.exp(-t * 14) + _noise(n, 6) * np.exp(-t * 80) * 0.3
    return _st(x, 0.9)


def _swell(seconds=2.0) -> np.ndarray:
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    f = 38 + 30 * (1 - np.exp(-t * 2))
    x = np.sin(2 * np.pi * np.cumsum(f) / RATE) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / RATE)
    env = np.minimum(1, t / (seconds * 0.6)) * np.minimum(1, (seconds - t) * 3)
    return _st(x * env, 0.8)


def _rumble(seconds=3.0) -> np.ndarray:
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    x = _lowpass(_lowpass(_noise(n, 12), 120), 120) * 40 + np.sin(2 * np.pi * 32 * t) * 0.5
    env = np.minimum(1, t * 2) * np.minimum(1, (seconds - t) * 2)
    return _st(x * env, 0.8)


def _ping() -> np.ndarray:
    n = int(0.5 * RATE)
    t = np.arange(n) / RATE
    x = np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 9) + 0.3 * np.sin(2 * np.pi * 2640 * t) * np.exp(-t * 12)
    return _st(x, 0.4)


def _drill(seconds=2.5) -> np.ndarray:
    """Grinding auger: a low motor drone with a rough, wobbling scrape on top."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    motor = np.sin(2 * np.pi * 55 * t + 2 * np.sin(2 * np.pi * 3 * t)) * 0.5 + np.sin(2 * np.pi * 110 * t) * 0.25
    grind = _lowpass(_noise(n, 31), 6) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) * 3
    x = motor + grind
    env = np.minimum(1, t / 0.3) * np.minimum(1, (seconds - t) / 0.3)
    return _st(x * env, 0.7)


def _siren(seconds=3.0) -> np.ndarray:
    """Two-tone ambulance wail, a little distant."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    f = np.where((t * 1.4) % 1 < 0.5, 700, 950)
    ph = 2 * np.pi * np.cumsum(f) / RATE
    x = np.sign(np.sin(ph)) * 0.25 + np.sin(ph) * 0.5
    x = _lowpass(x, 4)
    env = np.minimum(1, t / 0.4) * np.minimum(1, (seconds - t) / 0.4)
    return _st(x * env, 0.5)


def _clinks(seconds=3.0) -> np.ndarray:
    """Hammer and chisel on rock: irregular metallic clinks."""
    n = int(seconds * RATE)
    out = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(5)
    t = 0.1
    while t < seconds - 0.1:
        c = _tick(rng.uniform(2600, 3800), 0.06)
        c = c[:, 0] if c.ndim == 2 else c
        i = int(t * RATE)
        out[i:i + len(c)] += c[: n - i] * rng.uniform(0.6, 1.0)
        t += rng.uniform(0.28, 0.45)
    return _st(out, 0.6)


def _crumble(seconds=2.5) -> np.ndarray:
    """Rock fall: rumble plus a scatter of cracks and thuds."""
    n = int(seconds * RATE)
    base = _rumble(seconds)
    base = base[:n]
    rng = np.random.default_rng(8)
    for k in range(14):
        c = _crack(k) if k % 2 else _thud()
        i = int(rng.uniform(0, seconds * 0.8) * RATE)
        m = min(len(c), n - i)
        base[i:i + m] += c[:m] * rng.uniform(0.3, 0.7)
    return base


def build_audio(spec: dict, plan: list[dict], work: Path) -> Path:
    total = plan[-1]["end"]
    n = int(total * RATE) + RATE
    voice = np.zeros(n, dtype=np.float32)
    for p in plan:
        pcm = read_pcm(Path(p["wav"]))
        i = int(p["audio_at"] * RATE)
        voice[i:i + len(pcm)] += pcm[: n - i]
    fx = np.zeros((n, 2), dtype=np.float32)

    def place(clip, at, gain):
        i = max(0, int(at * RATE))
        m = min(len(clip), n - i)
        fx[i:i + m] += clip[:m] * gain

    w = whoosh(0.5, seed=7)
    long_form = spec.get("format") == "long"
    for i, p in enumerate(plan[1:], 1):
        if not long_form or p.get("chapter"):
            place(w, p["start"] - 0.25, 0.35)
    for p in plan:
        shot = next(s for s in spec["shots"] if s["id"] == p["id"])
        dur = p["end"] - p["start"]
        v = shot["visual"]
        if v.get("crack"):
            times = v["crack"].get("times", 2)
            for k in range(times):  # matches build_character: fist at 0.55 of each cycle
                place(_crack(k), p["start"] + dur * (k + 0.55) / times, 0.55)
        if v.get("bubble"):
            place(_pop(), p["start"] + dur * v["bubble"]["at"] + 2 / spec.get("render", {}).get("fps", 24), 0.8)
        fps = spec.get("render", {}).get("fps", 24)
        if v.get("rain"):
            place(_rain(dur + 0.2), p["start"], 0.25)
        if v.get("bolt"):
            place(_thunder(len(p["id"])), p["start"] + dur * v["bolt"].get("at", 0.3), 0.8)
        if v.get("type") == "crowd":
            place(_thunder(5), p["start"] + dur * v.get("flash_at", 0.45), 0.8)
        if v.get("flashover"):
            a, z = v["flashover"].get("at", (0.1, 0.9))
            place(_zap(dur * (z - a), 4), p["start"] + dur * a, 0.5)
        if v.get("type") == "count":
            n_icons, (s0, s1) = v.get("count", 7), v.get("span", (0.12, 0.8))
            for k in range(n_icons):
                place(_zap(0.18, k), p["start"] + dur * (s0 + (s1 - s0) * k / max(1, n_icons - 1)), 0.5)
        if v.get("heart"):
            hs = v["heart"]
            period = fps * 60 / hs.get("bpm", 80)
            frames = p["frames"]
            for a, b in hs.get("beats", [[0, 1]]):
                f = frames * a + 3
                while f < frames * b:
                    place(_heartbeat(), p["start"] + f / fps, 0.9)
                    place(_beep(), p["start"] + f / fps, 0.5)
                    f += period
            gaps = []  # flat line between active stretches
            edges = sorted(hs.get("beats", [[0, 1]]))
            for (a0, b0), (a1, b1) in zip(edges, edges[1:]):
                gaps.append((b0, a1))
            if edges and edges[-1][1] < 1:
                gaps.append((edges[-1][1], 1.0))
            for g0, g1 in gaps:
                place(_beep(dur * (g1 - g0) * 0.9), p["start"] + dur * g0 + 0.3, 0.35)
        if v.get("drop"):  # matches build_character: apple starts ~2.2 m up, slowed gravity
            g = 9.81 * v["drop"].get("slow", 0.35) ** 2
            t_land = (2 * (2.2 - 0.045) / g) ** 0.5
            place(_thud(), p["start"] + dur * v["drop"].get("at", 0.15) + t_land, 0.8)
        if v.get("type") == "clocks":
            for k, (rate, f) in enumerate(zip(v.get("rates", (1.0, 1.35)), (1800, 2600))):
                t = 0.0
                while t < dur:
                    place(_tick(f), p["start"] + t, 0.45)
                    t += 1 / rate
        if v.get("type") == "gps" and v.get("mode", "signals") == "signals":
            for i in range(3):
                k = int(p["frames"] * 0.1) + i * 5
                while k < p["frames"]:
                    place(_ping(), p["start"] + k / fps, 0.35)
                    k += int(fps * 0.9)
        if v.get("type") == "spacetime" and v.get("mode") in ("sun", "orbits", "blackhole") \
                and not v.get("bent_from_start"):
            a, b = v.get("bend", (0.1, 0.6))
            place(_swell(max(0.8, dur * (b - a) + 0.6)), p["start"] + dur * a, 0.7)
        if v.get("type") == "spacetime" and v.get("mode") == "blackhole":
            place(_rumble(dur), p["start"], 0.5)
        for e in shot.get("sfx", []):
            clip = {"chime": _chime, "pop": _pop, "thunder": _thunder, "zap": _zap, "thud": _thud,
                    "ping": _ping, "swell": _swell, "rumble": _rumble, "drill": _drill, "siren": _siren,
                    "clinks": _clinks, "crumble": _crumble}.get(e["type"])
            if clip:
                secs = e.get("seconds")
                c = clip(secs if secs is not None else dur * (1 - e.get("at", 0))) \
                    if e["type"] in ("drill", "siren", "clinks", "crumble", "rumble") else clip()
                place(c, p["start"] + dur * e.get("at", 0), e.get("gain", 0.6))
    music = _pad_section(total + 1, mood_family(spec.get("music_mood", "reflective")), seed=11)[:n] * spec.get("music_gain", 0.35)
    music = np.pad(music, ((0, max(0, n - len(music))), (0, 0)))
    # Simple ducking: lower music where the voice is active.
    env = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same")
    duck = 1 - np.clip(env * 25, 0, 0.6)
    mix = music * duck[:, None] + fx + np.stack([voice, voice], 1)
    pre = work / "premix.wav"
    with wave.open(str(pre), "wb") as wv:
        wv.setnchannels(2)
        wv.setsampwidth(2)
        wv.setframerate(RATE)
        wv.writeframes((np.clip(mix[: int(total * RATE)], -1, 1) * 32767).astype(np.int16).tobytes())
    out = work / "mix.wav"
    media.run(["-i", str(pre), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(RATE), str(out)])
    return out


# ------------------------------------------------------------- captions
def word_timings(spec: dict, plan: list[dict]) -> list[dict]:
    words = []
    model = _whisper(spec.get("whisper_model", "base.en"))
    for shot, p in zip(spec["shots"], plan):
        segs, _ = model.transcribe(load_16k(p["wav"]), word_timestamps=True, language="en", beam_size=1)
        heard = [{"word": w.word.strip(), "start": w.start, "end": w.end} for s in segs for w in (s.words or [])]
        timed, sim = align(shot["line"].split(), heard, p["audio_at"], p["seconds"])
        p["narration_match"] = round(sim, 3)
        words += timed
    return words


STOP_WORDS = set("a an the of and or to in on at by for from with is are was were be it its it's they them their "
                 "this that these those as but so then one".split())


def _key_word(group: list[dict]) -> int:
    """Index of the word to colour in a caption cue: the last word that isn't a stop word."""
    clean = [w["word"].lower().strip(".,:;!?\"'") for w in group]
    content = [i for i, w in enumerate(clean) if w and w not in STOP_WORDS]
    return content[-1] if content else 0


STORY_COLOURS = ("&H3FD2FF&", "&H80DE4A&", "&H6D4DFF&", "&HF8BD38&")  # yellow, green, red, sky blue (BGR)


# Map labels drawn as crisp 2D text over the render, following 3D anchors (render_shot.write_overlay).
OVERLAY_FS = {"place": (38, 62), "river": (46, 76), "note": (46, 80), "dam": (42, 62)}


def _bgr(hexrgb: str) -> str:
    return f"&H{hexrgb[4:6]}{hexrgb[2:4]}{hexrgb[0:2]}&"


def _label_tags(lab: dict, pt: list, W: int, H: int) -> tuple[str, float, float] | None:
    """(override tags + text, x, y) for one label at one frame, or None when it should not show."""
    x, y, h, sc = pt
    if not (-0.02 < x < 1.02 and 0.03 < y < 0.97):
        return None
    lo, hi = OVERLAY_FS.get(lab["kind"], (44, 72))
    fs = max(lo, min(hi, h * H * 1.45))
    px, py = x * W, y * H
    text = lab["text"]
    width = len(text) * fs * 0.62
    body = text
    if lab.get("sub"):
        sfs = max(30, fs * 0.7)
        width = max(width, len(lab["sub"]) * sfs * 0.56)
        body = f"{text}\\N{{\\fs{sfs:.0f}\\c{_bgr(lab['subcolor'])}}}{lab['sub']}"
    align = lab.get("align", "center")
    if align == "left" and px + 24 + width > W - 20:
        align = "right"
    elif align == "right" and px - 24 - width < 20:
        align = "left"
    if align == "left":
        an, px = 4, px + 24
    elif align == "right":
        an, px = 6, px - 24
    else:
        an = 5
        px = max(20 + width / 2, min(W - 20 - width / 2, px))
    tags = f"\\an{an}\\fs{fs:.0f}\\c{_bgr(lab['color'])}\\fscx{sc * 100:.0f}\\fscy{sc * 100:.0f}"
    return tags + "}" + body, px, py


PRIORITY = {"note": 0, "dam": 1, "river": 2, "place": 3}


def _box(lab: dict, r: tuple, sc: float) -> tuple[float, float, float, float]:
    tags, x, y = r
    fs = float(tags.split("\\fs", 1)[1].split("\\", 1)[0])
    w = len(lab["text"]) * fs * 0.62 * sc
    h = fs * (2.0 if lab.get("sub") else 1.15) * sc
    if lab.get("sub"):
        w = max(w, len(lab["sub"]) * fs * 0.7 * 0.56 * sc)
    an = tags.split("\\an", 1)[1][0]
    x0 = x - w / 2 if an == "5" else x if an == "4" else x - w
    return x0, y - h / 2, x0 + w, y + h / 2


def layout(labs: list[dict], W: int, H: int) -> list[list]:
    """Per label, per frame: (tags, x, y) or None, with collisions resolved once per shot (no flicker).
    Labels that pop in during the shot are its subject: they are placed first and, if they collide,
    nudged up or down to a free spot, never dropped. Static place names give way to everything else."""
    n = max((len(l["track"]) for l in labs), default=0)
    raw = [[(_label_tags(l, pt, W, H) if pt else None) for pt in l["track"]] for l in labs]

    def popped(l):
        t = l["track"]
        return t[0] is None or t[0][3] < 0.9
    rank = lambda i: (0 if popped(labs[i]) and labs[i]["kind"] != "place" else 1, PRIORITY.get(labs[i]["kind"], 2))
    order = sorted(range(len(labs)), key=rank)
    placed: dict[int, list] = {}

    def clashes(i, track):
        seen = hit = 0
        for f in range(n):
            r = track[f] if f < len(track) else None
            if not r:
                continue
            seen += 1
            a = _box(labs[i], r, labs[i]["track"][f][3])
            for j, tj in placed.items():
                q = tj[f] if f < len(tj) else None
                if not q:
                    continue
                b = _box(labs[j], q, labs[j]["track"][f][3])
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    hit += 1
                    break
        return hit / seen if seen else 1.0

    for i in order:
        if not any(raw[i]):
            continue
        if rank(i)[0] == 1:  # background labels: keep only if they fit where they are
            if clashes(i, raw[i]) <= 0.25:
                placed[i] = raw[i]
            continue
        first = next(r for r in raw[i] if r)
        x0, y0, x1, y1 = _box(labs[i], first, 1.0)
        h = (y1 - y0) * 0.8
        best = None
        for dy in (0, -h, h, -2 * h, 2 * h, -3 * h, 3 * h):
            t = [(r[0], r[1], r[2] + dy) if r else None for r in raw[i]]
            c = clashes(i, t)
            if best is None or c < best[0]:
                best = (c, t)
            if c <= 0.1:
                break
        placed[i] = best[1]
    return [placed.get(i, [None] * len(raw[i])) for i in range(len(labs))]


def overlay_events(plan: list[dict], fps: int, W: int, H: int) -> list[str]:
    def ts(t):
        t = max(0.0, t)
        return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    out = []
    for p in plan:
        src = Path(p.get("frames_dir", "")) / "labels.json"
        if not src.exists():
            continue
        labs = json.loads(src.read_text())
        for lab, tr in zip(labs, layout(labs, W, H)):
            for i, r in enumerate(tr):
                if r is None:
                    continue
                tags, x0, y0 = r
                r1 = tr[i + 1] if i + 1 < len(tr) else None
                x1, y1 = x0, y0
                if r1:
                    x1, y1 = r1[1], r1[2]
                pos = f"\\move({x0:.0f},{y0:.0f},{x1:.0f},{y1:.0f})" if (round(x0), round(y0)) != (round(x1), round(y1)) \
                    else f"\\pos({x0:.0f},{y0:.0f})"
                a = p["start"] + i / fps
                out.append(f"Dialogue: 2,{ts(a)},{ts(a + 1 / fps)},Map,{{{pos}{tags}")
    return out


def preview_overlays(plan: list[dict], work: Path, font: str, W: int, H: int) -> None:
    """Burn the overlay labels into the preview frames (build/preview/<shot>_<frame>.png) for checking."""
    dest = work / "preview"
    dest.mkdir(exist_ok=True)
    for p in plan:
        src = Path(p.get("frames_dir", ""))
        if not (src / "labels.json").exists():
            continue
        labs = json.loads((src / "labels.json").read_text())
        lay = layout(labs, W, H)
        for png in sorted(src.glob("*.png")):
            f = int(png.stem)
            ev = []
            for tr in lay:
                r = tr[f - 1] if f - 1 < len(tr) else None
                if r:
                    ev.append(f"Dialogue: 2,0:00:00.00,0:00:10.00,Map,{{\\pos({r[1]:.0f},{r[2]:.0f}){r[0]}")
            ass = dest / "one.ass"
            write_ass([], ass, font, style="story", overlay=ev)
            media.run(["-i", str(png), "-vf", f"scale={W}:{H}:flags=lanczos,ass={ass}", "-frames:v", "1",
                       str(dest / f"{p['id']}_{f:05d}.png")])


def write_ass(words: list[dict], path: Path, font: str = "Inter Display", per_cue: int = 2, style: str = "classic",
              labels: list[tuple[float, float, str]] | None = None, overlay: list[str] | None = None) -> None:
    """Burned-in captions, two words at a time with a pop-in.
    classic: big and centred, the spoken word in yellow.
    story:   'disaster explained' look - smaller, lower third, the spoken word in a rotating accent colour,
             plus a small yellow stat label at the top of each shot (labels = [(start, end, text)])."""
    def ts(t):
        t = max(0.0, t)
        return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
            "BackColour, Bold, Alignment, Outline, Shadow, MarginL, MarginR, MarginV\n"
            + (f"Style: Cap,{font},104,&H00FFFFFF,&H0000E5FF,&H00000000,&H64000000,1,5,9,3,80,80,0\n"
               if style == "classic" else
               f"Style: Cap,{font},84,&H00FFFFFF,&H0000E5FF,&H00000000,&H78000000,1,2,6,3,60,60,0\n"
               f"Style: Label,{font},46,&H003FC8F5,&H003FC8F5,&H00000000,&H78000000,1,8,4,2,60,60,235\n")
            + f"Style: Map,{font},50,&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,1,5,5,2,0,0,0\n"
            + "\n[Events]\nFormat: Layer, Start, End, Style, Text\n")
    lines = list(overlay or [])
    for a, b, text in labels or []:
        if text:
            lines.append(f"Dialogue: 1,{ts(a)},{ts(b)},Label,{{\\fad(120,80)}}{text.upper()}")
    groups = []
    ci = 0
    cur: list[dict] = []
    for w in words:
        cur.append(w)
        if len(cur) == per_cue or w["word"][-1:] in ".?!,":
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    for gi, g in enumerate(groups):
        g_end = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else g[-1]["end"] + 0.3
        if style == "story":  # whole cue at once, its key word in the cue's accent colour
            key = _key_word(g)
            hi = STORY_COLOURS[gi % len(STORY_COLOURS)]
            parts = []
            for j, x in enumerate(g):
                txt = x["word"].upper().replace("{", "").replace("}", "").rstrip(".,;:")
                parts.append("{\\c" + hi + "}" + txt + "{\\c&HFFFFFF&}" if j == key else txt)
            pop = "{\\fscx115\\fscy115\\t(0,100,\\fscx100\\fscy100)}"
            lines.append(f"Dialogue: 0,{ts(g[0]['start'])},{ts(g_end)},Cap,{{\\pos(540,1450)}}{pop}{' '.join(parts)}")
            continue
        for k, w in enumerate(g):
            start = w["start"]
            end = g[k + 1]["start"] if k + 1 < len(g) else g_end
            if end - start < 0.05:
                continue
            parts = []
            hi = "&H00E5FF&" if style == "classic" else STORY_COLOURS[(ci + k) % len(STORY_COLOURS)]
            for j, x in enumerate(g):
                txt = x["word"].upper().replace("{", "").replace("}", "")
                parts.append("{\\c" + hi + "}" + txt + "{\\c&HFFFFFF&}" if j == k else txt)
            pop = "{\\fscx112\\fscy112\\t(0,90,\\fscx100\\fscy100)}" if k == 0 else ""
            y = 1240 if style == "classic" else 1450
            lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},Cap,{{\\pos(540,{y})}}{pop}{' '.join(parts)}")
        ci += len(g)
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


def write_srt(words: list[dict], path: Path) -> None:
    from docforge.subtitles import cues_from_words, write_srt as _w
    _w(cues_from_words(words, max_chars=32, max_lines=2, max_seconds=3.5), path)


# ------------------------------------------------------------------ main
def write_youtube(spec: dict, plan: list[dict], path: Path) -> None:
    """Title, description, chapters (from shots marked "chapter") and sources."""
    def stamp(t):
        t = int(t)
        return f"{t // 60}:{t % 60:02d}"
    lines = [f"# {spec.get('title', '')}", "", spec.get("description", ""), ""]
    chapters = [(p["start"], p["chapter"]) for p in plan if p.get("chapter")]
    if chapters:
        if chapters[0][0] > 0.5:
            chapters.insert(0, (0.0, "Intro"))
        lines += ["Chapters:"] + [f"{stamp(t if i else 0)} {name}" for i, (t, name) in enumerate(chapters)] + [""]
    if spec.get("sources"):
        lines += ["Sources:"] + [f"- {u}" for u in spec["sources"]] + [""]
    if spec.get("tags"):
        lines += ["Tags: " + ", ".join(spec["tags"]), ""]
    path.write_text("\n".join(lines))


def make(spec_path: Path, preview: bool = False, only: set[str] | None = None) -> Path | None:
    spec = json.loads(spec_path.read_text())
    work = spec_path.parent / "build"
    work.mkdir(exist_ok=True)
    bundle = ensure_bundle(spec.get("human_bundle", DEFAULT_BUNDLE))
    voice = narrate(spec, work)
    plan = timeline(spec, voice)
    total = plan[-1]["end"]
    print(f"{len(plan)} shots, {total:.1f}s, {sum(p['frames'] for p in plan)} frames", flush=True)
    render_shots(spec_path, spec, plan, work, bundle, preview, only or set())
    (work / "plan.json").write_text(json.dumps(plan, indent=1, default=str))
    if preview:
        preview_overlays(plan, work, spec.get("caption_font", "Inter Display"), *out_size(spec))
    if preview or only:  # a partial render: assemble once every shot is done
        return None
    picture = encode_shots(spec, plan, work)
    audio = build_audio(spec, plan, work)
    words = word_timings(spec, plan)
    (work / "words.json").write_text(json.dumps(words))
    final_dir = spec_path.parent / "final"
    final_dir.mkdir(exist_ok=True)
    slug = spec.get("slug", spec_path.parent.name)
    out = final_dir / f"{slug}.mp4"
    burn = spec.get("burn_captions", spec.get("format") != "long")
    vf = []
    if burn:
        ass = work / "captions.ass"
        labels = [(p["start"], p["end"], s.get("label")) for p, s in zip(plan, spec["shots"])]
        W, H = out_size(spec)
        write_ass(words, ass, spec.get("caption_font", "Inter Display"), style=spec.get("caption_style", "classic"),
                  labels=labels, overlay=overlay_events(plan, spec.get("render", {}).get("fps", 24), W, H))
        vf = ["-vf", f"ass={ass}"]
        v_codec = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"]
    else:
        v_codec = ["-c:v", "copy"]
    media.run(["-i", str(picture), "-i", str(audio), *vf, "-map", "0:v", "-map", "1:a", *v_codec,
               "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)])
    write_srt(words, final_dir / f"{slug}.srt")
    write_youtube(spec, plan, final_dir / "youtube.md")
    (work / "plan.json").write_text(json.dumps(plan, indent=1, default=str))
    low = [(p["id"], p["narration_match"]) for p in plan if p.get("narration_match", 1) < 0.8]
    print(f"done: {out} ({media.duration(out):.1f}s); narration check below 80%: {low}", flush=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", type=Path)
    ap.add_argument("--preview", action="store_true", help="render first/middle/last frame of each shot only")
    ap.add_argument("--only-shots", default="")
    a = ap.parse_args()
    make(a.spec.resolve(), a.preview, {s for s in a.only_shots.split(",") if s})
    return 0


if __name__ == "__main__":
    sys.exit(main())

