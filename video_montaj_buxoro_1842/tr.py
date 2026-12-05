from faster_whisper import WhisperModel
import json,sys
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8",cpu_threads=4)
import numpy as np
audio=np.fromfile("v16.raw",dtype=np.int16).astype(np.float32)/32768
segs,info=m.transcribe(audio,language="uz",word_timestamps=False,vad_filter=True)
out=[]
for s in segs:
    out.append({"s":round(s.start,2),"e":round(s.end,2),"t":s.text})
    print(f"{s.start:7.2f} {s.end:7.2f} {s.text}",flush=True)
json.dump(out,open(f"tr_{sys.argv[1]}.json","w"),ensure_ascii=False,indent=0)
