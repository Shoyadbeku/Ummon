"""Appends the per-source usage table to deliverables/Fair_Use_Assessment.md (idempotent)."""
import json, os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from sources_meta import SOURCES
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = sys.argv[1]
sb = json.load(open(os.path.join(ROOT, 'src/data/storyboard.json')))
use = {}
for s in sb:
    ids = [s['src']] if s['k'] == 'clip' else ([s['p']['left']['src'], s['p']['right']['src']] if s.get('g') == 'split' else [])
    for x in ids:
        u = use.setdefault(x, [0, 0.0]); u[0] += 1; u[1] += s['e'] - s['s']
risk = {'po2F5tWIaOY': 'moderate (licensed TV segment)', 'Atf_Af1q_5w': 'low–moderate (advert)', 'FAlER88vKcY': 'low (promo of the subject itself)', 'EL9YHcPF6O4': 'low (promo of the subject itself)'}
p = os.path.join(ROOT, 'deliverables/Fair_Use_Assessment.md')
txt = open(p, encoding='utf-8').read().split('<!--TABLE-->')[0].rstrip('\n')
rows = []
for x, (n, t) in sorted(use.items(), key=lambda kv: -kv[1][1]):
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(DL, x + '.mp4')]))
    m = SOURCES[x]
    rows.append(f"| {m['title'].replace('|', '/')} ({m['channel']}) | {n} | {t:.1f} | {d/60:.1f} min ({100*t/d:.0f}% of it) | {risk.get(x, 'low–moderate')} | {m['what']} |")
txt += '\n<!--TABLE-->\n' + '\n'.join(rows) + '\n\nNo source audio is used anywhere. Every shot carries an on-screen "Manba: … / YouTube" label for its whole duration.\n'
open(p, 'w', encoding='utf-8').write(txt)
print('\n'.join(rows))
