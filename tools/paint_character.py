"""Make an original character without Roblox: paint your own shirt and pants straight onto the body.

    python tools/paint_character.py characters/max.json [more.json ...]

Each spec (JSON) says how the character looks; the body shape, face and (optionally) a hairstyle are borrowed from
bundled characters, and the clothes are drawn fresh:

{
  "name": "max", "role": "the hero", "height": 1.0,
  "body_from": "ben",                    # body shape + face texture (any bundled character)
  "skin": "#E0AC86",
  "hair_from": "remy", "hair_tint": "#ffd27a",   # hair/hat accessories from this character (tint multiplies), or "bald"
  "shirt": {"color": "#2563eb", "sleeves": "short" | "long" | "none", "cuff": "#1e40af",
            "front": [ elements ], "back": [ elements ]},
  "pants": {"color": "#334155", "shorts": false, "shoes": "#f8fafc", "sole": "#111827", "belt": "#111827"}
}

Elements are drawn on a 512x512 picture of the torso side (0,0 = top left as you look at the person):
  {"band": [y0, y1], "color"}                 horizontal stripe        {"vband": [x0, x1], "color"}  vertical stripe
  {"circle": [cx, cy, r], "color"}            {"star": [cx, cy, r], "color"}
  {"text": "7", "at": [cx, cy], "size": 160, "color", "outline": "#000"}
  {"rect": [x0, y0, x1, y1], "color", "radius": 0}   pockets, panels, badges
  {"vneck": depth, "color"}  {"zip": "#ccc"}  {"buttons": n, "color"}  {"strings": "#fff"} (hoodie strings)
  {"bowtie": [cx, cy], "color"}  {"tie": "#b91c1c"}  {"sparkle": n, "color"} (random glitter dots)

Writes assets/avatars_classic/<name>/ (avatar.json, body.png, face.png, hair textures) and avatars_classic/<name>.json.
Front of the body is -z; textures are not flipped (row = v * height); the person's left arm is at -x.
"""
import json
import math
import os
import random
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AV = os.path.join(ROOT, "assets", "avatars_classic")
FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf")
ATLAS = (2048, 1024)                     # body.png width, height
S = 512                                  # pixels per stud on the side pictures


def rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in rgb(c))


# ------------------------------------------------------------------ side pictures for every part
def blank(w, h, color):
    return Image.new("RGBA", (int(w * S), int(h * S)), rgb(color) + (255,))


