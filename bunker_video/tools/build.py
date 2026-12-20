"""Builds the Remotion data + pre-cut clips + delivery reports from tools/storyboard.py.
Usage: python3 tools/build.py <downloads_dir> [--no-cut]"""
import json, os, sys, subprocess, csv, re
sys.path.insert(0, os.path.dirname(__file__))
from storyboard import SHOTS, END
from sources_meta import SOURCES
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = sys.argv[1]; CUT = '--no-cut' not in sys.argv
CLIPS = os.path.join(ROOT, 'public', 'clips'); os.makedirs(CLIPS, exist_ok=True)
DEL = os.path.join(ROOT, 'deliverables'); os.makedirs(DEL, exist_ok=True)

def fix(o):
    if isinstance(o, dict): return {('from' if k == 'from_' else k): fix(v) for k, v in o.items()}
    if isinstance(o, list): return [fix(x) for x in o]
    return o

def dur_of(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())

def cut(src, t_in, d, out, w=1920):
    if os.path.exists(out) and os.path.getsize(out) > 1000: return
    vf = f'scale={w}:1080:force_original_aspect_ratio=increase,crop={w}:1080,eq=contrast=1.06:saturation=0.93,fps=30,format=yuv420p'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t_in:.3f}', '-i', src, '-t', f'{d:.3f}', '-vf', vf, '-an',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-g', '15', out], check=True)

# contact sheets used to pick in-points sample at fps=1/iv, which shows the frame iv/2 later than its label
SHEET_OFFSET = {'FAlER88vKcY': 1.5, 'po2F5tWIaOY': 2, 'vOQuwOwuJwQ': 2, 'EL9YHcPF6O4': 2, 'LYNb6FMsFnc': 4, '-Zp059cOMuk': 1.5,
                'hG1GEGi1e9U': 5, 'MMZ2oTl3JKc': 5, 'xBUe86JeRFQ': 5, 'Dh1JZVjKUAo': 15, '21owHjmGEnk': 2.5, 'Atf_Af1q_5w': 1.5}
scenes, durs = [], {}
for i, sh in enumerate(SHOTS):
    t = sh[0]; e = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END
    assert e > t, (i, t, e)
    if sh[1] == 'c':
        _, _, src, tin, opt = sh
        sc = dict(i=i, s=t, e=e, k='clip', src=src, **{'in': round(tin + SHEET_OFFSET.get(src, 0), 2)}, file='')
        for k in ('z', 'tag', 'sub', 'fx', 'sfx', 'grade'):
            if k in opt: sc[k] = opt[k]
        sc['why'] = opt.get('why', '')
    else:
        _, _, g, p = sh
        p = fix(dict(p)); sc = dict(i=i, s=t, e=e, k='g', g=g, p=p)
        if 'fx' in p: sc['fx'] = p['fx']
        if g == 'split':
            for side, tin in (('left', 316), ('right', 103.5)):
                srcid = p[side]['src']; p[side]['file'] = f'{i:03d}_{side}.mp4'; p[side]['in'] = tin
    scenes.append(sc)

# credits list (sources actually used)
used = []
for sc in scenes:
    ids = [sc['src']] if sc['k'] == 'clip' else ([sc['p']['left']['src'], sc['p']['right']['src']] if sc.get('g') == 'split' else [])
    for x in ids:
        if x not in used: used.append(x)
for sc in scenes:
    if sc.get('g') == 'credits':
        sc['p']['list'] = [f"{SOURCES[x]['channel']} — {SOURCES[x]['title'][:58]}" for x in used] + ['Xaritalar: Natural Earth (jamoat mulki)', 'Musiqa va effektlar: original sintez', 'Ovoz: original muallif ovozi']

for sc in scenes:
    if sc['k'] == 'clip':
        sc['file'] = f"{sc['src']}_{sc['in']:.2f}_{sc['e'] - sc['s'] + 0.6:.2f}.mp4"
    elif sc.get('g') == 'split':
        for side in ('left', 'right'):
            q = sc['p'][side]; q['file'] = f"{q['src']}_{q['in']:.2f}_{sc['e'] - sc['s'] + 0.6:.2f}_{side}.mp4"
if CUT:
    for sc in scenes:
        if sc['k'] == 'clip':
            src = os.path.join(DL, sc['src'] + '.mp4'); D = durs.setdefault(sc['src'], dur_of(src))
            d = sc['e'] - sc['s'] + 0.6
            assert sc['in'] + d <= D + 0.5, ('clip beyond source end', sc['i'], sc['src'], sc['in'], d, D)
            cut(src, sc['in'], d, os.path.join(CLIPS, sc['file']))
        elif sc.get('g') == 'split':
            for side in ('left', 'right'):
                s = sc['p'][side]; cut(os.path.join(DL, s['src'] + '.mp4'), s['in'], sc['e'] - sc['s'] + 0.6, os.path.join(CLIPS, s['file']), w=930)

json.dump([{k: v for k, v in s.items() if k != 'why'} for s in scenes], open(os.path.join(ROOT, 'src/data/storyboard.json'), 'w'), ensure_ascii=False, indent=1)
json.dump({k: dict(channel=v['channel'], title=v['title'], url=v['url'], label=v['label'], kind=v['kind']) for k, v in SOURCES.items()},
          open(os.path.join(ROOT, 'src/data/sources.json'), 'w'), ensure_ascii=False, indent=1)

