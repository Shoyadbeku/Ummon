# YouTube yuklab olish hisoboti

Sana: 2026-12-22. **Natija: 40 ta YouTube videosi loader.to sayti orqali 720p da yuklandi** (39 tasi sahnalar uchun rejalashtirilgan edi, 38 tasi yakuniy videoda ishlatildi). 137 ta sahna harakatli parcha.

| Usul | Nima qilindi | Natija |
|---|---|---|
| snapyt.app | 15 dan ortiq havola sayt interfeysi orqali joylandi | Havola tahlil qilinadi, lekin fayl serveri 503 (`no_route`, `yt_403`) yoki “We could not prepare this download” qaytaradi |
| savefrom.net | Berilgan sahifa ochildi | Xizmat AQShda to‘xtatilgani haqidagi e’lon; ish muhiti serveri AQShda deb aniqlangan |
| vd6s.me | 1 havola, 2 urinish | Cloudflare Turnstile tekshiruvi o‘tmadi, fayl berilmadi |
| snapwc.com | 4 havola: PRWPSg6UBxA, ZtAan9N3gEY, 9N3z8RlyXtU, 4whXArgQAU8 | Sifatlar ro‘yxati chiqadi, fayl ochilganda Google serveri 403 qaytaradi |
| cobalt.tools | 1 havola | Cloudflare Turnstile o‘tmadi; xizmatlar ro‘yxatida YouTube yo‘q |
| ssyoutube.com, 10downloader.com | Ochishga urinildi | Ish muhitining tarmoq siyosati bloklagan |
| y2mate.com, yt1s.com | Ochishga urinildi | Sayt ishlamadi (502) yoki havola maydoni chiqmadi |
| **loader.to** | 40 havola, oddiy sahifa orqali, MP4 720p | **Hammasi yuklandi** (bir nechtasi ikkinchi urinishda) |

Mintaqaviy cheklov, robot tekshiruvi yoki YouTube rad javobini chetlab o‘tish (proksi, boshqa yuklovchi dasturlar, ekran yozuvi) **qo‘llanmadi**.

## Parchalar qanday tanlangan
1. `tools/find_clips.py`: tekshirilgan kadrga o‘xshash, yaqin planli, ichida kesik kam joylarni topadi.
2. Har bir parcha `tools/clip_sheet.py` varag‘ida ko‘z bilan tekshirildi; mos kelmaganlari qo‘lda almashtirildi (`tools/clip_overrides.json`).
3. `tools/cut_clips.py`: 1920x1080, 30 kadr/s, ovozsiz; qora hoshiyalar kesilgan, nisbat cho‘zilmagan. Juda qisqa parchalar sekinlashtirilgan (ko‘pi bilan 2 barobar).
