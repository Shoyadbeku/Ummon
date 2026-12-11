# Sifat hisoboti (Quality Report)

## Texnik ko'rsatkichlar (ffprobe / ebur128 bilan o'lchangan)
| Parametr | Talab | Natija |
|---|---|---|
| O'lcham | 1080×1920 (9:16) | ✅ 1080×1920 |
| FPS | 30 | ✅ 30/1 |
| Video kodek | H.264 | ✅ H.264 High, yuv420p, ~6.0 Mbit/s, `+faststart` |
| Audio kodek | AAC | ✅ AAC-LC, 48 kHz, stereo, 256 kbit/s |
| Davomiylik | — | 91.1 s (ovoz 89.47 s + 1.5 s yakuniy kadr) |
| Loudness | ≈ −14 LUFS (ijtimoiy tarmoqlar) | ✅ −14.0 LUFS integrated, True Peak ≤ −1.5 dBTP (loudnorm, 2 o'tish) |
| Qora/bo'sh kadrlar | yo'q | ✅ `blackdetect` hech narsa topmadi |
| Fayl hajmi | — | 71.6 MB |

## Nima bajarildi
- **Transkripsiya:** faster-whisper large-v3, so'z darajasidagi vaqt belgilari bilan. Matn qo'lda o'zbek imlosiga keltirildi (`Subtitles.srt`, 40 ta qator).
- **Ovoz:** foydalanuvchining asl ovozi saqlandi. Manba allaqachon studiya sifatida edi (shovqin darajasi −inf), shuning uchun shovqin tozalash yengil qilindi. Keyin EQ, de-esser va kompressor qo'llandi. Sun'iy ovoz **ishlatilmadi**.
- **Video:** 43 ta kadr, hammasi Zohid ishtirokidagi YouTube materiallaridan (snapyt.app orqali yuklangan). Stock-video va begona joylar ishlatilmadi. Har bir kadrning boshi, o'rtasi va oxiri ko'rib chiqildi. Begona odamlar tushgan kadrlar almashtirildi (s09, s12, s20, s37, s43).
- **Grafika:** 40 ta kinetik matn yoki motion-grafika voqeasi ovozga so'z darajasida sinxronlangan. Ular orasida 13–14 yosh, 500+ va 2+ oy hisoblagichlari, 2007/2018 yil tasmasi, kunduz/kecha split-ekran, «UMMON» suv-logotip, trek-list, EKG, glitch, iqtibos kartasi va Humo Arena xarita belgisi bor. Hamma matn safe-zonada (y ≈ 250–1500 px; pastki 380 px va o'ng 140 px bo'sh).
- **Ovoz dizayni:** Mixkit musiqasi (−20 LUFS gacha tekislangan) ovoz ostida 0.06–0.35 gain bilan ishlatildi. Halokat va koma qismida musiqa deyarli o'chiriladi. 23 ta SFX bor. 77.6–85.6 s oralig'ida konsertning haqiqiy zal ovozi qo'shilgan.
- **Hook:** 0-kadrda oq chaqnash, impact va «U SAN'ATKORLAR OILASIDA TUG'ILMAGAN» yozuvi chiqadi.

## Ma'lum cheklovlar (halol)
1. **Manba sifati:** quyidagi manbalar 720p: eEQwn_9ITUY, lQQZylttjEU va R_Php9OrsM8. gPC0Y8gpQbM esa 360p (s10–s11, sahna ekranidagi arxiv kadrlar). 9:16 ga kesilganda bu kadrlar 1080p kadrlardan yumshoqroq ko'rinadi. s10–s11 atayin "frame" rejimida (xira fon va markaziy panel) berilgan.
2. **Transkripsiyada noaniq so'zlar:**
   - «daftarga»: Whisper buni aniq tanimadi. Ekranda bu so'z alohida yozilmagan, faqat daftar tasviri bor.
   - Uchinchi qo'shiq nomi «Qanday unutding»: ovozda "Kanday unut(t)ing" deb eshitiladi. Ekranda «QANDAY UNUTDING» deb berildi. Agar asl nomi boshqacha bo'lsa, `src/ZohidUmmon.tsx` da bir qatorni o'zgartirish kifoya.
3. **Ekrandagi qo'shimcha ma'lumot:** «TOSHKENT» so'zi ovozda aytilmagan. Bu Humo Arena joylashgan shahar sifatida xarita belgisiga qo'shilgan. Boshqa barcha raqam va faktlar faqat ovozdan olingan.
4. **Identifikatsiya:** Zohid quyidagi kadrlar bo'yicha aniqlandi: lQQZ videosidagi lower-third ("ZOHID – Xonanda, 'Ummon' guruhi asoschisi"), Navo afsonasi va rasmiy «Dil» klipi. «Ana endi yig'la» (2016) konsertidagi bej kostyumli yosh xonanda Zohid deb qabul qilindi. Konsert videolarida yonida o'tirgan ikkinchi a'zo kadrlardan chiqarib tashlangan.
5. **Ba'zi kadrlarda chetda boshqa odamlar qisman bor:**
   - s31 va s33: Zohid nogironlar aravachasida, yonida Kamola va yordamchi bor.
   - s38–s43: sahna ortidagi katta ekranda tomoshabinlar ko'rinadi.
   - s40–s41: zal (telefon chiroqlari), yuzlar ajratib bo'lmaydigan darajada.
   - s26–s27: IIV yangiligining kirill yozuvi ko'rinadi.
6. **Yuklab bo'lmagan material:** 2018 yilgi intervyu (zzkriT2vQUc). snapyt.app ikki marta "aborted" xatosini berdi.
7. **Mualliflik huquqi:** video materiallar uchinchi shaxslarga tegishli (`Media_Sources.md`). Platformalarda Content ID da'vosi bo'lishi mumkin. Ruxsat masalasi foydalanuvchi zimmasida.
8. **Subtitrlar** videoga yoqib qo'yilmagan, chunki brifda "shart emas" deyilgan. Ular faqat alohida `Subtitles.srt` sifatida berilgan.
9. Musiqa va ovoz balansi o'lchov va vizual tekshiruv asosida sozlandi. Uni quloq bilan yakuniy tinglash imkoni bo'lmadi, shuning uchun telefonda bir marta tinglab ko'rishni tavsiya qilaman.
