#!/usr/bin/env python3
"""4절 regression-classification-ranking — 2차 개선 빌드 게이트.

BRIEF §1-2 / content-refinement §4 대로 **탐지가 아니라 assert**다.
하류 절이 문면으로 부르는 앵커, 1차 검수 반영분, 구조 앵커를 상수로 두고
주 흐름(collapse 제외)에 없으면 빌드를 깬다.

usage: python3 gate04.py [target.json]
exit 0 = 통과 / 1 = 앵커 소실
"""
import json, sys, re, os

SELFTEST = "--selftest" in sys.argv
sys.argv = [a for a in sys.argv if a != "--selftest"]      # TARGET 계산 전에 걷어낸다
TARGET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "04-regression-classification-ranking.json")

INDEX = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations/index.json"

# ─────────────────────────────────────────────────────────────────────────────
# 1. 하류 절이 문면으로 부르는 앵커 — 지우거나 접으면 하류 논증이 무너진다.
#    각 항목: (문자열, 어느 절이 어떤 문면으로 부르는가)
# ─────────────────────────────────────────────────────────────────────────────
CITED_BY_DOWNSTREAM = [
    # ── 하류가 blockquote 로 **문자 그대로** 인용하는 것 (축약도 허위 인용이 된다) ──
    ("두 요약에는 각각 MAE와 RMSE라는 이름이 붙어 있는데, 어느 것을 합격 기준으로 삼을지는 이 장 마지막 절에서 다룹니다.",
     "7절 b30 이 blockquote 로 전문 인용 — MAE·RMSE 부채 상환의 출발점"),
    ("출력을 바꾸면 타깃 열만 바뀌는 것이 아닙니다. 한 행의 단위가 바뀌고, 채점하는 단위가 바뀌고, 다른 팀이 받아 가는 API의 모양이 바뀝니다. 여기까지가 그 연쇄의 첫 칸이었을 뿐입니다.",
     "5절 b2 가 blockquote 로 전문 인용 — 5절 전체(①②③④ 네 칸)의 출발점"),
    ("순위 모델의 채점도 이 단위로 합니다 — 요청마다 상위 두 칸이 잘 맞았는지 세고, 요청들에 걸쳐 평균을 냅니다.",
     "5절 b13 이 blockquote 로 전문 인용 — 5절 ③ 채점 단위 논증의 기둥"),
    ("무엇을 벌할지 정하는 것이 곧 무엇을 잘하게 만들지 정하는 일입니다",
     "5절 b25 가 '앞 절 끝에서 짚은 대로' 로 굵게 재인용"),
    # ── 하류가 요약해 부르는 것 (유사도로는 못 잡힌다) ──
    ("순위의 한 행 = 요청 × 후보",
     "5절 b10 '앞 절이 넘겨준 손잡이가 이것이었습니다' — ② 열쇠 전환의 출발점"),
    ("10 · 12 · 8 · 10 · 60 GBP",
     "7절 b30 이 다섯 오차를 그대로 받아 MAE 20 / RMSE 28.3 을 계산"),
    ("다섯 건의 평균은 20 GBP입니다",
     "7절 b30 의 'MAE 는 20 GBP' 가 이 값을 전제"),
    ("큰 오차 한 건이 작은 오차 여러 건보다 훨씬 비싼 일이라면",
     "7절 b30 이 같은 절로 RMSE 선택 기준을 진술"),
    ("모든 오차가 파운드만큼 아픈 일이라면",
     "7절 b30 이 같은 절로 MAE 선택 기준을 진술"),
    ("다른 배역입니다",
     "7절 b6 '4절이 오차를 견주려고 다섯 명을 따로 데려온 것과 같은 이유' — 7절 열두 명 도입의 근거"),
    ("상위 3명",
     "7절 b27 '거기서 상위 3명 을 고르는 상태가 이 자를 쓰는 자리였고 k 는 3' — precision@k 도입"),
    ("열두 명",
     "7절 b27 '그 화면의 열두 명은 이 절의 열두 명과 다른 배역'"),
    ("노출 로그",
     "7절 b32 '그 노출 로그가 원장에 없기 때문' · 5절 b8 '앞 절이 노출 로그 이야기로 짚은 것'"),
    ("163 GBP",
     "5절 b18 '이번 달 예상 매출 합계 163 GBP 로 켜지는' — 起 화면과 같은 값"),
    ("이탈 예측",
     "5절 b17 '실제로 내는 것은 이탈 예측 이라는 두 글자가 아니라 0.71 같은 점수'"),
    ("가위표",
     "5절 b23 '앞 절이 화면에서 되돌아가는 화살표에 가위표를 치고' — 轉 자산 화면 인용"),
    ("75 GBP",
     "5절 b24 '120과 45 사이 75 GBP'"),
    ("확률 경계 0.20과는 다른 축의 값입니다",
     "5절 b24 '경계 40 GBP는 그 화면과 같은 교육용 가정이며, 비용에서 유도한 확률 경계 0.20과는 다른 축의 값입니다'"),
    ("금액 순서",
     "5절 b18 '금액 순서와 이탈 위험 순서는 다른 줄이기 때문' — 두 순서가 다른 줄이라는 것이 5절 [금액 응답] 판정의 근거"),
    ("요청 경계",
     "5절 b11 '앞 절에서 요청 경계를 지우고 한 줄로 정렬했을 때 한 고객이 계약 건수를 채우지 못했던 화면'"),
    ("금액을 모두 더",
     "5절 b2·b7 '같은 창 안에서 금액을 더하면 회귀 타깃이 되고' — ① 칸의 크기를 재는 출발점"),
    ("구매 사건의 유무만",
     "5절 b2·b7 '구매 유무만 세면 분류 타깃이 되었습니다' — 같은 문장의 뒷절"),
    ("'C101': 120.0, 'C102': 0.0, 'C103': 45.0, 'C104': -10.0",
     "5절 b24 '앞 절에서 원장을 세어 확정한 정답 열(120 · 0 · 45 · -10 GBP)' — 5절 셀2 의 입력"),
]

