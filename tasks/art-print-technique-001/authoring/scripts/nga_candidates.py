import os
import csv, sys, re, json
csv.field_size_limit(10**9)
D, OUT = sys.argv[1], sys.argv[2]
objs = {}
with open(f"{D}/objects.csv", newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if r['classification'] == 'Print':
            objs[r['objectid']] = r
imgs = {}
with open(f"{D}/published_images.csv", newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if r['depictstmsobjectid'] in objs and r['viewtype'] == 'primary' and r['openaccess'] == '1':
            imgs[r['depictstmsobjectid']] = r
def dims(s):
    out = {}
    for line in s.split('\n'):
        m = re.match(r'\s*([a-z /()]+?)\s*:\s*([\d.]+)\s*[×x]\s*([\d.]+)\s*(cm|mm)', line.strip().lower())
        if m:
            k = m.group(1).strip(); h=float(m.group(2)); w=float(m.group(3))
            if m.group(4)=='cm': h*=10; w*=10
            out[k]=(h,w)
    return out
PAPER = r'( (printed )?in black)?( on [a-z ]+? paper)?( \[restrike\])?$'
CLS = {
 'engraving': r'^engraving' + PAPER,
 'etching': r'^etching' + PAPER,
 'drypoint': r'^drypoint' + PAPER,
 'mezzotint': r'^mezzotint' + PAPER,
 'aquatint': r'^aquatint' + PAPER,
 'lithograph': r'^lithograph' + PAPER,
 'woodcut': r'^woodcut' + PAPER,
 'wood_engraving': r'^wood engraving' + PAPER,
 'stipple': r'^stipple engraving' + PAPER,
 'crayon_manner': r'^crayon manner( engraving| etching)?' + PAPER,
 'softground': r'^soft-?ground etching' + PAPER,
}
rows = []
for oid, r in objs.items():
    if oid not in imgs: continue
    m = r['medium'].strip().lower()
    for c, pat in CLS.items():
        if re.match(pat, m):
            d = dims(r['dimensions']); im = imgs[oid]
            W, H = int(im['width'] or 0), int(im['height'] or 0)
            ref = d.get('sheet') or d.get('plate') or d.get('image') or d.get('block')
            if 'restrike' in m or 'mounted' in m: continue
            if not ref or not W: continue
            rows.append(dict(cls=c, objectid=oid, accession=r['accessionnum'], title=r['title'], artist=r['attribution'],
                 year=r['beginyear'], medium=r['medium'], dims=r['dimensions'].replace('\n',' | '), W=W, H=H,
                 um_est=round(max(ref)*1000/max(W,H),1), plate=d.get('plate'), sheet=d.get('sheet'),
                 iiif=im['iiifurl'], inscription=(r['inscription'] or '')[:200], markings=(r['markings'] or '')[:200], image=d.get('image'), block=d.get('block')))
json.dump(rows, open(OUT,'w'), indent=0)
print(len(rows))
