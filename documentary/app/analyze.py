"""Scene analysis: turns timed words into a visual plan.

1. Finds names in the narration (people, countries, cities, companies, events) and links
   each to a real Wikidata item, remembering the exact second it is spoken.
2. Finds numbers worth showing (populations, years, money) for animated counters.
3. Builds shots: each named thing gets its visual exactly when it is mentioned and keeps
   the screen until the next one. Sentences that name nothing continue the current
   visual or show the story's main country on the map; never an unrelated picture.

Optional: with a Gemini API key (free tier) the names are found by an LLM, which copes
better with misheard words; they are still verified against Wikidata.
"""

import json
import os
import re

from . import wikidata as wd
from .common import cached_json
from .transcribe import sentences as split_sentences

NUM_WORDS = {
    "nol": 0, "bir": 1, "ikki": 2, "uch": 3, "to'rt": 4, "besh": 5, "olti": 6, "yetti": 7,
    "sakkiz": 8, "to'qqiz": 9, "o'n": 10, "yigirma": 20, "o'ttiz": 30, "qirq": 40, "ellik": 50,
    "oltmish": 60, "yetmish": 70, "sakson": 80, "to'qson": 90,
}
MULT = {"yuz": 100, "ming": 1000, "million": 1e6, "milyon": 1e6, "mln": 1e6, "milliard": 1e9,
        "milyard": 1e9, "mlrd": 1e9, "trillion": 1e12}
UNIT_WORDS = {"dollar": "$", "dollarga": "$", "dollarlik": "$", "so'm": "so'm", "evro": "€", "yevro": "€",
              "kishi": "kishi", "odam": "odam", "aholi": "aholi", "yoshli": "yosh", "yoshida": "yosh",
              "yosh": "yosh", "km": "km", "kilometr": "km", "foiz": "%", "tonna": "tonna"}
COLORS = ["#e53935", "#8e24aa", "#fdd835", "#1e88e5", "#43a047", "#fb8c00"]


def _clean(w):
    return wd._fold(w.split("-")[0]).replace(" ", "")


def find_numbers(words):
    """Finds spoken/written numbers with a unit, e.g. "o'n million kishi", "1943-yilda"."""
    out, i = [], 0
    while i < len(words):
        w = words[i]["w"]
        m = re.match(r"^(\d{4})-?(yil|yilda|yili|yilning|yilgacha)", wd._fold(w))
        if m and 1000 <= int(m.group(1)) <= 2100:
            out.append({"t": words[i]["s"], "value": int(m.group(1)), "kind": "year",
                        "text": m.group(1), "label": "yil", "end": words[i]["e"]})
            i += 1
            continue
        val, cur, j, used = 0.0, 0.0, i, False
        while j < len(words):
            t = _clean(words[j]["w"])
            digits = re.sub(r"[ ,]", "", words[j]["w"]).replace(",", ".")
            if re.fullmatch(r"\d+(\.\d+)?", digits.rstrip(".")):
                cur += float(digits.rstrip("."))
            elif t in NUM_WORDS:
                cur += NUM_WORDS[t]
            elif t == "yarim" and used:
                cur += 0.5
            elif t in MULT and (used or cur):
                cur = (cur or 1) * MULT[t]
                if MULT[t] >= 1000:
                    val, cur = val + cur, 0.0
            else:
                break
            used = True
            j += 1
        total = val + cur
        if used and j > i:
            unit_word = _clean(words[j]["w"]) if j < len(words) else ""
            unit = next((v for k, v in UNIT_WORDS.items() if unit_word.startswith(k)), None)
            if unit or total >= 1000:
                out.append({"t": words[i]["s"], "end": words[j - 1]["e"], "value": total,
                            "kind": "money" if unit in ("$", "€", "so'm") else "count",
                            "label": unit or "", "text": format_number(total, unit)})
            i = j
        else:
            i += 1
    return out


def format_number(v, unit=None):
    if v >= 1e9:
        s = ("%.1f" % (v / 1e9)).rstrip("0").rstrip(".").replace(".", ",") + " mlrd"
    elif v >= 1e6:
        s = ("%.1f" % (v / 1e6)).rstrip("0").rstrip(".").replace(".", ",") + " mln"
    else:
        s = "{:,}".format(int(v)).replace(",", " ")
    if unit == "$":
        return "$" + s
    return s + (" " + unit if unit and unit not in ("$",) else "")


