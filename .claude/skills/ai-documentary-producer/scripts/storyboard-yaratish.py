#!/usr/bin/env python3
"""storyboard-yaratish.py — sahna rejasi + diktor ovozi vaqtlari => professional storyboard.

Kirish:
  sahna-rejasi.json  — har bir sahna: diktor matni, vizual turi, prompt, kamera, xarita, kartochkalar...
                       (format: templates/sahna-rejasi-namuna.json, qo'llanma: references/storyboard-qollanmasi.md)
  audio.json         — audio-tahlil.py natijasi (jumla va so'z vaqtlari). Bo'lmasa — o'qish tezligi
                       bo'yicha TAXMINIY vaqt hisoblanadi (ovoz yozilishidan oldin rejalash uchun).

Chiqish (loyiha papkasida):
  storyboard.json       — Remotion render uchun (remotion/src/types.ts sxemasi)
  storyboard.md         — 11 ustunli jadval: raqam, vaqt, diktor matni, tasvir, prompt, kamera,
                          animatsiya, motion graphics, o'tish, SFX, musiqa
  rasm-promptlari.json  — rasm-yaratish.py uchun navbat
  rasm-promptlari.md    — o'qish uchun qulay promptlar ro'yxati
  diktor-matni.txt      — diktor o'qiydigan toza matn (audio-tahlil.py --matn uchun ham)

Ishlatish:
  python3 storyboard-yaratish.py loyihalar/ipak-yoli/            # papkadagi standart fayl nomlari bilan
  python3 storyboard-yaratish.py loyiha/ --faqat-matn            # faqat diktor-matni.txt
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _geo
from _umumiy import json_oqi, json_yoz, vaqt

_spec = importlib.util.spec_from_file_location("audio_tahlil", Path(__file__).with_name("audio-tahlil.py"))
audio_tahlil = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(audio_tahlil)  # type: ignore[union-attr]

RANGLAR = ["#F9B40C", "#8B3DFF", "#F5D20A", "#8E1414", "#2F5BFF", "#A06BFF", "#5B3FD9", "#E78BF0", "#2E86DE"]
STANDART_USLUB_PROMPT = (
    "cinematic documentary still, photorealistic, natural film lighting, rich but realistic colors, "
    "shallow depth of field, 35mm lens, high detail, sharp focus"
)
STANDART_SALBIY = ("text, letters, watermark, logo, signature, subtitles, modern objects in historical scene, "
                   "anachronism, extra fingers, deformed hands, distorted face, blurry, low quality, cartoon")
SFX = {"whoosh": "@/sfx/whoosh.wav", "whip": "@/sfx/whoosh-qisqa.wav", "pop": "@/sfx/pop.wav", "zarba": "@/sfx/zarba.wav",
       "tik": "@/sfx/tik.wav", "riser": "@/sfx/riser.wav", "chaqnash": "@/sfx/chaqnash.wav"}
OQISH_TEZLIGI = 14.0  # harf/soniya — o'zbekcha diktor uchun o'rtacha (taxminiy rejim)


def norm(s: str) -> str:
    s = s.lower().replace("ʻ", "'").replace("‘", "'").replace("’", "'").replace("ʼ", "'")
    return re.sub(r"[^\w']", "", s)


# ------------------------------------------------------------------ vaqtlar

def taxminiy_jumlalar(jumlalar: list[str]) -> list[dict]:
    t = 0.6
    natija = []
    for i, j in enumerate(jumlalar):
        dav = max(1.2, len(j) / OQISH_TEZLIGI)
        seg = [[t, t + dav]]
        natija.append({"id": i + 1, "matn": j, "boshi": round(t, 2), "oxiri": round(t + dav, 2),
                       "sozlar": audio_tahlil.sozlarga_vaqt(j, seg)})
        t += dav + 0.45
    return natija


def soz_vaqti(soz: str, sozlar: list[dict], boshi: float, keyin: float = -1.0) -> float | None:
    """Sahna ichida soz (yoki iboraning birinchi so'zi) aytilgan vaqt (sahna boshidan)."""
    q = [norm(x) for x in soz.split()]
    if not q or not q[0]:
        return None
    for i, w in enumerate(sozlar):
        if w["boshi"] - boshi < keyin:
            continue
        if norm(w["s"]).startswith(q[0][: max(3, len(q[0]) - 2)]):
            return round(w["boshi"] - boshi, 2)
    return None


# ------------------------------------------------------------------ promptlar

def toliq_prompt(asosiy: str, reja: dict, manba: str, tik: bool = True) -> str:
    p = asosiy.strip()
    for k, v in (reja.get("personajlar") or {}).items():
        p = p.replace("{" + k + "}", v)
    uslub = reja.get("vizual_uslub") or STANDART_USLUB_PROMPT
    if manba == "rekonstruksiya":
        uslub = "historically accurate reconstruction, " + uslub
    kadr = ("9:16 vertical composition, main subject centered in the middle third" if tik
            else "16:9 widescreen composition, rule of thirds")
    return f"{p}, {uslub}, {kadr}"


# ------------------------------------------------------------------ asosiy

def yarat(papka: Path, reja_fayl: Path, audio_fayl: Path | None, faqat_matn: bool = False) -> dict:
    reja = json_oqi(reja_fayl)
    tik = str(reja.get("format", "9:16")) != "16:9"  # standart: vertikal 9:16
    eni, boyi = (1080, 1920) if tik else (1920, 1080)
    fps = int(reja.get("fps", 30))

    # 1) sahna -> jumlalar
    sahna_jumlalari: list[list[str]] = []
    for s in reja["sahnalar"]:
        sahna_jumlalari.append(audio_tahlil.jumlalarga_ajrat(s.get("matn", "")) if s.get("matn") else [])
    hamma = [j for js in sahna_jumlalari for j in js]
    (papka / "diktor-matni.txt").write_text("\n".join(hamma) + "\n", encoding="utf-8")
    if faqat_matn:
        print(f"diktor-matni.txt: {len(hamma)} jumla")
        return {}

    # 2) audio vaqtlari
    taxminiy = True
    audio_info = None
    if audio_fayl and audio_fayl.exists():
        audio_info = json_oqi(audio_fayl)
        jv = audio_info.get("jumlalar", [])
        if len(jv) == len(hamma) and all(x.get("sozlar") for x in jv):
            taxminiy = False
        else:
            print(f"  ! audio.json jumlalari ({len(jv)}) ssenariy jumlalariga ({len(hamma)}) mos emas — "
                  "audio-tahlil.py ni --matn diktor-matni.txt bilan qayta ishga tushiring. Taxminiy vaqt ishlatiladi.")
    jv = taxminiy_jumlalar(hamma) if taxminiy else audio_info["jumlalar"]
    audio_dav = (audio_info or {}).get("davomiylik") or (jv[-1]["oxiri"] + 1.0 if jv else 10)

    # 3) sahna vaqtlari: sahna boshi = birinchi jumlasi boshi (birinchi sahna 0 dan), oxiri = keyingi sahna boshi
    idx = 0
    oraliqlar = []
    for js in sahna_jumlalari:
        if js:
            oraliqlar.append((jv[idx]["boshi"], jv[idx + len(js) - 1]["oxiri"], jv[idx: idx + len(js)]))
            idx += len(js)
        else:
            oraliqlar.append((None, None, []))
    # matnsiz sahnalar (masalan, sarlavha) uchun: oldingi oxiri bilan keyingi boshi orasida yoki 2.5 s
    yakun = round(max(audio_dav, jv[-1]["oxiri"] if jv else 0) + float(reja.get("dum", 1.4)), 2)
    boshlar = []
    for i, (b, _, _) in enumerate(oraliqlar):
        if b is None:
            oldingi_oxir = next((oraliqlar[k][1] for k in range(i - 1, -1, -1) if oraliqlar[k][1] is not None), 0.0)
            b = oldingi_oxir + 0.1 if i else 0.0
        boshlar.append(0.0 if i == 0 else max(0.0, b - 0.12))  # tasvir so'zdan sal oldin almashsin
    oxirlar = boshlar[1:] + [yakun]

    sahnalar = []
    promptlar = []
    jadval = []
    oldingi_xarita = False
    saqlangan: list[dict] = []
    rang_i = 0
    ogohlar = []

    def rasm_yoli(nom: str, element: dict) -> str:
        if element.get("rasm"):
            return element["rasm"]
        return f"rasmlar/{nom}.jpg"

    def prompt_qosh(nom: str, element: dict, sahna_matn: str, manba: str, yol: str) -> str | None:
        if not element.get("prompt"):
            return None
        p = toliq_prompt(element["prompt"], reja, manba, tik)
        promptlar.append({"id": nom, "fayl": yol, "prompt": p, "salbiy": reja.get("salbiy_prompt") or STANDART_SALBIY,
                          "manba": manba, "diktor": sahna_matn, "izoh": element.get("izoh", ""),
                          "eni": 1920 if not tik else 1080, "boyi": 1080 if not tik else 1920})
        return p

    for i, s in enumerate(reja["sahnalar"]):
        b, e = round(boshlar[i], 2), round(oxirlar[i], 2)
        matn = s.get("matn", "")
        jumlalar_i = oraliqlar[i][2]
        sozlar = [w for j in jumlalar_i for w in j["sozlar"]]
        turi = s.get("turi", "rasm")
        nom = f"s{i + 1:02d}"
        otish = s.get("otish") or ("kesim" if turi == "xarita" and oldingi_xarita else ("xira" if i else "xira"))

        # --- bir sahnada bir nechta rasm: so'z vaqtlari bo'yicha bo'linadi
        rasmlar = s.get("rasmlar")
        qismlar = []
        if turi in ("rasm", "video") and rasmlar and len(rasmlar) > 1:
            chegaralar = [b]
            for k, r in enumerate(rasmlar[1:], 1):
                t = soz_vaqti(r["soz"], sozlar, b) if r.get("soz") else None
                chegaralar.append(b + t - 0.1 if t is not None else b + (e - b) * k / len(rasmlar))
            chegaralar.append(e)
            for k, r in enumerate(rasmlar):
                qismlar.append((round(chegaralar[k], 2), round(chegaralar[k + 1], 2), {**s, **r, "rasmlar": None}, f"{nom}{chr(97 + k)}"))
        else:
            el = {**s, **(rasmlar[0] if rasmlar else {})}
            qismlar.append((b, e, el, nom))

        for qi, (qb, qe, el, qnom) in enumerate(qismlar):
            manba = el.get("manba") or ("xarita" if turi == "xarita" else "grafika" if turi in
                                        ("sarlavha", "vaqt_chizigi", "statistika", "diagramma", "iqtibos") else "ai")
            sahna: dict = {"id": qnom, "turi": turi, "boshi": qb, "oxiri": qe, "matn": matn if qi == 0 else "",
                           "otish": otish if qi == 0 else el.get("otish", "xira"), "manba": manba}
            if el.get("manbaIzoh"):
                sahna["manbaIzoh"] = el["manbaIzoh"]
            if el.get("yorliq"):
                sahna["yorliq"] = el["yorliq"]
            kam = el.get("kamera")
            if isinstance(kam, str):
                sahna["kamera"] = {"harakat": kam}
            elif isinstance(kam, dict) and "harakat" in kam:
                sahna["kamera"] = kam
            prompt = None
            if turi in ("rasm", "video") or (el.get("prompt") and turi in ("sarlavha", "vaqt_chizigi", "statistika", "diagramma", "iqtibos")):
                if el.get("video"):
                    sahna["video"] = el["video"]
                yol = rasm_yoli(qnom, el)
                if el.get("prompt") or el.get("rasm"):
                    sahna["rasm"] = yol
                prompt = prompt_qosh(qnom, el, matn, manba, yol)
            for k in ("sarlavha", "vaqtChizigi", "statistika", "diagramma", "iqtibos", "qatlamlar"):
                if el.get(k):
                    sahna[k] = el[k]
            if turi == "iqtibos" and not (el.get("iqtibos") or {}).get("manba"):
                ogohlar.append(f"{qnom}: iqtibos manbasi ko'rsatilmagan — to'qib chiqarilgan iqtibos taqiqlanadi!")

            sfx = []
            # --- xarita
            if turi == "xarita":
                x = dict(el.get("xarita") or {})
                davlatlar = []
                for d in x.get("davlatlar", []):
                    d = dict(d) if isinstance(d, dict) else {"nom": d}
                    if not _geo.davlat_bormi(d["nom"]):
                        ogohlar.append(f"{qnom}: davlat topilmadi: '{d['nom']}' (inglizcha Natural Earth nomini yozing)")
                    d.setdefault("rang", RANGLAR[rang_i % len(RANGLAR)])
                    rang_i += 1
                    if d.get("soz"):
                        t = soz_vaqti(d.pop("soz"), sozlar, qb)
                        if t is not None:
                            d["vaqt"] = max(0.3, t)
                    davlatlar.append(d)
                x["davlatlar"] = davlatlar
                for sh in x.get("shaharlar", []):
                    if sh.get("soz"):
                        t = soz_vaqti(sh.pop("soz"), sozlar, qb)
                        if t is not None:
                            sh["vaqt"] = max(0.2, t)
                    sfx.append({"fayl": SFX["pop"], "vaqt": sh.get("vaqt", 0.9), "balandlik": 0.35})
                if not x.get("kamera"):
                    k = _geo.kamera_davlatlar([d["nom"] for d in davlatlar], eni, boyi) if davlatlar else None
                    if not k:
                        pts = [(sh["lon"], sh["lat"]) for sh in x.get("shaharlar", [])] + [tuple(p) for p in x.get("yonalish", [])]
                        k = _geo.kamera_nuqtalar(pts, eni, boyi) if pts else {"markaz": [64.5, 41.0], "zoom": 3}
                    x["kamera"] = k
                if oldingi_xarita and x.get("saqlash", True):
                    x["saqlanganDavlatlar"] = saqlangan[-4:]
                x.pop("saqlash", None)
                saqlangan += [{"nom": d["nom"], "rang": d["rang"]} for d in davlatlar]
                sahna["xarita"] = x
                if oldingi_xarita or i == 0:
                    sfx.append({"fayl": SFX["whoosh"], "vaqt": 0.0, "balandlik": 0.45})
                oldingi_xarita = True
            else:
                oldingi_xarita = False
                saqlangan = []

            # --- kartochkalar (har biri o'z so'zida chiqadi)
            if el.get("kartochkalar"):
                kartalar = []
                for kk, k in enumerate(el["kartochkalar"]):
                    k = dict(k)
                    kn = f"{qnom}_k{kk + 1}"
                    kmanba = k.get("manba", "ai")
                    yol = rasm_yoli(kn, k)
                    prompt_qosh(kn, k, matn, kmanba, yol)
                    karta = {"rasm": yol, "manba": kmanba}
                    if k.get("sarlavha"):
                        karta["sarlavha"] = k["sarlavha"]
                    t = soz_vaqti(k["soz"], sozlar, qb) if k.get("soz") else k.get("vaqt")
                    if t is not None:
                        karta["vaqt"] = max(0.2, t)
                    kartalar.append(karta)
                    sfx.append({"fayl": SFX["pop"], "vaqt": karta.get("vaqt", 0.6 + kk * 0.8), "balandlik": 0.4})
                sahna["kartochkalar"] = kartalar

            # --- avtomatik SFX
            o = sahna["otish"]
            if o in ("xira", "zoom", "surish") and i and qi == 0 and turi != "xarita":
                sfx.append({"fayl": SFX["whoosh"], "vaqt": -0.35, "balandlik": 0.3})
            if o == "whip":
                sfx.append({"fayl": SFX["whip"], "vaqt": -0.2, "balandlik": 0.45})
            if o == "chaqnash":
                sfx.append({"fayl": SFX["chaqnash"], "vaqt": -0.1, "balandlik": 0.35})
            if turi == "sarlavha":
                sfx.append({"fayl": SFX["zarba"], "vaqt": 0.05, "balandlik": 0.55})
            if turi == "statistika":
                sfx.append({"fayl": SFX["tik"], "vaqt": 0.2, "balandlik": 0.4})
            if turi == "vaqt_chizigi":
                sfx.append({"fayl": SFX["tik"], "vaqt": 0.5, "balandlik": 0.4})
            for x in el.get("sfx", []):
                sfx.append({"fayl": SFX.get(x["nom"], x.get("fayl", "")), "vaqt": x.get("vaqt", 0), "balandlik": x.get("balandlik", 0.4)})
            sfx = [x for x in sfx if x["fayl"]]
            for x in sfx:
                x["vaqt"] = round(max(-qb, x["vaqt"]), 2)
            if sfx:
                sahna["sfx"] = sfx

            if qe - qb > 9 and turi in ("rasm", "video") and not el.get("kartochkalar"):
                ogohlar.append(f"{qnom}: {qe - qb:.1f} s davomida bitta rasm — 'rasmlar' ro'yxati bilan 2–3 kadrga bo'ling")
            sahnalar.append(sahna)
            jadval.append(jadval_qatori(len(jadval) + 1, sahna, el, prompt, reja))

    uslub = dict(reja.get("uslub") or {})
    if tik:
        uslub.setdefault("subtitrUslubi", "soz")
    sb = {
        "meta": {"sarlavha": reja.get("sarlavha", papka.name), "eni": eni, "boyi": boyi, "fps": fps, "davomiylik": yakun,
                 "taxminiyVaqt": taxminiy},
        "audio": {k: v for k, v in {
            "diktor": reja.get("diktor") or (Path(audio_info["fayl"]).name if audio_info else None),
            "musiqa": reja.get("musiqa"),
            "musiqaBalandligi": reja.get("musiqaBalandligi", 0.16),
            "musiqaNutqdaBalandligi": reja.get("musiqaNutqdaBalandligi", 0.06)}.items() if v is not None},
        "subtitr": {"yoqilgan": bool(reja.get("subtitr", True)),
                    "jumlalar": [{"matn": j["matn"], "boshi": j["boshi"], "oxiri": j["oxiri"], "sozlar": j["sozlar"]} for j in jv]},
        "sahnalar": sahnalar,
        "uslub": uslub,
    }
    json_yoz(papka / "storyboard.json", sb)
    json_yoz(papka / "rasm-promptlari.json", promptlar)
    (papka / "rasm-promptlari.md").write_text(promptlar_md(promptlar, reja), encoding="utf-8")
    (papka / "storyboard.md").write_text(storyboard_md(sb, jadval, taxminiy, ogohlar), encoding="utf-8")
    print(f"Storyboard: {len(sahnalar)} sahna, {yakun:.1f} s, rasm promptlari: {len(promptlar)}"
          f"{' (TAXMINIY vaqt)' if taxminiy else ''}")
    for o in ogohlar:
        print("  ! " + o)
    return sb


ANIMATSIYA = {
    "xarita": "Sun'iy yo'ldosh xaritasida uchish (zoom-out → parvoz → zoom-in), chegaralar chiziladi, davlat rangga bo'yaladi",
    "rasm": "Ken Burns / parallax, donadorlik, vinyetka",
    "video": "Arxiv videokadr, sekin zoom",
    "sarlavha": "Kinetik tipografiya: so'zlar pastdan ko'tariladi, aksent chiziq cho'ziladi",
    "vaqt_chizigi": "Vaqt chizig'i: kamera yangi sanaga suriladi, nuqta yonadi",
    "statistika": "Raqam 0 dan hisoblanadi, halqa to'ladi",
    "diagramma": "Ustunlar navbat bilan o'sadi, qiymatlar hisoblanadi",
    "iqtibos": "So'zlar navbat bilan yorishadi, muallif va manba chiqadi",
}
OTISH_NOMI = {"kesim": "To'g'ridan kesim / uzluksiz parvoz", "xira": "Yumshoq xiralashish (0.6 s)", "zoom": "Zoom-through + blur",
              "whip": "Whip-pan (harakat xiraligi)", "chaqnash": "Oq chaqnash", "surish": "Pastdan surish"}


def jadval_qatori(n: int, s: dict, el: dict, prompt: str | None, reja: dict) -> dict:
    tasvir = el.get("tasvir") or el.get("izoh") or ""
    if s["turi"] == "xarita":
        x = s["xarita"]
        q = []
        if x.get("davlatlar"):
            q.append("davlatlar: " + ", ".join(d["nom"] for d in x["davlatlar"]))
        if x.get("shaharlar"):
            q.append("shaharlar: " + ", ".join(c["nom"] for c in x["shaharlar"]))
        if x.get("yonalish"):
            q.append(f"yo'nalish: {len(x['yonalish'])} nuqta")
        tasvir = tasvir or ("Xarita — " + "; ".join(q))
    mg = []
    if s.get("kartochkalar"):
        mg.append(f"{len(s['kartochkalar'])} ta kartochka (so'zga sinxron)")
    if s.get("yorliq"):
        mg.append(f"yorliq: «{s['yorliq']}»")
    if s.get("manba") in ("ai", "rekonstruksiya", "arxiv", "foto", "video"):
        mg.append("manba belgisi")
    if s["turi"] in ("statistika", "diagramma", "vaqt_chizigi"):
        mg.append("infografika")
    kam = (s.get("kamera") or {}).get("harakat") or ("parvoz + push-in" if s["turi"] == "xarita" else "avto (Ken Burns)")
    return {
        "n": n, "vaqt": f"{vaqt(s['boshi'])}–{vaqt(s['oxiri'])}", "matn": s.get("matn", ""),
        "tasvir": tasvir or s["turi"], "prompt": prompt or ("—" if not s.get("rasm") else f"(tayyor fayl: {s['rasm']})"),
        "kamera": kam, "animatsiya": ANIMATSIYA.get(s["turi"], ""), "mg": ", ".join(mg) or "—",
        "otish": OTISH_NOMI.get(s.get("otish", "xira"), s.get("otish", "")),
        "sfx": ", ".join(sorted({Path(x["fayl"]).stem for x in s.get("sfx", [])})) or "—",
        "musiqa": el.get("musiqa") or reja.get("musiqa_izoh") or "Fon musiqasi past (nutqda −20 dB atrofida)",
    }


def storyboard_md(sb: dict, jadval: list[dict], taxminiy: bool, ogohlar: list[str]) -> str:
    m = sb["meta"]
    q = [f"# Storyboard: {m['sarlavha']}", "",
         f"- Format: {m['eni']}×{m['boyi']}, {m['fps']} FPS, davomiylik **{vaqt(m['davomiylik'])}**",
         f"- Sahnalar: {len(sb['sahnalar'])}, vaqtlar: {'TAXMINIY (ovoz hali yo‘q)' if taxminiy else 'diktor ovozidan olingan'}",
         ""]
    if ogohlar:
        q += ["## Ogohlantirishlar", ""] + [f"- ⚠️ {o}" for o in ogohlar] + [""]
    q += ["## Sahnalar", ""]
    for r in jadval:
        q += [f"### {r['n']}. Sahna — {r['vaqt']}", "",
              "| Maydon | Qiymat |", "|---|---|",
              f"| 1. Raqam | {r['n']} |",
              f"| 2. Vaqt | {r['vaqt']} |",
              f"| 3. Diktor matni | {r['matn'] or '—'} |",
              f"| 4. Ekrandagi tasvir | {r['tasvir']} |",
              f"| 5. Rasm/video prompti | {r['prompt'].replace('|', '/')} |",
              f"| 6. Kamera harakati | {r['kamera']} |",
              f"| 7. Animatsiya | {r['animatsiya']} |",
              f"| 8. Motion graphics | {r['mg']} |",
              f"| 9. O'tish effekti | {r['otish']} |",
              f"| 10. Ovoz effektlari | {r['sfx']} |",
              f"| 11. Fon musiqasi | {r['musiqa']} |", ""]
    return "\n".join(q)


def promptlar_md(promptlar: list[dict], reja: dict) -> str:
    q = ["# Rasm promptlari", "",
         "Izoh: promptlar ingliz tilida (rasm modellari uni yaxshiroq tushunadi). Har bir rasm **AI TASVIR** "
         "belgisi bilan ko'rsatiladi va hech qachon haqiqiy tarixiy fotosurat sifatida taqdim etilmaydi.", "",
         f"**Umumiy salbiy prompt:** `{reja.get('salbiy_prompt') or STANDART_SALBIY}`", ""]
    if reja.get("personajlar"):
        q += ["## Personajlar (izchil tashqi ko'rinish)", ""]
        q += [f"- **{k}**: {v}" for k, v in reja["personajlar"].items()] + [""]
    for p in promptlar:
        q += [f"## {p['id']} → `{p['fayl']}` ({p['manba']})", "", f"**Diktor:** {p['diktor']}", "",
              f"```\n{p['prompt']}\n```", ""]
        if p.get("izoh"):
            q += [f"_Izoh: {p['izoh']}_", ""]
    return "\n".join(q)


def avto_reja(ssenariy: Path, reja: Path) -> None:
    """sahna-rejasi.json yo'q bo'lsa: ssenariydagi har bir jumla — alohida rasm sahnasi (promptlarni keyin to'ldiring)."""
    jumlalar = audio_tahlil.jumlalarga_ajrat(ssenariy.read_text(encoding="utf-8"))
    kam = ["zoom_in", "ongga", "zoom_out", "chapga", "parallax"]
    json_yoz(reja, {"sarlavha": ssenariy.parent.name, "format": "9:16", "sahnalar": [
        {"matn": j, "turi": "rasm", "kamera": kam[i % 5], "manba": "ai",
         "prompt": f"TODO: scene illustrating: {j}"} for i, j in enumerate(jumlalar)]})
    print(f"  ! sahna-rejasi.json yo'q edi — {len(jumlalar)} ta jumladan avtomatik qoralama reja yaratildi. "
          "Promptlar va vizual turlarni (xarita, statistika...) qo'lda/Claude bilan boyiting.")


def main() -> None:
    p = argparse.ArgumentParser(description="Sahna rejasi + audio => storyboard")
    p.add_argument("papka", type=Path, help="loyiha papkasi")
    p.add_argument("--reja", type=Path, default=None, help="standart: <papka>/sahna-rejasi.json")
    p.add_argument("--audio", type=Path, default=None, help="standart: <papka>/audio.json")
    p.add_argument("--faqat-matn", action="store_true", help="faqat diktor-matni.txt ni yozish")
    a = p.parse_args()
    reja = a.reja or a.papka / "sahna-rejasi.json"
    if not reja.exists() and (a.papka / "ssenariy.md").exists():
        avto_reja(a.papka / "ssenariy.md", reja)
    audio = a.audio or a.papka / "audio.json"
    yarat(a.papka, reja, audio if audio.exists() else None, a.faqat_matn)


if __name__ == "__main__":
    main()
