import json, sys, os
from PIL import Image, ImageDraw
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
man = json.load(open(W + 'work/render2/manifest.json'))
role = sys.argv[1]; cols, rows = 3, 2
items = [m for m in man if m['role'] == role]
os.makedirs(W + 'work/review2', exist_ok=True)
for si in range(0, len(items), cols * rows):
    sh = Image.new('L', (cols * 516, rows * 536), 255); d = ImageDraw.Draw(sh)
    for j, m in enumerate(items[si:si + cols * rows]):
        x, y = (j % cols) * 516, (j // cols) * 536
        sh.paste(Image.open(m['file']), (x, y + 20))
        d.text((x + 4, y + 4), f"{m['cls']} {m['key']} t{m['tile']} um{m['um']}", fill=0)
    sh.save(W + f'work/review2/{role}_{si // (cols * rows):02d}.png')
print(len(items))
