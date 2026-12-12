---
name: xarita-video
description: "Har bir davlatning mashhur X i" turidagi vertikal (9:16) xarita-video uchun ssenariy, sahna rejasi, rasm/video promptlari va montaj ko'rsatmalarini tayyorlaydi. Foydalanuvchi "xarita video", "har bir davlatning ...", "davlatlar va ularning serial/taom/brend/futbolchisi", Shorts/Reels/TikTok uchun xaritali video, ssenariy yoki rasm prompt so'raganda ishlating.
---

# Xarita-video skill ("Har bir davlatning eng mashhur ...")

Bu skill quyidagi formatdagi 30–60 soniyalik vertikal videoni noldan tayyorlash uchun
kerakli hamma narsani yozib beradi: **ssenariy (ovoz matni) → sahna rejasi (taymkod bilan) →
rasm promptlari → montaj ko'rsatmalari → sarlavha/hashtag**.

## Namuna videoning formati (andoza)

| Element | Qanday ko'rinadi |
|---|---|
| O'lcham | 720×1280 yoki 1080×1920, 30 fps, 9:16 vertikal |
| Davomiylik | ~37 s (30–45 s ideal) |
| Fon | Realistik sun'iy yo'ldosh xaritasi (to'q-ko'k okean, yashil/qum rangli quruqlik) |
| Davlat | Chegarasi oq ingichka chiziq, ichi **yorqin to'q rang** bilan bo'yalgan (sariq, binafsha, to'q qizil, ko'k, pushti) — har davlatga boshqa rang |
| Kamera | Bir davlatdan keyingisiga silliq "uchib o'tish" (pan + zoom), har davlatda sekin zoom-in |
| Kartochka | Poster ~ ekran kengligining 40–45%, burchaklari yumaloq, kuchli soya, biroz 3D. Pastdan/markazdan "pop" (scale 0.8→1.0) bo'lib chiqadi, keyingisi kelganda yuqoriga surilib ketadi |
| Subtitr | Ekranning ~60% balandligida, oq qalin shrift (Montserrat/Poppins ExtraBold), qora yupqa kontur, **bitta so'z** birdaniga (word-by-word) |
| Ovoz | Tez, quvnoq diktor; har bir davlat 2–5 s; orqada yengil trend musiqa |
| Struktura | `[Davlat] da/ning ... [A], [B] va [C] bor.` → keyingi davlat → ... → **oxirgi savol** |
| Yakun | Kamera katta xaritaga uzoqlashadi + tomoshabinning davlati haqida savol ("Lekin India ke paas kya hai?") → izohlarni portlatadi |

Asl namuna tartibi: AQSh → Buyuk Britaniya → Ispaniya → Germaniya → Fransiya → Turkiya →
Eron → Rossiya → Yaponiya → Koreya → yakuniy savol (Hindiston). Batafsil tahlil va
o'zbekcha tayyor namuna: `references/namuna.md`.

## Ish tartibi

