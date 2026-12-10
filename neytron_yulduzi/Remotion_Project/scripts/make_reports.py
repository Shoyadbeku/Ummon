"""Generate SRT + CSV/TXT deliverables from the project's data files.

Usage (from Remotion_Project/):  python3 scripts/make_reports.py ../
"""
import csv, json, re, subprocess, sys, os

out = sys.argv[1] if len(sys.argv) > 1 else '..'
here = os.path.dirname(os.path.abspath(__file__))
proj = os.path.dirname(here)

data = json.loads(subprocess.check_output([
    'node', '--experimental-strip-types', '--no-warnings', '-e',
    "Promise.all([import('./src/data/sources.ts'),import('./src/data/subtitles.ts')])"
    ".then(([a,b])=>process.stdout.write(JSON.stringify({sources:a.SOURCES,cues:b.CUES})))",
], cwd=proj))
S, CUES = data['sources'], data['cues']

tl = open(os.path.join(proj, 'src/data/timeline.tsx'), encoding='utf-8').read()
scenes = []
for m in re.finditer(r"s: ([\d.]+), e: ([\d.]+), name: '([^']*)'(?:, media: \[([^\]]*)\])?", tl):
    media = re.findall(r"'([^']+)'", m.group(4) or '')
    scenes.append(dict(s=float(m.group(1)), e=float(m.group(2)), name=m.group(3), media=media))
rates = dict(re.findall(r'id="(\w+)"[^>]*rate=\{([\d.]+)\}', tl))


def tc(t, sep=','):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02}{sep}{ms:03}'


def mmss(t):
    return f'{int(t // 60):02}:{t % 60:05.2f}'


# ---- SRT ----
with open(os.path.join(out, 'Subtitles.srt'), 'w', encoding='utf-8') as f:
    for i, c in enumerate(CUES, 1):
        f.write(f"{i}\n{tc(c['s'])} --> {tc(c['e'])}\n{c['t']}\n\n")

# ---- Storyboard ----
with open(os.path.join(out, 'Storyboard.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['#', 'Start', 'End', 'Duration_s', 'Original_transcript', 'Scene / visual idea', 'Media type',
                'Media IDs', 'On-screen source label', 'Camera / animation', 'Transition'])
    for i, sc in enumerate(scenes, 1):
        text = ' '.join(c['t'] for c in CUES if c['s'] < sc['e'] - 0.1 and c['e'] > sc['s'] + 0.1)
        kinds = {S[m]['type'] for m in sc['media']}
        if 'video' in kinds:
            mtype, cam = 'Archival footage (verified)', 'Slow push-in / pan, archival grade, film grain, blurred 16:9 fill (no stretching)'
        elif 'photo' in kinds:
            mtype, cam = 'Authentic photograph (verified) + motion-graphic overlay', '2.5D Ken Burns push/pan, vignette, spring-animated titles'
        else:
            mtype, cam = 'Original motion graphics (Remotion)', 'Spring / eased keyframes synced to word timestamps'
        labels = ' | '.join(dict.fromkeys(S[m]['label'] for m in sc['media']))
        w.writerow([i, mmss(sc['s']), mmss(sc['e']), round(sc['e'] - sc['s'], 2), text, sc['name'], mtype,
                    ' '.join(sc['media']), labels, cam, '6-frame crossfade'])

# ---- media usage ----
uses = []
for sc in scenes:
    for m in sc['media']:
        uses.append((m, sc))

with open(os.path.join(out, 'Authentic_Media_Sources.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['Person / event / object', 'Media ID', 'Media type', 'Title', 'Author / creator', 'Date',
                'Original source URL', 'Platform', 'Authenticity evidence', 'Licence / rights', 'Legal basis',
                'Used in final video (timestamp)'])
    for m, sc in uses:
        s = S[m]
        w.writerow([s['subject'], m, s['type'], s['title'], s['author'], s['date'], s['url'], s['platform'],
                    s['authenticity'], s['license'], s['basis'], f"{mmss(sc['s'])}–{mmss(sc['e'])}"])

with open(os.path.join(out, 'YouTube_Footage_Sources.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['Original URL', 'Channel / archive', 'Video title', 'Original video timestamp',
                'Final video timestamp', 'Clip duration_s', 'Authenticity', 'Licence / fair-use assessment',
                'Download method', 'On-screen source label', 'Note'])
    for m, sc in uses:
        s = S[m]
        if s['type'] != 'video':
            continue
        d = sc['e'] - sc['s']
        rate = float(rates.get(m, 1))
        a = s['originalIn']
        w.writerow([s['url'], f"{s['author']} (via {s['platform']})", s['title'],
                    f"{mmss(a)}–{mmss(a + d * rate)}", f"{mmss(sc['s'])}–{mmss(sc['e'])}", round(d, 2),
                    s['authenticity'], f"{s['license']} — {s['basis']}",
                    'Direct HTTPS download of the archive’s own MP4 (archive.org/download), no third-party downloader',
                    s['label'],
                    'Not from YouTube: the authentic original was found on Internet Archive (see YouTube_Download_Report.md)'])

# ---- YouTube description ----
seen = {}
for m, _ in uses:
    s = S[m]
    seen.setdefault(s['url'], s)
with open(os.path.join(out, 'YouTube_Description_Sources.txt'), 'w', encoding='utf-8') as f:
    f.write('📚 MANBALAR / SOURCES\n\n🎞 Arxiv videolar (Archive footage):\n')
    for s in seen.values():
        if s['type'] == 'video':
            f.write(f"• {s['title']} — {s['author']}, {s['date']} ({s['license'].split('(')[0].strip()})\n  {s['url']}\n")
    f.write('\n🖼 Fotosuratlar (Photographs):\n')
    for s in seen.values():
        if s['type'] == 'photo':
            f.write(f"• {s['title']} — {s['author']}, {s['license']}\n  {s['url']}\n")
    f.write('''
🔬 Ilmiy manbalar (Research):
• Clark L. et al. (2009). Gambling near-misses enhance motivation to gamble and recruit win-related brain circuitry. Neuron 61(3):481–490.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC2658737/
• Dixon M. J. et al. (2010). Losses disguised as wins in modern multi-line video slot machines. Addiction 105(10):1819–1824.
  https://uwaterloo.ca/reasoning-decision-making-lab/sites/default/files/uploads/files/DixFugetal_10c.pdf
• Fiorillo C. D., Tobler P. N., Schultz W. (2003). Discrete coding of reward probability and uncertainty by dopamine neurons. Science 299:1898–1902.
• Ferster C. B., Skinner B. F. (1957). Schedules of Reinforcement.
• Monte Carlo, 18 August 1913 — black came up 26 times in a row (classic example of the gambler's fallacy).

🎵 Musiqa va grafikalar — ushbu video uchun original holda yaratilgan.
🎙 Ovoz — muallifning original ovozi.

Manba ko‘rsatish mualliflik huquqi ruxsatining o‘rnini bosmaydi; har bir material uchun huquqiy asos Fair_Use_Assessment.md faylida.
''')
print('reports written:', len(CUES), 'cues,', len(scenes), 'scenes,', len(uses), 'media uses')