# ─────────────────────────────────────────────────────────────────────────────
# 2. 1차 검수 지적의 수정분 — 분량 때문에 빼면 그 지적이 되살아난다.
#    출처: notes.md §G 표(2R FAIL 치명1·중대5·경미2) + 남은 관찰 5건 + §E/§G-1·3·4
# ─────────────────────────────────────────────────────────────────────────────
REVIEW_FIXES = [
    ("60 - 70 = **-10**",
     "2R 치명#1 — C104 의 -10 이 서술대로 계산되지 않던 것(60-90=-30)"),
    ("창 밖의 +90",
     "2R 치명#1 — 반품이 걸린 원주문이 창 밖이라는 사실"),
    ("두 갈래",
     "2R 중대#2 — '정보가 한 겹씩 벗겨지는 순서'(사다리 주장) 를 갈래로 정정"),
    ("한 줄로 이어진 사다리가 아닙니다",
     "2R 중대#2 — 같은 정정의 명시 진술"),
    ("앞 절이 분류 계약으로 끝났기 때문이지 위계 때문이 아닙니다",
     "2R 중대#2 — 이 절이 분류를 먼저 다루는 이유"),
    ("회귀를 맨 앞에 두는 데에는 논거가 있습니다",
     "§6-2 8번 — 순서 논거. 없으면 '순서 없는 것에 순서 주장' 재발"),
    ("규칙만 바꿉니다",
     "2R 중대#3 — rail 의 '세 상태에서 같은 자리' 가 3상태에서 거짓이던 것의 통제 진술"),
    ("계약 2건 → 실제 3건",
     "2R 중대#4 — grouped 의 '세 칸' 이 화면에 없던 것. 화면이 보고하는 사건과 본문을 일치시킴"),
    ("계약 미달",
     "2R 중대#4 — 같은 정정의 K-27 쪽"),
    ("원장에서 확정한 정답",
     "2R 중대#5 — 轉 자산이 정답 네 값을 '예상 순매출' 로 되돌리던 것"),
    ("118 · 4 · 47 · -6",
     "2R G-3 — 예측 열과 정답 열의 분리 유지"),
    ("정렬 기준: 이탈 위험",
     "2R 중대#6 — 起 화면이 무엇으로 줄을 세웠는지 밝히게 한 표기"),
    ("사람 검토",
     "2R 경미#7 — 0.22 에 '쿠폰 보냄' 을 붙이던 것(3절 셀은 사람 검토)"),
    ("놓침과 거짓 경고의 값은 8 대 2로 둡니다",
     "2R 남은관찰 — 3절 계약문 전문 복원"),
    ("교육용 합성",
     "브리프 §7 — 지어낸 값이 아니라 교육용 fixture 임을 화면·본문에 명시"),
    ("반대 방향도 있습니다",
     "2R 남은관찰 — 블록 37 세 번째 불릿의 방향 표시"),
    ("이 장 뒤에서 따로 다룹니다",
     "2R 남은관찰 — 블록 42 예고를 5·6절 어느 쪽으로 가도 성립하게"),
    ("다른 예시입니다",
     "2R 자가신고1 검증지적 — grouped 자산과 셀이 다른 후보 집합임을 본문에 명시"),
]

