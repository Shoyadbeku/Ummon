# Sifat hisoboti

**Format:** 1920×1080 (16:9), 30 fps, H.264 + AAC, davomiyligi 10:29.5 (original audio bilan bir xil). 1080p versiya GitHub chegarasi sababli 4 bo'lakka bo'lingan (`Final_Video_part0..3.mp4`, ketma-ket ko'riladi). Yuqori sifatli to'liq fayl (CRF 20, 1.6 GB) sessiya muhitida `video_project/out/Final_Video.mp4` da qoldi; qayta yaratish: `tools/render_chunks.sh`.

## Tekshiruv natijalari
| Tekshiruv | Natija |
|---|---|
| Qora ekranlar | Faqat 2 ta: 34.1–34.5 s (tutun) va 233.7–236.1 s ("qorong'ulikka singib ketishdi" — ataylab qorong'i kadr) |
| Ovoz balansi | −14.0 LUFS, true-peak −2.8 dBFS, LRA 2.8 LU; musiqa nutq paytida avtomatik pasayadi (ducking) |
| Ovoz | Original ovoz saqlandi (shovqin kamaytirish, EQ, de-esser, kompressor); sun'iy ovoz yo'q |
| Takroriy lavhalar | Har bir Mixkit lavha 1 martadan; takror yo'q (249 shot) |
| Ritm | O'rtacha shot ~2.5 s, 1–3 s ichida vizual yangilanish |
| Subtitr | 512 ta qisqa blok burn-in + `Subtitles.srt` (153 qator) |
| Matn o'qilishi | Mobil/1080p ekranda sinab ko'rildi, matn ostida qora kontur |

## Ochiq kamchiliklar (bajarilmagan yoki cheklangan)
1. **Real arxiv/joy suratlari yo'q.** Wikimedia Commons IP bo'yicha 429 qaytardi; 12 ta joy boshqa Mixkit lavha bilan almashtirildi. Barcha lavhalar illyustrativ stock — Niteroy yoki 1966 yilning haqiqiy materiali emas.
2. YouTube/VK/X/Facebook/Rutube videolari olinmadi (litsenziyasi tekshirib bo'lmadi). 4K manba yo'q (Mixkit 1080p).
3. **Transkripsiya aniq emas.** Whisper o'zbekchani noaniq eshitdi; matnni men hikoya mazmuniga qarab tuzatdim. Shubhali joylar: "ho'l sochiq" (99.7 s), sotuvchi bilan epizod (220 s), "niqob signali" (150 s), ismlarning imlosi. Iltimos, tinglab tekshiring — tuzatsangiz `data/captions.tsv` ni o'zgartirib qayta render qilish mumkin.
4. Qo'rg'oshin niqob grafikasi sodda (Remotion SVG), ba'zi kadrlarda "tabassumga" o'xshab ketadi.
5. Ba'zi lavhalar mazmunan taxminiy mos (masalan, "oilasini unutib qo'yadi" ustida axlat qutilari).
6. Musiqa va SFX tinglab sinab ko'rilmadi (men eshita olmayman): faqat o'lchovlar (LUFS/peak) tekshirildi. 4.5 s dan tez-tez emas SFX qo'yilgan, lekin ortiqcha bo'lsa `tools/mix_audio.py` dagi gain/oraliqni sozlang.
7. Hook ovozdagi birinchi gapga (sana) asoslangan; ovozda yo'q fakt qo'shilmagan. 10:29 davomiylik Shorts uchun uzun (original audio uzunligiga moslandi).
