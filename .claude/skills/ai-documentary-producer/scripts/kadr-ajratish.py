#!/usr/bin/env python3
"""kadr-ajratish.py — videodan muhim kadrlarni ajratib oladi va kontakt varag'i yasaydi.

Muhim kadr qanday tanlanadi:
  1. har bir keskin kesimdan keyingi birinchi barqaror kadr;
  2. vizual o'zgarish to'plangan joylar (kadrlararo farq yig'indisi chegaradan oshganda);
  3. xohlasangiz, har N soniyada bittadan (--oraliq).

Natija:
  <chiqish>/kadr_0001_00m03.4s.png ...
  <chiqish>/kadrlar.json        (vaqt va sabab bilan ro'yxat)
  <chiqish>/kontakt-varaq.jpg   (vaqt yozuvlari bilan setka)

Ishlatish:
  python3 kadr-ajratish.py VIDEO.mp4 --chiqish kadrlar/ [--oraliq 2] [--maks 40]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from _umumiy import json_yoz, kadrlarni_oqi, probe, tekshir_ffmpeg


def shrift(olcham: int) -> ImageFont.ImageFont:
    for yol in ("/usr/share/fonts/opentype/inter/Inter-Bold.otf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(yol).exists():
            return ImageFont.truetype(yol, olcham)
    return ImageFont.load_default()


def muhim_vaqtlar(video: Path, oraliq: float | None, maks: int) -> list[tuple[float, str]]:
    fps = 10.0
    kul, _, _ = kadrlarni_oqi(video, fps, 128, kulrang=True)
    f = kul.astype(np.float32)
    farq = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    dav = len(kul) / fps
    med = float(np.median(farq)) + 1e-6
    vaqtlar: list[tuple[float, str]] = [(0.3, "boshlanish")]

    # 1) keskin kesimlar
    for i, v in enumerate(farq):
        if v > max(6 * med, 25):
            vaqtlar.append(((i + 1) / fps + 0.2, "kesimdan keyin"))

    # 2) to'plangan vizual o'zgarish
    jami_farq = farq.sum()
    qadam = jami_farq / max(8, maks // 2)
    yig = 0.0
    for i, v in enumerate(farq):
        yig += v
        if yig >= qadam:
            vaqtlar.append(((i + 1) / fps, "vizual o'zgarish"))
            yig = 0.0

    # 3) muntazam oraliq
    if oraliq:
        t = oraliq
        while t < dav:
            vaqtlar.append((t, f"har {oraliq} s"))
            t += oraliq

    vaqtlar.append((max(0.0, dav - 0.4), "yakun"))
    vaqtlar.sort()
    natija: list[tuple[float, str]] = []
    for t, s in vaqtlar:
        if not natija or t - natija[-1][0] >= 0.6:
            natija.append((round(min(t, dav - 0.1), 2), s))
    if len(natija) > maks:
        idx = np.linspace(0, len(natija) - 1, maks).round().astype(int)
        natija = [natija[i] for i in sorted(set(idx))]
    return natija


def kadr_saqla(video: Path, t: float, yol: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video),
                    "-frames:v", "1", str(yol)], check=True)


def kontakt_varaq(rasmlar: list[tuple[Path, float, str]], chiqish: Path, ustun: int = 6) -> None:
    if not rasmlar:
        return
    namuna = Image.open(rasmlar[0][0])
    w = 300
    h = int(namuna.height * w / namuna.width)
    qator = (len(rasmlar) + ustun - 1) // ustun
    varaq = Image.new("RGB", (ustun * w, qator * (h + 28)), (18, 18, 22))
    d = ImageDraw.Draw(varaq)
    f = shrift(16)
    for i, (yol, t, sabab) in enumerate(rasmlar):
        im = Image.open(yol).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
        x, y = (i % ustun) * w, (i // ustun) * (h + 28)
        varaq.paste(im, (x, y))
        m, s = divmod(t, 60)
        d.text((x + 6, y + h + 5), f"{int(m):02d}:{s:04.1f}  {sabab}", fill=(235, 235, 235), font=f)
    varaq.save(chiqish, quality=88)


def main() -> None:
    p = argparse.ArgumentParser(description="Videodan muhim kadrlarni ajratish")
    p.add_argument("video", type=Path)
    p.add_argument("--chiqish", type=Path, default=Path("kadrlar"))
    p.add_argument("--oraliq", type=float, default=None, help="har N soniyada qo'shimcha kadr")
    p.add_argument("--maks", type=int, default=36)
    a = p.parse_args()

    tekshir_ffmpeg()
    probe(a.video)
    a.chiqish.mkdir(parents=True, exist_ok=True)
    vaqtlar = muhim_vaqtlar(a.video, a.oraliq, a.maks)
    rasmlar = []
    for i, (t, sabab) in enumerate(vaqtlar, 1):
        m, s = divmod(t, 60)
        yol = a.chiqish / f"kadr_{i:04d}_{int(m):02d}m{s:04.1f}s.png"
        kadr_saqla(a.video, t, yol)
        rasmlar.append((yol, t, sabab))
        print(f"  {yol.name}  ({sabab})")
    kontakt_varaq(rasmlar, a.chiqish / "kontakt-varaq.jpg")
    json_yoz(a.chiqish / "kadrlar.json",
             [{"fayl": r[0].name, "vaqt": r[1], "sabab": r[2]} for r in rasmlar])
    print(f"Jami {len(rasmlar)} ta kadr. Kontakt varaq: {a.chiqish / 'kontakt-varaq.jpg'}")


if __name__ == "__main__":
    main()
