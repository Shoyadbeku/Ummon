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
    if s['src']=='Ten': ev+=[(t+.15+i*.12,'pop',.4) for i in range(10)]
    if s['src']=='NameCard': ev+=[(t+p['at']-.35,'whoosh_short',.5),(t+p['at']+.1,'boom',.5)]
    if s['src']=='Birth': ev+=[(t+p['md'],'pop',.6),(t+p['city'],'pop',.5)]
    if s['src']=='Family': ev+=[(t+x,'pop',.5) for x in p['t']]
    if s['src']=='Choice': ev+=[(t+p['no'],'pop',.6),(t+p['yes'],'boom',.5),(t+p['yes'],'pop',.8)]
    if s['src']=='Span': ev+=[(t+p['a'],'pop',.5),(t+p['b'],'boom',.5)]
    if s['src']=='Big': ev+=[(t+p['at']+p['dur']*i/12,'pop',.16) for i in range(12)]+[(t+p['at']+p['dur'],'boom',.7)]
    if s['src']=='Doc' and p.get('hi'): ev.append((t+p.get('at',.7),'whoosh_short',.35))
    if s['src']=='Tour': ev+=[(t+max(0,x['t']),'pop',.6) for x in p.get('stops',[])]+[(t+x,'whoosh_short',.4) for x in p.get('region',[])]
    if s['src']=='Top10': ev+=[(t+.25,'boom',.8),(t+p['y1'],'pop',.6),(t+p['y2'],'pop',.6)]
    if s['src']=='Medal': ev+=[(t+.1,'boom',.9),(t+p['y35']+.8,'boom',.6)]
    if s['src']=='Sons': ev+=[(t+x,'pop',.5) for x in(p['a'],p['a2'],p.get('b',-1),p.get('b2',-1)) if x>0]
    if s['src']=='Recap' and not p.get('ask'): ev+=[(t+.1+i*.16,'pop',.3) for i in range(10)]
    if s['src']=='Subscribe': ev+=[(t+1.1,'pop',.9),(t+p['like'],'pop',.9)]
for o in D['overlays']:
    if o['comp'] in('Tag','Badge'): ev.append((o['t0'],'whoosh_short',.25))
    if o['comp']=='Awards': ev+=[(o['t0']+i['t'],'pop',.7) for i in o['props']['items']]
sfx.build_track(sorted(ev),490,'sfx.wav')
V="highpass=f=75,afftdn=nr=10:nf=-45,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,deesser=i=0.35,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=2"
subprocess.run(["ffmpeg","-v","error","-y","-i","../../a.mp3","-i","music.wav","-i","sfx.wav","-filter_complex",
f"[0]{V},atrim=start=0.03,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=490,loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,asplit[v][k];[1]volume=-9dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[md];[2]volume=-12dB[s];[v][md][s]amix=inputs=3:normalize=0,alimiter=limit=0.70:level=0,atrim=0:490,afade=t=out:st=487:d=3","-ar","48000","mix.wav"],check=True)
print(len(ev))
