import json,sfx,subprocess
S=json.load(open('storyboard.json'))['shots'];ev=[(0.0,'boom',.7)]
BIG={'YearCard','Rip','Title','Pact','Medals','Ask','Money'}
for s in S:
    t=s['t0']
    if s.get('tr')=='whip': ev.append((t,'whoosh',.8))
    elif s['kind']=='graphic': ev.append((t,'whoosh_short',.35))
    elif 0<t<30: ev.append((t,'whoosh_short',.3))
    if s['src'] in('YearCard','Title'): ev.append((t+.12,'boom',.55))
at=lambda src,k=0:[s for s in S if s['src']==src][k]['t0']
ev+=[(at('Rip')+.4,'boom',.6),(at('Crack')+.6,'boom',.5),(at('Arrest')+.45,'boom',.6),(at('Arrest')+3.1,'boom',.6),(at('NoProof')+.3,'boom',.5),(at('NoProof')+1.65,'boom',.4),(at('Pact',1)+.75,'boom',.7),
 (at('Spark')+2.75,'boom',.45),(at('WordPuma')+4.7,'boom',.55),(at('WordAdidas')+2.1,'boom',.55),(at('Money')+3.1,'boom',.4),(at('Shelter')+.3,'boom',.35),(at('Shelter')+3.2,'boom',.3),(at('Ranking')+3.1,'pop',.6)]
ev+=[(at('Medals')+.2+i*.27,'pop',.6) for i in range(4)]+[(at('House')+3.1+i*.3,'pop',.4) for i in range(9)]+[(at('Stopwatch')+1+i*.5,'pop',.25) for i in range(6)]+[(at('Trunk')+.9+i*.23,'pop',.4) for i in range(6)]
sfx.build_track(sorted(ev),450,'sfx.wav')
V="highpass=f=75,afftdn=nr=10:nf=-45,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,deesser=i=0.35,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=2"
subprocess.run(["ffmpeg","-v","error","-y","-i","../../voice.mp3","-i","music.wav","-i","sfx.wav","-filter_complex",
f"[0]{V},aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=450,loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,asplit[v][k];[1]volume=-9dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[md];[2]volume=-12dB[s];[v][md][s]amix=inputs=3:normalize=0,alimiter=limit=0.84:level=0,atrim=0:450","-ar","48000","mix.wav"],check=True)
print(len(ev))