# ---------------------------------------------------------------- entity finding

def _candidates(sentence):
    """Capitalized runs of words (proper names) with their start times."""
    ws = sentence["words"]
    out, i = [], 0
    while i < len(ws):
        raw = ws[i]["w"].strip("\"“”«»()[],.;:!?")
        cap = raw[:1].isupper() or re.search(r"[A-Z].*[A-Z]|&", raw)
        if not cap or re.match(r"^\d", raw):
            i += 1
            continue
        j = i + 1
        while j < len(ws) and j - i < 3:
            nxt = ws[j]["w"].strip("\"“”«»()[],.;:!?")
            if not nxt[:1].isupper() or re.search(r"[,.;:!?]$", ws[j - 1]["w"]):
                break
            j += 1
        run = [ws[k]["w"].strip("\"“”«»()[],.;:!?") for k in range(i, j)]
        out.append({"text": " ".join(run), "t": ws[i]["s"], "first": i == 0, "parts": run,
                    "times": [ws[k]["s"] for k in range(i, j)]})
        i = j
    return out


def _accept(ent, first_word):
    if ent is None:
        return False
    if ent["kind"] == "thing" and not ent["en"][:1].isupper():
        return False  # common nouns ("telephone") are lowercase on Wikidata; names are not
    if first_word and ent["sitelinks"] < 30:
        return False
    return True


def _subruns(parts, times):
    """All contiguous sub-runs of a name run, longest first."""
    n = len(parts)
    for size in range(n, 0, -1):
        for i in range(0, n - size + 1):
            yield " ".join(parts[i:i + size]), times[i], i


def _resolve_runs(cands, progress=None):
    """Links capitalized runs to Wikidata. Batched through Wikipedia titles first."""
    phrases = {sub for c in cands for sub, _, _ in _subruns(c["parts"], c["times"])}
    by_title = wd.resolve_many(sorted(phrases))
    qids = {q for lst in by_title.values() for _, q in lst}
    ents = wd.get_entities(sorted(qids))
    out = []
    for n, c in enumerate(cands):
        covered = set()
        for sub, t, idx in _subruns(c["parts"], c["times"]):
            first_sub = idx == 0
            span = set(range(idx, idx + len(sub.split())))
            if span & covered:
                continue
            ent = None
            if len(sub.split()) == 1:
                g, _ = wd.match_gazetteer(sub)
                if g:
                    ent = wd.entity(g["qid"])
            if ent is None:
                for _, q in by_title.get(sub, []):
                    e = ents.get(q)
                    if e and e["sitelinks"] >= 8 and _accept(e, c["first"] and first_sub):
                        ent = e
                        break
            if ent is None and len(sub) >= 4 and not (c["first"] and first_sub) \
                    and wd._fold(sub) not in wd.STOPWORDS:
                e = wd.resolve_name(sub)  # slower search, only for leftovers
                ent = e if _accept(e, False) else None
            if ent:
                covered |= span
                out.append((ent, t))
        if progress:
            progress((n + 1) / max(1, len(cands)))
    return out


def _lowercase_places(sentence):
    """Country/city names written in lower case (rare, but Whisper does it)."""
    out = []
    for w in sentence["words"]:
        raw = w["w"].strip("\"“”«»()[],.;:!?")
        if raw[:1].islower() and len(raw) >= 5:
            g, sc = wd.match_gazetteer(raw)
            if g and sc >= 95:
                e = wd.entity(g["qid"])
                if e:
                    out.append((e, w["s"]))
    return out


def gemini_entities(sents, api_key, model=None):
    """Asks Gemini for the names in each sentence (as spoken + English name + type)."""
    model = model or os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
    numbered = "\n".join(f"{i}: {s['text']}" for i, s in enumerate(sents))
    prompt = (
        "You help illustrate a documentary narrated in Uzbek. The transcript may contain "
        "misheard words. For every sentence list the real named entities it talks about: "
        "people, countries, cities, regions, companies, brands, products, bands, events. "
        "Do not invent anything that is not said. Return JSON: {\"topic_country\": English "
        "name of the country the story is mainly about or null, \"sentences\": [{\"i\": n, "
        "\"entities\": [{\"spoken\": exact word(s) as in the transcript, \"name\": canonical "
        "English name as on Wikipedia, \"type\": person|country|city|place|organization|"
        "product|event}]}]}.\n\n" + numbered)

    def call():
        import requests
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            json={"contents": [{"parts": [{"text": prompt}]}],
                  "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1}},
            timeout=180)
        resp.raise_for_status()
        txt = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(txt)
    return cached_json("gemini:" + model + ":" + numbered, call)


