# Vizual uslub qo'llanmasi

Namunaviy video (`namuna/`) haqiqiy kadrlar asosida tahlil qilindi: `video-tahlil.py`, `kadr-ajratish.py`, `audio-tahlil.py`
va qo'lda kadrma-kadr ko'rish. Bu qo'llanma — har qanday mavzuda shu uslubni qayta yaratish qoidalari.

## 1. Namunaning texnik pasporti

| Parametr | Qiymat |
|---|---|
| Davomiylik | 37.5 s |
| O'lcham | 720×1280 — **vertikal 9:16** (biz 1080×1920 da chiqaramiz) |
| FPS | 30 |
| Video | H.264 High, yuv420p, ~2.2 Mbit/s |
| Audio | HE-AAC, 44.1 kHz stereo, −14.6 LUFS, true peak −0.6 dBFS, LRA 2.7 LU |
| Diktor | hind tilida, tez sur'at, ro'yxat ritmi ("America ke paas Breaking Bad, Game of Thrones … hai. UK ke paas …") |
| Fon musiqasi | butun video davomida, nutqdan ~15 dB past, pauzalarda ham eshitiladi |

## 2. Kompozitsiya va kadr

- **Yagona dunyo:** butun video bitta uzluksiz sun'iy yo'ldosh xaritasi ichida o'tadi. Keskin kesimlar soni — **1 ta**
  (37 s ichida). Bu tomoshabinga "bitta sayohat" hissini beradi va e'tiborni ushlab turadi.
- **Markaziy kompozitsiya:** asosiy obyekt (davlat, kartochka) kadr markazida, vertikal bo'yicha 40–45% balandlikda.
  Pastki 25% — subtitr uchun "xavfsiz" zona, yuqori 10% — telefon interfeysi uchun bo'sh.
- **Kamera burchagi:** doimo yuqoridan (top-down, "xudo ko'zi"). Perspektiv qiyshayish yo'q — tekis Mercator xarita.
- **Masshtab:** mamlakat kadrni ~60% egallaguncha yaqinlashiladi (`davlatlargaKamera`, `toldirish = 0.6`).

## 3. Kamera harakati (o'lchangan)

`video-tahlil.py` natijasi: kameraning **87%** vaqti harakatda. Har bir davlatga o'tish:

1. **Uchish (0.9–1.2 s):** van Wijk "smooth zoom" egri chizig'i — avval uzoqlashadi (−15…−20 %/s), yangi davlat tomon
   suriladi (40–150 % kadr eni/s), keyin yaqinlashadi (+20…+50 %/s). Remotion: `d3-interpolate.interpolateZoom`.
2. **Push-in (qolgan vaqt):** sekin yaqinlashish (+0.22 zoom darajasi butun sahna davomida). Kamera hech qachon to'xtamaydi.
3. **Davlatlar orasida o'tish effekti yo'q** — `otish: "kesim"`, chunki kamera parvozi o'zi o'tish vazifasini bajaradi.

## 4. Davlatni ajratib ko'rsatish

| Bosqich | Vaqt (yetib kelgandan keyin) | Tafsilot |
|---|---|---|
| Kontur | 0–0.7 s | oq, 3 px (1080p), yengil oq "glow", chiziq chizilib boradi (stroke-dashoffset) |
| Chaqnash | ~0.45 s | oq qatlam 0→50%→0 (0.25 s) |
| To'ldirish | 0.25–0.75 s | to'yingan rang, `hard-light` aralashma — xarita teksturasi rang ostidan ko'rinadi |
| Saqlanish | keyingi sahnalarda | 42% shaffoflik, kontur 50% — "bosib o'tilgan yo'l" xotirasi |

