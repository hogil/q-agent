"""Figure 5: learning and evaluation flow (Router track, QA track, split rule, code gate)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import figicons as ic
from figstyle import tint_panel

OUT = Path(__file__).resolve().parent / "figures" / "fig5_learning_flow.png"
W, H = 2400, 1176
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
B, R = ic.BOLD, ic.REG  # both 40 px
YEL, YEL_F = "#9A7B00", "#FFF3C4"
DG = "#555"
CW, GAP, X0 = 360, 50, 300
CH = 388  # card height
xs = [X0 + i * (CW + GAP) for i in range(5)]


def txt(x, y, s, font=R, fill="#1a1a1a", anchor="mm"):
    d.text((x, y), s, fill=fill, font=font, anchor=anchor, align="center", spacing=6)


def box(x, y0, y1, fill, edge, dash=False, w=4):
    if dash:
        for (a, b), (c, e) in [((x + 24, y0), (x + CW - 24, y0)), ((x + 24, y1), (x + CW - 24, y1)),
                               ((x, y0 + 24), (x, y1 - 24)), ((x + CW, y0 + 24), (x + CW, y1 - 24))]:
            ic.dashed(d, (a, b), (c, e), edge, w, 16, 10)
        d.rounded_rectangle([x + 3, y0 + 3, x + CW - 3, y1 - 3], 22, fill=fill)
        for (a, b), (c, e) in [((x + 24, y0), (x + CW - 24, y0)), ((x + 24, y1), (x + CW - 24, y1)),
                               ((x, y0 + 24), (x, y1 - 24)), ((x + CW, y0 + 24), (x + CW, y1 - 24))]:
            ic.dashed(d, (a, b), (c, e), edge, w, 16, 10)
    else:
        d.rounded_rectangle([x, y0, x + CW, y1], 24, fill=fill, outline=edge, width=w)


def loss_curve(x, y, w, h, color, tau=8.0):
    pts = [(x + i * w / 30, y + h * (0.12 + 0.76 * np.exp(-i / tau))) for i in range(31)]
    d.line(pts, fill=color, width=5)
    d.line([(x - 4, y + h + 4), (x + w + 4, y + h + 4)], fill="#999", width=3)


def base_lora(cx, cy, color):
    d.rounded_rectangle([cx - 140, cy - 38, cx + 50, cy + 38], 12, fill="#E4E6E9", outline="#8A94A0", width=3)
    d.text((cx - 45, cy), "기반 모델", fill="#444", font=R, anchor="mm")
    d.rounded_rectangle([cx + 66, cy - 28, cx + 130, cy + 28], 10, fill=color)
    d.text((cx + 98, cy), "+", fill="white", font=B, anchor="mm")


def chip(cx, cy, label, w=300, h=56):
    d.rounded_rectangle([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], 16, fill="#EEF0F3", outline="#B8C0C8", width=3)
    txt(cx, cy, label, R, "#444")


# lane panels
L1 = (6, 10, W - 6, 466)
L2 = (6, 480, W - 6, 936)
tint_panel(d, L1, "#F2F7FC", edge="#D5E4F0", r=30)
tint_panel(d, L2, "#F2F7FC", edge="#D5E4F0", r=30)
RY0, QY0 = 50, 520
RY1, QY1 = RY0 + CH, QY0 + CH
txt(150, (L1[1] + L1[3]) / 2, "Router\n트랙", B, ic.BLUE)
txt(150, (L2[1] + L2[3]) / 2, "QA\n트랙", B, ic.BLUE)

# ------------------- Router track -------------------
box(xs[0], RY0, RY1, "white", "#8A94A0")
ic.doc(d, xs[0] + 150, RY0 + 30, 60, 78, "#8A94A0", 4)
ic.doc(d, xs[0] + 170, RY0 + 44, 60, 78, "#8A94A0", 4)
txt(xs[0] + CW / 2, RY0 + 206, "질문별\nTool 순서", B)
txt(xs[0] + CW / 2, RY0 + 332, "작성한 자료", R, DG)

box(xs[1], RY0, RY1, "white", "#8A94A0")
ic.funnel(d, xs[1] + 130, RY0 + 28, 100, 100, ic.GRAY)
txt(xs[1] + CW / 2, RY0 + 200, "as-of 단계 샘플", B)
txt(xs[1] + CW / 2, RY0 + 264, "사후 정보 제외", R)
txt(xs[1] + CW / 2, RY0 + 328, "(관측, 다음 행동)", R, DG)

box(xs[2], RY0, RY1, ic.BLUE_F, ic.BLUE, w=5)
base_lora(xs[2] + CW / 2 - 6, RY0 + 72, ic.BLUE)
loss_curve(xs[2] + 90, RY0 + 134, 180, 70, ic.BLUE)
txt(xs[2] + CW / 2, RY0 + 270, "SFT", B, ic.BLUE)
txt(xs[2] + CW / 2, RY0 + 332, "Router LoRA", B, ic.BLUE)

box(xs[3], RY0, RY1, "white", ic.BLUE, dash=True)
ic.arrow(d, (xs[3] + 120, RY0 + 108), (xs[3] + 120, RY0 + 38), ic.GREEN, 6, 24)
ic.arrow(d, (xs[3] + 240, RY0 + 38), (xs[3] + 240, RY0 + 108), ic.RED, 6, 24)
txt(xs[3] + 120, RY0 + 134, "선호", R, ic.GREEN)
txt(xs[3] + 240, RY0 + 134, "비선호", R, ic.RED)
txt(xs[3] + CW / 2, RY0 + 206, "DPO → GRPO", B, ic.BLUE)
txt(xs[3] + CW / 2, RY0 + 290, "DPO는 선호\n자료 확보 시", R, DG)

box(xs[4], RY0, RY1, YEL_F, YEL, w=5)
ic.bars(d, xs[4] + 90, RY0 + 76, 180, 70, [0.35, 0.95, 0.5, 0.62, 0.8], ["#B8B8B8"] * 4 + [ic.BLUE])
txt(xs[4] + 90 + 4 * 36 + 12, RY0 + 58, "M1", B, ic.BLUE)
txt(xs[4] + CW / 2, RY0 + 192, "비교", B, YEL)
txt(xs[4] + CW / 2, RY0 + 240, "B0 · B0' · B1", R)
txt(xs[4] + CW / 2, RY0 + 288, "B2 · M1~M3", R)
txt(xs[4] + CW / 2, RY0 + 336, "Judge 고정", R, DG)

for i in range(4):
    ic.arrow(d, (xs[i] + CW + 4, (RY0 + RY1) / 2), (xs[i + 1] - 6, (RY0 + RY1) / 2), ic.BLUE if i in (1, 2) else "#444", 6, 24)

# ------------------- QA track (aligned to columns 1, 3, 5) -------------------
box(xs[0], QY0, QY1, "white", "#8A94A0")
ic.doc(d, xs[0] + 96, QY0 + 44, 60, 78, ic.PURPLE, 3)
ic.doc(d, xs[0] + 204, QY0 + 44, 60, 78, "#8A94A0", 4)
txt(xs[0] + 180, QY0 + 83, "+", B, DG)
txt(xs[0] + CW / 2, QY0 + 206, "Judge 검토 근거", B)
txt(xs[0] + CW / 2, QY0 + 262, "+ 전문가", R)
txt(xs[0] + CW / 2, QY0 + 318, "답변·보고서", R)

box(xs[2], QY0, QY1, ic.BLUE_F, ic.BLUE, w=5)
base_lora(xs[2] + CW / 2 - 6, QY0 + 72, ic.BLUE)
loss_curve(xs[2] + 90, QY0 + 134, 180, 70, "#5AA6D6", tau=13.0)
txt(xs[2] + CW / 2, QY0 + 270, "QA SFT", B, ic.BLUE)
txt(xs[2] + CW / 2, QY0 + 332, "QA LoRA", B, ic.BLUE)

box(xs[4], QY0, QY1, YEL_F, YEL, w=5)
ic.bars(d, xs[4] + 60, QY0 + 54, 120, 70, [0.4, 0.6, 0.9], ["#B8B8B8", "#B8B8B8", ic.BLUE])
ic.bars(d, xs[4] + 212, QY0 + 54, 120, 70, [0.35, 0.55, 0.8], ["#D0D0D0", "#D0D0D0", "#7FB3D8"])
txt(xs[4] + 60 + 80 + 13, QY0 + 32, "Q1", B, ic.BLUE)
txt(xs[4] + 212 + 80 + 13, QY0 + 38, "Q1", B, ic.BLUE)
txt(xs[4] + CW / 2, QY0 + 158, "비교", B, YEL)
txt(xs[4] + CW / 2, QY0 + 204, "Q0 · Q0+", R)
txt(xs[4] + CW / 2, QY0 + 248, "Q1 · Q2 · Q3", R)
txt(xs[4] + CW / 2, QY0 + 292, "(T) Tool 요약", R, DG)
txt(xs[4] + CW / 2, QY0 + 336, "(I) 이미지+요약", R, DG)

box(xs[3], QY0, QY1, ic.BLUE_F, ic.BLUE, w=5)
ic.bars(d, xs[3] + 90, QY0 + 76, 180, 70, [0.35, 0.9, 0.5, 0.75],
        ["#B8B8B8", ic.GREEN, "#B8B8B8", ic.GREEN])
ic.dashed(d, (xs[3] + 70, QY0 + 102), (xs[3] + 300, QY0 + 102), "#555", 3, 12, 8)
txt(xs[3] + CW / 2, QY0 + 206, "(DPO) → GRPO", B, ic.BLUE)
txt(xs[3] + CW / 2, QY0 + 290, "여러 답변을\n보상으로 채점", R, DG)

qy = (QY0 + QY1) / 2
ic.arrow(d, (xs[0] + CW + 4, qy), (xs[2] - 6, qy), ic.BLUE, 6, 24)
ic.arrow(d, (xs[2] + CW + 4, qy), (xs[3] - 6, qy), ic.BLUE, 6, 24)
ic.arrow(d, (xs[3] + CW + 4, qy), (xs[4] - 6, qy), ic.BLUE, 6, 24)
chip((xs[0] + CW + xs[2]) / 2, qy - 54, "같은 근거 묶음")
chip((xs[0] + CW + xs[2]) / 2, qy + 54, "같은 보고서 틀")

# ------------------- notes -------------------
NY0 = L2[3] + 18
NY1 = NY0 + 140
NM = (NY0 + NY1) / 2
for x0, x1, text in ((10, 1330, "평가 분할: 사고 단위로 나눠 누수 방지\n파생 메일·보고서·이미지와 반복 사고는 같은 분할 또는 시간 간격"),
                     (1370, 2390, "코드 게이트(범위·시점·권한)는 학습 밖\n모든 방식에 같은 조건으로 적용")):
    dash = x0 == 10
    if dash:
        for a, b, c, e in ((x0 + 20, NY0, x1 - 20, NY0), (x0 + 20, NY1, x1 - 20, NY1)):
            ic.dashed(d, (a, b), (c, e), "#8A94A0", 4, 16, 10)
        ic.dashed(d, (x0, NY0 + 20), (x0, NY1 - 20), "#8A94A0", 4, 16, 10)
        ic.dashed(d, (x1, NY0 + 20), (x1, NY1 - 20), "#8A94A0", 4, 16, 10)
        d.rounded_rectangle([x0 + 3, NY0 + 3, x1 - 3, NY1 - 3], 18, fill="#FAFAFA")
    else:
        d.rounded_rectangle([x0, NY0, x1, NY1], 20, fill=ic.GRAY_F, outline="#8A94A0", width=4)
    txt((x0 + x1) / 2, NM, text, R, "#333")

# legend
x = 20
LY = NY1 + 44
for fill, edge, label in (("#DCEBF7", ic.BLUE, "학습"), ("white", "#8A94A0", "자료"), (YEL_F, YEL, "평가 비교"), (ic.GRAY_F, "#8A94A0", "코드(학습 밖)")):
    d.rounded_rectangle([x, LY - 18, x + 36, LY + 18], 8, fill=fill, outline=edge, width=3)
    d.text((x + 50, LY), label, fill="#1a1a1a", font=R, anchor="lm")
    x += 50 + int(d.textlength(label, font=R)) + 60
img.save(OUT)
print(OUT, img.size)
