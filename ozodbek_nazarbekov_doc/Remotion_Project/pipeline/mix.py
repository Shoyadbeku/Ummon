import json,sfx,subprocess,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D=json.load(open('../src/storyboard.json'));S=D['shots'];ev=[(0.0,'boom',.8)]
for s in S:
    t=s['t0']
    if s.get('tr')=='whip': ev.append((t,'whoosh',.8))
    elif s.get('tr')=='flash': ev+=[(t,'whoosh_short',.35),(t,'boom',.3)]
    elif s['kind']=='graphic': ev.append((t,'whoosh_short',.35))
    elif 0<t<31: ev.append((t,'whoosh_short',.3))
    if s['src'] in('Chapter','Title','Year'): ev.append((t+.12,'boom',.55))
    p=s.get('props') or {}
    if s['src']=='Calendar': ev+=[(t+p['a']+(p['b']-p['a'])*i/p['n'],'pop',.22) for i in range(p['n'])]
    if s['src']=='Ten': ev+=[(t+.15+i*.12,'pop',.4) for i in range(10)]
    if s['src']=='Five': ev+=[(t+.15+i*.14,'pop',.5) for i in range(5)]
    if s['src']=='Albums': ev+=[(t+i['t'],'whoosh_short',.35) for i in p['items'][1:]]
    if s['src']=='Age': ev+=[(t+.75+.6,'whoosh_short',.4),(t+p['a33'],'boom',.6)]
    if s['src']=='MapUz' and not p.get('all'): ev.append((t+1.95,'pop',.8))
    if s['src']=='MapUz' and p.get('all'): ev+=[(t+.4+i*.2,'pop',.25) for i in range(13)]
    if s['src']=='Bars': ev+=[(t+.25+i*.35,'whoosh_short',.3) for i in range(3)]+[(t+1.3,'boom',.5)]
    if s['src']=='Recap' and not p.get('ask'): ev+=[(t+.1+i*.16,'pop',.3) for i in range(10)]
    if s['src']=='Subscribe': ev+=[(t+1.1,'pop',.9),(t+p['like'],'pop',.9)]
for o in D['overlays']:
    if o['comp'] in('Tag','Badge','Step'): ev.append((o['t0'],'whoosh_short',.25))
    if o['comp']=='Awards': ev+=[(o['t0']+i['t'],'pop',.7) for i in o['props']['items']]
sfx.build_track(sorted(ev),490,'sfx.wav')
V="highpass=f=75,afftdn=nr=10:nf=-45,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,deesser=i=0.35,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=2"
subprocess.run(["ffmpeg","-v","error","-y","-i","../../a.mp3","-i","music.wav","-i","sfx.wav","-filter_complex",
f"[0]{V},atrim=start=0.03,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=490,loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,asplit[v][k];[1]volume=-9dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[md];[2]volume=-12dB[s];[v][md][s]amix=inputs=3:normalize=0,alimiter=limit=0.70:level=0,atrim=0:490,afade=t=out:st=487:d=3","-ar","48000","mix.wav"],check=True)
print(len(ev))
