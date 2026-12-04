import sys, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
trim = int(sys.argv[3]) if len(sys.argv) > 3 else 0
im = Image.open(src).convert("RGB")
if trim: im = im.crop((0, trim, im.width, im.height))
L = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(0.8))).astype(float)
h, w = L.shape
bg = np.percentile(L, 99.5)
D = bg - L
D[:4] = 0
# blank any band of another photo touching the top edge (it fades out before the pen starts)
_p = np.median(bg - L, axis=1)
_c = 0
while _c < h // 3 and _p[_c] > 2: _c += 1
if _c: D[:_c + 2] = 0
D[-2:] = 0
# rough vertical extent from the median profile (bridging the highlight band)
prof = np.median(D, axis=1)
on = np.where(prof > 3)[0]
groups = [[on[0], on[0]]]
for r in on[1:]:
    if r - groups[-1][1] <= max(4, int(h * 0.22)): groups[-1][1] = r
    else: groups.append([r, r])
r0, r1 = max(groups, key=lambda g: g[1] - g[0])
ph = r1 - r0
lo, hi = max(0, r0 - ph // 6), min(h, r1 + ph // 6)
mid = (r0 + r1) // 2
top = np.full(w, np.nan); bot = np.full(w, np.nan)
for x in range(w):
    col = D[lo:hi, x]
    # bottom rim: darkest point in the lower half; the pen ends just below it, before the soft shadow
    base = mid - lo + int(ph * 0.28)
    lower = col[base:]
    k = int(np.argmax(lower)); peak = lower[k]
    if peak < 14: continue
    # walk down past the rim while it stays dark
    j = k
    while j + 1 < len(lower) and lower[j + 1] > peak * 0.55: j += 1
    b = lo + base + j
    # top rim: first row from the top that is clearly darker than background
    upper = col[: mid - lo]
    idx = np.where(upper > 6)[0]
    if not len(idx): continue
    t = lo + idx[0]
    if b - t < ph * 0.5: continue
    top[x], bot[x] = t, b
cols = np.where(~np.isnan(top))[0]
c0, c1 = cols[0], cols[-1]
def med(v, k):
    out = v.copy()
    for x in range(c0, c1 + 1):
        s = v[max(c0, x - k):min(c1, x + k) + 1]; s = s[~np.isnan(s)]
        out[x] = np.median(s) if len(s) else np.nan
    return out
top, bot = med(top, 4), med(bot, 4)
span = c1 - c0
core = slice(c0 + int(span * 0.06), c1 - int(span * 0.09))
mt, mb = np.nanmedian(top[core]), np.nanmedian(bot[core])
ph = mb - mt
# ends: last columns that are still (nearly) full pen height, so a small end button or
# stray background beyond the dial never widens the outline
full = np.where(~np.isnan(top) & (bot - top >= ph * 0.9))[0]
c0, c1 = max(c0, full[0]), min(c1, full[-1])
# clean outline: a straight-sided pen with rounded ends (both the cap end and the dial)
r = ph * 0.11
yy = np.arange(h)[:, None].astype(float)
xs = np.arange(w)[None, :].astype(float)
L0, R0, T0, B0 = c0 + 0.6, c1 - 0.6, mt + 0.6, mb - 0.6
# signed distance to a rounded rectangle (negative inside)
qx = np.abs(xs - (L0 + R0) / 2) - ((R0 - L0) / 2 - r)
qy = np.abs(yy - (T0 + B0) / 2) - ((B0 - T0) / 2 - r)
dist = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
alpha = np.clip(0.5 - dist, 0, 1)
a = (alpha * 255).astype(np.uint8)
out = im.convert("RGBA"); out.putalpha(Image.fromarray(a))
out = out.crop(Image.fromarray(a).getbbox())
out.save(dst)
