import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from boy import *
q=float(sys.argv[1]);reset()
for i,(r,f) in enumerate([(0,'calm'),(.7,'calm'),(pi/2,'calm'),(pi,'calm')]):boy((-4.35+i*2.9,0,0),r,f)
studio(int(1920*q),int(1080*q),(0,-22,4.2),(0,0,2.55),samples=int(48*q),bg=sys.argv[3],ortho=11.6)
render(sys.argv[2])
