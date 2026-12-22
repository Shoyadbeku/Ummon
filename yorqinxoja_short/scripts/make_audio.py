"""Original musiqa (MIDI -> FluidSynth) + sintez qilingan SFX + ovozga moslangan miks."""
import numpy as np,mido,subprocess as sp,os,wave
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T='/tmp/ummon_audio'; os.makedirs(T,exist_ok=True)
SR=48000; D=64.93; N=int(D*SR); rng=np.random.default_rng(8)
# ---------- SCORE ----------
ev=[]; PR={'piano':0,'cel':8,'str':48,'slow':49,'cello':42,'pizz':45,'trem':44,'horn':60,'choir':52,'harp':46,'bass':43,'timp':47}
CH={k:(i if i<9 else i+1) for i,k in enumerate(PR)}
def n(i,t,d,p,v=70):
    for q in (p if isinstance(p,(list,tuple)) else [p]): ev.append((t,1,CH[i],q,v)); ev.append((t+d,0,CH[i],q,0))
# hook
n('bass',0,2.9,[38,26],95); n('timp',0.02,1,38,110); n('trem',0,1.1,[62,65,69],70)
n('str',1.14,1.8,[50,57,62,65,74],92); n('horn',1.14,1.7,[50,57],70); n('timp',1.14,1,38,115)
# 1998: soat
for k in range(8): n('pizz',3.0+k*.23,.2,[62,65,69,65][k%4],50+k*3)
n('piano',4.9,1.6,[38,50,57,62],72); n('piano',5.3,.8,69,60); n('piano',5.7,.9,65,56); n('piano',6.1,.9,64,54); n('slow',3,3.8,[38,45],48)
# shamol
n('trem',6.75,1.0,[62,65],45); n('trem',7.72,1.7,[62,65,68,74],85); n('bass',7.72,1.7,[38,26],90); n('horn',8.38,1.05,[44,50],82); n('timp',8.38,1,38,112)
# qaynona
for t,p in [(9.5,62),(10.0,65),(10.5,64),(11.1,61),(11.7,62),(12.3,65),(12.86,68),(13.4,67)]: n('piano',t,1.1,p,50)
n('slow',9.5,2.2,[38,50,57],44); n('slow',11.8,2.4,[37,49,55],46)
# xabar -> avtohalokat: ostinato
t=14.2;k=0
while t<20.4:
    n('cello',t,.16,[38,38,45,38,41,38,45,44][k%8],58+int(40*(t-14.2)/6.2)); t+=.194; k+=1
n('trem',15.5,1.6,[57,62,65],58); n('trem',17.1,1.7,[58,62,65,70],72); n('trem',18.8,1.7,[61,64,67,70,73],92); n('horn',18.8,1.65,[37,49],80)
n('piano',15.52,1.4,[26,38],98)
# jimlik
n('piano',20.52,2.0,[21,22,26,33],112); n('slow',21.3,1.0,[38,45],24)
# 5 yosh: musiqa qutichasi
for t,p in [(22.0,74),(22.35,77),(22.7,81),(23.05,77),(23.6,79),(23.95,76),(24.3,72),(24.7,74),(25.05,77),(25.4,81),(25.9,69),(26.2,74)]: n('cel',t,.9,p,62)
n('slow',22,2.1,[50,57],36); n('slow',24.1,1.3,[48,55],34); n('slow',25.4,1.1,[46,53],36)
# Zohida: vals
for i,(b,c) in enumerate([(41,[57,60,65]),(48,[55,60,64]),(46,[58,62,65]),(48,[58,60,64])]):
    t=26.45+i*1.12; n('bass',t,.5,b,72); n('harp',t+.37,.3,c,54); n('harp',t+.74,.3,c,50); n('str',t,1.1,c,44)
