import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
im = Image.open('public/products/retatrutide-vial-30mg.png').convert('RGBA')
flat = Image.new('RGBA', im.size, (255,255,255,255)); flat.alpha_composite(im); im = flat.convert('RGB')
A = np.asarray(im).astype(float)
def heal(x0, x1, y0, y1, pad=5):
    for x in range(x0, x1):
        top = A[y0-pad:y0, x].mean(0); bot = A[y1:y1+pad, x].mean(0)
        for y in range(y0, y1):
            t = (y - y0) / (y1 - y0); A[y, x] = top * (1 - t) + bot * t
# name text
name_px = A[892:918, 484:772].reshape(-1, 3); navy = np.median(name_px[name_px.mean(1) < 110], 0)
heal(478, 778, 884, 926)
# pill: refill inside with its navy, keeping the rounded border
pill = A[944:976, 560:572].reshape(-1, 3).mean(0)
inner = A[944:978, 566:690]
from scipy.ndimage import binary_dilation
mask_white = binary_dilation(inner.mean(2) > pill.mean() + 6, iterations=1)
inner[mask_white] = pill
A[944:978, 566:690] = inner
out = Image.fromarray(A.clip(0, 255).astype(np.uint8))
F = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
S = 4
def text(s, cx, cy_top, cap_h, fill, wght, track=0):
    f = ImageFont.truetype(F, 100 * S); f.set_variation_by_axes([wght])
    # scale so cap height matches
    bb = f.getbbox("H"); scale = cap_h * S / (bb[3] - bb[1])
    f = ImageFont.truetype(F, int(100 * S * scale)); f.set_variation_by_axes([wght])
    ws = [f.getlength(c) for c in s]; tot = sum(ws) + track * S * (len(s) - 1)
    layer = Image.new('L', (int(tot) + 40 * S, int(cap_h * S * 2)), 0); d = ImageDraw.Draw(layer)
    x = 20 * S; bbH = f.getbbox("H")
    for c, wc in zip(s, ws):
        d.text((x, -bbH[1] + cap_h * S * 0.5), c, font=f, fill=255); x += wc + track * S
    layer = layer.resize((layer.width // S, layer.height // S), Image.LANCZOS)
    col = Image.new('RGB', layer.size, tuple(int(v) for v in fill))
    out.paste(col, (int(cx - layer.width / 2), int(cy_top - cap_h * 0.5)), layer)
cx = 627.5
text("BAC WATER", cx, 888, 31, navy, 600, track=2)
text("10ML", cx, 945, 30, (250, 250, 250), 640, track=1)
out.save('/tmp/vo/bac-water-10ml.png')
out.crop((380, 780, 880, 1060)).resize((1000, 560)).save('/tmp/vo/baclabel.png')
