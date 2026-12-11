"""Figure 4: how each existing model Tool turns its input image into a result (read-only project images + drawn glyphs)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from figstyle import paste_card, tint_panel

OUT = Path(__file__).resolve().parent / "figures" / "fig_tool_inputs.png"
TREND = "D:/project/anomaly-detection/display/test/mean_shift/ch_08500.png"
FIGS = "D:/project/unknown-contrastive/docs/paper/manager_report/figs/"
bold = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 40)
reg = ImageFont.truetype(r"C:\Windows\Fonts\malgun.ttf", 40)
BLUE, GREEN, ORANGE, RED, GRAY = "#0072B2", "#117733", "#D55E00", "#B22222", "#666666"
# cluster colors are kept apart from the lane colors (blue / green / orange)
CL_PURPLE, CL_TEAL, CL_MAGENTA = "#6A3D9A", "#0F8B8D", "#C2185B"
BAR_OFF = "#9AA3AB"
W = 2400
LH = [290, 290, 330, 290]                 # lane heights: trend, image-tool inputs, known, unknown
Y0 = [0, LH[0], LH[0] + LH[1], LH[0] + LH[1] + LH[2]]   # lane tops
H = sum(LH) + 4
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
_raw = img.paste
for _i, _c in enumerate(("#F1F7FC", "#F4F4F6", "#F0F8F4", "#FEF5EA")):
    tint_panel(d, (6, Y0[_i] + 2, W - 6, Y0[_i] + LH[_i] - 6), _c)
X_IN, X_ARROW = 440, 800
LABEL_X = 34                              # lane titles keep 28 px from the panel edge
PAD_TOP = 26                              # ink top of panel headers, measured from the lane top


def arrow(p0, p1, color="#333", w=6):
    (x0, y0), (x1, y1) = p0, p1
    ang = np.arctan2(y1 - y0, x1 - x0)
    d.line([p0, (x1 - 20 * np.cos(ang), y1 - 20 * np.sin(ang))], fill=color, width=w)
    d.polygon([(x1, y1), (x1 - 28 * np.cos(ang - 0.45), y1 - 28 * np.sin(ang - 0.45)),
               (x1 - 28 * np.cos(ang + 0.45), y1 - 28 * np.sin(ang + 0.45))], fill=color)


def boost(im, lo_p=0.2, hi_p=95, gamma=1.2, keep=0.7):
    """Contrast boost for pale wafer maps: stretch the luminance so faint patterns print dark.

    Per-pixel gain on luminance (hue is kept at `keep`); the outer background maps to white and the wafer body stays light gray.
    """
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    lo, hi = np.percentile(lum, lo_p), np.percentile(lum, hi_p)
    t = np.clip((lum - lo) / (hi - lo + 1e-6), 0, 1) ** gamma
    target = 255 * t
    colored = a * (target / np.maximum(lum, 1))[..., None]
    out = target[..., None] * (1 - keep) + colored * keep
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def paste(src, x, y, w, h, crop=None, edge="#999", width=2, contrast=False):
    im = Image.open(src).convert("RGB")
    if crop:
        im = im.crop(crop)
    im = im.resize((w, h), Image.LANCZOS)
    if contrast:                      # stretch after downscaling so thin dots keep their contrast
        im = boost(im)
    paste_card(img, im, x, y, _raw, edge=edge, width=width)
    return im


def head(x, y0, s, fill="#1a1a1a", anchor="l"):
    """Panel header whose ink top sits PAD_TOP below the lane top (ascent of 40 px Malgun is about 35 px)."""
    d.text((x, y0 + PAD_TOP + 35), s, fill=fill, font=bold, anchor=anchor + "s")


def lane_label(y0, lh, title, sub, color):
    top = y0 + lh / 2 - 94
    d.text((LABEL_X, top), title, fill=color, font=bold, spacing=6)
    d.text((LABEL_X, top + 118), sub, fill=GRAY, font=reg)


def score_bar(cx, y, w, frac, color):
    d.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + 12], 6, fill="#DDE2E7")
    d.rounded_rectangle([cx - w / 2, y, cx - w / 2 + max(14, w * frac), y + 12], 6, fill=color)


def glyph(x, y, w, h, kind, hot):
    d.rounded_rectangle([x, y, x + w, y + h], 12, fill="white", outline=RED if hot else "#B8C0C8", width=5 if hot else 2)
    rng = np.random.default_rng(5)
    xs = np.linspace(x + 14, x + w - 14, 40)
    base = y + h * 0.55
    k = h / 130
    ys = base + rng.normal(0, 4 * k, 40)
    if kind == "mean shift":
        ys[20:] -= 34 * k
    elif kind == "spike":
        ys[27] -= 62 * k
        ys[28] -= 20 * k
    else:
        ys += np.linspace(0, -48 * k, 40) * (np.arange(40) > 12)
    d.line(list(zip(xs, ys)), fill=RED if hot else GRAY, width=4)


# ---------------- lane A: Trend chart -> anomaly region and type ----------------
y = Y0[0]
CY = y + 140                                   # center line of the cards
lane_label(y, LH[0], "Trend\n이상 탐지", "차트 → 이상 유형", BLUE)
# graph area only (no title, axis labels, ticks or legend): axes box of the source chart
chart_crop = (102, 50, 824, 594)
TW, TH = 296, 223
paste(TREND, X_IN, CY - TH // 2, TW, TH, chart_crop)
d.text((X_ARROW + 120, CY - 100), "ConvNeXt V2", fill=BLUE, font=bold, anchor="ma")
arrow((X_ARROW, CY), (X_ARROW + 250, CY), BLUE)
d.text((X_ARROW + 125, CY + 28), "차트 이미지로\n지도학습", fill="#1a1a1a", font=reg, anchor="ma", align="center", spacing=4)
x2 = 1090
out = Image.open(TREND).convert("RGBA").crop(chart_crop).resize((TW, TH), Image.LANCZOS)
ov = Image.new("RGBA", out.size, (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
od.rectangle([int(TW * 0.70), 6, TW - 4, TH - 6], fill=(213, 94, 0, 70))
od.line([(int(TW * 0.70), 6), (int(TW * 0.70), TH - 6)], fill=(178, 34, 34, 255), width=4)
out = Image.alpha_composite(out, ov).convert("RGB")
paste_card(img, out, x2, CY - TH // 2, _raw)
# normal / abnormal verdict on the same center line, fed by the region card
arrow((x2 + TW + 14, CY), (1476, CY), BLUE)
gx, gw = 1486, 178
head(gx, y, "정상/이상")
d.rectangle([gx, CY - 19, gx + gw, CY + 19], fill="#CFE8D5", outline="#999", width=2)
d.rectangle([gx + gw / 2, CY - 19, gx + gw, CY + 19], fill="#F2C4C4", outline="#999", width=2)
d.polygon([(gx + gw * 0.75, CY - 25), (gx + gw * 0.75 - 13, CY - 47), (gx + gw * 0.75 + 13, CY - 47)], fill=RED)
arrow((gx + gw + 12, CY), (1730, CY), BLUE)
CW1, CG1, CX1 = 180, 22, 1740
head(CX1, y, "이상 유형 후보")
for i, (k, lab, frac) in enumerate([("mean shift", "평균 이동", 0.92), ("spike", "급등", 0.34), ("drift", "점진 이동", 0.2)]):
    cx0 = CX1 + i * (CW1 + CG1)
    hot = i == 0
    glyph(cx0, CY - 60, CW1, 120, k, hot)
    d.text((cx0 + CW1 / 2, CY + 92), lab, fill=RED if hot else "#1a1a1a", font=reg, anchor="mm")
    score_bar(cx0 + CW1 / 2, CY + 120, 140, frac, RED if hot else BAR_OFF)

# ---------------- lane IN: input images of the image Tools (inside the Fab / after Fab out) ----------------
y = Y0[1]
IN_C = "#59636E"
SEM_DIR = "D:/project/q-agent/web/public/assets/"
lane_label(y, LH[1], "CD SEM · Defect\n이미지 입력", "이미지 Tool의 입력", IN_C)
IN_CARD, IN_Y = 136, y + 86
in_group = ("Fab 안", 880, 1720,
            [(SEM_DIR + "synthetic-sem.png", "Defect 이미지", 1100),
             (SEM_DIR + "synthetic-sem-line-reference-v2.png", "CD SEM 이미지", 1500)])
title, gx0, gx1, cards_in = in_group
head((gx0 + gx1) // 2, y, title, anchor="m")
d.rounded_rectangle([gx0, y + 76, gx1, y + LH[1] - 14], 16, fill="white", outline="#8B97A4", width=3)
for src, lab, cx_ in cards_in:
    paste(src, cx_ - IN_CARD // 2, IN_Y, IN_CARD, IN_CARD)
    d.text((cx_, IN_Y + IN_CARD + 28), lab, fill="#1a1a1a", font=reg, anchor="mm")

# ---------------- lane B: wafer FBM -> known defect candidates ----------------
y = Y0[2]
CY = y + 160                                   # center line of the cards
lane_label(y, LH[2], "Known 불량\n분류", "라벨 있는 유형 판정", GREEN)
paste(FIGS + "wafer_01_Center_fork.png", X_IN, y + 36, 264, 264, contrast=True)
d.text((X_ARROW + 120, CY - 100), "ConvNeXt V2", fill=GREEN, font=bold, anchor="ma")
arrow((X_ARROW, CY), (X_ARROW + 250, CY), GREEN)
d.text((X_ARROW + 125, CY + 28), "위치·방향\n보존 입력", fill="#1a1a1a", font=reg, anchor="ma", align="center", spacing=4)
cands = [("wafer_01_Center_fork.png", "중심 포크형", 0.92), ("wafer_02_EdgeTop_scratch.png", "외곽 긁힘", 0.55),
         ("wafer_05_BrokenRing.png", "끊어진 링", 0.3), ("wafer_06_RingDots.png", "링 점 불량", 0.16)]
head(1090, y, "불량 유형 후보(순위)")
CARD = 164
for i, (f, name, frac) in enumerate(cands):
    mx = 1250 + i * 320                         # slot center
    cx = mx - CARD // 2
    paste(FIGS + f, cx, CY - CARD // 2, CARD, CARD, edge=GREEN if i == 0 else "#999", width=5 if i == 0 else 2, contrast=True)
    d.ellipse([cx + 4, CY - CARD // 2 + 4, cx + 52, CY - CARD // 2 + 52], fill=GREEN if i == 0 else "#777")
    d.text((cx + 28, CY - CARD // 2 + 28), str(i + 1), fill="white", font=bold, anchor="mm")
    d.text((mx, CY + CARD // 2 + 30), name, fill="#1a1a1a", font=reg, anchor="mm")
    score_bar(mx, CY + CARD // 2 + 60, 140, frac, GREEN if i == 0 else BAR_OFF)

# ---------------- lane C: unlabeled wafers -> embedding clusters -> groups ----------------
y = Y0[3]
CY = y + 149
lane_label(y, LH[3], "Unknown 불량\n군집화", "라벨 없는 유사 패턴", ORANGE)
names = ["wafer_01_Center_fork.png", "wafer_02_EdgeTop_scratch.png", "wafer_05_BrokenRing.png",
         "wafer_06_RingDots.png", "wafer_03_EdgeBottom_scratch_rot.png", "wafer_04_EdgeRing_scratch.png"]
TS = 108
for i, f in enumerate(names):
    paste(FIGS + f, X_IN + (i % 3) * (TS + 8), CY - TS - 4 + (i // 3) * (TS + 8), TS, TS, contrast=True)
d.text((X_ARROW + 140, y + 34), "contrastive", fill=ORANGE, font=bold, anchor="ma")
d.text((X_ARROW + 140, y + 80), "+ HDBSCAN", fill=ORANGE, font=bold, anchor="ma")
arrow((X_ARROW + 22, CY), (X_ARROW + 250, CY), ORANGE)
d.text((X_ARROW + 136, CY + 28), "라벨 없이\n학습", fill="#1a1a1a", font=reg, anchor="ma", align="center", spacing=4)
# embedding scatter with three clusters and noise
sx, sy, sw, sh = 1090, y + 24, 300, 250
d.rounded_rectangle([sx, sy, sx + sw, sy + sh], 14, fill="white", outline="#B8C0C8", width=2)
rng = np.random.default_rng(11)
cl = [((85, 80), CL_PURPLE), ((222, 78), CL_MAGENTA), ((205, 175), CL_TEAL)]
for (cx, cy), col in cl:
    for _ in range(26):
        px, py = cx + rng.normal(0, 16), cy + rng.normal(0, 16)
        d.ellipse([sx + px - 7, sy + py - 7, sx + px + 7, sy + py + 7], fill=col)
n_noise = 0
while n_noise < 12:
    px, py = rng.uniform(15, sw - 15), rng.uniform(15, sh - 15)
    if px < 175 and py > 190:                   # keep the legend corner free
        continue
    if any((px - cx) ** 2 + (py - cy) ** 2 < 44 ** 2 for (cx, cy), _ in cl):   # noise stays outside the clusters
        continue
    d.ellipse([sx + px - 6, sy + py - 6, sx + px + 6, sy + py + 6], fill="#AAAAAA")
    n_noise += 1
d.ellipse([sx + 16, sy + sh - 44, sx + 32, sy + sh - 28], fill="#AAAAAA")
d.text((sx + 42, sy + sh - 36), "노이즈", fill=GRAY, font=reg, anchor="lm")
arrow((sx + sw + 14, CY), (1490, CY), ORANGE)
# one card per cluster: two large representative wafers (tiles cut from the 3 x 3 group sheets)
groups = [("group_01_Center_fork.png", [(1, 0), (0, 2)], "군집 1", CL_PURPLE),
          ("group_03_BrokenRing.png", [(0, 0), (1, 2)], "군집 2", CL_MAGENTA),
          ("group_04_RingDots.png", [(0, 0), (1, 1)], "군집 3", CL_TEAL)]
GT, GP = 120, 9
for i, (f, tiles, lab, col) in enumerate(groups):
    gx0 = 1500 + i * 286
    gw, gh = 2 * GT + 3 * GP, GT + 2 * GP
    gy0 = CY - 80
    d.rounded_rectangle([gx0, gy0, gx0 + gw, gy0 + gh], 14, fill="white", outline=col, width=6)
    sheet = Image.open(FIGS + f).convert("RGB")
    for k, (r, c) in enumerate(tiles):
        t = boost(sheet.crop((c * 500, r * 500, c * 500 + 500, r * 500 + 500)).resize((GT, GT), Image.LANCZOS))
        paste_card(img, t, gx0 + GP + k * (GT + GP), gy0 + GP, _raw, r=10, shadow=4, width=2)
    d.text((gx0 + gw / 2, gy0 + gh + 32), lab, fill=col, font=bold, anchor="mm")
img.save(OUT)
print(OUT, img.size)
