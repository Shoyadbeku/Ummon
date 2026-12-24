import sys,json,wave,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",compute_type="int8",cpu_threads=4)
a=np.frombuffer(wave.open(sys.argv[1]).readframes(10**8),np.int16).astype("float32")/32768
s,_=m.transcribe(a,language="uz",word_timestamps=True)
w=[]
for x in s:
    print(round(x.start,2),x.text,'|',' '.join(f"{a.word.strip()}:{round(a.start*30)}" for a in x.words),flush=True)
    w+=[[float(a.start),float(a.end),a.word] for a in x.words]
json.dump(w,open(sys.argv[2],"w"),ensure_ascii=False)
