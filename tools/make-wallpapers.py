#!/usr/bin/env python3
"""Draw the We ❤️ Omarchy wallpapers as pixel art.

Every wallpaper is laid out on a 192x108 grid of cells, then scaled 20x with
nearest-neighbour sampling to exactly 3840x2160 (4K, 16:9), so each cell
becomes a crisp 20x20 block on a true-black (#000000) background.

  1-we-heart-omarchy.png   the Omarchy wordmark ringed by pixel hearts
  2-pixel-hearts.png       the same hearts on their own

The wordmark comes from Omarchy's own logo.svg, which is already pixel art
(an 81x19 grid of 15-unit squares), so it drops onto the grid as-is.

Usage: tools/make-wallpapers.py [path/to/logo.svg]
Needs python3, rsvg-convert and ImageMagick (magick).
"""

import os
import random
import subprocess
import sys
import tempfile

GRID_W, GRID_H = 192, 108
SCALE = 20  # 192x108 cells * 20 = 3840x2160

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "backgrounds")
LOGO_SVG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.environ.get("OMARCHY_PATH", "/usr/share/omarchy"), "logo.svg")

# Heart colours from colors.toml: (fill, shadow edge, highlight).
HEART_COLORS = [
    ("#ff1f4b", "#a8102f", "#ff8fa3"),  # bright red
    ("#dc143c", "#7d0a22", "#ff667f"),  # crimson
    ("#ff5fa2", "#b81f63", "#ffc2dc"),  # hot pink
    ("#ff9ec7", "#d6528c", "#ffe3ee"),  # bubblegum pink
    ("#e0115f", "#850a39", "#ff7aab"),  # raspberry
]

# Wordmark bands, top to bottom: blush to crimson, like Omarchy's splash
# logo, which shades its 19 rows in five bands (0-4, 5-6, 7-10, 11-13, 14-18).
LOGO_BANDS = [
    (0, 5, "#ffd6e6"),
    (5, 7, "#ff9ec7"),
    (7, 11, "#ff5fa2"),
    (11, 14, "#ff1f4b"),
    (14, 19, "#dc143c"),
]

# Sprites, smallest first. 'X' is a filled cell.
SPRITES = [
    [".X.X.",
     "XXXXX",
     "XXXXX",
     ".XXX.",
     "..X.."],
    [".XX.XX.",
     "XXXXXXX",
     "XXXXXXX",
     ".XXXXX.",
     "..XXX..",
     "...X..."],
    [".XX...XX.",
     "XXXX.XXXX",
     "XXXXXXXXX",
     "XXXXXXXXX",
     ".XXXXXXX.",
     "..XXXXX..",
     "...XXX...",
     "....X...."],
    ["..XXX...XXX..",
     ".XXXXX.XXXXX.",
     "XXXXXXXXXXXXX",
     "XXXXXXXXXXXXX",
     "XXXXXXXXXXXXX",
     "XXXXXXXXXXXXX",
     ".XXXXXXXXXXX.",
     "..XXXXXXXXX..",
     "...XXXXXXX...",
     "....XXXXX....",
     ".....XXX.....",
     "......X......"],
]
SPRITE_WEIGHTS = [5, 4, 3, 1.4]


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def dim(rgb, f):
    return tuple(round(c * f) for c in rgb)


