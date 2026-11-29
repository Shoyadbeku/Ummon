# «Farg'onadagi 7 daqiqa» — Neftchi chempionligi (yangiliklar reportaji)

Muallif ovozi (4:42, `Neytron_yulduzining_aql_bovar_qilmas_og'irligi_SadoStudio 12.wav` —
fayl nomi boshqa mavzuni bildirsa ham, ichida 28-noyabr 2026, Superliga 29-tur,
«Neftchi» 2:2 «Dinamo» haqidagi matn bor) asosida tayyorlangan montaj.

## Natija

| Fayl | Tavsif |
|---|---|
| `neftchi_chempion_1080p.mp4` | Tayyor video, YouTube uchun asosiy: 1920×1080, 25 fps, H.264 (~5 Mbit/s) + AAC 320k, −14 LUFS, 175 MB. GitHub'ning 100 MB cheklovi sababli repoda yo'q — chatda alohida yuborilgan |
| `neftchi_chempion_1080p_web.mp4` | Repodagi siqilgan nusxa (2.35 Mbit/s, 89 MB) |
| `neftchi_chempion.srt` / `.txt` | Tuzatilgan o'zbekcha subtitr va matn (YouTube'ga alohida yuklash uchun) |
| `storyboard.md` | 69 ta kadr: timecode, ovoz matni, material havolasi, ekrandagi manba |
| `youtube_description.txt` | YouTube description: bo'limlar (chapters) va to'liq manbalar ro'yxati |
| `edit.py`, `engine.py`, `graphics.py`, `audio.py` | Tahrirlanadigan loyiha: timeline, grafikalar, audio mix |

### Nega 4K emas, 1080p
Topilgan eng sifatli manbalar 1920×1080 (ko'pchiligi 848×476 efir parchasi va 720×1280
telefon videolari). 4K ga cho'zish sifat qo'shmaydi, faqat fayl hajmini oshiradi.
Shu sabab loyiha 1080p/25fps da izchil qilingan. 4K kerak bo'lsa: `engine.py` dagi
`W, H` ni 3840×2160 ga o'zgartirib qayta render qilish mumkin (upscale bo'ladi).

## Materiallar qayerdan olindi

**YouTube'dan yuklab bo'lmadi.** Bulut serveri IP manzili YouTube tomonidan
bloklangan («Sign in to confirm you're not a bot»): yt-dlp bilan 4 xil klient
sinab ko'rildi, Invidious/Piped vositachilari ham 403/522 qaytardi.
Snyapp va shunga o'xshash saytlar ham shu serverdan ishlagani uchun natija bir xil.

Shuning uchun real lavhalar **ochiq Telegram kanallaridan** olindi. O'yin
lavhalarining asl manbasi — UZPFL (Superliga efiri); u lavhalar ekranda
asl UZPFL hisob tablosi bilan ko'rinadi.

| Material | Manba (asl muallif) | Havola |
|---|---|---|
| 0:1, Dumbuya 43' | UZPFL efiri | https://t.me/DinamoSamarqand/19230 |
| 0:2, Dumbuya 44' + tablo 44:30 | UZPFL efiri | https://t.me/DinamoSamarqand/19235 |
| 55' qo'l o'yini, VAR, 57' penalti, Iskanderov | UZPFL efiri | https://t.me/championatasia/236588 |
| Qizilqum — Paxtakor lavhalari | UZPFL efiri | https://t.me/OZBEK_FUTBOLI/99324 , /99328 |
| Kubok topshirish, avtobus, chempionlar | UZPFL (UZSL) | https://t.me/Neftchi_PFK/11871 , /11872 , /11873 |
| Stadion, o'yin oldidan, muxlislar bayrami | Championat.asia | https://t.me/championatasia/236563 , /236613 , /236616 |
| O'yinchilar kelishi, o'yin suratlari | Tolibjon Qosimov / Championat.asia | https://t.me/championatasia/236536 , /236546 , /236570 , /236580 , /236589 |
| Yakuniy hushtakdan keyingi suratlar | Jahongir Fayzullayev / Championat.asia | https://t.me/championatasia/236598 |
| Salyut, kubok, sahna | Championat.asia | https://t.me/championatasia/236621 |
| Ismoilov tayinlovi, matbuot anjumani, kartochka | «Neftchi» PFK matbuot xizmati | https://t.me/Neftchi_PFK/10797 , /10821 , /10863 |
| 2025-yil chempionlik paradi | «Neftchi» PFK matbuot xizmati | https://t.me/Neftchi_PFK/10654 |
| OChL Elit: Neftchi 2:2 Al-Hilol | OChL efiri (kadrda Saudiya sport telekanali logosi) / Telegram @Neftchi_PFK | https://t.me/Neftchi_PFK/11845 , /11847 |
| «Dinamo» iqtibosi | «Dinamo» rasmiy kanali | https://t.me/DinamoSamarqand/19258 |
| Turnir jadvali (29-turdan oldin) | UZPFL | https://t.me/Neftchi_PFK/11857 |
| Xarita konturlari | Natural Earth — **public domain** | https://www.naturalearthdata.com |
| Musiqa, SFX | `audio.py` da sintez qilingan **original** | — |

### Litsenziya bo'yicha ochiq gap
- Musiqa, effektlar, xarita va barcha grafikalar — xavfsiz (original yoki public domain).
- **Qolgan barcha video va suratlar mualliflik huquqi bilan himoyalangan** (UZPFL,
  Championat.asia, klub matbuot xizmatlari). Ochiq litsenziyali muqobili yo'q —
  bu voqeani faqat shu manbalar suratga olgan.
- Ular jurnalistik foydalanish tamoyiliga yaqin tarzda ishlatildi: qisqa parchalar
  (efir parchalari 2–5.5 s; faqat yakuniy fondagi avtobus videosi 13.6 s, sekinlashtirilgan va xiralashtirilgan), ustida mustaqil sharh, grafikalar va manba yozuvi.
- Bu Content ID da'vosi yoki strike bo'lmasligiga **kafolat emas**. Eng katta xavf —
  UZPFL efir parchalari (17 ta kadr, jami ~51 s; ularning 11 tasi bitta 57-daqiqa lavhasidan). Xavfni kamaytirish uchun UZPFL yoki Championat.asia
  dan ruxsat so'rash mumkin.

## Hali ham YouTube'dan qo'shish mumkin bo'lgan materiallar
Siz o'zingiz (Snyapp va h.k.) yuklab, iCloud orqali yuborsangiz, montajga qo'shaman:

| Nima | Havola | Qayerga |
|---|---|---|
| 90+7' penalti (Telegram'da «Media is too big» — olinmadi) | https://t.me/Neftchi_PFK/11862 yoki https://t.me/OZBEK_FUTBOLI/99338 | 01:53–02:08 (hozir surat + grafika) |
| O'yinning to'liq jonli efiri | https://www.youtube.com/live/K5H9sobXvYI | 90+7 va Jumayev yiqilgan lahza |
| Highlights | https://youtu.be/0WRkgViMIB8 | istalgan joy |
| Farg'onadan reportaj (Championat.asia) | https://youtu.be/6mhoA-XJHkg | 03:30 muxlislar bo'limi |

