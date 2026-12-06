"""timeline.py dan storyboard.md, manbalar.md, subtitrlar.srt yaratadi (har doim sinxron)."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline, engine, gfx
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
slugs = json.load(open(os.path.join(HERE, 'mixkit_slugs.json')))
cmeta = {os.path.basename(m['file']): m for m in json.load(open(os.path.join(HERE, 'commons_meta.json')))}
tr = [l.rstrip('\n').split('\t') for l in open(os.path.join(ROOT, 'transkript.tsv'), encoding='utf8')]
tr = [(float(a), float(b), c) for a, b, c in tr]

def tc(t):
    m, s = divmod(t, 60); return f"{int(m):02d}:{s:05.2f}"
GFX = {'recon': 'Grafik rekonstruksiya (yuqoridan sxema): traktor, ajralgan g‘ildirak yo‘li, ayol',
       'map_frame': 'Animatsiyali sun’iy yo‘ldosh xaritasi', 'fn': 'Animatsiyali sun’iy yo‘ldosh xaritasi (zoom)',
       'dark_bg': 'Kinetik tipografiya (to‘q fon)', 'hub': 'G‘ildirak gupchagi sxemasi: o‘q, bolt, gaykalar + tekshiruv ro‘yxati',
       'wheel_compare': 'Masshtab grafikasi: avtomobil g‘ildiragi ≈0,6 m / inson / traktor orqa g‘ildiragi ≈1,5 m',
       'nut_macro': 'Gayka-bolt animatsiyasi + «Har bir gayka — butun mahalla xavfsizligi»', 'end_card': 'Yakuniy titr: manbalar'}
def describe(layer):
    L = layer.base if isinstance(layer, engine.Stack) else layer
    if isinstance(L, engine.Video) and 'daryo_1103' in L.src:
        return 'REAL VOQEA VIDEOSI: kuzatuv kamerasi (Daryo, ekrandan yozib olingan; kamera soati yashirilgan)', 'https://t.me/Daryo_videos/1103'
    if isinstance(L, engine.Video):
        i = os.path.basename(L.src).split('.')[0]
        return f"Video B-roll (illyustrativ): Mixkit #{i} «{slugs.get(i, '').replace('-', ' ')}»", f"https://mixkit.co/free-stock-video/{slugs.get(i, '')}-{i}/"
    if isinstance(L, engine.Still):
        b = os.path.basename(L.path)
        if 'yhxb' in b: return 'Rasmiy kuzatuv kamerasi kadri (Ken Burns, CCTV ishlovi)', 'https://t.me/fvyhxb/7509'
        m = cmeta.get(b); return f"Arxiv foto: {m['title'][5:]}", m['page']
    fn = L.fn.__name__
    return GFX.get(fn, fn), ('https://s2maps.eu · https://www.geoboundaries.org' if fn == 'fn' else 'original grafika')

S, O = timeline.build()
rows = []
for s in S:
    d, url = describe(s.layer)
    said = ' '.join(c for a, b, c in tr if a < s.t1 - 0.05 and b > s.t0 + 0.05)
    texts = []
    rows.append((s, d, url, said))
md = ['# Storyboard va montaj timeline’i', '',
      'Avtomatik yaratilgan: `build/timeline.py` (yagona manba). Vaqtlar ovoz bilan sinxron (25 fps).', '',
      '| # | Vaqt | Ovoz (matn) | Kadr | Manba / havola | O‘tish |', '|---|---|---|---|---|---|']
for i, (s, d, url, said) in enumerate(rows, 1):
    md.append(f"| {i} | {tc(s.t0)}–{tc(s.t1)} | {said or '—'} | {d}{' · ' + s.tag if s.tag else ''} | {url} | {s.trans} |")
open(os.path.join(ROOT, 'storyboard.md'), 'w', encoding='utf8').write('\n'.join(md) + '\n')

# SRT
def srt_t(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1)*1000)):03d}"
out = []; n = 1
for a, b, c in tr:
    # split long lines into ≤ 2 chunks by sentence
    parts = re.split(r'(?<=[.?!])\s+', c) if len(c) > 84 else [c]
    dur = b - a; tot = sum(len(p) for p in parts); t = a
    for p in parts:
        e = t + dur*len(p)/tot
        out.append(f"{n}\n{srt_t(t)} --> {srt_t(e)}\n{p}\n"); n += 1; t = e
open(os.path.join(ROOT, 'subtitrlar_uz.srt'), 'w', encoding='utf8').write('\n'.join(out))

# used assets list (for manbalar.md and fetch script)
used_mix = sorted({os.path.basename((s.layer.base if isinstance(s.layer, engine.Stack) else s.layer).src).split('.')[0] for s in S
                   if isinstance((s.layer.base if isinstance(s.layer, engine.Stack) else s.layer), engine.Video) and 'mixkit' in (s.layer.base if isinstance(s.layer, engine.Stack) else s.layer).src}, key=int)
used_com = sorted({os.path.basename(s.layer.path) for s in S if isinstance(s.layer, engine.Still) and 'commons' in s.layer.path})
json.dump(dict(mixkit=used_mix, commons=used_com), open(os.path.join(HERE, 'used_assets.json'), 'w'), indent=1)
print(len(rows), 'shots;', len(used_mix), 'mixkit;', used_com)
