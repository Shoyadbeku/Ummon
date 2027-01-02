"""Musiqa bo'limlari va SFX -> audio/timeline.json. SFX kadr o'tishlariga va sahna ichidagi zarbalarga bog'langan."""
import json
D = json.load(open('src/shots.json')); J = json.load(open('data/sentences.json')); s = lambda i: J[i]['s']; W = lambda i, k: J[i]['w'][k][0]
M = [(0, 'tension', .85), (s(2), 'dark', .7), (s(10), 'tension', .6), (s(18), 'hope', .45), (s(21), 'warm', .5), (s(27), 'dark', .6), (s(30), 'hope', .5), (s(37), 'tension', .6), (s(44), 'dark', .6), (s(51), 'warm', .45), (s(58), 'tension', .65), (s(64), 'hope', .65), (s(68), 'dark', .5), (s(76), 'tension', .55), (s(80), 'dark', .5), (s(86), 'tension', .5), (s(91), 'dark', .6), (s(97), 'tension', .6), (s(103), 'hope', .7), (s(107), 'dark', .55), (s(113), 'tension', .5), (s(118), 'warm', .5), (s(129), 'hope', .65), (s(139), 'tension', .6), (s(144), 'dark', .6), (s(148), 'warm', .55), (s(153), 'dark', .5), (s(156), 'hope', .6), (s(157), 'tension', .6), (509.9, 'warm', .6)]
mus = [dict(start=round(a, 2), end=round(M[i + 1][0] if i + 1 < len(M) else 522, 2), mood=m, intensity=k) for i, (a, m, k) in enumerate(M)]
X = [dict(t=.02, type='impact', gain=.85)]; last = -9
add = lambda t, ty, g: X.append(dict(t=round(t, 2), type=ty, gain=g))
for a in D['shots'][1:]:
    t = a['s'] / 30; ty = {'whip': ('whoosh', .42), 'zoom': ('whoosh', .3), 'flash': ('whoosh', .22), 'dark': ('boom', .34), 'ember': ('boom', .4)}.get(a['tr'])
    if ty and t - last > .9: add(t - (.25 if ty[0] == 'whoosh' else 0), *ty); last = t
    p = a['p']
    if a['name'] == 'Stamps': [add(p['a'] + .5 + i * (.5 if p.get('two') else .28), 'stamp', .55) for i in range(2 if p.get('two') else 3)]
for t in (.63, 1.2, 1.73): add(t, 'impact', .4)
add(2.3, 'impact', .6)
for t, d in ((0, 2), (s(8), 3), (s(9), 3), (s(63) - .1, 1)): add(t, 'fire', .5)
for t in (s(40), W(57, 3) + .25, s(138), W(147, 3) + 1.05): add(t + .15, 'stamp', .6)
for a, b, n in ((W(6, 0), J[6]['e'], 12), (W(76, 6) - 1.6, J[76]['e'] - .3, 11), (W(108, 4) - .3, W(108, 4) + .6, 9), (s(134), W(134, 2) + 1.4, 20), (W(140, 0), W(140, 3) + .4, 16), (W(104, 5), W(104, 7), 8)):
    for i in range(n): add(a + (b - a) * i / n, 'tick', .22)
for t in (s(64), s(88), W(104, 7), W(132, 5), s(138)): add(t, 'shimmer', .3)
for t in (s(2), s(60), s(103), s(132), W(158, 11)): add(t, 'riser', .26)
for t in (s(60), W(60, 6), W(106, 4), s(114), W(152, 4), W(158, 11) - .25, 509.9): add(t, 'impact', .42)
json.dump(dict(duration=522.0, music=mus, sfx=sorted([e for e in X if e['t'] < 520], key=lambda e: e['t'])), open('audio/timeline.json', 'w'), ensure_ascii=False, indent=0); print(len(mus), 'musiqa bo‘limi;', len(X), 'SFX')
