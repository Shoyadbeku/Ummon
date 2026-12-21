import json, sys
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[2], device="cpu", compute_type="int8")
import subprocess, numpy as np
aud = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout, np.float32)
segs, info = m.transcribe(aud, language="uz", word_timestamps=True, beam_size=5)
words=[]
for s in segs:
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}")
    for w in s.words: words.append(dict(w=w.word.strip(), s=round(w.start,2), e=round(w.end,2)))
json.dump(words, open(sys.argv[3],"w"), ensure_ascii=False, indent=0)
