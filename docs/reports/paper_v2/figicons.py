"""Small icon primitives (PIL) shared by the raster figures."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BOLD = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 40)
REG = ImageFont.truetype(r"C:\Windows\Fonts\malgun.ttf", 40)
BLUE, GREEN, ORANGE, RED, GRAY, PURPLE = "#0072B2", "#117733", "#D55E00", "#B22222", "#666666", "#8B4F9E"
BLUE_F, GREEN_F, ORANGE_F, RED_F, GRAY_F, PURPLE_F = "#DCEBF7", "#DDF0E5", "#FCE6CF", "#F7DADA", "#F0F1F3", "#ECE2F3"


def arrow(d, p0, p1, color="#333", w=6, head=28):
    (x0, y0), (x1, y1) = p0, p1
    ang = np.arctan2(y1 - y0, x1 - x0)
    d.line([p0, (x1 - head * 0.7 * np.cos(ang), y1 - head * 0.7 * np.sin(ang))], fill=color, width=w)
    d.polygon([(x1, y1), (x1 - head * np.cos(ang - 0.42), y1 - head * np.sin(ang - 0.42)),
               (x1 - head * np.cos(ang + 0.42), y1 - head * np.sin(ang + 0.42))], fill=color)


def dashed(d, p0, p1, color="#666", w=5, seg=18, gap=12):
    (x0, y0), (x1, y1) = p0, p1
    L = float(np.hypot(x1 - x0, y1 - y0))
    n = int(L // (seg + gap)) + 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for i in range(n):
        a = i * (seg + gap)
        b = min(a + seg, L)
        d.line([(x0 + ux * a, y0 + uy * a), (x0 + ux * b, y0 + uy * b)], fill=color, width=w)


def badge(d, cx, cy, n, color=BLUE, r=24):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    d.text((cx, cy - 1), str(n), fill="white", font=BOLD, anchor="mm")


def card(d, box, fill, edge, r=22, width=4):
    d.rounded_rectangle(box, r, fill=fill, outline=edge, width=width)


def cylinder(d, x, y, w, h, fill=BLUE_F, edge=BLUE):
    eh = max(10, int(h * 0.26))
    d.ellipse([x, y + h - eh, x + w, y + h], fill=fill, outline=edge, width=3)
    d.rectangle([x + 2, y + eh // 2, x + w - 2, y + h - eh // 2], fill=fill)
    d.line([(x, y + eh // 2), (x, y + h - eh // 2)], fill=edge, width=3)
    d.line([(x + w, y + eh // 2), (x + w, y + h - eh // 2)], fill=edge, width=3)
    d.ellipse([x, y, x + w, y + eh], fill="white", outline=edge, width=3)


def doc(d, x, y, w, h, edge=GRAY, lines=4):
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill="white", outline=edge, width=3)
    for i in range(lines):
        yy = y + 14 + i * (h - 28) / max(1, lines)
        d.line([(x + 10, yy), (x + w - 10 - (i % 2) * 12, yy)], fill="#B5BBC2", width=3)


def envelope(d, x, y, w, h, edge=GRAY):
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill="white", outline=edge, width=3)
    d.line([(x + 4, y + 6), (x + w / 2, y + h * 0.58), (x + w - 4, y + 6)], fill=edge, width=3)


def bubble(d, x, y, w, h, edge=GRAY, fill="white"):
    d.rounded_rectangle([x, y, x + w, y + h], 14, fill=fill, outline=edge, width=3)
    d.polygon([(x + 16, y + h - 2), (x + 36, y + h - 2), (x + 14, y + h + 16)], fill=fill, outline=edge)
    d.line([(x + 17, y + h - 1), (x + 35, y + h - 1)], fill=fill, width=4)
    for i in range(3):
        d.ellipse([x + w / 2 - 22 + i * 18, y + h / 2 - 5, x + w / 2 - 12 + i * 18, y + h / 2 + 5], fill=edge)


def shield(d, cx, cy, s, fill=GRAY_F, edge=GRAY):
    pts = [(cx - s, cy - s * 0.8), (cx, cy - s), (cx + s, cy - s * 0.8), (cx + s * 0.85, cy + s * 0.2), (cx, cy + s), (cx - s * 0.85, cy + s * 0.2)]
    d.polygon(pts, fill=fill, outline=edge)
    d.line(pts + [pts[0]], fill=edge, width=4)
    d.line([(cx - s * 0.4, cy), (cx - s * 0.1, cy + s * 0.3), (cx + s * 0.45, cy - s * 0.3)], fill=edge, width=5)


def check_circle(d, cx, cy, r, fill=PURPLE_F, edge=PURPLE):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=edge, width=4)
    d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=edge, width=6)


def sparkle(d, cx, cy, r, color=BLUE):
    k = r * 0.28
    d.polygon([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)], fill=color)


def lora_badge(d, x, y, color=BLUE):
    d.rounded_rectangle([x, y, x + 120, y + 48], 12, fill=color)
    d.text((x + 60, y + 24), "LoRA", fill="white", font=BOLD, anchor="mm")


def funnel(d, x, y, w, h, color=GRAY):
    d.polygon([(x, y), (x + w, y), (x + w * 0.6, y + h * 0.5), (x + w * 0.6, y + h), (x + w * 0.4, y + h * 0.88), (x + w * 0.4, y + h * 0.5)], fill="white", outline=color)
    d.line([(x, y), (x + w, y), (x + w * 0.6, y + h * 0.5), (x + w * 0.6, y + h), (x + w * 0.4, y + h * 0.88), (x + w * 0.4, y + h * 0.5), (x, y)], fill=color, width=4)


def bars(d, x, y, w, h, vals, colors, base="#999"):
    n = len(vals)
    bw = w / (n * 1.5)
    for i, (v, c) in enumerate(zip(vals, colors)):
        bx = x + i * bw * 1.5
        d.rectangle([bx, y + h - h * v, bx + bw, y + h], fill=c)
    d.line([(x - 6, y + h), (x + w + 6, y + h)], fill=base, width=3)


def stop_sign(d, cx, cy, r, color=RED):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    d.rectangle([cx - r * 0.6, cy - r * 0.14, cx + r * 0.6, cy + r * 0.14], fill="white")


def down_tri(d, cx, cy, r, color=ORANGE):
    d.polygon([(cx - r, cy - r * 0.6), (cx + r, cy - r * 0.6), (cx, cy + r * 0.8)], fill=color)


def screen(d, x, y, w, h, edge=GRAY):
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill="white", outline=edge, width=3)
    for i in range(3):
        d.line([(x + 12, y + 16 + i * 16), (x + w - 12 - i * 10, y + 16 + i * 16)], fill="#B5BBC2", width=3)
    d.line([(x + w / 2 - 14, y + h + 10), (x + w / 2 + 14, y + h + 10)], fill=edge, width=4)
