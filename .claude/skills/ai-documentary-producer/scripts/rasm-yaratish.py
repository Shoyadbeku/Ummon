#!/usr/bin/env python3
"""rasm-yaratish.py — rasm-promptlari.json dagi promptlar bo'yicha sahna rasmlarini tayyorlaydi.

Provayderlar (hech biri majburiy emas):
  pollinations — bepul, API kalitsiz (https://pollinations.ai, uchinchi tomon xizmati; promptlar ularga yuboriladi)
  hf           — Hugging Face Inference API (HF_TOKEN muhit o'zgaruvchisi kerak; bepul kvota mavjud)
  orinbosar    — lokal, internet kerak emas: prompt matni yozilgan "RASM KERAK" kartasi
                 (sinov renderi uchun; yakuniy videoda haqiqiy rasm bilan almashtiring)

Mavjud rasmlar QAYTA YARATILMAYDI (foydalanuvchi o'z rasmini qo'ygan bo'lsa, u saqlanadi).
Barcha rasmlar 16:9 (yoki 9:16) o'lchamga "cover" usulida keltiriladi va JPEG q=92 saqlanadi.

Ishlatish:
  python3 rasm-yaratish.py loyihalar/ipak-yoli/ --provayder pollinations
  python3 rasm-yaratish.py loyihalar/ipak-yoli/ --provayder orinbosar
  python3 rasm-yaratish.py loyihalar/ipak-yoli/ --faqat s03,s05_k1 --qayta
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import ssl
import sys
import textwrap
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from _umumiy import json_oqi


def _ctx() -> ssl.SSLContext:
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    return ssl.create_default_context(cafile=ca) if ca and Path(ca).exists() else ssl.create_default_context()


def shrift(o: int, qalin=True):
    for y in (f"/usr/share/fonts/opentype/inter/Inter-{'Bold' if qalin else 'Medium'}.otf",
              Path(__file__).resolve().parent.parent / "remotion/public/fonts" / f"Inter-{'Bold' if qalin else 'Medium'}.otf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(y).exists():
            return ImageFont.truetype(str(y), o)
    return ImageFont.load_default()


def moslash(im: Image.Image, eni: int, boyi: int) -> Image.Image:
    im = im.convert("RGB")
    k = max(eni / im.width, boyi / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.Resampling.LANCZOS)
    x, y = (im.width - eni) // 2, (im.height - boyi) // 2
    return im.crop((x, y, x + eni, y + boyi))


def urug(p: dict) -> int:
    return int(hashlib.sha1(p["id"].encode()).hexdigest()[:6], 16)


def pollinations(p: dict) -> Image.Image:
    # Pollinations o'lchami cheklangan bo'lishi mumkin — 1280x720 (yoki 720x1280) so'rab, keyin kattalashtiramiz
    tik = p["boyi"] > p["eni"]
    w, h = (720, 1280) if tik else (1280, 720)
    q = urllib.parse.quote(p["prompt"][:1500])
    url = (f"https://image.pollinations.ai/prompt/{q}?width={w}&height={h}&nologo=true&seed={urug(p)}"
           f"&negative={urllib.parse.quote(p.get('salbiy', '')[:400])}")
    req = urllib.request.Request(url, headers={"User-Agent": "ai-documentary-producer/1.0"})
    with urllib.request.urlopen(req, timeout=180, context=_ctx()) as r:
        im = Image.open(io.BytesIO(r.read()))
    # Xizmat ba'zan pastki o'ng burchakka kichik belgi qo'yadi — pastki 6% kesiladi (moslash() keyin kattalashtiradi)
    return im.crop((0, 0, im.width, int(im.height * 0.94)))


def huggingface(p: dict, model: str) -> Image.Image:
    token = os.environ.get("HF_TOKEN")
    if not token:
        raise RuntimeError("HF_TOKEN muhit o'zgaruvchisi o'rnatilmagan")
    body = json.dumps({"inputs": p["prompt"], "parameters": {"negative_prompt": p.get("salbiy", ""),
                                                              "width": 1344 if p["eni"] > p["boyi"] else 768,
                                                              "height": 768 if p["eni"] > p["boyi"] else 1344}}).encode()
    req = urllib.request.Request(f"https://router.huggingface.co/hf-inference/models/{model}", data=body,
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300, context=_ctx()) as r:
        return Image.open(io.BytesIO(r.read()))


def orinbosar(p: dict) -> Image.Image:
    """Lokal o'rinbosar: gradient fon + sahna ID + prompt matni. Aniq 'RASM KERAK' deb belgilanadi."""
    eni, boyi = p["eni"], p["boyi"]
    h = urug(p)
    r1 = ((h >> 16) & 0x5F) + 20, ((h >> 8) & 0x5F) + 30, (h & 0x5F) + 50
    im = Image.new("RGB", (eni, boyi), r1)
    d = ImageDraw.Draw(im)
    for y in range(boyi):
        k = y / boyi
        d.line([(0, y), (eni, y)], fill=(int(r1[0] * (1 - k) + 8 * k), int(r1[1] * (1 - k) + 12 * k), int(r1[2] * (1 - k) + 20 * k)))
    # dekorativ doiralar (harakat sezilishi uchun tekstura)
    for i in range(14):
        x = (h * (i + 3) * 7919) % eni
        y = (h * (i + 5) * 104729) % boyi
        rr = 60 + (h * (i + 1)) % 240
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 255, 255, 40), width=2)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    d = ImageDraw.Draw(im)
    m = eni / 1920 if eni > boyi else boyi / 1920
    d.rounded_rectangle([60 * m, 60 * m, 520 * m, 130 * m], radius=12 * m, fill=(220, 60, 60))
    d.text((84 * m, 74 * m), "RASM KERAK", font=shrift(int(40 * m)), fill="white")
    d.text((60 * m, 160 * m), f"{p['id']}  →  {p['fayl']}", font=shrift(int(44 * m)), fill=(255, 220, 120))
    matn = textwrap.fill(p["prompt"], width=70 if eni > boyi else 38)
    d.multiline_text((60 * m, 250 * m), matn, font=shrift(int(30 * m), False), fill=(235, 240, 245), spacing=int(10 * m))
    if p.get("diktor"):
        d.multiline_text((60 * m, boyi - 200 * m), textwrap.fill("Diktor: " + p["diktor"], 90 if eni > boyi else 45)[:400],
                         font=shrift(int(26 * m), False), fill=(180, 200, 210), spacing=int(8 * m))
    return im