1. **Mavzuni aniqlang.** Agar foydalanuvchi aytmagan bo'lsa, so'ramasdan mantiqiy standart oling:
   mavzu = foydalanuvchi aytgani (serial, film, taom, futbolchi, mashina brendi, multfilm, qo'shiqchi...),
   til = o'zbek (lotin), davomiylik = 35–40 s, davlatlar = 8–10 ta.
2. **Davlatlar va elementlarni tanlang.** Qoidalar:
   - Har davlatga 1–5 ta element; eng tanilgani birinchi. Jami 20–30 ta kartochka.
   - Faktlar to'g'ri bo'lsin (asar shu davlatda ishlab chiqarilgan). Shubhali bo'lsa WebSearch qiling.
   - Geografik mantiqiy yo'l: g'arbdan sharqqa (Amerika → Yevropa → Yaqin Sharq → Osiyo), kamera sakramasin.
   - Oxiriga **tomoshabin auditoriyasiga yaqin** davlatni savol qilib qoldiring (o'zbek auditoriyasi uchun —
     "Lekin O'zbekistonda nima bor?"). Bu izoh yozishga undaydi — formatning asosiy "hook"i.
3. **Ssenariyni yozing** (pastdagi shablon). Har bir so'z = bitta subtitr kadri, shuning uchun gaplar qisqa.
   Tezlik: ~2,7–3 so'z/soniya. 37 s ≈ 100–110 so'z.
4. **Sahna rejasini** taymkod bilan jadval qiling (har sahna: vaqt, xarita/kamera, davlat rangi, kartochkalar, subtitr so'zlari).
5. **Rasm promptlarini** yozing (pastdagi andozalar): har davlat uchun xarita kadri + har element uchun kartochka.
6. **Montaj ko'rsatmasi, ovoz (TTS) sozlamalari, sarlavha, tavsif, hashtaglar** bering.
7. Natijani foydalanuvchi so'rasa faylga yozing: `ssenariylar/<mavzu>_xarita.md` (markdown, quyidagi chiqish shabloni bo'yicha).

## Ssenariy shabloni

```
[HOOK 0–2 s]   (ixtiyoriy) "Har bir davlatning eng mashhur seriali!"
[1-davlat]     "Amerikada — Breaking Bad, Stranger Things, Wednesday, Prison Break va Simpsonlar bor."
[2-davlat]     "Angliyada — Peaky Blinders, Sherlock, Adolescence va Mister Bin."
...
[N-davlat]     "Koreyada — Squid Game va Solo Leveling."
[YAKUN]        "Lekin O'zbekistonda nima bor? Izohda yozing!"
```
Uslub: davlat nomi → elementlar ro'yxati → "bor". Har 3–4 davlatda gap tuzilishini biroz o'zgartiring
("…ning faxri —", "…da esa —") lekin ritm buzilmasin. Pauza yo'q, tez temp.

## Rasm promptlari andozalari

> Rasmlar Midjourney / DALL·E / Ideogram / Leonardo / Flux yoki Kling/Runway (video) uchun inglizcha yoziladi.
> Har promptga `--ar 9:16` (Midjourney) yoki "vertical 9:16" qo'shing.

**A. Xarita fon kadri (har davlat uchun bittadan):**
```
Ultra-realistic satellite map of [REGION] viewed from above, NASA Blue Marble style, deep teal ocean,
natural green and desert-beige land, thin crisp white country borders, [COUNTRY] fully filled with a
bold flat [COLOR] overlay with subtle texture, [COUNTRY] centered in frame, no labels, no text,
cinematic, high detail, vertical 9:16
```
Rang tavsiyasi: AQSh — saffron yellow (#FFB000), Britaniya — vivid purple (#9B30FF),
Ispaniya — lemon yellow (#FFD700), Germaniya — dark crimson (#8B0000), Fransiya — royal blue (#3050E0),
Turkiya/Eron — lavender purple (#9A6BFF), Rossiya — indigo (#5B3FC4), Yaponiya — orchid pink (#E070E0),
Koreya — sky blue (#3A7BD5). Qo'shni davlatlar ketma-ket kelsa, keskin farqli rang tanlang.

**B. Yakuniy keng kadr:**
```
Ultra-realistic satellite view of [Asia / whole world], NASA Blue Marble style, no highlighted
countries, no labels, soft lighting, vertical 9:16
```

**C. Kartochka (poster) — AI bilan yaratiladi (har bir element uchun alohida prompt yozing):**

Har bir serial/film/element uchun uning **tanilib turadigan belgilarini** (rang palitrasi, kiyim,
joy, buyumlar, kayfiyat, janr) tasvirlab, sarlavhasini pastga yozdiring. Tomoshabin bir qarashda
tanishi kerak. Andoza:
```
Cinematic vertical poster card for the series "[TITLE]": [ICONIC SCENE — setting, signature costume
or object, color palette, mood], dramatic lighting, rich saturated colors, centered composition,
bold title text "[TITLE]" at the bottom in [FONT STYLE matching the show], movie-poster style,
rounded corners, 2:3 aspect ratio
```
Qoidalar:
- Real aktyorlarning yuzini so'ramang ("Bryan Cranston" kabi ism yozmang) — personajni orqadan,
  siluetda, niqobda yoki umumiy tasvirda bering. Anime/multfilm uchun "fan-art style" + personajning
  tashqi belgilari (soch rangi, kiyim, qurol) yetarli.
- Rasmiy posterni piksel-bapiksel ko'chirishni so'ramang — o'sha kayfiyatdagi **yangi** kompozitsiya.
- Sarlavha matni AI'da buzilsa, matnsiz yarating va nomni montajda qo'shing (prompt oxiriga
  "no text" yozing).
- Bitta videoda barcha kartochkalar bir xil uslubda bo'lsin (bir xil yorug'lik, ramka, sifat so'zlari).
- Tayyor namunalar: `references/kartochka-promptlar.md`.

**D. (Ixtiyoriy) AI-video prompt (Kling / Runway / Veo) — xarita harakati uchun:**
```
Smooth cinematic drone-style camera glide over a satellite map from [COUNTRY A] to [COUNTRY B],
[COUNTRY B] glows and fills with bold [COLOR] overlay, slow push-in zoom, no text, vertical 9:16, 3 seconds
```

## Montaj ko'rsatmasi (CapCut / Premiere / After Effects)

1. Loyiha 1080×1920, 30 fps. Ovozni birinchi qo'ying (TTS yoki o'zingiz yozing).
2. **Xarita:** bitta katta dunyo xaritasi (yoki Google Earth Studio / mapchart.net + sun'iy yo'ldosh fon)
   ustida keyframe bilan pan/zoom. Davlat bo'yog'i — alohida PNG qatlam (opacity 0→85%, 0.3 s).
   Google Earth Studio bo'lsa — kamera "fly-to" animatsiyasini eksport qiling.
3. **Kartochka:** poster → yumaloq burchak (radius ~4%), oq/kulrang 2px chegara, drop shadow
   (qora, 60%, blur 25, offset 10px). Animatsiya: scale 80%→105%→100% (0.25 s, ease-out) + opacity.
   Keyingi kartochka kelganda oldingisi yuqoriga 35% suriladi va kichrayadi (stack effekti).
   Kartochka chiqish vaqti = diktor o'sha nomni aytgan so'z bilan bir xil kadrda.
4. **Subtitr:** CapCut "Auto captions" → uslub: bitta so'z, oq, ExtraBold, qora kontur 3px,
   o'lcham ~7% ekran kengligi, joy — ekran balandligining 58–62%.
5. **Ovoz/musiqa:** musiqa -18…-22 dB, diktor 0 dB atrofida. Har kartochka chiqishiga yengil "whoosh/pop" SFX.
6. **Yakun:** oxirgi 3 s kamera uzoqlashadi, savol subtitri, video loopga mos tugasin (birinchi kadrga o'xshash).

## Ovoz (TTS) sozlamalari
- ElevenLabs / CapCut TTS: energik erkak yoki ayol ovoz, tezlik 1.1–1.2x, stability ~40%.
- O'zbek tili uchun: matnni lotincha yozing, chet nomlarni talaffuzga moslang
  (masalan "Stranger Things" → "Streynjer Tings") — alohida "TTS uchun" ustunida bering.

## Chiqish shabloni (foydalanuvchiga beriladigan javob)

```markdown
# [Mavzu] — xarita video
**Davomiylik:** ~__ s | **Til:** __ | **Format:** 9:16

## 1. Ssenariy (ovoz matni)
[to'liq matn, bitta abzas]

## 2. Sahna rejasi
| # | Vaqt | Davlat (rang) | Kamera | Kartochkalar | Subtitr so'zlari |
|---|------|---------------|--------|--------------|------------------|

## 3. Rasm promptlari
### Xarita kadrlari
1. [Davlat] — `prompt`
### Kartochkalar
1. [Nomi] — `AI prompt`
### Yakuniy kadr — `prompt`

## 4. Montaj ko'rsatmasi (qisqa, shu videoga xos)
## 5. TTS matni (talaffuz moslangan)
## 6. Sarlavha, tavsif, 10–15 hashtag, pin qilinadigan izoh
```

## Mavzu g'oyalari (shu format bilan)
Har bir davlatning: eng mashhur seriali · multfilmi · milliy taomi · futbolchisi · mashina brendi ·
qo'shiqchisi · ichimligi · mobil o'yini · YouTuberi · shahar ramzi · shirinligi · milliy hayvoni.
O'zbek auditoriyasi uchun yakuniy savol doim: "Lekin O'zbekistonda nima? Izohda yozing!"
