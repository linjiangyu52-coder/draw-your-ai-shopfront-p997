#!/usr/bin/env python3
"""Draw 'RAIN BY THE CAN, No. 12' — a shop that is a giant watering can.

The whole building is the product: a coral watering can standing on a
pavement, its rose showering the flower bed beside the door. Rendered at
3x with Pillow and downscaled to the required 600x800 portrait.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 3                      # supersampling factor
W, H = 600 * S, 800 * S
INK = (23, 63, 58)
CREAM = (255, 246, 224)
CORAL = (228, 87, 46)
CORAL_DARK = (196, 66, 32)
CORAL_LIGHT = (244, 124, 82)
TEAL = (18, 110, 102)
TEAL_DARK = (13, 82, 78)
WATER = (86, 178, 214)
YELLOW = (255, 199, 64)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size * S)


def xy(points):
    return [(x * S, y * S) for x, y in points]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def sky(d):
    top, bottom = (255, 232, 199), (191, 232, 221)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, y / H))
    # sun, top-left, fully in frame
    d.ellipse(box(38, 42, 128, 132), fill=YELLOW, outline=INK, width=4 * S)
    for ang in range(0, 360, 45):
        x0 = 83 + 58 * math.cos(math.radians(ang))
        y0 = 87 + 58 * math.sin(math.radians(ang))
        x1 = 83 + 74 * math.cos(math.radians(ang))
        y1 = 87 + 74 * math.sin(math.radians(ang))
        d.line(xy([(x0, y0), (x1, y1)]), fill=(240, 166, 46), width=6 * S)
    # two clouds
    for cx, cy, r in [(452, 84, 30), (492, 74, 38), (530, 86, 28),
                      (196, 70, 22), (228, 62, 28), (258, 72, 20)]:
        d.ellipse(box(cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), fill=(255, 252, 244))
    # one distant rooftop silhouette, low contrast, kept clear of the shower
    d.rectangle(box(0, 572, 84, 668), fill=(168, 205, 196))
    d.polygon(xy([(-4, 572), (42, 532), (88, 572)]), fill=(146, 190, 180))
    # two birds
    for bx, by in [(150, 168), (196, 140)]:
        d.arc(box(bx - 16, by - 8, bx, by + 8), 200, 340, fill=INK, width=3 * S)
        d.arc(box(bx, by - 8, bx + 16, by + 8), 200, 340, fill=INK, width=3 * S)


def pavement(d):
    d.rectangle(box(0, 664, 600, 800), fill=(176, 168, 190))
    d.rectangle(box(0, 664, 600, 682), fill=(196, 188, 208))
    d.line(xy([(0, 682), (600, 682)]), fill=INK, width=3 * S)
    for x in range(-40, 640, 92):          # slab joints in perspective
        d.line(xy([(x, 682), (x - 26, 800)]), fill=(150, 142, 168), width=3 * S)
    d.line(xy([(0, 738), (600, 738)]), fill=(150, 142, 168), width=3 * S)
    # puddle with ripples, front-left
    d.ellipse(box(52, 730, 196, 768), fill=(150, 205, 228), outline=INK, width=3 * S)
    for rx in (34, 22):
        d.arc(box(124 - rx, 749 - rx * 0.32, 124 + rx, 749 + rx * 0.32),
              15, 345, fill=(255, 255, 255), width=3 * S)


def can_body(d):
    # side handle (left loop), behind the body, bolted on at both ends
    d.arc(box(74, 348, 206, 592), 95, 265, fill=TEAL_DARK, width=26 * S)
    d.arc(box(74, 348, 206, 592), 95, 265, fill=TEAL, width=16 * S)
    for hy in (356, 584):
        d.line(xy([(128, hy), (176, hy)]), fill=TEAL, width=16 * S)
        d.ellipse(box(158, hy - 12, 182, hy + 12), fill=YELLOW, outline=INK, width=3 * S)
    # spout: tapered tube rising to the right, behind the rose head
    d.polygon(xy([(398, 566), (500, 442), (540, 478), (430, 612)]),
              fill=CORAL_DARK, outline=INK, width=4 * S)
    d.polygon(xy([(404, 560), (498, 448), (514, 462), (424, 584)]), fill=CORAL)
    # body: gently tapered can with a rounded base
    body = [(168, 318), (432, 318), (448, 612), (440, 656), (160, 656), (152, 612)]
    d.polygon(xy(body), fill=CORAL, outline=INK, width=5 * S)
    d.polygon(xy([(168, 318), (226, 318), (216, 656), (160, 656), (152, 612)]),
              fill=CORAL_LIGHT)                       # left highlight band
    d.polygon(xy([(392, 318), (432, 318), (448, 612), (440, 656), (404, 656)]),
              fill=CORAL_DARK)                        # right shade band
    d.line(xy([(160, 656), (440, 656)]), fill=INK, width=5 * S)
    # base rim
    d.rounded_rectangle(box(150, 640, 450, 670), 12 * S, fill=TEAL_DARK, outline=INK, width=4 * S)
    # top opening: rim, water, and a duck taking a bath
    d.ellipse(box(162, 282, 438, 340), fill=CORAL_DARK, outline=INK, width=5 * S)
    d.ellipse(box(182, 292, 418, 330), fill=WATER, outline=INK, width=3 * S)
    d.ellipse(box(330, 282, 392, 316), fill=YELLOW, outline=INK, width=3 * S)   # duck body
    d.ellipse(box(372, 258, 404, 290), fill=YELLOW, outline=INK, width=3 * S)   # duck head
    d.polygon(xy([(400, 272), (420, 278), (400, 284)]), fill=(240, 130, 40), outline=INK)
    d.ellipse(box(388, 268, 394, 274), fill=INK)
    # carrying handle arching over the top, feet planted on the rim
    d.arc(box(196, 158, 404, 356), 180, 360, fill=TEAL_DARK, width=22 * S)
    d.arc(box(196, 158, 404, 356), 180, 360, fill=TEAL, width=13 * S)
    for hx in (196, 404):
        d.ellipse(box(hx - 13, 296, hx + 13, 322), fill=YELLOW, outline=INK, width=3 * S)


def rose_and_shower(d):
    # rose head: tilted sprinkler disc at the end of the spout
    d.ellipse(box(486, 414, 566, 492), fill=TEAL, outline=INK, width=5 * S)
    d.ellipse(box(500, 428, 552, 478), fill=TEAL_DARK)
    for row, hy in enumerate((440, 453, 466)):
        for hx in range(512, 544, 11):
            hx += 5 if row % 2 else 0
            if (hx - 526) ** 2 / 26 ** 2 + (hy - 453) ** 2 / 25 ** 2 < 0.92:
                d.ellipse(box(hx - 3, hy - 3, hx + 3, hy + 3), fill=CREAM)
    # shower: dashed streams falling on the flower bed
    for i, x in enumerate(range(492, 566, 13)):
        sway = (x - 526) * 0.16
        for t in range(6):
            y0 = 496 + t * 27 + (i % 3) * 7
            d.line(xy([(x + sway * t * 0.22, y0), (x + sway * (t + 0.55) * 0.22, y0 + 14)]),
                   fill=WATER, width=4 * S)
    for x, y in [(486, 560), (566, 596), (520, 640), (496, 622)]:
        d.polygon(xy([(x, y - 9), (x - 6, y + 5), (x + 6, y + 5)]), fill=WATER, outline=INK)


def sign_and_door(d):
    # cream sign board across the can
    d.rounded_rectangle(box(186, 356, 414, 474), 18 * S, fill=CREAM, outline=INK, width=5 * S)
    d.rounded_rectangle(box(198, 368, 402, 462), 12 * S, outline=(228, 87, 46), width=3 * S)
    d.text((300 * S, 392 * S), "RAIN", font=font(SERIF, 58), fill=TEAL_DARK, anchor="mm")
    d.text((300 * S, 436 * S), "BY THE CAN", font=font(SANS, 27), fill=CORAL_DARK, anchor="mm")
    # round windows flanking the door, warm light and a plant in each
    for cx in (212, 388):
        d.ellipse(box(cx - 34, 512, cx + 34, 580), fill=(255, 222, 130), outline=INK, width=5 * S)
        d.line(xy([(cx, 514), (cx, 578)]), fill=INK, width=3 * S)
        d.line(xy([(cx - 32, 546), (cx + 32, 546)]), fill=INK, width=3 * S)
        for dx, dy in [(-12, 562), (0, 556), (12, 562)]:
            d.ellipse(box(cx + dx - 8, dy - 8, cx + dx + 8, dy + 8), fill=(74, 160, 90))
    # arched door in the middle
    d.rounded_rectangle(box(262, 512, 338, 656), 34 * S, fill=TEAL, outline=INK, width=5 * S)
    d.rectangle(box(262, 600, 338, 656), fill=TEAL)
    d.line(xy([(262, 656), (338, 656)]), fill=INK, width=5 * S)
    d.rounded_rectangle(box(278, 528, 322, 586), 20 * S, fill=(255, 222, 130), outline=INK, width=3 * S)
    d.ellipse(box(318, 598, 330, 610), fill=YELLOW, outline=INK, width=3 * S)   # knob
    # leaf awning over the door
    d.pieslice(box(244, 462, 356, 542), 180, 360, fill=(74, 160, 90), outline=INK, width=4 * S)
    d.line(xy([(300, 466), (300, 502)]), fill=(46, 120, 64), width=4 * S)
    for dx in (-34, 34):
        d.line(xy([(300, 470), (300 + dx, 496)]), fill=(46, 120, 64), width=3 * S)
    # number plaque at the door — big and unmissable
    d.ellipse(box(344, 588, 402, 646), fill=CREAM, outline=INK, width=5 * S)
    d.text((373 * S, 618 * S), "12", font=font(SANS, 34), fill=CORAL_DARK, anchor="mm")
    d.text((300 * S, 496 * S), "No. 12", font=font(SANS, 19), fill=CREAM, anchor="mm",
            stroke_width=3 * S, stroke_fill=INK)


def flowers(d):
    rng = random.Random(7)
    # soil bed under the shower, right of the door
    d.rounded_rectangle(box(452, 652, 588, 692), 16 * S, fill=(112, 76, 52), outline=INK, width=4 * S)
    petal = [(240, 92, 120), (255, 199, 64), (150, 110, 220), (255, 140, 66), (240, 240, 255)]
    for i in range(9):
        x = 468 + i * 14 + rng.uniform(-3, 3)
        top = rng.uniform(606, 634)
        d.line(xy([(x, 664), (x, top)]), fill=(46, 130, 70), width=4 * S)
        d.ellipse(box(x - 13, top + 16, x - 2, top + 26), fill=(74, 160, 90))
        colour = petal[i % len(petal)]
        for ang in range(0, 360, 72):
            px, py = x + 9 * math.cos(math.radians(ang)), top + 9 * math.sin(math.radians(ang))
            d.ellipse(box(px - 7, py - 7, px + 7, py + 7), fill=colour, outline=INK, width=2 * S)
        d.ellipse(box(x - 5, top - 5, x + 5, top + 5), fill=YELLOW, outline=INK, width=2 * S)
    # a few grass tufts along the pavement edge
    for x in (96, 140, 420, 446):
        for dx in (-7, 0, 7):
            d.line(xy([(x, 682), (x + dx, 664)]), fill=(74, 160, 90), width=3 * S)
    # stepping stones to the door
    for cx, cy, rx in [(300, 692, 44), (296, 724, 52), (302, 760, 60)]:
        d.ellipse(box(cx - rx, cy - 12, cx + rx, cy + 12), fill=(210, 202, 222),
                  outline=INK, width=3 * S)


def pavement_sign(d):
    # A-frame board on the pavement: what is sold, and for how much
    d.polygon(xy([(52, 668), (66, 586), (132, 586), (146, 668)]),
              fill=CREAM, outline=INK, width=4 * S)
    d.line(xy([(66, 586), (99, 566), (132, 586)]), fill=TEAL_DARK, width=7 * S)
    d.text((99 * S, 606 * S), "RAIN", font=font(SANS, 21), fill=TEAL_DARK, anchor="mm")
    d.text((99 * S, 632 * S), "5¢ a", font=font(SANS, 18), fill=CORAL_DARK, anchor="mm")
    d.text((99 * S, 652 * S), "shower", font=font(SANS, 18), fill=CORAL_DARK, anchor="mm")


def main():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    sky(d)
    pavement(d)
    can_body(d)
    rose_and_shower(d)
    sign_and_door(d)
    flowers(d)
    pavement_sign(d)
    img = img.resize((600, 800), Image.LANCZOS)
    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, optimize=True)
    print(f"wrote {out} {img.size} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
