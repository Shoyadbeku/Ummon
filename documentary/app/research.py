"""Visual research: finds real, licensed photos and footage for linked entities.

Sources, in order of preference:
  1. The entity's own Wikidata image (P18), logo (P154) and video (P10): Wikimedia Commons.
  2. Files from the entity's Commons category (P373) and a Commons search in English.
  3. Pexels / Pixabay (only with free API keys, and only for an English query about the
     same entity; never as random filler).
Every file is recorded with its source page, author and license.
"""

import html
import os
import re

from .common import download, cached_json, http_get

COMMONS = "https://commons.wikimedia.org/w/api.php"
BAD_NAME = re.compile(r"(map|flag|coat[ _]of[ _]arms|locator|location|logo|signature|seal|icon|"
                      r"diagram|chart|graph|blank|svg$|\.pdf$|\.djvu$|\.tif$|\.tiff$)", re.I)
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")
VID_EXT = (".webm", ".ogv", ".mpg", ".mpeg")


def _strip_html(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def _parse_ii(p):
    ii = (p.get("imageinfo") or [None])[0]
    if not ii:
        return None
    md = ii.get("extmetadata", {})
    return {
        "title": p["title"],
        "url": ii.get("thumburl") or ii.get("url"),
        "orig_url": ii.get("url"),
        "page": ii.get("descriptionurl"),
        "width": ii.get("width", 0), "height": ii.get("height", 0),
        "mime": ii.get("mime", ""),
        "duration": float(ii.get("duration", 0) or 0),
        "license": _strip_html(md.get("LicenseShortName", {}).get("value")),
        "author": _strip_html(md.get("Artist", {}).get("value"))[:160],
        "source": "Wikimedia Commons",
    }


def commons_info(titles, width=1280):
    """imageinfo for File: titles -> {title: media dict}. Cached per file, fetched in batches."""
    titles = list(dict.fromkeys("File:" + t if not t.startswith("File:") else t for t in titles))
    out, todo = {}, []
    for t in titles:
        hit = cached_json(f"ii:{width}:{t}", lambda: None)
        if hit:
            if hit.get("title"):
                out[hit["title"]] = hit
        else:
            todo.append(t)
    for i in range(0, len(todo), 40):
        chunk = todo[i:i + 40]
        r = http_get(COMMONS, host_delay=0.3, params={
            "action": "query", "titles": "|".join(chunk), "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata", "iiurlwidth": width, "format": "json"})
        if r is None or not r.ok:
            continue
        q = r.json().get("query", {})
        norm = {n["to"]: n["from"] for n in q.get("normalized", [])}
        for p in q.get("pages", {}).values():
            m = _parse_ii(p)
            key = norm.get(p["title"], p["title"])
            cached_json(f"ii:{width}:{key}", lambda m=m: m or {"missing": True})
            if m:
                out[m["title"]] = m
    return out


def commons_category_files(cat, limit=30):
    def fetch():
        r = http_get(COMMONS, host_delay=0.3, params={
            "action": "query", "list": "categorymembers", "cmtitle": "Category:" + cat,
            "cmtype": "file", "cmlimit": limit, "format": "json"})
        return r.json() if r is not None and r.ok else None
    data = cached_json(f"commons_cat:{cat}:{limit}", fetch) or {}
    return [m["title"] for m in data.get("query", {}).get("categorymembers", [])]


def commons_search(query, limit=12, video=False):
    q = query + (" filetype:video" if video else " filetype:bitmap")

    def fetch():
        r = http_get(COMMONS, host_delay=0.3, params={
            "action": "query", "list": "search", "srsearch": q, "srnamespace": 6,
            "srlimit": limit, "format": "json"})
        return r.json() if r is not None and r.ok else None
    data = cached_json(f"commons_search:{q}:{limit}", fetch) or {}
    return [m["title"] for m in data.get("query", {}).get("search", [])]


def _usable_image(m, allow_logo=False):
    t = m["title"].lower()
    if not t.endswith(IMG_EXT) and not (allow_logo and t.endswith(".svg")):
        return False
    if not allow_logo and BAD_NAME.search(t):
        return False
    return min(m["width"], m["height"]) >= 400 or allow_logo


def prefetch_info(ents):
    """One batched Commons request for every entity's main image and logo."""
    titles = [e["image"] for e in ents if e.get("image")]
    commons_info(titles)
    logos = [e["logo"] for e in ents if e.get("logo") and e["kind"] == "thing"]
    if logos:
        commons_info(logos, width=500)


def _about(m, ent):
    """Extra photos must name the subject in their file title (no loose matches)."""
    t = m["title"].lower()
    words = [w for w in re.split(r"[^a-z0-9&]+", ent["en"].lower()) if len(w) >= 3 and w not in ("the", "and")]
    return bool(words) and all(w in t for w in words[:2])


def media_for_entity(ent, want=4, extras=True):
    """Ranked list of photos (and maybe one video) that show this exact entity."""
    found, seen = [], set()

    def add(items, role):
        for m in items:
            if m["title"] in seen:
                continue
            seen.add(m["title"])
            m = dict(m, role=role, entity=ent["qid"], entity_name=ent["en"])
            found.append(m)

    primary = []
    if ent.get("image"):
        primary.append(ent["image"])
    info = commons_info(primary) if primary else {}
    add([m for m in info.values() if _usable_image(m)], "main")
    if ent.get("logo") and ent["kind"] == "thing":
        logo = commons_info([ent["logo"]], width=500)
        add([m for m in logo.values() if _usable_image(m, allow_logo=True)], "logo")
    if extras and ent["kind"] != "person" and len(found) < want:
        titles = []
        if ent.get("commons_cat"):
            titles += commons_category_files(ent["commons_cat"])
        if len(titles) < 6:
            titles += commons_search('"%s"' % ent["en"])
        cat_info = commons_info([t for t in titles if t.lower().endswith(IMG_EXT)][:20])
        good = [m for m in cat_info.values() if _usable_image(m) and _about(m, ent)]
        good.sort(key=lambda m: (m["width"] >= m["height"], m["width"] * m["height"]), reverse=True)
        add(good[: want], "extra")
    if ent.get("video"):
        add(commons_info([ent["video"]]).values(), "video")
    return found


def archival_videos(ent, limit=3):
    """Commons videos (often public-domain archival film) that name the entity."""
    if ent["kind"] not in ("event", "person", "place", "thing"):
        return []
    titles = [t for t in commons_search('"%s"' % ent["en"], limit=8, video=True)
              if t.lower().endswith(VID_EXT)]
    vids = commons_info(titles, width=1280)
    out = []
    for m in vids.values():
        if ent["en"].lower().split()[0] in m["title"].lower() and m["duration"] >= 3:
            out.append(dict(m, role="video", entity=ent["qid"], entity_name=ent["en"]))
    return out[:limit]


def stock_search(query, limit=3):
    """Pexels / Pixabay photos for an English query (only when API keys are set)."""
    out = []
    key = os.environ.get("PEXELS_API_KEY")
    if key:
        r = http_get("https://api.pexels.com/v1/search", params={"query": query, "per_page": limit},
                     headers={"Authorization": key})
        if r is not None and r.ok:
            for p in r.json().get("photos", []):
                out.append({"title": p.get("alt") or query, "url": p["src"]["large2x"], "page": p["url"],
                            "width": p["width"], "height": p["height"], "license": "Pexels License",
                            "author": p.get("photographer", ""), "source": "Pexels", "role": "stock"})
    key = os.environ.get("PIXABAY_API_KEY")
    if key and len(out) < limit:
        r = http_get("https://pixabay.com/api/", params={"key": key, "q": query, "per_page": limit,
                                                          "image_type": "photo", "safesearch": "true"})
        if r is not None and r.ok:
            for p in r.json().get("hits", []):
                out.append({"title": p.get("tags", query), "url": p["largeImageURL"], "page": p["pageURL"],
                            "width": p["imageWidth"], "height": p["imageHeight"], "license": "Pixabay License",
                            "author": p.get("user", ""), "source": "Pixabay", "role": "stock"})
    return out[:limit]


def fetch_media(m):
    """Downloads a media item; returns the local path or None."""
    url = m["url"]
    ext = os.path.splitext(url.split("?")[0])[1].lower() or ".jpg"
    if m.get("role") == "video":
        ext = ext if ext in VID_EXT else ".webm"
    return download(url, ext)
