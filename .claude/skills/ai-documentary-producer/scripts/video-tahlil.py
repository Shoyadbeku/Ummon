#!/usr/bin/env python3
"""video-tahlil.py — namunaviy (yoki tayyor) videoni chuqur texnik va vizual tahlil qiladi.

Nimalarni o'lchaydi:
  * texnik parametrlar (o'lcham, FPS, kodek, bitreyt, audio);
  * sahna almashinuvlari (keskin kesimlar) va kadrlar almashish tezligi;
  * kamera harakati: chapga/o'ngga/tepaga/pastga panorama, yaqinlashish (zoom in)
    va uzoqlashish (zoom out) — fazaviy korrelyatsiya orqali har bir kadr juftligida;
  * "shot"larga ajratish (kesim yoki harakat turi o'zgargan joylar);
  * ranglar palitrasi, yorug'lik, to'yinganlik, kontrast;
  * subtitr/matn joylashgan hudud (oq, kontrastli piksellar zichligi);
  * harakat energiyasi (tomoshabinni ushlab turish ritmi).

Natija: <chiqish>/tahlil.json va <chiqish>/tahlil.md (o'zbekcha hisobot).

Ishlatish:
  python3 video-tahlil.py VIDEO.mp4 --chiqish tahlil/
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image

from _umumiy import (hex_rang, json_yoz, kadrlarni_oqi, kmeans_ranglar, probe,
                     tekshir_ffmpeg, vaqt)


# ---------------------------------------------------------------- harakat

def _hann(h: int, w: int) -> np.ndarray:
    return np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)


def faza_korrelyatsiya(a: np.ndarray, b: np.ndarray, oyna: np.ndarray) -> tuple[float, float, float]:
    """a -> b siljishini (dx, dy) va ishonch (cho'qqi balandligi)ni qaytaradi."""
    fa = np.fft.fft2((a - a.mean()) * oyna)
    fb = np.fft.fft2((b - b.mean()) * oyna)
    r = fb * np.conj(fa)
    r /= np.abs(r) + 1e-6
    c = np.fft.ifft2(r).real
    iy, ix = np.unravel_index(np.argmax(c), c.shape)
    h, w = c.shape
    # sub-piksel aniqlik (parabola)
    def sub(v_m, v_0, v_p):
        d = v_m - 2 * v_0 + v_p
        return 0.0 if abs(d) < 1e-9 else 0.5 * (v_m - v_p) / d
    dy = iy + sub(c[(iy - 1) % h, ix], c[iy, ix], c[(iy + 1) % h, ix])
    dx = ix + sub(c[iy, (ix - 1) % w], c[iy, ix], c[iy, (ix + 1) % w])
    if dy > h / 2:
        dy -= h
    if dx > w / 2:
        dx -= w
    return float(dx), float(dy), float(c.max())


def _masshtabla(img: np.ndarray, s: float) -> np.ndarray:
    """Kadr markazidan s marta kattalashtiradi (s>1 — yaqinlashish)."""
    h, w = img.shape
    if abs(s - 1) < 1e-6:
        return img
    cw, ch = w / s, h / s
    x0, y0 = (w - cw) / 2, (h - ch) / 2
    im = Image.fromarray(img.astype(np.float32), mode="F")
    im = im.transform((w, h), Image.Transform.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.Resampling.BILINEAR)
    return np.asarray(im, dtype=np.float32)


MASSHTABLAR = [0.94, 0.96, 0.975, 0.985, 0.993, 1.0, 1.007, 1.015, 1.025, 1.04, 1.06]


def kamera_harakati(a: np.ndarray, b: np.ndarray, oyna: np.ndarray) -> dict:
    """Ikki kadr orasidagi eng mos masshtab va siljishni topadi."""
    a = a.astype(np.float32)
    b = b.astype(np.float32)
    eng = None
    for s in MASSHTABLAR:
        dx, dy, q = faza_korrelyatsiya(_masshtabla(a, s), b, oyna)
        if eng is None or q > eng[3]:
            eng = (s, dx, dy, q)
    s, dx, dy, q = eng
    return {"zoom": s, "dx": dx, "dy": dy, "ishonch": q}


# ---------------------------------------------------------------- kesimlar

def kesimlarni_top(kadrlar: np.ndarray, fps: float, min_oraliq: float = 0.25) -> tuple[list[float], np.ndarray]:
    f = kadrlar.astype(np.float32)
    farq = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    # gistogramma farqi
    hist = np.stack([np.histogram(x, bins=32, range=(0, 255))[0] for x in kadrlar]).astype(np.float32)
    hist /= hist.sum(1, keepdims=True)
    hfarq = 0.5 * np.abs(np.diff(hist, axis=0)).sum(1)
    ball = farq / (np.median(farq) + 1e-6) * 0.5 + hfarq / (np.median(hfarq) + 1e-6) * 0.5
    med = np.median(ball)
    mad = np.median(np.abs(ball - med)) + 1e-6
    chegara = max(med + 6 * mad, 3.0)
    kesim = []
    for i, v in enumerate(ball):
        if v > chegara and (i == 0 or v >= ball[max(0, i - 1)]) and (i + 1 >= len(ball) or v >= ball[i + 1]):
            t = (i + 1) / fps
            if not kesim or t - kesim[-1] >= min_oraliq:
                kesim.append(round(t, 2))
    return kesim, farq


def harakat_turi(zoom_s: float, vx: float, vy: float) -> str:
    """zoom_s — soniyasiga masshtab o'zgarishi (%), vx/vy — kadr enining %/s."""
    turlar = []
    if zoom_s > 2.0:
        turlar.append("yaqinlashish (zoom in)")
    elif zoom_s < -2.0:
        turlar.append("uzoqlashish (zoom out)")
    if abs(vx) > 4 or abs(vy) > 4:
        if abs(vx) >= abs(vy):
            turlar.append("o'ngga panorama" if vx < 0 else "chapga panorama")
        else:
            turlar.append("pastga panorama" if vy < 0 else "tepaga panorama")
    return " + ".join(turlar) if turlar else "statik / sekin dreyf"


# ---------------------------------------------------------------- asosiy

def tahlil(video: Path, chiqish: Path, fps_tahlil: float = 10.0) -> dict:
    tekshir_ffmpeg()
    info = probe(video)
    v = info["video"]
    print(f"[1/5] Texnik ma'lumot: {v['eni']}x{v['boyi']} @ {v['fps']} fps, {info['davomiylik']:.2f} s")

    kul, H, W = kadrlarni_oqi(video, fps_tahlil, 160, kulrang=True)
    print(f"[2/5] {len(kul)} ta kadr o'qildi ({fps_tahlil} fps, {W}x{H})")
    kesimlar, farq = kesimlarni_top(kul, fps_tahlil)

    # Kamera harakati — markaziy qism (subtitr va chetlardan xoli)
    y0, y1 = int(H * 0.08), int(H * 0.62)
    x0, x1 = int(W * 0.06), int(W * 0.94)
    oyna = _hann(y1 - y0, x1 - x0)
    harakat = []
    kesim_idx = {int(round(t * fps_tahlil)) for t in kesimlar}
    for i in range(len(kul) - 1):
        if (i + 1) in kesim_idx:
            harakat.append(None)
            continue
        m = kamera_harakati(kul[i, y0:y1, x0:x1], kul[i + 1, y0:y1, x0:x1], oyna)
        harakat.append(m)
    print("[3/5] Kamera harakati hisoblandi")

    # Soniyalik xulosa
    soniyalar = []
    dav = info["davomiylik"]
    for sek in range(int(np.ceil(dav))):
        q = [h for h in harakat[int(sek * fps_tahlil): int((sek + 1) * fps_tahlil)] if h and h["ishonch"] > 0.04]
        if not q:
            soniyalar.append({"t": sek, "turi": "kesim/aniqlanmadi"})
            continue
        z = float(np.median([np.log(h["zoom"]) for h in q])) * fps_tahlil * 100
        vx = float(np.median([h["dx"] for h in q])) * fps_tahlil / (x1 - x0) * 100
        vy = float(np.median([h["dy"] for h in q])) * fps_tahlil / (y1 - y0) * 100
        soniyalar.append({
            "t": sek, "zoom_foiz_s": round(z, 2), "vx_foiz_s": round(vx, 2), "vy_foiz_s": round(vy, 2),
            "turi": harakat_turi(z, vx, vy),
        })

    # Shotlar: kesimlar + harakat turi o'zgarishi
    shotlar = []
    chegaralar = [0.0] + kesimlar + [dav]
    for a, b in zip(chegaralar[:-1], chegaralar[1:]):
        if b - a < 0.05:
            continue
        ichki = [s for s in soniyalar if a <= s["t"] < b and "zoom_foiz_s" in s]
        turlar = [s["turi"] for s in ichki]
        asosiy = max(set(turlar), key=turlar.count) if turlar else "aniqlanmadi"
        shotlar.append({"boshi": round(a, 2), "oxiri": round(b, 2), "davomiylik": round(b - a, 2),
                        "asosiy_harakat": asosiy})

    # Ranglar
    rgb, Hc, Wc = kadrlarni_oqi(video, 2, 96, kulrang=False)
    palitra = kmeans_ranglar(rgb, k=8)
    f = rgb.astype(np.float32) / 255
    mx, mn = f.max(-1), f.min(-1)
    toy = np.where(mx > 0, (mx - mn) / (mx + 1e-6), 0)
    yorug = 0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2]
    print("[4/5] Ranglar tahlil qilindi")

    # Subtitr hududi: oq (yuqori V, past S) piksellar vertikal taqsimoti
    oq = (mx > 0.9) & (toy < 0.12)
    qator = oq.mean(axis=(0, 2))
    qator_s = np.convolve(qator, np.ones(5) / 5, mode="same")
    cho = int(np.argmax(qator_s[int(Hc * 0.2):])) + int(Hc * 0.2)
    subtitr_y = round(cho / Hc * 100, 1)

    # Ritm
    shot_dav = [s["davomiylik"] for s in shotlar]
    harakat_energiya = float(np.mean(farq)) if len(farq) else 0.0
    harakatli = [s for s in soniyalar if "zoom_foiz_s" in s and s["turi"] != "statik / sekin dreyf"]

    natija = {
        "texnik": info,
        "format": "vertikal 9:16" if v["boyi"] > v["eni"] else ("kvadrat" if v["boyi"] == v["eni"] else "gorizontal 16:9"),
        "kesimlar_soni": len(kesimlar),
        "kesimlar": kesimlar,
        "shotlar": shotlar,
        "ortacha_shot_s": round(float(np.mean(shot_dav)), 2) if shot_dav else None,
        "soniyalik_harakat": soniyalar,
        "harakatli_soniyalar_ulushi": round(len(harakatli) / max(1, len(soniyalar)), 2),
        "palitra": [{"hex": hex_rang(c), "ulush": round(u, 3)} for c, u in palitra],
        "yorugik_ortacha": round(float(yorug.mean()), 3),
        "kontrast_std": round(float(yorug.std()), 3),
        "toyinganlik_ortacha": round(float(toy.mean()), 3),
        "subtitr_vertikal_joyi_foiz": subtitr_y,
        "harakat_energiyasi": round(harakat_energiya, 2),
    }
    chiqish.mkdir(parents=True, exist_ok=True)
    json_yoz(chiqish / "tahlil.json", natija)
    (chiqish / "tahlil.md").write_text(hisobot(natija), encoding="utf-8")
    print(f"[5/5] Hisobot: {chiqish / 'tahlil.md'}")
    return natija


