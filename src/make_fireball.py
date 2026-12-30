#!/usr/bin/env python3
"""Create a fireball image (PNG with a transparent background).

Needs Python 3.8 or later. No extra packages are required.

Examples:
    python3 src/make_fireball.py                               the original design, saved as fireball_new.png
    python3 src/make_fireball.py --seed 7 -o fireball_b.png              a different random fireball
    python3 src/make_fireball.py --smoke 0.9 --heat 0.35 -o sooty.png    a darker, smokier fireball
    python3 src/make_fireball.py --fire-color 2f7dff --core-color d8f0ff -o magic.png

Run "python3 src/make_fireball.py --help" to see every setting.

Licence: MIT for this code (see ../licence.txt). The images it creates are CC0 1.0,
so you can use them for any purpose with no credit needed.
"""
import argparse
import math
import os
import random
import struct
import sys
import zlib


def hex_color(text):
    """Turn 'RRGGBB' or '#RRGGBB' into three numbers from 0 to 255."""
    text = text.lstrip("#")
    try:
        if len(text) != 6:
            raise ValueError
        return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        raise argparse.ArgumentTypeError("use six hex digits, such as 2a1c13")


def number(kind, low, high):
    """Make a checker for numbers between low and high."""
    def check(text):
        try:
            value = kind(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"'{text}' is not a valid number")
        if not low <= value <= high:
            raise argparse.ArgumentTypeError(f"must be between {low} and {high}")
        return value
    return check


