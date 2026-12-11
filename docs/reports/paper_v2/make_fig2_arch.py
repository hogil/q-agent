"""Figure 2: proposed architecture (Router, incident DB first, follow-up tools, code gate, Judge, QA, action, share screen)."""
from pathlib import Path

from PIL import Image, ImageDraw

import figicons as ic
from figstyle import paste_card, tint_panel

OUT = Path(__file__).resolve().parent / "figures" / "fig2_architecture.png"
TREND = "D:/project/anomaly-detection/display/test/mean_shift/ch_08500.png"
FIGS = "D:/project/unknown-contrastive/docs/paper/manager_report/figs/"
TREND_PLOT = (108, 55, 822, 592)  # plot area only (no axis or legend text)
TREND_SQ = (285, 55, 822, 592)  # square part of the plot: change point and anomaly cluster
W, H = 2400, 1190
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
_raw = img.paste
B, R = ic.BOLD, ic.REG  # both 40 px
DG = "#555"


def txt(x, y, s, font=R, fill="#1a1a1a", anchor="mm", spacing=6):
    d.text((x, y), s, fill=fill, font=font, anchor=anchor, align="center" if anchor[0] == "m" else "left", spacing=spacing)


def thumb(path, x, y, w, h, crop=None, r=8, shadow=4):
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    paste_card(img, im.resize((w, h), Image.LANCZOS), x, y, _raw, r=r, shadow=shadow, width=2)


def table_icon(x, y, w, h, edge=ic.GREEN):
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill="white", outline=edge, width=3)
    d.rounded_rectangle([x, y, x + w, y + 16], 8, fill=ic.GREEN_F, outline=edge, width=3)
    for k in (1, 2):
        d.line([(x + 3, y + 16 + k * (h - 16) / 3), (x + w - 3, y + 16 + k * (h - 16) / 3)], fill="#9FCDB8", width=3)
    d.line([(x + w * 0.4, y + 16), (x + w * 0.4, y + h - 3)], fill="#9FCDB8", width=3)


# ---- chip icons (cx, cy = center; about 44 px) ----
def ico_db(cx, cy):
    ic.cylinder(d, cx - 17, cy - 22, 34, 44, "white", "#555")


def ico_checklist(cx, cy):
    d.rounded_rectangle([cx - 20, cy - 24, cx + 20, cy + 24], 6, fill="white", outline="#555", width=3)
    for k in range(2):
        yy = cy - 10 + k * 20
        d.line([(cx - 14, yy), (cx - 9, yy + 5), (cx - 1, yy - 5)], fill="#555", width=3)
        d.line([(cx + 4, yy), (cx + 14, yy)], fill="#555", width=3)


def ico_scope(cx, cy):
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill="#E4E6E9", outline="#555", width=3)
    for sgn in (-1, 1):
        xe, xi = cx + sgn * 27, cx + sgn * 19
        d.line([(xi, cy - 22), (xe, cy - 22), (xe, cy + 22), (xi, cy + 22)], fill="#555", width=4)


def ico_clock(cx, cy):
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill="white", outline="#555", width=3)
    d.line([(cx, cy), (cx, cy - 14)], fill="#555", width=4)
    d.line([(cx, cy), (cx + 11, cy + 6)], fill="#555", width=4)


def ico_lock(cx, cy):
    d.arc([cx - 12, cy - 24, cx + 12, cy], 180, 360, fill="#555", width=4)
    d.line([(cx - 12, cy - 12), (cx - 12, cy - 2)], fill="#555", width=4)
    d.line([(cx + 12, cy - 12), (cx + 12, cy - 2)], fill="#555", width=4)
    d.rounded_rectangle([cx - 19, cy - 3, cx + 19, cy + 22], 6, fill="#E4E6E9", outline="#555", width=3)
    d.ellipse([cx - 4, cy + 4, cx + 4, cy + 12], fill="#555")
    d.line([(cx, cy + 10), (cx, cy + 17)], fill="#555", width=3)