# ─────────────────────────────────────────────────────────────────────────────
# 3. 구조 앵커 — 문자열 존재만으로는 안 잡히는 것.
#    3절이 회귀 검사에서 사각 19건을 발견해 신설한 축.
# ─────────────────────────────────────────────────────────────────────────────
BOUND_VIZ = [
    "one-request-three-outputs",
    "regression-error-numberline",
    "probability-to-action-rail",
    "grouped-ranking-board",
    "exposure-vs-purchase-log",
    "output-conversion-info-loss",
    # 3차(2026-07-30) 배치 — 承4 단의 논지(관찰 두 열 vs 파생 한 열)를 나르는 자산.
    # 주 흐름이다. §5-6 이 논지를 접는 것을 금지하므로 접기에 넣지 않는다.
    "ledger-to-three-targets",
]
DEPLACED_VIZ = []   # 미배치 자산 없음(3차에서 마지막 1건을 주 흐름에 배치)

# caption 은 이 라운드의 하중 필드다 — 6·7절이 각각 전량 삭제로 FAIL 났고,
# 렌더에서 '이 그림에 눌러 볼 상태가 있다'는 유일한 신호다(ConceptFlow.tsx:569 VisualCaption).
# 존재만 검사하면 **중간이 잘려 관찰 지시가 깨진 caption** 을 못 잡는다(3차 돌연변이 사각 7건).
# 그래서 하류 인용 앵커와 같은 급으로 **문면을 못 박는다.** 고칠 때는 여기도 같이 고친다.
CAPTIONS = {
    "one-request-three-outputs":
        "세 버튼을 눌러 담당자 화면을 바꿔 보고, 아래 두 칸을 함께 읽으세요",
    "regression-error-numberline":
        "두 버튼을 눌러 위 패널은 그대로 두고 아래 막대만 비교하세요",
    "probability-to-action-rail":
        "같은 점수 목록에 서로 다른 규칙을 얹어 보고, 골라진 인원과 연락 가능 인원을 견주세요",
    "grouped-ranking-board":
        "두 정렬 방식을 오갈 때 아래 화면 칸이 어떻게 채워지는지 보세요",
    "ledger-to-three-targets":
        "세 버튼을 눌러 원장은 그대로 둔 채 오른쪽 끝 칸이 어떻게 채워지는지 보세요",
    "exposure-vs-purchase-log":
        "같은 한 번의 화면이 두 로그에 어떻게 다르게 남는지 견주세요",
    "output-conversion-info-loss":
        "세 버튼을 눌러 왼쪽 금액 열은 그대로 둔 채 오른쪽에서 무엇이 접히는지 보세요",
}
CELLS = ["ml-01-03-three-targets", "ml-01-03-grouped-ranking"]

# 轉의 오해 4종 — 하나라도 빠지면 이 절이 막으려던 오해가 되살아난다
MISCONCEPTIONS = [
    "분류가 회귀보다 쉽다",
    "확률은 분류의 부산물이다",
    "순위는 분류에서 경계만 뺀 것이다",
    "출력 유형은 알고리즘이 정한다",
]
# 세 유형의 정의가 각각 주 흐름에 서 있는가
TYPE_DEFS = ["**회귀**", "**분류**", "**순위**"]

# 돌연변이 검사(블록 통째 삭제)에서 **사각 20건**이 나와 신설한 축.
# 하류도 검수도 부르지 않지만 지우면 이 절의 학습 목표에 못 닿는 개념 단위.
CONCEPT_UNITS = [
    ("어디에 쓰이나요?",                 "훅 — 起의 도입(ml-track v2 단일 훅 라벨)"),
    ("무엇이 떠 있어야 합니까",           "起의 질문. 結이 이 문장으로 회수한다"),
    ("회귀의 출력은 하나의 숫자입니다",     "회귀 정의"),
    ("순매출 0 GBP",                    "회귀 계약 — 0 이 무엇을 뜻하는가(같은 숫자 다른 고객)"),
    ("**거리**를 뜻합니다",              "회귀의 오답에는 크기가 있다 — regression-error 자산의 전제"),
    ("분류의 출력은",                    "분류 정의"),
    ("순위의 출력은",                    "순위 정의"),
    ("상대 점수",                        "순위 점수는 절대 수준이 아니다 — grouped 자산의 전제"),
    ("하루 50명",                        "용량 제약. probability-to-action-rail 도입의 필연성"),
    ("(심화)",                           "collapse 제목 — 접힌 상태에서 보이는 유일한 단서(보정·다중라벨)"),
    ("담당자가 그 화면을 보고 무엇을 합니까", "結 — 처음 질문에 답을 닫는 문장"),
    # 돌연변이 2차에서 사각으로 남은 이음새 블록 (브리프 §1 '블록 간 이음새' 하드 규칙)
    ("셋 다 같은 계약에서 나옵니다",        "起 이음새 — 세 화면이 한 계약에서 나온다는 전제"),
    ("그 결과를 채점할 정답은 어디서 나옵니까", "承4 이음새 — 모델 출력에서 정답 만들기로 넘어가는 축"),
    ("정답을 만들려면 원장에 없는 기록이 필요합니다", "承5 이음새 — 순위가 데이터 수집으로 되돌아가는 축"),
    ("금액을 잘 맞히는 모델 하나만 만들면 되지 않습니까", "轉 이음새 — 이 절 최대 오해의 질문 형태"),
    # 3차 돌연변이가 사각으로 찾아낸 두 건
    ("한 행에 정답이 몇 개입니까?",  "접기 C 의 **여는 이유**. 이 질문이 주 흐름에서 사라지면 접기가 답만 든 채 남는다"),
    ("정렬 기준: 금액 (사람이 고름)", "ledger 화면 문자열의 본문 인용. 화면에만 있고 본문이 안 부르면 관찰 지시가 끊긴다"),
    # 3차 검증(2026-07-30)이 무보호로 지목한 3건.
    # 이 라운드가 존재한 이유가 §5-6 「여는 이유」 계약인데 두 실례 중 하나가 고정돼 있지 않았다.
    ("“22%”로 읽어도 되는지는 따로 확인해야 하는 일입니다",
     "접기 「0.22는 정말 22%입니까 — 보정」의 **여는 이유**. 지우면 그 접기가 다시 '왜 열려 있는지 모르는' 것이 된다"),
    ("`118`이 개수인지 파운드인지",
     "접기 「숫자 옆에 함께 적을 네 가지」를 해체하며 주 흐름으로 되돌린 구체 사례. 지우면 해체가 단순 삭제가 된다"),
    ("셋째 줄은 위 화면의 **[순서 만들기]** 와 같은 금액 기준이라 결과도 같습니다",
     "그림의 順序 상태와 실습 셀 출력 셋째 줄을 잇는 유일한 문장. 지우면 배치 근거 ④가 화면에서 끊긴다"),
    ("위쪽에 한도가 있는지",
     "해체한 접기의 「범위」 항목 **내용**. 음수 가능성은 承4 에서 실물로 나오지만 상한은 여기서만 나온다"),
]