def shade_heart(sprite, colors, brightness):
    """Cells of one heart: fill, a darker edge on the lower right, and a
    highlight in the top-left lobe (on hearts big enough to carry one)."""
    fill, edge, high = (dim(hex_rgb(c), brightness) for c in colors)
    h, w = len(sprite), len(sprite[0])
    on = lambda x, y: 0 <= x < w and 0 <= y < h and sprite[y][x] == "X"
    cells = {}
    for y in range(h):
        for x in range(w):
            if not on(x, y):
                continue
            c = fill
            if not on(x + 1, y) or not on(x, y + 1):
                c = edge
            cells[(x, y)] = c
    if w >= 7:
        # The first filled cells one row into the left lobe catch the light.
        lobe = [x for x in range(w // 2) if on(x, 1) and on(x - 1, 1)]
        for x in lobe[:1 if w < 13 else 2]:
            cells[(x, 1)] = high
        if w >= 9:
            cells[(lobe[0] - 1 if lobe else 1, 2)] = high
    return cells


def logo_cells():
    """Rasterise logo.svg and read back its 81x19 grid of squares."""
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, "logo.png")
        subprocess.run(["rsvg-convert", "-w", "1215", "-h", "285", "-o", png,
                        LOGO_SVG], check=True)
        raw = subprocess.run(["magick", png, "-alpha", "extract", "-depth", "8",
                              "gray:-"], check=True, capture_output=True).stdout
    w = 1215
    grid = set()
    for gy in range(19):
        for gx in range(81):
            if raw[(gy * 15 + 7) * w + gx * 15 + 7] > 127:
                grid.add((gx, gy))
    return grid


def blank():
    return [[(0, 0, 0)] * GRID_W for _ in range(GRID_H)]


def place_hearts(rng, keep_out, count, pull=None, within=None):
    """Scatter hearts without overlap. keep_out is a list of cell rectangles
    (x0, y0, x1, y1) to stay clear of. With pull=(cx, cy), hearts gather
    towards that point; with within=(x0, y0, x1, y1), they stay inside it."""
    taken = list(keep_out)
    hearts = []
    tries = 0
    while len(hearts) < count and tries < 200000:
        tries += 1
        si = rng.choices(range(len(SPRITES)), SPRITE_WEIGHTS)[0]
        sp = SPRITES[si]
        w, h = len(sp[0]), len(sp)
        x = rng.randrange(1, GRID_W - w - 1)
        y = rng.randrange(3, GRID_H - h - 1)  # rows 0-2 stay clear for the bar
        if within and not (within[0] <= x and x + w <= within[2] and
                           within[1] <= y and y + h <= within[3]):
            continue
        if pull:
            # Nearer the centre is likelier: an elliptical falloff.
            dx = (x + w / 2 - pull[0]) / (GRID_W / 2)
            dy = (y + h / 2 - pull[1]) / (GRID_H / 2)
            if rng.random() > max(0.12, 1.15 - (dx * dx + dy * dy) ** 0.5):
                continue
        gap = 2 if si < 2 else 3
        box = (x - gap, y - gap, x + w + gap, y + h + gap)
        if any(box[0] < t[2] and t[0] < box[2] and box[1] < t[3] and t[1] < box[3]
               for t in taken):
            continue
        taken.append((x, y, x + w, y + h))
        # Small hearts sit back a little, dimmer, for a touch of depth. Only
        # the reds dim: a dimmed pink turns a muddy mauve.
        ci = rng.randrange(len(HEART_COLORS))
        brightness = 1.0
        if ci in (0, 1, 4) and si < 2:
            brightness = rng.choice([0.5, 0.65, 1.0] if si == 0 else [0.75, 1.0])
        hearts.append((x, y, si, ci, brightness))
    return hearts


def draw_hearts(img, hearts):
    for x, y, si, ci, b in hearts:
        for (cx, cy), c in shade_heart(SPRITES[si], HEART_COLORS[ci], b).items():
            img[y + cy][x + cx] = c


def draw_sparkles(img, rng, count, avoid):
    """Single-cell glints in pale pink, some with a dimmer plus around them."""
    pale = hex_rgb("#ffc2dc")
    n = 0
    while n < count:
        x, y = rng.randrange(2, GRID_W - 2), rng.randrange(4, GRID_H - 2)
        if any(a[0] - 2 <= x < a[2] + 2 and a[1] - 2 <= y < a[3] + 2 for a in avoid):
            continue
        if any(img[y + dy][x + dx] != (0, 0, 0)
               for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
            continue
        big = rng.random() < 0.35
        img[y][x] = pale if big else dim(pale, 0.55)
        if big:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                img[y + dy][x + dx] = dim(pale, 0.35)
        avoid.append((x - 1, y - 1, x + 2, y + 2))
        n += 1


def save(img, name):
    path = os.path.join(OUT, name)
    data = b"".join(bytes(c) for row in img for c in row)
    subprocess.run(["magick", "-size", f"{GRID_W}x{GRID_H}", "-depth", "8",
                    "rgb:-", "-filter", "point", "-scale", f"{SCALE * 100}%",
                    "-strip", "-define", "png:compression-level=9", path],
                   input=data, check=True)
    print(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    logo = logo_cells()
    lx, ly = (GRID_W - 81) // 2, (GRID_H - 19) // 2
    logo_box = (lx - 8, ly - 7, lx + 81 + 8, ly + 19 + 7)

    # 1: the wordmark, with hearts gathered around it.
    rng = random.Random(214)  # 2/14
    hearts = place_hearts(rng, [logo_box], 70, pull=(GRID_W / 2, GRID_H / 2))
    img = blank()
    for gx, gy in logo:
        color = next(c for a, b, c in LOGO_BANDS if a <= gy < b)
        img[ly + gy][lx + gx] = hex_rgb(color)
    draw_hearts(img, hearts)
    draw_sparkles(img, rng, 40, [logo_box])
    save(img, "1-we-heart-omarchy.png")

    # 2: the same hearts, with more filling the space the wordmark held.
    img = blank()
    boxes = [(x, y, x + len(SPRITES[s][0]), y + len(SPRITES[s])) for x, y, s, _, _ in hearts]
    more = place_hearts(rng, boxes, 16, within=logo_box)
    draw_hearts(img, hearts + more)
    draw_sparkles(img, rng, 46, [])
    save(img, "2-pixel-hearts.png")


if __name__ == "__main__":
    main()