def ico_eye(cx, cy):
    xs = [cx - 24 + i * 48 / 20 for i in range(21)]
    top = [(x, cy - 15 * (1 - ((x - cx) / 24) ** 2)) for x in xs]
    bot = [(x, cy + 15 * (1 - ((x - cx) / 24) ** 2)) for x in xs]
    d.line(top + bot[::-1] + [top[0]], fill="#555", width=3)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill="#555")
    d.ellipse([cx - 3, cy - 6, cx + 3, cy], fill="white")


# ---- code zone (dashed) ----
ZX0, ZY0, ZX1, ZY1 = 330, 20, 1766, 1092
tint_panel(d, (ZX0, ZY0, ZX1, ZY1), "#F8FAFC", edge="#F8FAFC", r=30)
for (a, b), (c, e) in [((ZX0 + 30, ZY0), (ZX1 - 30, ZY0)), ((ZX0 + 30, ZY1), (ZX1 - 30, ZY1)),
                       ((ZX0, ZY0 + 30), (ZX0, ZY1 - 30)), ((ZX1, ZY0 + 30), (ZX1, ZY1 - 30))]:
    ic.dashed(d, (a, b), (c, e), "#7F8B97", 4, 22, 14)
txt(360, 52, "코드가 둘러싸는 실행 범위 (Orchestrator · Adapter)", B, DG, "lm")

CY = 534  # main flow center line

# ---- inputs ----
for y0, label, kind in ((375, "사용자 질문", "bubble"), (545, "사고 메일", "mail")):
    ic.card(d, (20, y0, 290, y0 + 140), "white", "#8A94A0", 20, 3)
    if kind == "bubble":
        ic.bubble(d, 123, y0 + 14, 64, 46)
    else:
        ic.envelope(d, 123, y0 + 18, 64, 46)
    txt(155, y0 + 104, label, R, "#1a1a1a")
ic.arrow(d, (294, 447), (348, 489), "#333", 5, 24)
ic.arrow(d, (294, 617), (348, 573), "#333", 5, 24)

# ---- 1 Router ----
RX0, RX1 = 352, 642
RCX = (RX0 + RX1) // 2
ic.card(d, (RX0, 395, RX1, 665), ic.BLUE_F, ic.BLUE, 24, 4)
ic.sparkle(d, RCX, 455, 34, ic.BLUE)
txt(RCX, 538, "Router LLM", B, ic.BLUE)
ic.lora_badge(d, RCX - 60, 586)
txt(RCX, 735, "다음 Tool\n인자 선택", R, ic.BLUE)
ic.badge(d, RX0 + 14, 408, 1, ic.BLUE)

# ---- 2 incident DB first ----
DX0, DX1 = 678, 868
DCX = (DX0 + DX1) // 2
ic.card(d, (DX0, 424, DX1, 644), ic.GREEN_F, ic.GREEN, 22, 4)
ic.cylinder(d, DCX - 25, 448, 50, 64, "white", ic.GREEN)
txt(DCX, 546, "사고 DB", B, ic.GREEN)
txt(DCX, 600, "첫 Tool", R, "#333")
ic.badge(d, DX0 + 12, 436, 2, ic.GREEN)