# 접기로 옮긴 것 — 주 흐름이 아니어도 되지만 **사라지면 안 된다**(§3② 예외·경계 사례)
MAIN_OR_COLLAPSE = [
    ("다중 클래스", "상태가 셋 이상일 때 계약에 붙는 줄 — 심화로 접되 소실 금지"),
    ("다중 라벨",   "같은 줄의 뒷절 — 한 행에 정답이 몇 개인가"),
    ("보정",        "calibration — 3절 경계 계산이 점수를 확률로 취급한 것의 전제"),
    ("점 하나면 되는지", "회귀 계약의 네 번째 항목(구간 예측). 3차에서 접기 A 해체하며 주 흐름으로 되돌림"),
]

# 하류가 **화면 문자열**로 부르는 것 — 본문이 아니라 자산 안에 있어야 한다.
# 배치를 유지해도 자산 쪽 문면이 바뀌면 하류 인용이 허위가 된다.
VIZDIR = "/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations"
CITED_ON_SCREEN = [
    ("output-conversion-info-loss.html", "우수 고객 여부",
     "5절 b24 '앞 절 화면(우수 고객 여부)은 … 사이의 차이를 짚었고'"),
    ("output-conversion-info-loss.html", "되돌아갈 수 없습니다",
     "5절 b23 이 화면 문자열을 백틱으로 직접 인용"),
    ("output-conversion-info-loss.html", "향후 30일 순매출 (원장에서 확정한 정답)",
     "2R 중대#5 수정분 — 예측 열과 정답 열의 분리"),
    ("one-request-three-outputs.html", "정렬 기준: 이탈 위험 (사람이 고름)",
     "2R 중대#6 수정분 · 5절 b18 이 두 순서가 다른 줄임을 여기에 기댐"),
    ("one-request-three-outputs.html", "163 GBP",
     "5절 b18 '이번 달 예상 매출 합계 163 GBP'"),
    ("probability-to-action-rail.html", "상위 3명",
     "7절 b27 '상위 3명 을 고르는 상태 … k 는 3'"),
    ("grouped-ranking-board.html", "요청마다 상위 두 칸이 잘 맞았는지 세고, 요청들에 걸쳐 평균을 냅니다",
     "5절 b13 이 blockquote 로 인용하는 문장이 화면 note 에도 있어야 함"),
    ("regression-error-numberline.html", "28.31",
     "7절 b30 'RMSE 는 28.3 GBP'"),
    ("ledger-to-three-targets.html", "정렬 기준: 금액 (사람이 고름)",
     "3차 배치 — visual.body_md 가 백틱으로 직접 인용"),
]

