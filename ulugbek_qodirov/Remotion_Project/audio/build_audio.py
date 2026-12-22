"""Original score (FluidR3 samples, MIT) + synthesised SFX + voice chain. Usage: build_audio.py voice.wav out.wav tmpdir"""
import numpy as np,sys,subprocess,mido,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=47.8;N=int(D*SR);voice,out,tmp=sys.argv[1:4];rng=np.random.default_rng(7)
# ---------- score ----------
ev=[]  # (time, ch, note, vel, dur)
P={0:48,1:44,2:0,3:43,4:89,5:47,6:116,7:45,8:42}
def n(t,ch,p,v,d): ev.append((t,ch,p,v,d))
E8=.326
CH={'Am':(45,[57,60,64]),'F':(41,[57,60,65]),'C':(48,[55,60,64]),'G':(43,[55,59,62]),'Dm':(50,[57,62,65]),'E':(40,[56,59,64])}
def sect(t0,t1,prog,ost=0,pad=0,bass=0,drum=0,piano=0,grow=1.0,bar=8):
    k=0;t=t0
    while t<t1-.05:
        c=CH[prog[(k//bar)%len(prog)]];g=1+(grow-1)*(t-t0)/(t1-t0);i=k%bar;d=min(bar*E8,t1-t)
        if i==0:
            if pad:
                for x in c[1]: n(t,0,x,int(pad*g),d*1.02);n(t,4,x-12,int(pad*g*.8),d)
            if bass: n(t,3,c[0]-12+(12 if c[0]<41 else 0),int(bass*g),d)
        if ost:
            pat=[c[0],c[1][0],c[1][1],c[1][0],c[1][2],c[1][0],c[1][1],c[1][0]]
            n(t,7,pat[i%8]+(0 if i%8 else 0),int(ost*g*(1.15 if i%4==0 else .85)),E8*.8);n(t,8,c[0]-12 if c[0]>=48 else c[0],int(ost*g*(.9 if i%2==0 else .6)),E8*.55)
        if drum and i in(0,3,6): n(t,6,{0:45,3:52,6:50}[i],int(min(120,drum*g*(1 if i==0 else .7))),.5)
        if piano and i in(0,3,5): n(t,2,c[1][{0:2,3:1,5:0}[i]]+12,int(piano*g),1.6)
        t+=E8;k+=1
sect(.42,5.02,['Am','F'],ost=62,pad=34,bass=62,piano=46,grow=1.2)
sect(5.02,12.3,['Am','F','C'],ost=66,pad=44,bass=70,drum=62,piano=48)
sect(12.34,16.3,['Dm','Am'],ost=74,pad=48,bass=74,drum=74,grow=1.12)
sect(16.3,18.3,['F','G'],ost=76,pad=52,bass=76,drum=60,grow=1.2)
sect(18.3,23.3,['C','G','Am','F'],ost=80,pad=66,bass=84,drum=84,piano=60,grow=1.1)
for t,p,v in[(23.5,69,58),(24.15,72,54),(24.8,76,60),(25.55,74,50),(26.1,72,54),(26.75,69,50),(27.35,64,56)]: n(t,2,p,v,2.2);
for t,c in[(23.5,'Am'),(25.55,'F'),(27.2,'E')]:
    n(t,2,CH[c][0],46,2.4)
    for x in CH[c][1]: n(t,0,x,32,2.0)
sect(28.2,35.65,['Am','F','Dm','E'],ost=70,pad=42,bass=76,drum=70,grow=1.4)
sect(35.68,37.5,['F','G'],ost=100,pad=84,bass=98,drum=110,grow=1.2,bar=3)
for x in(33,40,45): n(37.8,0,x,44,1.8)
n(38.3,2,76,56,2);n(38.95,2,72,50,2)
sect(39.56,44.15,['F','C','G'],ost=76,pad=74,bass=82,drum=76,piano=58,grow=1.15)
for x in(45,52,57,59): n(44.2,1,x,62,3.2)
for i in range(9): n(44.9+i*E8,8,45,54+i*3,E8*.5)
for x in(33,45,57,64): n(47.38,0,x,60,.4)
mf=mido.MidiFile(ticks_per_beat=1000);tr=mido.MidiTrack();mf.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=1000000))
msgs=[(0,0,mido.Message('program_change',channel=c,program=p)) for c,p in P.items()]
pan={0:64,1:60,2:74,3:56,4:64,5:64,6:64,7:44,8:86}
msgs+=[(0,1,mido.Message('control_change',channel=c,control=10,value=p)) for c,p in pan.items()]+[(0,1,mido.Message('control_change',channel=c,control=91,value=80)) for c in P]
for t,c,p,v,d in ev: msgs+=[(t,3,mido.Message('note_on',channel=c,note=p,velocity=max(1,min(127,v)))),(t+d,2,mido.Message('note_off',channel=c,note=p))]
last=0
for t,_,m in sorted(msgs,key=lambda x:(x[0],x[1])): k=int(round(t*1000));tr.append(m.copy(time=k-last));last=k
mf.save(tmp+'/s.mid')
subprocess.run(['fluidsynth','-ni','-q','-g','.8','-r',str(SR),'-R','1','-C','0','-F',tmp+'/m.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',tmp+'/s.mid'],check=True,stdout=subprocess.DEVNULL)
m,_=sf.read(tmp+'/m.wav');M=np.zeros((N,2));L=min(N,len(m));M[:L]=m[:L]
T=np.arange(N)/SR
def flt(x,lo=None,hi=None):
    if lo: x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
gate=np.interp(T,[0,37.50,37.58,37.76,37.8,47.0,47.7,47.8],[1,1,0,0,1,1,.6,0]);M*=gate[:,None]
# carve speech band
M=M-.42*flt(M,500,3500)
# ---------- sfx ----------
F=np.zeros((N,2));ir=rng.normal(size=(int(1.6*SR),2))*np.exp(-np.arange(int(1.6*SR))/SR*4.2)[:,None];ir=flt(ir,200,6000);ir/=np.sqrt((ir**2).sum(0))
def put(x,t,g=1,wet=0,pan=0):
    if x.ndim==1: x=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    if wet: y=fftconvolve(np.pad(x,((0,SR),(0,0))),ir,axes=0)[:len(x)+SR];y[:len(x)]+=0;x=np.pad(x,((0,len(y)-len(x)),(0,0)))+wet*y
    i=int(t*SR);j=max(0,-i);i=max(0,i);x=x[j:j+N-i];F[i:i+len(x)]+=x*g
tt=lambda d:np.arange(int(d*SR))/SR
def whoosh(d=.45,lo=300,hi=5000,pk=.6):
    t=tt(d);x=rng.normal(size=(len(t),2));e=np.where(t<pk*d,(t/(pk*d))**2.5,(1-(t-pk*d)/((1-pk)*d))**2)
    a,b=flt(x,lo,hi*.35),flt(x,lo*2,hi);k=np.clip(e,0,1)[:,None];y=(a*(1-k)+b*k)*k;return y/np.abs(y).max()
def boom(d=1.1,f0=95,f1=36,click=.5):
    t=tt(d);x=np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*16))/SR)*np.exp(-t*4.2);x=np.tanh(x*1.8);c=flt(rng.normal(size=len(t)),900,7000)*np.exp(-t*70)*click;return x+c
