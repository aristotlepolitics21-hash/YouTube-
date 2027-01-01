"""python align_hi.py 1,2,3: word timings of the Hindi recordings -> build/hi/wNN.json"""
import sys, json, subprocess, numpy as np; from faster_whisper import WhisperModel
m = WhisperModel("large-v3-turbo", compute_type="int8", cpu_threads=2)
for n in map(int, sys.argv[1].split(",")):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"audio/hi/n{n:02d}.flac", "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    w = [(a.word.strip(), round(a.start, 2), round(a.end, 2)) for s in m.transcribe(x, language="hi", word_timestamps=True)[0] for a in s.words]
    json.dump(w, open(f"build/hi/w{n:02d}.json", "w"), ensure_ascii=False); print(n, " ".join(a for a, _, _ in w), flush=True)
