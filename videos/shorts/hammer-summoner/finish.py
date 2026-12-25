"""Glow, grade, synthesised sound and encode for hammer-summoner.
  python finish.py build/frames final/hammer-summoner.mp4"""
import subprocess
import sys
import wave
from pathlib import Path

import cv2
import numpy as np

FPS, IGNITE, CATCH, FLARE = 24, 34, 58, 112
SR = 48000


def grade(img, f):
    """img: BGR uint8 -> 1080x1920 graded BGR uint8"""
    x = cv2.resize(img, (1080, 1920), interpolation=cv2.INTER_LANCZOS4).astype(np.float32).clip(0, 255) / 255
    lin = x ** 2.2
    hot = lin * np.clip((lin.max(2, keepdims=True) - .72) / .28, 0, 1)
    small = cv2.resize(hot, (270, 480), interpolation=cv2.INTER_AREA)
    glow = sum(w * cv2.GaussianBlur(small, (0, 0), s) for s, w in ((2.5, .45), (8, .40), (26, .45)))
    lin = lin + cv2.resize(glow, (1080, 1920)) * np.array([1.15, .95, .9], np.float32)
    if CATCH <= f < CATCH + 4:  # impact flash
        lin = lin + (.22, .12, .06, .02)[f - CATCH]
    y = np.clip(lin, 0, None)
    y = np.where(y > .8, .8 + .2 * np.tanh((y - .8) / .2), y) ** (1 / 2.2)
    grey = y.mean(2, keepdims=True)
    y = grey + (y - grey) * 1.18
    y = y * (np.array([.97, 1.0, 1.04], np.float32))
    yy, xx = np.mgrid[-1:1:1920j, -1:1:1080j]
    y *= (1 - .20 * np.clip(xx ** 2 * .5 + yy ** 2 * .7, 0, 1) ** 1.5)[..., None]
    return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)


def band(noise, lo, hi):
    F = np.fft.rfft(noise)
    q = np.fft.rfftfreq(len(noise), 1 / SR)
    return np.fft.irfft(F * np.exp(-np.clip(lo - q, 0, None) / (lo * .3)) * np.exp(-np.clip(q - hi, 0, None) / (hi * .3)),
                        len(noise))


def sound(n_frames):
    n = int(n_frames / FPS * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(4)
    ti, tc, tf = (v / FPS for v in (IGNITE, CATCH, FLARE))
    nz = lambda lo, hi: (lambda b: b / b.std())(band(rng.standard_normal(n), lo, hi))
    ramp = lambda a, b: np.clip((t - a) / (b - a), 0, 1)
    wind = nz(120, 500) * .035 * (1 + .5 * np.sin(2 * np.pi * .3 * t))
    whoosh = nz(300, 2600) * .22 * ramp(tc - 1.1, tc) ** 3 * (t < tc) * (.6 + .4 * np.sin(2 * np.pi * (4 + 7 * t) * t))
    gate = np.repeat(rng.random(n // 900 + 1) > .55, 900)[:n]
    level = ramp(ti, ti + .4) * (.55 + 1.0 * np.exp(-np.clip(t - tc, 0, None) / .5) * (t >= tc) + .5 * ramp(tf, tf + .6))
    crackle = nz(2500, 9000) * .075 * gate * level
    hum = (np.sign(np.sin(2 * np.pi * 60 * t)) * .02 + np.sin(2 * np.pi * 120 * t) * .035) * level
    d = np.clip(t - tc, 0, None)
    on = t >= tc
    boom = on * np.sin(2 * np.pi * (38 * d + 5.5 * (1 - np.exp(-d * 14)))) * np.exp(-d * 2.6) * .85
    clang = on * sum(a * np.sin(2 * np.pi * q * d) * np.exp(-d * k) for q, a, k in
                     ((523, .16, 5), (811, .13, 6), (1347, .10, 8), (2210, .07, 11), (3470, .05, 15)))
    crack = on * nz(200, 7000) * np.exp(-d * 13) * .32
    df = np.clip(t - tf, 0, None)
    rise = (t >= tf) * np.sin(2 * np.pi * (55 * df + 22 * df ** 2)) * ramp(tf, n / SR) * .3
    drone = (np.sin(2 * np.pi * 41 * t) + .6 * np.sin(2 * np.pi * 61.7 * t)) * .06 * ramp(0, 2)
    left = wind + whoosh + crackle + hum + boom + clang + crack + rise + drone
    right = left + .4 * (np.roll(crackle, 700) - crackle) + .5 * (np.roll(clang, 500) - clang)
    s = np.tanh(np.stack([left, right], 1) * 1.1)
    s *= (np.clip(t / .08, 0, 1) * np.clip((n / SR - t) / .15, 0, 1))[:, None]
    return (s / np.abs(s).max() * .89 * 32767).astype(np.int16)


def main(src, dst):
    frames = sorted(Path(src).glob("[0-9]*.png"))
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    wav = dst.with_suffix(".wav")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes(sound(len(frames)).tobytes())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r",
                          str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
                          str(dst)], stdin=subprocess.PIPE)
    for q in frames:
        p.stdin.write(grade(cv2.imread(str(q)), int(q.stem)).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    wav.unlink()


if __name__ == "__main__":
    main(*sys.argv[1:3])
