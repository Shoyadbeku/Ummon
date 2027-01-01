"""Original musiqa va SFX noldan sintez qilinadi; asl ovoz yengil tozalanadi va miks qilinadi.
python3 score.py <ovoz.mp3> <mix.wav>"""
import numpy as np,subprocess,sys,json,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=462.9;N=int(D*SR);R=np.random.default_rng(11);F32=np.float32
H=os.path.dirname(os.path.abspath(__file__));sh=json.load(open(H+'/../src/data/shots.json'))
def flt(x,f,t,o=2):return sosfilt(butter(o,np.array(f)/(SR/2),t,output='sos'),x,axis=0)
def tt(d):return np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
mus=np.zeros((N,2),F32);sfx=np.zeros((N,2),F32);rev=np.zeros((N,2),F32)
def add(b,x,t,g=1,p=0,send=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    if i>=N:return
    x=x[:N-i];s=np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],1).astype(F32)*g;b[i:i+len(x)]+=s
    if send:rev[i:i+len(x)]+=s*send
C={}
def memo(f):
    def w(*a):
        k=(f.__name__,)+tuple(tuple(x) if isinstance(x,list) else x for x in a)
        if k not in C:C[k]=f(*a)
        return C[k]
    return w
@memo
def piano(m,d=3.6):
    t=tt(d);f=hz(m);x=sum((.58**k)*np.sin(2*np.pi*f*(k+1)*np.sqrt(1+.0004*(k+1)**2)*t)*np.exp(-t*(1+k*.9)) for k in range(7));return x*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.2)
@memo
def pad(ms,d,br):
    t=tt(d);x=np.zeros(len(t))
    for m in ms:
        for dt in(-.06,.0,.07):
            f=hz(m+dt);ph=R.random()*6.28;x+=sum(np.sin(2*np.pi*f*k*t+ph*k)/k**1.5 for k in range(1,8))
    e=np.clip(np.minimum(t/1.6,(d-t)/1.6),0,1);return flt(x,br,'low')*e/len(ms)/3
@memo
def cello(m,d):
    t=tt(d);f=hz(m)*(1+.0035*np.sin(2*np.pi*5.1*t)*np.minimum(1,t/1));p=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(p*k)/k**1.1 for k in range(1,10));return flt(x,1500,'low')*np.clip(np.minimum(t/.35,(d-t)/.5),0,1)*.35
@memo
def bass(m,d):
    t=tt(d);f=hz(m);return np.tanh(1.6*np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.minimum(1,t/.01)*np.exp(-t*2.2)*np.minimum(1,(d-t)/.05)
@memo
def tom(f=62):
    t=tt(.9);return np.sin(2*np.pi*(f*t+7*(1-np.exp(-t*22))/3))*np.exp(-t*5)+flt(R.normal(size=len(t)),700,'low')*np.exp(-t*30)*.5
@memo
def clock():
    t=tt(.05);return flt(R.normal(size=len(t)),[2200,6500],'band')*np.exp(-t*150)
@memo
def ost(m):
    t=tt(.34);f=hz(m);return flt(sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9)),2200,'low')*np.minimum(1,t/.008)*np.exp(-t*11)
