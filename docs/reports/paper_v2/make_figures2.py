"""Figure 2 (system), Figure 5 (learning/evaluation flow) and Figure 6 (future multimodal model)."""
from make_figures import (BLUE, BLUE_L, GRAY, GRAY_L, GREEN, GREEN_L, ORANGE, ORANGE_L, Svg)

PURPLE, PURPLE_L = "#8B4F9E", "#EEE3F4"
YEL, YEL_L = "#9A7B00", "#FFF3C4"


def legend2(s, x, y, items):
    for color_l, color, label in items:
        s.box(x, y - 7, 14, 14, fill=color_l, stroke=color, rx=3)
        s.text(x + 20, y, label, 12, anchor="start")
        x += 20 + len(label) * 12.2 + 20


def fig2_full():
    cy = 150
    s = Svg(720, 376)
    s.box(0, cy - 42, 80, 34, "사용자 질문", size=12)
    s.box(0, cy + 8, 80, 34, "사고 메일", size=12)
    s.arrow([(82, cy - 25), (110, cy - 8)])
    s.arrow([(82, cy + 25), (110, cy + 8)])
    s.box(100, 8, 428, 284, "", "#F8FAFC", GRAY, dash=True, rx=10)
    s.text(110, 24, "코드가 둘러싸는 실행 범위 (Orchestrator · Adapter)", 12, "bold", "start", GRAY)
    s.box(112, cy - 35, 92, 70, "Router LLM\n(Router LoRA)", BLUE_L, BLUE, 12, "bold")
    s.text(158, cy + 49, "다음 Tool·인자 선택", 12, fill=BLUE)
    s.arrow([(206, cy), (242, cy)], BLUE, marker="ahb")
    s.badge(114, cy - 35, 1, BLUE)
    s.badge(231, 60, 2, GREEN)
    s.badge(394, cy - 35, 3, GRAY)
    s.badge(470, cy - 35, 4, PURPLE)
    s.badge(554, cy - 35, 5, BLUE)
    s.badge(554, 206, 6, ORANGE)
    s.panel(237, 54, 144, 206, "#EEF8F3", "#BFE0D1")
    tools = ["사고 DB (첫 Tool)", "MES · 설비 로그", "Trend 이상 탐지", "FBM Known·Unknown", "유사 이미지 검색", "문서 Hybrid RAG"]
    for i, t in enumerate(tools):
        s.box(244, 58 + i * 33, 128, 28, t, GREEN_L, GREEN, 11.5)
    s.arrow([(374, cy), (390, cy)])
    s.box(392, cy - 35, 58, 70, "코드\n게이트", GRAY_L, GRAY, 12, "bold")
    s.arrow([(452, cy), (466, cy)])
    s.box(468, cy - 35, 56, 70, "Judge\nLLM\n(미학습)", PURPLE_L, PURPLE, 12, "bold")
    s.arrow([(496, cy - 37), (496, 51), (158, 51), (158, cy - 37)], GRAY, dash=True)
    s.text(330, 41, "근거 부족: 같은 Router로 재조회", 12, fill=GRAY)
    s.text(314, 268, "코드 강제: 사고 DB 우선 · 허용 Tool · 사고/Lot 범위 · 기준시점\n권한(시험용 actor·scope만 구현) · 읽기 전용", 12, fill=GRAY)
    s.arrow([(526, cy), (550, cy)])
    s.box(552, cy - 35, 100, 70, "QA LLM\n(QA LoRA)\n판정·답변·보고서", BLUE_L, BLUE, 11.5, "bold")
    s.arrow([(602, cy + 37), (602, 204)])
    s.box(552, 206, 168, 84, "후속 조치 제안\n(엔지니어 승인 후 실행)\nHOLD · 설비 DOWN\n진행 방지 · 보류 · 계측", ORANGE_L, ORANGE, 11.5, "bold")
    s.arrow([(636, 292), (636, 308)])
    s.box(552, 310, 168, 32, "공유 화면 · 메신저 요약", size=12)
    legend2(s, 0, 364, [(BLUE_L, BLUE, "학습 대상(LoRA)"), (PURPLE_L, PURPLE, "미학습 LLM"), (GREEN_L, GREEN, "기존 모델·조회 Tool"),
                        (GRAY_L, GRAY, "코드"), (ORANGE_L, ORANGE, "조치 제안")])
    s.save("fig2_architecture.svg")


