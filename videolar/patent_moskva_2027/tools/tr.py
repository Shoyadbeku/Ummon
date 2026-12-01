from faster_whisper import WhisperModel
import json,sys
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8",cpu_threads=4)
import numpy as np; a=np.fromfile("v16.raw",dtype=np.float32); segs,info=m.transcribe(a,language="uz",beam_size=5,word_timestamps=True,vad_filter=True)
out=[]
for s in segs:
    out.append(dict(start=s.start,end=s.end,text=s.text,words=[(w.start,w.end,w.word) for w in s.words]))
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}",flush=True)
json.dump(out,open("transcript.json","w"),ensure_ascii=False,indent=1)
