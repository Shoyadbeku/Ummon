#!/usr/bin/env python3
"""ovoz-yaratish.py — QORALAMA (sinov) diktor ovozini yaratadi. Ixtiyoriy.

Yakuniy videoda foydalanuvchining ASL diktor ovozi ishlatiladi. Bu skript faqat ovoz yozilmasdan oldin
montaj ritmini sinash uchun.

Provayderlar:
  edge     — Microsoft Edge onlayn TTS (bepul, kalitsiz; `pip install edge-tts`). O'zbek ovozlari:
             uz-UZ-SardorNeural (erkak), uz-UZ-MadinaNeural (ayol). Matn Microsoft serveriga yuboriladi.
  espeak   — lokal espeak-ng (oflayn, robotik ovoz; `apt install espeak-ng`).

Ishlatish:
  python3 ovoz-yaratish.py loyihalar/ipak-yoli/diktor-matni.txt loyihalar/ipak-yoli/ovoz.mp3 --ovoz uz-UZ-SardorNeural
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def edge(matn: str, chiqish: Path, ovoz: str, tezlik: str) -> None:
    try:
        import certifi  # noqa: F401
        ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
        if ca and Path(ca).exists():
            # Proksi/korporativ tarmoqlarda edge-tts certifi to'plamini ishlatadi — uni muhitdagi CA ga yo'naltiramiz
            import certifi as _c
            _c.where = lambda: ca  # type: ignore[assignment]
        import asyncio

        import edge_tts
    except ImportError:
        sys.exit("edge-tts o'rnatilmagan: pip install edge-tts")

    async def ish():
        await edge_tts.Communicate(matn, ovoz, rate=tezlik).save(str(chiqish))
    asyncio.run(ish())


def espeak(matn: str, chiqish: Path) -> None:
    if not shutil.which("espeak-ng"):
        sys.exit("espeak-ng topilmadi: sudo apt install espeak-ng")
    wav = chiqish.with_suffix(".wav")
    subprocess.run(["espeak-ng", "-v", "uz", "-s", "150", "-w", str(wav), matn], check=True)
    if chiqish.suffix != ".wav":
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), str(chiqish)], check=True)


def main() -> None:
    p = argparse.ArgumentParser(description="Qoralama diktor ovozi (TTS)")
    p.add_argument("matn", type=Path)
    p.add_argument("chiqish", type=Path)
    p.add_argument("--provayder", choices=["edge", "espeak"], default="edge")
    p.add_argument("--ovoz", default="uz-UZ-SardorNeural")
    p.add_argument("--tezlik", default="+0%", help="masalan +8%% yoki -5%%")
    a = p.parse_args()
    matn = " ".join(q.strip() for q in a.matn.read_text(encoding="utf-8").splitlines() if q.strip())
    a.chiqish.parent.mkdir(parents=True, exist_ok=True)
    (edge(matn, a.chiqish, a.ovoz, a.tezlik) if a.provayder == "edge" else espeak(matn, a.chiqish))
    print(f"Qoralama ovoz: {a.chiqish}  (yakuniy videoda asl diktor ovozini ishlating)")


if __name__ == "__main__":
    main()