def main() -> None:
    a = argparse.ArgumentParser(description="Sahna rasmlarini yaratish")
    a.add_argument("papka", type=Path)
    a.add_argument("--provayder", choices=["pollinations", "hf", "orinbosar"], default="orinbosar")
    a.add_argument("--hf-model", default="black-forest-labs/FLUX.1-schnell")
    a.add_argument("--faqat", default="", help="vergul bilan ajratilgan ID lar")
    a.add_argument("--qayta", action="store_true", help="mavjud rasmlarni ham qayta yaratish")
    a.add_argument("--zaxira", default="orinbosar", choices=["orinbosar", "yoq"], help="xato bo'lsa nima qilish")
    x = a.parse_args()

    ro = json_oqi(x.papka / "rasm-promptlari.json")
    # O'rinbosar qo'yilgan rasmlar ro'yxati: keyingi safar haqiqiy provayder bilan avtomatik qayta yaratiladi
    belgi = x.papka / "rasmlar" / ".orinbosarlar.json"
    orinbosarlar = set(json.loads(belgi.read_text())) if belgi.exists() else set()
    faqat = {s.strip() for s in x.faqat.split(",") if s.strip()}
    holat = {"yaratildi": 0, "mavjud": 0, "orinbosar": 0, "xato": 0}
    for p in ro:
        if faqat and p["id"] not in faqat:
            continue
        yol = x.papka / p["fayl"]
        qayta_kerak = p["id"] in orinbosarlar and x.provayder != "orinbosar"
        if yol.exists() and not x.qayta and not qayta_kerak:
            holat["mavjud"] += 1
            continue
        yol.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        try:
            if x.provayder == "pollinations":
                im = None
                for urinish in range(3):
                    try:
                        im = pollinations(p)
                        break
                    except Exception as e:  # noqa: BLE001
                        if urinish == 2:
                            raise
                        print(f"  … {p['id']}: qayta urinish ({e})")
                        time.sleep(4 * (urinish + 1))
            elif x.provayder == "hf":
                im = huggingface(p, x.hf_model)
            else:
                im = orinbosar(p)
            moslash(im, p["eni"], p["boyi"]).save(yol, quality=92, **({"comment": b"ORINBOSAR"} if x.provayder == "orinbosar" else {}))
            if x.provayder == "orinbosar":
                orinbosarlar.add(p["id"])
            else:
                orinbosarlar.discard(p["id"])
            holat["orinbosar" if x.provayder == "orinbosar" else "yaratildi"] += 1
            print(f"  ✓ {p['id']} -> {p['fayl']} ({time.time() - t0:.1f} s)")
        except Exception as e:  # noqa: BLE001
            holat["xato"] += 1
            print(f"  ✗ {p['id']}: {e}")
            if x.zaxira == "orinbosar":
                moslash(orinbosar(p), p["eni"], p["boyi"]).save(yol, quality=92, comment=b"ORINBOSAR")
                orinbosarlar.add(p["id"])
                holat["orinbosar"] += 1
                print(f"    → o'rinbosar karta qo'yildi: {p['fayl']}")
    belgi.parent.mkdir(parents=True, exist_ok=True)
    belgi.write_text(json.dumps(sorted(orinbosarlar)))
    print("Natija:", ", ".join(f"{k}: {v}" for k, v in holat.items()))


if __name__ == "__main__":
    main()
