"""Build word-level captions from whisper segment timings + corrected Uzbek text."""
import json, os, re
D=os.path.dirname(__file__)
segs=json.load(open(os.path.join(D,"whisper_segments.json")))
txt=["Dehlidan Anqaragacha. Uning ismi Amir Temur.","U 1336-yilda Kesh shahri yaqinida tug'ilgan.",
"Bugun bu shahar Shahrisabz deb ataladi.","1370-yil atrofida u Movarounnahrni qo'lga oldi",
"va Samarqandni poytaxt qildi.","1398-yilda uning qo'shini Hindistonga kirib,","Dehlini egalladi.",
"Oradan to'rt yil o'tib, Anqara yaqinidagi jangda","Usmonli sultoni Boyazid I ni asirga oldi.",
"1404-yilda u Xitoyga yurish boshladi.","Biroq 1405-yil fevralida yo'lda O'tror shahrida vafot etdi.",
"Uning nabirasi Ulug'bek keyinchalik Samarqandda","mashhur rasadxona qurdirdi.",
"Avlodi Bobur esa 1526-yilda Hindistonda","Boburiylar imperiyasiga asos soldi.",
"Bugun Samarqand YUNESKO merosi ro'yxatida,","Temur esa shu shahardagi Go'ri Amir maqbarasida yotibdi.",
"Ammo bunday ulkan imperiya bor-yo'g'i 35 yilda qanday qurildi?","Bu haqda..."]
KEY=re.compile(r"(\d{3,4}|Temur|Amir|Samarqand|Dehli|Anqara|Kesh|Shahrisabz|Movarounnahr|Hindiston|Boyazid|Xitoy|O'tror|Ulug'bek|Bobur|YUNESKO|Go'ri|imperiya|35)",re.I)
words=[]
for (s0,s1,_),t in zip(segs,txt):
    ws=t.split(); L=sum(len(x)+1 for x in ws); cur=s0
    for x in ws:
        e=cur+(s1-s0)*(len(x)+1)/L
        words.append({"t":round(cur,3),"e":round(e,3),"w":x,"k":bool(KEY.search(x))})
        cur=e
# group into chunks of <=3 words, break after punctuation
chunks=[];cur=[]
for w in words:
    cur.append(w)
    if len(cur)==3 or w["w"][-1] in ".,?!" :
        chunks.append(cur);cur=[]
if cur: chunks.append(cur)
json.dump({"words":words,"chunks":[[words.index(w) for w in c] for c in chunks]},open(os.path.join(D,"..","src","captions.json"),"w"),ensure_ascii=False)
print(len(words),len(chunks)); print([w for w in words if w["w"] in ("Amir","Temur.")])
