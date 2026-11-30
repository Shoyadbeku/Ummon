import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device="cpu", compute_type="int8", cpu_threads=4)
import numpy as np; a=np.fromfile("v16.raw",dtype=np.float32)
segs, info = m.transcribe(a, language="uz", word_timestamps=True, beam_size=5, vad_filter=True)
out=[]
for s in segs:
    d={"start":s.start,"end":s.end,"text":s.text.strip(),"words":[[w.start,w.end,w.word] for w in s.words]}
    out.append(d); print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}", flush=True)
json.dump(out, open(f"tr_{sys.argv[1]}.json","w"), ensure_ascii=False, indent=1)
