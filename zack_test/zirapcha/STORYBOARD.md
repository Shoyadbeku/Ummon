# Zirapcha (zanoza) — Zack D. Films uslubida (28.5 s, 9:16, 24 fps, 684 kadr)

Ovoz: foydalanuvchi yuklagan wav (`koinotdagi_ovoz_quyosh_aslida_qancha_jarang_studio_22.wav`, 28.4 s). Fayl nomi
koinot/quyosh haqida, lekin Whisper (`medium`, `language="uz"`, lotin `initial_prompt`, so'z vaqtlari) bilan
o'girilganda matn **yog'och zirapcha** haqida chiqdi — sahna ovoz matniga qarab qurildi. Subtitr yo'q.

Matn: «Qo'lingizga mayda yog'och zirapcha kirib, uni chiqarib olmasangiz, tanangiz darhol mudofaa rejimiga o'tadi.
Immunitet hujayralaringiz begona jismni o'rab olib, uni yo'q qilishga urinadi. Ammo yog'ochni eritib ololmaydi. Shunda
ular zirapcha atrofida yiringdan iborat bosim hosil qiladi. Bir necha kundan keyin bu bosim kuchayib, zirapchani
asta-sekin teri yuzasiga qarab itarib chiqaradi. Agar u juda chuqur kirgan bo'lsa, tanangiz uning atrofini qattiq
qobiq bilan o'rab, izolyatsiya qilib qo'yadi.»

Zack D. montaji: 12 ta kadr, har 1–4 s da kesish; kamera hech qachon bir joyda turmaydi (push-in, crash zoom,
aylanma, yonlama siljish, qo'l kamerasi silkinishi); zarbalarda oq/qizil chaqnash; past burchakdan keng ob'ektiv,
DOF, motion blur, AgX Punchy. Uch dunyo: **hovli** (kunduzi, eski taxtalar, Megan), **makro barmoq** (real o'lcham,
yog'och tolalari), **teri kesimi** (10x kattalashtirilgan: epidermis, derma, yog' qatlami, kapillyarlar,
immun hujayralar, yiring, qobiq).

| # | Kadrlar | Vaqt (s) | Ovoz | Kadr / kamera |
|---|---------|----------|------|---------------|
| 1 | 1–29 | 0.0–1.2 | "Qo'lingizga mayda" | **ILGAK**: o't ichidan (14 mm, past burchak) — Megan eski taxtalar uyumidan bittasini oladi; tez push-in |
| 2 | 30–58 | 1.2–2.4 | "yog'och zirapcha kirib" | **Makro**: barmoq yostig'i g'adir-budur taxta bo'ylab siljiydi, zirapcha teriga kiradi; crash zoom + oq chaqnash |
| 3 | 59–89 | 2.4–3.7 | "uni chiqarib olmasangiz" | Yuzga yaqin plan: Megan barmog'iga qaraydi (oldinda qo'l, orqa fon xira); yonlama siljish |
| 4 | 90–144 | 3.7–6.0 | "tanangiz darhol mudofaa rejimiga o'tadi" | **Kesim**: teri qatlamlari ichida qiya zirapcha; "darhol" da qizil chaqnash, kapillyarlar qizil "signal" bilan yonadi; zirapcha bo'ylab push-in |
| 5 | 145–201 | 6.0–8.4 | "Immunitet hujayralaringiz begona jismni o'rab olib" | Oq immun hujayralar kapillyarlardan chiqib zirapcha tomon suzadi va uni o'rab oladi; aylanma kamera |
| 6 | 202–248 | 8.4–10.3 | "uni yo'q qilishga urinadi" | Yaqin: hujayralar zirapchaga yopishib "tishlaydi" (pulsatsiya); qo'l kamerasi silkinishi |
| 7 | 249–302 | 10.3–12.6 | "Ammo yog'ochni eritib ololmaydi" | Yog'och tolalariga makro: hujayralar kuchsizlanib sarg'ayadi, zirapcha butun; sekin push-in |
| 8 | 303–386 | 12.6–16.1 | "Shunda ular zirapcha atrofida yiringdan iborat bosim hosil qiladi" | Kesim, keng: zirapcha atrofida sariq yiring pufagi o'sadi, teri yuzasi bo'rtadi; sekin aylanma |
| 9 | 387–448 | 16.1–18.7 | "Bir necha kundan keyin bu bosim kuchayib" | **Makro barmoq**: qizarib shishgan do'mboq, ostida qora zirapcha va sariq "bosh"; timelapse yorug'lik (kun-tun) |
| 10 | 449–528 | 18.7–22.0 | "zirapchani asta-sekin teri yuzasiga qarab itarib chiqaradi" | Kesim: yiring zirapchani yuqoriga itaradi, "chiqaradi" da uchi teridan chiqadi; crash zoom |
| 11 | 529–584 | 22.0–24.3 | "Agar u juda chuqur kirgan bo'lsa" | Kamera qatlamlar bo'ylab pastga sho'ng'iydi: yog' qatlamida chuqur zirapcha; "chuqur" da qizil chaqnash |
| 12 | 585–684 | 24.3–28.5 | "tanangiz uning atrofini qattiq qobiq bilan o'rab, izolyatsiya qilib qo'yadi" | Oqish tolali qobiq zirapchani boshidan oxirigacha o'rab, "qamab" qo'yadi; sekin orqaga tortilish |

Manbalar: Mixamo (HF `Linzhan/Mixamo-Animations-Characters`): Megan; harakat `Lifting` ("Pick Up Object And Examine").
Poly Haven (CC0): HDRI `garden_nook`, teksturalar `leafy_grass`, `old_planks_02`, `brown_planks_04`, modellar
`WoodenTable_02`, `handsaw_wood`, `garden_gloves_01`, `grass_medium_01`. Makro barmoq va teri materiallari:
`zack_test/burish/parts.py`; kesim, hujayralar, yiring, qobiq: Python kodi bilan (`zirapcha.py`).
Render 432x768 (40%), ffmpeg bilan 1080x1920 ga kattalashtiriladi; tovush effektlari sintez qilinadi (`sfx.py`).
