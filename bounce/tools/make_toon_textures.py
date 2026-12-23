"""Knitted cloth for the sculpted characters (render/toonkit.py): every stitch is drawn as a real "V" of twisted yarn.

    python tools/make_toon_textures.py            all patterns in CHARTS -> assets/textures/toon/<name>_col.jpg + _hgt.png

A chart is a list of text rows (top row first), one letter per stitch; COLORS maps letters to yarn colours. Charts tile
sideways and upwards. "rib" = stretchy cuffs: columns of stitches with deep grooves between.
"""
import os

import numpy as np
from PIL import Image, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "textures", "toon")
CW, CH = 30, 24                                   # pixels per stitch


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


def knit(name, chart, colors, rib=0, seed=3):
    rng = np.random.default_rng(seed)
    rows, cols = len(chart), len(chart[0])
    H, W = rows * CH, cols * CW
    hgt = np.zeros((H, W))
    col = np.zeros((H, W, 3)) + hexrgb(colors[chart[0][0]]) * 0.25
    yy, xx = np.mgrid[-CH:2 * CH, 0:CW].astype(float)
    legs = []
    for s in (-1, 1):                             # the two legs of the V: from the bottom middle to the top corner
        ax, ay = CW * (0.5 + s * 0.06), CH * 1.22
        bx, by = CW * (0.5 + s * 0.40), -CH * 0.34
        dx, dy = bx - ax, by - ay
        L = np.hypot(dx, dy)
        t = ((xx - ax) * dx + (yy - ay) * dy) / L
        d = ((xx - ax) * dy - (yy - ay) * dx) / L
        u = np.clip(t / L, 0, 1)
        r = CW * 0.255 * (0.72 + 0.5 * np.sin(np.pi * np.clip(u * 0.92 + 0.06, 0, 1)))
        over = np.maximum(0, np.maximum(-t, t - L))
        q = 1 - (d / r) ** 2 - (over / (CW * 0.2)) ** 2
        h = np.sqrt(np.clip(q, 0, 1))
        ply = 0.5 + 0.5 * np.cos((t * 0.75 + s * d * 1.5) * 2 * np.pi / (CH * 0.42))      # yarn twist
        legs.append((h * (0.80 + 0.20 * ply) + 0.34 * (1 - u) * (h > 0), ply, 1.12 - 0.55 * u ** 1.6))
    for r in range(rows - 1, -1, -1):
        for c in range(cols):
            base = hexrgb(colors[chart[r][c]]) * (1 + rng.normal(0, 0.035))
            groove = 1.0
            if rib:
                groove = 0.45 if (c % rib) == rib - 1 else 1.0
            for h, ply, lit in legs:
                h = h * groove
                ys = (np.arange(-CH, 2 * CH) + r * CH) % H
                xs = np.arange(CW) + c * CW
                sub = hgt[np.ix_(ys, xs)]
                m = h > sub
                hgt[np.ix_(ys, xs)] = np.where(m, h, sub)
                shade = (0.42 + 0.58 * np.clip(h, 0, 1) ** 0.8) * (0.90 + 0.10 * ply) * lit
                cs = col[np.ix_(ys, xs)]
                col[np.ix_(ys, xs)] = np.where(m[..., None], np.clip(base, 0, 1) * shade[..., None], cs)
    fuzz = rng.normal(0, 1, (H, W))
    fuzz = np.asarray(Image.fromarray(((fuzz * 40) + 128).clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8)), float) / 255 - 0.5
    col = np.clip(col * (1 + 0.5 * fuzz[..., None]), 0, 1)
    hgt = np.clip(hgt / hgt.max() + 0.12 * fuzz, 0, 1)
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((col * 255).astype("uint8")).save(os.path.join(OUT, name + "_col.jpg"), quality=93)
    Image.fromarray((hgt * 255).astype("uint8")).save(os.path.join(OUT, name + "_hgt.png"))
    print(name, W, H, "stitches", cols, "x", rows)


def rows(s):
    r = [x.strip() for x in s.strip().splitlines()]
    assert len({len(x) for x in r}) == 1, [len(x) for x in r]
    return r


# Otto's sweater: forest green, a band of little snow trees and stars, cream and orange
FOREST = dict(g="#1f6b4f", c="#f3ead6", o="#ee7f2d", d="#154c39", r="#c93f36")
CHARTS = {
    "otto_body": (rows("""
        gggggggggggggggggggggggg
        gggggggggggggggggggggggg
        gggggggggggggggggggggggg
        gggggggggggggggggggggggg
        gggggggggggggggggggggggg
        gggggggggggggggggggggggg
        gggggggggggggggggggggggg
        gggggggggggggggggggggggg
        gggggggggggggggggggggggg
        oooooooooooooooooooooooo
        gggggggggggggggggggggggg
        cgcgcgcgcgcgcgcgcgcgcgcg
        gggggggggggggggggggggggg
        gggggcggggggggggcggggggg
        ggcggcggcggggggcccgggggg
        gggcgcgcggggggcccccggggg
        ggggcccggggggggcccgggggg
        gcccccccccggggcccccggggg
        ggggcccgggggcccccccccggg
        gggcgcgcggggggcccccggggg
        ggcggcggcggggcccccccgggg
        gggggcgggggcccccccccccgg
        ggggggggggggggggoggggggg
        ggggggggggggggggoggggggg
        gggggggggggggggggggggggg
        cgcgcgcgcgcgcgcgcgcgcgcg
        gggggggggggggggggggggggg
        oooooooooooooooooooooooo
        gggggggggggggggggggggggg
        gggggggggggggggggggggggg
        """), FOREST, 0),
    "otto_plain": (["g" * 12] * 12, FOREST, 0),
    "otto_rib": (["ooo" * 6] * 8, FOREST, 3),
    "scarf_twig": (["m" * 12] * 6 + ["y" * 12] * 6, dict(m="#7c2f4a", y="#e3b04b"), 2),
    "beanie": (["k" * 12] * 10, dict(k="#3c4654"), 3),
    "cream": (["c" * 12] * 10, FOREST, 0),
    "mudge_rib": (["b" * 12] * 10, dict(b="#d98b2b"), 2),
    "otto_sock_a": (["o" * 12] * 5 + ["c" * 12] * 3, FOREST, 0),
    "otto_sock_b": (["b" * 12] * 4 + ["y" * 12] * 4, dict(b="#3b6ea8", y="#f0c44a"), 0),
    "red": (["r" * 12] * 10, FOREST, 0),
}

if __name__ == "__main__":
    import sys
    for n, (ch, co, rib) in CHARTS.items():
        if len(sys.argv) < 2 or n in sys.argv[1:]:
            knit(n, ch, co, rib)
