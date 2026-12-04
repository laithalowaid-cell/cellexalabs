"""Cream wrap-around label for the amber nasal-spray render.
usage: python3 label.py NAME DOSE out.png"""
import sys
from PIL import Image, ImageDraw, ImageFont

name, dose, out = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 3200, 1400
CREAM = (243, 238, 228, 255)
NAVY = (11, 26, 53, 255)
NAVY2 = (18, 40, 90, 255)
F = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
im = Image.new("RGBA", (W, H), CREAM)
d = ImageDraw.Draw(im)
cx = W // 2


def font(size, wght):
    f = ImageFont.truetype(F, size)
    f.set_variation_by_axes([wght])
    return f


def spaced(text, f, y, fill, track):
    ws = [d.textlength(c, font=f) for c in text]
    tot = sum(ws) + track * (len(text) - 1)
    x = cx - tot / 2
    for c, wc in zip(text, ws):
        d.text((x, y), c, font=f, fill=fill, anchor="ls")
        x += wc + track
    return tot


# thin navy bands top and bottom
d.rectangle((0, 40, W, 52), fill=NAVY2)
d.rectangle((0, H - 52, W, H - 40), fill=NAVY2)

logo = Image.open("/tmp/spray-logo.png").convert("RGBA")
lw = 900
logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
im.alpha_composite(logo, (cx - lw // 2, 150))

# product name, shrunk to fit the front of the bottle
size = 250
while True:
    f = font(size, 720)
    if d.textlength(name, font=f) + 14 * (len(name) - 1) <= 1050:
        break
    size -= 6
spaced(name, f, 660, NAVY, 14)

# dose pill
f = font(120, 700)
tw = d.textlength(dose, font=f) + 8 * (len(dose) - 1)
pw, ph = tw + 130, 170
x0, y0 = cx - pw / 2, 730
d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=30, fill=NAVY)
spaced(dose, f, y0 + ph / 2 + 44, (250, 248, 242, 255), 8)

spaced("NASAL SPRAY", font(78, 600), 1030, NAVY2, 22)
d.line((cx - 480, 1080, cx + 480, 1080), fill=NAVY2, width=5)
spaced("RESEARCH USE ONLY", font(54, 560), 1165, NAVY2, 10)
spaced("NOT FOR HUMAN CONSUMPTION", font(54, 560), 1245, NAVY2, 10)
im.save(out)