# 색 문법 고정.
#
# [2026-07-30 정정] 이 목록의 앞선 주석은 "'정렬 기준: … (사람이 고름)' 은 **세 자산에 있고
# 전부 primary 여야 한다**"고 적었다. **두 군데가 거짓이었다.**
#   ① 목록에는 처음부터 두 자산만 있었다(주석과 코드가 어긋나 있었다).
#   ② output-conversion-info-loss 의 '(정렬 기준은 사람이 고름)' 은 primary 가 아니라
#      **muted** 다. 렌더 계산값으로 확인했다(headless Chromium, getComputedStyle().fill):
#          one-request  '정렬 기준: 이탈 위험 (사람이 고름)'  rgb(28,79,160)   = primary-deep
#          conversion   '(정렬 기준은 사람이 고름)'            rgb(120,119,116) = muted
#          conversion   '금액 내림차순 정렬'                   rgb(28,79,160)   = primary-deep
#      primary 인 것은 같은 자리의 **다른 문자열**이었다.
#   ③ 세 문자열은 서로 다르므로 §6-2 6번("**같은 문자열**이 두 자산에서 다른 색")의 대상이 아니다.
#      아래 두 항목의 근거는 §6-1 도식형 문법(**사람이 쓴 판단 기준 = primary**) 하나다.
#
# 이 주석을 근거로 conversion 을 목록에 "완성"하지 말 것 — 정상인 자산이 걸린다.
# 색을 근거로 적을 때는 소스의 var(--viz-*) 이름이 아니라 **렌더 계산값**을 확인한다.
# 도구: p2/work04/colorprobe.py (자산을 띄워 상태별로 getComputedStyle 을 읽는다)
COLOR_GRAMMAR = [
    ("one-request-three-outputs.html", "'정렬 기준: 이탈 위험 (사람이 고름)'", "primary"),
    ("ledger-to-three-targets.html",   "'정렬 기준: 금액 (사람이 고름)'",     "primary"),
]

# ── 소스로 검사할 수 없는 것은 여기 두지 않는다 ────────────────────────────
# `1위`~`4위` 는 자산이 **런타임에 만드는** 문자열이라(`(pos[i]+1)+'위'`) 소스 텍스트에
# 존재하지 않는다. 소스를 훑어 색을 판정하려는 시도가 이번 라운드의 [중대 A] 원인이었다.
# 그래서 색 판정의 **정본은 렌더**이고, 도구는 `p2/work04/colorcheck.py` 다(자체 종료 코드).
# 병합 전 실행: python3 work04/colorcheck.py
# 아래 COLOR_GRAMMAR 는 그 대체가 아니라, 내가 실제로 고친 **리터럴 한 줄**이 되돌아가는지
# 보는 값싼 걸림쇠다(돌연변이 A2 가 이것이 작동함을 보였다).


def load(path):
    return json.load(open(path, encoding="utf-8"))


def split_flow(sec):
    """주 흐름 / collapse 안 을 갈라 돌려준다."""
    main, coll, vizids, blocks = [], [], [], []
    for idx, b in enumerate(sec["body"]["flow"]):
        if b.get("type") == "collapse":
            for c in b.get("blocks", []):
                coll.append(c.get("body_md", "") + c.get("explanation_md", ""))
                if c.get("type") == "collapse":
                    raise SystemExit("STRUCT FAIL: collapse 중첩(깊이 2) — 게이트 반려 조건")
            main.append(b.get("title", ""))      # 제목은 접힌 상태에서도 보인다
        else:
            main.append(b.get("body_md", "") + b.get("explanation_md", ""))
            blocks.append(b)
            if b.get("type") == "visual":
                vizids.append(b["viz"])
    return "".join(main), "".join(coll), vizids, blocks


