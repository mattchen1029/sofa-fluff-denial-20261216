"""Draw a golden retriever denying all knowledge of an exploded sofa.

Editorial-cartoon scene rendered programmatically with PIL at 2x and
downscaled to a crisp 1024x1024 PNG: proud upright pose, eyes averted
from the torn cushion, stuffing everywhere -- including on the dog.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = H = 1024
INK = (74, 44, 28)
GOLD = (232, 164, 76)
GOLD_DARK = (196, 122, 48)
CREAM = (252, 238, 205)
FLUFF = (255, 252, 244)
FLUFF_SHADE = (226, 216, 198)
TEAL = (43, 122, 128)
TEAL_DARK = (30, 92, 100)
TEAL_LIGHT = (76, 156, 160)


def sc(box):
    return [v * S for v in box]


def ellipse(d, box, **kw):
    if "width" in kw:
        kw["width"] *= S
    d.ellipse(sc(box), **kw)


def rrect(d, box, radius, **kw):
    if "width" in kw:
        kw["width"] *= S
    d.rounded_rectangle(sc(box), radius=radius * S, **kw)


def line(d, pts, **kw):
    if "width" in kw:
        kw["width"] *= S
    d.line([(x * S, y * S) for x, y in pts], **kw)


def poly(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def arc(d, box, start, end, **kw):
    if "width" in kw:
        kw["width"] *= S
    d.arc(sc(box), start, end, **kw)


def fluff(d, cx, cy, r, rng, outline=True):
    """One cloud-like puff of cushion stuffing."""
    for _ in range(7):
        a = rng.uniform(0, math.tau)
        dist = rng.uniform(0, r * 0.55)
        rr = rng.uniform(r * 0.42, r * 0.72)
        x, y = cx + math.cos(a) * dist, cy + math.sin(a) * dist * 0.72
        ellipse(d, [x - rr, y - rr * 0.82, x + rr, y + rr * 0.82],
                fill=FLUFF, outline=FLUFF_SHADE if outline else None, width=2)
    ellipse(d, [cx - r * 0.5, cy - r * 0.34, cx + r * 0.5, cy + r * 0.42],
            fill=FLUFF)


def rotated_ellipse(base, box, angle, fill, outline=None, width=5):
    w = int(box[2] - box[0]) + 40
    h = int(box[3] - box[1]) + 40
    layer = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([20 * S, 20 * S, (w - 20) * S, (h - 20) * S],
              fill=fill, outline=outline, width=width * S)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    cx, cy = (box[0] + box[2]) / 2 * S, (box[1] + box[3]) / 2 * S
    base.alpha_composite(layer, (int(cx - layer.width / 2),
                                 int(cy - layer.height / 2)))


def draw_room(d, rng):
    d.rectangle(sc([0, 0, W, 712]), fill=(247, 231, 199))
    d.rectangle(sc([0, 712, W, H]), fill=(176, 118, 72))
    for y in range(748, H, 56):  # floorboards
        line(d, [(0, y), (W, y)], fill=(150, 96, 56), width=3)
    for x in range(60, W, 210):
        line(d, [(x, 712), (x - 70, H)], fill=(150, 96, 56), width=3)
    ellipse(d, [70, 800, 954, 1010], fill=(190, 84, 76), outline=INK, width=4)
    ellipse(d, [130, 832, 894, 982], fill=(214, 120, 104))
    # Crooked picture: something clearly happened here.
    rrect(d, [66, 74, 252, 238], 8, fill=(255, 250, 238), outline=INK, width=7)
    ellipse(d, [176, 104, 222, 150], fill=(244, 190, 80), outline=INK, width=3)
    poly(d, [(84, 220), (150, 150), (196, 196), (222, 168), (236, 220)],
         fill=(120, 168, 110), outline=INK)
    line(d, [(66, 238), (252, 222)], fill=INK, width=4)


def draw_sofa(d, rng):
    rrect(d, [86, 318, 938, 676], 54, fill=TEAL_DARK, outline=INK, width=6)
    rrect(d, [128, 356, 486, 612], 40, fill=TEAL, outline=INK, width=5)
    rrect(d, [538, 356, 896, 612], 40, fill=TEAL, outline=INK, width=5)
    # The crime scene: right cushion torn open, stuffing bursting out.
    poly(d, [(640, 396), (760, 372), (856, 430), (838, 548), (716, 592),
             (626, 520), (612, 446)], fill=(24, 54, 60), outline=INK)
    for cx, cy, r in [(716, 452, 74), (798, 500, 64), (656, 528, 56),
                      (772, 398, 48), (880, 420, 40)]:
        fluff(d, cx, cy, r, rng)
    # A flap of torn fabric hanging loose.
    poly(d, [(640, 500), (716, 592), (640, 612), (606, 548)],
         fill=TEAL_LIGHT, outline=INK)
    rrect(d, [104, 560, 920, 706], 36, fill=TEAL_LIGHT, outline=INK, width=5)
    line(d, [(512, 568), (512, 698)], fill=TEAL_DARK, width=5)
    rrect(d, [62, 452, 178, 716], 48, fill=TEAL, outline=INK, width=6)
    rrect(d, [846, 452, 962, 716], 48, fill=TEAL, outline=INK, width=6)
    for x in (150, 846):  # little wooden feet
        rrect(d, [x, 700, x + 34, 752], 8, fill=(110, 70, 40), outline=INK, width=4)


def draw_dog(img, d, rng):
    # Tail wagging innocently off to the right, fluff stuck to the tip.
    arc(d, [600, 700, 900, 960], -70, 95, fill=GOLD_DARK, width=44)
    arc(d, [600, 700, 900, 960], -70, 95, fill=GOLD, width=30)
    # Sitting body, chest out, very proud.
    ellipse(d, [318, 500, 706, 934], fill=GOLD, outline=INK, width=6)
    ellipse(d, [404, 560, 620, 902], fill=CREAM)
    # Retriever chest feathering: soft zigzag tufts down the bib.
    for i, y in enumerate(range(624, 860, 44)):
        x = 512 + (26 if i % 2 else -26)
        line(d, [(x - 34, y), (512, y + 30), (x + 34, y)],
             fill=(232, 205, 160), width=5)
    # Hind legs splayed, front legs ramrod straight.
    rotated_ellipse(img, [252, 772, 452, 916], 18, GOLD, INK)
    rotated_ellipse(img, [572, 772, 772, 916], -18, GOLD, INK)
    for x in (424, 548):
        rrect(d, [x, 668, x + 58, 914], 26, fill=GOLD, outline=INK, width=5)
        ellipse(d, [x - 14, 884, x + 72, 936], fill=CREAM, outline=INK, width=5)
        for tx in (x + 8, x + 30):
            line(d, [(tx, 902), (tx, 926)], fill=INK, width=3)
    for x in (268, 668):  # hind paws
        ellipse(d, [x, 880, x + 104, 938], fill=CREAM, outline=INK, width=5)
    d = ImageDraw.Draw(img)
    # Ears, then head held high.
    rotated_ellipse(img, [306, 268, 448, 560], -14, GOLD_DARK, INK)
    rotated_ellipse(img, [576, 268, 718, 560], 14, GOLD_DARK, INK)
    d = ImageDraw.Draw(img)
    ellipse(d, [348, 196, 676, 548], fill=GOLD, outline=INK, width=6)
    ellipse(d, [420, 372, 604, 540], fill=CREAM)  # muzzle
    # Collar with a tag, worn like a medal.
    arc(d, [386, 448, 638, 612], 18, 162, fill=(198, 52, 52), width=26)
    ellipse(d, [488, 548, 536, 596], fill=(246, 198, 74), outline=INK, width=4)
    # Nose and a smug, closed-mouth smile.
    ellipse(d, [472, 404, 552, 462], fill=(58, 38, 34), outline=INK, width=4)
    ellipse(d, [488, 412, 516, 430], fill=(140, 110, 104))
    line(d, [(512, 462), (512, 484)], fill=INK, width=5)
    # A broad, smug, butter-wouldn't-melt smile (bottom half of an ellipse).
    arc(d, [444, 440, 580, 534], 18, 162, fill=INK, width=7)
    arc(d, [548, 470, 604, 520], 300, 70, fill=INK, width=5)
    # Eyes looking pointedly AWAY from the torn cushion (to the left),
    # eyebrows raised in theatrical innocence.
    for cx in (442, 582):
        ellipse(d, [cx - 38, 296, cx + 38, 368], fill=(255, 255, 255),
                outline=INK, width=4)
        ellipse(d, [cx - 30, 314, cx + 2, 356], fill=(52, 34, 26))
        ellipse(d, [cx - 24, 318, cx - 12, 332], fill=(255, 255, 255))
        arc(d, [cx - 44, 252, cx + 44, 316], 196, 336, fill=INK, width=7)
    ellipse(d, [374, 392, 438, 440], fill=(244, 178, 128))  # cheeks
    ellipse(d, [586, 392, 650, 440], fill=(244, 178, 128))
    # Evidence: stuffing on the head, ear and one paw.
    fluff(d, 512, 196, 40, rng)
    fluff(d, 350, 470, 30, rng)
    fluff(d, 612, 900, 30, rng)
    fluff(d, 858, 806, 34, rng)  # tail tip
    return d


def draw_bubble(d):
    poly(d, [(668, 232), (648, 386), (742, 248)], fill=(255, 255, 255),
         outline=INK)
    rrect(d, [552, 44, 986, 242], 42, fill=(255, 255, 255), outline=INK, width=6)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 39 * S)
    except OSError:
        try:
            font = ImageFont.load_default(size=39 * S)
        except TypeError:
            font = ImageFont.load_default()
    d.multiline_text((769 * S, 143 * S),
                     "I have never seen\nthis sofa before\nin my life.",
                     font=font, fill=INK, anchor="mm", align="center",
                     spacing=8 * S)


def main() -> None:
    rng = random.Random(20261216)
    img = Image.new("RGBA", (W * S, H * S), (247, 231, 199, 255))
    d = ImageDraw.Draw(img)
    draw_room(d, rng)
    draw_sofa(d, rng)
    # Stuffing drifting in the air before the dog takes the stage.
    for cx, cy, r in [(240, 330, 30), (880, 300, 34), (150, 560, 36),
                      (930, 620, 30), (330, 250, 22)]:
        fluff(d, cx, cy, r, rng)
    d = draw_dog(img, d, rng)
    # The exploded cushion's remains, piled around the innocent party.
    for cx, cy, r in [(196, 842, 74), (836, 856, 80), (300, 946, 64),
                      (726, 950, 68), (512, 972, 56), (120, 724, 48),
                      (912, 736, 50), (660, 760, 40), (352, 756, 38),
                      (238, 640, 44), (790, 648, 46), (170, 470, 34),
                      (700, 330, 30), (268, 800, 40), (768, 800, 42)]:
        fluff(d, cx, cy, r, rng)
    # Dozens of small stray bits so the stuffing reads as an explosion,
    # not a few clouds: sofa, floor, rug and mid-air alike.
    for _ in range(46):
        cx, cy = rng.uniform(70, 954), rng.uniform(300, 980)
        if 340 < cx < 684 and 190 < cy < 700:
            continue  # keep the dog's face and chest clear
        fluff(d, cx, cy, rng.uniform(12, 26), rng)
    draw_bubble(d)
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)
    print("wrote /output/entry.png", out.size)


if __name__ == "__main__":
    main()
