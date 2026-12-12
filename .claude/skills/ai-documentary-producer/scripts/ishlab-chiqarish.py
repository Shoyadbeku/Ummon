#!/usr/bin/env python3
"""ishlab-chiqarish.py — butun video ishlab chiqarish jarayonini boshqaradi (orkestrator).

Buyruqlar:
  yangi    <papka>                 shablonlar bilan yangi loyiha papkasini yaratadi
  tekshir  <papka>                 kirish materiallarini tekshiradi (ovoz, rasmlar, reja, vositalar)
  tayyorla <papka> [--rasm P]      audio tahlil → storyboard → rasmlar → xarita plitkalari → SFX/musiqa
  render   <papka> [--qoralama]    Remotion render → faststart → sifat nazorati
  hammasi  <papka> [...]           tayyorla + render

Loyiha papkasi tuzilishi:
  sahna-rejasi.json   Claude yozadi (ssenariy + vizual reja)       ← MAJBURIY
  ssenariy.md         o'qish uchun ssenariy (ixtiyoriy, hujjat)
  ovoz.mp3|wav|m4a    ASL diktor ovozi (bo'lmasa --tts bilan qoralama yaratiladi)
  musiqa.mp3|wav      fon musiqasi (bo'lmasa sintez qilinadi; --musiqasiz bilan o'chiriladi)
  rasmlar/            tayyor rasmlar (fayl nomi rasm-promptlari.json dagi bilan bir xil)
  chiqish/            yakuniy MP4, sifat hisoboti

Misol:
  python3 ishlab-chiqarish.py yangi loyihalar/ipak-yoli
  python3 ishlab-chiqarish.py hammasi loyihalar/ipak-yoli --rasm pollinations --tts
"""
from __future__ import annotations

import argparse
import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _umumiy import REMOTION_DIR, SKILL_DIR, json_oqi, probe, vosita_bormi

SKRIPT = Path(__file__).resolve().parent
PY = sys.executable
OVOZ_KENG = (".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg")


def bosqich(n: str) -> None:
    print(f"\n━━━ {n} ━━━")


