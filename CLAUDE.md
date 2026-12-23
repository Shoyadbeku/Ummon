# Ummon: ish qoidalari

## MAJBURIY: video telefon galereyasida ko'rinishi shart
Foydalanuvchi buni bir necha marta qattiq aytgan. Galereyada ko'rinmaydigan video tayyor hisoblanmaydi.

1. Har qanday mp4 faqat `video_yigish.sh` bilan yig'iladi (repo ildizida):
   `./video_yigish.sh kadrlar/f%04d.jpg mix.wav video_4k.mp4`
2. Yuborishdan oldin yakuniy fayl tekshiriladi: `./video_yigish.sh --tekshir video_4k.mp4`. `TAYYOR` chiqmasa, video yuborilmaydi.
3. `video_yigish.sh` bu branchda bo'lmasa, sozlamalar shular: H.264 High, **level 5.1** (`-profile:v high -level:v 5.1 -refs 4`), yuv420p, bt709, `avc1` teg, 30 fps, AAC stereo 48 kHz, `creation_time`, `+faststart`, 100 MB dan kichik.

Sababi: `-level` berilmasa va `-tune animation` ishlatilsa, x264 4K videoni level 6.0 qilib chiqaradi. Ko'p telefon buni qo'llamaydi va galereya videoni ko'rsatmasligi mumkin. `kuldon_qoidasi_4k.mp4` va `suv_hiylasi_4k.mp4` ning birinchi nusxasi shunday chiqqan.

## Multfilm-short
Qo'llanma: `suv_hiylasi/QOLLANMA.md`.
