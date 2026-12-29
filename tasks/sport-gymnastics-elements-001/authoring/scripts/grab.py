#!/usr/bin/env python3
"""Grab frames from a video: grab.py <video> <out.jpg> <f1,f2,...> [crop x0,y0,x1,y1 px] [scale]"""
import sys, cv2, numpy as np
v, out, fl = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
crop = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[4] != '-' else None
sc = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
cap = cv2.VideoCapture(v); i = 0; got = {}
while True:
    ok, f = cap.read()
    if not ok or i > max(fl): break
    if i in fl:
        if crop: f = f[crop[1]:crop[3], crop[0]:crop[2]]
        f = cv2.resize(f, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
        cv2.putText(f, f"f{i}", (5, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        got[i] = f
    i += 1
cv2.imwrite(out, np.concatenate([got[k] for k in fl if k in got], 0), [cv2.IMWRITE_JPEG_QUALITY, 90])
