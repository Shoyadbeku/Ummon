"""Insert short news clips (e.g. FIDE footage you downloaded) over the rendered base video.

clips.json example:
[
  {"file": "clips/fide_game5.mp4", "src": 12.5, "at": 0.4, "dur": 4.4, "credit": "VIDEO: FIDE / YouTube"},
  {"file": "clips/fide_press.mp4", "src": 301.0, "at": 174.6, "dur": 4.0, "credit": "VIDEO: FIDE / YouTube"}
]
src = start time inside the clip (s), at = position in the final video (s), dur = length (s).
The clip fills the frame above the ticker (bottom 64 px stay visible), fades in/out over 0.2 s,
gets a light contrast grade, and shows its source credit bottom-left while it is on screen.

Usage: python3 insert_clips.py base.mp4 mix.wav clips.json out.mp4
"""
import json, subprocess, sys

base, audio, cfg, out = sys.argv[1:5]
clips = json.load(open(cfg))
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
inputs = ['-i', base, '-i', audio]
fc = []
last = '0:v'
for i, c in enumerate(clips):
    inputs += ['-ss', str(c['src']), '-t', str(c['dur']), '-i', c['file']]
    n = i + 2
    a, d = c['at'], c['dur']
    cred = c['credit'].replace(':', r'\:').replace("'", '')
    fc.append(
        f"[{n}:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1016:0:0,fps=30,"
        f"eq=contrast=1.06:saturation=1.05,format=yuva420p,"
        f"fade=t=in:st=0:d=0.2:alpha=1,fade=t=out:st={d - 0.2}:d=0.2:alpha=1,"
        f"setpts=PTS-STARTPTS+{a}/TB,"
        f"drawbox=x=24:y=936:w={len(c['credit']) * 11 + 30}:h=32:color=black@0.55:t=fill,"
        f"drawtext=fontfile={FONT}:text='{cred}':x=38:y=943:fontsize=19:fontcolor=white[c{i}];"
        f"[{last}][c{i}]overlay=0:0:enable='between(t,{a},{a + d})':eof_action=pass[v{i}]")
    last = f'v{i}'
filt = ';'.join(fc) if fc else '[0:v]null[v0]'
if not fc: last = 'v0'
cmd = ['ffmpeg', '-y', *inputs, '-filter_complex', filt, '-map', f'[{last}]', '-map', '1:a',
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30',
       '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', '-shortest', out]
print(' '.join(cmd)); subprocess.run(cmd, check=True)
