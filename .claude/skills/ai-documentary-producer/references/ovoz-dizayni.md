# Ovoz dizayni qo'llanmasi

## 1. Ierarxiya

1. **Diktor** — eng muhim. Asl ovoz o'zgarmaydi: tezlik, balandlik (pitch), tembr, kesish, shovqin "tozalash" — yo'q.
   Faqat butun aralashmaning umumiy darajasi chiziqli normallashtiriladi (−14 LUFS).
2. **SFX** — so'zlarni bosmaydi, vizual hodisani "qattiqlashtiradi" (karta — pop, parvoz — whoosh).
3. **Fon musiqasi** — kayfiyat. Nutq paytida past, pauzalarda biroz ko'tariladi (ducking).

## 2. Darajalar (Remotion `volume`, keyin −14 LUFS ga normallashtiriladi)

| Qatlam | Balandlik | Izoh |
|---|---|---|
| Diktor | 1.0 | o'zgarmaydi |
| Musiqa — pauzada | 0.16 (`musiqaBalandligi`) | ≈ −16 dB |
| Musiqa — nutqda | 0.06 (`musiqaNutqdaBalandligi`) | ≈ −24 dB, 0.35 s silliq o'tish |
| Musiqa kirishi/chiqishi | 1.5 s fade-in, 2.5 s fade-out | |
| whoosh (parvoz) | 0.45 | |
| pop (karta/shahar) | 0.35–0.4 | |
| zarba (sarlavha) | 0.55 | |
| tik (raqam, vaqt chizig'i) | 0.4 | |

Namunada musiqa nutqdan ~15 dB past va pauzalarda ham eshitiladi — standart sozlamalar shunga yaqin.

## 3. Sinxronlash jarayoni

```
ovoz.mp3 ──► audio-tahlil.py --matn diktor-matni.txt ──► audio.json (jumla + so'z vaqtlari)
                     │                                          │
                     ├─ energiya-VAD (standart, oflayn)          ├─► storyboard: sahna chegaralari
                     └─ --whisper small (aniqroq, ixtiyoriy)     ├─► "soz" orqali karta/shahar vaqtlari
                                                                └─► subtitr so'zlari
```

- **VAD rejimi:** nutq segmentlari energiya + nutq diapazoni (250–3800 Hz) bo'yicha topiladi, jumlalar DP algoritmi bilan
  pauzalarga "yopishtiriladi", so'zlar harf soniga qarab taqsimlanadi. Toza diktor ovozida juda yaxshi ishlaydi; ostida
  baland musiqa bo'lsa adashishi mumkin.
- **Whisper rejimi:** `pip install faster-whisper`, birinchi marta model (small ≈ 480 MB) Hugging Face'dan yuklanadi.
  Ssenariy so'zlari Whisper so'zlariga `difflib` bilan moslanadi — matn ssenariydan, vaqt Whisper'dan olinadi.
- Diktor faylini **musiqasiz** bering — musiqa Remotion'da alohida qo'shiladi.

## 4. Fon musiqasi

- Foydalanuvchining musiqasi: `musiqa.mp3` nomi bilan loyiha papkasiga qo'ying (litsenziyasi bor bo'lishi shart:
  YouTube Audio Library, Pixabay Music, o'z musiqasi).
- Yo'q bo'lsa `ovoz-effektlari.py --musiqa <s>` sokin hujjatli ambient sintez qiladi (Am–F–C–G, 84 BPM, pad + arpedjio +
  past puls). Mualliflik huquqi muammosi yo'q, lekin oddiy — muhim loyihalar uchun professional musiqa tavsiya etiladi.
- Kayfiyat: tarix — sokin, sirli (minor, sekin); yangilik — puls, neytral; kashfiyot — ko'tarinki, major.

## 5. SFX joylashtirish qoidalari

- SFX vizual hodisadan 0–50 ms oldin boshlansin (whoosh o'tishdan 0.2–0.35 s oldin).
- Bir vaqtda 2 tadan ko'p SFX bo'lmasin; ketma-ket pop'lar orasida ≥ 0.25 s.
- Diktor urg'uli so'zi ustiga baland SFX qo'yma.
- Qo'shimcha SFX: `sahna-rejasi.json` da `"sfx": [{"nom": "riser", "vaqt": 2.0}]` (nomlar: whoosh, whip, pop, zarba, tik,
  riser, chaqnash) yoki `"fayl": "sfx/mening.wav"`.

## 6. Qoralama TTS (faqat sinov uchun)

```bash
python3 scripts/ovoz-yaratish.py diktor-matni.txt ovoz.mp3 --ovoz uz-UZ-SardorNeural --tezlik +12%
```
`uz-UZ-SardorNeural` (erkak), `uz-UZ-MadinaNeural` (ayol). Matn Microsoft serveriga yuboriladi. Yakuniy videoda asl diktor
ovozini ishlating. Repozitoriydagi `matn.html` (RVC klon ovoz) bilan yaratilgan ovozni ham `ovoz.mp3` qilib qo'yish mumkin.
