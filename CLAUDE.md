# Ummon: majburiy qoidalar

## Tayyor video telefon galereyasiga tushishi SHART

Foydalanuvchi buni bir necha marta qat'iy talab qilgan. Har bir yakuniy video uchun, qaysi papkada va qaysi usulda qilinganidan qat'i nazar:

1. Kadrlar va ovozni faqat `bash telefon_datchigi/yakunla.sh KADRLAR mix.wav NOM` bilan yig'ing. Qo'lda `ffmpeg` buyrug'i yozmang: `-level` va `-refs` siz `-tune animation` 2160x3840 videoda darajani 6.0 ga chiqarishi mumkin.
2. Chatga IKKALA faylni yuboring: `NOM_4k.mp4` (YouTube uchun) va `NOM_telefon.mp4` (1080x1920, galereya va Reels uchun).
3. Yuborishdan oldin `ffprobe` bilan tekshiring: H.264 daraja 5.1 dan oshmasin, `avc1`, yuv420p, bt709, stereo AAC 48 kHz, kadrlar soni to'g'ri, 100 MB dan kichik. Bir kadrni ochib, video tik turganini ko'ring.
4. Yangi ish boshqa branchdan boshlansa, shu fayl va `telefon_datchigi/yakunla.sh` ni ham o'sha branchga ko'chiring.

Batafsil: `telefon_datchigi/QOLLANMA.md`, "Telefon galereyasi" bo'limi.
