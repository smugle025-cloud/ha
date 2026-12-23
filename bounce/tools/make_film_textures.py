"""Makes the "film" textures (tileable colour + height maps) with plain maths: no downloads, no licence worries.

    python bounce/tools/make_film_textures.py [size]      -> assets/textures/film/<name>_col.jpg, <name>_hgt.png

bark, planks, stonewall, cobble, shingles, plaster, rock, ground, cloth, quilt. Grain / boards run along the image's
vertical axis. Used by render/filmkit.py film_mat().
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "textures", "film")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1024
Y, X = np.mgrid[0:N, 0:N] / N


def norm(a):
    lo, hi = np.percentile(a, 0.5), np.percentile(a, 99.5)
    return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)


def fbm(seed, beta=1.8, sx=1.0, sy=1.0, lo=1.0, hi=1e9):
    """Periodic power-law noise 0..1. sy < 1 stretches the pattern along y (vertical streaks), sx < 1 along x. lo/hi: band limits (cycles/tile)."""
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((N, N)))
    fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing="ij")
    r = np.hypot(fx * sy, fy * sx)
    amp = np.where((r >= lo) & (r <= hi), np.maximum(r, 1e-6) ** (-beta), 0)
    amp[0, 0] = 0
    return norm(np.real(np.fft.ifft2(f * amp)))


def warp(a, dx, dy):
    """Sample periodic image a at (x + dx, y + dy), offsets as fractions of the tile."""
    xi, yi = ((X + dx) % 1) * N, ((Y + dy) % 1) * N
    x0, y0 = np.floor(xi).astype(int), np.floor(yi).astype(int)
    fx, fy = xi - x0, yi - y0
    g = lambda yy, xx: a[yy % N, xx % N]
    return ((g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy)
            + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy)


def cells(pts, ax=1.0, ay=1.0, jitter=None):
    """Tileable voronoi of pts (0..1): -> id, d1, d2 (metric scaled by ax, ay)."""
    P = np.concatenate([pts + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    ids = np.tile(np.arange(len(pts)), 9)
    qx, qy = X.copy(), Y.copy()
    if jitter is not None:
        qx, qy = qx + jitter[0], qy + jitter[1]
    d, k = cKDTree(P * (ax, ay)).query(np.stack([qx * ax, qy * ay], -1).reshape(-1, 2), k=2, workers=-1)
    return ids[k[:, 0]].reshape(N, N), d[:, 0].reshape(N, N), d[:, 1].reshape(N, N)


def ramp(t, stops):
    t = np.clip(t, 0, 1)
    ps = [s[0] for s in stops]
    cs = np.array([[int(s[1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for s in stops])
    return np.stack([np.interp(t, ps, cs[:, c]) for c in range(3)], -1)


def mix(a, b, m):
    return a * (1 - m[..., None]) + b * m[..., None]


def save(name, col, hgt):
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + "_col.jpg"), quality=93)
    Image.fromarray((norm(hgt) * 65535).astype(np.uint16)).save(os.path.join(OUT, name + "_hgt.png"))
    print(name)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def bark():
    big = fbm(1, 2.0, sy=0.28, lo=1)
    w1, w2 = fbm(2, 2.2, sy=0.45, lo=2) - 0.5, fbm(3, 1.6, sy=0.5, lo=6) - 0.5
    u = X * 10 + w1 * 1.5 + w2 * 0.55                                  # vertical plates between deep fissures
    ridge = 1 - np.abs(np.sin(np.pi * u))
    ridge = 1 - ridge ** 1.4
    cross = np.abs(np.sin(np.pi * (Y * 9 + (fbm(4, 2.0, lo=2) - 0.5) * 6 + np.floor(u) * 0.37)))
    cross = smooth(0.0, 0.35, cross)
    fine = fbm(5, 1.1, sy=0.18, lo=8)
    h = ridge * (0.62 + 0.38 * cross) + 0.22 * fine + 0.15 * big
    h = norm(h)
    c = ramp(h, [(0, "#0d0a09"), (0.35, "#2b221d"), (0.65, "#544740"), (1, "#8a7c70")])
    c *= (0.75 + 0.5 * fbm(6, 1.8))[..., None]
    moss = smooth(0.62, 0.8, fbm(7, 1.9)) * smooth(0.3, 0.7, h) * 0.6
    save("bark", mix(c, ramp(fine, [(0, "#26301a"), (1, "#5d6a34")]), moss), h)


def planks():
    n = 6
    k = np.floor(X * n).astype(int) % n
    rng = np.random.default_rng(3)
    off, tone = rng.random(n), rng.random(n)
    u = (X * n) % 1
    grain, h = np.zeros((N, N)), np.zeros((N, N))
    base = fbm(11, 1.5, sx=1.0, sy=0.05, lo=6)
    rings = fbm(12, 2.4, sx=1.0, sy=0.16, lo=2)
    for i in range(n):
        m = k == i
        g = np.roll(base, int(off[i] * N), 0)
        r = np.roll(rings, int(off[i] * N * 0.7), 0)
        band = 0.5 + 0.5 * np.sin(r * 46 + u * 3)
        grain[m] = (0.55 * g + 0.45 * band)[m]
    gap = smooth(0.0, 0.035, np.minimum(u, 1 - u))
    joint = np.zeros((N, N))
    for i in range(n):                                               # one butt joint per board
        d = np.abs(((Y - off[(i + 2) % n] + 0.5) % 1) - 0.5)
        joint = np.where(k == i, smooth(0.0, 0.004, d), joint)
    crack = smooth(0.86, 0.96, fbm(13, 1.4, sx=1.0, sy=0.04, lo=10))
    h = gap * joint * (0.75 + 0.18 * grain + 0.12 * tone[k]) - 0.25 * crack
    c = ramp(grain, [(0, "#3a281c"), (0.5, "#6a4c35"), (1, "#94714f")])
    c *= (0.68 + 0.5 * tone[k])[..., None] * (0.8 + 0.4 * fbm(14, 2.0))[..., None]
    c *= (0.15 + 0.85 * gap * joint)[..., None] * (1 - 0.55 * crack)[..., None]
    save("planks", c, h)


def _stones(seed, rows, cols, jx, jy, ax, ay, dome, mortar, stops, moss, name):
    rng = np.random.default_rng(seed)
    pts = []
    for r in range(rows):
        for q in range(cols):
            pts.append((((q + 0.5 * (r % 2) + rng.uniform(-jx, jx)) / cols) % 1, ((r + 0.5 + rng.uniform(-jy, jy)) / rows) % 1))
    pts = np.array(pts)
    w = (0.012 * (fbm(seed + 1, 1.8, lo=4) - 0.5) * 2, 0.012 * (fbm(seed + 2, 1.8, lo=4) - 0.5) * 2)
    i, d1, d2 = cells(pts, ax, ay, w)
    e = d2 - d1
    s = smooth(0.0, mortar, e)
    tone = rng.random(len(pts))[i]
    tilt = (rng.random(len(pts))[i] - 0.5) * (X * cols % 1 - 0.5) * 0.3
    rough = fbm(seed + 3, 1.4, lo=3)
    pits = fbm(seed + 4, 0.8, lo=20)
    h = s * (0.55 + dome * np.sqrt(np.clip(e / e.max(), 0, 1)) + 0.25 * tone + tilt) + 0.22 * rough * s + 0.08 * pits
    c = ramp(0.5 * tone + 0.35 * rough + 0.15 * pits, stops)
    c = mix(ramp(pits, [(0, "#17140f"), (1, "#3a342c")]), c, smooth(0.1, 1.0, s))
    m = smooth(0.55, 0.8, fbm(seed + 5, 1.9)) * moss * (1 - 0.6 * smooth(0.2, 1.0, s) * smooth(0.4, 0.9, tone))
    save(name, mix(c, ramp(pits, [(0, "#1f2a14"), (1, "#53622c")]), m), h)


def stonewall():
    _stones(21, 9, 5, 0.22, 0.14, 1.0, 1.75, 0.5, 0.045,
            [(0, "#4a4641"), (0.4, "#6e6860"), (0.7, "#8d867b"), (1, "#aba394")], 0.35, "stonewall")


def cobble():
    _stones(31, 9, 9, 0.28, 0.28, 1.0, 1.0, 0.9, 0.03,
            [(0, "#3d3b3a"), (0.45, "#5d5a57"), (0.75, "#77726c"), (1, "#918b82")], 0.55, "cobble")


def shingles():
    rows, cols = 10, 9
    rng = np.random.default_rng(41)
    r = np.floor(Y * rows).astype(int) % rows
    v = (Y * rows) % 1                                                # 0 top of the course .. 1 lower lip
    wob = 0.10 * (fbm(42, 1.8, lo=5) - 0.5)
    q = X * cols + 0.5 * (r % 2) + rng.uniform(-0.2, 0.2, rows)[r] + wob
    k = np.floor(q).astype(int) % cols
    u = q % 1
    tone = rng.random((rows, cols))[r, k]
    lip = rng.uniform(0.86, 1.0, (rows, cols))[r, k]
    side = smooth(0.0, 0.05, np.minimum(u, 1 - u))
    under = v > lip
    grain = fbm(43, 1.2, sy=0.12, lo=8)
    h = np.where(under, 0.12, 0.3 + 0.6 * v) * (0.35 + 0.65 * side) + 0.12 * grain + 0.12 * tone
    c = ramp(0.55 * tone + 0.45 * grain, [(0, "#2a2b31"), (0.4, "#43454d"), (0.75, "#5e5d61"), (1, "#7b746c")])
    c *= np.where(under, 0.25, 1.0)[..., None] * (0.3 + 0.7 * side)[..., None]
    m = smooth(0.58, 0.8, fbm(44, 1.9)) * 0.6
    save("shingles", mix(c, ramp(grain, [(0, "#1f2a18"), (1, "#4e5c30")]), m), h)


def plaster():
    a, b = fbm(51, 1.9), fbm(52, 1.0, lo=12)
    ridg = 1 - np.abs(fbm(53, 1.7, lo=2) - 0.5) * 2
    crack = smooth(0.985, 0.998, ridg)
    trowel = fbm(54, 1.6, sx=0.5, sy=1.4, lo=3)
    h = 0.5 * a + 0.12 * b + 0.45 * trowel - 0.5 * crack
    c = ramp(0.6 * a + 0.25 * trowel + 0.15 * b, [(0, "#8f7d64"), (0.4, "#b5a386"), (0.7, "#cbbb9d"), (1, "#ddd0b5")])
    stain = smooth(0.62, 0.9, fbm(55, 2.1, sy=0.4)) * 0.4
    c = mix(c, np.broadcast_to(np.array([0.33, 0.26, 0.18]), c.shape), stain)
    save("plaster", c * (1 - 0.5 * crack)[..., None], h)


def rock():
    r1 = 1 - np.abs(fbm(61, 1.9, lo=2) - 0.5) * 2
    r2 = 1 - np.abs(fbm(62, 1.5, lo=6) - 0.5) * 2
    f = fbm(63, 0.9, lo=16)
    h = norm(0.6 * fbm(64, 2.1) - 0.35 * smooth(0.8, 1, r1) - 0.2 * smooth(0.85, 1, r2) + 0.12 * f)
    c = ramp(h, [(0, "#1d1d20"), (0.4, "#46464a"), (0.75, "#6d6b6b"), (1, "#918c86")])
    m = smooth(0.6, 0.8, fbm(65, 1.9)) * 0.5
    save("rock", mix(c, ramp(f, [(0, "#27331c"), (1, "#5a6938")]), m), h)


def ground():
    a, f = fbm(71, 1.7), fbm(72, 0.9, lo=20)
    rng = np.random.default_rng(73)
    i, d1, d2 = cells(rng.random((900, 2)))
    big = rng.random(900)[i]
    peb = np.where(big > 0.72, smooth(0.0, 0.012, d2 - d1), 0) * (big - 0.5)
    grass = fbm(74, 1.0, sx=1.0, sy=0.2, lo=20)
    h = 0.5 * a + 0.25 * f + 0.6 * peb + 0.3 * grass
    c = ramp(0.6 * a + 0.4 * f, [(0, "#1c1711"), (0.4, "#3a3022"), (0.75, "#57492f"), (1, "#6f6042")])
    c = mix(c, ramp(f, [(0, "#4a4845"), (1, "#85807a")]), np.clip(peb * 3, 0, 1))
    m = smooth(0.4, 0.62, fbm(75, 1.9)) * 0.85
    save("ground", mix(c, ramp(0.5 * grass + 0.5 * f, [(0, "#17200f"), (0.5, "#33421c"), (1, "#596a30")]), m), h)


def cloth():
    n = 128
    wx, wy = np.abs(np.sin(np.pi * X * n)), np.abs(np.sin(np.pi * Y * n))
    over = ((np.floor(X * n) + np.floor(Y * n)) % 2) == 0
    h = np.where(over, wx, wy) + 0.5 * fbm(81, 1.3, lo=4)
    c = ramp(0.35 + 0.35 * np.where(over, wx, wy) + 0.3 * fbm(82, 1.6), [(0, "#7c7c7c"), (1, "#f4f4f4")])
    save("cloth", c, h)


def quilt():
    n = 6
    rng = np.random.default_rng(91)
    pal = ["#7a2f2b", "#2f4a5c", "#c49a4a", "#ded0b0", "#46583a", "#8a5a3a", "#5a3a55", "#b8683c"]
    i, j = np.floor(X * n).astype(int) % n, np.floor(Y * n).astype(int) % n
    pick = np.zeros((n, n), int)
    for a in range(n):
        for b in range(n):
            pick[a, b] = rng.choice([p for p in range(len(pal)) if p != pick[a - 1, b] and p != pick[a, b - 1]])
    cols = np.array([[int(p[q:q + 2], 16) / 255 for q in (1, 3, 5)] for p in pal])
    c = cols[pick[j, i]].copy()
    u, v = (X * n) % 1, (Y * n) % 1
    pat = rng.integers(0, 4, (n, n))[j, i]
    dots = (np.hypot((u * 5) % 1 - 0.5, (v * 5) % 1 - 0.5) < 0.2) & (pat == 1)
    chk = (((np.floor(u * 8) + np.floor(v * 8)) % 2) == 0) & (pat == 2)
    strp = ((np.floor(u * 9) % 2) == 0) & (pat == 3)
    c[dots] = c[dots] * 0.35 + 0.6
    c[chk] *= 0.66
    c[strp] = c[strp] * 0.75 + 0.18
    e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    puff = np.sqrt(smooth(0.0, 0.5, e))
    st = (np.abs(e - 0.055) < 0.008) & (((X + Y) * n * 14) % 1 < 0.6)
    c *= (0.55 + 0.45 * smooth(0.0, 0.06, e))[..., None] * (0.82 + 0.3 * fbm(92, 1.2, lo=6))[..., None]
    c[st] = (0.9, 0.86, 0.76)
    save("quilt", c, puff + 0.25 * fbm(93, 1.8, lo=3) + 0.05 * fbm(94, 0.6, lo=60))


def brick():
    """Old red bricks, running bond: 20 rows and 7 bricks per picture."""
    r = np.random.default_rng(5)
    rows, cols = 20, 7
    n = X.shape[0]
    H, W = n / rows, n / cols
    a, b, g = fbm(101, 1.8, lo=2), fbm(102, 1.2, lo=12), fbm(103, 0.6, lo=60)
    yy, xx = Y * n + (b - 0.5) * 5 * n / 1024, X * n + (b - 0.5) * 5 * n / 1024
    row = np.floor(yy / H).astype(int) % rows
    xs = xx + (row % 2) * W / 2
    col = np.floor((xs % n) / W).astype(int) % cols
    fx, fy = xs % W, yy % H
    k = smooth(2.6 * n / 1024, 6.1 * n / 1024, np.minimum(np.minimum(fx, W - fx), np.minimum(fy, H - fy)))
    pal = np.array([[128, 52, 40], [142, 62, 46], [112, 44, 36], [150, 74, 54], [98, 40, 36], [134, 58, 42]]) / 255
    c = pal[r.integers(0, 6, (rows, cols))[row, col]] * r.uniform(0.82, 1.14, (rows, cols))[row, col][..., None]
    c = c * (0.72 + 0.28 * a + 0.28 * b)[..., None] * (0.88 + 0.24 * g)[..., None]
    mortar = np.array([150, 138, 124]) / 255 * (0.7 + 0.4 * b)[..., None]
    save("brick", mix(mortar, c, k), 0.25 * (1 - k) + k * (0.72 + 0.16 * (b - 0.5) + 0.14 * (g - 0.5) + 0.1 * r.uniform(-0.5, 0.5, (rows, cols))[row, col]))


def wallpaper():
    """Old damask wallpaper: pale ornaments on a coloured ground (tinted by the material), slightly faded."""
    n = X.shape[0]
    a, b = fbm(111, 1.8, lo=2), fbm(112, 0.7, lo=50)
    k = np.zeros((n, n))
    for ph in (0.0, 0.5):                                       # ogee lattice: pairs of waves, 2 columns per picture
        for q in (-1, 1):
            w = 0.25 + ph + q * (0.125 + 0.115 * np.cos(2 * np.pi * Y))
            e = np.abs((X - w + 0.5) % 1.0 - 0.5) * np.cos(np.arctan(2 * np.pi * 0.115 * np.abs(np.sin(2 * np.pi * Y))))
            k = np.maximum(k, np.maximum(smooth(0.012, 0.007, e), 0.7 * smooth(0.0045, 0.002, np.abs(e - 0.021))))
    for cx, cy in ((0.25, 0.0), (0.75, 0.0), (0.25, 1.0), (0.75, 1.0), (0.0, 0.5), (0.5, 0.5), (1.0, 0.5)):   # a flower in every cell
        x, y = np.abs(X - cx) * 9, (Y - cy) * 9
        q, t = np.hypot(x, y), np.arctan2(y, x)
        fl = smooth(0.05, -0.05, q - 0.62 * (0.60 + 0.40 * np.cos(8 * t))) * smooth(0.10, 0.16, q)
        lf = np.maximum.reduce([smooth(0.08, -0.05, np.hypot((x - a_) / b_, (y - c_ - 0.8 * (x - a_)) / d_) - 1) for a_, b_, c_, d_ in ((0.30, 0.16, 1.05, 0.42), (0.55, 0.15, 0.62, 0.28), (0.26, 0.14, -1.30, 0.36))])
        st = smooth(0.05, 0.02, x) * (np.abs(y) < 1.75) * (q > 0.6) + smooth(0.10, 0.02, np.abs(np.hypot(x, np.abs(y) - 1.85)) - 0.08)
        k = np.maximum(k, np.maximum.reduce([fl, lf, np.clip(st, 0, 1)]))
    base = np.array([112, 112, 112]) / 255
    lite = np.array([205, 190, 150]) / 255
    c = mix(base, lite, k * 0.72) * (0.84 + 0.24 * a)[..., None] * (0.93 + 0.12 * b)[..., None]
    save("wallpaper", c, 0.45 + 0.25 * k + 0.12 * (b - 0.5))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn in (bark, planks, stonewall, cobble, shingles, plaster, rock, ground, cloth, quilt, brick, wallpaper):
        fn()
