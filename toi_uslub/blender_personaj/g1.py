import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from boy import *
q=float(sys.argv[2]);reset();w=sys.argv[1];X=1.16
if w=='yaqin':
    big((0,0,0),.30,'calm',headrot=(-.2,.10),arms=[((-X,0,5.38),(-2.0,.05,4.62),(-1.72,-.85,4.2)),((X,0,5.38),(2.0,.05,4.62),(1.55,-1.0,4.55))],palms=[(.6,.2,-1),(-.6,.2,-1)],
        legs=[((-.44,0,3.3),(-.80,-.12,2.02),(-1.0,.06,.62),-.4),((.44,0,3.3),(.80,-.12,2.02),(1.0,.06,.62),.4)])
    studio(int(1920*q),int(1080*q),(-.6,-17,1.5),(0,0,5.0),lens=66,samples=int(64*q),bg='#ff9a4a')
elif w=='aylanma':
    for i,r in enumerate([0,.75,pi/2,pi]):big((-6.45+i*4.3,0,0),r,'calm')
    studio(int(1920*q),int(1080*q),(0,-26,5),(0,0,3.75),samples=int(56*q),bg='#8f6bff',ortho=17.2)
else:
    boy((-5.6,0,0),.2,'shock',headrot=(.35,-.12));big((-1.75,0,0),.12,'calm')
    big((4.0,.3,0),-.2,'kuch',kind='dev',sc=1.13,arms=[((-1.35,0,5.38),(-2.55,-.1,5.0),(-2.35,-.2,6.15)),((1.35,0,5.38),(2.55,-.1,5.0),(2.35,-.2,6.15))],palms=[(1,-.2,0),(-1,-.2,0)])
    studio(int(1920*q),int(1080*q),(0,-26,5),(0,0,4.35),samples=int(56*q),bg='#3fb8c9',ortho=17.6)
render(sys.argv[3])