def riser(d):
    t=tt(d);k=t/d;x=flt(rng.normal(size=(len(t),2)),700,9000)*(k**3)[:,None]*.5;s=np.sin(2*np.pi*np.cumsum(180*2**(k*2.2))/SR)*k**2.5*.22;return x+s[:,None]
def tick(f=2600,d=.035): t=tt(d);return (np.sin(2*np.pi*f*t)+.6*rng.normal(size=len(t)))*np.exp(-t*160)
def shutter(): t=tt(.12);return flt(rng.normal(size=len(t)),1200,9000)*(np.exp(-t*110)+.8*np.exp(-np.abs(t-.055)*150))
def tone(fs,d,dec=3): t=tt(d);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*dec*(1+i*.4))/(i+1) for i,f in enumerate(fs))
def noise(d,lo,hi,a=.1,r=.3): t=tt(d);return flt(rng.normal(size=(len(t),2)),lo,hi)*np.interp(t,[0,a,d-r,d],[0,1,1,0])[:,None]
W=.20;B=.42
for i in range(4): put(shutter(),i*.1,.34,pan=(-.4,.4,-.2,.2)[i])
put(boom(1.3,120),.4,.5,.25);put(boom(.7,140,50),.86,.30)
t=tt(.26);put(flt(rng.normal(size=len(t)),1500,8000)*np.sin(np.pi*t/.26)**.6,1.97,.16);put(boom(.6),2.2,.26);put(whoosh(.5,150,2500),2.3,W)
def cut(at,w=W,d=.45): put(whoosh(d),at-.6*d+.03,w)
for c in(2.76,5.02,6.78,8.8,10.18,12.34,13.46,18.3,20.28,33.0,35.68,38.3,39.56,41.12,42.5,44.2,45.98): cut(c)
for i in range(12): put(tick(1700+i*90,.05),3.26+i*.07,.09,.3,pan=((i%3)-1)*.5)
put(riser(.55),4.78,.22);put(boom(1.5,110,34),5.36,B,.3);put(boom(.8),5.68,.3)
for i in range(4): put(flt(boom(.18,180,70,1.4),60,3000),7.8+i*.26,.26)
put(boom(.9),7.8,.24)
for i in range(5): put(tick(3800,.05)*.8,8.95+i*.23,.07)
put(whoosh(1.0,100,1500,.25),11.45,.24);put(tone([220,277],1.6,2.2),11.5,.05,.6)
put(boom(.25,220,80,1.2),12.5,.32);put(boom(.4,170,55,1.5),12.94,.46)
for i in range(8): put(tone([760+i*45],.09,30),14.66+i*.06,.08)
x=tt(.2);put(flt(rng.normal(size=len(x)),700,9000)*np.exp(-x*45)+tone([950,1430],.2,35)*.6,16.84,.5,.35)
put(whoosh(.4),16.9,W);cut(17.1,.16)
put(boom(.7,130,48),18.5,.32);cut(18.98);put(boom(.7,130,48),19.14,.32)
for i in range(9): put(tick(2300,.04),20.3+.7*(i/8)**.7,.13)
put(boom(1.,120,40),21.0,B,.2);put(riser(.8),21.34,.18);put(boom(1.2,110,38),22.14,.36,.3)
for i,f in enumerate((1046,1318,1568,2093)): put(tone([f,f*2.01],1.4,3),22.14+i*.05,.045,.7)
put(noise(.5,60,400,.05,.4),23.35,.2);put(boom(1.8,60,30,0),24.42,.34,.4)
for k in range(3):
    for q in(0,.24): put(boom(.3,70,42,0),23.55+k*.95+q,.26 if q==0 else .18)