def draw_elements(im, elems, seed=1):
    d = ImageDraw.Draw(im)
    W, H = im.size
    sx, sy = W / 512, H / 512
    rnd = random.Random(seed)
    for e in elems or []:
        col = rgb(e.get("color", "#ffffff")) + (255,)
        if "band" in e:
            d.rectangle([0, e["band"][0] * sy, W, e["band"][1] * sy], fill=col)
        elif "vband" in e:
            d.rectangle([e["vband"][0] * sx, 0, e["vband"][1] * sx, H], fill=col)
        elif "rect" in e:
            x0, y0, x1, y1 = e["rect"]
            d.rounded_rectangle([x0 * sx, y0 * sy, x1 * sx, y1 * sy], radius=e.get("radius", 0) * sx, fill=col,
                                outline=rgb(e["outline"]) + (255,) if "outline" in e else None,
                                width=int(e.get("width", 8) * sx))
        elif "circle" in e:
            cx, cy, r = e["circle"]
            d.ellipse([(cx - r) * sx, (cy - r) * sy, (cx + r) * sx, (cy + r) * sy], fill=col)
        elif "star" in e:
            cx, cy, r = e["star"]
            pts = []
            for k in range(10):
                a = -math.pi / 2 + k * math.pi / 5
                rr = r if k % 2 == 0 else r * 0.45
                pts.append(((cx + rr * math.cos(a)) * sx, (cy + rr * math.sin(a)) * sy))
            d.polygon(pts, fill=col)
        elif "text" in e:
            f = ImageFont.truetype(FONT, int(e.get("size", 120) * sy))
            try:
                f.set_variation_by_axes([700])
            except Exception:  # noqa: BLE001
                pass
            cx, cy = e.get("at", [256, 256])
            kw = {}
            if "outline" in e:
                kw = dict(stroke_width=int(e.get("stroke", 10) * sy), stroke_fill=rgb(e["outline"]) + (255,))
            d.text((cx * sx, cy * sy), e["text"], font=f, fill=col, anchor="mm", **kw)
        elif "vneck" in e:
            dep = e["vneck"]
            d.polygon([(170 * sx, 0), (342 * sx, 0), (256 * sx, dep * sy)], fill=col)
        elif "tie" in e:
            c2 = rgb(e["tie"]) + (255,)
            d.polygon([(236 * sx, 30 * sy), (276 * sx, 30 * sy), (266 * sx, 70 * sy), (246 * sx, 70 * sy)], fill=c2)
            d.polygon([(246 * sx, 70 * sy), (266 * sx, 70 * sy), (290 * sx, 400 * sy), (256 * sx, 450 * sy),
                       (222 * sx, 400 * sy)], fill=c2)
        elif "bowtie" in e:
            cx, cy = e["bowtie"]
            d.polygon([(cx - 70, cy - 40), (cx, cy), (cx - 70, cy + 40)], fill=col)
            d.polygon([(cx + 70, cy - 40), (cx, cy), (cx + 70, cy + 40)], fill=col)
            d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=col)
        elif "zip" in e:
            d.rectangle([250 * sx, 0, 262 * sx, H], fill=rgb(e["zip"]) + (255,))
        elif "buttons" in e:
            for k in range(e["buttons"]):
                y = (110 + k * 300 / max(1, e["buttons"] - 1)) * sy if e["buttons"] > 1 else 256 * sy
                d.ellipse([244 * sx, y - 12 * sy, 268 * sx, y + 12 * sy], fill=col)
        elif "strings" in e:
            c2 = rgb(e["strings"]) + (255,)
            for x in (215, 297):
                d.rectangle([(x - 6) * sx, 20 * sy, (x + 6) * sx, 170 * sy], fill=c2)
                d.ellipse([(x - 12) * sx, 160 * sy, (x + 12) * sx, 184 * sy], fill=c2)
        elif "sparkle" in e:
            for _ in range(e["sparkle"]):
                x, y, r = rnd.uniform(0, 512), rnd.uniform(0, 512), rnd.uniform(4, 10)
                d.ellipse([(x - r) * sx, (y - r) * sy, (x + r) * sx, (y + r) * sy], fill=col)
    return im


