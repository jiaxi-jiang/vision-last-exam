"""Ideal-observer evidence: side-by-side 2x zooms (200x200 px windows = 7.0 x 7.0 mm at 35 um/px) of task crops for confusable class pairs,
with the deciding mark circled. Output goes to authoring/evidence/ (not to the solver assets)."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
OUT = W + 'task/art-print-technique-001/authoring/evidence/'; os.makedirs(OUT, exist_ok=True)
man = json.load(open(W + 'task/art-print-technique-001/authoring/selection_manifest.json'))['items']
def task_file(key, cx, cy):
    for it in man:
        if it['museum'] + ':' + it['accession'] == key and abs(it['crop_centre_native_px'][0] - cx) < 1 and abs(it['crop_centre_native_px'][1] - cy) < 1: return it['file']
REN = {(m['key'], m['tile']): m for m in json.load(open(W + 'work/render2/manifest.json'))}
try: font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 15)
except Exception: font = ImageFont.load_default()
PAN = {  # name: (key, tile, window centre in crop px, circle (x, y, r) in zoom px, caption)
 'eng': ('CMA:2001.212', 5, (300, 250), (110, 300, 45), 'engraving: burin line swells, then tapers to a sharp point'),
 'etc': ('NGA:2022.40.66', 1, (250, 300), (190, 345, 45), 'etching: even line width, blunt rounded ends'),
 'dry': ('NGA:2025.84.5', 3, (256, 256), (235, 110, 60), 'drypoint: soft velvety burr halo along the scratch'),
 'sti': ('NGA:1950.14.936', 3, (150, 150), (250, 250, 60), 'stipple: separate dots of similar size on clean paper'),
 'lit': ('NGA:2022.65.1', 2, (330, 200), (200, 200, 60), 'crayon lithograph: irregular specks that follow the stroke'),
 'mez': ('NGA:1950.14.258', 2, (256, 256), (150, 150, 70), 'mezzotint: dense rocked grain; tone without lines or dots'),
 'wcut': ('NGA:1987.54.2', 2, (300, 250), (300, 110, 60), 'woodcut: black lines left standing, knife-cut edges'),
 'weng': ('CMA:1921.1374', 5, (250, 300), (250, 300, 70), 'wood engraving: fine white graver lines cut into black'),
}
PAIRS = [('engraving_vs_etching', 'eng', 'etc'), ('etching_vs_drypoint', 'etc', 'dry'), ('engraving_vs_drypoint', 'eng', 'dry'),
         ('stipple_vs_lithograph', 'sti', 'lit'), ('mezzotint_vs_lithograph', 'mez', 'lit'), ('mezzotint_vs_stipple', 'mez', 'sti'),
         ('woodcut_vs_wood_engraving', 'wcut', 'weng')]
def panel(name):
    key, tile, (cx, cy), (x, y, r), cap = PAN[name]
    m = REN[(key, tile)]
    a = Image.open(m['file']).convert('RGB').crop((cx - 100, cy - 100, cx + 100, cy + 100)).resize((400, 400), Image.LANCZOS)
    d = ImageDraw.Draw(a); d.ellipse([x - r, y - r, x + r, y + r], outline=(230, 0, 0), width=3)
    p = Image.new('RGB', (400, 470), 'white'); p.paste(a, (0, 40)); d = ImageDraw.Draw(p)
    f = task_file(key, m['cx'], m['cy'])
    d.text((4, 2), f'{key} -> {f}', fill=(0, 0, 0), font=font); d.text((4, 20), 'window 200x200 px (7.0 mm), shown 2x', fill=(90, 90, 90), font=font)
    d.text((4, 446), cap, fill=(150, 0, 0), font=font)
    return p
for fn, l, r in PAIRS:
    im = Image.new('RGB', (812, 470), 'white'); im.paste(panel(l), (0, 0)); im.paste(panel(r), (412, 0))
    im.save(OUT + fn + '.png', optimize=True)
print('ok')
