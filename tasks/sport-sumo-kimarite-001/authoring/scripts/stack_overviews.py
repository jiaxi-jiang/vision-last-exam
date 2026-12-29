#!/usr/bin/env python3
"""Stack several overview sheets vertically with an ID label. Usage: python -I stack_overviews.py <out.jpg> <ov_dir> <id>..."""
import sys
import cv2
import numpy as np
out, d, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
ims = []
for i in ids:
    im = cv2.imread(f"{d}/{i}.jpg")
    bar = np.zeros((16, im.shape[1], 3), np.uint8)
    cv2.putText(bar, i, (4, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
    ims += [bar, im]
W = max(x.shape[1] for x in ims)
ims = [np.pad(x, ((0, 0), (0, W - x.shape[1]), (0, 0))) for x in ims]
cv2.imwrite(out, np.vstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 80])
