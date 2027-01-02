# AI Trading Lab

10 ta yirik kriptovalyutani (BTC, ETH, SOL, ZEC, XRP, BNB, NEAR, DOGE, ADA, TRX) kuzatadigan, 1 soatlik shamlarni tahlil qiladigan va **50 dollarlik virtual balans** bilan demo savdo qiladigan laboratoriya.

> **Faqat demo.** Loyihada haqiqiy savdo moduli, birja hisobiga ulanish va API kalit maydoni yo'q. Strategiya foyda keltirishiga kafolat berilmaydi, bu moliyaviy maslahat emas.

## Muhim: backtest natijasi

Ikkala strategiya ham tarixiy ma'lumotda **zarar ko'rgan**. Ularni haqiqiy pul bilan ishlatish uchun asos yo'q.

| 10 coin, 30.03.2018 – 02.01.2027 | Tushganda olish (yoqilgan) | Trend (o'chirilgan) |
|---|---|---|
| Natija | **-22%** ($50 → $38.89) | **-78%** ($50 → $11.23) |
| Maksimal pasayish | 40.1% | 79.3% |
| Savdolar | 611 | 1448 |
| Win Rate | 57.9% | 33.1% |
| Profit Factor | 0.90 | 0.84 |

- Shu davrda BTC'ni shunchaki ushlab turish +593% bergan.
- "Tushganda olish" sinovi 2020-yilda to'xtagan: balans 41 dollardan tushgach, pozitsiya eng kichik buyurtmadan (5 dollar) kichik bo'lib qolgan.
- Uni 2023-yildan alohida $50 bilan boshlasak, 2026-yil oxirida $46.32 qoladi. Shundan 2026-yilning o'zida -$16.64.
- Qoida 66 ta variant ichidan tanlangan, shuning uchun uning raqamlari haqiqatdan yaxshiroq ko'rinishi mumkin.
- Coinlar bugungi yiriklaridan tanlangan, ya'ni ular omon qolganlar. Bu ham natijani bezaydi.

Hisobda har ijroda 0.1% komissiya va 0.05% slippage olingan. O'zingiz tekshirish uchun: `python backtest.py --days 3200`. Davr bugungi kundan orqaga sanaladi, shuning uchun raqamlar biroz farq qiladi.

## O'rnatish

Python 3.11 yoki undan yangisi kerak ([python.org](https://www.python.org/downloads/)). Windows'da o'rnatishda **Add Python to PATH** belgisini qo'ying.

**1-qadam.** Terminalda loyiha papkasiga kiring:

```bash
cd ai-trading-lab
```

**2-qadam.** Virtual muhit yarating va yoqing:

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

**3-qadam.** Kutubxonalarni o'rnating:

```bash
pip install -r requirements.txt
```

**4-qadam (ixtiyoriy).** Sozlamalarni o'zgartirmoqchi bo'lsangiz, `.env.example` faylidan `.env` nomli nusxa oling. Bu faylsiz ham hammasi ishlaydi.

## Ishga tushirish

```bash
python main.py --dashboard
```

Bot va panel birga ishga tushadi. Brauzer o'zi ochilmasa, <http://localhost:8501> ga kiring. To'xtatish: `Ctrl+C`.

| Buyruq | Vazifasi |
|---|---|
| `python main.py` | Faqat bot |
| `streamlit run dashboard.py` | Faqat panel (boshqa terminalda) |
| `python main.py --once` | Bitta tekshiruv va chiqish |
| `python backtest.py --days 1825` | 5 yillik tarixiy sinov |
| `python -m pytest` | Avtomatik testlar |

Bot birinchi ishga tushganda har coin uchun 365 kunlik tarixni yuklaydi, bu yarim daqiqacha olishi mumkin. Savdo faqat coin keskin tushganda ochiladi, tinch bozorda haftalab bo'lmasligi mumkin. Shuning uchun panel ko'p vaqt **WAIT** ko'rsatadi.

## Strategiya qoidalari

Signal faqat **yopilgan** 1 soatlik shamdan hisoblanadi.

### 1. Tushganda olish (yoqilgan)

- **Kirish:** coin 24 soatda 8% yoki undan ko'p tushsa.
- **Chiqish:** Stop-Loss 8%, Take-Profit 8%, RSI 14 55 dan oshsa yoki 10 kun o'tsa.
- Stop keng, shuning uchun 1% xavfni saqlash uchun pozitsiya kichik: 50 dollarda taxminan 6 dollar.
- Qo'lda demo xarid: `python main.py --buy DOGE`. Chiqish qoidalari bir xil.

### 2. Ushlab turish: aksiya va oltin (faqat buyruq bilan)

`python main.py --buy SPYB` kabi buyruq bilan olinadi, bot o'zi sotib olmaydi. Kodlar: `PAXG` (oltin), `SPYB` (S&P 500), `QQQB` (Nasdaq 100), `NVDAB` (Nvidia), `TSLAB` (Tesla), `AAPLB` (Apple), `GOOGLB` (Google).

- **Chiqish:** faqat Stop-Loss 8% yoki Take-Profit 20%.
- Bular Binance'dagi **tokenlar**, aksiyaning o'zi emas. Birja yopiq paytda (tunda, dam olish kuni) narxi haqiqiy aksiyadan farq qilishi mumkin.
- Aksiya tokenlari 2026-yilda chiqqan, tarixi qisqa. Shuning uchun bu usul backtestda sinalmagan.

### 3. Trend (o'chirilgan)

Sinovda katta zarar bergani uchun yangi savdo ochmaydi. Qaytarish: `config.py` da `ENTRY_STRATEGIES = (TREND, DIP)`.

| Signal | Kesishuv | RSI 14 tasdig'i |
|---|---|---|
| **BUY** | SMA 20 SMA 50 ni pastdan yuqoriga kesadi | 50 ≤ RSI ≤ 70 |
| **SELL** | SMA 20 SMA 50 ni yuqoridan pastga kesadi | 30 ≤ RSI ≤ 50 |
| **WAIT** | Kesishuv yo'q yoki RSI tasdiqlamadi | – |

Nega aynan shu chegaralar:

- **BUY uchun 50 dan yuqori:** o'sish kuchi pasayishdan ustun, ya'ni kesishuv yo'nalishi tasdiqlanadi.
- **BUY uchun 70 dan past:** bozor haddan tashqari ko'tarilib ketgan paytda kech kirishning oldi olinadi.
- **SELL uchun 50 dan past:** pasayish kuchi ustun.
- **SELL uchun 30 dan yuqori:** narx allaqachon keskin tushib bo'lgan paytda vahima bilan sotilmaydi. Bunda pozitsiyani Stop-Loss himoya qiladi.

RSI aynan kesishuv bo'lgan shamda tekshiriladi. Shu shamda tasdiqlanmasa, kesishuv o'tkazib yuboriladi. RSI Wilder usulida hisoblanadi. Chegaralar umumiy qabul qilingan darajalar, tarixga moslab tanlanmagan.

**SELL nimani anglatadi:** leverage va short yo'q, shuning uchun SELL faqat Trend usulida ochilgan pozitsiyani yopadi. Pozitsiya bo'lmasa, signal qayd etiladi, lekin savdo ochilmaydi.

## Xavfni boshqarish

- **Stop-Loss / Take-Profit:** "Tushganda olish" uchun 8% / 8%, Trend uchun 2% / 4%, kirish narxidan hisoblanadi.
- **Har savdoda xavf 1% dan oshmaydi.** Hajm shunday tanlanadiki, Stop-Loss ishlasa, komissiya va slippage bilan birga zarar kapitalning 1% idan oshmaydi. 50 dollarda bu 0.50 dollar, pozitsiya "Tushganda olish"da taxminan 6, Trend'da 22 dollar bo'ladi. Pozitsiya 5 dollardan kichik chiqsa, yangi savdo ochilmaydi: "Tushganda olish" uchun bu balans taxminan 41 dollardan tushganda sodir bo'ladi.
- **Istisno:** narx Stop-Loss'dan sakrab o'tsa, pozitsiya yomonroq narxda yopiladi va zarar 1% dan biroz oshishi mumkin. Haqiqiy bozorda ham shunday.
- **Har coinda bittadan pozitsiya.** Balans umumiy: naqd tugasa keyingi BUY o'tkazib yuboriladi. Har pozitsiyaning xavfi 1%, demak ular birga yo'qotsa zarar qo'shiladi. Bir coinda takroriy savdoni kod ham, bazaning o'zi ham taqiqlaydi.
- **Balansdan ortiq sarflab bo'lmaydi.** Naqd manfiyga tushishi baza darajasida bloklangan.

### Emergency Stop

Paneldagi qizil tugma yangi savdolarni darhol to'xtatadi. Ochiq pozitsiya saqlanadi, uning Stop-Loss, Take-Profit va SELL himoyasi ishlashda davom etadi. Holat qayta ishga tushirishdan keyin ham saqlanadi. Yoqish uchun **Savdoni davom ettirish** tugmasini bosib, tasdiqlang.

## Internet yoki bot uzilib qolsa

- **Bitta coin ma'lumoti kelmasa:** faqat o'sha coin o'tkazib yuboriladi, qolganlari ishlayveradi.
- **API umuman ishlamasa:** bot qulamaydi, **xavfsiz holatga** o'tadi, qaror qabul qilmaydi va har tekshiruvda qayta ulanib ko'radi. Xato logga yoziladi.
- **Aloqa qaytsa yoki bot qayta yoqilsa:** balans va pozitsiya bazadan tiklanadi. Uzilish vaqtidagi 1 daqiqalik shamlar ko'rib chiqiladi, Stop-Loss yoki Take-Profit tegilgan bo'lsa, pozitsiya o'sha narxda yopiladi.
- **O'tkazib yuborilgan BUY** 15 daqiqadan eski bo'lsa bajarilmaydi. **O'tkazib yuborilgan SELL** pozitsiyani joriy narxda yopadi.
- **Ikkinchi bot nusxasi** ishga tushmaydi.

## Haqiqiy savdo nega mumkin emas

- Tarmoqqa faqat `market_data.py` chiqadi, faqat `GET` so'rovi bilan, faqat `data-api.binance.vision` manziliga. Bu Binance'ning kalitsiz, bozor ma'lumoti beradigan ommaviy hosti.
- Ruxsat etilgan uchta yo'l: birja vaqti, narx va shamlar. Boshqasi kod darajasida rad etiladi.
- Loyihada birja SDK'si, imzolash kodi va kalit sozlamasi yo'q.
- `tests/test_safety.py` buni manba kodidan tekshiradi: kimdir savdo kutubxonasi yoki `POST` qo'shsa, test yiqiladi.

## Fayllar

| Fayl | Vazifasi |
|---|---|
| `main.py` | Botni ishga tushirish va asosiy sikl |
| `dashboard.py` | Streamlit paneli |
| `strategy.py`, `indicators.py` | Signal qoidalari, SMA va RSI |
| `paper_trading.py` | Virtual broker va savdo dvigateli |
| `risk_manager.py` | Pozitsiya hajmi, SL/TP, komissiya va slippage |
| `market_data.py` | Bozor ma'lumotini olish va tekshirish |
| `backtest.py` | Tarixiy sinov |
| `database.py` | SQLite bazasi |
| `logger.py`, `config.py` | Loglar va sozlamalar |
| `watch.py` | Soatlik bulut kuzatuvi va demo hisob nusxasi |
| `tests/` | Avtomatik testlar |

Ishlash paytida `data/trading_lab.db` (balans, savdolar, shamlar), `data/backtest_trades.csv` va `logs/` papkasi yaratiladi. Loglarda vaqt UTC, panelda Toshkent vaqti (`DISPLAY_TZ`).

**Demo hisobni noldan boshlash:** botni to'xtatib, `data` papkasini o'chiring. Butun savdo tarixi ham o'chadi.

## Simulyatsiya cheklovlari

- Backtestda signal keyingi shamning ochilish narxida bajariladi. Bitta shamda SL ham, TP ham tegilsa, SL birinchi deb olinadi.
- Slippage doimiy foiz. Keskin harakatda haqiqiy sirpanish kattaroq bo'lishi mumkin.
- Order book chuqurligi va qisman ijro hisobga olinmagan.
- Backtest drawdown'i soatlik yopilish narxlaridan hisoblanadi, sham ichidagi pasayish biroz chuqurroq bo'lishi mumkin.
- Binance tarixida 2018-yildan beri 10 coin bo'yicha jami 666 ta sham yo'q (asosan birja to'xtagan soatlar). Uzilish yaqinida signal berilmaydi.

## Muammolar

| Belgi | Yechim |
|---|---|
| Panelda "Bot ishlamayapti" | `python main.py` ni ishga tushiring |
| "Xavfsiz holat" uzoq davom etsa | Internetni va `data-api.binance.vision` ochilishini tekshiring |
| "Bot allaqachon ishlab turibdi" | Oldingi terminaldagi botni `Ctrl+C` bilan to'xtating |
| "Ishga tushmadi: ..." | Xabarda ko'rsatilgan `.env` qiymatini tuzating |
| 8501 porti band | `streamlit run dashboard.py --server.port 8502` |
