import json, sys
sys.path.insert(0,'../tools')
import sfx
sb=json.load(open('storyboard.json'))
ev=[(0.0,'boom',0.7)]
for s in sb['shots']:
    if s['kind']=='graphic' and s['src']=='FactCard':
        ev += [(s['t0'],'whoosh',0.9),(s['t0']+0.25,'boom',0.6)]
    elif s['kind']=='graphic' and s['src'] in ('TenFacts','OffAir','Question','Memorial'):
        ev += [(s['t0'],'whoosh',0.7)]
    elif s['t0']<15.5 and s['t0']>0:
        ev += [(s['t0'],'whoosh_short',0.35)]
    elif s['kind']=='graphic' and s['src'] in ('Counter','DateCard','NameCard','Timeline','Deputy','EventCard','Album','Book','SongTitle'):
        ev += [(s['t0'],'whoosh_short',0.3)]
sfx.build_track(sorted(ev), 547, 'sfx.wav')
print(len(ev),'sfx events')
