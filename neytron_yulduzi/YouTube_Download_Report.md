# YouTube qidiruvi va yuklab olish hisoboti

## Qisqacha

- **snapyt.app ishlatilmadi. YouTube’dan hech qanday video yuklab olinmadi.**
- Audiodagi asosiy real shaxs (B. F. Skinner) va uning tajribalarining **asl manbalari** Internet Archive’da topildi. Ular arxivning o‘zidan to‘g‘ridan-to‘g‘ri yuklab olindi.

## Nega snapyt.app ishlatilmadi

1. snapyt.app — YouTube’ning rasmiy yuklab olish vositasi emas, uchinchi tomon “ripper” sayti. YouTube Foydalanish shartlari kontentni YouTube’ning o‘zi bergan funksiyalardan tashqari yuklab olishni, huquq egasining ruxsatisiz, taqiqlaydi. Topshiriqning o‘zida ham “texnik himoya yoki platforma cheklovlarini chetlab o‘tma” deyilgan. Shuning uchun bu yo‘l tanlanmadi.
2. YouTube’dagi Skinner haqidagi kadrlarning aksariyati boshqa kanallar tomonidan qayta yuklangan nusxalar (masalan, CBS 1959 dasturi). Asl manbani **original arxivdan** olish mualliflikni to‘g‘ri ko‘rsatish uchun ham ishonchliroq.
3. Muhim: men YouTube’da sahifama-sahifa qidiruv o‘tkazmadim va nomzod havolalar ro‘yxatini tuzmadim. Tekshirilmagan havolalarni “manba” sifatida qo‘shish noto‘g‘ri bo‘lardi.

## Haqiqatda bajarilgan qidiruv va yuklab olish

| Manba | Qidiruv so‘zlari | Topilgan va tekshirilgan |
|---|---|---|
| Internet Archive (advancedsearch API) | `skinner pigeon`, `b.f. skinner`, `skinner operant conditioning`, `roulette`, `slot machine`, `casino las vegas` | `bf-skinner-project-orcon`, `bf-skinner-learning-and-behavior-1959`, `behaviortheoryinpractice2` (+ boshqa Skinner filmlari) |
| Wikimedia Commons (API) | `B. F. Skinner`, `Skinner box`, `Las Vegas casino interior`, `casino gaming floor slot machines`, `Casino Monte-Carlo 1900`, `roulette wheel single zero`, `casino chips stack`, `roulette table casino photo` | 15+ fotosurat, litsenziyasi bilan |
| Library of Congress, Openverse | Las Vegas, Monte Carlo | Ushbu sessiya IP manzilidan HTTP 429 (rate limit) qaytardi. LoC suratlari Commons orqali olindi |
| Ilmiy adabiyot (veb-qidiruv) | near-miss fMRI, losses disguised as wins | Clark 2009 (Neuron), Dixon 2010 (Addiction) |

### Autentiklik tekshiruvi (Skinner kadrlari)

Har bir parchada Skinnerning shaxsi **filmning o‘z diktori matni** bilan tasdiqlandi. Diktor ovozi Whisper bilan transkripsiya qilindi:

- CBS 1959, 01:55: *“This is Dr. B. F. Skinner, professor of psychology at Harvard.”*
- Prentice-Hall 1966, 18:33: *“Dr. Skinner explains why.”*
- Prentice-Hall 1966, 15:28: o‘yin avtomati kadri ostida *“Human behavior is also maintained in strength on a variable ratio schedule.”*

Dastur boshlovchisi (Skinner emas) ko‘rinadigan kadrlar ataylab **tanlanmadi**, chunki uni Skinner deb adashtirish mumkin edi.

### Yuklab olish buyruqlari

```
curl -L -o orcon.mp4        https://archive.org/download/bf-skinner-project-orcon/BF%20Skinner%20Project%20Orcon.mp4
curl -L -o learning1959.mp4 "https://archive.org/download/bf-skinner-learning-and-behavior-1959/BF%20Skinner%20Learning%20and%20Behavior%20-%201959.mp4"
curl -L -o btip2.mp4        https://archive.org/download/behaviortheoryinpractice2/behaviortheoryinpractice2.mp4
```

Parchalar ffmpeg bilan kesildi: qora chiziqlar olib tashlandi, lanczos bilan 1080p ga masshtablandi, yengil denoise qilindi, audio o‘chirildi. Ro‘yxat va original timestamp’lar `YouTube_Footage_Sources.csv` faylida.

## Montajda ishlatilgan segmentlar

| Film | Parcha soni | Jami | Original ulushi |
|---|---|---|---|
| Project Orcon (NRL) | 2 | 4,4 s | public domain |
| Learning and Behavior (CBS, 1959) | 6 | 17,5 s | ≈1,1% |
| Behavior Theory in Practice II (1966) | 2 | 8,2 s | ≈0,6% |
