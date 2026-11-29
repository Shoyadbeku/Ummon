#!/usr/bin/env python3
"""Wikimedia Commons suratlarini yuklab, balandligi 2400px gacha kichraytiradi + attribution yozadi."""
import json, os, subprocess, time, urllib.request, urllib.parse, urllib.error
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA="UmmonShortsBot/1.0 (educational documentary video; github.com/shoyadbeku/ummon)"
cat=json.load(open(f"{ROOT}/data/wm_catalog.json"))
want={
 "P1":"Sugarloaf Mountain, 1966","P4":"Niteroi e Rio de Janeiro (50541339218)","P5":"Morro do Pão de Açúcar; a partir de Niterói",
 "P6":"Niterói vista do Morro do Pão de Açúcar","P9":"Palácio da Polícia - 76 DP Centro","P10":"Campos RJ.jpg","P12":"Correio da Manhã AN 308",
 "P13":"Correio da Manhã AN 311","P14":"Antecedentes do Golpe de 1964 - 2","P15":"War tanks in Brasilia","P18":"Antecedentes do Golpe de 1964 - 3",
 "P21":"Paisagens de Campos dos Goytacazes RJ1","P22":"Correio da Manhã AN 093","P2":"Baía de Guanabara e horizonte de Niterói 1","P3":"Vista aérea de Niterói. (8235325803)",
 "P7":"Praia de Icaraí (3216571528)","P11":"Arte tumular, Campos","P19":"Asilados durante o Golpe de 1964 - 2","P8":"Vista noturna de Itaipu",
}
credits={}
for key,pref in want.items():
    t=[k for k in cat if pref in k]
    if not t: print('MISSING',key,pref); continue
    k=t[0]; v=cat[k]
    out=f"{ROOT}/public/photos/{key}.jpg"
    credits[key]={"title":k,"license":v["lic"],"artist":v["artist"],"url":v["url"]}
    if os.path.exists(out): continue
    src=v["url"]
    tmp=f"/tmp/ph_{key}"
    for a in range(6):
        try:
            req=urllib.request.Request(src,headers={"User-Agent":UA})
            open(tmp,"wb").write(urllib.request.urlopen(req,timeout=90).read()); break
        except urllib.error.HTTPError as e:
            print('HTTP',e.code,key,flush=True)
            time.sleep(620 if e.code==429 else 10)
        except Exception as e:
            time.sleep(10)
    else: print('FAIL',key); continue
    # TIFF/JPG -> jpg, uzun tomoni ko'pi bilan 4200px, balandligi >= 2400 bo'lsa kichraytirish
    vf="scale='if(gt(ih,2600),-2,iw)':'if(gt(ih,2600),2600,ih)':flags=lanczos"
    subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',tmp,'-vf',vf,'-q:v','3',out])
    os.remove(tmp); print('ok',key,k[:50],flush=True); time.sleep(6)
json.dump(credits,open(f"{ROOT}/data/photo_credits.json","w"),ensure_ascii=False,indent=1)