def read_settings(args=None):
    """Read settings from a list of options, or from the command line."""
    p = argparse.ArgumentParser(
        description="Create a fireball PNG with a transparent background.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument("-o", "--output", default="fireball_new.png", help="file to create")
    p.add_argument("--force", action="store_true", help="replace the output file if it exists")
    p.add_argument("--seed", type=int, default=8, help="change this for a different random fireball")
    p.add_argument("--size", type=number(int, 16, 4096), default=1024, help="width and height in pixels")
    p.add_argument("--spread", type=number(float, 0.2, 1.0), default=0.85, help="size of the fireball")
    p.add_argument("--opacity", type=number(float, 0, 1), default=1.0, help="strongest opacity")
    p.add_argument("--roughness", type=number(float, 0, 1), default=0.8, help="unevenness of the edge")
    p.add_argument("--puffs", type=number(float, 0.5, 3), default=1.0, help="higher values give more, smaller puffs")
    p.add_argument("--heat", type=number(float, 0, 1), default=0.5, help="amount of bright, hot fire")
    p.add_argument("--smoke", type=number(float, 0, 1), default=0.7, help="amount of dark smoke")
    p.add_argument("--core-color", type=hex_color, default="ffe98a", help="color of the hottest parts")
    p.add_argument("--fire-color", type=hex_color, default="ff7a18", help="color of the flames")
    p.add_argument("--smoke-color", type=hex_color, default="1c100b", help="color of the smoke")
    return p.parse_args(args)


def smooth(low, high, x):
    """Rise smoothly from 0 to 1 as x goes from low to high."""
    t = max(0, min(1, (x - low) / (high - low)))
    return t * t * (3 - 2 * t)


def make_noise(rng, start):
    """Return a function giving cloudy noise from 0 to 1."""
    grids = [(f, [[rng.random() for _ in range(f + 2)] for _ in range(f + 2)])
             for f in (start, start * 2 + 1, start * 4 + 3)]

    def noise(u, v):
        total, strength = 0, 4 / 7
        for f, g in grids:
            x, y = u * f, v * f
            i, j = int(x), int(y)
            p, q = x - i, y - j
            p, q = p * p * (3 - 2 * p), q * q * (3 - 2 * q)
            a, b = g[j][i], g[j + 1][i]
            total += strength * ((a + (g[j][i + 1] - a) * p) * (1 - q)
                                 + (b + (g[j + 1][i + 1] - b) * p) * q)
            strength /= 2
        return total
    return noise


def add_domes(rng, heights, size, radius, strength):
    """Cover the image with overlapping round puffs, keeping the highest at each pixel."""
    layer = [0.0] * (size * size)
    step = radius * 0.95
    count = int(size / step) + 3
    for row in range(-1, count):
        for column in range(-1, count):
            cx = (column + rng.random()) * step
            cy = (row + rng.random()) * step
            r = radius * rng.uniform(0.8, 1.25)
            top = rng.uniform(0.75, 1)
            rr = r * r
            for y in range(max(0, int(cy - r) + 1), min(size, int(cy + r) + 1)):
                left = rr - (y - cy) ** 2
                if left <= 0:
                    continue
                half = math.sqrt(left)
                base = y * size
                for x in range(max(0, int(cx - half) + 1), min(size, int(cx + half) + 1)):
                    h = top * math.sqrt(max(0, left - (x - cx) ** 2)) / r
                    if h > layer[base + x]:
                        layer[base + x] = h
    for i, h in enumerate(layer):
        heights[i] += strength * h


def make_puffs(rng, size, puffs):
    """Return the height of the billowing surface at each pixel, from 0 to 1."""
    heights = [0.0] * (size * size)
    for radius, strength in ((0.150, 0.48), (0.070, 0.28), (0.032, 0.16), (0.015, 0.08)):
        add_domes(rng, heights, size, max(1.5, radius * size / puffs), strength)
    return heights


def draw(s):
    """Return the image as PNG rows of red, green, blue, and alpha bytes."""
    rng = random.Random(s.seed)
    size = s.size
    bend_x, bend_y, patches = make_noise(rng, 7), make_noise(rng, 7), make_noise(rng, 4)
    heights = make_puffs(rng, size, s.puffs)
    ember = tuple(int(a * 0.62 + b * 0.38) for a, b in zip(s.fire_color, s.smoke_color))
    if max(s.fire_color) - min(s.fire_color) > 30:  # redden embers, but keep gray smoke gray
        ember = (ember[0], int(ember[1] * 0.62), int(ember[2] * 0.6))
    stops = (s.smoke_color, ember, s.fire_color, s.core_color)
    rows = bytearray()
    for y in range(size):
        rows.append(0)  # PNG filter type: none
        v = y / size
        for x in range(size):
            u = x / size
            dx, dy = u * 2 - 1, v * 2 - 1
            r = math.hypot(dx, dy)
            if r >= 1:
                rows += bytes((*s.smoke_color, 0))
                continue
            # bend the puffs a little, so that they don't look like perfect circles
            bx = min(size - 1, max(0, int((u + (bend_x(u, v) - 0.5) * 0.06) * size)))
            by = min(size - 1, max(0, int((v + (bend_y(u, v) - 0.5) * 0.06) * size)))
            puff = heights[by * size + bx]
            patch = patches(u, v)
            distance = r / s.spread
            body = 1 - distance * distance + (puff - 0.62) * 1.5 * s.roughness + (patch - 0.5) * s.roughness
            alpha = smooth(0.02, 0.22, body) * (1 - smooth(0.88, 0.99, r)) * s.opacity
            # hot in the middle and on top of each puff, cool at the edge and in the creases
            hot = (s.heat * 0.9 + 0.05 + 0.15 * min(1, body) + (puff - 0.66) * 2.4
                   + (patch - 0.5) * (0.6 + 1.2 * s.smoke) - s.smoke * 0.45 * distance)
            # ease off near the top, so that hot areas keep their detail
            if hot > 0.72:
                hot = 1 - 0.28 * math.exp((0.72 - hot) / 0.28)
            level = max(0, min(2.999, hot * 3))
            i = int(level)
            t = level - i
            for a, b in zip(stops[i], stops[i + 1]):
                rows.append(int(a + (b - a) * t))
            rows.append(int(alpha * 255 + 0.5))
    return rows


def save_png(path, size, rows):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))
    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


def main():
    s = read_settings()
    if os.path.exists(s.output) and not s.force:
        sys.exit(f"{s.output} already exists. Choose another name with -o, or add --force.")
    save_png(s.output, s.size, draw(s))
    print(f"Created {s.output} ({s.size} x {s.size})")


if __name__ == "__main__":
    main()
