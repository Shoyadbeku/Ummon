#!/usr/bin/env python3
"""Vikipediyadan rasm/logotip yig'ish (bitta so'rovda 50 tagacha sahifa).

Ishlatish:
    python tools/wiki_images.py wiki.json input/images
wiki.json: {"usa0": "SpongeBob SquarePants", "jpn0": "Pokémon", ...}  (kalit -> inglizcha Vikipediya sarlavhasi)
Natija: input/images/<kalit>.img. Topilmaganlari ekranga chiqariladi.
Vikipediya ko'p so'rovni cheklaydi (429): skript o'zi kutib qayta urinadi.
"""
import json
import os
import subprocess
import sys
import time
import urllib.parse

API = "https://en.wikipedia.org/w/api.php?"


def api(params):
    for wait in (1, 10, 30, 60, 120):
        time.sleep(wait)
        out = subprocess.run(["curl", "-s", "--max-time", "40", API + urllib.parse.urlencode(params)],
                             capture_output=True, text=True).stdout
        try:
            return json.loads(out)
        except ValueError:
            print("  Vikipediya cheklovi, kutilmoqda...", flush=True)
    return {}


def lookup(titles):
    q = api({"action": "query", "titles": "|".join(titles), "prop": "pageimages", "pithumbsize": 800,
             "pilicense": "any", "format": "json", "redirects": 1, "pilimit": 50}).get("query", {})
    alias = {r["from"]: r["to"] for r in q.get("normalized", []) + q.get("redirects", [])}
    pages = {p["title"]: p for p in q.get("pages", {}).values()}
    res = {}
    for t in titles:
        tt = t
        for _ in range(3):
            tt = alias.get(tt, tt)
        res[t] = pages.get(tt, {}).get("thumbnail", {}).get("source")
    return res


def download(url, path):
    for wait in (0.5, 5, 20, 60):
        time.sleep(wait)
        r = subprocess.run(["curl", "-s", "-L", "--max-time", "60", "-o", path, "-w", "%{http_code} %{content_type}",
                            url], capture_output=True, text=True).stdout
        if r.startswith("200") and "image" in r:
            return True
    if os.path.exists(path):
        os.remove(path)
    return False


def main():
    wiki = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    titles = list(dict.fromkeys(wiki.values()))
    urls = {}
    for i in range(0, len(titles), 50):
        urls.update(lookup(titles[i:i + 50]))
    missing = []
    for key, title in wiki.items():
        path = os.path.join(out, f"{key}.img")
        if os.path.exists(path):
            continue
        u = urls.get(title)
        if not u or not download(u, path):
            missing.append(f"{key} ({title})")
        else:
            print("ok", key, title, flush=True)
    print("Topilmadi:", ", ".join(missing) if missing else "yo'q")


if __name__ == "__main__":
    main()
