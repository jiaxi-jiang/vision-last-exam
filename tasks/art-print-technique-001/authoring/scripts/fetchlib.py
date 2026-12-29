import urllib.request, time, io, os, json
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
UA = "Mozilla/5.0 (compatible; research-client/1.0)"
def http(url, tries=5, timeout=180):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(3 * (k + 1))
def nga_region(iiif, x, y, w, h, size='full'):
    data = http(f"{iiif}/{x},{y},{w},{h}/{size}/0/default.jpg")
    return Image.open(io.BytesIO(data))
def nga_overview(iiif, maxdim=1600):
    data = http(f"{iiif}/full/!{maxdim},{maxdim}/0/default.jpg")
    return Image.open(io.BytesIO(data))