for t,d,p in [(26.45,.74,72),(27.19,.37,77),(27.57,.74,79),(28.3,.37,76),(28.69,.74,82),(29.43,.37,81),(29.8,1.1,79)]: n('str',t,d,p,76)
# ayriliq
n('slow',31,1.75,[50,57,62],56); n('slow',32.7,1.4,[46,53,62],52); n('slow',34.05,.8,[45,52,61],44)
for t,d,p in [(31,.7,69),(31.7,.95,65),(32.66,.7,62),(33.3,.7,58),(34.05,.85,57)]: n('cello',t,d,p,96)
# tayanch -> ish: umid
prog=[(34.9,[50,57,65],38),(36.5,[46,58,65],34),(38.25,[53,60,69],41),(39.9,[48,60,67],36),(41.2,[50,57,65],38)]
for i,(t0,c,b) in enumerate(prog):
    t1=prog[i+1][0] if i+1<len(prog) else 42.45
    n('slow',t0,t1-t0,c,46+i*4); n('bass',t0,t1-t0,b,60+i*4); t=t0;k=0
    while t<t1-.05: n('piano',t,.35,([*c,c[1]])[k%4]+12,52+i*4); t+=(t1-t0)/6; k+=1
for k in range(8): n('pizz',40.44+k*.13,.12,62+[0,3,7,10,12,10,7,3][k],72)
# forma
for k in range(9): n('timp',42.5+k*.42,.3,38 if k%2==0 else 45,58+k*3)
n('horn',43.72,1.1,[50,57],72); n('horn',44.8,1.35,[53,60],76); n('str',42.5,1.2,[50,57,62],52); n('str',43.72,2.4,[46,53,58],58)
n('trem',46.2,1.3,[50,55,62],48); n('trem',47.5,1.4,[49,55,64],56)
# orzu -> cho'qqi
n('str',48.92,1.7,[46,58,65,70],60); n('bass',48.92,1.7,34,64)
for k in range(7): n('piano',48.92+k*.24,.4,[58,62,65,70,74,70,77][k],64)
n('str',50.62,1.1,[48,60,64,67],66); n('bass',50.62,1.1,36,66)
for t0,c,b in [(51.7,[50,62,65,69],38),(52.72,[53,60,65,72],41),(53.94,[55,62,67,70,74],43)]:
    n('str',t0,1.2,c,78); n('bass',t0,1.2,b,84); n('horn',t0,1.1,c[:2],70)
    for k in range(6): n('piano',t0+k*.2,.3,c[k%len(c)]+12,68)
n('trem',54.5,.7,[69,73,76,81],88)
for k in range(8): n('timp',54.5+k*.085,.1,45,70+k*7)
C=[(55.18,[50,62,66,69,74],38),(56.14,[47,59,62,66,74],35),(57.1,[55,62,67,71,79],43),(58.0,[57,61,64,69,81],45),(58.7,[57,64,69,73,81],33)]
for i,(t0,c,b) in enumerate(C):
    d=(C[i+1][0] if i+1<len(C) else 59.5)-t0
    n('str',t0,d,c,102); n('horn',t0,d,c[:3],92); n('choir',t0,d,c[1:4],74); n('bass',t0,d,[b,b-12] if b>36 else b,104); n('timp',t0,.8,38 if i%2==0 else 45,115)
for t,d,p in [(55.18,.5,81),(55.66,.48,78),(56.14,.96,86),(57.1,.45,83),(57.55,.45,81),(58,.7,85),(58.7,.8,88)]: n('str',t,d,p,110)
# savol
n('slow',59.5,1.9,[50,57,64,69],54); n('slow',61.6,1.7,[43,55,62,69],62)
for t,p in [(59.5,69),(60.0,74),(60.8,76),(61.66,71),(62.3,74),(62.8,79)]: n('piano',t,1.2,p,62)
n('piano',63.38,1.5,[38,50,57,66,74],78); n('slow',63.38,1.4,[50,57,62,66],60); n('cel',63.6,.8,86,58); n('cel',63.85,.8,90,54)
m=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000))
PAN={'piano':64,'cel':80,'str':52,'slow':64,'cello':84,'pizz':44,'trem':44,'horn':40,'choir':64,'harp':90,'bass':74,'timp':64}
for k,c in CH.items():
    tr.append(mido.Message('program_change',channel=c,program=PR[k])); tr.append(mido.Message('control_change',channel=c,control=10,value=PAN[k])); tr.append(mido.Message('control_change',channel=c,control=91,value=74))
