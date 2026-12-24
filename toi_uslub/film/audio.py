"""Musiqa + effektlar, ovoz ostida. python3 audio.py ovoz.mp3 chiqish.wav"""
import sys,re,subprocess,wave,numpy as np
import synth as Y
from synth import *
S=lambda t,sig,g=1.: place(sfx,sig,max(0,t),g)
M=lambda t,sig,g=1.: place(music,sig,max(0,t),g)
# ---------- qo'shimcha tovushlar
def boom(d=1.6,f=38):
    n=int(d*SR);t=np.arange(n)/SR;return (np.sin(2*np.pi*np.cumsum(f+70*np.exp(-t*18))/SR)*np.exp(-t*3.2)*1.3+lp_fast(noise(d),900)*np.exp(-t*9)*.9).astype(np.float32)
def clang(d=1.8,f=310):
    n=int(d*SR);t=np.arange(n)/SR;return (sum(np.sin(2*np.pi*f*k*t+i)*np.exp(-t*(2+i*1.1))/(1+i*.4) for i,k in enumerate((1,2.76,5.4,8.93,11.3)))*.5+hp_fast(noise(d),2000)*np.exp(-t*60)*.7).astype(np.float32)
def gun():
    d=.9;n=int(d*SR);t=np.arange(n)/SR;return np.tanh((noise(d)*np.exp(-t*22)*2.4+lp_fast(noise(d),500)*np.exp(-t*6)*2.2+np.sin(2*np.pi*70*t)*np.exp(-t*14)*1.4)).astype(np.float32)
def crowd(d,hi=2400,g=1.):
    n=int(d*SR);t=np.arange(n)/SR;w=np.interp(np.linspace(0,1,n),np.linspace(0,1,max(4,int(d*6))),rng.uniform(.6,1,max(4,int(d*6))))
    return (hp_fast(lp_fast(noise(d),hi),350)*w*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.4)*g).astype(np.float32)
def firebed(d):
    n=int(d*SR);s=lp_fast(noise(d),500)*.8;
    for _ in range(int(d*14)):
        i=rng.integers(0,max(1,n-2000));s[i:i+1500]+=hp_fast(noise(1500/SR),1200)*np.exp(-np.arange(1500)/220)*rng.uniform(.2,.9)
    t=np.arange(n)/SR;return s*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.4)
def riser(d):
    n=int(d*SR);t=np.arange(n)/SR;return (hp_fast(noise(d),700)*(t/d)**2.4*.6+np.sin(2*np.pi*np.cumsum(120+700*(t/d)**2)/SR)*(t/d)**2*.35).astype(np.float32)
def heart(): 
    a=thunk(52,.35);n=len(a)+int(.22*SR);o=np.zeros(n,np.float32);o[:len(a)]+=a;o[int(.22*SR):int(.22*SR)+len(a)]+=a*.7;return o
def hit(t,g=1.): S(t,boom(1.2),g*.9);S(t,thunk(95,.3),g*.8)
# ---------- MUSIQA: (bosh, oxir, bpm, uslub, transpozitsiya, kuch)
SEC=[(0,20.6,120,'epic',0,1),(20.6,47.2,132,'fun',5,.9),(47.2,69.1,104,'swag',0,1),(69.1,79.8,84,'tense',0,.9),(79.8,82.0,0,'none',0,0),(82.0,89.15,132,'fun',3,.8),(89.15,109,76,'warm',2,1),(109,121.1,88,'tense',2,.9),(121.1,133.5,126,'epic',2,1),(133.5,144.2,72,'warm',-1,.8),(144.2,153.8,96,'sneak',0,.9),(153.8,165.2,132,'battle',0,.9),(165.2,178.5,84,'tense',3,1),(183.3,204,62,'sad',0,1),(204,217.5,92,'warm',2,.8),(217.5,224.1,88,'tense',2,.8),(224.1,235.9,128,'epic',2,1),(236.15,259.7,124,'epic',4,1),(259.7,262.7,84,'tense',4,1),(262.7,265.4,136,'battle',4,1),(265.4,281.4,92,'tense',0,.9),(281.4,300.0,138,'battle',0,1),(300,304.4,60,'tense',0,.7),(304.4,308.8,150,'battle',2,1.1),(308.8,316.4,100,'tense',1,1),(316.4,327.2,70,'tense',1,.6),(327.2,342,62,'sad',2,1)]
MIN=[(45,[57,60,64]),(41,[57,60,65]),(48,[55,60,64]),(43,[55,59,62])];MAJ=[(48,[60,64,67]),(43,[59,62,67]),(45,[60,64,69]),(41,[60,65,69])];CR=[(38,[62,65,69]),(39,[63,66,70]),(38,[62,65,69]),(36,[60,63,68])]
kick,snare=drum('kick'),drum('snare');_c={}
def P(m,d,b):
    k=(m,d,b)
    if k not in _c:_c[k]=pluck(midi(m),d,b)
    return _c[k]