# ---- musiqa: 84 bpm, do minor, 96 bpm; bo'limlar hikoya kayfiyatiga mos
B=60/96;BAR=4*B
SEC=[(0,14.1,'tense'),(14.1,29.9,'grand'),(29.9,43.3,'low'),(43.3,52.5,'chase'),(52.5,96,'warm'),(96,125,'hope'),(125,161.5,'chase'),(161.5,171,'low'),(171,197.7,'grand'),(197.7,235.3,'warm'),(235.3,271.1,'chase'),(271.1,318.5,'grand'),(318.5,336,'low'),(336,353.4,'sad'),(353.4,386.6,'hope'),(386.6,424.3,'chase'),(424.3,437.8,'grand'),(437.8,460,'warm'),(460,462.9,'end')]
mood=lambda t:next((s[2] for s in SEC if s[0]<=t<s[1]),'end')
PR={'def':[[36,55,60,63],[32,56,60,63],[29,53,56,60],[31,55,59,62]],'hope':[[32,56,60,63],[39,55,58,63],[34,53,58,62],[36,55,60,63]]}
MEL=[72,75,79,77,75,74,72,None,68,72,75,74,71,74,67,None]
for b in range(int(D/BAR)+1):
    t=b*BAR;s=mood(t+.4);c=PR['hope' if s in('hope','warm','fin','grand') else 'def'][b%4]
    if s=='end' and t>461:break
    add(mus,pad([x for x in c[1:]]+[c[0]+12],BAR+1.8,1500 if s in('grand','hope','fin') else 850),t-.1,{'sad':.2,'low':.24}.get(s,.3),0,.35)
    if s in('dark','sad','fin','grand','low'):add(mus,cello(c[0]+12,BAR+.4),t,.11 if s!='grand' else .15,-.25,.4)
    for i in range(4):
        q=t+i*B;s=mood(q)
        m=MEL[(b*4+i)%16]
        if m and s in('warm','hope','sad','low','fin','end') and (s in('warm','hope','fin') or i%2==0):add(mus,piano(m),q,.12,.2,.7)
        if s in('chase','grand') and i in(0,2):add(mus,tom(),q,.42 if i==0 else .26,0,.2)
        if s=='tense' and i==0:add(mus,tom(48),q,.4,0,.4)
        if s in('tense','chase','dark'):
            add(mus,clock(),q,.09,.4);add(mus,clock(),q+B/2,.05,-.4)
        if s in('chase','grand','fin') and i%2==0:add(mus,bass(c[0],B*1.9),q,.24)
    if s in('chase','grand','tense'):
        for i in range(16):
            q=t+i*B/4
            if mood(q) in('chase','grand','tense'):add(mus,ost(c[[1,2,3,2][i%4]]+(12 if mood(q)!='tense' else 0)),q,.075 if i%4 else .11,(-.45 if i%2 else .45),.2)
# ---- SFX
@memo
def whoosh(d=.42,hi=5000):
    n=int(d*SR);x=R.normal(size=n);t=np.linspace(0,1,n);o=np.zeros(n);K=14
    for k in range(K):
        a,b=k*n//K,(k+1)*n//K+400;f=300+(hi-300)*np.sin(np.pi*(k+.5)/K)**1.4;y=flt(x,[f*.55,min(f*1.5,20000)],'band');w=np.zeros(n);w[a:b]=1;w=np.convolve(w,np.hanning(801)/400,'same');o+=y*w
    return o*np.sin(np.pi*t**.75)**2
@memo
def impact(d=1.6,f=42):
    t=tt(d);x=np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*16))/5))*np.exp(-t*3.2);return np.tanh(1.6*(x+flt(R.normal(size=len(t)),1500,'low')*np.exp(-t*17)*.7))
@memo
def riser(d):
    t=tt(d);k=t/d;return flt(R.normal(size=len(t)),1500,'high')*k**2.6*.4+np.sin(2*np.pi*np.cumsum(180*2**(k*2))/SR)*k**3*.2
@memo
def tick(f=2000):
    t=tt(.035);return np.sin(2*np.pi*f*t)*np.exp(-t*170)
@memo
def popp(f=520):
    t=tt(.12);return np.sin(2*np.pi*(f*t+700*t*t))*np.exp(-t*34)