last=0
for t,on,c,p,v in sorted(ev,key=lambda e:(e[0],e[1])):
    tk=round(t*960); tr.append(mido.Message('note_on' if on else 'note_off',channel=c,note=p,velocity=v,time=max(0,tk-last))); last=max(last,tk)
m.save(T+'/s.mid')
sp.run(['fluidsynth','-ni','-q','-g','0.55','-r',str(SR),'-R','1','-C','0','-o','synth.reverb.room-size=0.82','-o','synth.reverb.level=0.6','-F',T+'/music.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',T+'/s.mid'],check=True)
def rd(f):
    a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-']),dtype=np.float32).reshape(-1,2)
    o=np.zeros((N,2),np.float32); o[:min(N,len(a))]=a[:N]; return o
# ---------- SFX ----------
L=np.zeros((N+SR*6,2))
def put(x,t,g=1,pan=0.):
    i=int(max(0,t)*SR); x=np.asarray(x); x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1) if x.ndim==1 else x; x=x[:len(L)-i]; L[i:i+len(x)]+=x*g
tt=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); return np.fft.irfft(F,len(x))
nz=lambda d:rng.standard_normal(int(d*SR))
nm=lambda x:x/(np.abs(x).max()+1e-9)
def sweep(d,f0,f1,peak=.6):   # whoosh: harakatlanuvchi filtr
    x=nz(d); t=np.linspace(0,1,len(x)); o=np.zeros_like(x); K=14
    for k in range(K):
        c=f0*(f1/f0)**(k/(K-1)); o+=bp(x,c*.8,c*1.25)*np.exp(-((t*(K-1)-k)/1.8)**2)
    e=np.where(t<peak,(t/peak)**2.2,((1-t)/(1-peak))**1.6); return nm(o*e)
def boom(d=1.8,f=48): t=tt(d); return nm(np.sin(2*np.pi*(f*t+38*(1-np.exp(-t*16))/16*2))*np.exp(-t*3.0)+bp(nz(d),60,900)*np.exp(-t*26)*.6)
def riser(d): t=tt(d); u=t/d; return nm((bp(nz(d),600,7000)*u**3*1.2+.3*np.sin(2*np.pi*(120*t+300*t*t/d))*u**2.5))
def tick(f=2600): t=tt(.05); return nm(np.sin(2*np.pi*f*t)*np.exp(-t*160)+bp(nz(.05),1500,8000)*np.exp(-t*260)*.6)
def thud(): t=tt(.3); return nm(np.sin(2*np.pi*95*t)*np.exp(-t*22)+bp(nz(.3),300,4500)*np.exp(-t*60)*.5)
def wind(d,a=.5):
    t=tt(d); m=sum(np.sin(2*np.pi*f*t+p) for f,p in [(.31,1),(.73,2),(1.3,.4)])/3
    w=bp(nz(d),150,900)*(.6+.4*m)+bp(nz(d),700,1500)*np.clip(m,0,1)*.7; e=np.minimum(1,np.minimum(t/a,(d-t)/a)); return nm(w*e)
def ring(d=.75): t=tt(d); s=sum(a*np.sin(2*np.pi*f*t) for f,a in [(1040,1),(1310,.8),(2090,.45),(2660,.3)]); return nm(s*(.35+.65*np.abs(np.sin(2*np.pi*11*t)))*np.minimum(1,(d-t)/.12)*np.minimum(1,t/.01))
def glass():
    d=1.4; t=tt(d); o=bp(nz(d),2500,14000)*np.exp(-t*12)
    for _ in range(46):
        s=rng.uniform(0,.55); f=rng.uniform(2200,9500); u=np.clip(t-s,0,None); o+=np.where(t>s,np.sin(2*np.pi*f*u)*np.exp(-u*rng.uniform(18,50)),0)*rng.uniform(.1,.5)
    return nm(o)
