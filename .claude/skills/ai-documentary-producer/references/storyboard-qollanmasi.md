# Storyboard qo'llanmasi

Storyboard ikki bosqichda yasaladi:

1. **Claude** `sahna-rejasi.json` yozadi — *nima* ko'rsatiladi (ijodiy qaror).
2. **`storyboard-yaratish.py`** uni diktor ovozi vaqtlari bilan birlashtiradi — *qachon* ko'rsatiladi (aniq vaqt, so'zga
   sinxronlash, SFX, kamera, xarita zanjiri) va `storyboard.json` (Remotion), `storyboard.md` (11 ustunli jadval),
   `rasm-promptlari.json/.md` yozadi.

## 1. `sahna-rejasi.json` tuzilmasi

```jsonc
{
  "sarlavha": "Video nomi",
  "format": "9:16",                    // standart; "16:9" ham mumkin
  "uslub": { "aksent": "#F9B40C", "subtitrUslubi": "soz" },   // "qator" — 16:9 uchun
  "vizual_uslub": "cinematic historical documentary still, ...",  // barcha promptlarga qo'shiladi
  "salbiy_prompt": "text, watermark, ...",
  "personajlar": { "savdogar": "a Sogdian merchant ..." },        // promptda {savdogar}
  "musiqa_izoh": "Sokin ambient",
  "sahnalar": [ /* pastda */ ]
}
```

Har bir sahna: `matn` (diktor jumlasi yoki jumlalari — ssenariy bilan aynan bir xil) + vizual.

### Sahna turlari

| `turi` | Majburiy maydonlar | Ixtiyoriy |
|---|---|---|
| `xarita` | `xarita.davlatlar` yoki `shaharlar`/`yonalish` | `kamera`, `kartochkalar`, `saqlash: false` |
| `rasm` | `prompt` yoki `rasm` (yoki `rasmlar: [...]`) | `kamera`, `manba`, `yorliq`, `kartochkalar`, `qatlamlar` |
| `video` | `video` (fayl) | `manba: "video"` |
| `sarlavha` | `sarlavha.asosiy` | `ustki`, `kichik`, `prompt` (xira fon rasmi) |
| `vaqt_chizigi` | `vaqtChizigi.nuqtalar`, `faol` | `oldingiFaol` (kamera shundan suriladi) |
| `statistika` | `statistika.qiymat`, `izoh` | `prefiks`, `suffiks`, `onlik`, `manba` |
| `diagramma` | `diagramma.elementlar` | `birlik`, `sarlavha`, `manba` |
| `iqtibos` | `iqtibos.matn`, `muallif`, **`manba`** | — |

### So'zga sinxronlash (`"soz"`)

`kartochkalar`, `shaharlar`, `davlatlar` va `rasmlar[1:]` elementlariga `"soz": "Samarqand"` qo'shilsa, element diktor shu
so'zni aytgan paytda paydo bo'ladi (birinchi 3+ harf bo'yicha, qo'shimchalar hisobga olinadi: "Buxoroga" → "Buxoro").
Bu namunadagi asosiy usul: **nom aytildi — karta chiqdi**.

### Bir sahnada bir nechta rasm

```json
{ "matn": "Elchi G'arbga yo'l olgan. Uning safarlari yo'llarni ochgan.", "turi": "rasm",
  "rasmlar": [ { "prompt": "...", "kamera": "parallax" }, { "soz": "Uning", "prompt": "...", "kamera": "ongga" } ] }
```

### Xarita sahnalari

```json
{ "turi": "xarita", "xarita": {
    "davlatlar": [ { "nom": "O'zbekiston", "rang": "#F9B40C", "yorliq": true, "soz": "O'zbekiston" } ],
    "shaharlar": [ { "nom": "Samarqand", "lon": 66.96, "lat": 39.65, "soz": "Samarqand" } ],
    "yonalish": [[75.99, 39.47], [66.96, 39.65], [64.42, 39.77]],
    "kamera": { "markaz": [64.5, 41.5], "zoom": 5.3 } } }
```

- Davlat nomi: o'zbekcha (`remotion/src/xarita/davlatlar.json` lug'atida) yoki inglizcha Natural Earth nomi
  ("United Kingdom", "Dem. Rep. Congo"). Topilmasa, storyboard ogohlantiradi.
- `kamera` berilmasa — davlatlar (orollarsiz asosiy qismi) yoki nuqtalar kadrga avtomatik sig'diriladi.
- Ketma-ket xarita sahnalari **zanjirlanadi**: kamera oldingi davlatdan uchib keladi, oldingi davlatlar xira saqlanadi
  (`"saqlash": false` bilan o'chiriladi). Ular orasida `otish` avtomatik `kesim`.
- Zoom: 2 ≈ butun dunyo, 3 ≈ qit'a, 4 ≈ mintaqa, 5–6 ≈ davlat, 7–8 ≈ viloyat/shahar.
- Shahar koordinatalarini aniq yoz (o'nlik daraja, 2 xona yetarli).

## 2. Vaqtlarni hisoblash

- Sahna boshi = uning birinchi jumlasi boshlanishidan 0.12 s oldin (tasvir so'zdan sal oldin almashadi).
- Sahna oxiri = keyingi sahna boshi (bo'shliq yo'q). Birinchi sahna 0 dan, oxirgisi ovozdan keyin +1.4 s.
- `audio.json` bo'lmasa yoki jumlalar soni mos kelmasa — **taxminiy** vaqt (14 harf/s) va ogohlantirish.
- O'tishlar sahna chegarasida markazlashadi (masalan, `xira` 0.6 s: 0.3 s oldin – 0.3 s keyin).

## 3. Avtomatik qo'shiladigan narsalar

| Hodisa | Qo'shiladi |
|---|---|
| xarita sahnasi boshi (parvoz) | `whoosh` SFX |
| karta / shahar paydo bo'lishi | `pop` SFX |
| `xira`/`zoom`/`surish` o'tish | yengil `whoosh` |
| `whip` / `chaqnash` | `whoosh-qisqa` / `chaqnash` |
| `sarlavha` | `zarba` (boom) |
| `statistika`, `vaqt_chizigi` | `tik` |
| AI rasm | "AI TASVIR" / "AI REKONSTRUKSIYA" belgisi |

## 4. Storyboard ritm qoidalari

- 9:16 Shorts: sahna o'rtacha **3–5 s**, hech biri 9 s dan uzun emas (ogohlantirish beriladi).
- Har 1–2 s da yangi vizual hodisa: karta, shahar, chegara, raqam, kamera yo'nalishi o'zgarishi.
- Ketma-ket ikki sahna bir xil turdagi kamera harakatiga ega bo'lmasin (zoom_in → ongga → zoom_out → parallax).
- Xarita ↔ rasm almashinuvi: 2–3 xarita sahnasidan keyin rasm/infografika — "nafas olish" uchun.
- Hook sahnasi — eng dinamik (katta parvoz, marshrut chizilishi).

## 5. `storyboard.md` (11 ustun)

Har sahna uchun: 1) raqam, 2) vaqt oralig'i, 3) diktor matni, 4) ekrandagi tasvir, 5) rasm/video prompti, 6) kamera harakati,
7) animatsiya, 8) motion graphics, 9) o'tish effekti, 10) ovoz effektlari, 11) fon musiqasi. Shablon:
`templates/storyboard-shabloni.md`. Fayl avtomatik yoziladi — qo'lda tahrirlash shart emas, o'zgarish `sahna-rejasi.json` da
qilinadi va skript qayta ishga tushiriladi.
