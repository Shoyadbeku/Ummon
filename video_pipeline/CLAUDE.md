# Claude uchun: yangi xarita-video yasash tartibi

Foydalanuvchi ovoz fayli (va ba'zan matn) yuboradi va "video qil" deydi. Hamma narsani shu pipeline bilan qil. Foydalanuvchi bilan o'zbek tilida (lotin) gaplash.

## Foydalanuvchi talablari (har videoda)

- Subtitr **yo'q** (`"subtitles": false`). Ekranda sarlavha yoki yozuv ham yo'q.
- Boshida **vizual hook**: birinchi kadrdanoq kartochkalar kollaji chiqadi va kamera kosmosdan birinchi davlatga sho'ng'iydi (`hook.collages`, `start: 0`, `into: true`, `count: 10`).
- O'tish tovushlari yoqilgan (standart). Fayl hajmi kichik (standart `--crf 25 --maxrate 3M`).
- Rasmlarni qayerdan bo'lsa ham olish mumkin, mualliflik huquqi uchun foydalanuvchi o'zi javob beradi.
- Natijani `SendUserFile` bilan yubor.

## Qadamlar

1. **Ish papkasi:** `input/`ni yarat (yoki scratchpad'da alohida papka) va ovozni `voice.*` nomi bilan ko'chir.
2. **Matn:** foydalanuvchi matn bergan bo'lsa, `matn.txt`ga yoz. Bermagan bo'lsa, ovozni tanib ol: `vp.speech.transcribe(..., model="medium", language="uz")`. Matnni o'zing to'g'ri o'zbekcha qilib tikla va noaniq nomlarni foydalanuvchiga ayt.
3. **`script.json`:**
   - davlatlar `iso` kodi bilan;
   - odam yoki brendlar `people` ro'yxatida, har biriga ovozda aniq aytiladigan so'z bilan `say` ber;
   - kartochka maydonlari: `fit: "auto"`, `bg: "auto"`;
   - rasm topilmasa: `image: null` va `bg`/`fg` rang;
   - butun video uchun `"subtitles": false` va `hook`;
   - bitta davlatli videoda `aliases`ga birinchi gapdagi so'zni qo'sh (masalan "xaritadagi") va yakunga `outro` qo'sh.

   Namuna: `example/script.json`.
4. **Rasmlar:** `wiki.json` faylini yoz (kalit → inglizcha Vikipediya sarlavhasi), keyin `python tools/wiki_images.py wiki.json <papka>/images` ni ishga tushir. Kalitlar `images/<kalit>.img` yo'llariga mos bo'lsin. Natijani kontakt-varaq qilib ko'zdan kechir: rasm noto'g'ri chiqishi mumkin (masalan Volvo o'rniga Ford logotipi).
5. **Tekshiruv:** `python make_video.py --input <papka> --output <papka>/out --model medium --res 720 --preview`. Konsoldagi vaqtlar ovozga mosligini va PNG kadrlarni tekshir.
6. **Render:** `python make_video.py --input <papka> --output <papka>/out --model medium`. 1 daqiqalik video taxminan 6 daqiqa davom etadi, shuning uchun uni fonda ishga tushir.
7. Pipeline kodini o'zgartirsang, commit qilib, ishlayotgan branch'ga push qil.

## Ma'lum muammolar

- Whisper o'zbekchani yomon taniydi. `transcribe` ovozni pauzalardan bo'ladi, bir necha tilda urinib ko'radi va matnga eng yaqin natijani tanlaydi. Shuning uchun `matn.txt` bo'lsa, natija ancha yaxshi chiqadi.
- Vikipediya ko'pincha 429 (so'rov cheklovi) qaytaradi: skript o'zi kutib qayta urinadi. So'rovlarga soxta brauzer (User-Agent) nomini qo'yma.
- Video tavsifiga yozilishi kerak: "Xarita: Esri, Maxar, Earthstar Geographics".
