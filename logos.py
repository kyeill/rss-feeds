"""Make the home page's section logos: docs/logos/<slug>.png, 96px, see-through.

Run by hand when a logo changes or a section is added (needs Pillow; the build
never runs this), then bump CACHE in docs/sw.js. The page shows them at 30px.
  soccer      the Champions League logo cut down to its ball
  tottenham   the whole cockerel and ball, without the club name under it
  national    The Athletic's A, lifted off its near-black square
"""
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image, ImageChops, ImageFilter

OUT = Path(__file__).resolve().parent / "docs" / "logos"
ESPN = "https://a.espncdn.com/i/"
MICHIGAN = ESPN + "teamlogos/ncaa/500-dark/130.png"
SOURCES = {
    "mfootball": MICHIGAN,
    "mbasketball": MICHIGAN,
    "mhockey": MICHIGAN,
    "tottenham": ESPN + "teamlogos/soccer/500-dark/367.png",
    "tigers": ESPN + "teamlogos/mlb/500/det.png",
    "lions": ESPN + "teamlogos/nfl/500-dark/det.png",
    "pistons": ESPN + "teamlogos/nba/500-dark/det.png",
    "redwings": ESPN + "teamlogos/nhl/500-dark/det.png",
    "cavaliers": ESPN + "teamlogos/nba/500-dark/cle.png",
    "soccer": ESPN + "leaguelogos/soccer/500-dark/2.png",
    "national": "https://upload.wikimedia.org/wikipedia/commons/5/50/The_Athletic_app_icon.png",
}
SIZE = 96


def shapes(alpha):
    """Every separate shape in the picture, as a list of its pixels."""
    w, h = alpha.size
    px, seen, out = alpha.load(), set(), []
    for start in ((x, y) for y in range(h) for x in range(w)):
        if start in seen or px[start] <= 40:
            continue
        seen.add(start)
        todo, shape = [start], []
        while todo:
            x, y = todo.pop()
            shape.append((x, y))
            for q in ((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and px[q] > 40:
                    seen.add(q)
                    todo.append(q)
        out.append(shape)
    return out


def crest_only(im):
    """Tottenham: the arched lettering starts level with the foot of the ball, so a
    straight cut would clip one or the other. Keep the shapes that begin above it."""
    alpha = im.getchannel("A")
    keep = Image.new("L", im.size, 0)
    for shape in shapes(alpha):
        if min(y for _, y in shape) < im.height * .7 and max(y for _, y in shape) < im.height * .78:
            for p in shape:
                keep.putpixel(p, 255)
    im.putalpha(ImageChops.multiply(alpha, keep.filter(ImageFilter.MaxFilter(3))))
    return im


def ball_only(im):
    return im.crop((0, 0, im.width, im.height // 2))         # the wording starts at 56%


def lift_white(im):
    grey = im.convert("L").point(lambda v: max(0, (v - 40) * 255 // 215))
    out = Image.new("RGBA", im.size, (255, 255, 255, 0))
    out.putalpha(grey)
    return out


CUT = {"tottenham": crest_only, "soccer": ball_only, "national": lift_white}


def main():
    OUT.mkdir(exist_ok=True)
    for slug, url in SOURCES.items():
        with urlopen(Request(url, headers={"User-Agent": "logo-maker/1.0"}), timeout=30) as r:
            im = Image.open(BytesIO(r.read())).convert("RGBA")
        im = CUT.get(slug, lambda i: i)(im)
        im = im.crop(im.getchannel("A").getbbox())            # trim, so all sit at one size
        im.thumbnail((SIZE, SIZE), Image.LANCZOS)
        box = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0))
        box.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2))
        box.save(OUT / f"{slug}.png", optimize=True)
        print(slug, im.size)


if __name__ == "__main__":
    main()
