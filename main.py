"""Night Shift Operator: a retro-futuristic mission patch.

Procedural screen-print style illustration with Pillow, drawn at 2x and
downscaled to a smooth 1024x1024 PNG at /output/entry.png. Bold
silhouette, limited deliberate colour, and only three pieces of lettering
-- NIGHT SHIFT, AI OPERATOR, 03:00 -- all set in a real font so they stay
spelled correctly and readable at sleeve-patch size.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = 1024 * S
CX = CY = 512
rng = random.Random(300)  # 03:00, of course

INK = (10, 18, 32)
BG = (12, 16, 26)
NAVY = (16, 38, 60)
NAVY_D = (11, 27, 45)
SKY_T = (23, 56, 86)
SKY_B = (10, 30, 50)
CREAM = (244, 232, 200)
CREAM_L = (250, 242, 218)
ORANGE = (232, 93, 38)
ORANGE_D = (196, 68, 26)
AMBER = (242, 168, 29)
TEAL = (20, 102, 94)
TEAL_L = (30, 138, 122)
TEAL_D = (14, 76, 72)
RED = (224, 49, 49)


def sc(box):
    return [v * S for v in box]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


class Painter:
    def __init__(self, img=None, bg=BG):
        self.img = img if img is not None else Image.new("RGB", (W, W), bg)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rr(self, box, r, fill, outline=None, width=1):
        self.d.rounded_rectangle(sc(box), r * S, fill=fill,
                                 outline=outline, width=width * S)

    def el(self, box, fill, outline=None, width=1):
        self.d.ellipse(sc(box), fill=fill, outline=outline, width=width * S)

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        self.el([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def poly(self, seq, fill, outline=None, width=1):
        self.d.polygon(pts(seq), fill=fill, outline=outline, width=width * S)

    def line(self, seq, fill, width=3, joint="curve"):
        self.d.line(pts(seq), fill=fill, width=width * S, joint=joint)

    def arc(self, box, a0, a1, fill, width=3):
        self.d.arc(sc(box), a0, a1, fill=fill, width=width * S)

    def pieslice(self, box, a0, a1, fill):
        self.d.pieslice(sc(box), a0, a1, fill=fill)

    def curve(self, p0, p1, p2, fill, width=3, steps=40):
        seq = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            seq.append((x, y))
        self.line(seq, fill, width)

    def font(self, size, mono=False):
        names = ("DejaVuSansMono-Bold.ttf", "DejaVuSans-Bold.ttf") if mono \
            else ("DejaVuSans-Bold.ttf", "DejaVuSans.ttf")
        for name in names:
            try:
                return ImageFont.truetype(
                    "/usr/share/fonts/truetype/dejavu/" + name, size * S)
            except OSError:
                continue
        return ImageFont.load_default(size=size * S)

    def text(self, xy, s, size, fill=CREAM, anchor="mm", mono=False):
        self.d.text((xy[0] * S, xy[1] * S), s, font=self.font(size, mono),
                    fill=fill, anchor=anchor, align="center")

    def star4(self, cx, cy, r, fill):
        k = r * 0.28
        self.poly([(cx, cy - r), (cx + k, cy - k), (cx + r, cy),
                   (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k),
                   (cx - r, cy), (cx - k, cy - k)], fill)

    def star5(self, cx, cy, r, fill, rot=-90):
        seq = []
        for i in range(10):
            rad = r if i % 2 == 0 else r * 0.45
            a = math.radians(rot + i * 36)
            seq.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        self.poly(seq, fill)

    def crescent(self, cx, cy, r, fill, bite_dx=0.45, bite_dy=-0.18):
        """Crescent moon via a punched circular mask (works over gradients)."""
        size = int((r * 2 + 8) * S)
        mask = Image.new("L", (size, size), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([4 * S, 4 * S, (r * 2 + 4) * S, (r * 2 + 4) * S], fill=255)
        bx, by = (r + 4 + r * bite_dx) * S, (r + 4 + r * bite_dy) * S
        br = r * 0.86 * S
        md.ellipse([bx - br, by - br, bx + br, by + br], fill=0)
        solid = Image.new("RGBA", (size, size), fill + (255,))
        self.img.paste(solid, (int((cx - r - 4) * S), int((cy - r - 4) * S)),
                       mask)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def dashed_circle(self, cx, cy, r, fill, width=4, dash=7, gap=6):
        total = dash + gap
        n = max(12, int(2 * math.pi * r / total))
        for i in range(n):
            a0 = i * 360 / n
            a1 = a0 + 360 / n * dash / total
            self.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill, width)

    def arc_text(self, s, radius, size, fill, bottom=False, tracking=10):
        """Letters set along the patch ring, tops toward the centre."""
        font = self.font(size)
        advances = []
        for ch in s:
            w = font.getlength(ch) / S if ch != " " else size * 0.55
            advances.append(w + tracking)
        total_angle = sum(advances) / radius  # radians
        a = -total_angle / 2
        tile = int(size * 2.2 * S)
        for ch, adv in zip(s, advances):
            mid = a + (adv / radius) / 2
            a += adv / radius
            if ch == " ":
                continue
            if bottom:
                x = CX + radius * math.sin(mid)
                y = CY + radius * math.cos(mid)
            else:
                x = CX + radius * math.sin(mid)
                y = CY - radius * math.cos(mid)
            glyph = Image.new("RGBA", (tile, tile), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glyph)
            gd.text((tile / 2, tile / 2), ch, font=font, fill=fill + (255,),
                    anchor="mm")
            glyph = glyph.rotate(math.degrees(mid), resample=Image.BICUBIC,
                                 expand=True)
            self.img.paste(glyph,
                           (int(x * S - glyph.width / 2),
                            int(y * S - glyph.height / 2)), glyph)
        self.d = ImageDraw.Draw(self.img, "RGBA")


def paint_scene():
    """Inner disc of the patch, clipped to a circle by the caller."""
    p = Painter(bg=SKY_B)
    # sky gradient
    for i in range(64):
        t = i / 63
        col = tuple(int(SKY_T[j] + (SKY_B[j] - SKY_T[j]) * t)
                    for j in range(3))
        p.d.rectangle([0, i * 16 * S, W, (i + 1) * 16 * S], fill=col)
    # retro sunburst rays behind the operator
    for i in range(24):
        if i % 2 == 0:
            p.pieslice([CX - 360, 500 - 360, CX + 360, 500 + 360],
                       i * 15, i * 15 + 15, (38, 92, 104, 52))
    p.circle(CX, 500, 252, (26, 80, 96, 90))          # halo glow
    p.dashed_circle(CX, 500, 252, (242, 168, 29, 160), 4, dash=10, gap=9)
    # stars
    for x, y, r in [(250, 250, 7), (360, 205, 5), (660, 205, 6),
                    (780, 330, 7), (215, 400, 5), (815, 455, 5),
                    (455, 190, 5), (585, 185, 4), (300, 455, 4),
                    (725, 430, 4)]:
        p.star4(x, y, r * 2.2, CREAM)
    for _ in range(70):
        x, y = rng.uniform(185, 840), rng.uniform(185, 700)
        if math.hypot(x - CX, y - CY) < 330:
            r = rng.uniform(1.6, 3.4)
            p.circle(x, y, r, (244, 232, 200, rng.randint(90, 200)))
    # crescent moon, upper left
    p.crescent(308, 310, 48, AMBER, bite_dx=0.5, bite_dy=-0.2)
    p.star4(366, 266, 15, CREAM)
    # little satellite, upper right, on a dashed orbit
    p.arc([CX - 318, CY - 318, CX + 318, CY + 318], -78, -18,
          (244, 232, 200, 150), 4)
    sx, sy = 700, 278
    p.rr([sx - 72, sy - 20, sx - 26, sy + 20], 6, TEAL_L, INK, 5)
    p.rr([sx + 26, sy - 20, sx + 72, sy + 20], 6, TEAL_L, INK, 5)
    for dx in (-58, -42, 42, 58):
        p.line([(sx + dx, sy - 18), (sx + dx, sy + 18)], TEAL_D, 4)
    p.rr([sx - 26, sy - 26, sx + 26, sy + 26], 9, CREAM, INK, 6)
    p.circle(sx, sy, 10, ORANGE, INK, 4)
    p.line([(sx, sy - 26), (sx + 16, sy - 52)], CREAM, 5)
    p.circle(sx + 18, sy - 56, 7, RED, INK, 3)
    # bold diagonal orbit ring behind the helmet (space-agency swoosh)
    ring = Image.new("RGBA", (760 * S, 300 * S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([14 * S, 14 * S, 746 * S, 286 * S], outline=ORANGE + (255,),
               width=15 * S)
    rd.ellipse([14 * S, 14 * S, 746 * S, 286 * S],
               outline=(255, 255, 255, 90), width=4 * S)
    ring = ring.rotate(17, resample=Image.BICUBIC, expand=True)
    p.img.paste(ring, (int((CX - ring.width / S / 2) * S),
                       int((492 - ring.height / S / 2) * S)), ring)
    p.d = ImageDraw.Draw(p.img, "RGBA")
    p.circle(196, 596, 17, AMBER, INK, 5)              # planet on the orbit
    p.arc([196 - 30, 596 - 11, 196 + 30, 596 + 11], 15, 165, CREAM, 5)

    # ---- side monitors: night-shift gear
    for x0, kind in [(188, "wave"), (688, "bars")]:
        p.rr([x0, 500, x0 + 148, 656], 16, INK)
        p.rr([x0 + 12, 512, x0 + 136, 618], 10, (13, 52, 56))
        if kind == "wave":
            wave = [(x0 + 20 + i * 12, 566 + (34 if i % 2 else -34)
                     * (0.5 + 0.5 * math.sin(i * 1.7))) for i in range(10)]
            p.line(wave, AMBER, 6)
            p.line([(x0 + 20, 566), (x0 + 128, 566)], (30, 138, 122, 160), 3)
        else:
            for i, h in enumerate([30, 52, 40, 72, 58]):
                bx = x0 + 26 + i * 22
                p.rr([bx, 606 - h, bx + 14, 606], 3,
                     ORANGE if i == 3 else TEAL_L)
            p.circle(x0 + 112, 540, 15, AMBER)
            p.crescent(x0 + 112, 540, 12, (13, 52, 56), 0.5, -0.2)
        for i in range(3):
            p.circle(x0 + 34 + i * 26, 637, 7,
                     [RED, AMBER, TEAL_L][i])
        p.rr([x0 + 52, 656, x0 + 96, 676], 4, INK)

    # ---- the autonomous operator
    # jacket / shoulders: one bold silhouette
    p.poly([(336, 636), (688, 636), (788, 872), (236, 872)], TEAL, INK, 9)
    p.poly([(336, 636), (430, 636), (512, 752), (420, 872), (236, 872)],
           TEAL_D)
    p.poly([(688, 636), (594, 636), (512, 752), (604, 872), (788, 872)],
           TEAL_D)
    p.poly([(430, 628), (594, 628), (512, 752)], CREAM, INK, 7)  # shirt V
    p.poly([(430, 628), (512, 752), (452, 664), (398, 628)], ORANGE, INK, 6)
    p.poly([(594, 628), (512, 752), (572, 664), (626, 628)], ORANGE, INK, 6)
    # chest mission patch + rank stripes
    p.circle(414, 698, 28, NAVY, AMBER, 7)
    p.crescent(408, 698, 15, CREAM)
    p.star4(428, 685, 9, AMBER)
    for i in range(3):
        p.rr([598, 678 + i * 25, 654, 693 + i * 25], 6,
             [AMBER, ORANGE, CREAM][i], INK, 3)
    # neck ring
    p.rr([458, 584, 566, 652], 18, NAVY, INK, 8)
    p.el([458, 622, 566, 664], TEAL_L, INK, 6)
    # helmet dome + crest fin + beacon
    p.poly([(512, 226), (552, 338), (472, 338)], ORANGE, INK, 8)
    p.circle(512, 224, 17, RED, INK, 6)
    p.circle(506, 218, 5, CREAM_L)
    p.arc([512 - 44, 224 - 44, 512 + 44, 224 + 44], 200, 340,
          (224, 49, 49, 170), 5)
    p.el([340, 280, 684, 626], CREAM, INK, 10)
    p.el([380, 332, 644, 604], CREAM_L)
    p.arc([340, 280, 684, 626], 195, 345, ORANGE, 16)   # helmet brow band
    p.star5(512, 330, 24, ORANGE, rot=-90)              # brow star
    # headset ear cups
    for x0 in (312, 634):
        p.rr([x0, 428, x0 + 78, 552], 30, ORANGE, INK, 9)
        p.circle(x0 + 39, 490, 24, TEAL, INK, 6)
        p.circle(x0 + 39, 490, 9, AMBER)
    # visor with two awake amber eyes
    p.rr([394, 396, 630, 514], 56, (10, 24, 40), TEAL_L, 7)
    p.poly([(428, 404), (486, 404), (440, 500), (404, 500)],
           (255, 255, 255, 42))
    for ex in (468, 556):
        p.el([ex - 23, 434, ex + 23, 484], AMBER)
        p.circle(ex - 7, 448, 6, CREAM_L)
    p.line([(440, 422), (496, 422)], TEAL_L, 7)         # calm brows
    p.line([(528, 422), (584, 422)], TEAL_L, 7)
    # mouth, cheeks, headset mic
    p.arc([478, 522, 546, 572], 25, 155, INK, 8)
    p.circle(428, 548, 17, (232, 93, 38, 120))
    p.circle(596, 548, 17, (232, 93, 38, 120))
    p.curve((668, 532), (648, 586), (598, 578), INK, 13)
    p.el([572, 560, 614, 596], ORANGE, INK, 6)
    p.circle(593, 578, 6, INK)

    # ---- arms to the console
    p.curve((336, 676), (278, 744), (322, 784), INK, 92)
    p.curve((336, 676), (278, 744), (322, 784), TEAL_D, 76)
    p.curve((688, 676), (746, 736), (702, 784), INK, 92)
    p.curve((688, 676), (746, 736), (702, 784), TEAL_D, 76)
    p.rr([658, 714, 728, 758], 16, ORANGE, INK, 6)     # right cuff

    # ---- control console (kept inside the disc's chord at this height)
    p.poly([(286, 872), (314, 740), (710, 740), (738, 872)], NAVY, INK, 9)
    p.line([(314, 740), (710, 740)], AMBER, 10)
    # clock display: the shift in one glance
    p.rr([424, 758, 600, 830], 16, (8, 20, 34), TEAL_L, 6)
    p.text((512, 795), "03:00", 54, AMBER, mono=True)
    # dials either side of the clock
    for cx in (386, 638):
        p.circle(cx, 790, 24, CREAM, INK, 6)
        p.line([(cx, 790), (cx + 13, 776)], RED, 7)
        p.circle(cx, 790, 6, INK)
    # hands: one flat on the console, one gripping the lever
    p.line([(696, 784), (676, 716)], CREAM, 13)        # lever stick
    p.circle(674, 708, 16, RED, INK, 6)
    p.circle(694, 776, 28, CREAM, INK, 8)
    p.arc([674, 758, 714, 796], 300, 80, INK, 5)
    p.circle(334, 776, 27, CREAM, INK, 8)
    for dx in (-14, 0, 14):
        p.line([(334 + dx, 762), (334 + dx, 784)], INK, 5)
    # coffee, essential night-shift equipment
    p.curve((308, 686), (296, 666), (310, 648), (244, 232, 200, 150), 6)
    p.curve((332, 686), (344, 666), (330, 648), (244, 232, 200, 150), 6)
    p.arc([340, 712, 384, 752], -75, 75, ORANGE_D, 13)
    p.rr([280, 698, 350, 760], 12, ORANGE, INK, 7)
    p.el([280, 690, 350, 714], (74, 44, 28), INK, 6)
    p.crescent(315, 732, 15, CREAM)
    return p.img


def paint():
    p = Painter()
    # backdrop: near-black with faint stars and halftone corners
    for _ in range(90):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 1024)
        if math.hypot(x - CX, y - CY) > 492:
            r = rng.uniform(1.2, 2.8)
            p.circle(x, y, r, (244, 232, 200, rng.randint(40, 120)))
    for gx in range(28, 1024, 34):
        for gy in range(28, 1024, 34):
            d = math.hypot(gx - CX, gy - CY)
            if d > 505:
                r = min(6.0, (d - 500) / 55)
                if r > 1.2:
                    p.circle(gx, gy, r, (30, 60, 84, 90))
    # drop shadow + patch body
    p.circle(CX + 14, CY + 20, 472, (0, 0, 0, 150))
    p.circle(CX, CY, 472, CREAM, INK, 6)
    p.dashed_circle(CX, CY, 456, NAVY, 6, dash=13, gap=10)   # stitching
    p.circle(CX, CY, 442, ORANGE, INK, 5)
    p.circle(CX, CY, 432, NAVY)
    # inner scene, clipped to its disc
    scene = paint_scene()
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(sc([CX - 338, CY - 338, CX + 338, CY + 338]),
                                 fill=255)
    p.img.paste(scene, (0, 0), mask)
    p.d = ImageDraw.Draw(p.img, "RGBA")
    p.circle(CX, CY, 344, None, CREAM, 9)
    p.circle(CX, CY, 432, None, INK, 5)
    # ring lettering + side stars
    p.arc_text("NIGHT SHIFT", 391, 58, CREAM, bottom=False, tracking=12)
    p.arc_text("AI OPERATOR", 391, 58, AMBER, bottom=True, tracking=12)
    p.star5(CX - 391, CY, 27, ORANGE)
    p.star5(CX + 391, CY, 27, ORANGE)
    p.circle(CX - 391, CY, 8, CREAM)
    p.circle(CX + 391, CY, 8, CREAM)
    return p.img.resize((1024, 1024), Image.LANCZOS)


def main():
    out = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img = paint()
    path = os.path.join(out, "entry.png")
    img.save(path, optimize=True)
    if os.path.getsize(path) > 1_048_576:  # gate: at most 1 MiB
        img.quantize(colors=256, method=Image.MEDIANCUT).save(
            path, optimize=True)
    print(path, img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
