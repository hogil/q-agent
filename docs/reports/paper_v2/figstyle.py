"""Shared look for the raster figures: rounded image cards with a soft shadow."""
from PIL import Image, ImageDraw, ImageFilter


def paste_card(canvas, tile, x, y, raw_paste, r=14, shadow=9, edge="#B8C0C8", width=2):
    w, h = tile.size
    sh = Image.new("RGBA", (w + 2 * shadow, h + 2 * shadow), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([shadow, shadow + 3, shadow + w, shadow + 3 + h], r, fill=(27, 58, 92, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow / 2))
    raw_paste(sh, (x - shadow, y - shadow), sh)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    raw_paste(tile.convert("RGB"), (x, y), mask)
    ImageDraw.Draw(canvas).rounded_rectangle([x, y, x + w - 1, y + h - 1], r, outline=edge, width=width)


def tint_panel(draw, box, fill, edge="#DCE2E8", r=26):
    draw.rounded_rectangle(box, r, fill=fill, outline=edge, width=2)
