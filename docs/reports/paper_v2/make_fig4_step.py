"""Figure 4: one investigation record split into step samples (inputs, allowed action, excluded future)."""
from pathlib import Path

from PIL import Image, ImageDraw

import figicons as ic
from figstyle import paste_card, tint_panel

OUT = Path(__file__).resolve().parent / "figures" / "fig3_step_sample.png"
TREND = "D:/project/anomaly-detection/display/test/mean_shift/ch_08500.png"
FIGS = "D:/project/unknown-contrastive/docs/paper/manager_report/figs/"
W, H = 2400, 684
OFF = 56                                   # room for the short title above the panels
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
_raw = img.paste
B, R = ic.BOLD, ic.REG
FUT_TXT, FUT_SUB = "#7A3F39", "#7E4F49"    # excluded-region text, darker than before for print contrast


def txt(x, y, s, font=R, fill="#1a1a1a", anchor="mm"):
    d.text((x, y), s, fill=fill, font=font, anchor=anchor, align="center", spacing=6)


def thumb(path, x, y, w, h, crop=None, faded=False):
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    im = im.resize((w, h), Image.LANCZOS)
    if faded:
        im = Image.blend(im, Image.new("RGB", im.size, "white"), 0.6)
    paste_card(img, im, x, y, _raw, r=12, shadow=5, width=2, edge="#C98A84" if faded else "#B8C0C8")


# cards: wider gap before card 3 (time marker + sample frame) and after it
CW = 400
xs = [67, 511, 1023, 1489, 1933]
PT, PB = 44 + OFF, 410 + OFF               # panel top / bottom
# time zones behind the cards
tint_panel(d, (xs[0] - 26, PT, xs[1] + CW + 26, PB), "#E8F1F9", edge="#BCD5EA", r=30)
tint_panel(d, (xs[2] - 18, PT, xs[2] + CW + 18, PB), "#FFFFFF", edge=ic.BLUE, r=30)
tint_panel(d, (xs[3] - 26, PT, xs[4] + CW + 26, PB), "#FBECE9", edge="#E7BDB7", r=30)
d.rounded_rectangle([xs[2] - 18, PT, xs[2] + CW + 18, PB], 30, outline=ic.BLUE, width=5)

# t=3 time marker in the gap between card 2 and card 3, drawn before the arrows so it never hides one
MX = (xs[1] + CW + 26 + xs[2] - 18) // 2
txt(MX, 41 + 35, "t=3 샘플 시점", B, ic.BLUE, "ms")
ic.dashed(d, (MX, 94), (MX, PB + 14), ic.BLUE, 4, 12, 8)

names = ["사고 DB", "FBM", "설비 이력·Trend", "문서", "Judge 검토"]
sub = ["범위 확인", "중심 집중", "같은 시점", "과거 사고", "자료 충분?"]
for k, x in enumerate(xs):
    future = k >= 3
    cur = k == 2
    fill = "white" if not future else "#F7F2F1"
    edge = ic.BLUE if not future else "#C98A84"
    d.rounded_rectangle([x, 70 + OFF, x + CW, 386 + OFF], 24, fill=fill, outline=edge, width=5 if cur else 3)
    ic.badge(d, x + 36, 104 + OFF, k + 1, ic.BLUE if not future else "#B07872", 26)
    cx = x + CW / 2
    if k == 0:
        ic.cylinder(d, cx - 40, 124 + OFF, 80, 96, ic.BLUE_F, ic.BLUE)
    elif k == 1:
        thumb(FIGS + "wafer_01_Center_fork.png", int(cx - 72), 116 + OFF, 144, 144)
    elif k == 2:
        thumb(TREND, int(cx - 98), 118 + OFF, 196, 148, (102, 50, 824, 594))   # graph area only, as in Figure 3
    elif k == 3:
        ic.doc(d, cx - 48, 120 + OFF, 96, 130, "#B07872", 5)
    else:
        ic.check_circle(d, cx, 186 + OFF, 56, "#F3E3E1", "#B07872")
    txt(cx, 300 + OFF, names[k], B, "#1a1a1a" if not future else FUT_TXT)
    txt(cx, 350 + OFF, sub[k], R, "#555" if not future else FUT_SUB)

AY = 190 + OFF
ic.arrow(d, (xs[0] + CW + 4, AY), (xs[1] - 6, AY), "#777", 5, 22)
# card 2 -> card 3: stops at the sample frame, in front of the time marker
ic.arrow(d, (xs[1] + CW + 6, AY), (xs[2] - 18 - 4, AY), "#777", 5, 22)
ic.arrow(d, (xs[2] + CW + 4, AY), (xs[3] - 6, AY), "#777", 5, 22)
ic.arrow(d, (xs[3] + CW + 4, AY), (xs[4] - 6, AY), "#777", 5, 22)


# brackets and labels
def bracket(x0, x1, y, color, label):
    d.line([(x0, y), (x1, y)], fill=color, width=6)
    d.line([(x0, y - 16), (x0, y)], fill=color, width=6)
    d.line([(x1, y - 16), (x1, y)], fill=color, width=6)
    txt((x0 + x1) / 2, y + 50, label, B, color)


BY = 452 + OFF
bracket(xs[0], xs[1] + CW, BY, ic.BLUE, "입력: 질문 · 허용 Tool · 관측 1, 2")
bracket(xs[2], xs[2] + CW, BY, ic.BLUE, "정답: 허용 행동 3")
bracket(xs[3], xs[4] + CW, BY, ic.RED, "제외: 4 이후의 결과, 최종 원인, 이후 보고서")

# note belongs to the allowed-action set: light chip joined to the "정답" label
note = "다른 타당한 경로도 허용 행동의 집합에 포함해 정답으로 인정"
nx = xs[2] + CW / 2
tw = d.textlength(note, font=R)
cy0, cy1 = BY + 98, BY + 160
d.line([(nx, BY + 76), (nx, cy0)], fill="#BCD5EA", width=4)
d.rounded_rectangle([nx - tw / 2 - 34, cy0, nx + tw / 2 + 34, cy1], 28, fill="#EEF5FB", outline="#BCD5EA", width=3)
txt(nx, (cy0 + cy1) / 2, note, R, "#33475B")
img.save(OUT)
print(OUT, img.size)