def soft_edges(im, k=0.86):
    """A gentle darker rim, so flat colours read as soft cloth and not paper."""
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    ex = np.minimum(xx, w - 1 - xx) / (0.08 * w)
    ey = np.minimum(yy, h - 1 - yy) / (0.08 * h)
    f = k + (1 - k) * np.clip(np.minimum(ex, ey), 0, 1)
    a[..., :3] *= f[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def build_sides(spec):
    """-> {part: {side: Image}} ; sides front back left right top bottom (left/right as seen by a viewer looking
    at that side)."""
    skin = spec.get("skin", "#E0AC86")
    sh = spec.get("shirt", {})
    pa = spec.get("pants", {})
    scol, pcol = sh.get("color", "#3b82f6"), pa.get("color", "#334155")
    sides = {}
    # torso: 2 wide x 2 tall front/back, 1 deep
    front = draw_elements(blank(2, 2, scol), sh.get("front"), 1)
    back = draw_elements(blank(2, 2, scol), sh.get("back"), 2)
    if pa.get("belt"):
        for im in (front, back):
            ImageDraw.Draw(im).rectangle([0, im.size[1] * 0.9, im.size[0], im.size[1]], fill=rgb(pa["belt"]) + (255,))
    side = blank(1, 2, scol)
    if pa.get("belt"):
        ImageDraw.Draw(side).rectangle([0, side.size[1] * 0.9, side.size[0], side.size[1]], fill=rgb(pa["belt"]) + (255,))
    sides["Torso"] = dict(front=soft_edges(front, 0.9), back=soft_edges(back, 0.9), left=side, right=side,
                          top=blank(2, 1, scol), bottom=blank(2, 1, pcol))
    # arms: 1 x 2; sleeve from the top down to `sleeve` of the length
    sl = {"long": 0.88, "short": 0.38, "none": 0.0}.get(sh.get("sleeves", "long"), 0.88)
    for arm in ("Left Arm", "Right Arm"):
        d = {}
        for s in ("front", "back", "left", "right"):
            im = blank(1, 2, skin)
            dr = ImageDraw.Draw(im)
            if sl:
                dr.rectangle([0, 0, im.size[0], im.size[1] * sl], fill=rgb(scol) + (255,))
                if sh.get("cuff") and sl:
                    dr.rectangle([0, im.size[1] * (sl - 0.07), im.size[0], im.size[1] * sl], fill=rgb(sh["cuff"]) + (255,))
            for e in sh.get("arm", []):          # arm stripes etc. drawn on a 512x512 frame of the arm side
                draw_elements(im, [e])
            d[s] = soft_edges(im, 0.9)
        d["top"] = blank(1, 1, scol if sl else skin)
        d["bottom"] = blank(1, 1, skin)
        sides[arm] = d
    # legs: pants down to the shoe line; shorts stop at 45 %
    for leg in ("Left Leg", "Right Leg"):
        d = {}
        for s in ("front", "back", "left", "right"):
            im = blank(1, 2, pcol)
            dr = ImageDraw.Draw(im)
            h = im.size[1]
            if pa.get("shorts"):
                dr.rectangle([0, h * 0.45, im.size[0], h], fill=rgb(skin) + (255,))
            for e in pa.get("leg", []):
                draw_elements(im, [e])
            shoe = pa.get("shoes")
            if shoe:
                dr.rectangle([0, h * 0.84, im.size[0], h], fill=rgb(shoe) + (255,))
                dr.rectangle([0, h * 0.955, im.size[0], h], fill=rgb(pa.get("sole", "#1f2937")) + (255,))
                if s == "front" and pa.get("laces"):
                    for k in range(3):
                        y = h * (0.86 + k * 0.03)
                        dr.rectangle([im.size[0] * 0.3, y, im.size[0] * 0.7, y + h * 0.008], fill=rgb(pa["laces"]) + (255,))
            d[s] = soft_edges(im, 0.9)
        d["top"] = blank(1, 1, pcol)
        d["bottom"] = blank(1, 1, pa.get("sole", "#1f2937") if pa.get("shoes") else pcol)
        sides[leg] = d
    return sides


# ------------------------------------------------------------------ project the side pictures into the atlas
def side_of(n):
    ax = int(np.argmax(np.abs(n)))
    if ax == 2:
        return "front" if n[2] < 0 else "back"
    if ax == 0:
        return "right" if n[0] > 0 else "left"      # x+ side is the person's right
    return "top" if n[1] > 0 else "bottom"


def st_of(side, P, lo, hi):
    """3D points P (N,3) on a part with bounds lo/hi -> picture coords s (left->right as seen), t (top->bottom)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    w = hi - lo
    ty = (hi[1] - y) / w[1]
    if side == "front":     # viewer at -z: screen right = -x
        return (hi[0] - x) / w[0], ty
    if side == "back":
        return (x - lo[0]) / w[0], ty
    if side == "right":     # viewer at +x: screen right = -z
        return (hi[2] - z) / w[2], ty
    if side == "left":
        return (z - lo[2]) / w[2], ty
    if side == "top":
        return (hi[0] - x) / w[0], (z - lo[2]) / w[2]
    return (hi[0] - x) / w[0], (hi[2] - z) / w[2]


def paint_part(atlas, part, pics):
    V = np.array(part["verts"], float)
    U = np.array(part["uvs"], float)
    lo, hi = V.min(0), V.max(0)
    H, W = atlas.shape[:2]
    arr = {k: np.asarray(v.convert("RGBA")).astype(np.float32) for k, v in pics.items()}
    for f in part["faces"]:
        f = [x if isinstance(x, int) else x[0] for x in f]
        A, B, C = V[f]
        n = np.cross(B - A, C - A)
        cen = (A + B + C) / 3
        if np.dot(n, cen - (lo + hi) / 2) < 0:
            n = -n
        side = side_of(n)
        uv = U[f] * [W, H]                              # atlas pixels (x = u*W, y = v*H)
        x0, x1 = int(max(0, np.floor(uv[:, 0].min()) - 1)), int(min(W, np.ceil(uv[:, 0].max()) + 1))
        y0, y1 = int(max(0, np.floor(uv[:, 1].min()) - 1)), int(min(H, np.ceil(uv[:, 1].max()) + 1))
        if x1 <= x0 or y1 <= y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = uv
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        l3 = 1 - l1 - l2
        m = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)      # slight overdraw closes seams
        if not m.any():
            continue
        P = l1[m][:, None] * A + l2[m][:, None] * B + l3[m][:, None] * C
        s, t = st_of(side, P, lo, hi)
        pic = arr[side]
        ph, pw = pic.shape[:2]
        px = np.clip((s * pw).astype(int), 0, pw - 1)
        py = np.clip((t * ph).astype(int), 0, ph - 1)
        atlas[y0:y1, x0:x1][m] = pic[py, px]


def mask_accessory(out, m):
    """A bone mask over the face (an accessory on the Head): a curved white plate with eye holes, painted
    stripes and a row of teeth. m = {"color": "#f5f5f0", "stripe": "#dc2626", "teeth": "#1f2937"}."""
    W, H = 512, 512
    x0, x1, y0, y1 = -0.58, 0.58, -0.6, 0.44            # head-local studs, front of the head is -z
    eyes = [(-0.19, 0.04), (0.19, 0.04)]
    ex, ey = 0.19, 0.165                                  # eye hole radii

    def hole(x, y):
        return any(((x - cx) / ex) ** 2 + ((y - cy) / ey) ** 2 < 1.0 for cx, cy in eyes)

    def uv(x, y):
        return [(x - x0) / (x1 - x0), (y - y0) / (y1 - y0)]

    def z_of(x, y):
        return -0.632 - 0.07 * (1 - (x / x1) ** 2) - 0.03 * (1 - ((y - 0.0) / 0.6) ** 2)

    nx, ny = 58, 52
    verts, uvs, normals, faces = [], [], [], []
    for j in range(ny):
        for i in range(nx):
            xa, xb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            ya, yb = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            if hole((xa + xb) / 2, (ya + yb) / 2):
                continue
            k = len(verts)
            for (x, y) in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)):
                verts.append([x, y, z_of(x, y)])
                uvs.append(uv(x, y))
                normals.append([0.0, 0.0, -1.0])
            faces += [[k, k + 2, k + 1], [k, k + 3, k + 2]]
    im = Image.new("RGBA", (W, H), rgb(m.get("color", "#f5f5f0")) + (255,))
    d = ImageDraw.Draw(im)

    def px(x, y):                                        # texture row = v * H (not flipped)
        u, v = uv(x, y)
        return u * W, v * H
    sc = m.get("stripe", "#dc2626")
    for cx, cy in eyes:                                  # stripes up over the brow and down the cheek
        for dy, dx in ((1, 0), (-1, 0)):
            ax, ay = px(cx - 0.03, cy + dy * 0.12)
            bx, by = px(cx + 0.03, cy + dy * 0.5)
            d.rectangle([min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)], fill=rgb(sc))
    tc = m.get("teeth", "#1f2937")                       # the teeth: a dark line with short gaps across the mouth
    ty = -0.33
    ax, ay = px(-0.34, ty - 0.012)
    bx, by = px(0.34, ty + 0.012)
    d.rectangle([ax, min(ay, by), bx, max(ay, by)], fill=rgb(tc))
    for t in range(9):
        x = -0.32 + t * 0.08
        ax, ay = px(x - 0.008, ty - 0.11)
        bx, by = px(x + 0.008, ty + 0.11)
        d.rectangle([ax, min(ay, by), bx, max(ay, by)], fill=rgb(tc))
    im.save(os.path.join(out, "acc_mask.png"))
    return dict(id=1, name="Accessory (BoneMask)", part="Head", texture="acc_mask.png", tint=[1.0, 1.0, 1.0],
                verts=verts, normals=normals, uvs=uvs, faces=faces)

GEAR = {   # head-local boxes (center, size, color key); the head spans about -0.6..0.6, its front is -z, up is +y
    "tricorn": [((0, 0.4, 0), (2.05, 0.09, 2.05), "hat"), ((0, 0.74, 0.05), (1.46, 0.7, 1.46), "hat"),
                ((0, 0.6, -1.02), (2.05, 0.42, 0.09), "hat"), ((-1.02, 0.6, 0), (0.09, 0.42, 2.05), "hat"),
                ((1.02, 0.6, 0), (0.09, 0.42, 2.05), "hat"), ((0, 0.82, -1.07), (2.07, 0.07, 0.04), "trim"),
                ((-1.07, 0.82, 0), (0.04, 0.07, 2.07), "trim"), ((1.07, 0.82, 0), (0.04, 0.07, 2.07), "trim"),
                ((0, 0.6, -1.08), (0.34, 0.3, 0.03), "badge")],
    "bandana": [((0, 0.38, 0), (1.28, 0.34, 1.28), "hat"), ((0, 0.5, 0), (1.22, 0.24, 1.22), "hat"),
                ((0, 0.3, 0.72), (0.3, 0.3, 0.2), "hat"), ((0.1, 0.05, 0.78), (0.22, 0.42, 0.08), "hat")],
    "patch": [((0.19, 0.05, -0.645), (0.33, 0.3, 0.05), "patch"), ((0, 0.3, -0.625), (1.24, 0.05, 0.03), "patch"),
              ((-0.625, 0.3, 0), (0.03, 0.05, 1.24), "patch"), ((0.625, 0.3, 0), (0.03, 0.05, 1.24), "patch")],
    "ironjaw": [((0, -0.4, -0.66), (1.0, 0.34, 0.1), "metal"), ((-0.55, -0.32, -0.3), (0.1, 0.3, 0.7), "metal"),
                ((0.55, -0.32, -0.3), (0.1, 0.3, 0.7), "metal"), ((0, -0.4, -0.72), (0.9, 0.05, 0.02), "trim")]
    + [((-0.36 + 0.12 * k, -0.4, -0.72), (0.05, 0.22, 0.02), "trim") for k in range(7)],
}


def gear_accessory(out, kind, colors, aid):
    """A head accessory from GEAR[kind] boxes, painted with colors {key: "#hex"} (a palette texture)."""
    boxes = GEAR[kind]
    keys = sorted({b[2] for b in boxes})
    im = Image.new("RGBA", (16 * len(keys), 16), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    for i, k in enumerate(keys):
        d.rectangle([16 * i, 0, 16 * i + 15, 15], fill=rgb(colors.get(k, "#222222")))
    verts, normals, uvs, faces = [], [], [], []
    for (c, sz, key) in boxes:
        u = (keys.index(key) + 0.5) / len(keys)
        hx, hy, hz = sz[0] / 2, sz[1] / 2, sz[2] / 2
        for ax in range(3):
            for sgn in (-1, 1):
                n = [0.0, 0.0, 0.0]
                n[ax] = float(sgn)
                a1, a2 = [i for i in range(3) if i != ax]
                k0 = len(verts)
                quad = ((-1, -1), (1, -1), (1, 1), (-1, 1))
                for (p, q) in quad:
                    v = [0.0, 0.0, 0.0]
                    v[ax] = sgn
                    v[a1], v[a2] = p, q
                    verts.append([c[0] + v[0] * hx, c[1] + v[1] * hy, c[2] + v[2] * hz])
                    normals.append(n)
                    uvs.append([u, 0.5])
                if sgn > 0:
                    faces += [[k0, k0 + 1, k0 + 2], [k0, k0 + 2, k0 + 3]]
                else:
                    faces += [[k0, k0 + 2, k0 + 1], [k0, k0 + 3, k0 + 2]]
    fn = "acc_%s.png" % kind
    im.save(os.path.join(out, fn))
    return dict(id=aid, name="Accessory (%s)" % kind, part="Head", texture=fn, tint=[1.0, 1.0, 1.0],
                verts=verts, normals=normals, uvs=uvs, faces=faces)


def make(spec_path):
    spec = json.load(open(spec_path, encoding="utf8"))
    name = spec["name"]
    src = os.path.join(AV, spec.get("body_from", "ben"))
    out = os.path.join(AV, name)
    os.makedirs(out, exist_ok=True)
    av = json.load(open(os.path.join(src, "avatar.json")))
    av["name"] = name
    av["height"] = spec.get("height", 1.0)
    skin = np.array(rgb(spec.get("skin", "#E0AC86"))) / 255.0
    av["parts"]["Head"]["color"] = [float(v) for v in skin]
    shutil.copyfile(os.path.join(src, "face.png"), os.path.join(out, "face.png"))
    # hair: accessories from another character (or none)
    hf = spec.get("hair_from")
    if hf == "bald":
        av["accessories"] = []
    elif hf:
        hav = json.load(open(os.path.join(AV, hf, "avatar.json")))
        av["accessories"] = hav["accessories"]
        for acc in av["accessories"]:
            if acc.get("texture"):
                shutil.copyfile(os.path.join(AV, hf, acc["texture"]), os.path.join(out, acc["texture"]))
    else:
        for acc in av["accessories"]:
            if acc.get("texture"):
                shutil.copyfile(os.path.join(src, acc["texture"]), os.path.join(out, acc["texture"]))
    if spec.get("hair_drop"):                            # ["gv"]: drop accessories whose name contains these
        av["accessories"] = [a for a in av["accessories"]
                             if not any(k in a.get("name", "") for k in spec["hair_drop"])]
    if spec.get("hair_grey"):                            # "#d4d4d4": repaint the hair textures grey/white
        from PIL import Image as PImg
        g = np.array(rgb(spec["hair_grey"]), float) / 255.0
        for acc in av["accessories"]:
            if acc.get("texture"):
                fp = os.path.join(out, acc["texture"])
                im = np.asarray(PImg.open(fp).convert("RGBA")).astype(float) / 255.0
                lum = im[..., :3] @ np.array([0.3, 0.59, 0.11])
                lo, hi = np.percentile(lum, 2), max(np.percentile(lum, 98), 1e-3)
                k = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1) * 0.45 + 0.55
                im[..., :3] = np.clip(k[..., None] * g, 0, 1)
                PImg.fromarray((im * 255).astype(np.uint8)).save(fp)
                acc["tint"] = [1.0, 1.0, 1.0]
    if spec.get("hair_tint"):
        t = [float(v) / 255 for v in rgb(spec["hair_tint"])]
        for acc in av["accessories"]:
            acc["tint"] = t
    if spec.get("mask"):
        av["accessories"] = list(av["accessories"]) + [mask_accessory(out, spec["mask"])]
    for g in spec.get("gear", []):                       # [{"kind": "tricorn", "hat": "#111", "trim": "#e0b43a"}]
        av["accessories"] = list(av["accessories"]) + [gear_accessory(out, g["kind"], g, 20 + len(av["accessories"]))]
    atlas = np.zeros((ATLAS[1], ATLAS[0], 4), np.float32)
    atlas[..., :3] = skin * 255
    atlas[..., 3] = 255
    sides = build_sides(spec)
    for pn, pics in sides.items():
        paint_part(atlas, av["parts"][pn], pics)
    Image.fromarray(atlas.clip(0, 255).astype(np.uint8)).save(os.path.join(out, "body.png"))
    for pn in ("Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg"):
        av["parts"][pn]["texture"] = "body.png"
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    rec = dict(name=name, role=spec.get("role", "original character"), height=spec.get("height", 1.0),
               painted=os.path.relpath(spec_path, ROOT))
    json.dump(rec, open(os.path.join(ROOT, "avatars_classic", name + ".json"), "w"), indent=2)
    print("made", name, "->", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        make(p)
