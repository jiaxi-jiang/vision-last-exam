import json, sys, time, urllib.request, urllib.parse, os
OUT = sys.argv[1]
UA = "Mozilla/5.0 (compatible; research-client/1.0)"
techs = sys.argv[2:]
for t in techs:
    fn = os.path.join(OUT, f"cma_{t.replace(' ','_')}.json")
    if os.path.exists(fn): continue
    allrec = []; skip = 0
    while True:
        q = urllib.parse.urlencode(dict(type='Print', technique=t, cc0=1, has_image=1, limit=200, skip=skip))
        req = urllib.request.Request("https://openaccess-api.clevelandart.org/api/artworks/?" + q, headers={'User-Agent': UA})
        for attempt in range(6):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.load(r)
                break
            except Exception as e:
                print('retry', e, flush=True); time.sleep(5*(attempt+1))
        else:
            raise SystemExit('failed')
        recs = d['data']
        for x in recs:
            allrec.append({k: x.get(k) for k in ('id','accession_number','title','creation_date','creation_date_earliest','technique','measurements','dimensions','images','tombstone','culture','creators','collection','inscriptions','fun_fact','digital_description','wall_description','url','share_license_status','current_location','citations')})
        skip += len(recs)
        print(t, skip, d['info']['total'], flush=True)
        if not recs or skip >= d['info']['total']: break
        time.sleep(1)
    json.dump(allrec, open(fn, 'w'))
