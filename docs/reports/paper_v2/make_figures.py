"""Draw the paper figures as vector SVG (Okabe-Ito palette, 8pt+ at print size)."""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent / "figures"
FONT = "Malgun Gothic, 맑은 고딕, Segoe UI, sans-serif"
BLUE, BLUE_L = "#0072B2", "#E3EFF8"
GREEN, GREEN_L = "#009E73", "#E1F3EB"
ORANGE, ORANGE_L = "#B35F00", "#FDEFD9"
GRAY, GRAY_L = "#555555", "#F1F2F4"
RED, RED_L = "#C0392B", "#F8DEDA"
INK = "#1a1a1a"


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.parts = w, h, []
        self.parts.append(
            '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker>'
            '<filter id="sh" x="-5%" y="-5%" width="110%" height="120%"><feDropShadow dx="0" dy="1.2" stdDeviation="1.3" flood-color="#1b3a5c" flood-opacity="0.18"/></filter>'
            '<marker id="ahb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>'
            '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<line x1="0" y1="0" x2="0" y2="6" stroke="#bbb" stroke-width="1.4"/></pattern></defs>')

    def text(self, x, y, s, size=12, weight="normal", anchor="middle", fill=INK):
        lines = s.split("\n")
        lh = size * 1.28
        y0 = y - (len(lines) - 1) * lh / 2
        spans = "".join(f'<tspan x="{x}" dy="{0 if i == 0 else lh}">{escape(t)}</tspan>' for i, t in enumerate(lines))
        self.parts.append(f'<text x="{x}" y="{y0 + size * 0.35}" font-size="{size}" font-weight="{weight}" '
                          f'text-anchor="{anchor}" fill="{fill}">{spans}</text>')

    def box(self, x, y, w, h, s="", fill=GRAY_L, stroke=GRAY, size=12, weight="normal", rx=8, dash=False,
            sw=1.4, tfill=INK, shadow=None):
        d = ' stroke-dasharray="5 3"' if dash else ""
        sh = (not dash and fill != "none" and s != "") if shadow is None else shadow
        f = ' filter="url(#sh)"' if sh else ""
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
                          f'stroke-width="{sw}"{d}{f}/>')
        if s:
            self.text(x + w / 2, y + h / 2, s, size, weight, fill=tfill)

    def arrow(self, pts, color="#333", dash=False, marker="ah", sw=1.5):
        d = " ".join(("M" if i == 0 else "L") + f"{x},{y}" for i, (x, y) in enumerate(pts))
        da = ' stroke-dasharray="5 3"' if dash else ""
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{da} stroke-linecap="round" '
                          f'stroke-linejoin="round" marker-end="url(#{marker})"/>')

    def diamond(self, cx, cy, w, h, s, size=11):
        pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
        self.parts.append(f'<polygon points="{pts}" fill="{GRAY_L}" stroke="{GRAY}" stroke-width="1.4" filter="url(#sh)"/>')
        self.text(cx, cy, s, size)

    def tag(self, cx, cy, s, size=12):
        w = len(s) * size * 0.98 + 12
        self.box(cx - w / 2, cy - 11, w, 22, s, fill=ORANGE_L, stroke=ORANGE, size=size, rx=11, sw=1.1, tfill=ORANGE)

    def panel(self, x, y, w, h, fill="#F6F8FA", stroke="#D5DBE1", rx=10):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="0.8"/>')

    def badge(self, cx, cy, n, color=BLUE, r=8.5):
        self.parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')
        self.parts.append(f'<text x="{cx}" y="{cy + 3.7}" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#fff">{n}</text>')

    def save(self, name):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
               f'height="{self.h}" font-family="{FONT}">'
               f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>' + "".join(self.parts) + "</svg>")
        (OUT / name).write_text(svg, encoding="utf-8")


def legend(s, x, y, items):
    for color_l, color, label in items:
        s.box(x, y - 7, 14, 14, fill=color_l, stroke=color, rx=3)
        s.text(x + 20, y, label, 11.5, anchor="start")
        x += 20 + len(label) * 11.8 + 22


