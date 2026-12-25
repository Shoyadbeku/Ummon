"""Transkripsiyadan (so'z vaqtlari whisper large-v3-turbo) Subtitles.srt yozadi."""
import sys
R=[(0.00,3.20,"U bolaligida devorga bir qizning\nismini yozib qo‘ygan."),
(3.60,7.00,"Yillar o‘tib, aynan shu qiz\nuning turmush o‘rtog‘i bo‘ldi."),
(7.40,9.85,"Alisher ukasi bilan o‘ynab yurib,\ndevorga"),
(9.86,13.42,"“Alisher va Nigora” degan\nismlarni yozib qo‘ygan."),
(13.62,15.48,"Sababini o‘zi ham bilmaydi,"),
(15.50,18.94,"lekin buvisi bu yozuv o‘chib\nketmasligini juda xohlagan."),
(19.34,23.16,"Oradan ancha yillar o‘tib, to‘y oldidan\nuyga usta chaqirishgan."),
(23.50,27.50,"Usta bechora bilmasdan devorning\naynan o‘sha joyini bo‘yab yuborgan"),
(27.52,30.50,"va o‘sha kun uning oxirgi\nish kuni bo‘lgan."),
(30.90,35.28,"Eng qizig‘i, Alisherning hayoti haqiqatan\nham Nigora bilan bog‘landi."),
(35.58,38.12,"Bu buvi uning eng katta muxlisi edi."),
(38.50,40.60,"U san’atkorlarning oldiga borib,"),
(40.62,44.60,"“Nabiramga ham navbat beringlar,\novozi juda shirali”, deb maqtardi."),
(44.74,48.60,"Buvisi ayollar gashtagiga,\nhatto sanatoriyga borsa ham,"),
(48.62,52.38,"uni qo‘lidan yetaklab yuradigan\nnabira Alisher bo‘lgan."),
(52.56,54.60,"U 10 yoshida Toshkentga kelgan"),
(54.62,58.04,"va tengdoshlaridan ancha oldin\nmustaqil hayot boshlagan."),
(58.20,62.16,"Keyin esa taqdir uni Ozodbek\nNazarbekov bilan uchrashtirdi."),
(62.48,66.74,"Uning aytishicha, ustozi bilan oyoq\nva kiyim o‘lchamlari bir xil bo‘lgan."),
(67.10,69.84,"Bu “Meni kechir” klipini\nolishda ham asqotgan."),
(70.28,71.34,"Va yana bir sir:"),
(71.78,75.64,"Alisher Fayz 12 yil davomida\nqo‘l telefoni ishlatmagan."),
(75.88,79.44,"Sizningcha, bu shunchaki\ntasodifmi yoki taqdir?"),
(79.64,80.90,"Izohlarda yozing.")]
f=lambda t:f"{int(t//3600):02}:{int(t%3600//60):02}:{int(t%60):02},{round(t%1*1000):03}"
open(sys.argv[1],'w').write("\n".join(f"{i}\n{f(a)} --> {f(b)}\n{x}\n" for i,(a,b,x) in enumerate(R,1)))