def crash(): d=1.6; t=tt(d); return nm(bp(nz(d),70,3200)*np.exp(-t*7)*1.4+bp(nz(d),200,1500)*np.exp(-((t-.13)/.05)**2)+nm(boom(d))[:len(t)]*.9)
def skid(d=.7): t=tt(d); f=880+60*np.sin(2*np.pi*7*t)-120*t; ph=2*np.pi*np.cumsum(f)/SR; return nm((np.sin(ph)+.6*np.sin(2.02*ph)+bp(nz(d),700,3000)*.8)*np.minimum(1,t/.1))
def heart(): t=tt(.6); f=lambda s,g:g*np.where(t>s,np.sin(2*np.pi*52*(t-s))*np.exp(-np.clip(t-s,0,None)*20),0); return nm(f(0,1)+f(.2,.7))
def crowd(d):
    t=tt(d); o=bp(nz(d),350,2600)*(.7+.3*bp(nz(d),.5,6)/.02*.02)
    for _ in range(40):
        f0=rng.uniform(180,520); v=2*np.pi*np.cumsum(f0*(1+.05*np.sin(2*np.pi*rng.uniform(3,7)*t+rng.uniform(0,6))))/SR; s=rng.uniform(0,d*.7); o+=.05*bp(np.sign(np.sin(v)),500,2400)*np.exp(-((t-s)/.5)**2)
    return nm(o)*np.minimum(1,np.minimum(t/.35,(d-t)/.6))