# ---- 3 follow-up tools ----
PX0, PX1, PY0, PY1 = 904, 1334, 196, 872
tint_panel(d, (PX0, PY0, PX1, PY1), "#EAF6EF", edge="#BFE0D1", r=24)
txt((PX0 + PX1) // 2, 230, "후속 Tool", B, ic.GREEN)
rows = [("DB 조회", "(MES·설비 이력)"), ("Trend 이상 탐지", None), ("Known·Unknown", "불량 (FBM)"), ("유사 이미지 검색", None), ("문서 검색", None)]
RH, PITCH = 112, 122
for i, (l1, l2) in enumerate(rows):
    y = 260 + i * PITCH
    d.rounded_rectangle([PX0 + 10, y, PX1 - 10, y + RH], 16, fill="white", outline="#9FCDB8", width=3)
    ix, cy = PX0 + 22, y + RH // 2
    if i == 0:
        table_icon(ix + 2, cy - 22, 54, 44)
    elif i == 1:
        thumb(TREND, ix, cy - 29, 58, 58, TREND_SQ)
    elif i == 2:
        thumb(FIGS + "wafer_01_Center_fork.png", ix, cy - 29, 58, 58)
    elif i == 3:
        thumb(FIGS + "wafer_02_EdgeTop_scratch.png", ix - 2, cy - 19, 38, 38)
        thumb(FIGS + "wafer_06_RingDots.png", ix + 22, cy - 19, 38, 38)
    else:
        ic.doc(d, ix + 6, cy - 28, 46, 56, ic.GREEN, 3)
    tx = PX0 + 92
    if l2:
        txt(tx, cy - 24, l1, R, "#1a1a1a", "lm")
        txt(tx, cy + 24, l2, R, DG, "lm")
    else:
        txt(tx, cy, l1, R, "#1a1a1a", "lm")
ic.badge(d, PX0 + 14, PY0 + 12, 3, ic.GREEN)

# ---- 4 gate ----
GX0, GX1 = 1370, 1526
GCX = (GX0 + GX1) // 2
ic.card(d, (GX0, 414, GX1, 654), ic.GRAY_F, "#666", 22, 4)
ic.shield(d, GCX, 474, 38)
txt(GCX, 568, "코드\n게이트", B, "#444")
ic.badge(d, GX0 + 12, 426, 4, "#666")

# ---- 5 judge ----
JX0, JX1 = 1562, 1732
JCX = (JX0 + JX1) // 2
ic.card(d, (JX0, 398, JX1, 674), ic.PURPLE_F, ic.PURPLE, 22, 4)
ic.check_circle(d, JCX, 456, 32)
txt(JCX, 542, "Judge\nLLM", B, ic.PURPLE)
txt(JCX, 630, "비학습", R, ic.PURPLE)
ic.badge(d, JX0 + 12, 410, 5, ic.PURPLE)

# ---- loop-back for missing evidence ----
ic.dashed(d, (JCX, 394), (JCX, 116), "#666", 5)
ic.dashed(d, (JCX, 116), (RCX, 116), "#666", 5)
ic.arrow(d, (RCX, 116), (RCX, 390), "#666", 5, 26)
txt((RCX + JCX) // 2, 160, "근거 부족: 같은 Router로 재조회", R, DG)

# ---- code-enforced conditions (6 icon chips) ----
chips = [(ico_db, "사고 DB 우선"), (ico_checklist, "허용 Tool"), (ico_scope, "사고·Lot 범위"),
         (ico_clock, "기준시점"), (ico_lock, "권한"), (ico_eye, "읽기 전용")]
CHW, CHH, CGAP = 360, 68, 14
lab_w = int(d.textlength("코드 강제", font=B))
total = lab_w + 30 + 3 * CHW + 2 * CGAP
sx = (ZX0 + ZX1) // 2 - total // 2
gx = sx + lab_w + 30
CHY0 = 918
txt(sx, CHY0 + CHH + CGAP // 2, "코드 강제", B, DG, "lm")
for k, (fn, label) in enumerate(chips):
    cx0 = gx + (k % 3) * (CHW + CGAP)
    cy0 = CHY0 + (k // 3) * (CHH + CGAP)
    d.rounded_rectangle([cx0, cy0, cx0 + CHW, cy0 + CHH], 18, fill="white", outline="#8A94A0", width=3)
    fn(cx0 + 40, cy0 + CHH // 2)
    txt(cx0 + 88, cy0 + CHH // 2, label, R, "#1a1a1a", "lm")

# ---- flow arrows ----
ic.arrow(d, (RX1 + 4, CY), (DX0 - 4, CY), ic.BLUE, 6, 26)
ic.arrow(d, (DX1 + 4, CY), (PX0 - 4, CY), "#333", 6, 24)
ic.arrow(d, (PX1 + 4, CY), (GX0 - 4, CY), "#333", 6, 24)
ic.arrow(d, (GX1 + 4, CY), (JX0 - 4, CY), "#333", 6, 24)

# ---- right column ----
CX0, CX1 = 1836, 2390
CCX = (CX0 + CX1) // 2
ic.arrow(d, (JX1 + 4, 500), (CX0 - 4, 300), "#333", 6, 26)

# 6 QA
ic.card(d, (CX0, 190, CX1, 380), ic.BLUE_F, ic.BLUE, 24, 4)
ic.sparkle(d, CX0 + 84, 285, 34, ic.BLUE)
txt(CCX + 38, 228, "QA LLM", B, ic.BLUE)
txt(CCX + 38, 278, "판정·답변·보고서", R, "#1a1a1a")
ic.lora_badge(d, CCX + 38 - 60, 316)
ic.badge(d, CX0 + 12, 202, 6, ic.BLUE)
ic.arrow(d, (CCX, 384), (CCX, 424), "#333", 5, 22)

# 7 follow-up action
ic.card(d, (CX0, 428, CX1, 768), ic.ORANGE_F, ic.ORANGE, 24, 4)
txt(CCX, 464, "후속 조치 제안", B, ic.ORANGE)
d.rounded_rectangle([CX0 + 26, 498, CX1 - 26, 556], 24, fill="white", outline=ic.RED, width=3)
txt(CCX, 527, "엔지니어 승인 후 실행", R, ic.RED)
hx = CCX - 250
ic.stop_sign(d, hx + 24, 612, 24)
ic.down_tri(d, hx + 84, 612, 24)
txt(hx + 122, 612, "HOLD · 설비 DOWN", R, "#1a1a1a", "lm")
txt(CCX, 698, "진행 방지 · 판정 보류\n후속 계측", R, "#1a1a1a")
ic.badge(d, CX0 + 12, 440, 7, ic.ORANGE)
ic.arrow(d, (CCX, 772), (CCX, 810), "#333", 5, 20)

# ---- share screen wireframe ----
SY0, SY1 = 812, 1172
d.rounded_rectangle([CX0, SY0, CX1, SY1], 22, fill="white", outline="#8A94A0", width=4)
d.rounded_rectangle([CX0, SY0, CX1, SY0 + 54], 22, fill="#E9EDF1", outline="#8A94A0", width=4)
d.rectangle([CX0 + 2, SY0 + 32, CX1 - 2, SY0 + 54], fill="#E9EDF1")
for k in range(3):
    d.ellipse([CX0 + 22 + k * 30, SY0 + 20, CX0 + 40 + k * 30, SY0 + 38], fill=["#E57373", "#F2C94C", "#81C784"][k])
txt(CCX + 40, SY0 + 28, "공유 화면", B, "#444")
thumb(TREND, CX0 + 22, SY0 + 72, 144, 108, TREND_PLOT)
thumb(FIGS + "wafer_01_Center_fork.png", CX0 + 184, SY0 + 72, 108, 108)
d.rounded_rectangle([CX0 + 312, SY0 + 72, CX1 - 22, SY0 + 180], 14, fill=ic.BLUE_F, outline=ic.BLUE, width=3)
for k in range(3):
    d.line([(CX0 + 330, SY0 + 98 + k * 28), (CX1 - 40 - k * 26, SY0 + 98 + k * 28)], fill=ic.BLUE, width=5)
cells = [CX0 + 22 + 85 + 170 * k for k in range(3)]
ic.doc(d, cells[0] - 22, SY0 + 220, 44, 52, "#8A94A0", 3)
txt(cells[0], SY0 + 318, "문서", R, DG)
ic.bubble(d, cells[1] - 32, SY0 + 224, 64, 40)
txt(cells[1], SY0 + 318, "메신저", R, DG)
ic.check_circle(d, cells[2], SY0 + 246, 24, ic.ORANGE_F, ic.ORANGE)
txt(cells[2], SY0 + 318, "승인", R, DG)

# ---- legend ----
x = 20
LY = 1146
for fill, edge, label in ((ic.BLUE_F, ic.BLUE, "학습 대상(LoRA)"), (ic.PURPLE_F, ic.PURPLE, "비학습 LLM"), (ic.GREEN_F, ic.GREEN, "기존 모델·조회 Tool"),
                          (ic.GRAY_F, "#666", "코드"), (ic.ORANGE_F, ic.ORANGE, "조치 제안")):
    d.rounded_rectangle([x, LY - 18, x + 36, LY + 18], 8, fill=fill, outline=edge, width=3)
    d.text((x + 50, LY), label, fill="#1a1a1a", font=R, anchor="lm")
    x += 50 + int(d.textlength(label, font=R)) + 50
img.save(OUT)
print(OUT, img.size)