@memo
def ding(m=84):
    t=tt(1.6);f=hz(m);return(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*np.exp(-t*3.6)
@memo
def stamp():
    t=tt(.34);return np.sin(2*np.pi*88*t)*np.exp(-t*20)+flt(R.normal(size=len(t)),2400,'low')*np.exp(-t*55)
@memo
def paper():
    t=tt(.16);return flt(R.normal(size=len(t)),[1500,8000],'band')*np.exp(-((t-.06)/.035)**2)
@memo
def shutter():
    x=np.zeros(int(.12*SR));a=flt(R.normal(size=int(.02*SR)),2500,'high')*np.exp(-tt(.02)*160);x[:len(a)]+=a;x[2600:2600+len(a)]+=a*.8;return x
@memo
def crack():
    x=impact(1.0,60)[:int(1.0*SR)]*.6
    for i in range(18):
        t=tt(.3);c=np.sin(2*np.pi*(1800+R.random()*4200)*t)*np.exp(-t*26)*R.random()*.35;a=int(R.random()**2*.4*SR);x[a:a+len(c)]+=c[:len(x)-a]
    return x
@memo
def flow(d):
    t=tt(d);return flt(R.normal(size=len(t)),[500,3800],'band')*np.clip(np.minimum(t/.3,(d-t)/.3),0,1)*(1+.3*np.sin(2*np.pi*7*t))
@memo
def crowd(d):
    t=tt(d);return flt(R.normal(size=len(t)),[350,2200],'band')*(1+.25*np.sin(2*np.pi*2.7*t))*np.clip(np.minimum(t/.3,(d-t)/.5),0,1)
@memo
def engine(d):
    t=tt(d);return(np.sign(np.sin(2*np.pi*(38+3*np.sin(t*2))*t))*.3+flt(R.normal(size=len(t)),[60,400],'band'))*np.clip(np.minimum(t/.5,(d-t)/1.2),0,1)
sw=1
for s in sh:
    t=s['t'];sw=-sw;tr=s.get('tr');g=.75 if s['d']<50 else 1
    if tr=='whip':add(sfx,whoosh(.36),t-.17,.36*g,sw*.4)
    elif tr=='zoom':add(sfx,whoosh(.5,3200),t-.24,.34*g)
    elif tr=='flash':add(sfx,impact(),t,.36*g,0,.3);add(sfx,shutter(),t-.01,.16)
    if s.get('st')=='stamp':add(sfx,stamp(),t+min(16,s['d']*.3)/30+.17,.6,-.2,.2)
    if s.get('st')=='l3':add(sfx,popp(480),t+.25,.16,-.3)
    if s.get('big'):add(sfx,impact(1.3,46),t+.06,.3,0,.3)
    if (s.get('txt') or '').startswith('«'):add(sfx,popp(430),t+.1,.16,-.3)
    if s['k']!='g':continue
    n=s['name'];at=[t+a/30 for a in s.get('at',[])]
    e=t+s['d']/30
    if n=='Chapter':
        if s['n']!=8:add(sfx,riser(1.2),t-1.2,.17,0,.3)
        add(sfx,impact(2.2,34),t,.42 if s['n']!=8 else .25,0,.5);[add(sfx,ding(76+i*2),t+.07*i,.035,-.6+i*.12,.5) for i in range(s['n'])];add(sfx,ding(91),t+.4,.1,0,.6)
    if n=='Tabloid':[add(sfx,paper(),t+.1+i*.1,.4,-.5+i*.3) for i in range(4)];add(sfx,whoosh(.8,2600),at[0],.45,0,.3)
    if n=='TitleHero':add(sfx,impact(2.4,36),t+.05,.6,0,.5);add(sfx,ding(88),t+.5,.1,0,.7)
    if n=='MapStars':[add(sfx,ding(72+[0,2,4,7,9,12,14,16][i]),t+.33+i*.27,.06,-.6+i*.17,.6) for i in range(8)]
    if n=='Cassette':add(sfx,stamp(),t+.1,.4);add(sfx,flt(R.normal(size=int(2.4*SR)),[2500,7000],'band')*.25,t+.2,.05)
    if n=='Passport':add(sfx,paper(),t+.5,.5);[add(sfx,tick(1500),a+i*.053,.16) for a in at for i in range(7)]
    if n=='Secrets':[add(sfx,popp(360+i*30),t+i*.067,.16,-.6+i*.13) for i in range(10)];[add(sfx,paper(),at[1]+i*.067,.25,-.6+i*.13) for i in range(10)]
    if n=='Lens':add(sfx,whoosh(1.3,2600),at[0],.35,0,.3);add(sfx,ding(84),at[0]+1.2,.1,0,.6)
    if n=='Ten':add(sfx,impact(2.2,34),t+.5,.55,0,.5);[add(sfx,ding(74+i),t+.2+i*.13,.05,-.6+i*.13,.5) for i in range(10)]
    if n=='Curtain':[add(sfx,tick(900),t+i*.467,.5) for i in range(3)];add(sfx,whoosh(.9,1500),at[0]-.1,.4)
    if n=='Birth':[add(sfx,paper(),t+.13+i*.233,.5,.3) for i in range(3)];add(sfx,stamp(),at[1],.4,.3)
    if n=='Library':[add(sfx,stamp(),t+i*.055,.09,-.7+(i%11)*.13) for i in range(22)]
    if n=='Family':[(add(sfx,popp(380+i*80),a,.3,[-.3,.3,-.3][i]),add(sfx,ding(76+i*3),a+.05,.07,0,.5)) for i,a in enumerate(at)]
    if n in('Route','GlobeNY'):add(sfx,popp(500),t+.1,.22,.2);add(sfx,whoosh(1.6,1400),t+.3,.24);add(sfx,ding(81),e-.6,.08,0,.5)
    if n=='World':[add(sfx,whoosh(.7,2000),t+.3+i*(.23 if s['v'] else .5),.14,-.4) for i in range(3+s['v'])]
    if n=='Diploma':add(sfx,paper(),t+.1,.5);[add(sfx,popp(420+i*40),t+.73+i*.3,.2,.3) for i in range(6)];add(sfx,stamp(),at[2]+.37,.8,-.3,.3)
    if n=='Doors':[add(sfx,flt(R.normal(size=int(.9*SR)),[150,700],'band')*np.hanning(int(.9*SR)),a,.3,-.3+i*.6,.3) for i,a in enumerate(at[:2])];add(sfx,ding(84),at[2],.1,0,.6)
    if n=='Scale':[add(sfx,tom(55),t+.4+i*.67,.3,.3,.2) for i in range(6)]
    if n=='School':[add(sfx,stamp(),t+.1+i*.25,.35,-.3+i*.6) for i in(0,1)];[add(sfx,tick(1300),a-.2+i*.067,.12,-.3) for a in at[1:] for i in range(6)]
    if n=='Composer':[add(sfx,piano([72,75,74,77,79,75,80,77,82,79][i]),t+.47+i*.3,.16,-.7+i*.14,.6) for i in range(10)];[add(sfx,popp(300),at[3]-.2+i*.4,.4,.5) for i in(0,1)]
    if n=='Album':[add(sfx,tick(1000+i*12),t+.35+i*.05,.1,-.4) for i in range(40)];add(sfx,whoosh(.6,2600),at[1]-.2,.3,.3);add(sfx,impact(1.4,44),at[1]+.3,.35)
    if n=='Waves':add(sfx,impact(1.8,38),t+.1,.5,0,.5);add(sfx,stamp(),t+.95,.7,.3,.2)
    if n=='Tear':add(sfx,flt(R.normal(size=int(.7*SR)),[900,6500],'band')*np.hanning(int(.7*SR))*(1+.8*np.sign(np.sin(2*np.pi*34*tt(.7)))),at[1]-.8,.5,0,.2);add(sfx,impact(2.2,30),at[1]-.5,.45,0,.5)
    if n=='Contract':add(sfx,paper(),t+.1,.5);add(sfx,flt(R.normal(size=int(1.6*SR)),[2500,6500],'band')*np.abs(np.sin(2*np.pi*3.2*tt(1.6))),at[2]-2.8,.1,.2)
    if n=='NameMorph':add(sfx,riser(.6),t,.2);add(sfx,impact(2.4,36),t+.6,.6,0,.5);[add(sfx,ding(79+[0,3,7,12][i]),t+1.1+i*.08,.08,0,.7) for i in range(4)]
    if n=='Ticket':add(sfx,stamp(),t+.35,.7);add(sfx,paper(),at[1]+.1,.6,.4)
    if n=='Trophies':[(add(sfx,impact(1.2,50),a,.3,-.3+i*.6),add(sfx,ding(81+i*3),a+.1,.11,-.3+i*.6,.6)) for i,a in enumerate([t+.15,at[1]])];add(sfx,flt(R.normal(size=int(1.6*SR)),[900,5000],'band')*np.repeat(R.random(160),480)[:int(1.6*SR)]*np.hanning(int(1.6*SR)),at[2]-.1,.14,0,.4)
    if n=='Clapper':add(sfx,stamp(),t+.47,1,0,.3);add(sfx,flt(R.normal(size=int(.04*SR)),1800,'high')*np.exp(-tt(.04)*90),t+.49,.5)
    if n=='Twins':add(sfx,whoosh(.5,2600),t,.3);add(sfx,ding(84),at[1],.14,.4,.6)
    if n=='FilmRail':[add(sfx,tick(700),t+i*.1,.1,-.5+(i%10)*.1) for i in range(int(s['d']/3))]
    if n=='Chart8':[add(sfx,tick(700+i*40),t+.3+i*.055,.12) for i in range(30)];add(sfx,impact(1.8,38),at[1],.6,0,.4);add(sfx,ding(84),at[1]+.05,.14,0,.6)
    if n=='Versus':add(sfx,impact(1.6,44),t+.4,.5,0,.3)
    if n=='Medal':add(sfx,ding(86),t+.3,.16,.3,.7);add(sfx,ding(93),t+.45,.08,.3,.7);add(sfx,whoosh(.6,1800),t,.25)
    if n=='Husband':add(sfx,paper(),t+.1,.4,-.3)
    if n=='Sons':add(sfx,flow(s['d']/30),t,.06);[add(sfx,ding(76+i*3),a,.07,-.3+i*.6,.6) for i,a in enumerate(at[1:])]
    if n=='StopDate':[add(sfx,tick(1100),t+i*.5,.35,.3,.4) for i in range(int((at[2]-t)/.5)+1)];add(sfx,impact(2.6,28),at[2],.55,0,.7)
    if n=='LightsOut':[add(sfx,tom(46),t+.27+i*.3,.26,-.6+i*.2,.5) for i in range(7)]
    if n=='Memorial':add(sfx,ding(67),t+.4,.13,0,.9)
    if n=='Rain':add(sfx,flt(R.normal(size=int(s['d']/30*SR)),[1200,7000],'band')*np.clip(np.minimum(tt(s['d']/30)/.5,(s['d']/30-tt(s['d']/30))/.6),0,1)[:int(s['d']/30*SR)],t,.07)
    if n=='Ice':add(sfx,crack(),at[1]-.1,.6,0,.3)
    if n=='Friends':add(sfx,whoosh(.5,2600),t,.3,-.4);add(sfx,whoosh(.5,2600),at[1]-.2,.3,.4);[add(sfx,ding(76+i*4),at[2]+i*.07,.09,0,.6) for i in range(3)]
    if n=='Trust':[add(sfx,tick(700+i*35),at[0]-.8+i*.1,.12) for i in range(36)];add(sfx,ding(88),at[2]+.3,.12,0,.6)
    if n=='Vinyl':add(sfx,stamp(),t+.1,.4,-.4)
    if n=='Player':[add(sfx,popp(450+i*70),a-.1,.3,.3) for i,a in enumerate(at)]
    if n=='Remix':q=tt(.5);[add(sfx,flt(R.normal(size=len(q)),[600,4500],'band')*np.abs(np.sin(2*np.pi*(3+i*2)*q))*np.hanning(len(q)),t+.3+i*.9,.35,-.4+i*.4) for i in range(3)];add(sfx,impact(1.4,46),at[1],.4)
    if n=='Climb':add(sfx,riser(2),t+.2,.12);add(sfx,ding(86),at[1],.12,0,.6)
    if n=='Recap':[(add(sfx,shutter(),t+.27+i*.233,.35,-.5+i*.25)) for i in range(5)]
    if n=='Question':[add(sfx,tick(900),t+i*.2,.16,np.sin(i)) for i in range(int((at[1]-t)/.2))];add(sfx,ding(84),at[1],.14,0,.6)
    if n=='Vote':[add(sfx,popp(400+i*90),a,.35,-.3+i*.6) for i,a in enumerate([t+.15,at[1]-.2])]
    if n=='Comment':[add(sfx,tick(1200+R.random()*300),t+.47+i*.08,.16,-.3) for i in range(22)];add(sfx,popp(600),t+2.35,.3)
    if n=='NextStar':[add(sfx,tom(50),t+i*.6,.16) for i in range(int(s['d']/18))]
    if n=='Cta':add(sfx,popp(500),at[1]-.4,.3);add(sfx,tick(1500),at[1]+.4,.5);[add(sfx,ding(91),at[1]+.45+i*.16,.13,.1,.5) for i in(0,1)];add(sfx,popp(420),at[2],.4,-.4)
add(sfx,impact(2.4,36),0,.7,0,.4)
ir=R.normal(size=(int(2.4*SR),2))*np.exp(-tt(2.4)*2.6)[:,None];ir=np.stack([flt(ir[:,i],[220,4800],'band')for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(rev[:,i],ir[:,i])[:N]for i in(0,1)],1).astype(F32);del rev
# ---- ovoz: yengil tozalash (tembr va davomiylik o'zgarmaydi)
VF='afftdn=nr=5:nf=-56,highpass=f=70,equalizer=f=240:t=q:w=1:g=-1,equalizer=f=3200:t=q:w=1:g=1.3,deesser=i=0.22,acompressor=threshold=-20dB:ratio=2.2:attack=10:release=140:makeup=2dB'
rd=lambda af:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1]]+(['-af',af] if af else [])+['-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,F32).astype(float)
raw=rd('');v=rd(VF);k=48000*60  # filtr kechikishini o'lchab, qoplash
a=raw[k:k+2**18];b=v[k:k+2**18];cc=np.fft.irfft(np.fft.rfft(b,2**19)*np.conj(np.fft.rfft(a,2**19)));lag=int(np.argmax(cc));lag=lag-2**19 if lag>2**18 else lag
v=np.roll(v,-lag) if lag else v;print('ovoz uzunligi',len(raw)/SR,'filtr kechikishi',lag,'namuna (qoplandi)')
v=np.pad(v,(0,max(0,N-len(v))))[:N];v*=.105/np.sqrt((v[np.abs(v)>.01]**2).mean())
v=np.where(np.abs(v)>.6,np.sign(v)*(.6+.3*np.tanh((np.abs(v)-.6)/.3)),v)
env=np.sqrt(np.maximum(1e-9,sosfilt(butter(1,5/(SR/2),output='sos'),v**2)));duck=1-.55*np.clip(env/.05,0,1);duck=np.clip(sosfilt(butter(1,3/(SR/2),output='sos'),duck-1)+1,0,1)
mus*=.45/np.abs(mus).max();bed=mus+wet*.22;T=np.arange(N)/SR
bed-=.4*np.stack([flt(bed[:,i],[1400,4200],'band')for i in(0,1)],1).astype(F32)
fade=np.clip((D-T)/2,0,1);sfd=1-.4*np.clip(env/.05,0,1)
def save(p,x):wavfile.write(p,SR,(np.clip(x,-1,1)*32767).astype(np.int16))
B1=(bed*duck[:,None]*.62+sfx*.30*sfd[:,None])*fade[:,None];V=np.stack([v,v],1)
sp=env>.03;rms=lambda x:20*np.log10(np.sqrt((x**2).mean()))
print('gap paytida: ovoz %.1f dB, fon (musiqa+SFX) %.1f dB, farq %.1f dB'%(rms(V[sp]),rms(B1[sp]),rms(V[sp])-rms(B1[sp])))
m=B1+V;print('miks cho‘qqisi',np.abs(m).max());save(sys.argv[2]+'.raw.wav',m/max(1,np.abs(m).max()/.98))
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[2]+'.raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:linear=false','-ar',str(SR),sys.argv[2]],check=True);os.remove(sys.argv[2]+'.raw.wav')
