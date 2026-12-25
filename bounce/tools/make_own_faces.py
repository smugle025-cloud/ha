"""Own face sets for the block characters: the engine's drawn faces plus freckles / rosy cheeks / stubble.
Writes assets/avatars_classic/<name>/faces/<face>.png.   python tools/make_own_faces.py"""
import glob
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

A = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets")
N = 768


def under(kind):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    r = random.Random(4)
    if kind == "mudge":                                      # five o'clock shadow
        sh = Image.new("L", (N, N), 0)
        ImageDraw.Draw(sh).polygon([(.10 * N, .60 * N), (.26 * N, .68 * N), (.50 * N, .64 * N), (.74 * N, .68 * N), (.90 * N, .60 * N), (.88 * N, .93 * N), (.12 * N, .93 * N)], fill=92)
        im = Image.composite(Image.new("RGBA", (N, N), (70, 62, 66, 255)), im, sh.filter(ImageFilter.GaussianBlur(N * .022)))
        d = ImageDraw.Draw(im)
        for _ in range(420):
            x, y = r.uniform(.14, .86), r.uniform(.70, .90)
            d.line([(x * N, y * N), ((x + r.uniform(-.004, .004)) * N, (y + .012) * N)], fill=(58, 48, 50, 210), width=3)
    ch = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(ch)
    for x in (.23, .77):
        d.ellipse([(x - .075) * N, .625 * N, (x + .075) * N, .725 * N], fill=dict(otto=125, twig=80, mudge=125, bogg=110)[kind])
    red = Image.new("RGBA", (N, N), (222, 92, 74, 255))
    red.putalpha(ch.filter(ImageFilter.GaussianBlur(N * .018)))
    im = Image.alpha_composite(im, red)
    if kind == "otto":                                       # freckles
        d = ImageDraw.Draw(im)
        for s in (-1, 1):
            for dx, dy in ((-.045, -.012), (-.012, .014), (.022, -.016), (.046, .012), (.004, -.038)):
                x, y, q = .5 + s * (.27 + dx), .665 + dy, .0085
                d.ellipse([(x - q) * N, (y - q) * N, (x + q) * N, (y + q) * N], fill=(112, 58, 30, 255))
    return im


for who in sys.argv[1:] or ("otto", "twig", "mudge", "bogg"):
    out = os.path.join(A, "avatars_classic", who, "faces")
    os.makedirs(out, exist_ok=True)
    u = under(who)
    for f in glob.glob(os.path.join(A, "generated", "faces", "*.png")):
        b = os.path.basename(f)
        g = os.path.join(A, "generated", "faces_film", b)
        im = Image.open(g if os.path.exists(g) else f).convert("RGBA").resize((N, N), Image.LANCZOS)
        if who == "bogg" and b[:-4] in ("angry", "furious", "evil"):     # a proper frown: turn the eyebrows over
            box = (int(.12 * N), int(.215 * N), int(.772 * N), int(.325 * N)) if b[:-4] == "furious" else (int(.12 * N), int(.185 * N), int(.80 * N), int(.325 * N))
            im.paste(im.crop(box).transpose(Image.FLIP_TOP_BOTTOM), box[:2])
        Image.alpha_composite(u, im).quantize(200, method=Image.Quantize.FASTOCTREE).save(os.path.join(out, b), optimize=True)
    print(who, len(os.listdir(out)), "faces")
