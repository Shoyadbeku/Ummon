import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from boy import *
q=float(sys.argv[1]);reset()
boy((-.1,0,0),.42,'calm',arms=[((-.60,0,3.06),(-.98,.02,2.5),(-.78,-.42,2.05)),((.60,0,3.06),(1.02,-.30,2.62),(.86,-.78,3.05))],headrot=(-.12,.02),hands=('rest','fist'),palms=[(1,-.35,0),(-.6,.8,0)])
studio(int(1920*q),int(1080*q),(0,-13,3.9),(.0,0,3.35),lens=68,samples=int(64*q),bg=sys.argv[3])
render(sys.argv[2])
