import math
import os
import struct
import zlib

W = 1024
H = 1024
SS = 2
CW = W * SS
CH = H * SS
buf = bytearray(CW * CH * 3)


def put(x, y, rgb):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        buf[i:i + 3] = bytes(rgb)


def span(y, x0, x1, rgb):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x, y, w, h, rgb):
    for yy in range(int(y * SS), int((y + h) * SS)):
        span(yy, int(x * SS), int((x + w) * SS) - 1, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, int(cx - dx), int(cx + dx), rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def ring(cx, cy, r, thick, rgb):
    ellipse(cx, cy, r, r, rgb)
    ellipse(cx, cy, r - thick, r - thick, rgb)


def poly(points, rgb):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i]), int(xs[i + 1]), rgb)


def capsule(x0, y0, x1, y1, r, rgb):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, rgb)


def arc(cx, cy, r, a0, a1, thick, rgb):
    steps = max(8, int(abs(a1 - a0) * r))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), thick, rgb)


WALL = (246, 226, 196)
WALL_D = (238, 210, 172)
FLOOR = (176, 118, 78)
FLOOR_D = (150, 96, 60)
INK = (58, 40, 32)
CAT = (240, 150, 70)
CAT_D = (214, 116, 48)
CAT_L = (252, 196, 138)
CREAM = (255, 243, 224)
COFFEE = (96, 52, 28)
COFFEE_L = (140, 84, 44)
MUG = (52, 132, 172)
MUG_D = (44, 104, 130)
PINK = (244, 150, 160)
GREEN = (96, 160, 96)


