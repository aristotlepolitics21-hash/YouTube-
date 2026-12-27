"""Sound + captions + encode -> final/qatar-qsuite-ugc-instagram.mp4 (1080x1920)"""
import json, os, subprocess, wave, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 15.3; n = int(SR*DUR); os.makedirs(H+"/final", exist_ok=True); rng = np.random.default_rng(3)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", H+"/build/vo.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
vo = np.zeros(n); v = np.frombuffer(raw, np.float32)[:n]; vo[:len(v)] = v; vo *= .5/np.abs(vo).max()
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); X *= 1/(1+(lo/np.maximum(f, 1))**4)/(1+(f/hi)**4); y = np.fft.irfft(X, len(x)); return y/np.abs(y).max()
t = np.arange(n)/SR
def hum(): return band(rng.standard_normal(n), 60, 420)*.030+band(rng.standard_normal(n), 400, 2500)*.006
L, R = vo+hum(), vo+hum()
def put(x, at, g, pan=0):
    i = int(at*SR); x = x[:n-i]*g; L[i:i+len(x)] += x*(1-max(0, pan)); R[i:i+len(x)] += x*(1+min(0, pan))
def swell(d, lo, hi, p=.5):
    m = int(d*SR); e = np.sin(np.linspace(0, np.pi, m))**1.2; return band(rng.standard_normal(m), lo, hi)*e
def thunk(f, d=.18):
    m = int(d*SR); u = np.arange(m)/SR; return np.sin(2*np.pi*f*u*(1+.5*np.exp(-u*60)))*np.exp(-u*28)+band(rng.standard_normal(m), 800, 5000)*np.exp(-u*140)*.6
put(swell(.80, 250, 2600), 6.66, .10, .3); put(thunk(95), 7.40, .30, .3)                 # door slides, latches
m = int(1.35*SR); u = np.arange(m)/SR; motor = (np.sin(2*np.pi*118*u)+.5*np.sin(2*np.pi*237*u)+.25*np.sin(2*np.pi*474*u))*np.minimum(1, np.minimum(u/.12, (1.35-u)/.15))
put(motor, 9.34, .022); put(thunk(80), 10.64, .13)                                        # seat motor
put(swell(.42, 300, 5000), 10.80, .10)                                                     # bedding
def bell(f, d=1.3): u = np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*u)+.25*np.sin(4*np.pi*f*u))*np.exp(-u*3.6)*np.minimum(1, u/.004)
put(bell(784), 14.52, .05); put(bell(622), 14.78, .05)                                     # cabin chime, lights down
out = np.stack([L, R], 1); fade = np.ones(n); fade[-int(.35*SR):] = np.linspace(1, 0, int(.35*SR)); out *= fade[:, None]
with wave.open(H+"/build/mix.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1)*32767).astype("<i2").tobytes())

# captions: short phrases, white with the brand-burgundy highlight box kept off; placed on the chest, clear of the Reels buttons
W = json.load(open(H+"/words.json")); cues = [(0, 1), (1, 4), (4, 7), (7, 11), (11, 12), (12, 15), (15, 20), (20, 23), (23, 26), (26, 29), (29, 31), (31, 35), (35, 36), (36, 37), (37, 40), (40, 43)]
ts = lambda s: f"0:{int(s//60):02d}:{s%60:05.2f}"
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: C,Inter Display,84,&H00FFFFFF,&H00100810,&H80000000,-1,1,6,2,2,90,90,560
[Events]
Format: Layer, Start, End, Style, Text
"""
srt = []
for i, (a, b) in enumerate(cues):
    s = max(0, W[a][1]/1000-.04); e = min(W[b-1][2]/1000+.28, W[cues[i+1][0]][1]/1000-.04 if i+1 < len(cues) else 15.0)
    txt = " ".join(w[0] for w in W[a:b]); 
    ass += f"Dialogue: 0,{ts(s)},{ts(e)},C,{{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{txt}\n"
    f = lambda x: f"00:00:{int(x):02d},{int(x%1*1000):03d}"; srt.append(f"{i+1}\n{f(s)} --> {f(e)}\n{txt}\n")
open(H+"/build/captions.ass", "w").write(ass); open(H+"/final/captions.srt", "w").write("\n".join(srt))
ln = subprocess.run(["ffmpeg", "-hide_banner", "-i", H+"/build/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(ln[ln.rindex("{"):]); N = f"loudnorm=I=-14:TP=-1.5:LRA=9:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-start_number", "0", "-i", H+"/build/frames/%05d.png", "-i", H+"/build/mix.wav", "-vf",
    f"scale=1080:1920:flags=lanczos,unsharp=5:5:.45,eq=gamma=1.22:contrast=1.05:saturation=1.05,noise=alls=2:allf=t,ass={H}/build/captions.ass,format=yuv420p", "-af", N, "-ar", "48000",
    "-c:v", "libx264", "-crf", "20", "-maxrate", "16M", "-bufsize", "24M", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", H+"/final/qatar-qsuite-ugc-instagram.mp4"], check=True)
