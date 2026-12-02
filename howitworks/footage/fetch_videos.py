"""Fetch free Pixabay stock VIDEOS listed in videos_requests.json into howitworks/footage/clips/ (hook-first format).
Request: {"name": "knuckles_crack", "q": "cracking knuckles", "must": "hand", "avoid": "...", "id": optional pinned id,
          "max_s": 30, "n": 3}  -> saves up to n clips as <name>_<k>.mp4 (+ .json with the Pixabay page/user/tags).
Prefers the largest rendition under ~45 MB (vertical crops need resolution). Skips names already present."""
import json, os, sys, time, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'clips'); os.makedirs(OUT, exist_ok=True)
KEY = os.environ.get('PIXABAY_KEY') or sys.exit('PIXABAY_KEY secret is missing')
def get(url, raw=True):
    req = urllib.request.Request(url, headers={'User-Agent': 'whatif-footage/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r: return r.read()
def api(**p):
    p['key'] = KEY; p.setdefault('safesearch', 'true'); p.setdefault('per_page', 50)
    return json.loads(get('https://pixabay.com/api/videos/?' + urllib.parse.urlencode(p)))
log = []
for r in json.load(open(os.path.join(HERE, 'videos_requests.json'))):
    name = r['name']; n = r.get('n', 3)
    if os.path.exists(os.path.join(OUT, f'{name}_1.mp4')): continue
    try:
        hits = api(id=r['id'])['hits'] if r.get('id') else api(q=r['q']).get('hits', [])
        must = [w.strip() for w in (r.get('must') or r['q'].split()[0]).lower().split('|') if w.strip()]   # ANY of these (| separated) must be a tag
        avoid = [w.strip() for w in r.get('avoid', '').lower().split(',') if w.strip()]
        def ok(h):
            tags = h['tags'].lower()
            return (r.get('id') or (any(m in tags for m in must) and not any(a in tags for a in avoid))) and h['duration'] <= r.get('max_s', 30)
        hits = [h for h in hits if ok(h)][:n]
        k = 0
        for h in hits:
            for size in ('large', 'medium', 'small'):
                v = h['videos'].get(size) or {}
                if v.get('url') and 0 < v.get('size', 0) < 45e6: break
            else: continue
            k += 1; dst = os.path.join(OUT, f'{name}_{k}.mp4')
            open(dst, 'wb').write(get(v['url']))
            json.dump({'pixabay_id': h['id'], 'page': h['pageURL'], 'user': h['user'], 'tags': h['tags'], 'duration': h['duration'],
                       'w': v.get('width'), 'h': v.get('height'), 'query': r.get('q')}, open(dst[:-4] + '.json', 'w'), indent=1)
            log.append(f"OK {name}_{k} <- {h['id']} {v.get('width')}x{v.get('height')} {h['duration']}s [{h['tags']}]")
        if k == 0: log.append(f"MISS {name} ({r.get('q')})")
    except Exception as e: log.append(f"ERR {name}: {e}")   # Pixabay sometimes 500s on long queries: use 1-2 words
    time.sleep(0.7)
print('\n'.join(log) or 'nothing to fetch'); open(os.path.join(OUT, '_last_fetch.log'), 'w').write('\n'.join(log) + '\n')
