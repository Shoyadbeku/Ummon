# YouTube yuklab olish hisoboti

Sana: 2026-12-22. **Natija: birorta YouTube videosi yuklab olinmadi.** Yakuniy videoda harakatli YouTube parchasi yo‘q; o‘rniga o‘sha videolarning YouTube ochiq ko‘rsatadigan haqiqiy kadrlari (`i.ytimg.com`, still) ishlatilgan.

| Usul | Nima qilindi | Natija |
|---|---|---|
| snapyt.app | 15 dan ortiq havola sayt interfeysi orqali joylandi | Havola tahlil qilinadi, lekin fayl serveri 503 (`no_route`, `yt_403`) yoki “We could not prepare this download” qaytaradi |
| savefrom.net | Berilgan sahifa ochildi | Xizmat AQShda to‘xtatilgani haqidagi e’lon; ish muhiti serveri AQShda deb aniqlangan |
| vd6s.me | 1 havola, 2 urinish | Cloudflare Turnstile tekshiruvi o‘tmadi, fayl berilmadi |
| snapwc.com | 4 havola: PRWPSg6UBxA, ZtAan9N3gEY, 9N3z8RlyXtU, 4whXArgQAU8 | Sifatlar ro‘yxati chiqadi, fayl ochilganda Google serveri 403 qaytaradi |
| cobalt.tools | 1 havola | Cloudflare Turnstile tekshiruvi o‘tmadi, fayl berilmadi |

Mintaqaviy cheklov, robot tekshiruvi yoki YouTube rad javobini chetlab o‘tish (proksi, boshqa yuklovchi dasturlar, ekran yozuvi) **qo‘llanmadi**.

## Kliplarni keyin qo‘shish
1. Videoni qonuniy yo‘l bilan oling va kerakli 2–5 soniyani kesib, `Remotion_Project/public/clips/<alias>_<n>.mp4` qilib saqlang (alias: `tools/sources.json`).
2. `tools/clips.json` ga yozing, masalan `{"car:1": {"in": 42.0, "dur": 4.5, "fit": "cover"}}`.
3. `tools/plan.py`, `tools/render.mjs`, `finish.sh`, `tools/reports.py` ni qayta ishga tushiring.
