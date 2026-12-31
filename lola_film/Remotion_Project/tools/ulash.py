#!/usr/bin/env python3
"""Masterga qayta render qilingan bo'laklarni (out/p/ID.mp4) qo'yib, bir yo'la ikki yakuniy fayl chiqaradi.
python3 tools/ulash.py subs.ass shriftlar_papkasi subtitrli.mp4 subtitrsiz.mp4"""
import os, subprocess, sys, time
P = {'h2': (38, 109), 'd2': (4388, 4522), 'd8': (5138, 5405), 'd11': (5549, 5763), 'k1': (8029, 8283), 'n5': (11332, 11527)}
END = 13146
ass, fonts, a, b = sys.argv[1:]
crf, mr = os.environ.get('CRF', '22'), os.environ.get('MAXRATE', '4500')
items = sorted(P.items(), key=lambda x: x[1][0])
n = len(items)
inp = ['-i', 'out/master.mp4']
for k, _ in items: inp += ['-i', f'out/p/{k}.mp4']
inp += ['-i', 'public/audio/mix.wav']
g = [f'[0:v]split={n+1}' + ''.join(f'[m{i}]' for i in range(n + 1))]; lab = ''; cur = 0
for i, (k, (s, e)) in enumerate(items):
    g += [f'[m{i}]trim=start_frame={cur}:end_frame={s},setpts=PTS-STARTPTS[a{i}]', f'[{i+1}:v]setpts=PTS-STARTPTS[b{i}]']
    lab += f'[a{i}][b{i}]'; cur = e + 1
g += [f'[m{n}]trim=start_frame={cur}:end_frame={END},setpts=PTS-STARTPTS[a{n}]',
      f'{lab}[a{n}]concat=n={2*n+1}:v=1:a=0,fps=30,split[x][y]']
V = 'scale=in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p'
g += [f'[x]ass={ass}:fontsdir={fonts},{V}[o1]', f'[y]{V}[o2]']
enc = ('-r 30 -c:v libx264 -preset medium -crf %s -maxrate %sk -bufsize %dk -profile:v high -level:v 4.1 -refs 4 -bf 2 -g 60 '
       '-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v avc1 -c:a aac -b:a 256k -ar 48000 -ac 2 '
       '-movflags +faststart -shortest' % (crf, mr, 2 * int(mr))).split() + ['-metadata', time.strftime('creation_time=%Y-%m-%dT%H:%M:%SZ', time.gmtime())]
subprocess.run(['ffmpeg', '-v', 'error', '-stats', '-y', *inp, '-filter_complex', ';'.join(g), '-map', '[o1]', '-map', f'{n+1}:a', *enc, a,
                '-map', '[o2]', '-map', f'{n+1}:a', *enc, b], check=True)
