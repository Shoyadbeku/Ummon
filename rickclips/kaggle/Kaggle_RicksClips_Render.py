"""# RicksClips 4K render (Kaggle GPU)
Before running:
1. Right panel → **Session options** → **Accelerator: GPU T4 x2** (or P100). Turn **Internet** ON.
2. Right panel → **Add Input** → Your Work / Datasets → add **rickclips-engine**.
3. **Run All (or Save Version)**. When it finishes, download the mp4 from **Output** (/kaggle/working).
"""
# ---- settings ----
SS = 2            # supersampling: 2 = draw at 8K, shrink to 4K (sharpest). 1 = plain 4K (faster)
FRAMES = None     # None = whole video; or a range for a quick test, e.g. range(0, 60)
CRF = 14          # video quality (lower = sharper, bigger file). 14 is very high quality
OUT_NAME = 'puflama_armiya_4k_hq.mp4'

import subprocess, sys
print(subprocess.run('nvidia-smi -L; nproc; free -g | head -2; which ffmpeg', shell=True, capture_output=True, text=True).stdout)
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'playwright', 'pillow'], check=True)
r = subprocess.run([sys.executable, '-m', 'playwright', 'install', '--with-deps', 'chromium'], capture_output=True, text=True)
print(r.stdout[-300:], r.stderr[-800:])

# find the engine (dataset rickclips-engine), unzip if needed, serve it over http
import glob, os, zipfile, shutil, threading, http.server, functools
ENG = '/kaggle/working/engine'
if not os.path.exists(ENG + '/web/index.html'):
    os.makedirs(ENG, exist_ok=True)
    idx = glob.glob('/kaggle/input/**/web/index.html', recursive=True)
    if idx:
        shutil.copytree(os.path.dirname(idx[0]), ENG + '/web', dirs_exist_ok=True)
    else:
        z = glob.glob('/kaggle/input/**/web.zip', recursive=True)
        assert z, 'Dataset rickclips-engine not found: add it with Add Input'
        zipfile.ZipFile(z[0]).extractall(ENG + '/web')
        if not os.path.exists(ENG + '/web/index.html'):   # zip had a top folder
            sub = glob.glob(ENG + '/web/**/index.html', recursive=True)[0]
            shutil.copytree(os.path.dirname(sub), ENG + '/web', dirs_exist_ok=True)
    wav = glob.glob('/kaggle/input/**/mix.wav', recursive=True)
    if wav: shutil.copy(wav[0], ENG + '/mix.wav')
print(os.listdir(ENG), len(os.listdir(ENG + '/web/models')), 'models')
class QH(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(QH, directory=ENG + '/web'))
threading.Thread(target=srv.serve_forever, daemon=True).start()

# test which browser mode really uses the GPU, keep the fastest
import time
from playwright.sync_api import sync_playwright
FLAGS = {
 'vulkan': ['--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--ignore-gpu-blocklist'],
 'egl':    ['--use-gl=angle', '--use-angle=gl-egl', '--ignore-gpu-blocklist', '--enable-gpu'],
 'gl':     ['--use-gl=egl', '--ignore-gpu-blocklist', '--enable-gpu'],
 'swift':  ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
}
RINFO = """() => { const g = document.createElement('canvas').getContext('webgl2'); const e = g && g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'none'; }"""
pw = sync_playwright().start()
def open_page(flags, chan, ss):
    b = pw.chromium.launch(args=flags, channel=chan) if chan else pw.chromium.launch(args=flags)
    pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto(f'http://127.0.0.1:8765/index.html#s{ss}')
    pg.wait_for_function('window.ready || window.err', timeout=300000)
    assert not pg.evaluate('window.err'), pg.evaluate('window.err')
    return b, pg
results = []
for name, fl in FLAGS.items():
    for chan in ['chromium', None]:
        try:
            b, pg = open_page(fl, chan, 1)
            info = pg.evaluate(RINFO); t = time.time()
            for f in (100, 101): pg.evaluate("(f)=>{window.renderFrame(f); return document.getElementById('c').toDataURL('image/jpeg',0.97).length}", f)
            dt = (time.time() - t) / 2; b.close()
            print(f'{name:7s} chan={chan}  {dt:5.2f} s/frame  {info}'); results.append((dt, name, chan, info))
        except Exception as ex:
            print(f'{name:7s} chan={chan}  FAIL {str(ex)[:200]}')
results.sort(); best = results[0]
GPU_OK = 'swiftshader' not in best[3].lower() and 'llvmpipe' not in best[3].lower()
print('\nBEST:', best, '\nGPU works:', GPU_OK)
if not GPU_OK and SS > 1:
    print('No GPU in the browser: switching to SS=1 (8K would be too slow)'); SS = 1

# render all frames (resumes if re-run)
import base64, io
from PIL import Image
FR = '/kaggle/temp/frames' if os.path.isdir('/kaggle/temp') else '/tmp/frames'
os.makedirs(FR, exist_ok=True)
b, pg = open_page(FLAGS[best[1]], best[2], SS)
TOTAL = pg.evaluate('window.TOTAL')
frames = list(FRAMES) if FRAMES is not None else list(range(TOTAL))
t0 = time.time(); done = 0
for f in frames:
    out = f'{FR}/f{f:04d}.jpg'
    if os.path.exists(out): continue
    d = pg.evaluate("(f)=>{window.renderFrame(f); return document.getElementById('c').toDataURL('image/jpeg',0.98)}", f)
    im = Image.open(io.BytesIO(base64.b64decode(d.split(',')[1])))
    if im.size != (2160, 3840): im = im.resize((2160, 3840), Image.LANCZOS)
    im.save(out, quality=97, subsampling=0)
    done += 1
    if done % 25 == 0: print(f'{f}/{TOTAL}  {(time.time()-t0)/done:.2f} s/frame', flush=True)
b.close(); print('frames done', len(os.listdir(FR)))

# encode the final video with the soundtrack
if shutil.which('ffmpeg') is None:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'imageio-ffmpeg'], check=True)
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
else: FF = 'ffmpeg'
start = min(frames)
cmd = [FF, '-y', '-v', 'error', '-framerate', '30', '-start_number', str(start), '-i', f'{FR}/f%04d.jpg']
if os.path.exists(ENG + '/mix.wav'): cmd += ['-ss', str(start / 30), '-i', ENG + '/mix.wav', '-c:a', 'aac', '-b:a', '256k', '-shortest']
cmd += ['-c:v', 'libx264', '-preset', 'slow', '-crf', str(CRF), '-tune', 'animation', '-profile:v', 'high', '-level', '5.1',
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '/kaggle/working/' + OUT_NAME]
subprocess.run(cmd, check=True)
print('ready:', OUT_NAME, round(os.path.getsize('/kaggle/working/' + OUT_NAME) / 1e6, 1), 'MB  -> download it from Output')