## Faktlar tekshiruvi
Tasdiqlangan (rasmiy postlar/hisobotlar): 28.11.2026, 29-tur, «Istiqlol» stadioni;
Dumbuya 43' va 44'; Iskanderov 57' (pen) va 90+7' (pen); 2:2; 29-turdan oldin Neftchi 64,
Paxtakor 59 ochko; Paxtakor Qizilqumni 2:1 yutdi (16:15, bir vaqtda); Neftchi — 7-marta
chempion; 2025-yilda ham 29-turda (4:1 Qizilqum, 22.11.2025) chempion bo'lgan;
Ismoilov 2-dekabr 2025 da tayinlangan, oldin U-17 terma jamoasini Osiyo chempionligiga olib chiqqan;
OChL Elit: Neftchi 2:2 Al-Hilol.

**Tekshirib bo'lmagan (faqat ovozli matnda bor):**
- «Rasmiy jonli efir bir kechada yarim milliondan ortiq ko'rish to'pladi» — YouTube bloklangani
  sabab raqam tekshirilmadi. Ekranda «500 000+» ko'rsatilgan; yuklashdan oldin tekshiring.
- «34 yoshli Ismoilov — eng yosh chempion murabbiy (Tribuna.uz)» — Championat.asia ham
  «eng yosh» deydi, lekin yosh raqami tekshirilmadi.
- 105–110 s dagi Asilbek Jumayev lahzasining videosi yo'q; ekranda shu o'yinning umumiy surati
  bor (Jumayev deb belgilanmagan). 109.8 s va 8.9 s dagi VAR kadri 57-daqiqadagi ko'rikdan
  (ekranda shunday yozilgan).

## Qayta yig'ish
```bash
# media/tg (videolar), media/ph (suratlar), geo/ (Natural Earth) papkalari kerak
python3 audio.py VOICE.wav mix.wav            # ovoz tozalash + musiqa + ducking, -14 LUFS
python3 edit.py video.mp4 [boshi oxiri]        # kadrlar render (bo'laklab parallel ham mumkin)
ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest out.mp4
python3 subtitles.py neftchi_chempion.srt
python3 storyboard.py
```
Kanal belgisi `engine.py` → `channel_bug()` da («SADO STUDIO» — fayl nomidan olingan;
kerak bo'lsa o'zgartiring).
