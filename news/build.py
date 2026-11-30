#!/usr/bin/env python3
"""Sindarov - Gukesh news-documentary montage builder (ffmpeg + PIL + numpy).
Run: python3 build.py <voice.wav>   ->  out/final.mp4
"""
import os, sys, subprocess, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
W_ = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "out")
os.makedirs(W_, exist_ok=True); os.makedirs(OUT, exist_ok=True)
VOICE = sys.argv[1]
FPS = 25
W, H = 1920, 1080
FB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ACC = (214, 40, 57)
def font(p, s): return ImageFont.truetype(p, s)

dur_total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VOICE]).decode())

CR = {
 "s1": "PHOTO: Bunyod Rustamov / Wikimedia Commons · CC BY 4.0",
 "s2": "PHOTO: MiroJP / Wikimedia Commons · CC BY-SA 4.0",
 "s3": "PHOTO: Husniddin Ato / Wikimedia Commons · CC BY-SA 4.0",
 "s4": "PHOTO: ChessKelly / Wikimedia Commons · CC BY 4.0",
}

# (start, kind, photo/None, kicker, title, sub, zoom)   end = next start
S = [
 (0.0,   "photo", "s1", "JAHON CHEMPIONATI 2026", "Gukesh qo‘lini cho‘zdi — va taslim bo‘ldi", "", "in"),
 (5.0,   "photo", "s2", "JAVOHIR SINDAROV", "20 yoshli toshkentlik — tarixga bir qadam yaqin", "", "out"),
 (11.0,  "card",  None, "SHAXMAT BO‘YICHA JAHON CHEMPIONATI", "SINDAROV  —  GUKESH", "5-partiya tahlili", "in"),
 (28.0,  "photo", "s3", "TARIX", "O‘zbekiston vakili jahon tojiga yaqin", "", "in"),
 (43.0,  "stats", None, "MATCH QOIDALARI", "", "", "in"),
 (50.0,  "card",  None, "AGAR HISOB TENG BO‘LSA", "Qo‘shimcha o‘yinlar", "Tez shaxmat bo‘yicha tie-break", "out"),
 (62.0,  "card",  None, "RAQIB", "GUKESH DOMMARAJU", "2024 — 18 yoshida jahon chempioni  ·  eng yosh chempion", "in"),
 (73.0,  "portrait", "s4", "SINDAROV", "2025 — Jahon kubogi g‘olibi", "", "in"),
 (81.0,  "photo", "s1", "2026", "Nomzodlar turniri (Kipr)", "Birorta partiyada yutqazmagan", "out"),
 (93.0,  "card",  None, "REYTING", "Reyting hal qilmaydi", "Jahon chempionligi matchida reyting hech narsani kafolatlamaydi", "in"),
 (110.0, "timeline", None, "MATCH XRONIKASI", "", "", "in"),
 (132.0, "photo", "s3", "5-PARTIYA", "Faol hujum rejasi", "", "out"),
 (149.0, "photo", "s1", "KRITIK DAQIQALAR", "Gukeshning soatida 10 daqiqadan kam vaqt qoldi", "", "in"),
 (165.0, "card",  None, "NATIJA", "Gukesh taslim bo‘ldi", "Bu — matchning faqat bir qismi", "in"),
 (183.0, "photo", "s2", "TARIXIY FAKT", "", "", "in"),
 (194.0, "card",  None, "TARIX", "2004  ·  Rustam Qosimjonov", "Toshkentlik grossmeyster — FIDE versiyasi bo‘yicha jahon chempioni", "out"),
 (212.0, "photo", "s3", "O‘ZBEKISTON", "Match mamlakatda keng kuzatildi", "", "in"),
 (235.0, "card",  None, "KEYINGI PARTIYALAR", "Dam kunlari — tahlil vaqti", "Qayta tayyorgarlik va xatolar ustida ishlash", "in"),
 (253.0, "card",  None, "OLIY UNVON", "7,5 ochko", "Shaxmat dunyosidagi eng oliy unvon sari", "out"),
 (261.0, "card",  None, "8-DEKABR", "Javohirning tug‘ilgan kuni", "", "in"),
 (267.0, "portrait", "s4", "SIZNING FIKRINGIZ?", "Javohir ustunlikni oxirigacha saqlay oladimi?", "Fikringizni izohlarda yozing  ·  Kanalga obuna bo‘ling", "in"),
]

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def credit(img, key):
    if not key: return
    d = ImageDraw.Draw(img, "RGBA"); f = font(FR, 22); t = CR[key]
    w = d.textlength(t, font=f)
    d.rectangle([W-w-60, H-58, W-24, H-22], fill=(0, 0, 0, 150))
    d.text((W-w-42, H-54), t, font=f, fill=(235, 235, 235, 255))