put(noise(2.5,120,900,.8,.8),25.6,.014);put(boom(1.4,60,32,0),27.3,.2,.4)
for i in range(30):
    u=i/29;put(tick(1500+i*30,.03),28.75+.97*(.5*(2*u)**.45 if u<.5 else 1-.5*(2-2*u)**.45),.09)
put(boom(1.4,120,34),29.72,.5,.3)
for i in range(3): put(tone([980],.13,8),31.65+i*.27,.08)
put(boom(.6),30.98,.24);put(boom(.6),31.72,.24)
put(boom(.5,140,50,1),32.36,.36)
for h in(33.08,33.26): put(boom(.3,200,60,1.6),h,.34)
put(boom(.2,240,90,1.2),33.7,.24);put(riser(1.0),33.6,.3)
for i in range(12): put(tick(2800-i*110,.03),34.04+i*.045,.1)
x=tt(.9);put(boom(1.4,150,32,1.2)[:len(x)]+tone([410,627,1130,1710],.9,7)*.22,34.64,.55,.3)
for i in range(6): put(whoosh(.24,500,6000),35.6+i*.17,.09,pan=(-.5,.5)[i%2])
put(riser(1.75),35.75,.3);put(boom(.9,120,40),36.64,.36);put(noise(1.7,400,3500,.5,.05),35.85,.018)
x=tt(.12);put(whoosh(.18,300,7000,.95),37.38,.3)
put(noise(.95,50,1600,.25,.35),37.66,.10);put(boom(1.2,80,32,.1),38.32,.3,.4);put(whoosh(1.2,150,2200,.5),38.3,.13)
put(whoosh(.9,150,3000,.6),39.56,.13);put(boom(1.2,120,38),40.54,.44,.3)
for x_ in(41.5,41.78,42.05): put(boom(.6,130,46),x_,.32);cut(x_,.12,.3)
put(boom(.8),42.98,.28);put(noise(1.3,500,4000,.25,.5),42.9,.03)
put(riser(.7),44.18,.26);put(boom(1.8,120,30),44.9,.55,.4)
put(tone([880,1320],.25,12),46.05,.10,.3)
for i in range(11): put(tick(3400+200*(i%3),.025),46.75+i*.059,.10)
put(tone([1174,1760],.4,7),47.5,.13,.3)
sf.write(tmp+'/music.wav',M,SR);sf.write(tmp+'/sfx.wav',F,SR)
# ---------- voice ----------
subprocess.run(['ffmpeg','-v','error','-y','-i',voice,'-af','highpass=f=75,afftdn=nr=8:nf=-52,equalizer=f=220:t=q:w=1.1:g=-1.5,equalizer=f=3300:t=q:w=1.2:g=1.8,deesser=i=0.25:m=0.4:f=0.5,acompressor=threshold=-20dB:ratio=2.4:attack=12:release=140:makeup=2,equalizer=f=9500:t=h:w=4000:g=1.2,loudnorm=I=-16:TP=-2:LRA=7','-ar',str(SR),'-ac','1',tmp+'/v.wav'],check=True)
v,_=sf.read(tmp+'/v.wav');V=np.zeros(N);L=min(N,len(v));V[:L]=v[:L]
env=np.sqrt(sosfilt(butter(1,6,'lp',fs=SR,output='sos'),V**2).clip(0));k=np.clip(env/.06,0,1)
k=sosfilt(butter(1,4,'lp',fs=SR,output='sos'),k).clip(0,1)
rms=lambda x:np.sqrt((x**2).mean())
mus=M/rms(M)*rms(V)*10**(-10/20)*(1-.42*k)[:,None]*np.interp(T,[0,11,12.3,23.2,23.6,28,28.4,35.6,37.5,44.2,47.8],[1.7,1.5,1.1,.9,3.4,3.4,1.2,.95,.95,1.1,1.8])[:,None]
fx=F*.7*(1-.2*k)[:,None]
mix=V[:,None]+mus+fx
print('voice/music dB under speech',20*np.log10(rms(V[k>.8])/rms(mus[k>.8])),'fx',20*np.log10(rms(V[k>.8])/rms(fx[k>.8])),'peak',np.abs(mix).max())
sf.write(tmp+'/pre.wav',mix,SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i',tmp+'/pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.84:level=disabled','-ar',str(SR),out],check=True)