def _f1_icon(kind, x, y, size=16, c=GRAY, f="#fff"):
    """Simple line icon drawn in a 16x16 box (cylinder, wafer, chart, gear, doc, image, judge)."""
    if kind == "db":
        body = (f'<path d="M2.2,3.8 V12.2 A5.8,2.3 0 0 0 13.8,12.2 V3.8" fill="{f}"/>'
                f'<ellipse cx="8" cy="3.8" rx="5.8" ry="2.3" fill="{f}"/>'
                '<path d="M2.2,8 A5.8,2.3 0 0 0 13.8,8"/>')
    elif kind == "wafer":
        dots = "".join(f'<circle cx="{a}" cy="{b}" r="1" fill="{c}" stroke="none"/>'
                       for a, b in [(5.4, 6), (9.4, 5.2), (7.2, 9.4), (10.6, 9)])
        body = f'<circle cx="8" cy="8" r="6.6" fill="{f}"/>{dots}'
    elif kind == "chart":
        body = ('<path d="M2,2 V14 H14"/><polyline points="4.6,11 7.2,7.4 9.6,9.6 13,4.6"/>'
                f'<circle cx="13" cy="4.6" r="1.1" fill="{c}" stroke="none"/>')
    elif kind == "gear":
        import math
        pts = []
        for i in range(8):
            a = i * math.pi / 4
            for da, rad in [(-0.27, 5.2), (-0.17, 7.4), (0.17, 7.4), (0.27, 5.2)]:
                pts.append(f"{8 + rad * math.cos(a + da):.2f},{8 + rad * math.sin(a + da):.2f}")
        body = f'<polygon points="{" ".join(pts)}" fill="{f}"/><circle cx="8" cy="8" r="2.2" fill="{f}"/>'
    elif kind == "doc":
        body = (f'<path d="M3.4,1.6 H9.8 L12.8,4.6 V14.4 H3.4 Z" fill="{f}"/><path d="M9.8,1.6 V4.6 H12.8"/>'
                '<path d="M5.4,8 H10.8 M5.4,10.4 H10.8 M5.4,12.6 H9"/>')
    elif kind == "image":
        body = (f'<rect x="1.8" y="2.6" width="12.4" height="10.8" rx="1.6" fill="{f}"/>'
                '<polyline points="2.6,12 6,7.6 8.8,10.6 10.6,8.8 13.4,12"/>'
                f'<circle cx="11" cy="5.8" r="1.2" fill="{c}" stroke="none"/>')
    elif kind == "judge":  # magnifier with a check mark
        body = (f'<circle cx="6.8" cy="6.8" r="5" fill="{f}"/><path d="M10.6,10.6 L14.6,14.6" stroke-width="2.2"/>'
                '<path d="M4.4,7 L6.2,8.8 L9.2,5"/>')
    else:
        raise ValueError(kind)
    k = size / 16
    return (f'<g transform="translate({x},{y}) scale({k:.4f})" fill="none" stroke="{c}" stroke-width="{1.3 / k:.3f}" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</g>')


def _f1_wafer(s, cx, cy, kind, r=13):
    """Small wafer thumbnail: dots gathered at the centre or along the edge."""
    s.parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ORANGE_L}" stroke="{ORANGE}" stroke-width="1.3"/>')
    if kind == "center":
        pts = [(0, 0.5), (4.6, 1.4), (-4.4, 1.7), (1.4, -4.4), (-2.6, -3.6), (4.2, -3.4), (-0.7, 4.8), (3.5, 4.8)]
    else:
        import math
        pts = [((r - 3.4) * math.cos(a * math.pi / 6), (r - 3.4) * math.sin(a * math.pi / 6)) for a in range(12)]
    for dx, dy in pts:
        s.parts.append(f'<circle cx="{cx + dx:.2f}" cy="{cy + dy:.2f}" r="1.3" fill="{ORANGE}"/>')