def _time_of(sentence, spoken):
    """Start time of the words `spoken` inside the sentence (fuzzy)."""
    from rapidfuzz import fuzz
    target = wd._fold(spoken)
    ws = sentence["words"]
    n = max(1, len(spoken.split()))
    best, best_t = 0, sentence["start"]
    for i in range(len(ws)):
        frag = wd._fold(" ".join(w["w"] for w in ws[i:i + n]))
        sc = fuzz.partial_ratio(target, frag)
        if sc > best:
            best, best_t = sc, ws[i]["s"]
    return best_t


def link_entities(sents, gemini_key=None, progress=None):
    """Returns mentions: [{entity..., t, sentence}] sorted by time, plus topic country qid."""
    mentions = []
    topic_hint = None
    if gemini_key:
        try:
            data = gemini_entities(sents, gemini_key)
            topic_hint = data.get("topic_country")
            for item in data.get("sentences", []):
                s = sents[int(item["i"])]
                for e in item.get("entities", []):
                    ent = wd.resolve_name(e["name"], lang="en", min_sitelinks=5)
                    if ent and (ent["kind"] != "thing" or ent["en"][:1].isupper()):
                        mentions.append(dict(ent, t=_time_of(s, e.get("spoken") or e["name"]),
                                             sentence=int(item["i"])))
        except Exception as exc:  # fall back to the rule-based linker
            print("Gemini failed, using rules:", exc)
            mentions = []
    if not mentions:
        cands = []
        for si, s in enumerate(sents):
            for c in _candidates(s):
                cands.append(dict(c, sentence=si))
        for ent, t in _resolve_runs(cands, progress):
            si = next(i for i, s in enumerate(sents) if s["start"] <= t <= s["end"] + 0.01)
            mentions.append(dict(ent, t=t, sentence=si))
        for si, s in enumerate(sents):
            for ent, t in _lowercase_places(s):
                mentions.append(dict(ent, t=t, sentence=si))
    # One mention per entity per sentence.
    seen, uniq = set(), []
    for m in sorted(mentions, key=lambda m: m["t"]):
        key = (m["qid"], m["sentence"])
        if key not in seen:
            seen.add(key)
            uniq.append(m)
    topic = _topic_country(uniq, topic_hint)
    return uniq, topic


def _topic_country(mentions, hint=None):
    if hint:
        g, _ = wd.match_gazetteer(hint)
        if g and g["kind"] == "country":
            return g["qid"]
    score = {}
    for m in mentions:
        if m["kind"] == "country":
            score[m["qid"]] = score.get(m["qid"], 0) + 3
        elif m.get("country"):
            score[m["country"]] = score.get(m["country"], 0) + 1
    return max(score, key=score.get) if score else None


# ---------------------------------------------------------------- shot planning

def _shot_type(ent):
    return {"country": "map", "place": "map", "person": "portrait", "event": "photo",
            "thing": "photo"}.get(ent["kind"], "photo")


