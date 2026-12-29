"""Draw the app icons into docs/: white feed waves on pine green.

Run by hand when the mark changes (needs Pillow; the build never runs this),
then bump CACHE in docs/sw.js.
  maskable-192/512.png   full squares, which Android masks to the launcher's
                         shape: the mark stays inside the 0.4-radius safe circle
  icon-192/512.png       the same with rounded, see-through corners, for anywhere
                         that shows an icon as it is (Kyle wants no pointy squares)
  icon-180.png           iPhone home screen; a full square, which iOS rounds
  favicon-32.png         the browser tab until the page draws its own, in the
                         open section's colour; never named in the manifest
  icon-mono-512.png      white on transparent, Android themed icons
"""
from pathlib import Path
from PIL import Image, ImageDraw

DOCS = Path(__file__).resolve().parent / "docs"
PINE, PAPER = (1, 121, 111, 255), (255, 255, 247, 255)
WHITE, CLEAR = (255, 255, 255, 255), (255, 255, 255, 0)
BIG, K = 2048, 4                                     # drawn once, large, then scaled down


def waves(fg, bg):
    """The mark, in units of 1/512 of the icon, measured from its centre."""
    img = Image.new("RGBA", (BIG, BIG), bg)
    draw = ImageDraw.Draw(img)
    def disc(x, y, r):
        draw.ellipse([BIG / 2 + (x - r) * K, BIG / 2 + (y - r) * K, BIG / 2 + (x + r) * K, BIG / 2 + (y + r) * K], fill=fg)
    disc(-88, 88, 34)
    ox, oy, half = -118, 118, 21                     # both waves are quarter circles about here
    for r in (130, 218):
        o = r + half
        draw.arc([BIG / 2 + (ox - o) * K, BIG / 2 + (oy - o) * K, BIG / 2 + (ox + o) * K, BIG / 2 + (oy + o) * K],
                 270, 360, fill=fg, width=2 * half * K)
        disc(ox, oy - r, half)                       # round ends
        disc(ox + r, oy, half)
    return img


def rounded(img):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, BIG - 1, BIG - 1), radius=int(BIG * 0.22), fill=255)
    out = img.copy()
    out.putalpha(mask)
    return out


def save(img, size, name):
    img.resize((size, size), Image.LANCZOS).save(DOCS / f"{name}.png", optimize=True)


full = waves(PAPER, PINE)
round_ = rounded(full)
for size in (192, 512):
    save(full.convert("RGB"), size, f"maskable-{size}")
    save(round_, size, f"icon-{size}")
save(full.convert("RGB"), 180, "icon-180")
save(round_, 32, "favicon-32")
save(waves(WHITE, CLEAR), 512, "icon-mono-512")