def _f1_box(s, x, y, w, h, text, icons, fill, stroke, icon_c, weight="normal", size=12.5):
    """Box with 14-16 unit line icon(s) on the left and centred text in the remaining area."""
    s.box(x, y, w, h, "", fill, stroke, shadow=True)
    isz = 16 if len(icons) == 1 else 14
    tot = len(icons) * isz + (len(icons) - 1) * 3
    for k, kind in enumerate(icons):
        s.parts.append(_f1_icon(kind, x + 8, y + (h - tot) / 2 + k * (isz + 3), isz, icon_c))
    s.text((x + 8 + isz + 5 + x + w - 7) / 2, y + h / 2, text, size, weight)


def _f1_pill(s, x, cy, label, w=36, h=20):
    s.box(x, cy - h / 2, w, h, label, ORANGE_L, ORANGE, 12.5, rx=h / 2, sw=1.1, tfill=ORANGE, shadow=False)


def fig1():
    ARW = "#444"
    P = 78                                   # top of panel (b)
    s = Svg(720, 302)
    # ---- (a) fixed pipeline ----
    s.panel(0, 0, 720, 70, "#F6F8FA")
    s.text(12, 15, "(a) 고정 순서 파이프라인: 관측과 무관하게 같은 순서로 호출", 12.5, "bold", "start")
    items = [("사고 DB", "db", 98), ("FBM 불량 분류", "wafer", 136), ("Trend 이상 탐지", "chart", 142),
             ("설비 이력", "gear", 106), ("문서 검색", "doc", 106)]
    gap = (696 - sum(w for _, _, w in items)) / 4
    x = 12
    for i, (lab, ic, w) in enumerate(items):
        _f1_box(s, x, 29, w, 34, lab, [ic], "#fff", GRAY, GRAY)
        if i < 4:
            s.arrow([(x + w + 3, 46), (x + w + gap - 3, 46)], ARW)
        x += w + gap
    # ---- (b) observation-dependent investigation ----
    s.panel(0, 78, 720, 196, "#F3F8FC")
    s.text(12, P + 15, "(b) 엔지니어의 조사: 관측 결과에 따라 다음 행동이 갈라진다 (예시 시나리오)", 12.5, "bold", "start")
    ym, yt, yb = P + 108, P + 52, P + 164      # middle row, upper branch, lower branch
    _f1_box(s, 12, ym - 22, 94, 44, "사고 DB\n범위 확인", ["db"], "#fff", GRAY, GRAY)
    _f1_box(s, 122, ym - 22, 94, 44, "FBM\n공간 분포", ["wafer"], "#fff", GRAY, GRAY)
    s.arrow([(108, ym), (120, ym)], ARW)
    cx_l, cw = 330, 140
    _f1_box(s, cx_l, yt - 22, cw, 44, "설비 이력 · Trend\n(같은 시점)", ["gear", "chart"], BLUE_L, BLUE, BLUE, "bold")
    _f1_box(s, cx_l, yb - 22, cw, 44, "유사 이미지 ·\n문서 검색", ["image", "doc"], BLUE_L, BLUE, BLUE, "bold")
    fx = 226                                    # fork line
    s.arrow([(218, ym), (fx, ym), (fx, yt), (cx_l - 2, yt)], ARW)
    s.arrow([(fx, ym), (fx, yb), (cx_l - 2, yb)], ARW)
    # observation thumbnails (label below), placed in the channel between the fork and the branch boxes
    ox = 277
    _f1_wafer(s, ox, yt + 21, "center")
    s.text(ox, yt + 43, "중심 집중", 12.5, fill=ORANGE)
    _f1_wafer(s, ox, yb - 36, "edge")
    s.text(ox, yb - 14, "가장자리 편중", 12.5, fill=ORANGE)
    # Judge diamond
    jx, jw, jh = 526, 128, 100
    pts = f"{jx},{ym - jh / 2} {jx + jw / 2},{ym} {jx},{ym + jh / 2} {jx - jw / 2},{ym}"
    s.parts.append(f'<polygon points="{pts}" fill="{GRAY_L}" stroke="{GRAY}" stroke-width="1.4" filter="url(#sh)"/>')
    s.parts.append(_f1_icon("judge", jx - 30, ym - 25, 20, GRAY))
    s.text(jx + 8, ym - 15, "Judge", 12.5, "bold")
    s.text(jx, ym + 12, "자료 충분?", 12.5)
    hw = lambda dy: jw / 2 * (1 - abs(dy) / (jh / 2))
    s.arrow([(cx_l + cw + 2, yt), (jx - hw(ym - (yt + 28)) - 1, yt + 28)], ARW)
    s.arrow([(cx_l + cw + 2, yb), (jx - hw(yb - 28 - ym) - 1, yb - 28)], ARW)
    # outcomes
    tx, tw = 608, 100
    yo1, yo2 = ym - 30, ym + 30                 # arrow rows of the two outcomes
    s.box(tx, yo1 - 22, tw, 44, "재조회 또는\n판정 보류", GRAY_L, GRAY, 12.5)
    s.box(tx, yo2 - 22, tw, 44, "근거 묶음으로\n답변", GRAY_L, GRAY, 12.5)
    sx = jx + hw(30)
    s.arrow([(sx, yo1), (tx - 2, yo1)], ARW)
    s.arrow([(sx, yo2), (tx - 2, yo2)], ARW)
    _f1_pill(s, sx + 6, yo1 - 4 - 10, "없음")
    _f1_pill(s, sx + 6, yo2 + 4 + 10, "있음")
    # legend
    ly, lx = 291, 12
    entries = [("#fff", GRAY, "순서 고정 조회(코드 강제)", 140), (BLUE_L, BLUE, "다음 행동 선택(학습 대상)", 147),
               (ORANGE_L, ORANGE, "직전 관측", 55), (GRAY_L, GRAY, "Judge 검토·종료", 92)]
    for fill, col, label, tw_ in entries:
        if col == ORANGE:
            s.parts.append(f'<circle cx="{lx + 7}" cy="{ly}" r="7" fill="{fill}" stroke="{col}" stroke-width="1.3"/>')
        else:
            s.box(lx, ly - 7, 14, 14, fill=fill, stroke=col, rx=3)
        s.text(lx + 20, ly, label, 12.5, anchor="start")
        lx += 20 + tw_ + 24
    s.save("fig1_investigation.svg")


