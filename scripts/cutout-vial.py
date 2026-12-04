"""Cut a vial out of its white-background product photo.

usage: python3 scripts/cutout-vial.py <photo.png> <out.png> [height]

The outline is rebuilt as a clean, left-right symmetric vial shape (cap, crimp, neck,
shoulder, body, rounded base), so the edge never picks up background or the floor shadow.
Small photos are enlarged and sharpened to the output height (default 1000 px).
"""
import sys, numpy as np
from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
out_h = int(sys.argv[3]) if len(sys.argv) > 3 else 1000

im = Image.open(src).convert("RGBA")
# flatten any existing transparency onto white so every photo starts the same way
flat = Image.new("RGBA", im.size, (255, 255, 255, 255)); flat.alpha_composite(im)
im = flat.convert("RGB")
L = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(0.6))).astype(float)
h, w = L.shape
bg = np.percentile(L, 99.5)
D = bg - L
D[:, :2] = 0; D[:, -2:] = 0; D[:2] = 0; D[-2:] = 0

thr = 8
left = np.full(h, np.nan); right = np.full(h, np.nan)
for y in range(h):
    idx = np.where(D[y] > thr)[0]
    if len(idx) >= 3:
        left[y], right[y] = idx[0], idx[-1]
rows = np.where(~np.isnan(left))[0]
widths = right - left
wmax = np.nanpercentile(widths, 90)
body = rows[widths[rows] > wmax * 0.9]
cx = np.median((left[body] + right[body]) / 2)
# half-width: the nearer edge, so a shadow or reflection on one side can't widen the vial
hw = np.minimum(cx - left, right - cx)

def medfilt(v, k):
    out = v.copy()
    for i in range(len(v)):
        s = v[max(0, i - k):i + k + 1]; s = s[~np.isnan(s)]
        out[i] = np.median(s) if len(s) else np.nan
    return out

hw = medfilt(hw, 3)
hmax = np.nanmedian(hw[body])
# top: first row of the cap; bottom: last row that is still (nearly) full body width
top = rows[0]
full = np.where(hw >= hmax * 0.85)[0]
bottom = full[-1]
hw[:top] = np.nan; hw[bottom + 1:] = np.nan
# body rows: perfectly straight sides
body_start = np.where(hw >= hmax * 0.995)[0][0]
snap = (np.arange(h) >= body_start) & (hw >= hmax * 0.96) & (hw <= hmax * 1.04)
hw[snap] = hmax
# no row may stick out wider than the cap or body
cap_rows = np.arange(top, top + int((bottom - top) * 0.16))
cap_hw = np.nanmedian(hw[cap_rows])
hw = np.minimum(hw, np.where(np.arange(h) < top + (bottom - top) * 0.2, cap_hw, hmax))
hw = np.round(hw * 2) / 2  # kill single-pixel wobble

# rounded base and slightly rounded cap corners
r_base = hmax * 0.16
r_cap = cap_hw * 0.06
for y in range(h):
    if np.isnan(hw[y]):
        continue
    d = bottom - y
    if d < r_base:
        hw[y] = min(hw[y], hmax - r_base + np.sqrt(max(0.0, r_base ** 2 - (r_base - d) ** 2)))
    d = y - top
    if d < r_cap:
        hw[y] = min(hw[y], cap_hw - r_cap + np.sqrt(max(0.0, r_cap ** 2 - (r_cap - d) ** 2)))

# anti-aliased mask, shrunk ~0.6 px so no background survives
xs = np.arange(w)[None, :]
H = np.nan_to_num(hw, nan=-10)[:, None] - 0.6
alpha = np.clip(H - np.abs(xs - cx) + 0.5, 0, 1)
ys = np.arange(h)[:, None]
alpha *= np.clip(np.minimum(ys - top + 0.5, bottom - ys + 0.5), 0, 1)

out = im.convert("RGBA")
out.putalpha(Image.fromarray((alpha * 255).astype(np.uint8)))
out = out.crop(out.getchannel("A").getbbox())
if out.height != out_h:
    up = out_h > out.height
    rgb = out.convert("RGB").resize((round(out.width * out_h / out.height), out_h), Image.LANCZOS)
    a = out.getchannel("A").resize(rgb.size, Image.LANCZOS)
    if up:
        rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.6, percent=90, threshold=2))
    out = rgb.convert("RGBA"); out.putalpha(a)
out.save(dst)
