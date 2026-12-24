"""Ovoz + ducking qilingan CC BY musiqa + sintez SFX -> public/mix.m4a. python3 edit/mix.py voice.wav MUSIC_DIR"""
import json,os,subprocess,sys,numpy as np
SR=48000; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V,M=sys.argv[1:3]
sc=json.load(open(R+'/src/scenes.json')); END=sc[-1]['e']; N=int(END*SR)
def load(p,ch,ss=0,t=None):
    a=['ffmpeg','-v','error','-ss',str(ss),'-i',p]+(['-t',str(t)] if t else [])+['-ar',str(SR),'-ac',str(ch),'-f','f32le','-']
    return np.frombuffer(subprocess.run(a,capture_output=True).stdout,np.float32).reshape(-1,ch)
v=np.zeros(N,np.float32); x=load(V,1)[:,0]; v[:min(N,len(x))]=x[:N]
SEC=[(0,53.2,'Impending Boom',0),(55.2,111,'Deep Haze',0),(110.4,139,'Interloper',0),(138.4,341,'Long Note Two',0),(339.9,490,'The Complex',0),(489.7,669,'Crypto',0),(668.4,800,'Dark Times',0),(799.6,1001.5,'Lightless Dawn',0),(1001.3,1164,'Echoes of Time v2',0),(1163.8,1256,'Interloper',30),(1255.7,1320,'Impending Boom',0),(1319.1,1407,'Deep Haze',20),(1406.9,END,'Ossuary 5 - Rest',0)]
mus=np.zeros((N,2),np.float32)
for a,b,n,o in SEC:
    L=b-a+1.5; m=load(f'{M}/{n}.mp3',2,o).copy(); need=int(L*SR)
    while len(m)<need:                       # uzluksiz takror, 3 s ulash
        k=3*SR; w=np.linspace(0,1,k)[:,None]; t=m.copy(); m=np.vstack([m[:-k],m[-k:]*(1-w)+t[:k]*w,t[k:]])
    m=m[:need].astype(np.float32); m/=np.sqrt((m**2).mean())+1e-9; m*=10**(-19.5/20)
    fi,fo=int(.8*SR),int(1.8*SR); m[:fi]*=np.linspace(0,1,fi)[:,None]; m[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5
    i=int(a*SR); q=min(N-i,len(m)); mus[i:i+q]+=m[:q]
# ducking: ovoz bor joyda -11 dB, pauzada 0 dB
h=SR//100; e=np.array([np.sqrt((v[i*h:(i+1)*h]**2).mean()) for i in range(N//h)]); on=(e>.012).astype(float); g=np.zeros_like(on); s=0.
for i,o in enumerate(on): s+=(o-s)*(.18 if o>s else .018); g[i]=s
gain=10**(-(11*g)/20); mus*=np.interp(np.arange(N),np.arange(len(gain))*h,gain).astype(np.float32)[:,None]
rng=np.random.default_rng(4); fx=np.zeros((N,2),np.float32)
def band(L,f0,f1):                            # siljiydigan filtrli shovqin
    n=int(L*SR); z=rng.standard_normal(n); y=np.zeros(n); f=np.linspace(0,1,n); a=1-np.exp(-2*np.pi*(f0+(f1-f0)*f)/SR); p=0;q=0
    for i in range(n): p+=a[i]*(z[i]-p); q+=a[i]*.35*(p-q); y[i]=p-q
    return y/np.abs(y).max()
W=[band(.55,300,5200)*np.sin(np.linspace(0,np.pi,int(.55*SR)))**2 for _ in range(3)]
def imp():
    t=np.arange(int(1.7*SR))/SR; return np.sin(2*np.pi*(46*t+22*(1-np.exp(-t*9))/9*4))*np.exp(-t*3.2)+.25*band(1.7,1800,200)*np.exp(-t*14)
I=imp(); rs=band(1.6,200,6500)*np.linspace(0,1,int(1.6*SR))**2.6
tk=np.sin(2*np.pi*1500*np.arange(int(.05*SR))/SR)*np.exp(-np.arange(int(.05*SR))/SR*90)
def put(s,t,a,pan=0):
    i=int(t*SR)
    if i<0: s=s[-i:];i=0
    q=min(len(s),N-i)
    if q>0: fx[i:i+q,0]+=s[:q]*a*(1-pan); fx[i:i+q,1]+=s[:q]*a*(1+pan)
lw=-9;cnt=[0,0,0]
for i,s in enumerate(sc[:-1]):
    t=s['t']; pr=sc[i-1]['k'] if i else ''
    if s['k']=='title': put(rs,t-1.6,.10); put(I,t,.30); cnt[0]+=1; lw=t
    elif (s['k']=='big') or s.get('big') and t-lw>6: put(I,t,.15); cnt[1]+=1; lw=t
    elif (s['k']=='clip')!=(pr=='clip') and t-lw>4: put(W[i%3],t-.27,.075,.35*(-1)**i); cnt[2]+=1; lw=t
    for n in s.get('nodes',[]): put(tk,t+n['at'],.05)
    if s['k']=='bars':
        for n in s['items']: put(tk,t+n.get('at',0),.05)
put(I,1.2,.28)
mx=v[:,None]*1.0+mus+fx; mx.astype(np.float32).tofile('/tmp/mix.f32')
f='alimiter=limit=0.8:attack=4:release=80:level=false'
base=['ffmpeg','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/tmp/mix.f32']
r=subprocess.run(base+['-af','loudnorm=I=-14.5:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j=json.loads(r[r.rindex('{'):r.rindex('}')+1]); G=-14.5-float(j['input_i'])
subprocess.run(base+['-v','error','-af',f'volume={G}dB,alimiter=limit=0.80:attack=3:release=60:level=false','-c:a','aac','-b:a','192k',R+'/public/mix.m4a'],check=True); os.remove('/tmp/mix.f32')
print('SFX',cnt,'kirish',j['input_i'],'gain',round(G,1)); db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9)
vo=np.repeat(on,h)>0; print('nutq paytida: ovoz',round(db(v[:len(vo)][vo]),1),'musiqa',round(db(mus[:len(vo)][vo]),1))
