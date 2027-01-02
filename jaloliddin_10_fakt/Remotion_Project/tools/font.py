"""Subtitr shrifti: Montserrat (latin + latin-ext + kirill) -> out/fonts/Montserrat.ttf"""
import re,os
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
B='node_modules/@fontsource/montserrat/files/montserrat-%s-800-normal.woff2';L=[];os.makedirs('out/fonts',exist_ok=True)
for x in('latin','latin-ext','cyrillic'):
    f=TTFont(B%x);f.flavor=None
    for t in('GSUB','GPOS','GDEF'):
        if t in f:del f[t]
    p=f'out/fonts/_{x}.ttf';f.save(p);L.append(p)
m=Merger().merge(L)
for r in m['name'].names:
    v={1:'Montserrat',16:'Montserrat',2:'Bold',17:'Bold',4:'Montserrat Bold',6:'Montserrat-Bold'}.get(r.nameID)
    if v:r.string=v
m['OS/2'].usWeightClass=700;m.save('out/fonts/Montserrat.ttf');[os.remove(p) for p in L]
t=re.sub(r'\{[^}]*\}','',open('out/subs.ass').read().split('[Events]')[1]);print('yetishmaydi:',{c for c in t if ord(c) not in m.getBestCmap() and c!='\n'})
