"""For each selected print, look for impressions of the same print in the other museum (NGA open data CSV / CMA Open Access API)."""
import os
import json, sys, csv, re, time, urllib.parse, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetchlib
csv.field_size_limit(10**9)
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
SEL = json.load(open(W + 'work/sel/final_selection.json'))
C = {c['key']: c for c in json.load(open(W + 'work/meta/cands_all.json'))}
nga = [r for r in csv.DictReader(open(W + 'data_raw/nga_opendata/objects.csv', encoding='utf-8')) if r['classification'] == 'Print']
def norm(s): return re.sub(r'[^a-z0-9 ]', ' ', (s or '').lower()).split()
def surname(a):
    a = (a or '').split(';')[0]; a = re.sub(r'\(.*', '', a).strip()
    a = re.sub(r'\b(after|attributed to|workshop of|follower of|circle of)\b.*', '', a, flags=re.I).strip()
    return norm(a)[-1] if norm(a) else ''
out = {}
for cls, d in SEL.items():
    for role in ('ref', 'query'):
        for k in d[role]:
            c = C[k]; sn = surname(c['artist']); tt = ' '.join(norm(c['title']))
            hits = []
            if c['museum'] == 'CMA':
                for r in nga:
                    if sn and sn in norm(r['attribution']):
                        s = difflib.SequenceMatcher(None, tt, ' '.join(norm(r['title']))).ratio()
                        if s > 0.6: hits.append(dict(museum='NGA', acc=r['accessionnum'], title=r['title'], artist=r['attribution'], medium=r['medium'], score=round(s, 2), url=f"https://www.nga.gov/collection/art-object-page.{r['objectid']}.html"))
            else:
                q = ' '.join(norm(c['title'])[:6])
                if sn and sn not in ('artist', 'unknown', 'century'):
                    u = 'https://openaccess-api.clevelandart.org/api/artworks/?' + urllib.parse.urlencode(dict(q=f"{q}", type='Print', limit=50))
                    try:
                        data = json.loads(fetchlib.http(u))['data']
                    except Exception as e:
                        data = []; print('err', k, e)
                    for r in data:
                        art = '; '.join(x.get('description', '') for x in (r.get('creators') or []))
                        if sn in norm(art):
                            s = difflib.SequenceMatcher(None, tt, ' '.join(norm(r['title']))).ratio()
                            if s > 0.6: hits.append(dict(museum='CMA', acc=r['accession_number'], title=r['title'], artist=art, medium=r.get('technique'), score=round(s, 2), url=r.get('url'), cc0=r.get('share_license_status')))
                    time.sleep(1.0)
            out[k] = dict(cls=cls, role=role, artist=c['artist'], title=c['title'], medium=c['medium'], hits=hits)
            print(k, cls, role, '|', c['artist'][:25], '|', c['title'][:40], '|', [(h['acc'], h['medium']) for h in hits])
json.dump(out, open(W + 'work/meta/gt_corroboration.json', 'w'), indent=1)