def hisobot(n: dict) -> str:
    t = n["texnik"]
    v, a = t["video"], t["audio"] or {}
    q = [
        f"# Video tahlili: `{Path(t['fayl']).name}`", "",
        "## Texnik parametrlar", "",
        f"- Davomiylik: **{t['davomiylik']:.2f} s**, hajm {t['hajm_mb']} MB, bitreyt {t['bitreyt_kbps']} kbit/s",
        f"- Video: {v['kodek']} ({v['profil']}), **{v['eni']}×{v['boyi']}** ({n['format']}), {v['fps']} FPS, {v['pix_fmt']}",
        f"- Audio: {a.get('kodek')} ({a.get('profil')}), {a.get('chastota')} Hz, {a.get('kanallar')} kanal, {a.get('bitreyt_kbps')} kbit/s",
        "",
        "## Montaj ritmi", "",
        f"- Keskin kesimlar soni: **{n['kesimlar_soni']}** → {', '.join(vaqt(x) for x in n['kesimlar']) or '—'}",
        f"- O'rtacha shot uzunligi: **{n['ortacha_shot_s']} s**",
        f"- Kamera harakatlanayotgan soniyalar ulushi: **{int(n['harakatli_soniyalar_ulushi'] * 100)}%**",
        f"- Harakat energiyasi (kadrlararo o'rtacha farq): {n['harakat_energiyasi']}",
        "",
        "## Shotlar", "",
        "| # | Vaqt | Davomiylik | Asosiy kamera harakati |",
        "|---|------|-----------|------------------------|",
    ]
    for i, s in enumerate(n["shotlar"], 1):
        q.append(f"| {i} | {vaqt(s['boshi'])}–{vaqt(s['oxiri'])} | {s['davomiylik']} s | {s['asosiy_harakat']} |")
    q += ["", "## Soniyalik kamera harakati", "",
          "| s | zoom %/s | x %/s | y %/s | turi |", "|---|---|---|---|---|"]
    for s in n["soniyalik_harakat"]:
        if "zoom_foiz_s" in s:
            q.append(f"| {s['t']} | {s['zoom_foiz_s']} | {s['vx_foiz_s']} | {s['vy_foiz_s']} | {s['turi']} |")
        else:
            q.append(f"| {s['t']} | — | — | — | {s['turi']} |")
    q += ["", "## Ranglar va yorug'lik", "",
          f"- O'rtacha yorug'lik: {n['yorugik_ortacha']} (0–1), kontrast (std): {n['kontrast_std']}, to'yinganlik: {n['toyinganlik_ortacha']}",
          "- Dominant palitra:", ""]
    for p in n["palitra"]:
        q.append(f"  - `{p['hex']}` — {p['ulush'] * 100:.1f}%")
    q += ["", "## Matn/subtitr", "",
          f"- Oq kontrastli matn eng ko'p uchraydigan balandlik: kadr balandligining **{n['subtitr_vertikal_joyi_foiz']}%** qismida (tepadan).",
          "", "_Izoh: x musbat — kontent o'ngga siljigan, ya'ni kamera chapga harakatlangan._", ""]
    return "\n".join(q)


def main() -> None:
    p = argparse.ArgumentParser(description="Videoni texnik va vizual tahlil qilish")
    p.add_argument("video", type=Path)
    p.add_argument("--chiqish", type=Path, default=Path("tahlil"))
    p.add_argument("--fps", type=float, default=10.0, help="tahlil chastotasi (kadr/s)")
    a = p.parse_args()
    tahlil(a.video, a.chiqish, a.fps)


if __name__ == "__main__":
    main()
