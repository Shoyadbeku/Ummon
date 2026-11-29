#!/usr/bin/env python3
"""Ovoz + musiqa (ducking bilan) + SFX -> public/audio/final_mix.wav (-14 LUFS atrofida)"""
import json, os, subprocess, numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR=48000; DUR=629.52; N=int(DUR*SR)+SR
def load(path, stereo=True):
    cmd=['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2' if stereo else '1','-ar',str(SR),'-']
    a=np.frombuffer(subprocess.check_output(cmd),dtype=np.float32)
    return a.reshape(-1,2) if stereo else a
def db(x): return 10**(x/20)
voice=load(f"{ROOT}/source/voice_clean.wav",False)
voice=voice/np.max(np.abs(voice))*0.85
V=np.zeros(N,np.float32); V[:len(voice)]=voice[:N]
# ovoz faolligi (ducking) — 60 ms RMS, silliqlangan
win=int(SR*0.06); e=np.sqrt(np.convolve(V**2,np.ones(win)/win,mode='same'))
e=np.convolve(e,np.ones(int(SR*0.25))/int(SR*0.25),mode='same')
act=np.clip((e-0.01)/0.06,0,1)
act=np.maximum.accumulate(act[::-1])[::-1]*0+act  # (o'zgartirilmaydi)
# --- musiqa: bo'limlar bo'yicha trek + crossfade
MUS=[("m871",0,75,1.0),("m605",65,360,1.0),("m565",350,565,1.0),("m614",555,DUR,1.0)]
bed=np.zeros((N,2),np.float32)
def fade(n,i,o):
    g=np.ones(n,np.float32); a=int(i*SR); b=int(o*SR)
    if a>0: g[:a]=np.linspace(0,1,a)
    if b>0: g[-b:]=np.linspace(1,0,b)
    return g
for name,s,e_,_ in MUS:
    m=load(f"{ROOT}/public/audio/{name}.mp3")
    n=int((e_-s)*SR)
    if len(m)<n: m=np.tile(m,(int(np.ceil(n/len(m))),1))   # qisqa bo'lsa takrorlanadi
    m=m[:n]*fade(n,4.0,5.0)[:,None]
    i=int(s*SR); bed[i:i+n]+=m[:max(0,min(n,N-i))]
bed/=max(1e-6,np.percentile(np.abs(bed),99.5))
# umumiy ovozdan 20 dB past; pauzalarda +5 dB gacha ko'tariladi, hook'da biroz baland
t=np.arange(N)/SR
base=db(-21)*(1+0.0*t)
hook=1+0.7*np.clip(1-t/9.0,0,1)       # 0-9 s da musiqa kuchliroq
gain=base*hook*(0.50+0.50*(1-act))     # nutq paytida ~-6 dB, pauzada to'liq
bed*=gain[:,None].astype(np.float32)
# --- SFX
ev=json.load(open(f"{ROOT}/data/sfx_events.json"))
shots=json.load(open(f"{ROOT}/src/generated/shots.json"))
TRSFX={"whip":("s1492",-21),"zoom":("s1486",-23),"glitch":("s1093",-22),"flash":("s772",-22),"dip":("s2623",-26)}
auto=[]; last=-9
for s in shots:
    if s["i"]==0: continue
    if s["s"]-last<4.5 or s["tr"]=="dip": continue
    f,g=TRSFX[s["tr"]]
    auto.append({"t":s["s"]-0.10,"f":f,"g":g}); last=s["s"]
fx=np.zeros((N,2),np.float32)
cache={}
def sfx(f):
    if f not in cache: cache[f]=load(f"{ROOT}/public/audio/sfx/{f}.mp3")
    return cache[f]
for e_ in ev+auto:
    a=sfx(e_["f"]); 
    if "len" in e_: a=a[:int(e_["len"]*SR)]*fade(min(len(a),int(e_["len"]*SR)),0.8,1.5)[:,None]
    a=a*db(e_["g"])
    start=int(e_["t"]*SR)
    if e_.get("end"): start-=len(a)
    start=max(0,start); end=min(N,start+len(a))
    if end>start: fx[start:end]+=a[:end-start]
mix=np.zeros((N,2),np.float32)
mix[:,0]=V*0.95; mix[:,1]=V*0.95
mix+=bed+fx
mix=np.tanh(mix*0.9)/np.tanh(0.9)   # yumshoq limitlash
mix=mix[:int((DUR+0.05)*SR)]
raw=f"{ROOT}/source/mix_raw.wav"
import wave
with wave.open(raw,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())
out=f"{ROOT}/public/audio/final_mix.wav"
subprocess.check_call(['ffmpeg','-y','-v','error','-i',raw,'-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000',out])
print('mix ok',len(auto),'avtomatik SFX +',len(ev),'qo\'lda')
