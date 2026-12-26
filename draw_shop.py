#!/usr/bin/env python3
"""Draw "RAIN BY THE CAN, No. 12" — a shop that is a giant watering can.

The whole building is a coral-red watering can standing on a pavement:
a cream sign board on the can body, an arched teal door with round warm
windows, a spout showering a flower bed, a handle loop on the side, a
carrying handle over the top, and a little duck bathing in the open top.
Drawn with Pillow at 3x supersampling, downscaled to 600x800.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 3                      # supersampling factor
W, H = 600, 800            # final size (portrait)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# palette
CORAL = (238, 92, 74)
CORAL_DARK = (176, 52, 44)
CORAL_DEEP = (140, 38, 36)
CREAM = (255, 243, 214)
TEAL = (18, 128, 134)
TEAL_DARK = (12, 92, 100)
LEAF = (74, 160, 88)
LEAF_DARK = (48, 122, 64)
WARM = (255, 206, 112)
WATER = (86, 170, 224)
WATER_DARK = (52, 128, 190)
INK = (52, 44, 48)


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


class Canvas:
    """Thin wrapper so all coordinates below are in final 600x800 units."""

    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (255, 255, 255))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    @staticmethod
    def p(x, y):
        return (x * S, y * S)

    @staticmethod
    def box(x0, y0, x1, y1):
        return [x0 * S, y0 * S, x1 * S, y1 * S]

    def ellipse(self, x0, y0, x1, y1, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * S))
        self.d.ellipse(self.box(x0, y0, x1, y1), **kw)

    def circle(self, cx, cy, r, **kw):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, **kw)

    def rect(self, x0, y0, x1, y1, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * S))
        self.d.rectangle(self.box(x0, y0, x1, y1), **kw)

    def rrect(self, x0, y0, x1, y1, radius, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * S))
        self.d.rounded_rectangle(self.box(x0, y0, x1, y1),
                                 radius=radius * S, **kw)

    def polygon(self, pts, **kw):
        self.d.polygon([self.p(x, y) for x, y in pts], **kw)

    def line(self, pts, fill, width=2):
        self.d.line([self.p(x, y) for x, y in pts], fill=fill,
                    width=max(1, int(width * S)), joint="curve")

    def arc(self, x0, y0, x1, y1, start, end, fill, width=2):
        self.d.arc(self.box(x0, y0, x1, y1), start, end, fill=fill,
                   width=max(1, int(width * S)))

    def text(self, cx, cy, s, fnt, fill):
        self.d.text(self.p(cx, cy), s, font=fnt, fill=fill, anchor="mm")

    def paste_rotated_ellipse(self, cx, cy, rx, ry, angle, fill, outline):
        """An ellipse rotated by `angle` degrees, centred on (cx, cy)."""
        pad = 6
        layer = Image.new("RGBA", (int((rx * 2 + pad * 2) * S),
                                   int((ry * 2 + pad * 2) * S)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse([pad * S, pad * S, (rx * 2 + pad) * S, (ry * 2 + pad) * S],
                   fill=fill + (255,), outline=outline + (255,),
                   width=int(3 * S))
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.img.paste(layer, (int(cx * S - layer.width / 2),
                               int(cy * S - layer.height / 2)), layer)
        self.d = ImageDraw.Draw(self.img, "RGBA")


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_sky(c):
    top, bottom = (255, 222, 190), (186, 236, 214)   # pale peach -> mint
    for y in range(0, 652):
        c.rect(0, y, W, y + 1, fill=lerp(top, bottom, y / 652))
    # sun, top-left, with short rays
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        c.line([(78 + 52 * math.cos(a), 86 + 52 * math.sin(a)),
                (78 + 68 * math.cos(a), 86 + 68 * math.sin(a))],
               (250, 190, 84), width=5)
    c.circle(78, 86, 44, fill=(255, 214, 110), outline=(250, 190, 84), width=3)
    c.circle(64, 78, 5, fill=INK)
    c.circle(92, 78, 5, fill=INK)
    c.arc(62, 80, 94, 104, 15, 165, INK, width=3)
    # clouds
    for cx, cy, r in [(452, 74, 30), (492, 62, 38), (532, 76, 28),
                      (150, 150, 22), (182, 140, 28), (214, 152, 20)]:
        c.circle(cx, cy, r, fill=(255, 252, 246, 235))
    c.rrect(418, 66, 566, 104, 19, fill=(255, 252, 246, 235))
    c.rrect(124, 142, 240, 172, 15, fill=(255, 252, 246, 220))
    # birds: little double arcs
    for cx, cy, r in [(330, 92, 13), (382, 122, 10), (282, 132, 9)]:
        c.arc(cx - r, cy - r * 0.7, cx, cy + r * 0.7, 200, 340, INK, width=2.4)
        c.arc(cx, cy - r * 0.7, cx + r, cy + r * 0.7, 200, 340, INK, width=2.4)


def draw_pavement(c):
    c.rect(0, 652, W, H, fill=(216, 202, 188))
    c.rect(0, 652, W, 664, fill=(196, 180, 164))
    # slab joints
    for x in range(0, W + 1, 100):
        c.line([(x, 664), (x - 18, H)], (188, 172, 156), width=3)
    for y in (706, 752):
        c.line([(0, y), (W, y)], (188, 172, 156), width=3)
    # soft shadow under the can
    c.ellipse(120, 656, 500, 700, fill=(120, 100, 92, 90))
    # stepping stones up to the door
    for cx, cy, rx in [(300, 712, 42), (292, 748, 50), (306, 786, 58)]:
        c.ellipse(cx - rx, cy - 13, cx + rx, cy + 13,
                  fill=(198, 196, 192), outline=(168, 164, 158), width=2)
    # a puddle, left of the stones, with a ripple
    c.ellipse(138, 726, 248, 758, fill=(150, 205, 235, 220))
    c.ellipse(168, 734, 220, 750, outline=(240, 250, 255, 200), width=2)
    c.ellipse(182, 738, 206, 746, outline=(240, 250, 255, 160), width=2)


def draw_handles_and_spout(c):
    # carrying handle: big arch over the top, bolted at both shoulders
    c.arc(168, 128, 432, 356, 180, 360, CORAL_DARK, width=17)
    c.arc(168, 128, 432, 356, 180, 360, CORAL, width=10)
    # side handle loop on the left, ends bent in to the bolts on the body
    c.arc(66, 348, 196, 572, 90, 270, CORAL_DARK, width=17)
    c.arc(66, 348, 196, 572, 90, 270, CORAL, width=10)
    c.line([(128, 352), (162, 382)], CORAL_DARK, width=17)
    c.line([(128, 352), (162, 382)], CORAL, width=10)
    c.line([(128, 568), (162, 538)], CORAL_DARK, width=17)
    c.line([(128, 568), (162, 538)], CORAL, width=10)
    # spout rising to the right
    c.polygon([(428, 512), (516, 356), (548, 376), (462, 548)],
              fill=CORAL, outline=CORAL_DARK)
    c.polygon([(428, 512), (516, 356), (530, 365), (448, 528)],
              fill=(246, 122, 102))
    c.line([(428, 512), (516, 356)], CORAL_DARK, width=3)
    c.line([(462, 548), (548, 376)], CORAL_DARK, width=3)
    # teal sprinkler rose at the tip, tilted down toward the flower bed
    c.paste_rotated_ellipse(538, 356, 34, 17, 38, TEAL, TEAL_DARK)
    for dx, dy in [(-18, 8), (-6, 13), (7, 13), (19, 7), (0, 4)]:
        c.circle(538 + dx, 356 + dy, 2.6, fill=TEAL_DARK)


def draw_streams(c):
    # dashed blue streams from the rose down onto the flower bed
    for i, spread in enumerate([-46, -24, 0, 24, 46]):
        x0, y0 = 538 + spread * 0.35, 374
        x1, y1 = 522 + spread, 688
        steps = 26
        for k in range(steps):
            if k % 2 == 1:
                continue
            t0, t1 = k / steps, (k + 0.62) / steps
            def pt(t):
                # gentle outward bow
                x = x0 + (x1 - x0) * t + math.sin(t * math.pi) * spread * 0.22
                return (x, y0 + (y1 - y0) * t)
            c.line([pt(t0), pt(t1)], WATER if i % 2 else WATER_DARK, width=3)


def draw_body(c):
    # main can body
    c.rrect(145, 262, 455, 682, 46, fill=CORAL, outline=CORAL_DARK, width=4)
    # right-hand shading and a left highlight, clipped by eye to the body
    c.rrect(398, 282, 446, 662, 30, fill=(214, 70, 58, 120))
    c.rrect(166, 300, 196, 640, 15, fill=(255, 170, 150, 110))
    # base rim
    c.rrect(145, 640, 455, 682, 20, fill=CORAL_DARK)
    c.rect(145, 640, 455, 650, fill=CORAL_DARK)
    # open top: dark rim, blue water inside
    c.ellipse(145, 232, 455, 300, fill=CORAL_DARK)
    c.ellipse(160, 240, 440, 292, fill=WATER)
    c.ellipse(196, 250, 300, 272, outline=(220, 244, 255, 190), width=3)
    c.ellipse(330, 256, 404, 276, outline=(220, 244, 255, 150), width=3)
    # handle bolts
    for cx, cy in [(168, 300), (432, 300), (158, 380), (158, 540)]:
        c.circle(cx, cy, 11, fill=TEAL, outline=TEAL_DARK, width=3)
        c.circle(cx, cy, 4, fill=CREAM)
    # rivets down both seams
    for y in range(330, 630, 42):
        c.circle(160, y, 3.4, fill=CORAL_DEEP)
        c.circle(440, y, 3.4, fill=CORAL_DEEP)


def draw_duck(c):
    # small yellow duck bathing in the open top, right of centre
    c.ellipse(330, 238, 396, 272, fill=(255, 214, 84), outline=(226, 170, 52), width=3)
    c.polygon([(336, 246), (318, 232), (344, 234)], fill=(255, 214, 84),
              outline=(226, 170, 52))
    c.circle(388, 232, 19, fill=(255, 220, 96), outline=(226, 170, 52), width=3)
    c.polygon([(404, 230), (424, 236), (404, 244)], fill=(244, 140, 52),
              outline=(214, 110, 36))
    c.circle(392, 228, 3.4, fill=INK)
    c.arc(348, 244, 382, 266, 20, 160, (226, 170, 52), width=3)
    # splash droplets
    for cx, cy in [(322, 228), (414, 214), (372, 204)]:
        c.circle(cx, cy, 4, fill=WATER)


def draw_sign(c):
    # cream sign board on the can body
    c.rrect(192, 322, 408, 448, 18, fill=CREAM, outline=TEAL_DARK, width=4)
    c.rrect(204, 334, 396, 436, 12, outline=TEAL, width=2)
    c.text(300, 378, "RAIN", font(SERIF, 62), TEAL_DARK)
    c.line([(232, 410), (368, 410)], CORAL, width=3)
    c.text(300, 428, "BY THE CAN", font(SANS, 21), CORAL_DARK)
    for cx, cy in [(206, 336), (394, 336), (206, 434), (394, 434)]:
        c.circle(cx, cy, 4, fill=TEAL)


def draw_window(c, cx, cy):
    c.circle(cx, cy, 34, fill=TEAL_DARK)
    c.circle(cx, cy, 28, fill=WARM)
    c.line([(cx - 28, cy), (cx + 28, cy)], TEAL_DARK, width=4)
    c.line([(cx, cy - 28), (cx, cy + 28)], TEAL_DARK, width=4)
    c.arc(cx - 20, cy - 22, cx + 6, cy + 4, 120, 250,
          (255, 250, 230, 220), width=5)
    # tiny flower box under each window
    c.rrect(cx - 30, cy + 32, cx + 30, cy + 46, 5, fill=LEAF_DARK)
    for dx, col in [(-18, (240, 110, 150)), (0, (255, 214, 84)),
                    (18, (170, 130, 230))]:
        c.circle(cx + dx, cy + 30, 6, fill=col)


def draw_door(c):
    # arched teal door, centre-bottom
    c.rrect(258, 512, 342, 682, 40, fill=TEAL_DARK)
    c.rrect(266, 520, 334, 682, 34, fill=TEAL)
    c.rect(266, 620, 334, 682, fill=TEAL)
    # warm arched window in the door
    c.rrect(282, 538, 318, 592, 18, fill=WARM, outline=TEAL_DARK, width=3)
    c.line([(300, 540), (300, 590)], TEAL_DARK, width=3)
    # panels and knob
    c.rrect(278, 606, 322, 644, 8, outline=TEAL_DARK, width=3)
    c.circle(326, 616, 6, fill=(250, 200, 90), outline=(200, 150, 50), width=2)
    # leaf awning over the door, scalloped edge, with the number on it
    c.polygon([(232, 528), (246, 486), (354, 486), (368, 528)], fill=LEAF,
              outline=LEAF_DARK)
    for cx in range(244, 365, 24):
        c.circle(cx, 528, 13, fill=LEAF, outline=LEAF_DARK, width=2)
    c.rect(232, 500, 368, 528, fill=LEAF)
    for cx in range(244, 365, 24):
        c.circle(cx, 528, 13, fill=LEAF)
        c.arc(cx - 13, 515, cx + 13, 541, 0, 180, LEAF_DARK, width=2)
    # leaf veins
    for x in range(262, 350, 22):
        c.line([(x, 492), (x - 6, 520)], LEAF_DARK, width=2)
    c.text(300, 506, "No. 12", font(SERIF, 24), CREAM)
    # big cream round plaque with the number, beside the door
    c.circle(402, 636, 30, fill=CREAM, outline=TEAL_DARK, width=4)
    c.circle(402, 636, 23, outline=TEAL, width=2)
    c.text(402, 638, "12", font(SERIF, 30), TEAL_DARK)


def draw_aframe(c):
    # A-frame pavement sign, bottom-left
    c.polygon([(118, 648), (140, 660), (132, 764), (112, 764)],
              fill=(150, 104, 70), outline=(110, 74, 48))
    c.polygon([(34, 652), (118, 640), (126, 762), (42, 762)],
              fill=CREAM, outline=TEAL_DARK)
    c.polygon([(44, 660), (110, 650), (116, 750), (52, 750)],
              outline=TEAL)
    c.text(80, 682, "RAIN", font(SERIF, 25), TEAL_DARK)
    c.text(81, 712, "5¢ a", font(SANS, 22), CORAL_DARK)
    c.text(82, 740, "shower", font(SANS, 20), CORAL_DARK)


def draw_flower_bed(c):
    # soil bed bottom-right, under the shower
    c.ellipse(448, 686, 596, 742, fill=(122, 84, 58))
    c.ellipse(458, 692, 586, 734, fill=(146, 104, 72))
    colours = [(240, 110, 150), (255, 214, 84), (170, 130, 230),
               (244, 140, 90), (250, 250, 250), (232, 84, 110)]
    spots = [(478, 688), (506, 676), (534, 686), (562, 674), (584, 692),
             (492, 704), (522, 700), (552, 704), (574, 714), (508, 720)]
    for i, (cx, cy) in enumerate(spots):
        c.line([(cx, cy + 8), (cx, cy + 30)], LEAF_DARK, width=3)
        c.ellipse(cx - 12, cy + 14, cx - 2, cy + 24, fill=LEAF)
        col = colours[i % len(colours)]
        for ang in range(0, 360, 72):
            a = math.radians(ang)
            c.circle(cx + 8 * math.cos(a), cy + 8 * math.sin(a), 7, fill=col)
        c.circle(cx, cy, 5, fill=(255, 226, 120), outline=(226, 170, 52), width=1)
    # grass tufts around the bed and the can base
    for cx, cy in [(452, 736), (592, 742), (168, 686), (438, 690)]:
        for dx in (-8, 0, 8):
            c.line([(cx + dx, cy), (cx + dx * 1.7, cy - 16)], LEAF, width=3)


def main():
    c = Canvas()
    draw_sky(c)
    draw_pavement(c)
    draw_handles_and_spout(c)
    draw_body(c)
    draw_duck(c)
    draw_sign(c)
    draw_window(c, 206, 566)
    draw_window(c, 394, 566)
    draw_door(c)
    draw_streams(c)
    draw_aframe(c)
    draw_flower_bed(c)
    out = c.img.resize((W, H), Image.LANCZOS)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    out.save(path)
    print("saved", path, out.size)


if __name__ == "__main__":
    main()
