#!/usr/bin/env python3
"""sifat-tekshirish.py — tayyor video va storyboard'ni avtomatik sifat nazoratidan o'tkazadi.

Tekshiruvlar:
  TEXNIK      o'lcham (storyboard meta: standart 1080×1920 9:16), 30 FPS, H.264 High, yuv420p, AAC,
              davomiylik, bitreyt, faststart
  QORA EKRAN  ffmpeg blackdetect (yakuniy so'nish bundan mustasno)
  MUZLASH     ffmpeg freezedetect — 2.5 s dan uzoq harakatsiz joylar ("slayd-shou" xavfi)
  JIMLIK      ffmpeg silencedetect — o'rtada 2 s dan uzun jimlik
  BALANDLIK   integral LUFS (maqsad −16…−13), true peak ≤ −1 dBFS
  SINXRON     render qilingan audiodagi nutq boshlanishi vs diktor faylidagi nutq (kross-korrelyatsiya)
  STORYBOARD  sahnalar orasida bo'shliq/ustma-ust tushish, fayllar mavjudligi, takrorlangan rasmlar
              (perseptiv xesh), AI rasm belgisi, iqtibos manbasi, subtitr vaqtlari, o'rinbosar rasmlar
  VIZUAL      har bir sahnadan kadr + diktor matni yozilgan kontakt varaq (vizual-tekshiruv.jpg) —
              "tasvir diktor gapiga mosmi?" degan savolga Claude yoki inson ko'z bilan javob beradi

Natija: <papka>/sifat-hisoboti.md va sifat.json. Xato bo'lsa chiqish kodi 1.

Ishlatish:
  python3 sifat-tekshirish.py VIDEO.mp4 --storyboard loyiha/storyboard.json [--diktor loyiha/ovoz.mp3]
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from _umumiy import REMOTION_DIR, audioni_oqi, json_oqi, json_yoz, probe, tekshir_ffmpeg, vaqt


class Hisobot:
    def __init__(self) -> None:
        self.qatorlar: list[tuple[str, str, str]] = []

    def ok(self, bolim, matn):
        self.qatorlar.append(("✅", bolim, matn))

    def ogoh(self, bolim, matn):
        self.qatorlar.append(("⚠️", bolim, matn))

    def xato(self, bolim, matn):
        self.qatorlar.append(("❌", bolim, matn))

    @property
    def xatolar(self):
        return [q for q in self.qatorlar if q[0] == "❌"]


def ff_stderr(args: list[str]) -> str:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr


# ------------------------------------------------------------------ texnik

def texnik(video: Path, sb: dict | None, h: Hisobot) -> dict:
    info = probe(video)
    v, a = info["video"], info["audio"]
    meta = (sb or {}).get("meta", {})
    eni, boyi, fps = meta.get("eni", 1080), meta.get("boyi", 1920), meta.get("fps", 30)
    B = "Texnik"
    if not v:
        h.xato(B, "video oqimi yo'q")
        return info
    (h.ok if (v["eni"], v["boyi"]) == (eni, boyi) else h.xato)(B, f"o'lcham {v['eni']}×{v['boyi']} (kutilgan {eni}×{boyi}, {'9:16' if boyi > eni else '16:9'})")
    (h.ok if abs(v["fps"] - fps) < 0.01 else h.xato)(B, f"FPS {v['fps']} (kutilgan {fps})")
    (h.ok if v["kodek"] == "h264" else h.xato)(B, f"video kodek {v['kodek']} ({v['profil']})")
    (h.ok if v["pix_fmt"] == "yuv420p" else h.ogoh)(B, f"piksel formati {v['pix_fmt']}")
    if not a:
        h.xato(B, "audio oqimi yo'q")
    else:
        (h.ok if a["kodek"] == "aac" else h.xato)(B, f"audio kodek {a['kodek']}, {a['chastota']} Hz, {a['kanallar']} kanal, {a['bitreyt_kbps']} kbit/s")
    if meta.get("davomiylik"):
        farq = abs(info["davomiylik"] - meta["davomiylik"])
        (h.ok if farq < 0.2 else h.ogoh)(B, f"davomiylik {info['davomiylik']:.2f} s (storyboard {meta['davomiylik']:.2f} s)")
    br = info["bitreyt_kbps"]
    mb_min = info["hajm_mb"] / max(info["davomiylik"] / 60, 0.01)
    (h.ok if 3000 <= br <= 25000 else h.ogoh)(B, f"bitreyt {br} kbit/s, hajm {info['hajm_mb']} MB ({mb_min:.1f} MB/daqiqa)")
    with open(video, "rb") as f:
        bosh = f.read(200000)
    (h.ok if bosh.find(b"moov") != -1 and (bosh.find(b"moov") < bosh.find(b"mdat") or bosh.find(b"mdat") == -1) else h.ogoh)(
        B, "faststart (moov fayl boshida — YouTube/web uchun tez ochiladi)")
    return info


# ------------------------------------------------------------------ ffmpeg detektorlar

def detektorlar(video: Path, dav: float, h: Hisobot) -> dict:
    natija = {}
    e = ff_stderr(["-i", str(video), "-vf", "blackdetect=d=0.25:pix_th=0.08", "-an", "-f", "null", "-"])
    qora = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)]
    qora = [(a, b) for a, b in qora if b < dav - 1.0 and not (a < 0.05 and b < 0.5)]  # bosh/oxirgi so'nish mustasno
    natija["qora"] = qora
    (h.xato if qora else h.ok)("Qora ekran", "topilmadi" if not qora else ", ".join(f"{vaqt(a)}–{vaqt(b)}" for a, b in qora))

    e = ff_stderr(["-i", str(video), "-vf", "freezedetect=n=0.0015:d=2.5", "-an", "-f", "null", "-"])
    bosh = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", e)]
    oxir = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", e)]
    muz = [(a, b) for a, b in zip(bosh, oxir + [dav]) if b < dav - 1.0]
    natija["muzlash"] = muz
    (h.ogoh if muz else h.ok)("Harakat", "2.5 s dan uzun harakatsiz joy yo'q (slayd-shou emas)" if not muz else
                              "harakatsiz joylar: " + ", ".join(f"{vaqt(a)}–{vaqt(b)}" for a, b in muz))

    e = ff_stderr(["-i", str(video), "-af", "silencedetect=n=-45dB:d=2", "-vn", "-f", "null", "-"])
    sb_ = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", e)]
    se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)]
    jim = [(a, b) for a, b in zip(sb_, se + [dav]) if a > 0.5 and b < dav - 1.5]
    natija["jimlik"] = jim
    (h.ogoh if jim else h.ok)("Jimlik", "o'rtada 2 s dan uzun jimlik yo'q" if not jim else ", ".join(f"{vaqt(a)}–{vaqt(b)}" for a, b in jim))

    e = ff_stderr(["-i", str(video), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    t = e[e.rfind("Summary:"):]
    m = re.search(r"I:\s+(-?[\d.]+) LUFS", t)
    pk = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", t)
    lufs = float(m.group(1)) if m else None
    peak = float(pk.group(1)) if pk and pk.group(1) != "-inf" else None
    natija.update(lufs=lufs, true_peak=peak)
    if lufs is not None:
        (h.ok if -16.5 <= lufs <= -12.5 else h.ogoh)("Balandlik", f"{lufs} LUFS (YouTube/Reels maqsadi −14 ±2)")
    if peak is not None:
        (h.ok if peak <= -0.9 else h.ogoh)("Balandlik", f"true peak {peak} dBFS (≤ −1 tavsiya)")
    return natija


# ------------------------------------------------------------------ sinxron

def sinxron(video: Path, diktor: Path, h: Hisobot) -> float | None:
    sr = 1000  # 1 ms
    def konv(f):
        x = audioni_oqi(f, 16000)
        x = np.abs(x[: len(x) // 16 * 16]).reshape(-1, 16).mean(1)  # 1 ms konvert
        return x[: 60 * sr]
    try:
        a, b = konv(diktor), konv(video)
    except subprocess.CalledProcessError:
        h.ogoh("Sinxron", "audio o'qilmadi")
        return None
    n = min(len(a), len(b))
    if n < 2000:
        return None
    a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
    F = np.fft.rfft(a, 2 * n) * np.conj(np.fft.rfft(b, 2 * n))
    c = np.fft.irfft(F)
    lag = int(np.argmax(np.concatenate([c[-500:], c[:501]]))) - 500
    ms = -lag
    (h.ok if abs(ms) <= 45 else h.xato)("Sinxron", f"diktor ovozi videoda {ms:+d} ms siljigan (±45 ms gacha sezilmaydi)")
    return ms


# ------------------------------------------------------------------ storyboard

def dhash(yol: Path) -> int:
    im = Image.open(yol).convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    p = np.asarray(im, dtype=np.int16)
    bits = (p[:, 1:] > p[:, :-1]).flatten()
    return int("".join("1" if x else "0" for x in bits), 2)


def storyboard_tekshir(sb: dict, papka: Path, h: Hisobot) -> None:
    B = "Storyboard"
    s = sb["sahnalar"]
    dav = sb["meta"]["davomiylik"]
    bosh = [x for x in s if x["oxiri"] - x["boshi"] < 0.8]
    (h.ogoh if bosh else h.ok)(B, "barcha sahnalar ≥ 0.8 s" if not bosh else f"juda qisqa sahnalar: {', '.join(x['id'] for x in bosh)}")
    bo = [(s[i]["id"], s[i + 1]["id"]) for i in range(len(s) - 1) if abs(s[i]["oxiri"] - s[i + 1]["boshi"]) > 0.05]
    (h.xato if bo else h.ok)(B, "sahnalar uzluksiz (bo'shliq/ustma-ust yo'q)" if not bo else f"uzilish: {bo}")
    if s and (s[0]["boshi"] > 0.05 or abs(s[-1]["oxiri"] - dav) > 0.1):
        h.xato(B, f"sahnalar butun videoni qoplamaydi (0–{dav})")

    fayllar: list[tuple[str, Path]] = []
    for x in s:
        if x.get("rasm"):
            fayllar.append((x["id"], papka / x["rasm"]))
        for k in x.get("kartochkalar", []):
            fayllar.append((x["id"] + "/karta", papka / k["rasm"]))
        if x["turi"] in ("rasm",) and not x.get("rasm") and not x.get("video"):
            h.xato(B, f"{x['id']}: rasm sahnasida rasm yo'q")
        if x.get("rasm") and x.get("manba") not in ("ai", "rekonstruksiya", "arxiv", "foto", "video", "xarita", "grafika"):
            h.ogoh(B, f"{x['id']}: rasm manbasi ko'rsatilmagan")
        if x["turi"] == "iqtibos" and not (x.get("iqtibos") or {}).get("manba"):
            h.xato(B, f"{x['id']}: iqtibosda manba yo'q (to'qib chiqarish taqiqlanadi)")
    yoq = [f"{i}: {f.name}" for i, f in fayllar if not f.exists()]
    (h.xato if yoq else h.ok)("Fayllar", f"{len(fayllar)} ta rasm fayli mavjud" if not yoq else "yo'q: " + ", ".join(yoq))

    xesh = {}
    takror = []
    orinbosar = []
    for i, f in fayllar:
        if not f.exists():
            continue
        try:
            hs = dhash(f)
        except Exception:  # noqa: BLE001
            continue
        for j, (g, hh) in xesh.items():
            if bin(hs ^ hh).count("1") <= 4:  # bir fayl ikki joyda ham takror hisoblanadi
                takror.append(f"{i} ≈ {j}")
        xesh[i + "|" + f.name] = (f, hs)
        if Image.open(f).info.get("comment") == b"ORINBOSAR":  # rasm-yaratish.py o'rinbosar kartaga belgi qo'yadi
            orinbosar.append(i)
    (h.xato if takror else h.ok)("Takror", "bir xil rasmlar takrorlanmagan" if not takror else "o'xshash rasmlar: " + "; ".join(takror))
    if orinbosar:
        h.ogoh("Rasmlar", f"{len(orinbosar)} ta o'rinbosar ('RASM KERAK') karta bor — yakuniy videodan oldin haqiqiy rasm qo'ying: "
               + ", ".join(orinbosar))

    jj = sb.get("subtitr", {}).get("jumlalar", [])
    xato_vaqt = [j["matn"][:30] for j in jj if j["oxiri"] <= j["boshi"] or j["oxiri"] > dav]
    tartib = all(jj[i]["boshi"] <= jj[i + 1]["boshi"] for i in range(len(jj) - 1))
    (h.ok if not xato_vaqt and tartib else h.xato)("Subtitr", f"{len(jj)} jumla, vaqtlar tartibli va video ichida" if not xato_vaqt and tartib else f"noto'g'ri vaqtlar: {xato_vaqt}")
    if sb["meta"].get("taxminiyVaqt"):
        h.ogoh("Subtitr", "vaqtlar TAXMINIY (diktor ovozi tahlil qilinmagan)")


# ------------------------------------------------------------------ vizual kontakt varaq

def shrift(o):
    for y in ("/usr/share/fonts/opentype/inter/Inter-Bold.otf", REMOTION_DIR / "public/fonts/Inter-Bold.otf"):
        if Path(y).exists():
            return ImageFont.truetype(str(y), o)
    return ImageFont.load_default()


def vizual_varaq(video: Path, sb: dict, chiqish: Path) -> None:
    s = sb["sahnalar"]
    tik = sb["meta"]["boyi"] > sb["meta"]["eni"]
    w = 260 if tik else 420
    hh = int(w * sb["meta"]["boyi"] / sb["meta"]["eni"])
    ustun = 6 if tik else 4
    matn_h = 150
    qator = (len(s) + ustun - 1) // ustun
    varaq = Image.new("RGB", (ustun * w, qator * (hh + matn_h)), (16, 18, 22))
    d = ImageDraw.Draw(varaq)
    f1, f2 = shrift(17), shrift(14)
    for i, x in enumerate(s):
        t = x["boshi"] + min(1.6, (x["oxiri"] - x["boshi"]) * 0.6)
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                            "-vf", f"scale={w}:{hh}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        if len(r.stdout) == w * hh * 3:
            im = Image.frombytes("RGB", (w, hh), r.stdout)
            varaq.paste(im, ((i % ustun) * w, (i // ustun) * (hh + matn_h)))
        x0, y0 = (i % ustun) * w + 6, (i // ustun) * (hh + matn_h) + hh + 4
        d.text((x0, y0), f"{x['id']} {vaqt(x['boshi'])} [{x['turi']}]", font=f1, fill=(255, 210, 90))
        d.multiline_text((x0, y0 + 22), textwrap.fill(x.get("matn") or "—", 34 if tik else 56)[:260], font=f2, fill=(225, 225, 225))
    varaq.save(chiqish, quality=85)


# ------------------------------------------------------------------ asosiy

def main() -> None:
    p = argparse.ArgumentParser(description="Video sifat nazorati")
    p.add_argument("video", type=Path)
    p.add_argument("--storyboard", type=Path)
    p.add_argument("--diktor", type=Path, help="asl diktor fayli (sinxronni tekshirish uchun)")
    p.add_argument("--chiqish", type=Path, default=None, help="hisobot papkasi (standart: storyboard papkasi)")
    a = p.parse_args()

    tekshir_ffmpeg()
    h = Hisobot()
    sb = json_oqi(a.storyboard) if a.storyboard else None
    papka = a.storyboard.parent if a.storyboard else a.video.parent
    chiq = a.chiqish or papka
    info = texnik(a.video, sb, h)
    det = detektorlar(a.video, info["davomiylik"], h)
    ms = None
    diktor = a.diktor
    if not diktor and sb and sb.get("audio", {}).get("diktor"):
        diktor = papka / sb["audio"]["diktor"]
    if diktor and diktor.exists():
        ms = sinxron(a.video, diktor, h)
    if sb:
        storyboard_tekshir(sb, papka, h)
        vizual_varaq(a.video, sb, chiq / "vizual-tekshiruv.jpg")
        h.ok("Vizual", f"kontakt varaq: {chiq / 'vizual-tekshiruv.jpg'} — har bir kadr diktor matniga mosligini ko'z bilan tekshiring")

    q = [f"# Sifat hisoboti: `{a.video.name}`", "", "| Holat | Bo'lim | Natija |", "|---|---|---|"]
    q += [f"| {i} | {b} | {m} |" for i, b, m in h.qatorlar]
    xulosa = "❌ XATOLAR BOR — tuzatib qayta render qiling" if h.xatolar else "✅ Video texnik talablarga javob beradi"
    q += ["", f"**Xulosa:** {xulosa}", "",
          "## Qo'lda (vizual) tekshiruv ro'yxati", "",
          "- [ ] Har bir tasvir diktor aytayotgan gapga mosmi? (`vizual-tekshiruv.jpg`)",
          "- [ ] Tarixiy davr, kiyim, me'morchilik to'g'rimi? Anaxronizm yo'qmi?",
          "- [ ] AI tasvirlar 'AI TASVIR' belgisi bilan ko'rsatilganmi?",
          "- [ ] Bir personaj qayta ko'ringanda tashqi ko'rinishi bir xilmi?",
          "- [ ] Subtitrlar o'qiladigan, ekrandan chiqmaydimi?", ""]
    chiq.mkdir(parents=True, exist_ok=True)
    (chiq / "sifat-hisoboti.md").write_text("\n".join(q), encoding="utf-8")
    json_yoz(chiq / "sifat.json", {"qatorlar": h.qatorlar, "detektor": det, "sinxron_ms": ms, "xato_soni": len(h.xatolar)})
    for i, b, m in h.qatorlar:
        print(f"{i} {b}: {m}")
    print(f"\n{xulosa}\nHisobot: {chiq / 'sifat-hisoboti.md'}")
    sys.exit(1 if h.xatolar else 0)


if __name__ == "__main__":
    main()
