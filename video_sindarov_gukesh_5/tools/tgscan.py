import re, sys, json, html, urllib.request, urllib.parse, time
UA = {'User-Agent': 'Mozilla/5.0'}
def get(u):
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8', 'replace')
        except Exception as e:
            time.sleep(3)
    return ''

def parse(page, ch):
    out = []
    for blk in page.split('<div class="tgme_widget_message_wrap')[1:]:
        m = re.search(r'data-post="([^"]+)"', blk)
        if not m: continue
        post = m.group(1)
        d = re.search(r'<time datetime="([^"]+)"', blk)
        text = re.search(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', blk, re.S)
        text = html.unescape(re.sub('<[^>]+>', ' ', text.group(1))) if text else ''
        vids = re.findall(r'<video[^>]+src="([^"]+)"', blk)
        dur = re.findall(r'message_video_duration[^>]*>([^<]+)<', blk)
        photos = re.findall(r"tgme_widget_message_photo_wrap[^>]+background-image:url\('([^']+)'\)", blk)
        thumbs = re.findall(r"tgme_widget_message_video_thumb\"[^>]+background-image:url\('([^']+)'\)", blk)
        out.append(dict(post=post, date=d.group(1) if d else '', text=' '.join(text.split())[:300], videos=vids, dur=dur, photos=photos, thumbs=thumbs))
    return out

def main():
  pass
if __name__ == "__main__":
    res = {}
    for ch in sys.argv[2:]:
        for q in sys.argv[1].split(','):
            page = get(f'https://t.me/s/{ch}?q={urllib.parse.quote(q)}')
            for p in parse(page, ch):
                if p['date'] < '2026-11-20': continue
                res[p['post']] = p
            time.sleep(1)
    for p in sorted(res.values(), key=lambda x: x['date']):
        if p['videos'] or p['photos']:
            print(p['post'], p['date'][:16], 'V', len(p['videos']), p['dur'], 'P', len(p['photos']), '|', p['text'][:140])
    json.dump(list(res.values()), open('tg_index.json', 'w'), ensure_ascii=False, indent=1)
