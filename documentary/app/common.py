"""Shared settings and small helpers."""

import hashlib
import json
import os
import threading
import time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
WORK_DIR = os.environ.get("UMMON_WORK_DIR", os.path.join(ROOT, "work"))
CACHE_DIR = os.path.join(WORK_DIR, "cache")
os.makedirs(CACHE_DIR, exist_ok=True)

UA = os.environ.get("UMMON_USER_AGENT",
                    "UmmonDocumentary/0.1 (https://github.com/shoyadbeku/ummon; open-source documentary editor)")

FPS = 30
SIZES = {"9:16": (1080, 1920), "16:9": (1920, 1080)}

_session = requests.Session()
_session.headers["User-Agent"] = UA
# Optional free Wikimedia API token (api.wikimedia.org) for higher rate limits.
WIKIMEDIA_TOKEN = os.environ.get("WIKIMEDIA_TOKEN", "")
_lock = threading.Lock()
_last_call = {}


DEADLINE = {"t": None}  # optional global deadline (epoch seconds) for slow research


def http_get(url, params=None, host_delay=0.05, timeout=30, retries=4, max_wait=30.0, **kw):
    """GET with a polite per-host delay and retries on 429/5xx (honours Retry-After)."""
    host = url.split("/")[2]
    for attempt in range(retries):
        if DEADLINE["t"] and time.time() > DEADLINE["t"]:
            return None
        with _lock:
            wait = _last_call.get(host, 0) + host_delay - time.time()
            if wait > 0:
                time.sleep(wait)
            _last_call[host] = time.time()
        try:
            headers = kw.pop("headers", {}) or {}
            if WIKIMEDIA_TOKEN and ("wikidata.org" in host or "wikimedia.org" in host or "wikipedia.org" in host):
                headers["Authorization"] = "Bearer " + WIKIMEDIA_TOKEN
            r = _session.get(url, params=params, timeout=timeout, headers=headers, **kw)
        except requests.RequestException:
            time.sleep(1.5 * (attempt + 1))
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            ra = r.headers.get("Retry-After") or ""
            wait = min(max_wait, float(ra)) if ra.isdigit() else 2 * (attempt + 1)
            if DEADLINE["t"]:
                wait = min(wait, max(0.0, DEADLINE["t"] - time.time()))
            time.sleep(wait)
            continue
        return r
    return None


def cached_json(key, fn):
    """Disk cache for API answers (keyed by a string)."""
    path = os.path.join(CACHE_DIR, "json", hashlib.sha1(key.encode()).hexdigest() + ".json")
    if os.path.exists(path):
        with open(path) as fh:
            return json.load(fh)
    val = fn()
    if val is not None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            json.dump(val, fh, ensure_ascii=False)
    return val


def download(url, ext=".bin"):
    """Downloads a file into the cache and returns its local path (or None)."""
    path = os.path.join(CACHE_DIR, "files", hashlib.sha1(url.encode()).hexdigest() + ext)
    if os.path.exists(path):
        return path
    r = http_get(url, timeout=60, host_delay=0.5, retries=5, max_wait=45)
    if r is None or r.status_code != 200:
        return None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    with open(tmp, "wb") as fh:
        fh.write(r.content)
    os.replace(tmp, path)
    return path


def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path) as fh:
        return json.load(fh)


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