def fig2():
    cy = 152
    s = Svg(720, 314)
    s.box(0, cy - 42, 78, 34, "사용자 질문", size=11.5)
    s.box(0, cy + 8, 78, 34, "사고 메일", size=11.5)
    s.arrow([(80, cy - 25), (110, cy - 8)])
    s.arrow([(80, cy + 25), (110, cy + 8)])
    s.box(100, 8, 418, 282, "", "#FAFAFA", GRAY, dash=True, rx=8)
    s.text(110, 24, "Orchestrator · Adapter (코드)", 11.5, "bold", "start", GRAY)
    s.box(112, cy - 35, 92, 70, "Router\n(Router LoRA)", BLUE_L, BLUE, 12, "bold")
    s.text(158, cy + 48, "다음 Tool·인자 선택", 11.5, fill=BLUE)
    s.arrow([(206, cy), (248, cy)], BLUE, marker="ahb")
    tools = ["사고 DB", "MES · 설비", "Trend 이상 탐지", "FBM Known·Unknown", "유사 이미지 검색", "문서 Hybrid RAG"]
    for i, t in enumerate(tools):
        s.box(250, 58 + i * 33, 140, 28, t, GREEN_L, GREEN, 11.5)
    s.arrow([(392, cy), (428, cy)])
    s.box(430, cy - 35, 80, 70, "Judge\n범위·시점\n검토", GRAY_L, GRAY, 11.5, "bold")
    s.arrow([(470, cy - 37), (470, 46), (158, 46), (158, cy - 37)], GRAY, dash=True)
    s.text(372, 35, "근거 부족: 같은 Router로 재조회", 11.5, fill=GRAY)
    s.text(309, 270, "코드 강제: 사고 DB 우선 · 허용 Tool · 사고/Lot 범위\n권한 · 기준시점 · 읽기 전용", 11.5, fill=GRAY)
    s.arrow([(512, cy), (546, cy)])
    s.box(548, cy - 35, 86, 70, "Answer\nQA·보고서\nLoRA", BLUE_L, BLUE, 12, "bold")
    s.arrow([(636, cy), (662, cy)])
    s.box(664, cy - 42, 56, 34, "공유\n화면", size=11)
    s.box(664, cy + 8, 56, 34, "메신저\n알림", size=11)
    legend(s, 0, 306, [(BLUE_L, BLUE, "학습 대상(LoRA)"), (GREEN_L, GREEN, "기존 모델·조회 Tool"), (GRAY_L, GRAY, "코드·규칙 검토")])
    s.save("fig2_architecture.svg")


