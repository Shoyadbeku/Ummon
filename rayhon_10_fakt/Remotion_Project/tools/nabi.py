import sys; sys.path.insert(0,'WORKDIR')
from scan import *
f=B+'dl/FZyEmSl1yXk.mp4'; F={}
for t in (203,224,228,232,316,323,362,368,386,392,398):
    fs=feats(frame(f,t)); 
    if fs: F[t]=max(fs,key=lambda a:a[0])[1]
for a in F: print(a,[f'{b}:{rec.match(F[a],F[b],0):.2f}' for b in F])
