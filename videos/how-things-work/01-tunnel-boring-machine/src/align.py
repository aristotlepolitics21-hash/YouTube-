import json,glob,subprocess
import numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small.en",compute_type="int8")
out={}
for f in sorted(glob.glob("audio/n*.flac")):
    segs,_=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32),word_timestamps=True)
    w=[(x.word.strip(),round(x.start,2),round(x.end,2)) for s in segs for x in s.words]
    out[f[6:9]]=w; print(f," ".join(f"{a}@{b}" for a,b,c in w))
json.dump(out,open("build/words.json","w"))