def fig_flow():
    s = Svg(720, 292)
    s.text(0, 11, "모든 단계는 설계이며 수행 전이다", 12, "bold", "start", GRAY)
    s.panel(66, 26, 654, 72, "#F3F8FC", "#D5E4F0")
    s.panel(66, 110, 654, 70, "#F3F8FC", "#D5E4F0")
    s.text(0, 62, "Router\n트랙", 12.5, "bold", "start", BLUE)
    x = 74
    row = [("전문가 조사 기록\n(원천 확인 필요)", 112, "#FFFFFF", GRAY, False),
           ("as-of 단계 샘플\n누출 필터", 104, "#FFFFFF", GRAY, False),
           ("SFT\n(Router LoRA)", 92, BLUE_L, BLUE, False),
           ("DPO\n(선호 자료 확보 시)", 108, BLUE_L, BLUE, True),
           ("비교: B0·B0'·B1\nB2·M1 (Judge 고정)", 144, YEL_L, YEL, False)]
    for i, (t, w, f, c, dash) in enumerate(row):
        s.box(x, 36, w, 52, t, f, c, 11.5, "bold" if f == BLUE_L else "normal", dash=dash)
        if i < len(row) - 1:
            s.arrow([(x + w + 1, 62), (x + w + 15, 62)], BLUE if f == BLUE_L else "#333", marker="ahb" if f == BLUE_L else "ah")
        x += w + 16
    s.text(0, 148, "QA\n트랙", 12.5, "bold", "start", BLUE)
    x = 74
    row2 = [("Judge 검토 근거 +\n전문가 답변·보고서", 150, "#FFFFFF", GRAY, False),
            ("QA SFT\n(QA LoRA)", 96, BLUE_L, BLUE, False),
            ("비교: Q0·Q0+·Q1\n(텍스트 / 이미지 입력)", 172, YEL_L, YEL, False)]
    for i, (t, w, f, c, dash) in enumerate(row2):
        s.box(x, 120, w, 52, t, f, c, 11.5, "bold" if f == BLUE_L else "normal", dash=dash)
        if i < len(row2) - 1:
            s.arrow([(x + w + 1, 146), (x + w + 15, 146)], BLUE if i == 1 else "#333", marker="ahb" if i == 1 else "ah")
        x += w + 16
    s.box(74, 192, 340, 52, "평가 분할: 사고 단위, 후속 기간 사고로 평가\n파생 메일·보고서·이미지는 같은 분할\n반복 사고는 같은 분할 또는 시간 간격", "#FAFAFA", GRAY, 11.5, dash=True)
    s.box(432, 192, 288, 52, "코드 게이트(범위·시점·권한)는 학습 밖\n모든 방식에 같은 조건으로 적용", GRAY_L, GRAY, 11.5)
    legend2(s, 0, 272, [(BLUE_L, BLUE, "학습"), (("#FFFFFF"), GRAY, "자료"), (YEL_L, YEL, "평가 비교"),
                        (GRAY_L, GRAY, "코드(학습 밖)")])
    s.save("fig5_learning_flow.svg")


def fig6_future():
    s = Svg(340, 150)
    s.box(0, 14, 96, 38, "FBM 이미지", GRAY_L, GRAY, 12)
    s.box(0, 80, 96, 38, "Measure 값", GRAY_L, GRAY, 12)
    s.box(120, 14, 92, 38, "이미지\nencoder", GREEN_L, GREEN, 12)
    s.box(120, 80, 92, 38, "수치\nencoder", GREEN_L, GREEN, 12)
    s.arrow([(98, 33), (118, 33)])
    s.arrow([(98, 99), (118, 99)])
    s.box(234, 46, 106, 38, "결합 표현", BLUE_L, BLUE, 12, "bold")
    s.arrow([(214, 33), (232, 58)])
    s.arrow([(214, 99), (232, 72)])
    s.box(234, 100, 106, 32, "결함 후보", ORANGE_L, ORANGE, 12, "bold")
    s.arrow([(287, 86), (287, 98)])
    s.text(0, 142, "향후 연구(검증 전): 한쪽 입력이 없는 경우도 평가", 12, anchor="start", fill=GRAY)
    s.save("fig6_future_multimodal.svg")


if __name__ == "__main__":
    fig2_full()
    fig_flow()
    fig6_future()
    print("ok")
