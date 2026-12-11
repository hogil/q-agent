"""Figure 7: multimodal learning architecture (FBM image + chip-level Measure) of the separate multimodal project.
Images are cropped from that project's own figures (read-only sources); token and output glyphs are drawn schematics."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from figstyle import paste_card, tint_panel

OUT = Path(__file__).resolve().parent / "figures" / "fig6_future_multimodal.png"
FBM_SRC = "D:/project/fab-multimodal/docs/figures/synthetic_fbm_gallery.png"
MEAS_SRC = "D:/project/fab-multimodal/docs/paper/figures/paired_examples_stress.png"
bold = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 40)
reg = ImageFont.truetype(r"C:\Windows\Fonts\malgun.ttf", 40)
BLUE, GREEN, ORANGE, GRAY, RED, PURPLE = "#0072B2", "#117733", "#D55E00", "#666666", "#B22222", "#8B4F9E"
BLUE_F, ORANGE_F, GREEN_F = "#CFE5F5", "#FBD9C5", "#E3F1E8"
INK = "#1a1a1a"
W, H = 2400, 1100
TOP_B = 812                  # bottom of the top panels
BOT_T, BOT_B = 820, 1094     # bottom panels
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
_raw = img.paste
P0, P1, P2, P3, P4 = (6, 338), (346, 714), (722, 1006), (1014, 1810), (1818, 2394)
for (x0, x1), col in ((P0, "#F6F7F9"), (P1, "#F2F7FC"), (P2, "#F1F8F4"), (P3, "#F6F2FA"), (P4, "#FCF3F3")):
    tint_panel(d, (x0, 4, x1, TOP_B), col, r=22)
for (x0, x1) in ((6, 836), (846, 1676), (1686, 2394)):
    tint_panel(d, (x0, BOT_T, x1, BOT_B), "#F7F7F7", r=22)


def _card(tile, pos, mask=None):
    if mask is None and isinstance(tile, Image.Image) and tile.size[0] > 60:
        paste_card(img, tile, int(pos[0]), int(pos[1]), _raw, r=10, shadow=7, width=2)
    else:
        _raw(tile, pos, mask)


img.paste = _card


def arrow(p0, p1, color="#333", w=5):
    (x0, y0), (x1, y1) = p0, p1
    ang = np.arctan2(y1 - y0, x1 - x0)
    d.line([p0, (x1 - 20 * np.cos(ang), y1 - 20 * np.sin(ang))], fill=color, width=w)
    d.polygon([(x1, y1), (x1 - 26 * np.cos(ang - 0.45), y1 - 26 * np.sin(ang - 0.45)),
               (x1 - 26 * np.cos(ang + 0.45), y1 - 26 * np.sin(ang + 0.45))], fill=color)


def crop(src, box, size, resample=Image.LANCZOS):
    return Image.open(src).convert("RGB").crop(box).resize(size, resample)


def head(x, panel_top, s, font=bold, fill=INK, line=0, anchor="l"):
    """Header text with its ink top 26 px below the panel top (Malgun ascent is about 35 px); `line` picks the line."""
    d.text((x, panel_top + 61 + 54 * line), s, fill=fill, font=font, anchor=anchor + "s")


FBM_C = (1506, 184, 1941, 618)   # chip with a cluster-type pattern
FBM_N = (50, 184, 484, 617)      # nearly clean chip
MEAS_C = (965, 512, 1272, 806)   # measure curve example
S = 224

# ================= top: main architecture =================
# --- left: inputs (two-line headers stay inside the panel)
head(22, 4, "chip n개의", line=0)
head(22, 4, "FBM 64×64", line=1)
FY = 140
for off in (28, 14):
    d.rectangle([20 + off, FY + off, 20 + off + S - 1, FY + off + S - 1], fill="#EEE", outline="#999", width=2)
fbm = crop(FBM_SRC, FBM_C, (S, S), Image.NEAREST)
fd = ImageDraw.Draw(fbm)
for k in range(1, 8):
    p = k * S // 8
    fd.line([(p, 0), (p, S)], fill="#E8A0A0", width=2)
    fd.line([(0, p), (S, p)], fill="#E8A0A0", width=2)
img.paste(fbm, (20, FY))
MY = 520
head(22, 4 + 388, "chip n개의", line=0)
head(22, 4 + 388, "Measure 256개", line=1)
meas = crop(MEAS_SRC, MEAS_C, (S, int(S * 294 / 307)))
for off in (28, 14):
    d.rectangle([20 + off, MY + off, 20 + off + S - 1, MY + off + meas.size[1] - 1], fill="#EEE", outline="#999", width=2)
img.paste(meas, (20, MY))

# --- patch / Measure tokens
gx = 362
for r in range(8):
    for c in range(8):
        d.rectangle([gx + c * 28, FY + r * 28, gx + c * 28 + 25, FY + r * 28 + 25], fill=BLUE_F, outline=BLUE, width=2)
for r in range(16):
    for c in range(16):
        d.rectangle([gx + c * 14, MY + r * 14, gx + c * 14 + 11, MY + r * 14 + 11], fill=ORANGE_F, outline=ORANGE, width=1)
d.text((gx, FY + S + 10 + 35), "패치 토큰 64", fill=BLUE, font=reg, anchor="ls")
d.text((gx, MY + S + 10 + 35), "Measure 토큰 256", fill=ORANGE, font=reg, anchor="ls")
YI, YM = FY + S // 2, MY + S // 2          # vertical centers of the two streams
arrow((20 + 28 + S + 10, YI), (gx - 8, YI))
arrow((20 + 28 + S + 10, YM), (gx - 8, YM))


# --- single-layer encoders
def enc(y0, y1, label):
    d.rounded_rectangle([734, y0, 994, y1], radius=20, fill=GREEN_F, outline=GREEN, width=4)
    d.text((864, (y0 + y1) / 2), label, fill=GREEN, font=bold, anchor="mm", align="center", spacing=8)


enc(FY, FY + S, "이미지\nTransformer\n1층")
enc(MY, MY + S, "Measure\nTransformer\n1층")
arrow((gx + 224 + 10, YI), (730, YI))
arrow((gx + 224 + 10, YM), (730, YM))

# --- joint tokens: CLS + image + Measure; two joint blocks drawn as attention lattice
jx = 1092
cols = ["#CCCCCC"] + [BLUE_F] * 5 + [ORANGE_F] * 7
edges = [GRAY] + [BLUE] * 5 + [ORANGE] * 7
tw, tg = 38, 10
head(1034, 4, "공동 Transformer 2블록", fill=PURPLE)
rows_y = [112, 290, 468]
xs = [jx + i * (tw + tg) for i in range(len(cols))]
for r in range(2):
    for i in range(len(cols)):
        for j in (i - 3, i, i + 4):
            if 0 <= j < len(cols):
                cross = i > 0 and j > 0 and ((i < 6) != (j < 6))
                d.line([(xs[i] + tw / 2, rows_y[r] + 52), (xs[j] + tw / 2, rows_y[r + 1])],
                       fill=PURPLE if cross else "#C8C8C8", width=2 if cross else 1)
for y in rows_y:
    for i in range(len(cols)):
        d.rectangle([xs[i], y, xs[i] + tw, y + 52], fill=cols[i], outline=edges[i], width=3)

# both encoder outputs merge into one stream that enters the top (input) row of the joint Transformer
BUS = 1036
TOPC = rows_y[0] + 26
d.line([(994, YI), (BUS, YI)], fill=BLUE, width=5)
d.line([(994, YM), (BUS, YM)], fill=ORANGE, width=5)
d.line([(BUS, YM + 2), (BUS, YI)], fill=ORANGE, width=5)
d.line([(BUS, YI - 2), (BUS, TOPC)], fill="#333", width=5)
arrow((BUS - 2, TOPC), (jx - 10, TOPC), "#333")

# legend line 1: token colors (CLS / image / Measure)
LY = rows_y[2] + 52 + 12 + 35
lx = 1070                                  # clear of the merge line on the left
for name, fc, ec in (("CLS", "#CCCCCC", GRAY), ("이미지 토큰", BLUE_F, BLUE), ("Measure 토큰", ORANGE_F, ORANGE)):
    d.rectangle([lx, LY - 30, lx + 30, LY], fill=fc, outline=ec, width=3)
    d.text((lx + 40, LY), name, fill=INK, font=reg, anchor="ls")
    lx += 40 + int(d.textlength(name, font=reg)) + 28
# legend line 2: attention lines
LY2 = LY + 64
d.line([(1070, LY2 - 12), (1120, LY2 - 12)], fill=PURPLE, width=4)
d.text((1132, LY2), "교차 어텐션", fill=INK, font=reg, anchor="ls")
d.line([(1376, LY2 - 12), (1426, LY2 - 12)], fill="#B0B0B0", width=4)
d.text((1438, LY2), "그 외 어텐션", fill=INK, font=reg, anchor="ls")

# sparse expert FFN (left) and wafer-position embedding (right), one row of two blocks
EY = LY2 + 76
d.text((1034, EY), "전문가 8개 중 2개 활성", fill=INK, font=reg, anchor="ls")
for e in range(8):
    on = e in (2, 5)
    d.rectangle([1034 + e * 46, EY + 16, 1034 + e * 46 + 38, EY + 52], fill=PURPLE if on else "white", outline=PURPLE, width=3)
wx, wy, wr = 1508, EY + 12, 32
d.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], fill="#F4F4F4", outline=GRAY, width=3)
for gxi in range(-2, 3):
    for gyi in range(-2, 3):
        cxp, cyp = wx + gxi * 21, wy + gyi * 21
        if (cxp - wx) ** 2 + (cyp - wy) ** 2 <= (wr - 7) ** 2:
            hot = (gxi, gyi) in {(-1, 0), (1, -1), (0, 1)}
            d.rectangle([cxp - 8, cyp - 8, cxp + 8, cyp + 8], fill=ORANGE if hot else "white", outline="#999", width=1)
d.text((wx + wr + 12, EY - 12), "chip별 wafer", fill=INK, font=reg, anchor="ls")
d.text((wx + wr + 12, EY + 42), "위치 임베딩", fill=INK, font=reg, anchor="ls")

# --- readout
qx, pitch = 1834, 66
head(qx, 4, "불량 query 8개", fill=RED)
for i in range(8):
    cx = qx + 28 + i * pitch
    d.ellipse([cx - 24, 82, cx + 24, 130], fill="#F7DADA", outline=RED, width=3)
    d.line([(cx, 130), (cx, 196)], fill=RED, width=2)
    d.rectangle([cx - 28, 196, cx + 28, 252], outline="#999", width=2)
    pts = [(cx - 22 + t * 44 / 20, 244 - 38 / (1 + np.exp(-(t - 10) / 2.2))) for t in range(21)]
    d.line(pts, fill=RED, width=3)
d.text((qx, 252 + 10 + 35), "독립 sigmoid", fill=RED, font=reg, anchor="ls")
arrow((xs[-1] + tw + 8, rows_y[2] + 26), (qx - 6, 104), PURPLE)
arrow((qx + 290, 292), (qx + 290, 350), "#333")
d.text((qx, 395), "chip × 불량 → 임계값", fill=INK, font=bold, anchor="ls")
hit = {(0, 1), (1, 5), (1, 6), (3, 2), (4, 0)}
for r in range(5):
    for c in range(8):
        x0, y0 = qx + 4 + c * pitch, 414 + r * 54
        d.rectangle([x0, y0, x0 + 56, y0 + 44], fill=ORANGE if (r, c) in hit else "#F4F4F4", outline="#999", width=2)
d.text((qx, 414 + 4 * 54 + 44 + 14 + 35), "불량 후보", fill=ORANGE, font=bold, anchor="ls")

# ================= bottom: training and missing-input handling =================
BS = 130                                   # bottom image size
by = BOT_T + 76                            # image top
# --- pretraining: reconstruct masked parts
head(22, BOT_T, "사전학습: 가린 부분을 복원")
im1 = crop(FBM_SRC, FBM_C, (BS, BS), Image.NEAREST)
im1d = ImageDraw.Draw(im1)
rng = np.random.default_rng(3)
for m in rng.permutation(64)[:38]:  # about 60% of the 64 patches
    r, c = divmod(int(m), 8)
    im1d.rectangle([c * BS // 8, r * BS // 8, (c + 1) * BS // 8 - 1, (r + 1) * BS // 8 - 1], fill="#9A9A9A")
cyb = by + BS // 2
img.paste(im1, (22, by))
arrow((160, cyb), (214, cyb))
img.paste(crop(FBM_SRC, FBM_C, (BS, BS), Image.NEAREST), (222, by))
mw = int(BS * 200 / 150)
m2 = crop(MEAS_SRC, MEAS_C, (mw, BS))
m2d = ImageDraw.Draw(m2)
for a in (18, 61, 104, 143):
    m2d.rectangle([a, 0, a + 14, BS], fill="#9A9A9A")
img.paste(m2, (394, by))
arrow((394 + mw + 8, cyb), (394 + mw + 62, cyb))
img.paste(crop(MEAS_SRC, MEAS_C, (int(BS * 100 / 150), BS)), (394 + mw + 70, by))

# --- supervised learning: two image -> label pairs read as one sentence each
px = 862
head(px, BOT_T, "지도학습: multi-label BCE")
img.paste(crop(FBM_SRC, FBM_C, (BS, BS), Image.NEAREST), (px, by))
ry = by + 38                               # label row shared by both pairs
d.text((px + BS + 28, ry - 4), "=", fill=INK, font=bold, anchor="mm")
for k, name in enumerate(["D2", "D6"]):
    x0 = px + BS + 58 + k * 92
    d.rounded_rectangle([x0, ry - 30, x0 + 80, ry + 22], radius=10, fill="#F7DADA", outline=RED, width=3)
    d.text((x0 + 40, ry - 4), name, fill=RED, font=reg, anchor="mm")
d.text((px + BS + 58 + 86, ry + 34), "다중 불량", fill=GRAY, font=reg, anchor="mt")
qx2 = px + BS + 58 + 172 + 70
img.paste(crop(FBM_SRC, FBM_N, (BS, BS), Image.NEAREST), (qx2, by))
d.text((qx2 + BS + 28, ry - 4), "=", fill=INK, font=bold, anchor="mm")
x0 = qx2 + BS + 58
d.rounded_rectangle([x0, ry - 30, x0 + 104, ry + 22], radius=10, fill="white", outline="#999", width=3)
d.text((x0 + 52, ry - 4), "없음", fill=GRAY, font=reg, anchor="mm")
d.text((px, BOT_B - 16 - 5), "D2, D6 = 불량 번호 예시", fill="#444", font=reg, anchor="ls")

# --- missing input: skip the matching encoder
ax = 1702
head(ax, BOT_T, "입력이 없으면 해당 encoder 생략")
for i, (name, a, b) in enumerate([("이미지+Measure", 1, 1), ("이미지만", 1, 0), ("Measure만", 0, 1)]):
    y = by + 2 + i * 50
    d.rectangle([ax, y, ax + 44, y + 40], fill=BLUE_F if a else "white", outline=BLUE if a else "#BBB", width=3)
    d.rectangle([ax + 56, y, ax + 100, y + 40], fill=ORANGE_F if b else "white", outline=ORANGE if b else "#BBB", width=3)
    if not a:
        d.line([(ax, y), (ax + 44, y + 40)], fill=RED, width=4)
        d.line([(ax, y + 40), (ax + 44, y)], fill=RED, width=4)
    if not b:
        d.line([(ax + 56, y), (ax + 100, y + 40)], fill=RED, width=4)
        d.line([(ax + 56, y + 40), (ax + 100, y)], fill=RED, width=4)
    d.text((ax + 124, y + 20), name, fill=INK, font=reg, anchor="lm")
img.save(OUT)
print(OUT, img.size)