# ─────────────────────────────────────────────────────────────────────────────
# 접기의 존재 이유 계약 (BRIEF §5-6, 2026-07-30 사용자 지시)
# ─────────────────────────────────────────────────────────────────────────────
def check_collapses(sec):
    """접기마다 ① 크기 하한 ② 직전에 주 흐름이 있는가 ③ 중첩 금지 를 검사한다."""
    out, flow = [], sec["body"]["flow"]
    for i, b in enumerate(flow):
        if b.get("type") != "collapse":
            continue
        title = b.get("title", "")
        raw = "".join(c.get("body_md", "") + c.get("explanation_md", "") + c.get("code", "")
                      for c in b.get("blocks", []))
        kinds = {c.get("type") for c in b.get("blocks", [])}
        holds = bool(kinds & {"visual", "code", "formula"}) or ("|---" in raw)
        if len(raw) < 300 and not holds:
            out.append(f"[COLLAPSE] 크기 하한 미달 raw {len(raw)}자, 시각자료·표·코드 없음 — {title!r}")
        if "collapse" in kinds:
            out.append(f"[COLLAPSE] 중첩 깊이 2 — {title!r}")
        # 여는 이유는 **직전 주 흐름**에서 만들어져야 한다. 앞이 비었거나 또 접기면 만들 자리가 없다.
        # 제목은 접힌 상태에서 보이는 유일한 단서다 — 라벨만 남기면 예고가 사라진다.
        bare = title
        for lab in ("(심화)", "(예시 더 보기)", "(이어 보기)", "(표 전문)", "더 보기", "심화"):
            bare = bare.replace(lab, "")
        if len(bare.strip(" —-·")) < 8:
            out.append(f"[COLLAPSE] 제목이 빈 라벨 — 열면 무엇이 나오는지 예고하지 않음: {title!r}")
        prev = flow[i - 1] if i > 0 else None
        if prev is None:
            out.append(f"[COLLAPSE] 절 첫머리라 여는 이유를 세울 직전 주 흐름이 없음 — {title!r}")
        elif prev.get("type") == "collapse":
            out.append(f"[COLLAPSE] 직전 블록이 또 접기 — 여는 이유가 주 흐름에 없음 — {title!r}")
        elif not prev.get("body_md", "").strip():
            out.append(f"[COLLAPSE] 직전 블록이 비어 있음 — {title!r}")
        # §5-6 「접지 말 것」 1항 — 점검문제와 그 답을 개념 본문에 두지 않는다.
        #   (1절이 실제로 위반해 771자 접기를 걷어냈다. 4절엔 없지만 재발을 막는다.)
        QUIZ = ["펼치세요", "펼쳐 보세요", "직접 풀어", "답 맞춰", "정답을 확인", "풀어 본 뒤"]
        for q in QUIZ:
            if q in title or q in raw:
                out.append(f"[COLLAPSE] 점검문제·답 공개 구조 — {title!r} 에 {q!r}")
        # 시각자료를 품었으면 [시각→설명] 단위와 caption 이 접기 안에서도 그대로다
        for c in b.get("blocks", []):
            if c.get("type") == "visual":
                if not c.get("caption", "").strip():
                    out.append(f"[COLLAPSE] 접기 안 visual 의 caption 결손 — {c.get('viz')}")
                if not c.get("body_md", "").strip():
                    out.append(f"[COLLAPSE] 접기 안 visual 의 해설 결손 — {c.get('viz')}")
    return out


