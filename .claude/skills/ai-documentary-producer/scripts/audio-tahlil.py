#!/usr/bin/env python3
"""audio-tahlil.py — diktor ovozini tahlil qiladi va ssenariy bilan sinxronlaydi.

Nima qiladi:
  * balandlik: integral LUFS, true peak, LRA (ffmpeg ebur128);
  * nutq/pauza segmentlari (energiya + nutq diapazoni bo'yicha VAD);
  * jumlalar chegaralari (uzun pauzalar), nutq sur'ati (bo'g'in/s taxmini);
  * fon musiqasi borligi va uning nutqqa nisbatan darajasi (dB);
  * --matn berilsa: ssenariy jumlalarini audio bilan moslaydi va har bir jumla va
    so'zga boshlanish/tugash vaqtini beradi (subtitr va sahnalar uchun);
  * --whisper berilsa va faster-whisper o'rnatilgan bo'lsa: nutqni matnga aylantiradi,
    so'z vaqtlarini oladi (ixtiyoriy, bepul, lokal).

Natija: <chiqish>/audio.json va <chiqish>/audio.md

Ishlatish:
  python3 audio-tahlil.py ovoz.mp3 --matn ssenariy.txt --chiqish loyiha/
  python3 audio-tahlil.py ovoz.wav --whisper small --til uz --chiqish loyiha/
"""
from __future__ import annotations

import argparse
import difflib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

from _umumiy import audioni_oqi, json_yoz, probe, tekshir_ffmpeg, vaqt

SR = 16000
HOP = 0.01  # 10 ms


# ------------------------------------------------------------------ o'lchovlar

def loudness(fayl: Path) -> dict:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(fayl), "-vn",
                        "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    t = r.stderr[r.stderr.rfind("Summary:"):]
    def ol(nom):
        m = re.search(nom + r":\s+(-?[\d.]+|-inf)", t)
        return float(m.group(1)) if m and m.group(1) != "-inf" else None
    return {"lufs": ol("I"), "lra": ol("LRA"), "true_peak_dbfs": ol("Peak")}


