import os
import json, sys, glob, re
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
nga = json.load(open(W + 'work/meta/nga_cands.json'))
out = []
for r in nga:
    out.append(dict(museum='NGA', key='NGA:' + r['accession'], objectid=r['objectid'], accession=r['accession'], cls=r['cls'],
        title=r['title'], artist=r['artist'], year=r['year'], medium=r['medium'], dims=r['dims'], W=r['W'], H=r['H'],
        um_est=r['um_est'], src=r['iiif'], plate=r['plate'], sheet=r['sheet'], inscription=r['inscription'], markings=r['markings'], image_dims=r.get('image') or r.get('block'),
        url=f"https://www.nga.gov/collection/art-object-page.{r['objectid']}.html", licence='CC0 (NGA Open Access)'))
MAP = {'engraving':'engraving','etching':'etching','drypoint':'drypoint','mezzotint':'mezzotint','aquatint':'aquatint','lithograph':'lithograph',
       'woodcut':'woodcut','wood engraving':'wood_engraving','stipple engraving':'stipple','soft-ground etching':'softground','crayon manner':'crayon_manner'}
seen = {}
for fn in glob.glob(W + 'data_raw/cma_api/cma_*.json'):
    for r in json.load(open(fn)): seen[r['id']] = r
for r in seen.values():
    t = (r['technique'] or '').strip().lower()
    if t not in MAP: continue
    if r.get('share_license_status') != 'CC0': continue
    im = (r.get('images') or {}).get('full')
    d = r.get('dimensions') or {}
    def mm(k):
        v = d.get(k)
        return (round(v['height']*1000,1), round(v['width']*1000,1)) if v and v.get('height') and v.get('width') else None
    ref = mm('sheet') or mm('platemark') or mm('image') or mm('overall')
    if not im or not ref: continue
    Wd, Hd = int(im['width']), int(im['height'])
    creators = r.get('creators') or []
    out.append(dict(museum='CMA', key='CMA:' + r['accession_number'], objectid=r['id'], accession=r['accession_number'], cls=MAP[t],
        title=r['title'], artist='; '.join(c.get('description','') for c in creators), year=r.get('creation_date_earliest'), medium=r['technique'],
        dims=r.get('measurements'), W=Wd, H=Hd, um_est=round(max(ref)*1000/max(Wd,Hd),1), src=im['url'], plate=mm('platemark'), sheet=mm('sheet'),
        image_dims=mm('image'), inscription=json.dumps(r.get('inscriptions'))[:300], markings='', url=r.get('url'), licence='CC0 (CMA Open Access)',
        tombstone=r.get('tombstone'), collection=r.get('collection')))
json.dump(out, open(W + 'work/meta/cands_all.json', 'w'), indent=0)
import collections
c = collections.Counter((x['museum'], x['cls']) for x in out if x['um_est'] <= 36)
for k in sorted(c): print(k, c[k])
