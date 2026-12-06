"""Foydalanish:
  python3 render.py stills 0.5 11 15 ...      # tekshiruv uchun alohida kadrlar (PNG)
  python3 render.py video OUT.mp4 [JOBS]      # to'liq video (parallel bo'laklar)
ASSETS muhit o'zgaruvchisi: materiallar papkasi (fetch_assets.sh tayyorlaydi)."""
import sys, os, json, subprocess, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, timeline
HERE = os.path.dirname(os.path.abspath(__file__))

def chunk(args):
    i, n, out = args
    S, O = timeline.build()
    nf = int(timeline.TOTAL*engine.FPS)
    f0, f1 = nf*i//n, nf*(i+1)//n
    engine.render_range(f0, f1, S, O, timeline.chrome, out)
    return out

if __name__ == '__main__':
    json.dump(timeline.SFX_CUES, open(os.path.join(HERE, 'sfx_cues.json'), 'w'), indent=0)
    mode = sys.argv[1]
    if mode == 'stills':
        S, O = timeline.build(); os.makedirs('stills', exist_ok=True)
        for t in map(float, sys.argv[2:]):
            engine.render_frame(t, S, O, timeline.chrome).save(f'stills/t{t:07.2f}.png')
            for s in S: s.layer.close()
        print('ok')
    elif mode == 'video':
        out = sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
        tmp = out + '.parts'; os.makedirs(tmp, exist_ok=True)
        parts = [os.path.join(tmp, f'p{i:02d}.mp4') for i in range(n)]
        with mp.Pool(n) as p: p.map(chunk, [(i, n, parts[i]) for i in range(n)])
        open(os.path.join(tmp, 'list.txt'), 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in parts))
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'list.txt'), '-c', 'copy', out + '.video.mp4'], check=True)
        print('video ok')