def strings(ms,d):
    n=int(d*SR);t=np.arange(n)/SR;s=np.zeros(n)
    for m in ms:
        for dt in(-.12,.1):
            f=midi(m+dt);s+=sum(np.sin(2*np.pi*f*k*t+k)/k**1.5 for k in range(1,6))
    return (lp_fast(s.astype(np.float32),1500)*np.minimum(1,t/.35)*np.minimum(1,(d-t)/.4).clip(0)/len(ms)/2).astype(np.float32)
for a,b,bpm,st,tr,g in SEC:
    if st=='none':continue
    q=60/bpm;k=0
    while a+k*q<b-.05:
        t=a+k*q;pg={'fun':MAJ,'warm':MAJ,'tense':CR,'sneak':CR}.get(st,MIN);rt,ch=pg[(k//4)%4];rt+=tr;ch=[c+tr for c in ch];L=min(4*q,b-t)
        if st in('epic','battle'):
            M(t,kick,.62*g);
            if k%2:M(t,snare,.36*g)
            for h in(0,.5):M(t+h*q,P(rt+(12 if h else 0),.3,.6),.42*g)
            for h in(0,.25,.5,.75):M(t+h*q,P(ch[(k*4+int(h*4))%3]+12,.18,.6),(.17 if st=='epic' else .2)*g)
            if k%4==0:M(t,brass([midi(c) for c in ch],L*.95),.34*g);M(t,strings([rt+12,ch[1]+12],L),.22*g)
            if st=='battle' and k%4==3:
                for h in(.5,.75):M(t+h*q,snare,.24*g)
        elif st=='fun':
            M(t,P(rt+(0 if k%2==0 else 7),.35,.4),.5*g);M(t,kick if k%2==0 else snare,(.36 if k%2==0 else .17)*g);M(t+.5*q,P(ch[1]+12,.12,.4),.2*g);M(t+.5*q,P(ch[2]+12,.12,.4),.17*g)
            M(t,P([ch[0],ch[2],ch[1],ch[2]][k%4]+24,.16,.35),.13*g)
        elif st=='swag':
            if k%4 in(0,):M(t,kick,.75*g);M(t+.75*q,kick,.5*g)
            if k%4==2:M(t,snare,.45*g)
            for h in(0,.5):M(t+h*q,tick(1)*.6,.05*g)
            M(t,P(rt,.4,.8),.5*g)
            if k%4==0:M(t,brass([midi(rt+12),midi(rt+19)],q*1.4),.42*g)
            if k%4==3:M(t,brass([midi(rt+15)],q*.8),.36*g)
        elif st=='tense':
            if k%4==0:M(t,strings([rt,rt+7,ch[1]],L),.42*g)
            M(t,thunk(55,.3),.4*g)
            for h in(0,.5):M(t+h*q,P(ch[(k*2+int(h*2))%3]+12,.2,.3),.12*g)
        elif st=='sneak':
            M(t,P([rt+12,rt+15,rt+18,rt+17][k%4],.2,.3),.34*g);M(t+.5*q,tick(k),.045*g)
            if k%8==0:M(t,strings([rt,rt+6],min(8*q,b-t)),.26*g)
        elif st in('warm','sad'):
            if k%4==0:M(t,strings([rt+12]+ch,L),.38*g)
            M(t,P(rt+12,.8,.3),.24*g)
            for h in(0,.5):M(t+h*q,P(ch[(k*2+int(h*2))%3]+12,.7,.25),(.2 if h==0 else .13)*g)
            if st=='sad' and k%4==2:M(t,P(ch[2]+24,1.2,.2),.13*g)
        k+=1
# ---------- EFFEKTLAR
cuts=[float(x) for x in re.findall(r"^Z\(([\d.]+)",open('web/story.js').read(),re.M)]
for c in cuts[1:]:S(c-.16,whoosh(.34),.3)
for c in(20.6,47.2,69.1,89.15,144.2,204,236.15,279.45):S(c-.36,whoosh(.75),1.1);S(c+.05,thunk(80,.3),.4)
# olomon
for a,b,g in[(0,5,.3),(20.6,23.7,.12),(23.7,27.7,.22),(27.8,30.3,.12),(47.2,57.6,.17),(61.1,64.2,.25),(236.15,246.7,.3),(256.2,259.7,.18),(262.7,265.4,.3)]:S(a,crowd(b-a),g)
for a,b in[(5,7.4),(57.7,61),(265.4,275.5)]:S(a,crowd(b-a,900),.12)
for t,f in[(20.8,260),(21.5,330),(22.3,290),(22.9,380),(30.6,300),(28.6,340),(38.7,310),(149,170),(149.8,220),(64.4,150)]:S(t,laugh(1.3,f),.2)
# 1
S(0,riser(.45),.5);hit(.45,1.2);S(.45,clang(1.2,420),.3);S(5.0,whoosh(.6),.8);S(5.5,clang(1.4,360),.35);hit(7.78,1.2);S(7.78,clang(1.6,250),.4)
S(10,creak(1.2,120),.35);S(11.3,creak(1.2,150),.35);S(12.85,slide(.35,900,200),.25);hit(13.08,1.6);S(13.08,crash(1.4),.6);S(13.12,clang(1.5,280),.35);S(13.65,clang(.7,420),.25)
for i,x in enumerate((.35,.7,1.05,1.4)):S(15.15+x,clang(1,260+i*35),.45);S(15.15+x,thunk(80,.3),.8)
S(18.5,ting(),.3)
# 2
for i in range(13):S(23.85+i*.2,thunk(200+40*(i%2),.1),.22)
S(23.8,gun(),.3);S(26.9,ting(),.4)
for i in range(3):hit(27.8+.39+i*.625,.65)
S(29.35,brass([midi(45),midi(51)],.7),.5);S(29.4,slide(.6,500,220),.25)
S(30.4,creak(1.5,110),.35);S(32.2,creak(1.5,80),.5);S(33.6,thunk(75,.4),.9);S(34.1,creak(.5,70),.5);hit(34.55,.8);S(35.8,pop(),.3)
for i in range(7):S(35.9+i*.42,pop(),.22)
S(40.2,dink(1200,.4),.2);S(42.55,whoosh(.4),.6);hit(42.6,1.1);S(42.65,slide(.45,300,900),.25);S(43.0,squeak(.3),.2)
# 3
hit(47.25,1);S(50.5,gun(),.8);S(52.4,flap(1.8,9),.5);S(52.5,whoosh(1.2),.9)
for i in range(16):S(52.4+i*.12,thunk(180,.08),.25)
S(54.9,whoosh(.4),.4);S(55.25,whoosh(.5),1.2);S(55.3,slide(1.6,700,1500),.12);S(58,squeak(.4,600,1000),.25);S(58.8,squeak(.4,700,1100),.25);S(59.6,squeak(.4,650,1000),.25)
hit(61.3,1);S(62.2,ting(),.3);
for i in range(6):S(64.3+i*.3,ting(),.13)
S(67,sting(),.35)
# 4
for i in range(4):S(69.3+i*.6,thunk(65,.3),.9)
S(71.6,creak(1.7,90),.35);S(73.6,scrape(1.2),.35);S(74.6,scrape(1.2),.35);S(77.3,slide(.4,900,300),.2);hit(77.7,1.3);S(77.75,slide(.9,300,1400),.3)
S(80,riser(1),.5);S(81.0,thunk(110,.3),1.4);S(81.0,clang(3,520),1.0);S(81.02,clang(3,780),.4)
S(84.4,slide(.5,420,900),.35);S(84.95,wobble(1.1,900,700),.3);
for i in range(5):S(84.5+i*.4,dink(1500+200*(i%3),.3),.16)
S(86.8,tick(0),.2);S(88.2,pop(),.25)
# 5
S(89.2,leaves(2.6),.25);S(91.85,water(1.65),.35);S(91.9,rumble(1.5),.4)
for i,x in enumerate((.2,.55,.9,1.25)):S(93.5+x,clang(.9,280+i*40),.4);S(93.5+x,thunk(90,.25),.7)
S(99.65,pop(),.5)
for x in(.05,.7,1.35):S(100.35+x,thunk(230,.12),.9);S(100.35+x,dink(900,.25),.3)
S(102.6,whoosh(.9),.5);S(104.35,snap(),.35);S(104.36,ting(),.5);S(109.5,whoosh(.8),.4);S(110.7,sting(),.35);S(112.5,riser(1.35),.5);hit(113.85,1.4);S(113.85,crash(.9),.5);S(116.8,pop(),.25)
S(119.9,snap(),.6);S(119.95,rumble(1.2),.7);S(121.55,ting(),.3);hit(121.95,1.3);S(121.95,clang(1.6,240),.5);S(122.7,riser(.85),.7);hit(123.55,2);S(123.55,crash(2),1);S(123.6,boom(2.6,32),1.1);S(124,rumble(2),1.3);S(125.9,scrape(1.6),.4);S(125.9,rumble(1.8),1)
for i in range(3):S(127.75+i*.62,pop(),.3)
for i in range(25):S(129.65+i/17,dink(500*2**(i/14),.18),.16)
S(132,wow(1),.3);S(136.3,tick(1),.12);S(140.6,rumble(.8),.4)
for i in range(4):S(142.9+i*.35,thunk(150,.1),.25)
# 6
S(144.3,leaves(3),.3)
for i in range(7):S(146.8+i*.3,thunk(170,.08),.2)
S(151.6,whoosh(1.1),1.1);S(152.5,whoosh(.6),.8);S(152.7,firebed(30.6-1.5),.32)
for i in range(3):S(154+i*.55,thunk(120,.12),.35)
S(156.9,riser(.6),.5);S(157.5,thunk(130,.3),1.4);S(157.5,snap(),.6);S(157.52,boom(1),.8);S(157.9,slide(1.1,400,1500),.3);S(159.15,flap(.4),.5);S(161.5,whoosh(.9),1.1);S(161.6,slide(1.1,1300,400),.22);S(162.7,crash(1),.7)
for i in range(4):S(162.8+i*.2,snap(),.3)
S(164,wow(1),.3);S(165.4,squeak(.4,420,300),.14);S(166.8,squeak(.4,400,290),.14)
for i in range(6):S(168.8+i*.2,thunk(160,.1),.25)
S(174.8,creak(1.6,80),.5);S(177.05,snap(),1.3);S(177.05,crash(1.2),.8);S(177.05,boom(1),.7)
for x in(178.7,179.7,180.3):S(x,heart(),.8)
S(180.85,gun(),1.1);S(181.45,riser(1.4),.35)
# 7
S(183.5,leaves(8),.14)
for i in range(4):S(183.6+i*.5,thunk(150,.1),.2)
S(193.9,ting(),.3);S(195.9,sting(),.4);S(196,rumble(1),.4);S(197.3,clang(.5,700),.12);S(204.1,leaves(2.6),.25)
for i in range(9):S(210.95+i*.2,thunk(100+20*(i%2),.2),.95);S(210.95+i*.2,snap(),.18)
S(213.7,thunk(70,.4),1.1);S(216.6,pop(),.4);S(216.7,dink(900,.2),.2);S(218.9,thunk(220,.12),.7);S(218.92,whoosh(.4),.6);S(219.1,wow(1.1),.5)
S(221.2,creak(1.9,130),.4);S(221.2,riser(2),.6);S(223.2,thunk(150,.3),1.5);S(223.2,snap(),.7);S(223.2,boom(1.2),.9)
for i in range(4):S(224.2+i*.65,whoosh(.5),.6)
for i in range(4):
    t=226.9+(i+.6)/1.35
    if t<229.4:hit(t,1.2);S(t,crash(.6),.4)
S(229.5,leaves(2.4),.25);S(231.9,riser(1),.8);hit(232.9,2);S(232.9,crash(2.4),1.4);S(232.95,boom(2.6,30),1.2);S(233,rumble(1.6),1)
# 8
for i in range(4):S(236.4+i*.55,boom(.6,60),.35)
S(236.2,brass([midi(57),midi(61),midi(64)],1.3),.5)
for a,b,g in[(239.2,242.8,.18),(242.8,245.2,.3),(252.65,256.1,.25),(262.6,265.4,.4)]:S(a,machine(b-a),g)
for i in range(4):S(243+i*.55,creak(.4,90),.25)
S(247.2,ting(),.35)
for i in range(5):S(251.5+i*.22,dink(600*2**(i/6),.3),.25)
for i in range(3):hit(259.9+i*.68,.7)
S(262.1,riser(.65),.6);hit(262.8,1.6);S(262.9,whoosh(1.4),1);S(263,scrape(2),.35);S(263.8,bell(.9),.25)
S(266.1,whoosh(.4),.6);S(266.95,clang(.8,900),.35);S(268.8,rumble(1),.6);S(270.6,creak(1.3,90),.3);S(272.6,riser(.85),.7);S(273.4,clang(3,430),1.0);hit(273.4,1.4)
S(273.5,creak(.6,60),.4);S(276.1,creak(1.9,170),.4);S(276.4,scrape(1.6),.3);S(278,ting(),.4)
S(279.5,crowd(1.9,3000),.45)
for i in range(16):S(279.5+i*.11,thunk(170+30*(i%3),.08),.25)
S(282.3,flap(.4),.7);S(284.8,creak(1.3,70),.4);S(286.0,crash(.6),.35);S(287.4,clang(.6,500),.25);S(287.6,riser(.5),.4);hit(288.15,1.7);S(288.15,clang(2,230),.7);S(288.15,crash(1),.6)
for i in range(18):S(289.6+i*.11,thunk(190,.07),.25)
for x in(294.2,295.05):hit(x,1.3);S(x,clang(1.6,250),.5)
S(296.1,whoosh(.9),.6);S(297.05,whoosh(.9),1.4);S(297.05,boom(1.2),.9);S(298,slide(1.7,1500,500),.28);S(299.7,ting(),.6)
S(300.1,slide(3.6,300,120),.12)
for x in(300.4,301.6,302.8,303.7):S(x,heart(),.8)
S(304.05,riser(.42),.6);hit(304.5,2);S(304.5,boom(2.6,30),1.2);S(304.5,gun(),.5);S(304.6,whoosh(2),1.2);S(305.2,flap(3.4,14),.55);S(305.6,whoosh(2.8),.9)
S(309,scrape(2.2),.2);S(311.55,clang(.5,650),.35);S(311.9,clang(.3,1100),.2)
for x in(.35,.85,1.3,1.75):S(312.85+x,gun(),1.0)
for x in(315.05,315.35,315.65):S(x,tick(1),.5)
S(316.4,slide(4.2,220,110),.18);S(316.5,whoosh(2),.4);S(318.6,whoosh(2),.4)
for x in(317,318.4,319.8):S(x,heart(),.7)
S(321.2,whoosh(1.4),.4)
for i,x in enumerate((.45,.95,1.45,1.95)):S(323.5+x,ting(),.5);S(323.5+x,thunk(260,.1),.7);S(323.5+x-.2,whoosh(.25),.5)
for i in range(4):S(331.65+.15+i*.55+.36,dink(2300+180*i,.5),.4);S(331.65+.15+i*.55+.7,dink(2500+180*i,.25),.18)
S(337.2,leaves(4.6),.2);S(338.9,ting(),.18)
# ---------- MIKS
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
v=np.frombuffer(raw,np.float32);voice=np.zeros(N,np.float32);voice[:min(N,len(v))]=v[:N]
e=np.abs(voice);k=int(.12*SR);c=np.cumsum(np.concatenate([np.zeros(k),e,np.zeros(k)]).astype(np.float64));e=((c[2*k:]-c[:-2*k])/(2*k))[:N];act=np.clip(e/(np.percentile(e,95)*.35),0,1).astype(np.float32)
sf=np.tanh(sfx*.6)*.62;mu=np.tanh(music*.55)*.5
dl=int(.011*SR);mr=np.concatenate([np.zeros(dl,np.float32),mu[:-dl]])
def bed(m):return m*(1-.66*act)+sf*(1-.5*act)
B=[bed(mu),bed(.55*mu+.45*mr)]
r=lambda x:20*np.log10(np.sqrt(np.mean(x[act>.6]**2))+1e-9);print("ovoz - fon: %.1f dB"%(r(voice)-r(B[0])),"pauzada fon %.1f dB"%(20*np.log10(np.sqrt(np.mean(B[0][act<.1]**2)))))
fd=int(1.0*SR);w=np.ones(N,np.float32);w[-fd:]=np.linspace(1,0,fd)
o=np.stack([(voice+b*w)*.6 for b in B],1);print("cho'qqi",np.abs(o).max())
with wave.open(sys.argv[2],"wb") as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes())