**Palitra (namunadan o'lchangan):** `#F9B40C` sariq-to'q sariq · `#8B3DFF` binafsha · `#F5D20A` limon · `#8E1414` to'q qizil ·
`#2F5BFF` ko'k · `#A06BFF` och binafsha · `#5B3FD9` indigo · `#E78BF0` pushti. Qo'shni davlatlar har xil rangda bo'lsin.

**Xarita rangi:** okean to'q ko'k-yashil (`#052C3E`–`#214760`), quruqlik tabiiy (cho'l — qum rang, o'rmon — to'q yashil).
NASA Blue Marble plitkalariga `hue-rotate(-14deg) saturate(0.95) contrast(1.08) brightness(0.84)` filtri qo'llanadi.

## 5. Kartochkalar (poster/rasm kartalari)

- Nisbat ≈ 2:3, balandlik: 9:16 da kadrning 34%, 16:9 da 58%.
- Ramka: 7 px to'q (`#1b1b1d`), burchak radiusi eni ×7%, ichki yaltirash (bevel) + ichki soya.
- Soya: o'ng-pastga (18, 26) px, blur 28 px, 65% qora.
- **Kirish:** nomi aytilgan so'zda (`"soz"`) pastdan +35% balandlikdan sakrab chiqadi, masshtab 0.75→1, −8° burilishdan 0° ga,
  0.5 s, `easeOutExpo`. Tovush: `pop`.
- **Yangi karta kelganda:** eskisi 0.62 masshtabga kichrayib chap-yuqoriga, undan oldingisi o'ng-yuqoriga (0.5) suriladi,
  uchinchisi kadrdan chiqib ketadi.

## 6. Tipografiya

- Shrift: **Inter** (ExtraBold 800 / Black 900) — loyiha ichida, internet kerak emas.
- **Subtitr (9:16):** bitta so'z, 76 px (1080 en), oq, 3 px qora kontur + soya, kadr balandligining 72% ida.
  Har so'z 0.12 s "pop" (0.82→1 masshtab). Bu namunadagi uslubning aynan o'zi.
- **Subtitr (16:9):** ≤7 so'zli qator, 54 px, hozir aytilayotgan so'z aksent rangda (`#F9B40C`).
- **Davlat nomi:** BOSH HARFLAR, Black 900, harf oralig'i 4 px, soya bilan, davlat markazida.
- **Shahar yorlig'i:** to'q yarim shaffof "pill", chapda 5 px sariq chiziq, yonida pulsatsiyalanuvchi nuqta.

## 7. Yorug'lik va rang

O'rtacha yorug'lik 0.39, kontrast (std) 0.23, to'yinganlik 0.64 — yorqin, to'yingan, lekin qorong'i fon ustida.
AI rasmlar uchun: iliq kino yorug'ligi, tabiiy ranglar, yengil tuman. Barcha sahnalar ustida: 7% plyonka donadorligi va
vinyetka (chetlar 42% qorong'i).

## 8. Tomoshabinni ushlab turish usullari

1. **Birinchi kadrda harakat** — video statik kadr bilan boshlanmaydi (kamera darhol uchadi).
2. **Ro'yxat ritmi** — har 0.5–1.5 s yangi nom → yangi karta → yangi tovush.
3. **"Ochiq halqa"** — oxirida savol yoki to'xtatilgan gap ("Lekin India ke paas…") — keyingi videoga qiziqish.
4. **Doimiy harakat** — muzlagan kadr 2.5 s dan oshmaydi (`sifat-tekshirish.py` tekshiradi).
5. **Rang xotirasi** — bosib o'tilgan davlatlar xira bo'yalgan holda qoladi, tomoshabin "xaritani to'ldirish"ni kuzatadi.

## 9. Uslubni boshqa mavzularga moslash

| Mavzu turi | Asosiy sahna | Qo'shimcha |
|---|---|---|
| Geografik solishtirish ("har davlatda …") | xarita + kartochkalar | namunaning aynan o'zi |
| Tarix (imperiya, yo'l, urush) | xarita + yo'nalish + shaharlar | vaqt chizig'i, AI rekonstruksiya rasmlari |
| Biografiya | rasm (Ken Burns) | xarita (tug'ilgan joy), vaqt chizig'i, iqtibos (manbali) |
| Iqtisod/statistika | statistika, diagramma | xarita (davlatlar bo'yicha), kartochkalar |
| Yangiliklar/jurnalistika | xarita + rasm/arxiv video | yorliq (joy, sana), manba belgisi |

Har qanday mavzuda saqlanadigan DNK: xarita/kamera harakati, so'zga sinxron elementlar, bitta so'zli subtitr (9:16),
to'yingan palitra, Inter Black tipografiya, −14 LUFS ovoz.