def scene():
    rect(0, 0, W, 700, WALL)
    rect(0, 700, W, 324, FLOOR)
    for i in range(6):
        rect(0, 700 + i * 56, W, 5, FLOOR_D)
    # window with morning light, upper left
    rect(70, 70, 300, 360, (255, 248, 220))
    rect(70, 70, 300, 18, INK)
    rect(70, 412, 300, 18, INK)
    rect(70, 70, 18, 360, INK)
    rect(352, 70, 18, 360, INK)
    rect(211, 70, 16, 360, INK)
    rect(70, 242, 300, 16, INK)
    circle(300, 150, 42, (255, 205, 84))
    ellipse(160, 378, 72, 30, (190, 220, 180))
    ellipse(295, 388, 58, 24, (170, 205, 165))
    poly([(370, 430), (760, 700), (430, 700), (120, 430)], (250, 232, 190))
    # hanging plant, upper right
    capsule(880, 0, 880, 110, 5, INK)
    poly([(810, 110), (950, 110), (925, 200), (835, 200)], (196, 96, 64))
    for dx, dy, r in [(-55, -18, 34), (0, -38, 40), (55, -18, 34), (-30, 8, 30), (32, 8, 30)]:
        circle(880 + dx, 105 + dy, r, GREEN)
    # rug under the crime scene
    ellipse(512, 880, 430, 105, (206, 92, 84))
    ellipse(512, 880, 370, 84, (224, 122, 106))
    ellipse(512, 880, 300, 62, (238, 160, 138))
    # coffee spill puddle, right side, with splashes
    ellipse(735, 848, 222, 54, COFFEE)
    ellipse(700, 832, 150, 36, COFFEE_L)
    ellipse(585, 872, 70, 20, COFFEE)
    ellipse(905, 800, 46, 15, COFFEE)
    for x, y, r in [(540, 800, 13), (575, 770, 9), (930, 855, 11), (955, 815, 8), (660, 905, 10), (845, 900, 12)]:
        circle(x, y, r, COFFEE)
    capsule(620, 838, 520, 858, 10, COFFEE)
    # toppled mug on its side, mouth facing the puddle
    poly([(700, 700), (855, 735), (840, 835), (685, 800)], MUG)
    poly([(700, 700), (855, 735), (848, 775), (692, 742)], MUG_D)
    ellipse(772, 768, 88, 58, MUG)
    ellipse(700, 750, 26, 52, (30, 70, 90))
    ellipse(700, 750, 17, 40, COFFEE)
    arc(858, 782, 44, -1.25, 1.25, 13, MUG_D)
    circle(770, 745, 17, CREAM)
    circle(800, 800, 12, CREAM)
    capsule(720, 812, 660, 845, 9, COFFEE)
    # steam curls still rising from the spill
    for cx in (665, 745):
        for i in range(26):
            t = i / 25
            circle(cx + 22 * math.sin(t * 5.2), 800 - t * 150, 7 - t * 2.5, (255, 252, 244))
    # cat body sitting, center left
    ellipse(400, 790, 175, 150, CAT)
    ellipse(400, 830, 120, 105, CAT_L)
    # haunches and front legs
    ellipse(262, 880, 78, 58, CAT)
    ellipse(538, 880, 78, 58, CAT)
    capsule(350, 790, 345, 905, 34, CAT)
    capsule(452, 790, 458, 905, 34, CAT)
    ellipse(345, 918, 52, 26, CREAM)
    ellipse(460, 918, 52, 26, CREAM)
    for x in (322, 345, 368, 437, 460, 483):
        capsule(x, 902, x, 928, 4, CAT_D)
    # tail curled around, tip twitching toward the mug
    arc(400, 855, 205, 0.25, 2.75, 30, CAT)
    arc(400, 855, 205, 0.25, 1.15, 30, CAT_D)
    circle(598, 888, 34, CREAM)
    # raised paw: the universal "wasn't me"
    capsule(520, 720, 612, 600, 36, CAT)
    ellipse(625, 578, 48, 56, CREAM)
    for dx, dy in [(-30, -38), (-10, -48), (12, -48), (32, -36)]:
        ellipse(625 + dx, 578 + dy, 13, 18, CREAM)
    ellipse(625, 592, 22, 17, PINK)
    for dx in (-26, 0, 26):
        ellipse(625 + dx, 562, 9, 12, PINK)
    # head
    poly([(285, 470), (305, 330), (400, 420)], CAT)
    poly([(515, 470), (495, 330), (400, 420)], CAT)
    poly([(305, 445), (318, 368), (372, 425)], PINK)
    poly([(495, 445), (482, 368), (428, 425)], PINK)
    ellipse(400, 545, 165, 145, CAT)
    ellipse(400, 610, 105, 80, CAT_L)
    # forehead stripes
    for dx in (-55, 0, 55):
        capsule(400 + dx, 408, 400 + dx, 452, 9, CAT_D)
    capsule(262, 520, 300, 535, 8, CAT_D)
    capsule(538, 520, 500, 535, 8, CAT_D)
    # huge innocent eyes looking straight at the viewer
    ellipse(335, 540, 42, 50, (255, 255, 255))
    ellipse(465, 540, 42, 50, (255, 255, 255))
    circle(335, 548, 28, (64, 158, 92))
    circle(465, 548, 27, (70, 150, 90))
    circle(335, 548, 14, INK)
    circle(465, 548, 14, INK)
    circle(326, 534, 9, (255, 255, 255))
    circle(456, 534, 9, (255, 255, 255))
    circle(345, 562, 5, (255, 255, 255))
    circle(475, 562, 5, (255, 255, 255))
    # raised brows
    arc(335, 492, 46, 3.55, 5.85, 7, CAT_D)
    arc(465, 492, 46, 3.55, 5.85, 7, CAT_D)
    # nose and tiny flat mouth
    poly([(382, 602), (418, 602), (400, 622)], PINK)
    capsule(400, 622, 400, 636, 5, INK)
    arc(378, 632, 24, 0.25, 2.6, 5, INK)
    arc(422, 632, 24, 0.55, 2.9, 5, INK)
    # blush and whiskers
    ellipse(292, 612, 34, 18, (250, 178, 160))
    ellipse(508, 612, 34, 18, (250, 178, 160))
    for dy, tilt in [(-14, -26), (0, 0), (14, 26)]:
        capsule(300, 605 + dy, 175, 605 + dy + tilt, 4, (255, 255, 255))
        capsule(500, 605 + dy, 625, 605 + dy + tilt, 4, (255, 255, 255))
    # a single coffee paw print trail leading away
    for x, y, s in [(560, 940, 1.0), (640, 962, 0.85), (715, 940, 0.7)]:
        ellipse(x, y, 20 * s, 15 * s, COFFEE)
        for dx in (-20, 0, 20):
            circle(x + dx * s, y - 20 * s, 7 * s, COFFEE)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for c in range(3):
                total = 0
                for dy in range(SS):
                    row = ((y * SS + dy) * CW + x * SS) * 3 + c
                    for dx in range(SS):
                        total += buf[row + dx * 3]
                out[i + c] = total // (SS * SS)
    return bytes(out)


def png_bytes(rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    scene()
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(png_bytes(downsample()))


if __name__ == "__main__":
    main()
