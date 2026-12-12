# Ssenariy yozish qo'llanmasi

Maqsad: diktor o'qishi uchun qulay, jurnalistik, faktlari tekshirilgan, birinchi soniyadan e'tiborni tortadigan matn.

## 1. Tadqiqot (yozishdan OLDIN)

1. Mavzuni 3–5 ta savolga bo'l: *Nima? Qachon? Qayerda? Kim? Nega muhim?*
2. WebSearch bilan har savolga kamida bitta ishonchli manba top. Ustuvorlik:
   rasmiy/xalqaro tashkilotlar (YuNESKO, BMT, hukumat saytlari) → ensiklopediyalar (Britannica, Wikipedia — faqat manbalari
   bilan) → ilmiy maqolalar, muzeylar → nufuzli OAV. Blog, forum, ijtimoiy tarmoq — manba emas.
3. Har faktni `ssenariy.md` dagi jadvalga yoz: *fakt · manba havolasi · holat (✅ tasdiqlandi / ⚠️ bahsli / ❌ topilmadi)*.
4. **❌ bo'lgan faktni ssenariyga kiritma.** ⚠️ bahsli faktni ehtiyotkor ifoda bilan ber ("an'anaga ko'ra", "taxminan",
   "tarixchilar fikricha", "ommalashtirgan").
5. Internet bo'lmasa — faqat umumiy, keng ma'lum faktlardan foydalan va foydalanuvchiga tekshirilmaganini ayt.

**Hech qachon:** o'ylab topilgan raqam, sana, iqtibos, suhbat, "olimlar aniqladi" kabi manbasiz da'vo.

## 2. Tuzilma (60 s Shorts uchun; uzunroq videoda nisbatlarni saqla)

| Qism | Ulush | 60 s da | Vazifa |
|---|---|---|---|
| HOOK | 8–10% | 0–5 s | ko'lam, paradoks, savol yoki kutilmagan fakt |
| Kirish | 10–15% | 5–14 s | mavzu nima, nega hozir |
| Asosiy qism | 55–60% | 14–48 s | 3–5 "bekat" (joy/voqea/shaxs), har biri 1–2 jumla |
| Burilish | 10% | 48–55 s | yangi burchak, bugungi ahamiyat |
| Yakun | 8–10% | 55–62 s | xulosa yoki ochiq savol (keyingi qism) |

## 3. HOOK formulalari (birinchi 5–15 s)

- **Ko'lam:** "Ikki ming yil oldin bitta yo'l uchta qit'ani bog'lagan."
- **Paradoks:** "Bu shahar ikki marta yer bilan yakson qilingan — va ikki marta ham qayta tug'ilgan."
- **Savol:** "Nega dunyoning eng boy shahri bir kechada bo'shab qoldi?"
- **Ro'yxat (namuna uslubi):** "Amerikada — X, Y, Z. Angliyada — A, B. Lekin O'zbekistonda…"
- **Raqam:** "2750 yil. Samarqand shuncha vaqtdan beri…"

Hook birinchi jumlada bo'lsin; salomlashish, "bugun sizga aytib beraman" kabi kirish so'zlari **taqiqlanadi**.

## 4. Diktor uchun yozish qoidalari

- Jumla uzunligi: **8–16 so'z**. Bitta jumla — bitta fikr — bitta vizual.
- Raqamlarni o'qilishi oson yoz: "2750 yillik", "miloddan avvalgi ikkinchi asrda" (rim raqamlari va qisqartmalar yo'q).
- Chet nomlarni o'zbekcha talaffuzda: Si'an, Chjan Szyan, Rixtgofen. Kerak bo'lsa birinchi marta izoh ber.
- Faol nisbat: "Karvonlar yetib kelgan", "yetkazib berilgan" emas.
- Takrorlardan qoch: bir so'z ketma-ket 2 jumlada kelmasin (sinonim yoki olmosh).
- O'tish so'zlari: *Keyin, Shu vaqtda, Biroq, Aynan shu yerda, Oradan … yil o'tib, Bugun esa*.
- Har jumla vizual tasavvur qilinadigan bo'lsin — "nima ko'rsatamiz?" degan savolga javob bo'lmasa, jumlani qayta yoz.
- Tabiiy, inson yozgandek: sun'iy pafos, "ajoyib", "hayratlanarli" kabi bo'sh sifatlardan qoch — faktning o'zi hayratlantirsin.

## 5. Ohang

Jurnalistik-hujjatli: xotirjam, ishonchli, sirli. Baho bermasdan ko'rsat. Siyosiy/diniy mavzularda — neytral, manbali,
barcha tomonlar. Tirik shaxslar haqida — faqat tasdiqlangan ommaviy faktlar.

## 6. Format (`ssenariy.md`)

```
**[VIZUAL BELGI — qisqa tavsif]**
DIKTOR: Jumla. Jumla.
```

`[...]` va `#` sarlavhalar diktor matniga kirmaydi (`audio-tahlil.py jumlalarga_ajrat` ularni olib tashlaydi). Yakuniy diktor
matni `sahna-rejasi.json` dagi `matn` maydonlaridan yig'iladi — ssenariy bilan bir xil bo'lishi shart.

## 7. Tekshiruv ro'yxati

- [ ] Hook ≤ 5 s, birinchi jumlada
- [ ] Har fakt jadvalda manbasi bilan; ❌ faktlar yo'q
- [ ] Iqtiboslar faqat manbali (aks holda — yo'q)
- [ ] Jumlalar 8–16 so'z, ovoz chiqarib o'qib ko'rildi
- [ ] Har bo'lim orasida o'tish so'zi
- [ ] Yakun kuchli: xulosa yoki ochiq savol
- [ ] Uzunlik: o'zbekcha diktor ~2.2–2.6 so'z/s → 60 s ≈ 130–150 so'z