def ramkalar(x: np.ndarray, oyna: int, qadam: int) -> np.ndarray:
    n = max(0, 1 + (len(x) - oyna) // qadam)
    idx = np.arange(oyna)[None, :] + qadam * np.arange(n)[:, None]
    return x[idx]


def xususiyatlar(x: np.ndarray) -> dict:
    oyna, qadam = int(0.025 * SR), int(HOP * SR)
    fr = ramkalar(x, oyna, qadam) * np.hanning(oyna)
    spek = np.abs(np.fft.rfft(fr, axis=1)) ** 2
    chast = np.fft.rfftfreq(oyna, 1 / SR)
    jami = spek.sum(1) + 1e-12
    nutq = spek[:, (chast >= 250) & (chast <= 3800)].sum(1)
    past = spek[:, chast < 200].sum(1)
    rms_db = 10 * np.log10(jami / oyna + 1e-12)
    tekislik = np.exp(np.mean(np.log(spek + 1e-12), 1)) / (np.mean(spek, 1) + 1e-12)
    # bo'g'in yadrolari uchun nutq diapazoni konverti
    konv = 10 * np.log10(nutq / oyna + 1e-12)
    return {"rms_db": rms_db, "nutq_ulush": nutq / jami, "past_ulush": past / jami,
            "tekislik": tekislik, "konv_db": konv}


def silliqla(v: np.ndarray, n: int) -> np.ndarray:
    if n <= 1:
        return v
    return np.convolve(v, np.ones(n) / n, mode="same")


def nutq_segmentlari(f: dict, min_pauza: float = 0.18, min_nutq: float = 0.12) -> tuple[list[list[float]], float, float]:
    db = silliqla(f["rms_db"], 5)
    shovqin = float(np.percentile(db, 10))
    nutq_daraja = float(np.percentile(db, 90))
    chegara = shovqin + 0.38 * (nutq_daraja - shovqin)
    faol = (db > chegara) & (silliqla(f["nutq_ulush"], 5) > 0.35)
    segs = []
    i = 0
    n = len(faol)
    while i < n:
        if faol[i]:
            j = i
            while j < n and faol[j]:
                j += 1
            segs.append([i * HOP, j * HOP])
            i = j
        else:
            i += 1
    # qisqa pauzalarni birlashtirish
    birl: list[list[float]] = []
    for s in segs:
        if birl and s[0] - birl[-1][1] < min_pauza:
            birl[-1][1] = s[1]
        else:
            birl.append(s)
    birl = [s for s in birl if s[1] - s[0] >= min_nutq]
    return [[round(a, 2), round(b, 2)] for a, b in birl], shovqin, nutq_daraja


def bogin_surati(f: dict, segs: list[list[float]]) -> float | None:
    konv = silliqla(f["konv_db"], 4)
    cho = 0
    for i in range(1, len(konv) - 1):
        if konv[i] > konv[i - 1] and konv[i] >= konv[i + 1]:
            lo = konv[max(0, i - 8): i + 9].min()
            if konv[i] - lo > 4.0:
                cho += 1
    nutq_vaqti = sum(b - a for a, b in segs)
    return round(cho / nutq_vaqti, 2) if nutq_vaqti > 1 else None


def musiqa_bahosi(f: dict, segs: list[list[float]], shovqin: float, nutq_daraja: float) -> dict:
    n = len(f["rms_db"])
    maska = np.zeros(n, bool)
    for a, b in segs:
        maska[int(a / HOP): int(b / HOP)] = True
    pauza = ~maska
    if pauza.sum() < 20:
        return {"baho": "aniqlab bo'lmadi (pauza juda kam)"}
    p_db = float(np.median(f["rms_db"][pauza]))
    p_tek = float(np.median(f["tekislik"][pauza]))
    p_past = float(np.median(f["past_ulush"][pauza]))
    farq = nutq_daraja - p_db
    bor = (p_db > -55) and farq < 30
    return {
        "fon_bor": bool(bor),
        "pauzadagi_daraja_db": round(p_db, 1),
        "nutqdan_pastligi_db": round(farq, 1),
        "spektral_tekislik": round(p_tek, 3),
        "past_chastota_ulushi": round(p_past, 3),
        "baho": ("Pauzalarda ham signal bor — fon musiqasi/atmosfera ishlatilgan" if bor
                 else "Pauzalar deyarli jim — fon musiqasi yo'q yoki juda past"),
    }


def tempo_bpm(f: dict) -> float | None:
    """Past chastotali energiya o'zgarishlaridan (onset) avtokorrelyatsiya orqali tempni taxmin qiladi."""
    on = np.maximum(0, np.diff(silliqla(f["rms_db"], 2)))
    if len(on) < 400:
        return None
    on = on - on.mean()
    ac = np.correlate(on, on, mode="full")[len(on) - 1:]
    lo, hi = int(60 / 180 / HOP), int(60 / 60 / HOP)
    k = lo + int(np.argmax(ac[lo:hi]))
    bpm = 60 / (k * HOP)
    ishonch = ac[k] / (ac[0] + 1e-9)
    return round(bpm, 1) if ishonch > 0.02 else None


# ------------------------------------------------------------------ matn

def jumlalarga_ajrat(matn: str) -> list[str]:
    """Ssenariy matnidan diktor jumlalarini ajratadi. [IZOH] va # sarlavhalar o'tkazib yuboriladi."""
    qatorlar = []
    for q in matn.splitlines():
        q = q.strip()
        if not q or q.startswith("#") or q.startswith(">"):
            continue
        q = re.sub(r"\[[^\]]*\]", "", q)          # [VIZUAL: ...] belgilari
        q = re.sub(r"^\s*(DIKTOR|NARRATOR)\s*:\s*", "", q, flags=re.I)
        q = q.replace("**", "").strip()
        if q:
            qatorlar.append(q)
    butun = " ".join(qatorlar)
    jumlalar = re.split(r"(?<=[.!?…])\s+(?=[A-ZА-ЯЎҚҒҲO‘G‘«\"'“0-9])", butun)
    return [j.strip() for j in jumlalar if j.strip()]


def _uzunlik(s: str) -> int:
    # Diktor o'qish vaqtiga taxminiy ekvivalent: harflar + tinish belgilari uchun qo'shimcha
    return len(re.sub(r"\s+", "", s)) + 6 * len(re.findall(r"[,;:—–]", s)) + 10 * len(re.findall(r"[.!?…]", s))


def matnni_moslash(jumlalar: list[str], segs: list[list[float]]) -> list[dict]:
    """Jumlalarni nutq segmentlariga moslaydi.

    Algoritm: jumlalar uzunligining kumulyativ ulushi nutq vaqtining kumulyativ ulushiga
    tenglashtiriladi, jumla chegarasi esa eng yaqin pauzaga "yopishtiriladi" (DP orqali,
    har bir jumla kamida bitta segment oladi).
    """
    if not jumlalar or not segs:
        return []
    S, J = len(segs), len(jumlalar)
    if J > S:
        # Segmentlar kam bo'lsa — eng uzun segmentlarni bo'lib, sun'iy chegara qo'shamiz
        segs = [list(s) for s in segs]
        while len(segs) < J:
            k = max(range(len(segs)), key=lambda i: segs[i][1] - segs[i][0])
            a, b = segs[k]
            o = (a + b) / 2
            segs[k:k + 1] = [[a, o], [o, b]]
        S = len(segs)
    seg_dav = np.array([b - a for a, b in segs])
    seg_kum = np.concatenate([[0], np.cumsum(seg_dav)]) / seg_dav.sum()
    uz = np.array([_uzunlik(j) for j in jumlalar], float)
    j_kum = np.concatenate([[0], np.cumsum(uz)]) / uz.sum()
    # DP: c[j][s] — dastlabki j jumla dastlabki s segmentga, j-chegara s da
    INF = 1e18
    c = np.full((J + 1, S + 1), INF)
    ota = np.zeros((J + 1, S + 1), int)
    c[0][0] = 0
    for j in range(1, J + 1):
        for s in range(j, S - (J - j) + 1):
            narx = (seg_kum[s] - j_kum[j]) ** 2
            best, arg = INF, 0
            for p in range(j - 1, s):
                if c[j - 1][p] < best:
                    best, arg = c[j - 1][p], p
            c[j][s] = best + narx
            ota[j][s] = arg
    chegaralar = [S]
    s = S
    for j in range(J, 0, -1):
        s = ota[j][s]
        chegaralar.append(s)
    chegaralar = chegaralar[::-1]
    natija = []
    for j in range(J):
        bo, ox = chegaralar[j], chegaralar[j + 1]
        qism = segs[bo:ox]
        natija.append({"id": j + 1, "matn": jumlalar[j], "boshi": qism[0][0], "oxiri": qism[-1][1],
                       "sozlar": sozlarga_vaqt(jumlalar[j], qism)})
    return natija


def sozlarga_vaqt(jumla: str, qism: list[list[float]]) -> list[dict]:
    """Jumla ichidagi so'zlarga vaqtni nutq oraliqlari bo'ylab harf soniga qarab taqsimlaydi."""
    sozlar = jumla.split()
    if not sozlar:
        return []
    og = np.array([max(1, len(re.sub(r"\W", "", s))) + 1.5 for s in sozlar], float)
    jami_vaqt = sum(b - a for a, b in qism)
    kum = np.concatenate([[0], np.cumsum(og)]) / og.sum() * jami_vaqt

    def nutq_vaqtidan(t: float) -> float:
        for a, b in qism:
            if t <= b - a + 1e-9:
                return a + t
            t -= b - a
        return qism[-1][1]
    return [{"s": s, "boshi": round(nutq_vaqtidan(kum[i]), 2), "oxiri": round(nutq_vaqtidan(kum[i + 1]), 2)}
            for i, s in enumerate(sozlar)]


# ------------------------------------------------------------------ whisper (ixtiyoriy)

def whisper_transkripsiya(fayl: Path, model: str, til: str | None) -> list[dict] | None:
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except ImportError:
        print("  ! faster-whisper o'rnatilmagan: pip install faster-whisper (ixtiyoriy). Energiya-VAD ishlatiladi.")
        return None
    print(f"  Whisper '{model}' modeli yuklanmoqda (birinchi marta Hugging Face'dan yuklanadi)...")
    wm = WhisperModel(model, device="cpu", compute_type="int8")
    # Audio ffmpeg orqali dekodlanadi (PyAV versiyalariga bog'liqlik yo'q)
    x = audioni_oqi(fayl, 16000)
    segs, info = wm.transcribe(x, language=til, word_timestamps=True, vad_filter=True)
    sozlar = []
    for s in segs:
        for w in s.words or []:
            sozlar.append({"s": w.word.strip(), "boshi": round(w.start, 2), "oxiri": round(w.end, 2)})
    print(f"  Til: {info.language} ({info.language_probability:.2f}), so'zlar: {len(sozlar)}")
    return sozlar


def _norm(s: str) -> str:
    s = s.lower().replace("ʻ", "'").replace("‘", "'").replace("’", "'").replace("ʼ", "'")
    return re.sub(r"[^\w']", "", s)


def whisper_bilan_moslash(jumlalar: list[str], wsoz: list[dict]) -> list[dict]:
    """Ssenariy so'zlarini Whisper so'zlariga difflib orqali moslab, aniq vaqt beradi."""
    ss = []
    for ji, j in enumerate(jumlalar):
        for s in j.split():
            ss.append((ji, s))
    a = [_norm(s) for _, s in ss]
    b = [_norm(w["s"]) for w in wsoz]
    vaqtlar: list[tuple[float, float] | None] = [None] * len(ss)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for blok in sm.get_opcodes():
        tag, i1, i2, j1, j2 = blok
        if tag == "equal":
            for k in range(i2 - i1):
                vaqtlar[i1 + k] = (wsoz[j1 + k]["boshi"], wsoz[j1 + k]["oxiri"])
        elif tag == "replace" and j2 > j1:
            t0, t1 = wsoz[j1]["boshi"], wsoz[j2 - 1]["oxiri"]
            n = i2 - i1
            for k in range(n):
                vaqtlar[i1 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n)
    # bo'shliqlarni interpolyatsiya qilish
    ma = [i for i, v in enumerate(vaqtlar) if v]
    for i in range(len(vaqtlar)):
        if vaqtlar[i] is None:
            old = max([k for k in ma if k < i], default=None)
            key = min([k for k in ma if k > i], default=None)
            t0 = vaqtlar[old][1] if old is not None else 0.0
            t1 = vaqtlar[key][0] if key is not None else t0 + 0.4
            vaqtlar[i] = (t0, max(t0 + 0.05, t1))
    natija = []
    for ji, j in enumerate(jumlalar):
        sozlar = [{"s": s, "boshi": round(vaqtlar[k][0], 2), "oxiri": round(vaqtlar[k][1], 2)}
                  for k, (jj, s) in enumerate(ss) if jj == ji]
        natija.append({"id": ji + 1, "matn": j, "boshi": sozlar[0]["boshi"], "oxiri": sozlar[-1]["oxiri"],
                       "sozlar": sozlar})
    return natija


# ------------------------------------------------------------------ asosiy

def main() -> None:
    p = argparse.ArgumentParser(description="Diktor ovozini tahlil qilish va ssenariy bilan sinxronlash")
    p.add_argument("audio", type=Path, help="audio yoki video fayl")
    p.add_argument("--matn", type=Path, help="ssenariy (.txt/.md) — jumlalar bilan moslash uchun")
    p.add_argument("--whisper", default=None, help="faster-whisper modeli: tiny/base/small/medium (ixtiyoriy)")
    p.add_argument("--til", default=None, help="til kodi, masalan uz")
    p.add_argument("--chiqish", type=Path, default=Path("."))
    a = p.parse_args()

    tekshir_ffmpeg()
    info = probe(a.audio)
    if not info["audio"]:
        sys.exit("XATO: faylda audio oqimi yo'q")
    print(f"[1/4] {a.audio.name}: {info['davomiylik']:.2f} s, {info['audio']['kodek']}")
    x = audioni_oqi(a.audio, SR)
    f = xususiyatlar(x)
    segs, shovqin, nutq_db = nutq_segmentlari(f)
    lu = loudness(a.audio)
    print(f"[2/4] Nutq segmentlari: {len(segs)}, LUFS: {lu['lufs']}")

    pauzalar = [[segs[i][1], segs[i + 1][0]] for i in range(len(segs) - 1)]
    pauza_dav = [b - a_ for a_, b in pauzalar]
    uzun_pauza = [p_ for p_ in pauzalar if p_[1] - p_[0] >= 0.35]
    sur = bogin_surati(f, segs)
    mus = musiqa_bahosi(f, segs, shovqin, nutq_db)
    mus["tempo_bpm_taxmin"] = tempo_bpm(f)

    jumlalar_vaqt = []
    manba = None
    if a.matn:
        jumlalar = jumlalarga_ajrat(a.matn.read_text(encoding="utf-8"))
        wsoz = whisper_transkripsiya(a.audio, a.whisper, a.til) if a.whisper else None
        if wsoz:
            jumlalar_vaqt = whisper_bilan_moslash(jumlalar, wsoz)
            manba = f"whisper-{a.whisper} + ssenariy"
        else:
            jumlalar_vaqt = matnni_moslash(jumlalar, segs)
            manba = "energiya-VAD + ssenariy (harf soni bo'yicha)"
        print(f"[3/4] {len(jumlalar)} ta jumla audio bilan moslandi ({manba})")
    elif a.whisper:
        wsoz = whisper_transkripsiya(a.audio, a.whisper, a.til)
        if wsoz:
            matn = " ".join(w["s"] for w in wsoz)
            jumlalar_vaqt = whisper_bilan_moslash(jumlalarga_ajrat(matn) or [matn], wsoz)
            manba = f"whisper-{a.whisper}"
        print(f"[3/4] Transkripsiya: {len(jumlalar_vaqt)} jumla")
    else:
        # Matnsiz: uzun pauzalar bo'yicha "jumla" bloklari
        bloklar, joriy = [], [segs[0]] if segs else []
        for s in segs[1:]:
            if s[0] - joriy[-1][1] >= 0.35:
                bloklar.append(joriy)
                joriy = [s]
            else:
                joriy.append(s)
        if joriy:
            bloklar.append(joriy)
        jumlalar_vaqt = [{"id": i + 1, "matn": "", "boshi": b[0][0], "oxiri": b[-1][1], "sozlar": []}
                         for i, b in enumerate(bloklar)]
        manba = "faqat pauzalar"
        print(f"[3/4] Matn berilmadi: pauzalar bo'yicha {len(jumlalar_vaqt)} blok")

    natija = {
        "fayl": str(a.audio),
        "davomiylik": round(info["davomiylik"], 3),
        "audio": info["audio"],
        "balandlik": lu,
        "nutq_segmentlari": segs,
        "nutq_vaqti_s": round(sum(b - a_ for a_, b in segs), 2),
        "pauzalar_soni": len(pauzalar),
        "ortacha_pauza_s": round(float(np.mean(pauza_dav)), 3) if pauza_dav else None,
        "uzun_pauzalar": uzun_pauza,
        "bogin_surati_s": sur,
        "fon_musiqa": mus,
        "moslash_usuli": manba,
        "jumlalar": jumlalar_vaqt,
    }
    a.chiqish.mkdir(parents=True, exist_ok=True)
    json_yoz(a.chiqish / "audio.json", natija)
    (a.chiqish / "audio.md").write_text(hisobot(natija), encoding="utf-8")
    print(f"[4/4] {a.chiqish / 'audio.json'} va audio.md yozildi")


def hisobot(n: dict) -> str:
    lu, m = n["balandlik"], n["fon_musiqa"]
    q = [f"# Audio tahlili: `{Path(n['fayl']).name}`", "",
         f"- Davomiylik: **{n['davomiylik']} s**, nutq: {n['nutq_vaqti_s']} s "
         f"({int(100 * n['nutq_vaqti_s'] / max(n['davomiylik'], 0.01))}%)",
         f"- Balandlik: **{lu['lufs']} LUFS**, LRA {lu['lra']} LU, true peak {lu['true_peak_dbfs']} dBFS",
         f"- Pauzalar: {n['pauzalar_soni']} ta, o'rtacha {n['ortacha_pauza_s']} s; 0.35 s dan uzunlari: {len(n['uzun_pauzalar'])}",
         f"- Nutq sur'ati (taxmin): **{n['bogin_surati_s']} bo'g'in/s**",
         f"- Fon musiqasi: {m.get('baho')} (pauzada {m.get('pauzadagi_daraja_db')} dB, nutqdan {m.get('nutqdan_pastligi_db')} dB past), tempo: {(str(m.get('tempo_bpm_taxmin')) + ' BPM') if m.get('tempo_bpm_taxmin') else 'aniq zarb topilmadi'}",
         f"- Moslash usuli: {n['moslash_usuli']}", "",
         "## Jumlalar", "", "| # | Vaqt | Matn |", "|---|---|---|"]
    for j in n["jumlalar"]:
        q.append(f"| {j['id']} | {vaqt(j['boshi'])}–{vaqt(j['oxiri'])} | {j['matn'][:90]} |")
    return "\n".join(q) + "\n"


if __name__ == "__main__":
    main()
