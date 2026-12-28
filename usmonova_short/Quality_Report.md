# Sifat hisoboti

## Yakuniy fayl
1080×1920 (9:16), 30 fps, 78,9 s (2367 kadr), H.264 High L4.1 + AAC 48 kHz stereo. Telefon galereyasi tekshiruvi (`video_yigish.sh --tekshir`) o‘tkazildi.

## Tekshiruv
| # | Nima | Usul | Natija |
|---|---|---|---|
| 1 | Hook | 0–3 s kadrlari | «ONASI» birinchi kadrdayoq ko‘rinadi; 3,3 s ichida 3 ta kadr |
| 2 | Kadr almashinuvi | timeline | 45 kadr, o‘rtacha 1,75 s; kadr ichida qo‘shimcha matn/grafika harakati |
| 3 | Qora / qotgan kadr | ffmpeg blackdetect, freezedetect | topilmadi |
| 4 | Ovoz–tasvir mosligi | asl ovoz bilan korrelyatsiya, 1/30/70-soniyalar | siljish 0,1 ms dan kam |
| 5 | Balandlik | EBU R128 | −14,0 LUFS, cho‘qqi −2,9 dBFS, kesilish yo‘q |
| 6 | Musiqa ovozni bosmaydimi | RMS farqi | musiqa ovozdan o‘rtacha ~12 dB past (gap paytidagi pasaytirishgacha) |
| 7 | Matnlar | 0,33 s qadamli kadr varaqasi | kesilgan yoki imlo xatoli yozuv topilmadi |
| 8 | Subtitr | — | videoga yozilmagan, alohida SRT |

Tekshiruv o‘lchov va kadr varaqalari orqali bajarildi; video real telefonda va quloq bilan **sinab ko‘rilmagan**.

## 2-versiyada nima o‘zgardi
Birinchi versiya «lavha + katta so‘z» shaklida edi va promptga to‘liq mos emasdi. Qayta qurildi:
- 14 ta yangi original sahna va lavhalar ustida 6 ta yangi grafika (taqvim, to‘lqin, mini-xarita, tablo, oyna yorig‘i, imzo).
- Motiv: «Yulduz» (ona) va uning soyasidagi qiz; shajara boshida 1 farzand, oxirida 5 farzand.
- Qahramonlar kadrdan kesib olinib, 2.5D qatlamlarga joylandi.
- Yulduz va eshik shaklidagi niqobli o‘tishlar; uchta lavhada speed ramp.
- Musiqa ikki joyda ataylab to‘xtaydi («Qizi esa…», «qattiqqo‘l»); har sahnaning o‘z tovushi bor.

## Ma’lum kamchiliklar
- 1988–1995-yilgi arxivlar past sifatli; kattalashtirilgani uchun yumshoq ko‘rinadi.
- Bolalikdagi ovqatlanish sahnalari hujjatli emas, «Onam» klipidan (ekranda yozilgan).
- Shajaradagi besh doira ramziy belgi, bolalarning o‘zi emas. Bilet, tablo va ism kartasi haqiqiy hujjat emas, grafika.
- Navo TV ko‘rsatuvining asl lavhasi topilmadi, o‘rniga grafika ishlatildi.
- Sherborne kadrlari zamonaviy, 1990-yillar emas; Vinehall ham.
- 70,7 s atrofidagi bir so‘z («estrada») noaniq eshitiladi, SRT’da taxmin qilingan.
- Musiqa kod bilan sintez qilingan, jonli yozuv emas.

## Faktlar
Daryo.uz va Wikipedia bilan mos: tug‘ilgan sana, ismi Hakimova, yolg‘iz farzand, 8 yoshdagi duet, Vinehall/Sherborne, 2001-yil, huquqshunoslik.
Tasdiqlanmadi: **besh farzand** (bir manba uch o‘g‘il deydi), Navo TV’dagi gap, liboslar sovg‘asi. Matn sizniki bo‘lgani uchun o‘zgartirilmadi.
Manbalar: https://daryo.uz/2025/04/08/nilufar-usmonova-38-yoshda/ · https://en.wikipedia.org/wiki/Nilufar_Usmonova

## Mualliflik huquqi
Klip va konsert lavhalarining egalari ruxsat bermagan. Asl ovozi ishlatilmagan, lekin Content ID tasvirni ham tanishi mumkin. To‘liq ro‘yxat: `Media_Sources.md`.
