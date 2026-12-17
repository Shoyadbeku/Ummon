import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
import numpy as np
audio=np.fromfile("audio16k.raw",dtype=np.int16).astype(np.float32)/32768.0
segs, info = m.transcribe(audio, language="uz", word_timestamps=True, beam_size=5, vad_filter=True)
out=[]
for s in segs:
    d={"start":s.start,"end":s.end,"text":s.text,"words":[{"w":w.word,"s":w.start,"e":w.end,"p":w.probability} for w in s.words]}
    out.append(d); print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}", flush=True)
json.dump(out, open("transcript.json","w"), ensure_ascii=False, indent=1)
print("DONE")
