"""Builds the bundled geographic data in documentary/data/.

  countries.geojson  Natural Earth 1:50m admin-0 countries (public domain), slimmed.
  gazetteer.json     Countries and large cities with Uzbek/English names from Wikidata (CC0).

Run once (the outputs are committed):
    python3 documentary/scripts/build_data.py
"""

import json
import os
import sys
import time

import requests

UA = "UmmonDocumentary/0.1 (https://github.com/shoyadbeku/ummon)"
NE_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
          "ne_50m_admin_0_countries.geojson")
OUT = os.path.join(os.path.dirname(__file__), "..", "data")


def sparql(query):
    for attempt in range(4):
        r = requests.get("https://query.wikidata.org/sparql", params={"query": query},
                         headers={"User-Agent": UA, "Accept": "application/sparql-results+json"},
                         timeout=120)
        if r.status_code == 200:
            return r.json()["results"]["bindings"]
        time.sleep(5 * (attempt + 1))
    r.raise_for_status()


def rnd(coords):
    if isinstance(coords[0], (int, float)):
        return [round(coords[0], 3), round(coords[1], 3)]
    return [rnd(c) for c in coords]


def build_countries():
    src = requests.get(NE_URL, headers={"User-Agent": UA}, timeout=120).json()
    feats = []
    for f in src["features"]:
        p = f["properties"]
        iso = p["ISO_A3"] if p["ISO_A3"] != "-99" else p["ADM0_A3"]
        feats.append({
            "type": "Feature",
            "properties": {"iso3": iso, "name": p["NAME_EN"], "qid": p["WIKIDATAID"]},
            "geometry": {"type": f["geometry"]["type"], "coordinates": rnd(f["geometry"]["coordinates"])},
        })
    with open(os.path.join(OUT, "countries.geojson"), "w") as fh:
        json.dump({"type": "FeatureCollection", "features": feats}, fh, separators=(",", ":"))
    return feats


def build_gazetteer(feats):
    qids = sorted({f["properties"]["qid"] for f in feats if f["properties"]["qid"]})
    values = " ".join("wd:" + q for q in qids)
    rows = sparql(f"""
SELECT ?c ?lab ?lang WHERE {{
  VALUES ?c {{ {values} }}
  {{ ?c rdfs:label ?lab }} UNION {{ ?c skos:altLabel ?lab }}
  BIND(lang(?lab) AS ?lang)
  FILTER(?lang IN ("uz", "en"))
}}""")
    countries = {}
    for f in feats:
        p = f["properties"]
        if p["qid"]:
            countries[p["qid"]] = {"qid": p["qid"], "iso3": p["iso3"], "en": p["name"], "names": {p["name"]}}
    for r in rows:
        q = r["c"]["value"].rsplit("/", 1)[1]
        if q in countries:
            countries[q]["names"].add(r["lab"]["value"])
    # Large cities (population >= 300k) and Uzbekistan's cities/regions.
    city_rows = sparql("""
SELECT ?c ?en ?uz ?coord ?pop ?cc WHERE {
  ?c wdt:P31/wdt:P279* wd:Q515; wdt:P1082 ?pop; wdt:P625 ?coord; wdt:P17 ?cc.
  FILTER(?pop >= 300000)
  ?c rdfs:label ?en FILTER(lang(?en) = "en")
  OPTIONAL { ?c rdfs:label ?uz FILTER(lang(?uz) = "uz") }
}""")
    uz_rows = sparql("""
SELECT ?c ?en ?uz ?coord ?pop ?cc WHERE {
  VALUES ?t { wd:Q515 wd:Q486972 wd:Q842420 wd:Q3957 }
  ?c wdt:P31 ?t; wdt:P17 wd:Q265; wdt:P625 ?coord. BIND(wd:Q265 AS ?cc)
  OPTIONAL { ?c wdt:P1082 ?pop }
  ?c rdfs:label ?en FILTER(lang(?en) = "en")
  ?c rdfs:label ?uz FILTER(lang(?uz) = "uz")
}""")
    cities = {}
    for r in city_rows + uz_rows:
        q = r["c"]["value"].rsplit("/", 1)[1]
        lon, lat = r["coord"]["value"].replace("Point(", "").rstrip(")").split()
        c = cities.setdefault(q, {"qid": q, "en": r["en"]["value"], "names": set(),
                                  "lon": round(float(lon), 4), "lat": round(float(lat), 4),
                                  "pop": int(float(r["pop"]["value"])) if "pop" in r else 0,
                                  "country": r["cc"]["value"].rsplit("/", 1)[1]})
        c["names"].add(r["en"]["value"])
        if "uz" in r:
            c["names"].add(r["uz"]["value"])
    out = {
        "countries": [dict(v, names=sorted(v["names"])) for v in countries.values()],
        "cities": [dict(v, names=sorted(v["names"])) for v in cities.values()],
    }
    with open(os.path.join(OUT, "gazetteer.json"), "w") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    print(len(out["countries"]), "countries,", len(out["cities"]), "cities")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    build_gazetteer(build_countries())
    sys.exit(0)