def tag(img):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([60, 50, 68, 98], fill=ACC+(255,))
    d.text((84, 56), "SHAXMAT  ·  JAHON CHEMPIONATI 2026", font=font(FB, 26), fill=(255, 255, 255, 235))

def lower_third(img, kicker, title, sub, left=90, maxw=1250, y_bottom=930):
    d = ImageDraw.Draw(img, "RGBA")
    ft, fk, fs = font(FB, 66), font(FB, 28), font(FR, 36)
    lines = wrap(d, title, ft, maxw) if title else []
    h = 44 + (len(lines) * 78) + (50 if sub else 0) + 36
    y0 = y_bottom - h
    d.rectangle([left-30, y0, left+maxw+30, y_bottom], fill=(8, 10, 16, 205))
    d.rectangle([left-30, y0, left-22, y_bottom], fill=ACC+(255,))
    y = y0 + 22
    d.text((left, y), kicker, font=fk, fill=ACC+(255,)); y += 44
    for ln in lines:
        d.text((left, y), ln, font=ft, fill=(255, 255, 255, 255)); y += 78
    if sub: d.text((left, y+2), sub, font=fs, fill=(210, 214, 222, 255))

def board_bg(seed, nopieces=False):
    rng = np.random.default_rng(seed)
    bg = Image.new("RGB", (2880, 1620), (10, 14, 24))
    px = np.zeros((1620, 2880, 3), np.float32)
    yy = np.linspace(0, 1, 1620)[:, None]
    xx = np.linspace(0, 1, 2880)[None, :]
    g = 18 + 30 * (1 - yy) * (0.4 + 0.6 * xx)
    px[..., 0] = g * 0.55; px[..., 1] = g * 0.75; px[..., 2] = g * 1.2
    bg = Image.fromarray(px.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(bg, "RGBA")
    s = 200; ox, oy = 1280 + int(rng.integers(-80, 80)), 10
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([ox + c*s, oy + r*s, ox + (c+1)*s, oy + (r+1)*s], fill=(255, 255, 255, 14))
    pf = font(FS, 170)
    pcs = "♔♕♖♗♘♙♚♛♜♝♞♟"
    for i in range(0 if nopieces else 7):
        c, r = int(rng.integers(0, 8)), int(rng.integers(0, 8))
        d.text((ox + c*s + 12, oy + r*s - 6), pcs[int(rng.integers(0, 12))], font=pf, fill=(255, 255, 255, 34))
    return bg.filter(ImageFilter.GaussianBlur(2.2))

def crop169(path, fx, fy, scale=1.0, out=(2880, 1620)):
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    cw = iw / scale; ch = cw * 9 / 16
    if ch > ih: ch = ih; cw = ch * 16 / 9
    x0 = min(max(fx * iw - cw / 2, 0), iw - cw); y0 = min(max(fy * ih - ch / 2, 0), ih - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize(out, Image.LANCZOS)

FOCUS = {"s1": (0.5, 0.45, 1.0), "s2": (0.5, 0.40, 1.0), "s3": (0.38, 0.55, 1.0)}

def make_scene_assets(i, sc):
    t0, kind, ph, kick, title, sub, zoom = sc
    bgp = os.path.join(W_, f"bg{i:02d}.png"); ovp = os.path.join(W_, f"ov{i:02d}.png")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if kind == "photo":
        fx, fy, sc_ = FOCUS[ph]
        bg = crop169(os.path.join(A, ph + ".jpg"), fx, fy, sc_)
        if title or sub: lower_third(ov, kick, title, sub)
        else: lower_third(ov, kick, "", "")
        tag(ov); credit(ov, ph)
    elif kind == "portrait":
        src = Image.open(os.path.join(A, ph + ".jpg")).convert("RGB")
        bgb = src.resize((2880, int(2880 * src.height / src.width))).crop((0, 300, 2880, 1920)).filter(ImageFilter.GaussianBlur(40))
        bg = Image.eval(bgb, lambda v: int(v * 0.45))
        ph_h = 880; ph_w = int(ph_h * src.width / src.height)
        pimg = src.resize((int(ph_w*1.5), int(ph_h*1.5)), Image.LANCZOS)
        bg.paste(pimg, (2880 - pimg.width - 330, 120))
        d = ImageDraw.Draw(ov, "RGBA")
        d.rectangle([60, 360, 1230, 400], fill=(0, 0, 0, 0))
        ft, fk, fs = font(FB, 72), font(FB, 30), font(FR, 36)
        y = 330
        d.rectangle([84, y, 92, y+60], fill=ACC+(255,))
        d.text((112, y+8), kick, font=fk, fill=ACC+(255,)); y += 80
        for ln in wrap(d, title, ft, 1000): d.text((100, y), ln, font=ft, fill=(255, 255, 255, 255)); y += 86
        if sub:
            y += 14
            for ln in wrap(d, sub, fs, 1000): d.text((100, y), ln, font=fs, fill=(210, 214, 222, 255)); y += 48
        tag(ov); credit(ov, ph)
    else:
        bg = board_bg(i, kind in ('stats', 'timeline'))
        d = ImageDraw.Draw(ov, "RGBA")
        if kind == "card":
            fk, ft, fs = font(FB, 30), font(FB, 100), font(FR, 42)
            lines = wrap(d, title, ft, 1500)
            h = 60 + len(lines) * 112 + (70 if sub else 0)
            y = (H - h) // 2 - 10
            kw = d.textlength(kick, font=fk)
            d.rectangle([(W-kw)//2 - 24, y - 4, (W+kw)//2 + 24, y + 46], fill=ACC+(255,))
            d.text(((W-kw)//2, y + 3), kick, font=fk, fill=(255, 255, 255, 255)); y += 90
            for ln in lines:
                w = d.textlength(ln, font=ft); d.text(((W-w)//2, y), ln, font=ft, fill=(255, 255, 255, 255)); y += 112
            for ln in wrap(d, sub, fs, 1500) if sub else []:
                w = d.textlength(ln, font=fs); d.text(((W-w)//2, y+6), ln, font=fs, fill=(205, 212, 224, 255)); y += 52
        elif kind == "stats":
            fk = font(FB, 30); big = font(FB, 230); lab = font(FB, 44); sm = font(FR, 36)
            kw = d.textlength(kick, font=fk)
            d.rectangle([(W-kw)//2 - 24, 200, (W+kw)//2 + 24, 250], fill=ACC+(255,))
            d.text(((W-kw)//2, 207), kick, font=fk, fill=(255, 255, 255, 255))
            for cx, num, l1, l2 in [(560, "14", "klassik partiya", "match davomiyligi"), (1360, "7,5", "ochko", "birinchi to‘plagan — jahon chempioni")]:
                w = d.textlength(num, font=big); d.text((cx - w/2, 330), num, font=big, fill=(255, 255, 255, 255))
                w = d.textlength(l1, font=lab); d.text((cx - w/2, 610), l1, font=lab, fill=ACC+(255,))
                w = d.textlength(l2, font=sm); d.text((cx - w/2, 680), l2, font=sm, fill=(205, 212, 224, 255))
        elif kind == "timeline":
            fk = font(FB, 30); fb = font(FB, 56); fl = font(FR, 30); ft = font(FB, 64)
            kw = d.textlength(kick, font=fk)
            d.rectangle([(W-kw)//2 - 24, 190, (W+kw)//2 + 24, 240], fill=ACC+(255,))
            d.text(((W-kw)//2, 197), kick, font=fk, fill=(255, 255, 255, 255))
            d.text((120, 300), "Dastlabki to‘rt partiya — durang", font=ft, fill=(255, 255, 255, 255))
            x = 120; bw = 300
            for n in range(1, 6):
                x0 = 120 + (n-1) * 340
                fill = (255, 255, 255, 38) if n < 5 else ACC+(235,)
                d.rounded_rectangle([x0, 470, x0 + bw, 720], 18, fill=fill, outline=(255, 255, 255, 120), width=2)
                s = "½ – ½" if n < 5 else "G'alaba"
                if n == 5: s = "5"
                label = f"{n}-partiya"
                w = d.textlength(label, font=fl); d.text((x0 + (bw-w)/2, 495), label, font=fl, fill=(230, 235, 245, 255))
                res = "½ – ½" if n < 5 else "Sindarov"
                w = d.textlength(res, font=fb); d.text((x0 + (bw-w)/2, 570), res, font=fb, fill=(255, 255, 255, 255))
                if n == 5:
                    t2 = "Gukesh taslim bo‘ldi"; f2 = font(FR, 26)
                    w = d.textlength(t2, font=f2); d.text((x0 + (bw-w)/2, 660), t2, font=f2, fill=(255, 255, 255, 255))
            d.text((120, 800), "Shaxmat — teng o‘yin: ikkala tomon ham yaxshi o‘ynasa, natija durang bo‘ladi.", font=font(FR, 38), fill=(205, 212, 224, 255))
        tag(ov)
    bg.save(bgp); ov.save(ovp)
    return bgp, ovp

def render_scene(i, sc, d_sec):
    t0, kind, ph, kick, title, sub, zoom = sc
    bgp, ovp = make_scene_assets(i, sc)
    n = max(1, int(round(d_sec * FPS)))
    z = f"1.0+0.12*on/{n}" if zoom == "in" else f"1.12-0.12*on/{n}"
    fade_out = max(0.0, d_sec - 0.25)
    fc = (f"[0:v]zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
          f"eq=contrast=1.06:saturation=1.08:gamma=0.98,vignette=PI/5,format=yuv420p[b];"
          f"[1:v]format=rgba,fade=t=in:st=0.35:d=0.45:alpha=1[o];"
          f"[b][o]overlay=0:0,fade=t=in:st=0:d=0.2,fade=t=out:st={fade_out:.3f}:d=0.25,format=yuv420p[v]")
    o = os.path.join(W_, f"sc{i:02d}.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", bgp,
                    "-loop", "1", "-framerate", str(FPS), "-i", ovp, "-filter_complex", fc, "-map", "[v]",
                    "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS), o], check=True)
    return o

def make_sfx(total):
    sr = 48000; N = int(total * sr) + sr
    t = np.arange(N) / sr
    rng = np.random.default_rng(7)
    # drone bed
    bed = np.zeros(N)
    for f, a in [(55, 1.0), (82.41, .55), (110, .35), (164.81, .18)]:
        bed += a * np.sin(2*np.pi*f*t + rng.uniform(0, 6))
    bed *= (0.7 + 0.3*np.sin(2*np.pi*t/9.0))
    bed *= 0.035
    sfx = np.zeros(N)
    def whoosh(at, ln=0.8, amp=0.22):
        n = int(ln*sr); x = rng.standard_normal(n)
        y = np.zeros(n); a = 0.02
        sweep = np.linspace(0.02, 0.45, n)
        s = 0.0
        for k in range(n):
            s += sweep[k] * (x[k] - s); y[k] = s
        env = np.sin(np.linspace(0, np.pi, n)) ** 2
        y = y / (np.abs(y).max() + 1e-9) * env * amp
        i0 = int(at*sr)
        sfx[i0:i0+n] += y[:max(0, min(n, N-i0))]
    def impact(at, amp=0.5):
        n = int(1.6*sr); tt = np.arange(n)/sr
        f = 40 + 90*np.exp(-tt*9)
        y = np.sin(2*np.pi*np.cumsum(f)/sr) * np.exp(-tt*2.6) * amp
        y += rng.standard_normal(n) * np.exp(-tt*22) * 0.25
        i0 = int(at*sr); sfx[i0:i0+n] += y[:max(0, min(n, N-i0))]
    impact(0.0)
    for s in S[1:]: whoosh(max(0, s[0] - 0.45))
    mix = bed + sfx
    pk = np.abs(mix).max()
    if pk > 0.95: mix = mix / pk * 0.95
    p = os.path.join(W_, "music.wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return p

def main():
    ends = [s[0] for s in S[1:]] + [dur_total]
    clips = []
    only = os.environ.get("ONLY")
    for i, sc in enumerate(S):
        if only and f"{i}" not in only.split(","):
            clips.append(os.path.join(W_, f"sc{i:02d}.mp4")); continue
        d_sec = ends[i] - sc[0]
        print(f"scene {i:02d} {sc[0]:7.2f}-{ends[i]:7.2f} {sc[1]}", flush=True)
        clips.append(render_scene(i, sc, d_sec))
    lst = os.path.join(W_, "list.txt")
    open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
    vid = os.path.join(W_, "video.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    music = make_sfx(dur_total)
    voice_fx = ("highpass=f=75,afftdn=nf=-32,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2.5,"
                "acompressor=threshold=-20dB:ratio=3:attack=8:release=140:makeup=4,loudnorm=I=-16:TP=-1.5:LRA=9")
    fc = (f"[0:a]{voice_fx},apad=whole_dur={dur_total:.3f},asplit=2[v][sc];"
          f"[1:a]apad=whole_dur={dur_total:.3f},volume=1.0[m];[m][sc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=400[md];"
          f"[v][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.97,atrim=0:{dur_total:.3f}[a]")
    aud = os.path.join(W_, "audio.m4a")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", VOICE, "-i", music, "-filter_complex", fc, "-map", "[a]",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "192k", aud], check=True)
    final = os.path.join(OUT, "final.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", aud, "-c:v", "copy", "-c:a", "copy",
                    "-movflags", "+faststart", "-shortest", final], check=True)
    print("DONE", final)

if __name__ == "__main__":
    main()
