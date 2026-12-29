import json, sys, os, io, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetchlib
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
OUT = W + 'data_raw/overviews/'; os.makedirs(OUT, exist_ok=True)
C = json.load(open(W + 'work/meta/cands_all.json'))
keys = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and sys.argv[1] != 'auto' else None
def want(c):
    if keys is not None: return c['key'] in keys
    return c['cls'] not in ('engraving', 'etching', 'woodcut') and c['um_est'] <= 40
todo = [c for c in C if want(c)]
def one(c):
    fn = OUT + c['key'].replace(':', '_').replace('/', '-') + '.jpg'
    if os.path.exists(fn): return
    try:
        if c['museum'] == 'NGA':
            data = fetchlib.http(f"{c['src']}/full/!1200,1200/0/default.jpg")
        else:
            data = fetchlib.http(c['src'].replace('_full.tif', '_web.jpg'))
        Image.open(io.BytesIO(data)).verify()
        open(fn, 'wb').write(data)
    except Exception as e:
        print('fail', c['key'], e)
with ThreadPoolExecutor(4) as ex: list(ex.map(one, todo))
print(len(todo))