def main():
    sec = load(TARGET)
    mainmd, collmd, vizids, blocks = split_flow(sec)
    fails = []

    # ── A. 하류 인용 + 검수 반영분 ────────────────────────────────────────
    for label, items in (("CITED_BY_DOWNSTREAM", CITED_BY_DOWNSTREAM),
                         ("REVIEW_FIXES", REVIEW_FIXES),
                         ("CONCEPT_UNITS", CONCEPT_UNITS)):
        for s, why in items:
            if s not in mainmd:
                where = " (※ collapse 안에는 있음 — 접기 바깥이 접힌 내용에 의존)" if s in collmd else ""
                fails.append(f"[{label}] 주 흐름에 없음{where}\n    문자열: {s!r}\n    근거  : {why}")

    # ── B. 구조 앵커 ─────────────────────────────────────────────────────
    if sec.get("id") != "regression-classification-ranking":
        fails.append("[STRUCT] 섹션 id 변경됨")
    if sec.get("title") != "회귀·분류·순위 — 출력이 질문을 결정합니다":
        fails.append("[STRUCT] 섹션 title 변경됨")
    if sec.get("binds_cells") != CELLS:
        fails.append(f"[STRUCT] binds_cells 변경됨: {sec.get('binds_cells')}")

    for v in BOUND_VIZ:
        if v not in vizids:
            fails.append(f"[STRUCT] 배치 유지하기로 한 viz 가 빠짐: {v}")
    for v in DEPLACED_VIZ:
        if v in vizids:
            fails.append(f"[STRUCT] 배치 해제한 viz 가 다시 붙음: {v}")
        if v in mainmd:
            fails.append(f"[STRUCT] 배치 해제한 viz 의 화면을 본문이 아직 부름: {v}")
    for c in CELLS:
        if c not in mainmd:
            fails.append(f"[STRUCT] 실습 셀 호출이 주 흐름에 없음: {c}")

    for m in MISCONCEPTIONS:
        if m not in mainmd:
            fails.append(f"[STRUCT] 轉 오해 4종 중 하나가 사라짐: {m}")
    for t in TYPE_DEFS:
        if t not in mainmd:
            fails.append(f"[STRUCT] 세 출력 유형 정의 중 하나가 사라짐: {t}")

    nheads = mainmd.count("### ")
    if nheads < 6:
        fails.append(f"[STRUCT] 소제목이 6개 미만({nheads}) — 회귀/분류/순위 + 정답열/노출로그/변환 단이 무너짐")
    nsum = mainmd.count("한 줄 정리")
    if nsum < 2:
        fails.append(f"[STRUCT] '한 줄 정리' 콜아웃이 2개 미만({nsum})")
    if len(vizids) != len(BOUND_VIZ):
        fails.append(f"[STRUCT] 주 흐름 visual 수 {len(vizids)} ≠ 계획 {len(BOUND_VIZ)}")

    # visual 블록에는 caption + 해설 필수 · 상태 라벨 문단
    #   caption 결손은 6·7절에서 각각 FAIL 을 낸 자리다. 렌더에서 caption 은
    #   '이 그림에 눌러 볼 상태가 있다'는 유일한 신호이므로 존재 자체가 계약이다.
    for b in blocks:
        if b.get("type") == "visual" and not b.get("caption", "").strip():
            fails.append(f"[CAPTION] visual 블록 caption 결손: {b.get('viz')}")
        elif b.get("type") == "visual" and len(b["caption"].strip()) < 10:
            fails.append(f"[CAPTION] caption 이 스텁 수준({b['caption']!r}): {b.get('viz')}")
        elif b.get("type") == "visual" and b["caption"] != CAPTIONS.get(b["viz"]):
            fails.append(f"[CAPTION] 문면 불일치 — {b['viz']}\n"
                         f"    현재: {b['caption']!r}\n    계약: {CAPTIONS.get(b['viz'])!r}")
    for vid, cap in CAPTIONS.items():
        if not any(bb.get("viz") == vid for bb in blocks):
            fails.append(f"[CAPTION] caption 계약이 걸린 자산이 배치돼 있지 않음: {vid}")
        if b.get("type") == "visual" and not b.get("body_md", "").strip():
            fails.append(f"[STRUCT] visual 블록 해설 누락: {b.get('viz')}")
        if b.get("type") == "text" and not b.get("body_md", "").strip():
            fails.append("[STRUCT] 빈 text 블록")

    # 접힘 통독: collapse 를 열지 않아도 학습 목표에 닿는가 —
    # 위 A 검사가 '주 흐름' 기준이므로 여기서는 논지가 접혔는지만 추가로 본다
    for s in ("변환", "되돌"):
        if s in collmd and s not in mainmd:
            fails.append(f"[STRUCT] 절의 논지가 접기 안에만 있음: {s}")

    # 배치 유지 viz 의 상태 라벨이 index.json 버튼 label 과 글자 그대로 일치하는가
    if os.path.exists(INDEX):
        idx = {i["id"]: i for i in load(INDEX)["items"]}
        for b in blocks:
            if b.get("type") != "visual":
                continue
            it = idx.get(b["viz"])
            if not it:
                fails.append(f"[STRUCT] index.json 에 없는 viz: {b['viz']}")
                continue
            labels = [s.get("label") for s in it.get("states", []) if s.get("label")]
            if len(labels) >= 2:
                for lab in labels:
                    if f"**[{lab}]**" not in b["body_md"]:
                        fails.append(f"[STRUCT] 상태 문단 누락 — {b['viz']} 의 버튼 '{lab}'")

    fails.extend(check_collapses(sec))

    for s2, why in MAIN_OR_COLLAPSE:
        if s2 not in mainmd and s2 not in collmd:
            fails.append(f"[MAIN_OR_COLLAPSE] 주 흐름·접기 어디에도 없음\n    문자열: {s2!r}\n    근거  : {why}")

    # ── B-2. 하류가 화면 문자열로 부르는 것 ───────────────────────────────
    for fn, s, why in CITED_ON_SCREEN:
        p = os.path.join(VIZDIR, fn)
        if not os.path.exists(p):
            fails.append(f"[CITED_ON_SCREEN] 자산 파일 없음: {fn}")
            continue
        if s not in open(p, encoding="utf-8").read():
            fails.append(f"[CITED_ON_SCREEN] 화면에 없음 — {fn}\n    문자열: {s!r}\n    근거  : {why}")

    # ── B-3. 색 문법 (§6-1 하드 규율 ② · §6-2 6번) ────────────────────────
    for fn, needle, want in COLOR_GRAMMAR:
        p = os.path.join(VIZDIR, fn)
        if not os.path.exists(p):
            continue
        src = open(p, encoding="utf-8").read()
        k = src.find(needle)
        if k < 0:
            fails.append(f"[COLOR] 문자열 없음 — {fn}: {needle}")
            continue
        ctx = src[max(0, k - 260):k]
        tok = ctx.rsplit("var(--viz-", 1)[-1].split(")")[0] if "var(--viz-" in ctx else "?"
        if want not in tok:
            fails.append(f"[COLOR] {fn} 의 {needle} 색이 '{tok}' — '{want}' 계열이어야 함(§6-1 ②)")

    # ── C. 무출처 빈도·최상급 어근 단독 (§6-2 7번) ─────────────────────────
    ROOTS = ["대개", "보통", "가장", "상당수", "흔", "자주", "대부분", "거의", "종종", "언제나", "항상"]
    hits = []
    for r in ROOTS:
        for m in re.finditer(re.escape(r), mainmd):
            ctx = mainmd[max(0, m.start() - 18):m.start() + len(r) + 18].replace("\n", " ")
            hits.append(f"{r} :: …{ctx}…")

    # ── 보고 ─────────────────────────────────────────────────────────────
    nmain, ncoll = len(mainmd), len(collmd)
    nviz, ncell = len(vizids), len(CELLS)
    est = nmain / 600 + nviz * 1.0 + ncell * 2.5
    print(f"주 흐름 {nmain}자 · 접기 {ncoll}자 · visual {nviz} · 셀 {ncell}")
    print(f"추정  = {nmain}/600 + {nviz}×1.0 + {ncell}×2.5 = {est:.1f}분")
    print(f"앵커  = 하류(본문) {len(CITED_BY_DOWNSTREAM)} · 하류(화면) {len(CITED_ON_SCREEN)} · "
          f"검수 {len(REVIEW_FIXES)} · 개념단위 {len(CONCEPT_UNITS)} · "
          f"구조 {len(BOUND_VIZ)+len(DEPLACED_VIZ)*2+len(CELLS)+len(MISCONCEPTIONS)+len(TYPE_DEFS)+6}")
    #  §6-2 7번을 경고로 두면 돌연변이가 사각으로 잡는다(3차 T17). 현재 주 흐름 히트 0건이라
    #  승격해도 오탐이 없다. 정당한 사용이 새로 생기면 그때 예외를 명시적으로 등록한다.
    for h in hits:
        fails.append(f"[어근] 무출처 빈도·최상급 (§6-2 7번) — {h}")
    if fails:
        print(f"\n✗ FAIL — {len(fails)}건\n")
        for f in fails:
            print(" •", f)
        return 1
    print("\n✓ PASS — 앵커 전건 주 흐름 실재")
    return 0


