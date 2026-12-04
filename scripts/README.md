# Image scripts

Python 3 with numpy and Pillow.

## Mountain layers (`public/mountain/`)
Renders the rock-and-snow range as three depth layers for the parallax hero.

```bash
python3 scripts/render-mountain.py 2400 1500 layer far.png 0.72 1.0
python3 scripts/render-mountain.py 2400 1500 layer massif.png 0.18 0.72
python3 scripts/render-mountain.py 2400 1500 layer snow.png -0.40 0.18
```
Then save each as WebP (`<name>.webp` at 2400 px and `<name>-sm.webp` at 1200 px).

## Pen cut-outs (`public/pens/`)
Removes the white background from a pen photo so it can float over the mountain.

```bash
python3 scripts/cutout-pen.py public/products/<pen>.png /tmp/<pen>.png
```
Save the result as `public/pens/<pen>.webp` (max 1200 px wide) and add its size to
`src/lib/cutout-sizes.json`.
The outline is rebuilt as a clean, straight-sided pen with rounded ends, so the cap end and
the dial never pick up notches or bits of the background.

## Vial cut-outs (`public/vials/`)
```bash
python3 scripts/cutout-vial.py public/products/<vial>.png /tmp/<vial>.png
```
Rebuilds a clean, symmetric vial outline (no floor shadow, rounded base) and enlarges small
photos to 1000 px tall. Save as `public/vials/<vial>.webp`, add its size to
`src/lib/cutout-sizes.json` and its name to `VIAL_CUTOUTS` in `src/lib/pens.ts`.

`scripts/bac-water-label.py` made `public/products/bac-water-vial-10ml.png` by relabelling
the Retatrutide 30 mg vial photo.

## Nasal sprays (`public/sprays/`)
Amber glass bottles rendered in 3D with Blender (`pip install bpy`).
```bash
rsvg-convert -h 700 public/logo/cellexa-logo.svg -o /tmp/spray-logo.png
python3 scripts/spray/label.py SELANK "10 MG" /tmp/selank-label.png
python3 scripts/spray/render.py /tmp/selank-label.png /tmp/selank.png 96 1400
```
Crop to the bottle, resize to 1000 px tall and save as `public/sprays/<name>-spray-10mg.webp`.
