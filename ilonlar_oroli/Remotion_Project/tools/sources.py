# -*- coding: utf-8 -*-
"""Every source used in the film: label shown on screen, licence, evidence, URL."""
import json, os, re
def _yt(id, label, ev, risk, why):
    m = json.load(open("yf/meta.json"))[id]
    return dict(kind="YouTube", label=label, title=m["title"], channel=m["channel"], curl=m["curl"], url="https://www.youtube.com/watch?v="+id, ev=ev, risk=risk, why=why)
_IS = "Videoning nomi va kanali aynan Ilha da Queimada Grande haqida; kadr mazmuni Marinha do Brasil / Commons suratlari bilan solishtirilgan"
YT = {
 "kjaz0mynQvk": _yt("kjaz0mynQvk", "Manba: VICE / YouTube", "Film Ilha da Queimada Grande’da Braziliya floti va Butantan instituti olimlari bilan suratga olingan; kadrda orol nomi yozilgan belgi, H26 kemasi va mayoq ko‘rinadi", "Yuqoriroq", "Orolning ichki qismi va u yerdagi tadqiqotchilarning boshqa ochiq litsenziyali videosi topilmadi"),
 "_jMTmnQjQbA": _yt("_jMTmnQjQbA", "Kadr: National Geographic Brasil / YouTube", _IS, "O‘rta", "Turning yaqin plandagi kadri"),
 "tqtplLSdmTM": _yt("tqtplLSdmTM", "Kadr: Nat Geo Latinoamérica / YouTube", _IS, "O‘rta", "Orolning umumiy ko‘rinishi"),
 "x45zMXspVSg": _yt("x45zMXspVSg", "Kadr: Terra Mater / YouTube", _IS, "O‘rta", "Orol va oltin nayzaboshning kadrlari"),
 "nNQ4MAxQ4YU": _yt("nNQ4MAxQ4YU", "Kadr: Terra Mater / YouTube", "Video nomida Snake Island ko‘rsatilgan; ilonning rangi va shakli B. insularis suratlariga mos", "O‘rta", "Shoxdagi ilon"),
 "PVA6hU-wDZ0": _yt("PVA6hU-wDZ0", "Kadr: ABC News / YouTube", _IS, "O‘rta", "Yangilik reportaji kadri"),
 "Tv_bKIIpuaw": _yt("Tv_bKIIpuaw", "Kadr: Rui Seabra Ferreira Jr / YouTube", "Video nomi “QueimadaGrande”; mayoq va relyef flot suratlariga mos", "Past–o‘rta", "Orolning dron manzarasi"),
 "2LF-q69oABw": _yt("2LF-q69oABw", "Kadr: Agência FAPESP / YouTube", "FAPESP ilmiy agentligining jararaca-ilhoa genomi haqidagi videosi", "Past–o‘rta", "Ilmiy manbadagi ilon tasviri"),
 "bQnWtGdmofI": _yt("bQnWtGdmofI", "Kadr: Mar Sem Fim / YouTube", "Kadrda ismi yozilgan: Carlos Renato de Azevedo, muhofaza hududi rahbari", "O‘rta", "Orolni muhofaza qiluvchi idora vakili"),
}
_FL = "https://commons.wikimedia.org/wiki/File:"
def _c(label, lic, url, title, ev, kind="Foto"): return dict(kind=kind, label=label, lic=lic, url=url, title=title, ev=ev)
CRED = {
 "rc": _c("Foto: Rogério Cassimiro / Commons", "Public domain (Commons sahifasi bo‘yicha)", "", "", "Fayl nomida orol va munitsipalitet (Itanhaém) ko‘rsatilgan"),
 "mb": _c("Foto: Marinha do Brasil, CC BY-SA 2.0", "CC BY-SA 2.0", "", "", "Braziliya Harbiy-dengiz flotining rasmiy surati, nomida orol ko‘rsatilgan"),
 "ny": _c("Foto: Nayeryouakim, CC BY-SA 4.0", "CC BY-SA 4.0", "", "", "Butantan muzeyidagi B. insularis"),
 "gov": _c("Foto: Governo do Estado de São Paulo, CC BY 2.0", "CC BY 2.0", "", "", "Shtat hukumatining rasmiy surati, Butantan instituti"),
 "rm": _c("Foto: Rafael Mitsuo, CC BY-SA 4.0", "CC BY-SA 4.0", "", "", "Fayl nomida tur va muhofaza hududi (ARIE Queimada Grande) ko‘rsatilgan"),
 "om": _c("Foto: Otavio A. V. Marques, CC BY 4.0", "CC BY 4.0", "", "", "Muallif — Butantan instituti gerpetologi, tur bo‘yicha yetakchi mutaxassis; joy fayl nomida"),
 "fo": _c("Foto: Fábio Olmos / iNaturalist, CC BY", "CC BY 4.0", "", "", "iNaturalist, research grade, orol koordinatasi, 2011-11-18"),
 "we": _c("Foto: Whaldener Endo / iNaturalist, CC0", "CC0", "", "", "iNaturalist, research grade"),
 "tl": _c("Foto: Tiago Lubiana / iNaturalist, CC0", "CC0", "", "", "iNaturalist, B. insularis (tutqunlikdagi hayvon, San-Paulu)"),
 "inat/turdus_159957694_0.jpg": _c("Foto: Júlio Castellain / iNaturalist, CC BY", "CC BY 4.0", "", "", "Turdus flavipes, research grade (materik, SC)"),
 "inat/turdus_406144107_0.jpg": _c("Foto: Donald Davesne / iNaturalist, CC BY", "CC BY 4.0", "", "", "Turdus flavipes, research grade (materik, RJ)"),
 "inat/dipsas_406276454_1.jpg": _c("Foto: Miguel / iNaturalist, CC BY-SA", "CC BY-SA 4.0", "", "", "Dipsas albifrons, research grade (materik, Bertioga SP)"),
 "inat/dipsas_184530789_0.jpg": _c("Foto: Henrique Nogueira / iNaturalist, CC BY", "CC BY 4.0", "", "", "Dipsas albifrons, research grade (materik, RJ)"),
 "b26": _c("Arxiv: Instituto Butantan, Rossi-Film, 1926", "1926-yilgi film; Internet Archive, litsenziya ko‘rsatilmagan", "https://archive.org/details/InstitutoButantanO1926", "Instituto Butantan, O (1926)", "Film sarlavhasi va titrlari", "Arxiv film"),
 "c41": _c("Arxiv: “Serpentes do Brasil”, INCE, 1941 / Cinemateca Brasileira", "INCE (davlat) filmi, 1941; Internet Archive, litsenziya ko‘rsatilmagan", "https://archive.org/details/documentario-sobre-as-cobras-do-brasil-de-1941-480-p", "Serpentes do Brasil (1941)", "Film titrlari, Cinemateca Brasileira belgisi", "Arxiv film"),
 "eox": _c("Xarita: Sentinel-2 cloudless, EOX (Copernicus)", "CC BY 4.0 (s2cloudless 2016 qatlami); Copernicus Sentinel ma’lumotlari", "https://s2maps.eu", "Sentinel-2 cloudless by EOX IT Services GmbH", "Sun’iy yo‘ldosh tasviri", "Xarita"),
 "terr": _c("Ma’lumot: Terrain Tiles (AWS) · qayta hisoblangan", "Ochiq ma’lumot (Mapzen/AWS Terrain Tiles)", "https://registry.opendata.aws/terrain-tiles/", "Terrain Tiles", "Batimetriya/balandlik ma’lumoti asosidagi hisob-kitob", "Infografika"),
 "aabc": _c("Hujjat: An. Acad. Bras. Ciênc. 98(1), 2026, CC BY", "CC BY 4.0", "https://doi.org/10.1590/0001-3765202620250488", "Herpetological misinformation and sensationalism… (Borges, Banci, Marques, 2026)", "Maqolaning rasmiy sahifasi, SciELO", "Hujjat"),
}