def plan(words, duration, gemini_key=None, progress=None, log=print):
    sents = split_sentences(words)
    mentions, topic = link_entities(sents, gemini_key, progress)
    log("Topilgan nomlar: " + ", ".join(f"{m['en']} ({m['kind']})" for m in mentions))
    numbers = find_numbers(words)

    # Visual cues: when each entity's visual should enter.
    cues = []
    for m in mentions:
        if cues and cues[-1]["ent"]["qid"] == m["qid"]:
            continue
        cues.append({"t": m["t"], "ent": m, "sentence": m["sentence"]})

    shots = []
    first_t = cues[0]["t"] if cues else duration
    if first_t > 0.05 or not cues:
        # Opening: the story's main country (or the world) on the map.
        shots.append({"start": 0.0, "end": first_t, "type": "map", "focus": topic,
                      "entities": [topic] if topic else [], "role": "opening"})

    i = 0
    while i < len(cues):
        c = cues[i]
        start = c["t"]
        # Rapid lists ("Candy Crush, H&M, Volvo va ABBA") become one gallery of cards.
        group = [c]
        while (i + len(group) < len(cues)
               and cues[i + len(group)]["sentence"] == c["sentence"]
               and cues[i + len(group)]["t"] - group[-1]["t"] < 2.4
               and cues[i + len(group)]["ent"]["kind"] in ("thing", "person", "event")
               and c["ent"]["kind"] in ("thing", "person", "event")
               and len(group) < 4):
            group.append(cues[i + len(group)])
        nxt = cues[i + len(group)]["t"] if i + len(group) < len(cues) else duration
        if len(group) >= 2:
            shots.append({"start": start, "end": nxt, "type": "gallery",
                          "entities": [g["ent"]["qid"] for g in group],
                          "times": [g["t"] for g in group], "focus": topic})
        else:
            e = c["ent"]
            shot = {"start": start, "end": nxt, "type": _shot_type(e), "entities": [e["qid"]],
                    "focus": e["qid"] if e["kind"] in ("country", "place") else (e.get("country") or topic)}
            # Two places in one sentence -> animated route between them.
            if e["kind"] in ("country", "place") and shots and shots[-1]["type"] == "map" \
                    and shots[-1].get("sentence") == c["sentence"] and shots[-1].get("focus") \
                    and shots[-1]["focus"] != e["qid"]:
                shot["route_from"] = shots[-1]["focus"]
            shot["sentence"] = c["sentence"]
            shots.append(shot)
        i += len(group)

    # A sentence that names nothing, after a photo/portrait, goes back to the main map.
    named = {m["sentence"] for m in mentions}
    split = []
    for sh in shots:
        cur = sh
        if sh["type"] != "map" and topic:
            for si, st in enumerate(sents):
                if si in named or not (cur["start"] + 1.0 < st["start"] < cur["end"] - 0.8):
                    continue
                split.append(dict(cur, end=st["start"]))
                cur = {"start": st["start"], "end": cur["end"], "type": "map", "focus": topic,
                       "entities": [topic], "role": "context"}
        split.append(cur)
    shots = split

    # Long shots (> 9 s) on one subject: split so a second photo/angle can appear.
    final = []
    for s in shots:
        length = s["end"] - s["start"]
        if s["type"] == "photo" and length > 9:
            mid = s["start"] + length / 2
            final.append(dict(s, end=mid))
            final.append(dict(s, start=mid, variant=1))
        else:
            final.append(s)

    # Very short shots (< 0.9 s) merge into the previous one; so do repeated maps.
    merged = []
    for s in final:
        same_map = merged and s["type"] == "map" and merged[-1]["type"] == "map" \
            and merged[-1].get("focus") == s.get("focus") and not s.get("route_from")
        if merged and (s["end"] - s["start"] < 0.9 or same_map):
            merged[-1]["end"] = s["end"]
        else:
            merged.append(s)
    merged[-1]["end"] = duration
    merged[0]["start"] = 0.0

    for k, s in enumerate(merged):
        s["id"] = k
        s["stats"] = [n for n in numbers if s["start"] <= n["t"] < s["end"]]
        s["text"] = " ".join(w["w"] for w in words if s["start"] <= w["s"] < s["end"])
        s["transition"] = "cut" if k == 0 else (
            "fly" if s["type"] == "map" and merged[k - 1]["type"] == "map" else "whip")
        s["dir"] = 1 if k % 2 == 0 else -1

    ents = {m["qid"]: {k: v for k, v in m.items() if k not in ("t", "sentence")} for m in mentions}
    if topic and topic not in ents:
        te = wd.entity(topic)
        if te:
            ents[topic] = te
    for s in merged:  # countries that persons/things belong to (map backgrounds)
        f = s.get("focus")
        if f and f not in ents:
            fe = wd.entity(f)
            if fe:
                ents[f] = fe
    colors = {}
    for q, e in ents.items():
        if e["kind"] == "country":
            colors[q] = COLORS[len(colors) % len(COLORS)]
    return {"sentences": [{k: v for k, v in s.items() if k != "words"} for s in sents],
            "mentions": [{"qid": m["qid"], "en": m["en"], "kind": m["kind"], "t": m["t"]} for m in mentions],
            "topic": topic, "entities": ents, "colors": colors, "shots": merged, "numbers": numbers}