def run(cmd: list, **kw) -> None:
    print("  $ " + " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def ovoz_fayli(papka: Path) -> Path | None:
    for nom in ("ovoz", "diktor", "narration", "voice"):
        for e in OVOZ_KENG:
            if (papka / f"{nom}{e}").exists():
                return papka / f"{nom}{e}"
    return None


def musiqa_fayli(papka: Path) -> Path | None:
    for e in OVOZ_KENG:
        if (papka / f"musiqa{e}").exists():
            return papka / f"musiqa{e}"
    return None


def brauzer() -> str | None:
    """Remotion uchun Chrome Headless Shell. REMOTION_BROWSER yoki tizimdagi Playwright nusxasi; bo'lmasa Remotion o'zi yuklaydi."""
    if os.environ.get("REMOTION_BROWSER"):
        return os.environ["REMOTION_BROWSER"]
    for g in ("/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell",
              os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell")):
        m = sorted(glob.glob(g))
        if m:
            return m[-1]
    return None


# ------------------------------------------------------------------ buyruqlar

def yangi(papka: Path) -> None:
    papka.mkdir(parents=True, exist_ok=True)
    (papka / "rasmlar").mkdir(exist_ok=True)
    (papka / "chiqish").mkdir(exist_ok=True)
    for nom, manba in (("sahna-rejasi.json", "sahna-rejasi-namuna.json"), ("ssenariy.md", "ssenariy-shabloni.md"),
                       ("ishlab-chiqarish-rejasi.md", "video-ishlab-chiqarish-rejasi.md")):
        if not (papka / nom).exists():
            shutil.copy(SKILL_DIR / "templates" / manba, papka / nom)
    print(f"Yangi loyiha: {papka}\n  1) ssenariy.md va sahna-rejasi.json ni to'ldiring\n  2) ovoz faylini 'ovoz.mp3' nomi bilan qo'ying\n"
          f"  3) python3 {SKRIPT / 'ishlab-chiqarish.py'} hammasi {papka}")


def tekshir(papka: Path) -> bool:
    bosqich("1. Kirish materiallarini tekshirish")
    ok = True
    for v in ("ffmpeg", "ffprobe", "node", "npx"):
        print(f"  {'✓' if vosita_bormi(v) else '✗'} {v}")
        ok &= vosita_bormi(v)
    if not (REMOTION_DIR / "node_modules").exists():
        print(f"  ✗ Remotion paketlari o'rnatilmagan: cd {REMOTION_DIR} && npm install")
        ok = False
    else:
        print("  ✓ Remotion paketlari")
    b = brauzer()
    print(f"  {'✓' if b else '•'} brauzer: {b or 'Remotion birinchi renderda o‘zi yuklaydi'}")
    if not (REMOTION_DIR / "public/xarita/countries-50m.json").exists():
        print("  • xarita ma'lumotlari yo'q — tayyorla bosqichida yuklanadi")
    reja = papka / "sahna-rejasi.json"
    if not reja.exists():
        print(f"  ✗ {reja} yo'q")
        return False
    r = json_oqi(reja)
    n = len(r.get("sahnalar", []))
    print(f"  ✓ sahna-rejasi.json: {n} sahna, format {r.get('format', '9:16')}")
    turlar = {s.get("turi", "rasm") for s in r.get("sahnalar", [])}
    print(f"    sahna turlari: {', '.join(sorted(turlar))}")
    ov = ovoz_fayli(papka)
    if ov:
        i = probe(ov)
        print(f"  ✓ diktor ovozi: {ov.name} ({i['davomiylik']:.1f} s, {i['audio']['kodek'] if i['audio'] else '?'})")
    else:
        print("  • diktor ovozi yo'q — --tts bilan qoralama ovoz yaratish mumkin")
    m = musiqa_fayli(papka)
    print(f"  {'✓' if m else '•'} musiqa: {m.name if m else 'yo‘q (sintez qilinadi)'}")
    rasmlar = list((papka / "rasmlar").glob("*")) if (papka / "rasmlar").exists() else []
    print(f"  • rasmlar papkasida {len(rasmlar)} fayl")
    return ok


def tayyorla(papka: Path, a) -> None:
    sr = SKRIPT
    bosqich("2. Diktor matni")
    run([PY, sr / "storyboard-yaratish.py", papka, "--faqat-matn"])
    ov = ovoz_fayli(papka)
    if not ov and a.tts:
        bosqich("2b. Qoralama TTS ovoz (yakuniy videoda asl ovozni ishlating)")
        ov = papka / "ovoz.mp3"
        run([PY, sr / "ovoz-yaratish.py", papka / "diktor-matni.txt", ov, "--ovoz", a.ovoz, "--tezlik", a.tezlik])
    if ov:
        bosqich("3. Audio tahlil va sinxronlash")
        cmd = [PY, sr / "audio-tahlil.py", ov, "--matn", papka / "diktor-matni.txt", "--chiqish", papka]
        if a.whisper:
            cmd += ["--whisper", a.whisper, "--til", "uz"]
        run(cmd)
    bosqich("4. Xarita ma'lumotlari (asosiy qatlam)")
    if not (REMOTION_DIR / "public/xarita/countries-50m.json").exists():
        run([PY, sr / "xarita-tayyorlash.py"])
    bosqich("5. Storyboard")
    run([PY, sr / "storyboard-yaratish.py", papka])
    bosqich("6. Rasmlar")
    run([PY, sr / "rasm-yaratish.py", papka, "--provayder", a.rasm])
    bosqich("7. Xarita plitkalari (storyboard hududlari uchun yuqori aniqlik)")
    run([PY, sr / "xarita-tayyorlash.py", "--storyboard", papka / "storyboard.json", "--maks-daraja", str(a.maks_daraja)])
    bosqich("8. Ovoz effektlari va musiqa")
    sb = json_oqi(papka / "storyboard.json")
    run([PY, sr / "ovoz-effektlari.py"])
    if not musiqa_fayli(papka) and not a.musiqasiz:
        run([PY, sr / "ovoz-effektlari.py", "--musiqa", f"{sb['meta']['davomiylik'] + 1:.1f}", "--musiqa-fayl", papka / "musiqa.wav"])
    # storyboard ga musiqa va diktor yo'llarini yozib qo'yamiz
    m = musiqa_fayli(papka)
    if (m and not a.musiqasiz) or ov:
        import json
        if m and not a.musiqasiz:
            sb["audio"]["musiqa"] = m.name
        if ov:
            sb["audio"]["diktor"] = ov.name
        (papka / "storyboard.json").write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")


def render(papka: Path, a) -> Path:
    bosqich("9. Remotion render")
    nom = papka.resolve().name
    pub = REMOTION_DIR / "public" / "loyiha" / nom
    if pub.exists():
        shutil.rmtree(pub)
    pub.mkdir(parents=True)
    sb = json_oqi(papka / "storyboard.json")
    # faqat kerakli fayllarni nusxalaymiz
    kerak = {"storyboard.json"}
    for k in ("diktor", "musiqa"):
        if sb["audio"].get(k):
            kerak.add(sb["audio"][k])
    for s in sb["sahnalar"]:
        for k in ("rasm", "video"):
            if s.get(k):
                kerak.add(s[k])
        for q in s.get("qatlamlar", []):
            kerak.add(q["rasm"])
        for kk in s.get("kartochkalar", []):
            kerak.add(kk["rasm"])
        for x in s.get("sfx", []):
            if not x["fayl"].startswith("@/"):
                kerak.add(x["fayl"])
    for f in kerak:
        src = papka / f
        if not src.exists():
            print(f"  ! fayl yo'q: {f}")
            continue
        (pub / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, pub / f)
    chiq = papka / "chiqish"
    chiq.mkdir(exist_ok=True)
    xom = chiq / f".{nom}-xom.mp4"
    yakun = chiq / f"{nom}.mp4"
    cmd = ["npx", "remotion", "render", "src/index.ts", "Hujjatli", str(xom.resolve()),
           f"--props={{\"storyboardYoli\":\"loyiha/{nom}/storyboard.json\"}}", "--log=info"]
    b = brauzer()
    if b:
        cmd.append(f"--browser-executable={b}")
    if a.qoralama:
        cmd += ["--scale=0.5", "--crf=26"]
    if a.kadrlar:
        cmd.append(f"--frames={a.kadrlar}")
    run(cmd, cwd=REMOTION_DIR)
    bosqich("10. Eksport: −14 LUFS, H.264 optimizatsiya, faststart")
    # Ikki bosqichli CHIZIQLI loudnorm: butun aralashma −14 LUFS / −1.5 dBTP ga keltiriladi.
    # linear=true — faqat umumiy daraja o'zgaradi, diktor ovozining dinamikasi va tembri saqlanadi.
    import json as _json
    import re as _re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(xom), "-vn", "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = _re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)
    af = "loudnorm=I=-14:TP=-1.5:LRA=20"
    if m:
        o = _json.loads(m.group(0))
        af += (f":measured_I={o['input_i']}:measured_TP={o['input_tp']}:measured_LRA={o['input_lra']}"
               f":measured_thresh={o['input_thresh']}:offset={o['target_offset']}:linear=true")
        print(f"  Balandlik: {o['input_i']} LUFS → −14 LUFS")
    # Video: YouTube uchun H.264 High, yuv420p (TV diapazon), CRF 21 + maxrate — hajm ~2 baravar kichik, SSIM ≈ 0.99
    video = (["-c:v", "copy"] if a.qoralama or a.kadrlar else
             ["-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-tune", "film", "-profile:v", "high",
              "-level", "4.2", "-pix_fmt", "yuv420p", "-color_range", "tv", "-maxrate", "9M", "-bufsize", "18M"])
    run(["ffmpeg", "-v", "error", "-y", "-i", xom, *video, "-af", af, "-ar", "48000",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", yakun])
    xom.unlink(missing_ok=True)
    i = probe(yakun)
    print(f"  ✓ {yakun} — {i['video']['eni']}×{i['video']['boyi']}, {i['davomiylik']:.1f} s, {i['hajm_mb']} MB")
    if not a.qoralama and not a.kadrlar:
        bosqich("11. Sifat nazorati")
        ov = ovoz_fayli(papka)
        cmd = [PY, SKRIPT / "sifat-tekshirish.py", yakun, "--storyboard", papka / "storyboard.json", "--chiqish", chiq]
        if ov:
            cmd += ["--diktor", ov]
        r = subprocess.run([str(c) for c in cmd])
        if r.returncode:
            print("\n  ❌ Sifat nazoratida xatolar bor — chiqish/sifat-hisoboti.md ni ko'ring, tuzatib qayta render qiling.")
    return yakun


def main() -> None:
    p = argparse.ArgumentParser(description="AI hujjatli video ishlab chiqarish")
    p.add_argument("buyruq", choices=["yangi", "tekshir", "tayyorla", "render", "hammasi"])
    p.add_argument("papka", type=Path)
    p.add_argument("--rasm", default="orinbosar", choices=["pollinations", "hf", "orinbosar"], help="rasm provayderi")
    p.add_argument("--tts", action="store_true", help="ovoz bo'lmasa qoralama TTS ovoz yaratish")
    p.add_argument("--ovoz", default="uz-UZ-SardorNeural")
    p.add_argument("--tezlik", default="+0%")
    p.add_argument("--whisper", default=None, help="faster-whisper modeli (aniqroq so'z vaqtlari uchun)")
    p.add_argument("--musiqasiz", action="store_true")
    p.add_argument("--maks-daraja", type=int, default=7)
    p.add_argument("--qoralama", action="store_true", help="tez, yarim o'lchamli render")
    p.add_argument("--crf", type=int, default=21, help="yakuniy H.264 sifati (18 — yuqori, 23 — kichik fayl)")
    p.add_argument("--kadrlar", default=None, help="faqat kadrlar oralig'i, masalan 0-299")
    a = p.parse_args()
    if a.buyruq == "yangi":
        return yangi(a.papka)
    if a.buyruq == "tekshir":
        sys.exit(0 if tekshir(a.papka) else 1)
    if not tekshir(a.papka):
        sys.exit("Kirish tekshiruvidan o'tmadi.")
    if a.buyruq in ("tayyorla", "hammasi"):
        tayyorla(a.papka, a)
    if a.buyruq in ("render", "hammasi"):
        render(a.papka, a)


if __name__ == "__main__":
    main()