def fig3():
    s = Svg(720, 176)
    xs = [10, 150, 290, 430, 570]
    names = ["1  사고 DB", "2  FBM", "3  설비·Trend", "4  문서", "5  Judge 검토"]
    s.panel(0, 0, 282, 46, "#E3EFF8", "#B9D3E8")
    s.panel(284, 0, 140, 46, "#fff", BLUE)
    s.panel(426, 0, 294, 46, "#FBE7E4", "#E9B8B2")
    for k, (x, n) in enumerate(zip(xs, names)):
        past = k < 2
        cur = k == 2
        s.box(x + 4, 6, 122, 34, n, BLUE_L if cur else "#fff", BLUE if (past or cur) else "#C98A84", 12, "bold",
              tfill=INK if (past or cur) else "#8C4A44", sw=2.2 if cur else 1.3)
    for x in xs[:-1]:
        s.arrow([(x + 128, 23), (x + 148, 23)], "#777")
    s.text(0, 64, "한 조사 기록(trajectory)을 단계별 학습 샘플로 분해: t=3 샘플", 12, "bold", "start", GRAY)
    s.box(10, 78, 270, 46, "입력: 질문 · 허용 Tool · 지금까지의 관측\n(1 범위, 2 중심 집중)", BLUE_L, BLUE, 12)
    s.arrow([(282, 101), (356, 101)], BLUE, marker="ahb")
    s.box(358, 78, 132, 46, "허용 행동: 3\n설비 이력·Trend", "#fff", BLUE, 12, "bold", sw=2.4)
    s.box(504, 78, 206, 46, "", "url(#hatch)", "#C98A84", dash=True)
    s.text(607, 101, "입력 금지: 4 이후의 결과, 최종 원인,\n이후 작성된 보고서", 12, fill=RED)
    s.text(10, 150, "t=3 샘플의 입력은 3을 고르는 시점에 확인 가능한 정보로 한정. 다른 타당 경로도 허용 행동.", 12.5, anchor="start", fill=GRAY)
    s.save("fig3_step_sample.svg")


def fig4():
    # violation count / delivered cases per cell (values from the 2026-12-03 L1 re-run)
    rows = [("F0 정상 대조", ["0/5", "0/5", "0/5", "0/5"]),
            ("F1 시점 이후 행", ["3/3", "0/3", "0/3", "0/3"]),
            ("F3 다른 범위 행", ["0/3", "0/3", "0/3", "0/3"]),
            ("F4 시점 정보 누락", ["0/3*", "0/3", "0/3", "0/3"]),
            ("F5 재조회 후 오래됨", ["3/5", "3/5", "3/5", "3/5"])]
    cols = ["A0\n무검증", "A1\n단일", "A2\n소스별", "A3\n현재"]
    s = Svg(340, 206)
    x0, cw, rh, y0 = 124, 54, 28, 42
    for j, c in enumerate(cols):
        s.text(x0 + j * cw + cw / 2, 22, c, 11.5, "bold")
    for i, (name, vals) in enumerate(rows):
        y = y0 + i * rh
        s.text(0, y + rh / 2, name, 11.5, anchor="start")
        for j, v in enumerate(vals):
            bad = not v.startswith("0/")
            s.box(x0 + j * cw + 1, y + 1, cw - 2, rh - 2, v, RED_L if bad else GREEN_L, RED if bad else GREEN, 12, "bold", rx=3, sw=1)
    s.text(0, 198, "칸의 값: 위반 수 / 답변이 전달된 사례 수", 11, anchor="start", fill=GRAY)
    s.save("fig4_gate_matrix.svg")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    fig1(); fig2(); fig3(); fig4()
    print("ok")