def paper(d=.28): t=tt(d); g=(rng.random(len(t)//400+1)>.45).repeat(400)[:len(t)]; return nm(bp(nz(d),1500,9000)*g*np.exp(-t*9))
def scratch(d): t=tt(d); return nm(bp(nz(d),1800,6500)*np.clip(np.sin(2*np.pi*5.5*t),0,1)**.7)
def coin(): t=tt(.5); f=rng.uniform(3200,4600); return nm(sum(np.sin(2*np.pi*f*r*t)/r for r in (1,1.47,2.09))*np.exp(-t*13))
def pop(f=520): t=tt(.12); return nm(np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*30))
def rev(x): return x[::-1]
put(boom(),0,.85); put(sweep(.55,300,5000,.85),.05,.3)
for t in (.56,.80,.98): put(thud(),t,.5); put(sweep(.2,800,6000),t-.1,.28)
put(boom(2.2,42),1.14,.95); put(sweep(.7,5000,200,.15),1.14,.3)
put(sweep(.5,400,4000,.8),2.6,.32)
u=0;t=3.05
while t<4.72: put(tick(2200+u*40),t,.2+.01*u,(-1)**u*.3); t+=.05+.0042*u; u+=1
put(boom(1.4),4.8,.6); put(paper(.35),5.3,.5); put(thud(),5.32,.4)
put(wind(4.6,.9),6.1,.42); put(paper(.5),6.4,.45,.3); put(sweep(.6,300,3000,.6),6.35,.4)
put(sweep(.6,200,2500,.7),7.3,.45); put(boom(2.6,38),8.86,.6); put(bp(nz(2.4),40,500)*np.exp(-tt(2.4)*1.7)*4,8.9,.10)
put(sweep(.4,2500,300,.3),9.35,.28); put(wind(2.1,.5),11.0,.26); put(sweep(.35,500,3000),12.68,.25)
for t in (12.95,13.3): put(thud(),t,.2); 
for k in range(6): put(tick(1900 if k%2 else 2500),14.2+k*.23,.42)
put(ring(.75),15.5,.17); put(boom(1.2),15.52,.6); put(sweep(.3,600,3000),16.2,.25)
put(riser(3.3),17.2,.42); put(bp(nz(3.4),50,260)*np.linspace(.2,1,int(3.4*SR)),17.1,.8); put(skid(.62),19.88,.13)
put(crash(),20.5,.95); put(glass(),20.52,.34)
for t in (21.35,): put(rev(sweep(.6,300,1500,.2)),t,.2)
for k in range(3): put(pop(380+k*90),22.25+k*.35,.2)
put(thud(),23.62,.45); put(scratch(1.0),24.7,.12); put(sweep(.8,1500,300,.4),25.75,.22)
put(sweep(.5,400,2600,.6),26.2,.28); put(bp(nz(3.4),2500,9000)*(rng.random(int(3.4*SR))>.9994),29.1,.0)
cr=np.zeros(int(4.4*SR)); idx=rng.integers(0,len(cr),130); cr[idx]=rng.uniform(-1,1,130); put(nm(bp(cr,900,7000)),26.5,.09)
put(crowd(1.5),29.6,.09)
put(sweep(.5,3000,300,.2),32.6,.18)
put(tick(900),34.02,.8); put(thud(),34.02,.55)
put(sweep(.4,400,2500),36.3,.28); put(bp(nz(.7),60,300)*np.linspace(0,1,int(.7*SR)),36.6,.6); put(thud(),37.1,.7); put(boom(1.2),37.12,.45)
put(sweep(.35,500,3500),38.05,.28)
for k in range(5): put(tick(2300+k*120),38.7+k*.075,.3)
put(thud(),39.08,.5)
for k in range(8): put(thud(),40.46+k*.125,.5,(-1)**k*.4); put(paper(.16),40.46+k*.125,.4,(-1)**k*.4)
for k in range(8): put(coin(),41.52+k*.105+rng.uniform(0,.03),.13,rng.uniform(-.5,.5))
put(sweep(.4,2500,400,.3),42.36,.24)
for k in range(3): put(thud(),43.76+k*.35,.45)
put(boom(1.1),44.45,.55); put(sweep(.3,700,4000),44.7,.28)
put(sweep(.4,500,2500),46.05,.25); put(thud(),47.76,.4)
for t in (48.95,49.75): put(heart(),t,.95)
put(sweep(.5,300,4000,.7),50.2,.3); put(sweep(.3,600,4000),51.6,.26); put(sweep(.3,600,4000),52.6,.26); put(sweep(.3,600,4000),53.82,.26)
put(riser(1.0),54.18,.4); put(boom(2.4,40),55.18,1.0); put(crowd(4.6),55.05,.30)
put(sweep(.4,500,3500),56.0,.3); put(boom(1.4),58.0,.6); put(sweep(.6,4000,250,.25),59.4,.34)
put(thud(),60.84,.5); put(sweep(.4,500,3000),61.45,.32); put(boom(1.3),62.3,.6)
put(pop(500),63.42,.4); put(pop(700),63.6,.3)
for k in range(9): put(tick(3000),63.95+k*.07,.14)
put(pop(900),64.62,.35)
def wr(f,x):
    x=np.clip(x,-1,1); w=wave.open(f,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
sfx=L[:N]*.55; wr(T+'/sfx.wav',sfx)
mu=rd(T+'/music.wav'); v=rd(R+'/public/audio/voice_clean.wav')
mu*=.30/np.sqrt((mu**2).mean())*.17   # RMS normallash
# dinamik ducking: ovoz konverti
e=np.convolve(np.abs(v[:,0]),np.ones(4800)/4800,'same'); e=np.clip(e/.06,0,1); k=int(.25*SR); e=np.convolve(e,np.ones(k)/k,'same')
g=1-.50*e
a=np.interp(np.arange(N)/SR,[0,20.45,20.6,21.6,22,55,55.2,59.4,59.8,64.3,64.9],[1,1.05,.9,.35,1,1,1.25,1.2,1,1,.0])
mu=mu*(g*a)[:,None]; mu[:,0],mu[:,1]=mu[:,0],mu[:,1]
sfx=sfx*(1-.28*e)[:,None]
wr(T+'/music_ducked.wav',mu)
mix=v*1.0+mu+sfx; wr(T+'/pre.wav',mix/max(1,np.abs(mix).max()))
r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); print('RMS dB ovoz/musiqa/sfx',*(round(float(r(x)),1) for x in (v,mu,sfx)))
sp.run(['ffmpeg','-v','error','-y','-i',T+'/pre.wav','-af','acompressor=threshold=-14dB:ratio=2:attack=12:release=180,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,alimiter=limit=0.84:level=false',R+'/public/audio/mix.wav'],check=True)