# ---- transcript cues for SRT + storyboard text
cues = []
for line in open(os.path.join(ROOT, 'tools', 'transcript_uz.txt'), encoding='utf-8'):
    a, b, txt = line.rstrip('\n').split('|', 2); cues.append((float(a), float(b), txt))
def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}'
with open(os.path.join(DEL, 'Subtitles.srt'), 'w', encoding='utf-8') as f:
    for n, (a, b, t) in enumerate(cues, 1):
        words = t.split(); lines = [t]
        if len(t) > 42:
            half = len(t) / 2; acc = 0
            for k, w in enumerate(words):
                acc += len(w) + 1
                if acc >= half: lines = [' '.join(words[:k + 1]), ' '.join(words[k + 1:])]; break
        f.write(f'{n}\n{ts(a)} --> {ts(b)}\n' + '\n'.join(l for l in lines if l) + '\n\n')
def text_at(a, b):
    return ' '.join(t for (x, y, t) in cues if y > a + 0.05 and x < b - 0.05)

def hms(x): return f'{int(x // 60):02d}:{x % 60:05.2f}'
with open(os.path.join(DEL, 'Storyboard.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['#', 'start', 'end', 'narration (original audio)', 'visual type', 'source / graphic', 'source timestamp', 'on-screen tag', 'camera move', 'transition', 'sfx', 'why this visual'])
    for sc in scenes:
        if sc['k'] == 'clip':
            w.writerow([sc['i'], hms(sc['s']), hms(sc['e']), text_at(sc['s'], sc['e']), 'authentic footage', f"{SOURCES[sc['src']]['channel']} — {SOURCES[sc['src']]['title']}", hms(sc['in']), (sc.get('tag', '') + (' / ' + sc['sub'] if sc.get('sub') else '')), sc.get('z', 'auto'), sc.get('fx', 'cut'), sc.get('sfx', ''), sc['why']])
        else:
            w.writerow([sc['i'], hms(sc['s']), hms(sc['e']), text_at(sc['s'], sc['e']), 'original motion graphic', sc['g'], '', '', '', sc.get('fx', 'cut'), '', 'no authentic footage exists for this hypothetical / numeric point'])
with open(os.path.join(DEL, 'YouTube_Footage_Sources.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['original YouTube URL', 'channel', 'video title', 'original timestamp', 'final video timestamp', 'segment duration (s)', 'authenticity', 'license / fair use', 'download method', 'on-screen source label'])
    for sc in scenes:
        items = []
        if sc['k'] == 'clip': items = [(sc['src'], sc['in'])]
        elif sc.get('g') == 'split': items = [(sc['p']['left']['src'], 297), (sc['p']['right']['src'], 101)]
        for srcid, tin in items:
            m = SOURCES[srcid]
            w.writerow([m['url'], m['channel'], m['title'], hms(tin), hms(sc['s']), round(sc['e'] - sc['s'], 2), 'verified: ' + m['what'],
                        'Standard YouTube License; short transformative excerpt — fair use claimed (see Fair_Use_Assessment.md)', 'snapyt.app (browser automation, video-only stream)', m['label']])
with open(os.path.join(DEL, 'Authentic_Media_Sources.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['person / place / event', 'original source URL', 'media type', 'authenticity evidence', 'license / usage right', 'timestamps used in final video'])
    for srcid in used:
        m = SOURCES[srcid]
        times = ', '.join(hms(sc['s']) for sc in scenes if sc.get('src') == srcid or (sc.get('g') == 'split' and srcid in (sc['p']['left']['src'], sc['p']['right']['src'])))
        w.writerow([m['what'], m['url'], 'video (' + m['kind'] + ')', f"Published by {m['channel']}; content checked frame-by-frame against the narration", 'Standard YouTube License (copyrighted) — fair use claimed', times])
    w.writerow(['World maps (Germany, New Zealand, Svalbard)', 'https://github.com/topojson/world-atlas (Natural Earth)', 'vector map data', 'Natural Earth dataset', 'Public domain', '02:52, 03:33, 03:49, 04:16, 05:56'])
with open(os.path.join(DEL, 'YouTube_Description_Sources.txt'), 'w', encoding='utf-8') as f:
    f.write('VIDEO MANBALARI / FOOTAGE SOURCES\n\n')
    for srcid in used:
        m = SOURCES[srcid]; f.write(f"• {m['title']} — {m['channel']}\n  {m['url']}\n")
    f.write('\nXaritalar: Natural Earth (jamoat mulki) — https://www.naturalearthdata.com\nMusiqa va ovoz effektlari: original (sintez qilingan)\n'
            'Videoda ishlatilgan lavhalar qisqa parchalar sifatida sharh va tushuntirish maqsadida (fair use) ishlatilgan. Barcha huquqlar asl egalariga tegishli.\n')
n_clip = sum(1 for s in scenes if s['k'] == 'clip'); n_g = len(scenes) - n_clip
print(f'scenes={len(scenes)} clips={n_clip} graphics={n_g} sources={len(used)}')
