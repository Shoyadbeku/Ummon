"""Entity linking against Wikidata (CC0) plus the bundled gazetteer.

Every person, place and thing shown in a video is a real Wikidata item found from
the narration; nothing is invented. Unresolved names are simply not illustrated.
"""

import json
import os
import re
import unicodedata

from rapidfuzz import fuzz

from .common import DATA_DIR, cached_json, http_get

API = "https://www.wikidata.org/w/api.php"

PERSON = {"Q5"}
COUNTRY = {"Q6256", "Q3624078", "Q7275", "Q3024240", "Q15634554", "Q1763527"}
EVENT_HINTS = {"Q178561", "Q198", "Q1190554", "Q1656682", "Q645883", "Q2223653", "Q3839081",
               "Q8065", "Q7944", "Q175331", "Q10931", "Q131569", "Q1079023", "Q5389", "Q103495",
               "Q180684", "Q8465", "Q124734", "Q1006311", "Q2380335", "Q35140", "Q133346"}

STOPWORDS = set("""
bu shu u ular biz siz men sen lekin ammo va yoki hatto ham endi keyin oldin bugun kecha
qachon nega qanday qaysi nima kim bir ikki uch to'rt besh yil yilda yili asr million milyon
milliard milyard ming dollar so'm kichkina kichik katta butun dunyo dunyoning davlat davlatlar
mamlakat shahar xarita xaritadagi taxminan deyarli hamma barcha har biror balki agar chunki
shunday ya'ni masalan avval so'ng aynan yangi eski eng juda ko'p kam faqat hali yana
the a an and of in on at to is was this that video videoda kanal obuna like izoh
""".split())

SUFFIXES = sorted("""
larining lariga laridan larida larini laring larga lardan larda larni
ning dagi dan gacha ga ka qa da ta ni lar ning niki dek day cha lik likda
imiz ingiz miz ngiz im ing si i ga u
""".split(), key=len, reverse=True)

_gaz = None


def _fold(s):
    s = s.replace("‘", "'").replace("’", "'").replace("ʻ", "'").replace("ʼ", "'").replace("`", "'")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9'& ]", "", s.lower()).strip()


def stems(word):
    """Possible stems of an Uzbek word (case/plural/possessive suffixes removed)."""
    word = re.split(r"['’‘ʼ`-](?=[a-zA-Z]{1,8}$)", word)[0]
    w = _fold(word)
    out = [w]
    for _ in range(2):
        for suf in SUFFIXES:
            if w.endswith(suf) and len(w) - len(suf) >= 3:
                w = w[: -len(suf)]
                out.append(w)
                break
    return out


def gazetteer():
    global _gaz
    if _gaz is None:
        with open(os.path.join(DATA_DIR, "gazetteer.json")) as fh:
            g = json.load(fh)
        index = []
        for kind in ("countries", "cities"):
            for item in g[kind]:
                item["kind"] = "country" if kind == "countries" else "city"
                for n in item["names"]:
                    f = _fold(n)
                    if len(f) >= 4:
                        index.append((f, item))
        _gaz = {"raw": g, "index": index,
                "by_qid": {i["qid"]: i for k in ("countries", "cities") for i in g[k]}}
    return _gaz


def match_gazetteer(phrase):
    """Fuzzy-matches one word or phrase to a country/city name. Returns (item, score)."""
    best, best_score = None, 0
    for st in stems(phrase) if " " not in phrase else [_fold(phrase)]:
        if len(st) < 4 or st in STOPWORDS:
            continue
        for name, item in gazetteer()["index"]:
            if abs(len(name) - len(st)) > 3 or name[0] != st[0]:
                continue
            sc = fuzz.ratio(st, name)
            if sc > best_score or (sc == best_score and item["kind"] == "country"):
                best, best_score = item, sc
    need = 100 if len(_fold(phrase)) < 5 else 90
    return (best, best_score) if best_score >= need else (None, best_score)


def search(text, lang="uz"):
    def fetch():
        r = http_get(API, host_delay=0.6, params={"action": "wbsearchentities", "search": text, "language": lang,
                           "uselang": "en", "type": "item", "limit": 7, "format": "json"})
        return r.json().get("search", []) if r is not None and r.ok else None
    return cached_json(f"wbsearch:{lang}:{text}", fetch) or []


