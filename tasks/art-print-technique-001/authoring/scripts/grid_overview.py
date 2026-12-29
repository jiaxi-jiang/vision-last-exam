import os
import sys
from PIL import Image, ImageDraw
W = os.environ.get('PRINT_WORK_ROOT', '.').rstrip('/') + '/'
out = sys.argv[1]; keys = sys.argv[2].split(',')
tiles = []
for k in keys:
    im = Image.open(W + 'data_raw/overviews/' + k.replace(':', '_') + '.jpg').convert('RGB')
    im = im.resize((int(im.width * 800 / im.height), 800))
    d = ImageDraw.Draw(im)
    for f in range(0, 101, 5):
        x = int(im.width * f / 100); y = int(im.height * f / 100)
        col = (255, 0, 0) if f % 10 == 0 else (0, 120, 255)
        d.line([(x, 0), (x, im.height)], fill=col, width=1); d.line([(0, y), (im.width, y)], fill=col, width=1)
        if f % 10 == 0:
            d.text((x + 2, 2), str(f), fill=(255, 0, 0)); d.text((2, y + 2), str(f), fill=(255, 0, 0))
    d.text((40, 20), k, fill=(0, 0, 0))
    tiles.append(im)
Wt = sum(t.width for t in tiles) + 10 * len(tiles)
sheet = Image.new('RGB', (Wt, 800), 'white'); x = 0
for t in tiles: sheet.paste(t, (x, 0)); x += t.width + 10
sheet.save(out)