def selftest():
    """종료 코드 계약을 **프로세스 수준에서** 증명한다.

    3차 검증이 잡은 것: FAIL 을 찍고도 rc 0 으로 끝나면 CI 에 물렸을 때 조용히 통과한다.
    (원인은 무출처 어근을 '경고'로만 출력하던 판본이었다 — 지금은 fails 로 승격돼 있다.)
    내부 상태가 아니라 **실제 rc** 를 본다.
    """
    import copy, subprocess, tempfile
    base = load(TARGET)
    me = os.path.abspath(__file__)

    def rc_of(doc):
        fd, p = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        try:
            json.dump(doc, open(p, "w", encoding="utf-8"), ensure_ascii=False)
            r = subprocess.run([sys.executable, me, p], capture_output=True, text=True)
            nfail = sum(1 for l in r.stdout.splitlines() if l.startswith(" •"))
            return r.returncode, nfail, r.stdout
        finally:
            os.unlink(p)

    cases = [
        ("무변형(현재 원고)", lambda d: None, 0),
        ("caption 전량 삭제", lambda d: [b.pop("caption", None)
                                    for b in d["body"]["flow"] if b.get("type") == "visual"], 1),
        ("무출처 어근 삽입", lambda d: d["body"]["flow"].insert(
            2, {"type": "text", "body_md": "이런 일은 대부분의 회사에서 자주 일어납니다."}), 1),
        ("섹션 title 변경", lambda d: d.__setitem__("title", "바뀐 제목"), 1),
        ("접기 여는 이유 삭제", lambda d: d["body"]["flow"].__setitem__(slice(0, None),
            [b for b in d["body"]["flow"]
             if "따로 확인해야 하는 일입니다" not in b.get("body_md", "")]), 1),
        ("접기 중첩(깊이 2)", lambda d: [b["blocks"].append(
            {"type": "collapse", "title": "중첩", "default_open": False,
             "blocks": [{"type": "text", "body_md": "x" * 400}]})
            for b in d["body"]["flow"] if b.get("type") == "collapse"], 1),
        ("배치 자산 제거", lambda d: d["body"]["flow"].__setitem__(slice(0, None),
            [b for b in d["body"]["flow"] if b.get("viz") != "ledger-to-three-targets"]), 1),
    ]
    bad = 0
    print("종료 코드 계약 자기검사")
    for name, mut, want in cases:
        d = copy.deepcopy(base)
        mut(d)
        rc, nfail, _ = rc_of(d)
        ok = (rc == want)
        # 핵심 불변식: FAIL 을 하나라도 찍었으면 rc 는 0 일 수 없다.
        silent = (nfail > 0 and rc == 0)
        if not ok or silent:
            bad += 1
        print(f"  {'OK ' if ok and not silent else '⛔ '} {name:22} rc={rc} (기대 {want}) "
              f"FAIL줄={nfail}{'  ← 조용히 통과!' if silent else ''}")
    print("자기검사 " + ("통과" if not bad else f"실패 {bad}건"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(selftest() if SELFTEST else main())
