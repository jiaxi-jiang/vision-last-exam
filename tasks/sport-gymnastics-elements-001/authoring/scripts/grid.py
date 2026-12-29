#!/usr/bin/env python3
"""Frame with coordinate grid: grid.py <video> <frame> <out.jpg> [x0,y0,x1,y1] [scale]"""
import sys, cv2
v, fi, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
crop = [int(t) for t in sys.argv[4].split(',')] if len(sys.argv) > 4 else [0, 0, 1280, 720]
sc = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
cap = cv2.VideoCapture(v)
for _ in range(fi + 1):
    ok, f = cap.read()
x0, y0, x1, y1 = crop
for x in range((x0 // 50) * 50, x1, 50):
    cv2.line(f, (x, y0), (x, y1), (0, 255, 255) if x % 100 == 0 else (0, 128, 128), 1)
    if x % 100 == 0: cv2.putText(f, str(x), (x + 2, y0 + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
for y in range((y0 // 50) * 50, y1, 50):
    cv2.line(f, (x0, y), (x1, y), (0, 255, 255) if y % 100 == 0 else (0, 128, 128), 1)
    if y % 100 == 0: cv2.putText(f, str(y), (x0 + 2, y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
f = f[y0:y1, x0:x1]
cv2.imwrite(out, cv2.resize(f, None, fx=sc, fy=sc), [cv2.IMWRITE_JPEG_QUALITY, 88])