def _claim_ids(claims, prop):
    out = []
    for c in claims.get(prop, []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if isinstance(v, dict) and "id" in v:
            out.append(v["id"])
    return out


def _claim_value(claims, prop):
    for c in claims.get(prop, []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if v is not None:
            return v
    return None


def get_entities(qids):
    out = {}
    todo = []
    for q in qids:
        hit = cached_json(f"wbent:{q}", lambda: None)
        if hit:
            out[q] = hit
        else:
            todo.append(q)
    for i in range(0, len(todo), 40):
        chunk = todo[i:i + 40]
        r = http_get(API, host_delay=0.6, params={"action": "wbgetentities", "ids": "|".join(chunk),
                           "props": "labels|descriptions|claims|sitelinks", "languages": "en|uz",
                           "format": "json"}, timeout=60)
        if r is None or not r.ok:
            continue
        for q, ent in r.json().get("entities", {}).items():
            if "missing" in ent:
                continue
            s = summarize(ent)
            cached_json(f"wbent:{q}", lambda s=s: s)
            out[q] = s
    return out


def summarize(ent):
    cl = ent.get("claims", {})
    lab = ent.get("labels", {})
    p31 = set(_claim_ids(cl, "P31"))
    coord = _claim_value(cl, "P625")
    gaz = gazetteer()["by_qid"].get(ent["id"])
    if p31 & PERSON:
        kind = "person"
    elif (gaz and gaz["kind"] == "country") or p31 & COUNTRY:
        kind = "country"
    elif coord:
        kind = "place"
    elif p31 & EVENT_HINTS or (_claim_value(cl, "P585") or _claim_value(cl, "P580")) and not cl.get("P159"):
        kind = "event"
    else:
        kind = "thing"

    def year(p):
        v = _claim_value(cl, p)
        m = re.match(r"[+-]?(\d{1,4})-", v.get("time", "")) if isinstance(v, dict) else None
        return int(m.group(1)) if m else None

    return {
        "qid": ent["id"],
        "en": lab.get("en", {}).get("value") or lab.get("uz", {}).get("value") or ent["id"],
        "uz": lab.get("uz", {}).get("value"),
        "desc": ent.get("descriptions", {}).get("en", {}).get("value", ""),
        "kind": kind,
        "p31": sorted(p31),
        "lat": coord.get("latitude") if isinstance(coord, dict) else None,
        "lon": coord.get("longitude") if isinstance(coord, dict) else None,
        "image": _claim_value(cl, "P18"),
        "logo": _claim_value(cl, "P154"),
        "video": _claim_value(cl, "P10"),
        "commons_cat": _claim_value(cl, "P373"),
        "country": (_claim_ids(cl, "P27") or _claim_ids(cl, "P17") or [None])[0],
        "hq": (_claim_ids(cl, "P159") or [None])[0],
        "iso3": _claim_value(cl, "P298"),
        "born": year("P569"), "died": year("P570"),
        "start": year("P580") or year("P585") or year("P571"),
        "sitelinks": len(ent.get("sitelinks", {})),
    }


def resolve_name(phrase, min_sitelinks=12, lang="uz"):
    """Links a name heard in the narration to a Wikidata item, or returns None."""
    if _fold(phrase) in STOPWORDS:
        return None
    variants = []
    for v in ([phrase] + stems(phrase)) if " " not in phrase else [phrase]:
        if v and v not in variants and len(v) >= 2:
            variants.append(v)
    cands = {}
    for v in variants[:3]:
        for lg in ([lang, "en"] if lang != "en" else ["en"]):
            if lg != lang and cands:
                break
            for hit in search(v, lg):
                fv = _fold(v)
                best = 0
                for text in {hit.get("match", {}).get("text", ""), hit.get("label", "")}:
                    ft = _fold(text)
                    sc = fuzz.ratio(fv, ft)
                    # "Candy Crush" -> "Candy Crush Saga": a whole-word prefix of the title.
                    if len(fv) >= 5 and (ft.startswith(fv + " ") or ft.startswith(fv + ":")):
                        sc = max(sc, 90)
                    best = max(best, sc)
                if best >= 85:
                    cands[hit["id"]] = max(cands.get(hit["id"], 0), best)
            if any(sc >= 95 for sc in cands.values()):
                break
        if cands:
            break
    if not cands:
        return None
    ents = get_entities(list(cands))
    ranked = sorted((e for e in ents.values() if e["sitelinks"] >= min_sitelinks),
                    key=lambda e: (cands[e["qid"]] >= 95, e["sitelinks"]), reverse=True)
    return ranked[0] if ranked else None


def entity(qid):
    return get_entities([qid]).get(qid) if qid else None


def case_stems(word):
    """Like stems(), but keeps the original letter case (for Wikipedia titles)."""
    word = re.split(r"['’‘ʼ`-](?=[a-zA-Z]{1,8}$)", word.strip("\"“”«»()[],.;:!?"))[0]
    out = []
    for st in stems(word):
        cut = word[: len(st)] if len(st) <= len(word) else word
        for v in (cut, cut[:1].upper() + cut[1:].lower(), cut.upper() if len(cut) <= 5 else None):
            if v and len(v) >= 2 and v not in out:
                out.append(v)
    return out


def wikipedia_qids(titles, wiki="en"):
    """Batch title -> Wikidata id lookup through Wikipedia (follows redirects)."""
    result = {}
    titles = [t for t in dict.fromkeys(titles) if t]
    for i in range(0, len(titles), 50):
        chunk = titles[i:i + 50]

        def fetch():
            r = http_get(f"https://{wiki}.wikipedia.org/w/api.php", host_delay=0.3, params={
                "action": "query", "titles": "|".join(chunk), "redirects": 1, "prop": "pageprops",
                "ppprop": "wikibase_item|disambiguation", "format": "json", "formatversion": 2})
            return r.json() if r is not None and r.ok else None
        data = cached_json(f"wptitles:{wiki}:" + "|".join(chunk), fetch) or {}
        q = data.get("query", {})
        to_final = {}
        for n in q.get("normalized", []):
            to_final[n["from"]] = n["to"]
        redirects = {r["from"]: r["to"] for r in q.get("redirects", [])}
        pages = {p["title"]: p for p in q.get("pages", [])}
        for t in chunk:
            cur = to_final.get(t, t)
            for _ in range(3):
                if cur in redirects:
                    cur = redirects[cur]
            p = pages.get(cur)
            pp = (p or {}).get("pageprops", {})
            if p and "missing" not in p and "wikibase_item" in pp and "disambiguation" not in pp:
                result[t] = pp["wikibase_item"]
    return result


def resolve_many(phrases, lang="uz"):
    """Links many names at once: {phrase: [(variant, qid), ...]} via Wikipedia titles."""
    variants = {p: case_stems(p) if " " not in p else [p, p.title()] for p in phrases}
    allv = [v for vs in variants.values() for v in vs]
    found = wikipedia_qids(allv, "en")
    rest = [v for v in allv if v not in found]
    if lang != "en" and rest:
        found.update(wikipedia_qids(rest, lang))
    return {p: [(v, found[v]) for v in vs if v in found] for p, vs in variants.items()}
