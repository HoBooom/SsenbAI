# -*- coding: utf-8 -*-
"""6절 `learning-without-labels` 2차 개선 — 앵커 계약 게이트.

저작 **전에** 만들었다(content-refinement §4 / BRIEF §1-2).
목록의 출처는 셋뿐이다.
  ① `concept.json` **7절** 본문의 역참조 전수 — 무엇을 어떤 문면으로 부르는지 확인해 주석에 적었다.
  ② `notes.md` 의 6절 검수 이력(R1 §F · R2 · R3 · R4)에서 지적별 수정분.
  ③ 리더가 전달한 "되돌리지 말 것(3라운드 누적)" 12항목.

주 흐름 = flow 의 text/visual/formula/code 블록 (collapse **안**은 제외).
COLLAPSIBLE 만 접기 안에 있어도 통과한다.

사용:
  python3 gate06.py <섹션 json>            # 통과하면 exit 0
  python3 gate06.py <섹션 json> --mutate   # 회귀: 블록 삭제 + **문장 삭제** 돌연변이
"""
import json
import re
import sys

# ─────────────────────────────────────────────────────────────────────────────
# A. 하류 절(7절)이 문면으로 부르는 것 — 지우거나 접으면 7절 논증이 무너진다
#    각 항목에 7절이 어느 자리에서 어떤 문면으로 부르는지 적는다.
# ─────────────────────────────────────────────────────────────────────────────
#    [2026-07-30 R2 재실측] 7절 2차 개선이 **병합**되어 `concept.json` 7절이 바뀌었다.
#    목록을 진행 중 파일이 아니라 **병합된 정본**과 다시 대조해, 7절이 더는 부르지 않는
#    9건을 STRUCTURAL_ANCHORS 로 강등했다(삭제가 아니라 근거 이동 — 6절 자체 골격이므로
#    보호 강도는 같다). 아래 주석의 b번호는 병합된 7절 기준이다.
CITED_BY_DOWNSTREAM = [
    # 7절 b1 "앞 절은 **다섯 가지 확인**을 손에 쥐여 주면서" — 실측 1회
    "다섯 가지 확인",
    # 7절 b1 "전부 **흔들리는가**만 말하고 **얼마나 좋아야 좋은 것인가**는 말하지 않는다" — 각 1회
    "흔들리는가",
    "얼마나 좋아야 좋은 것인가",
    # 7절 b1 "이웃 유지율 `84.0%`는 좋은 값입니까" / b35 "起에서 답하지 못한 `84.0%`로
    # 돌아갑니다" — `이웃 유지율` 2회 · `84.0%` 3회. 6절이 이 값을 화면에 올려 두어야 성립한다.
    "이웃 유지율",
    "84.0%",
    # 7절 b1 "세 숫자가 하나도 읽히지 않는 이유는 같습니다. **견줄 것이 없기 때문입니다.**"
    "견줄 것이 없",
    # 7절 b35 "근거가 **맞았는가**에서 **자를 바꿔도 남는가**로 바뀌었을 뿐입니다."
    # — 7절은 문면을 다시 쓰지만 그 두 마디의 출처가 6절 結의 한 줄 정리다.
    "**맞았는가**가 아니라 **자를 바꿔도 남는가**",
    # 7절 b52 "정답 열이 빈 자리에서는 **사람이 고른 자**가 들어오는 것" — 1회
    "사람이 고른 자",
    # 7절 b50 요약표 "| 정답 열이 없을 때 | 자를 바꿔도 남는지로 확인 (6절) |" — 2회
    "자를 바꿔",
    # 7절 b1 이 `여덟 명`을 출처 없이 재사용한다. 1~7절 전수에서 `여덟 명`의 유일한 선행
    # 출처가 이 blockquote 다(4·5절 0회). `20 GBP` 는 7절이 4절로 귀속시켰으므로 더는
    # 6절 의존이 아니지만, 이 인용문은 **문장 단위로** 지켜야 `여덟 명`이 살아남는다.
    "앞에서 본 오차 화면에서 다섯 건의 평균 오차가 20 GBP였는데, 그건 잘한 겁니까? "
    "상태 계약에서 열 명 중 여덟 명을 맞혔다면 어떻습니까? "
    "**채점을 할 수 있다는 것과 몇 점부터 합격인지 아는 것은 다른 일입니다.**",
]

# ─────────────────────────────────────────────────────────────────────────────
# B. 1차 검수(R1~R4) 지적의 수정분 + 리더가 지목한 "되돌리지 말 것"
#    분량 때문에 빼면 그 지적이 그대로 되살아난다.
# ─────────────────────────────────────────────────────────────────────────────
REVIEW_FIXES = [
    # ── 되돌리지 말 것 ①: 轉의 전환점 ────────────────────────────────────────
    "사람은 무엇을 보고 판단합니까?",
    "은 **응답에 실리지 않습니다.**",
    # 轉 착지점이 blockquote 로 전문 인용하는 5절 원문(gate05 CITED_BY_DOWNSTREAM 과 짝)
    "**멀쩡한 두 칸이 하필 밖에서 보이는 칸이고, 빈 두 칸이 하필 안에서만 보이는 칸입니다.**",
    "**확인은 결과를 들여다봐서가 아니라 자를 흔들어 봐서 합니다.**",

    # ── 되돌리지 말 것 ②: 5절 손잡이 실행(②④가 값의 성질로 갈림) ────────────
    # 5절 원문 blockquote 2건 — 축약하면 허위 인용(gate05 가 5절 쪽에서 지키는 문자열)
    "②가 멀쩡하니 채점 **횟수**는 여전히 네 번입니다.",
    "**①이 비어도 ②와 ④는 ①에 기대지 않으므로 계약마다 따로 확인해야 합니다.**",
    "**②부터 갈립니다.**",
    "**①이 비었다는 사실만으로는 ②가 정해지지 않는다**",
    "크기에 뜻이 있는 값",          # anomaly_score
    "**순서 없는 번호**",            # cluster_id
    "**사람이 그림으로 볼 때만**",    # 좌표 두 개
    # R2: 네 칸의 이름을 첫 등장에서 전부 붙인다
    "① 타깃 열 · ② 학습 행의 열쇠 · ③ 채점 단위 · ④ 서빙 응답의 모양",

    # ── 되돌리지 말 것 ③: `scaling-changes-neighbor` 화면 재설계 ─────────────
    "그 거리 제곱을 네 열이 각각 얼마씩 나눠 갖는지",   # 열별 몫
    "98.9%",                                           # 100% 구성비의 최솟값
    "50.27",
    "0.296",
    "90.5%",
    # R1 §F 가 초안에서 잡은 치명 오독 교정(몫이 크다 ≠ 그 열이 멀다)
    "**나머지 셋이 거의 사라졌다**는 뜻입니다",
    # R1 §F "0.27밖에 늘지 않는다"로 정확히 고치고 assert 추가
    "`0.27`밖에",
    # R1 §F3: 화면에 없는 값이라 백틱을 빼고 출처를 셀 `rows` 로 명시
    "오른쪽 셀의 `rows`에 그대로 있습니다",

    # ── 되돌리지 말 것 ④: 밀도 자 회수 ───────────────────────────────────────
    "**묶음과 이상 후보를 같은 계산에서 함께 냅니다.**",
    "같은 자에서 갈라져 나오는 출력들",

    # ── 되돌리지 말 것 ⑤: 세 종류의 자 폭로(min-max / 표준화 / 몸무게 한 열) ──
    "**스케일을 맞추는 것도 자를 고르는 일입니다.**",
    "평균 0·표준편차 1로 미는 **표준화**",
    "**몸무게 한 열만** 봅니다",
    "이 셀에도 자가 하나 들어 있습니다",

    # ── 되돌리지 말 것 ⑦: 덫 해체 블록 ──────────────────────────────────────
    "**첫째, 맞았다고 말한 것은 모델이 아니라 우리입니다.**",
    "그 대조에는 **정답 열이 필요합니다.**",
    "**둘째, 맞은 것은 `k = 3` 하나뿐입니다.**",
    "**셋째, 이 구름은 우리가 그렇게 만든 것입니다.**",
    "1절도 같은 이유로 일치가 보장되는 것은 아니라고 못 박았습니다",
    "**답을 이미 아는 사람만 되찾았다고 말할 수 있다**",
    "`15 · 15 · 9 · 6`",
    "`30 · 15`",

    # ── 되돌리지 말 것 ⑧: 채널 분리(정답 열 = 모양 / 묶음 = 색) ──────────────
    "이 모양이 그 열입니다",
    "**색은 비워 둡니다.**",
    "채널을 갈라 두었습니다",
    # R3: 두 화면이 같은 마흔다섯 마리라는 사실을 본문이 명시
    "**이 마흔다섯 마리를 기억해 두십시오.**",
    "**앞 화면과 나란히 놓아 보십시오.**",
    "**정확히 같습니다**",

    # ── 되돌리지 말 것 ⑨: `align_colors` (본문 쪽 대응 문면) ─────────────────
    "**색이 바뀐 점이 곧 묶음이 바뀐 점**",
    "**왼쪽 묶음만 두 색으로 갈리고 나머지 두 묶음은 색이 그대로**",

    # ── 되돌리지 말 것 ⑩: 자산 note 의 자기 한계 진술(본문 쪽 대응) ──────────
    "교육용 합성 값",
    "아홉 행은 Palmer Penguins의 실제 값입니다",
    # R2 중대1: 사례마다 바뀌는 것은 두 확인 상자가 읽은 내용이다
    "**사례마다 바뀌는 것은 그 두 상자가 읽은 내용**",
    "왼쪽 빨간 상자의 숫자는 세 사례에서 하나도 바뀌지 않습니다",
    # R2: `희귀하지만 정상` 극성
    "**드물다는 확인이지 틀렸다는 확인이 아닙니다.**",

    # ── 되돌리지 말 것 ⑪: 표기 다리 문단 ────────────────────────────────────
    "현장에서는 **레이블**(label) 또는 라벨이라고도 합니다",

    # ── 되돌리지 말 것 ⑫: 데이터 카드 셈법 분리 ─────────────────────────────
    "Palmer Penguins",
    "CC0",
    "333행",
    "네 측정값이 모두 있는 9행",
    "333행 기준과는 다른 셈법",
    # R3 중대: 도메인 전환 다리가 **첫 그림 앞**에 있어야 한다(순서는 아래 ORDER 로 검사)
    "그 숫자가 구매액이든 부리 길이든",

    # ── R1 §F8: 순서 없는 것에 순서를 주장하지 않는다 ────────────────────────
    "**세 작업 사이에는 순서가 없습니다.**",
    "번호는 순서가 아니라 목록의 자리 번호",

    # ── 구멍 보강 ①: 5절 blockquote 는 **문장 단위로** 지워질 수 있다.
    #    첫 문장만 앵커하면 나머지가 사라져도 통과한다(원본 돌연변이에서 실증).
    "그런데 ①이 없어 **견줄 대상**이 없습니다.",
    "그래서 ③은 0번이 아니라 **아예 성립하지 않습니다** — 셀 판은 차려졌는데 셀 것이 없는 상태입니다.",
    "이상 점수 계약에서는 둘 다 멀쩡했지만, 그것이 정답 열 없는 모든 계약에 대해 참이라는 뜻은 아닙니다.",

    # ── 구멍 보강 ②: 起의 ②④ 표는 통째로 지워도 통과했다. 세 행을 각각 못 박는다.
    "| 이상 점수 | `고객 × 월요일` | `anomaly_score` · `review_rank` |",
    "| 고객 유형 나누기 | `고객` (지금 명단 한 장) | `cluster_id` |",
    "| 두 축 지도 | `고객` (지금 명단 한 장) | 좌표 두 개 |",

    # ── 구멍 보강 ③: 상태 문단의 **결론 문장** — 라벨만 남고 판단이 사라지는 것을 막는다
    "**어느 것이 맞는지 데이터는 말해 주지 않습니다.**",
    "**위치와 방향은 세 그림에서 모두 다릅니다.**",
    "87.3%",
    "**데이터는 한 숫자도 바뀌지 않았습니다.**",
    "**원단위에서 '거리'는 사실상 몸무게 차이입니다.**",
    "**같은 숫자에서 세 개의 다른 조치가 나오므로, 점수만 보고 자동으로 처리하는 경로는 만들 수가 없습니다.**",
    "**점은 한 마리도 움직이지 않았습니다.**",

    # ══ [R2 신설] 2차 개선 R1 의 FAIL·지적 수정분 — 되돌리면 그 FAIL 이 그대로 되살아난다 ══
    # FAIL: 다섯 자산 caption 통째 소실. 문면은 REQUIRED_CAPTIONS 가 글자 단위로 지킨다.
    # 지적 2: `min_samples` 한국어 풀이 — 전문 용어는 처음 나올 때 일상어로 먼저(BRIEF §0)
    # 풀이 **자체**를 못 박는다. `**최소 이웃 수**` 만 걸면 뒤 블록의 재호출이
    # 대신 통과시켜 주어, 정작 첫 등장의 일상어 풀이가 지워져도 통과한다(재현 H 로 실증).
    "**반경**과 **최소 이웃 수**(그 반경 안에 몇 마리가 있어야 무리로 볼 것인가)",
    "화면이 말한 그 **최소 이웃 수**가 코드에서는 `min_samples = 6`이고",
    # 지적 3: 起의 요청 번호축 ↔ 承3·承4 를 다시 잇는다(작업 번호/요청 번호 혼용 제거)
    "**두 요청 가운데 첫 번째**",
    "두 번째 요청",
    # 지적 4: `왼쪽 빨간 상자`를 소개 없이 부르던 것 — 이름을 붙였다.
    #   R2 는 `검토 후보` 를 썼는데 그것은 도식 **아래 요약 타일** 라벨이었다.
    #   윗줄 상자에 실제로 그려지는 글자는 `이상 후보 P8` 이다(R3 에서 정정, 위 ⑺-b 참조).
    # FAIL 본문: `projection-preserves-what` 은 캡션·본문 어디에도 조작 신호가 없었다
    "**다음 상태로 넘어가 같은 열 마리가 어떻게 모이는지 나란히 비교해 보십시오.**",
]

# ─────────────────────────────────────────────────────────────────────────────
# C-2. [R2 신설] 7절이 더는 부르지 않지만 **6절 자체 골격**이라 지울 수 없는 것.
#      근거만 CITED_BY_DOWNSTREAM → 여기로 옮겼다(보호 강도는 동일).
#      각 항목에 6절 어디가 쓰는지 적는다.
# ─────────────────────────────────────────────────────────────────────────────
STRUCTURAL_ANCHORS_EX_CITED = [
    # 起 b0 훅이 이 절의 목적으로 선언하고 結 b48 이 회수한다
    "결과를 무엇으로 믿을지",
    # 轉 b40 "정답 열 없이 계산된 값" 논증이 네 숫자를 한자리에 모아 세운다.
    # 하나라도 빠지면 그 문단이 "숫자를 여럿 읽었습니다"라 해 놓고 셋만 든다.
    "88.0%",
    "묶음 크기",
    "15 · 15 · 15",
    "이상 후보 `2`개",
    # 結 b50 이 이 절의 구멍을 정답 열 있는 계약으로 넓히는 전환점
    "정답 열이 멀쩡히 있고 채점도 되는 계약에서도 똑같습니다",
    # 轉 b45 목록 3번 — 정답 열 없이 셀 수 있는 값의 두 번째 예
    "묶음이 서로 얼마나 떨어져 있는지",
    # 承1 세 작업 표의 행 이름. 1절이 준 이름을 이 절이 ① 자리로 확장한다
    "차원 축소",
    "군집",
    "이상 탐지",
]

# ─────────────────────────────────────────────────────────────────────────────
# C. 하류도 검수도 부르지 않지만 지우면 학습 목표에 못 닿는 골격
# ─────────────────────────────────────────────────────────────────────────────
STRUCTURAL_ANCHORS = [
    "어디에 쓰이나요?",                       # ml-track v2 훅 라벨
    "이거 잘 되고 있는 겁니까?",               # 起의 장면
    "몇 개 유형으로 나눠 주세요",               # 세 요청 ②
    "두 축짜리 지도처럼",                      # 세 요청 ③
    "무엇을 비슷하다고 볼 것인가",              # 군집이 ① 자리에 넣는 것
    "**무엇을 지킬** 것인가",                   # 차원 축소
    "무엇을 **평소**로 볼 것인가",              # 이상 탐지
    "잘못 골라도 **아무 일도 일어나지 않습니다.**",   # 정답 열과의 결정적 차이
    "**자를 바꿔도 견디는가**",                 # 검증의 성격 전환(結이 회수)
    "여러 열을 섞어 만든 새로운 방향",           # 1절 → 6절 承4 의 출발점(1절 2차 개선이 깨뜨렸던 앵커)
    "**차원 축소는 압축이 아닙니다.**",
    "남은 것은 좌표뿐",
    "**틀렸다**는 뜻이 아닙니다",               # 轉 오해② 의 축
    "ml-01-05-scale-neighbor",                 # 실습 셀 호출
    "ml-01-05-anomaly-candidate",
    # 실습 셀 `static_output` 다섯 줄 — 본문과 글자 단위로 일치해야 한다(R1 §F2)
    "raw nearest: P2 50.27",
    "scaled nearest: P7 0.296",
    "median mass: 3650",
    "review candidate: P8 4675 1025",
    "decision: 원본과 집단 맥락 확인 필요",
    # 承2 도입 — 단위가 다르면 무슨 일이 생기는가(구체 예). 블록 삭제 돌연변이가 뚫었다
    "같은 저울에 올라갑니다",
    # 承3 도입 — 이 절이 군집에서 새로 보는 것. 블록 삭제 돌연변이가 뚫었다
    "사람이 정하는 것이 묶음 수 하나가 아니고",
    # 접기로 옮겨도 되는 것 — 소실만 금지(접기 블록 **통째 삭제**가 통과하던 구멍을 막는다)
    "이름을 붙였다고 그 묶음이 정말 그런 사람들이라는 보장이 생기지도 않습니다",
    "우리가 고른 그림",
    "그 모델은 앞으로 영원히 좌표 두 개만 보게 됩니다",
    # [R2] 접기 해제분 — 하한 미달(93자·120자)이라 주 흐름으로 되돌렸다. 이제 주 흐름에서만 통과한다.
    "묶을 때 쓰는 거리(KMeans·DBSCAN)는 두 행의 값 차이를 그대로 제곱해 더합니다.",
    "'더 잘 묶기'가 아니라 '다른 것을 묶기'입니다",

    # ══ [R2 신설] 검증이 지적한 게이트 사각 — 줄 단위 삭제 18건 중 9건이 통과하던 자리 ══
    # ⑴ 다섯 가지 확인의 개별 항목. 4·5번이 지워져도 통과했다 →
    #    같은 블록이 `정리하면 다섯 가지인데`라 해 놓고 셋만 나열하게 되고,
    #    b50 과 7절 b1 의 `다섯 가지 확인`이 동시에 허위가 되며,
    #    바로 다음 블록의 `넷째와 다섯째가…`가 없는 항목을 가리킨다.
    "정리하면 다섯 가지인데",
    "1. **자를 바꿔 봅니다.**",
    "2. **표본과 seed를 바꿔 봅니다.**",
    "3. **숫자로 셀 수 있는 것을 셉니다.**",
    "4. **담당자가 설명할 수 있는지 봅니다.**",
    "5. **행동이 갈리는지 봅니다.**",
    # 목록 2번은 `위 지도의 seed 비교가 **그 실험이었습니다**`라고 과거형으로 쓴다.
    # 학습자가 그 상태를 실제로 열어 봤어야 정직한 문장이므로 캡션과 짝으로 지킨다.
    "위 지도의 `seed 비교`가 그 실험이었습니다",
    # ⑵ 承1 세 작업 표 — 통째 삭제가 통과했다. 세 행을 각각 못 박는다.
    "| 군집 | 무엇을 비슷하다고 볼 것인가 · 몇 덩어리로 볼 것인가 |",
    "| 차원 축소 | 두 축으로 줄일 때 **무엇을 지킬** 것인가 |",
    "| 이상 탐지 | 무엇을 **평소**로 볼 것인가 |",
    # ⑶ 상태 문단 결론 문장 — 라벨만 남고 판단이 사라지던 구멍(R1 에서 7건 막고 3건 남았다)
    "**묶음 수는 사람이 넣지 않아도 결과로 나옵니다.**",
    "`7`마리만 이 지도에서도 이웃으로 남습니다",
    "`10` 모두 지킵니다",

    # ⑷ [줄 단위 돌연변이가 새로 드러낸 것] 표의 **머리 행과 구분선**.
    #    구분선 한 줄이 지워지면 마크다운이 표로 렌더되지 않아 세 행이 통째로 산문이 된다.
    "| | ② 학습 행의 열쇠 | ④ 서빙 응답의 모양 |",
    "|---|---|---|",
    # (구분선은 **머리 행과 붙여** 못 박는다 — `|---|---|` 는 `|---|---|---|` 의
    #  부분문자열이라 단독으로 걸면 다른 표가 대신 통과시켜 준다. 돌연변이가 잡아냈다.)
    "| 작업 | ① 자리를 대신하는 사람의 선택 |\n|---|---|",
    # ⑸ 접기에서 주 흐름으로 되돌린 세 항목 — 1번만 앵커돼 2·3번이 지워져도 통과했다
    "- 두 축을 고를 때 보는 흩어진 정도(PCA)도 값의 크기를 그대로 씁니다.",
    "- 중심에서 얼마나 떨어졌는지(이상 후보)도 마찬가지입니다.",
    # [R3] 목록을 주장과 결론 사이로 되돌리자 **결론 줄**이 홀로 남아 사각이 됐다.
    #      이 줄이 承2 전체의 착지점이다(`스케일이 셋보다 먼저 온다`).
    "값이 크면 큰 대로 받으므로 **어떤 단위의 숫자를 넣을 것인가**가 셋 전부의 앞에 옵니다.",
    # [R3] `cluster_id` 접기의 여는 질문과 그 답 — 접기의 값 자체다(COLLAPSIBLE 과 짝)
    "그러면 **무엇을 대신 보내야 합니까.**",
    "받아 가는 쪽에 필요한 것은 **번호가 아니라 각 묶음이 어떤 무리인가**입니다",
    "**같은 번호가 같은 무리를 가리킨다는 보장이 없습니다**",
    # ⑹-a [리더 통지] 1절 개정 대응 — `1절 연습 세 번째 문항`이 가리킬 대상이 사라졌다.
    #     새 지시어는 1절 blk36 의 판정(`아무리 기다려도 생기지 않는 정답`)을 부른다.
    #     아래 UPSTREAM_MUST / UPSTREAM_GONE 이 1절 쪽 실재를 매번 되읽어 확인한다.
    "1절이 **아무리 기다려도 생기지 않는 정답**의 예로 든 그 문장 그대로",

    # ⑹ [R2 가 스스로 낸 구멍] 承3 도입에 `우리 고객을 몇 개 유형으로 나눠 주세요`를 넣자
    #    起 b2 의 같은 문면이 지워져도 통과하게 됐다. 起 쪽은 **인용 줄 전체**로 못 박는다.
    "> 마케팅 팀: \"우리 고객을 몇 개 유형으로 나눠 주세요.\"",
    "> 분석 팀: \"고객마다 열이 여든 개인데",
    # ⑺ 자산 해설의 **도입 줄** — 화면을 어떻게 볼지 세우는 줄이라 지워지면 뒤 상태 문단이
    #    무엇을 가리키는지 알 수 없게 된다(캡션과 짝을 이루는 조작·시선 지시).
    # ⑺-b [R2 검증 지적] 承1 도입 줄. 세 이름·1절 역참조·`이상 점수가 셋 중 마지막`이
    #     통째로 사라져도 **아래 표 세 행이 대신 통과시켰다** — 부분문자열 별칭과 같은 구조다.
    "덩어리를 찾는 **군집**(clustering)",
    "축을 찾는 **차원 축소**(dimensionality reduction)",
    "튀는 값을 찾는 **이상 탐지**(anomaly detection)",
    "앞 절의 `이상 점수` 계약이 셋 가운데 마지막 것입니다.",
    # [R3] 이 절이 스스로를 부르는 이름 — 확정본 각 1회였는데 R1 압축이 0회로 만들었다
    "**비지도학습**(unsupervised learning)",
    "**지도학습**",
    # [R3] `anomaly-to-review` 윗줄 상자의 **화면 실재 문자열**. `검토 후보`(도식 아래
    #      요약 타일 라벨)로 되돌리면 학습자가 윗줄에서 찾을 수 없는 이름이 된다.
    "빨간 `이상 후보 P8` 상자",
    "`원본 기록 확인`·`집단 맥락 확인`",
    # [R3] 압축 명제의 발판 — 화면 어느 줄인지 직접 인용으로 지목한다
    "`지도에서 원래 표로 돌아가는 길은 없습니다`",
    "① 한 칸만 열고 닫아 봅니다",
    "점 구름 하나에 세 가지 자를 차례로 대 봅니다",
    "빨간 점이 기준 개체이고 파란 점 열 마리는",
    # ⑻ 논증의 **마디 줄** — 줄 단위 삭제로 통째로 사라지던 것들. 문장 앵커가 있어도
    #    같은 문자열이 표·목록에 또 있으면 그쪽이 대신 통과시켜 준다(부분문자열 별칭).
    "앞 절의 세 계약이었다면 정답 열을 꺼내 세면 됐습니다",
    "**④는 더 크게 갈립니다.**",
    "**무엇을 비슷하다고 볼 것인가.** 이것은 데이터에서 나오지 않습니다. 사람이 고릅니다.",
    "셋 다 주어가 사람입니다.",
    "①이 하던 일은 앞 절의 표현으로 **무엇과 견줄 값인가**였습니다",
    "정답 열은 **틀리면 데이터가 알려 줍니다**",
    "그런데 셋보다 **먼저** 정해지는 것이 하나 있고",
    "두 줄이 위 화면의 두 상태입니다.",          # 셀 ↔ 자산 1:1 대응(§H 가 typed 출력을 거부한 근거)
    "**정답 열을 지우고 돌렸는데 세 무리가 그대로 나왔습니다.**",   # 덫 해체 3근거의 도입
    "**\"무엇을 지키기로 하고 줄였습니까\"**",
    "**\"정답이 없으니 평가도 없다.\"**",         # 轉이 해체하는 덫 문장
    "**\"그럼 사람이 보고 판단하면 되겠네요.\"**",  # 轉의 전환점(짝 앵커는 REVIEW_FIXES 에)
    "①이 똑같이 비어 있어도 **그 자리를 대신한 자가 다르므로** ②도 ④도 달라집니다",
    # 7절로 넘기는 마지막 줄 — 지워지면 이 장의 마지막 연결이 끊긴다
    "어떤 숫자든 **무엇과 견줄지 정해 두지 않으면 읽을 수 없습니다.** 다음 절이 그 견줄 것을 세웁니다.",

    # ══ [R2 신설] 접기 안 — 통째 삭제만 금지(아래 COLLAPSIBLE 과 짝) ══
    "그 열의 양 끝값 두 개가 폭을 정합니다",
    "seed 를 바꿔 여러 장을 함께 싣거나",
    "원본 4행은 네 측정값이 통째로 비어 있어 빠졌고",
    "333행",
    "333행 기준과는 다른 셈법",
]

# 접기 안에 있어도 되는 것 (소실만 금지 — content-refinement §4 `MAIN_OR_COLLAPSE`)
COLLAPSIBLE = {
    "이름을 붙였다고 그 묶음이 정말 그런 사람들이라는 보장이 생기지도 않습니다",
    "우리가 고른 그림",
    "그 모델은 앞으로 영원히 좌표 두 개만 보게 됩니다",
    "나이 1살과 혈압 1 mmHg를 같은 무게로 둘 이유가 있습니까?",
    # [R2] 데이터 카드의 **셈법 상세**를 참조 데이터 접기로 옮겼다.
    # 주 흐름에는 성격 고지(Palmer Penguins · CC0 · 9행 · 45마리 합성)만 남는다.
    "333행",
    "333행 기준과는 다른 셈법",
    "원본 4행은 네 측정값이 통째로 비어 있어 빠졌고",
    "그 열의 양 끝값 두 개가 폭을 정합니다",
    "seed 를 바꿔 여러 장을 함께 싣거나",
    "그러면 **무엇을 대신 보내야 합니까.**",
    "받아 가는 쪽에 필요한 것은 **번호가 아니라 각 묶음이 어떤 무리인가**입니다",
    "**같은 번호가 같은 무리를 가리킨다는 보장이 없습니다**",
}

# ─────────────────────────────────────────────────────────────────────────────
# C-3. [R2 신설] 캡션 계약 — 이번 라운드 FAIL 의 직접 사유.
#      캡션은 `ConceptFlow.tsx` 에서 시각자료 프레임 바로 아래·해설 바로 위에
#      **가운데 정렬 굵은 primary 한 줄**로 렌더된다. 이 절의 논지가
#      "확인은 결과를 들여다봐서가 아니라 자를 흔들어 봐서 합니다"이고
#      흔들어 볼 자리가 이 다섯 화면뿐이므로, 캡션은 장식이 아니라 **조작 지시**다.
#      → 존재만이 아니라 **문면까지** 못 박는다(임의 문자열로 바꿔 넣어도 실패해야 한다).
# ─────────────────────────────────────────────────────────────────────────────
REQUIRED_CAPTIONS = {
    "labels-hidden-scatter":
        "두 버튼을 오가며 사라지는 것과 남는 것을 나눠 보세요",
    "scaling-changes-neighbor":
        "두 상태를 오가며 P1의 최근접이 누구인지, 그리고 막대의 색이 어떻게 바뀌는지 보세요",
    "clustering-assumptions":
        "세 버튼을 오가며 같은 점 구름에서 묶음과 이상 후보가 어떻게 달라지는지 보세요",
    "projection-preserves-what":
        "세 버튼을 오가며 이웃 유지율 숫자와 뭉치의 배치를 함께 보세요 — "
        "마지막 `seed 비교`까지 눌러야 아래 이야기가 이어집니다",
    "anomaly-to-review":
        "세 사례를 오가며 위쪽 숫자는 그대로인 채 아래 결론이 어떻게 갈리는지 보세요",
}
# 캡션이 조작 지시인지 — 문면을 바꾸더라도 이 가운데 하나는 들어 있어야 한다
CAPTION_VERBS = ("오가며", "눌러", "보세요", "보십시오", "비교해")

# 접기 크기 하한 (BRIEF §5-6, 2026-07-30 사용자 지시).
# 보이는 글자(공백·마크다운 기호 제외) 기준이며 **title 은 빼고 본문만** 센다.
COLLAPSE_MIN_CHARS = 300

# 제목 계약(BRIEF §5-6) — 제목은 **열면 무엇이 나오는지**를 말해야 한다.
# R2 검증이 "title 을 `(심화)` 로 바꿔도 통과한다"를 사각으로 지적했다.
BARE_TITLE_TOKENS = ("(심화)", "심화", "더 보기", "더보기", "참고", "자세히",
                     "부록", "보충", "추가 설명", "읽을거리", "note", "Note")
REQUIRED_COLLAPSE_TITLES = {
    "(원자료) 아홉 행은 344행 가운데 어느 아홉이고, 왜 P4가 없는가",
    "자를 고를 때 도메인에 물어야 하는 것 · 그리고 0~1 맞추기가 눌러 버리는 경우",
    "예시 더 보기 — `cluster_id`를 받아 가는 쪽에는 무엇이 필요한가",
    "그래서 실무에서 갈리는 것 · 그리고 seed 를 골라잡는 위험",
}

# ─────────────────────────────────────────────────────────────────────────────
# D. 개수 하한 — 5절이 문장 단위 돌연변이로 발견한 구멍을 막는다.
#    앵커가 起와 結 두 곳에 있으면 한쪽이 통째로 지워져도 통과한다.
# ─────────────────────────────────────────────────────────────────────────────
STRUCTURE_MIN = {
    "한 줄 정리": 3,
    "###": 5,
    # 起가 던지고 結이 회수하는 두 질문 — **쌍으로** 있어야 성립한다
    "빈 자리에는 무엇이 들어옵니까?": 2,
    "들어온 것을 무엇으로 믿습니까?": 2,
    # 데이터의 성격 고지(실측 9행 / 합성 45마리)는 카드와 자산 해설 **양쪽**에 있어야 한다.
    # 한쪽만 남으면 "합성값을 실측처럼 읽는다"는 R3 지적이 되살아난다.
    "교육용 합성": 3,
    # 세 계약 목록은 起 표 · 承 · 結 세 곳에서 개수·문면이 같아야 한다(R1 §F2)
    "cluster_id": 3,
}

VIZ_BOUND = [
    "labels-hidden-scatter",        # R3 [치명] 채널 분리 + 덫 해체 블록이 이 화면을 가리킨다
    "scaling-changes-neighbor",     # 承2 전체의 근거 · 실습 셀 1 과 짝
    "clustering-assumptions",       # 7절 b1 이 `15 · 15 · 15` 와 `이상 후보 2개`를 **화면**으로 부른다
    "projection-preserves-what",    # 7절 b1 이 `84.0%` · `88.0%` 를 **화면**으로 부른다
    "anomaly-to-review",            # 轉 오해② 의 근거 · 실습 셀 2 와 짝
]
CELLS = ["ml-01-05-scale-neighbor", "ml-01-05-anomaly-candidate"]

# `**[라벨]**` ↔ 버튼 label (visualization-standard §6). index.json 의 `states` 가 비어 있어
# **생성된 HTML 에서 되읽는다**(스냅샷을 굽지 않는다 — content-refinement §5).
VIZ_DIR = ("/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/problem-design/visualizations")
INDEX = VIZ_DIR + "/index.json"


def _button_labels(vid):
    import pathlib
    h = pathlib.Path(f"{VIZ_DIR}/{vid}.html").read_text(encoding="utf-8")
    labs = [re.sub("<[^>]+>", "", b).strip()
            for b in re.findall(r"<button[^>]*>(.*?)</button>", h, re.S)]
    if labs:
        return labs
    # anomaly-to-review 는 버튼을 JS 배열(`{ id:'…', label:'…' }`)에서 만든다
    arr = re.findall(r"""label\s*:\s*['"]([^'"]+)['"]""", h)
    if not arr:
        raise SystemExit(f"[gate] {vid}: 버튼 label 을 찾지 못했다 — 검사 공백이 생긴다")
    return arr


VIZ_STATE_LABELS = {v: _button_labels(v) for v in VIZ_BOUND}


def collect(sec, include_collapse=False):
    """주 흐름 문자열. include_collapse=True 면 접기 안까지 포함."""
    out = []

    def walk(blocks, inside):
        for b in blocks:
            if b.get("type") == "collapse":
                if include_collapse:
                    out.append(b.get("title", ""))
                walk(b.get("blocks", []), True)
                continue
            if inside and not include_collapse:
                continue
            for k in ("body_md", "explanation_md", "caption", "katex"):
                v = b.get(k)
                if isinstance(v, str):
                    out.append(v)
    walk(sec["body"]["flow"], False)
    return "\n".join(out)


def check(sec, verbose=True):
    main = collect(sec, include_collapse=False)
    full = collect(sec, include_collapse=True)
    fails = []
    for label, lst in (("하류 인용", CITED_BY_DOWNSTREAM),
                       ("검수 반영분", REVIEW_FIXES),
                       ("골격", STRUCTURAL_ANCHORS),
                       ("골격(하류 인용에서 강등)", STRUCTURAL_ANCHORS_EX_CITED)):
        for s in lst:
            hay = full if s in COLLAPSIBLE else main
            if s not in hay:
                fails.append(f"[{label}] 소실: {s[:70]}")
    for s, n in STRUCTURE_MIN.items():
        c = main.count(s)
        if c < n:
            fails.append(f"[구조] `{s}` {c}회 < 최소 {n}회")

    # ── viz 배치 · 순서 · 셀 결속 ────────────────────────────────────────────
    vizzes, order = [], []

    def wv(blocks):
        for b in blocks:
            if b.get("type") == "visual":
                vizzes.append(b["viz"])
            if b.get("type") == "collapse":
                wv(b.get("blocks", []))
    wv(sec["body"]["flow"])
    for v in VIZ_BOUND:
        if v not in vizzes:
            fails.append(f"[구조] viz 배치 해제됨: {v}")
    for c in CELLS:
        if c not in main:
            fails.append(f"[구조] 실습 셀 호출 소실: {c}")

    # R3 [중대] — 도메인 전환 다리와 데이터 카드가 **첫 그림 앞**에 와야 한다
    first_vis = next((i for i, b in enumerate(sec["body"]["flow"])
                      if b.get("type") == "visual"), 10 ** 9)
    pre = "\n".join(b.get("body_md", "") for b in sec["body"]["flow"][:first_vis]
                    if b.get("type") != "collapse")
    for s in ("그 숫자가 구매액이든 부리 길이든", "Palmer Penguins", "네 측정값이 모두 있는 9행"):
        if s not in pre:
            fails.append(f"[구조] 첫 그림보다 뒤로 밀림(R3 중대 재발): {s}")

    # visualization-standard §6 — 상태 문단 라벨이 버튼 label 과 글자 그대로 일치
    for b in sec["body"]["flow"]:
        if b.get("type") != "visual":
            continue
        for lab in VIZ_STATE_LABELS.get(b["viz"], []):
            if f"**[{lab}]**" not in b.get("body_md", ""):
                fails.append(f"[구조] {b['viz']} 상태 문단 누락: **[{lab}]**")

    # ── [R2 신설] ① 캡션 계약 ────────────────────────────────────────────────
    #    R1 은 캡션을 주 흐름 글자 수에 합산만 하고 **존재를 요구하지 않아**
    #    다섯 블록에서 통째로 사라진 것을 잡지 못했다. 존재·문면·성격을 모두 본다.
    seen_caps = 0
    for b in sec["body"]["flow"]:
        if b.get("type") != "visual":
            continue
        vid = b.get("viz")
        cap = b.get("caption")
        if not isinstance(cap, str) or not cap.strip():
            fails.append(f"[캡션] {vid}: caption 이 없다(FAIL 재발) — 조작 지시가 사라진다")
            continue
        seen_caps += 1
        want = REQUIRED_CAPTIONS.get(vid)
        if want is not None and cap != want:
            fails.append(f"[캡션] {vid}: 문면 불일치 — 임의 문자열로 바뀌었다\n"
                         f"        기대: {want}\n        실제: {cap}")
        if not any(v in cap for v in CAPTION_VERBS):
            fails.append(f"[캡션] {vid}: 조작 지시가 아니다(동사 없음) :: {cap}")
    _ncol = sum(1 for b in sec["body"]["flow"] if b.get("type") == "collapse")
    if _ncol != len(REQUIRED_COLLAPSE_TITLES):
        fails.append(f"[접기] 개수 {_ncol} != 계약 {len(REQUIRED_COLLAPSE_TITLES)}")
    if seen_caps != len(REQUIRED_CAPTIONS):
        fails.append(f"[캡션] 캡션이 붙은 시각자료 {seen_caps} != {len(REQUIRED_CAPTIONS)}")

    # 전문 용어 풀이는 **첫 등장보다 앞**에 있어야 한다(BRIEF §0)
    _g = main.find("최소 이웃 수")
    _m = main.find("min_samples")
    if _m >= 0 and (_g < 0 or _g > _m):
        fails.append("[용어] `min_samples` 가 한국어 풀이(`최소 이웃 수`)보다 먼저 나온다")

    # ── [R2 신설] ② body 하위 키 — 확정본에 있던 키의 무단 삭제를 막는다 ─────────
    for k in ("katex", "citations", "flow"):
        if k not in sec["body"]:
            fails.append(f"[스키마] body.{k} 소실 — 확정본에 있던 키다")

    # ── [R2 신설] ③ 접기 존재 이유 계약 (BRIEF §5-6) ─────────────────────────
    #    하한: 본문 보이는 글자 300자 이상 **또는** 표·시각자료·코드를 품을 것.
    _md = re.compile(r"<[^>]+>|[*`|#>\[\]()_~-]|\s")
    for b in sec["body"]["flow"]:
        if b.get("type") != "collapse":
            continue
        title = (b.get("title") or "").strip()
        if not title:
            fails.append("[접기] title 없음 — 열면 무엇이 나오는지 말해야 한다")
        elif title in BARE_TITLE_TOKENS or len(_md.sub("", title)) < 8:
            fails.append(f"[접기] 빈 라벨 제목 — 열면 무엇이 나오는지 말해야 한다 :: {title}")
        elif title not in REQUIRED_COLLAPSE_TITLES:
            fails.append(f"[접기] 제목 문면 불일치(계약 밖) :: {title}")
        kids = b.get("blocks") or []
        if any(k.get("type") == "collapse" for k in kids):
            fails.append(f"[접기] 중첩 접기: {title}")
        n = sum(len(_md.sub("", k.get("body_md") or "")) for k in kids)
        rich = any(k.get("type") in ("visual", "code", "formula") for k in kids) or \
            any("|---" in (k.get("body_md") or "") for k in kids)
        if n < COLLAPSE_MIN_CHARS and not rich:
            fails.append(f"[접기] 하한 미달 {n}자 < {COLLAPSE_MIN_CHARS}자, "
                         f"표·시각자료·코드도 없음 — 주 흐름에 넣거나 지운다 :: {title}")
        # 접기 안의 시각자료도 [시각→설명] 단위를 지켜야 한다(단언 13)
        for k in kids:
            if k.get("type") == "visual" and not (k.get("body_md") or "").strip():
                fails.append(f"[접기] 시각자료에 해설 없음: {k.get('viz')} in {title}")

    # ── [R2 신설] ④ 상류(1절) 인용 대상의 실재 — 짐작으로 가리키지 않는다 ────────
    #    이 장에서 하류가 상류를 잘못 옮긴 사고가 여러 번 났다. 1절 스테이징이 있으면
    #    그쪽을, 없으면 병합된 정본 1절을 되읽어 대조한다.
    import os as _os
    _p01 = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                         "01-what-is-machine-learning.json")
    if _os.path.exists(_p01):
        _s01, _src01 = json.load(open(_p01, encoding="utf-8")), "1절 스테이징"
    else:
        _c = json.load(open(_os.path.join(_os.path.dirname(INDEX), "..", "concept.json"),
                            encoding="utf-8"))
        _s01 = [x for x in _c["sections"] if x["id"] == "what-is-machine-learning"][0]
        _src01 = "1절 정본"
    _t01 = collect(_s01, include_collapse=True)
    for _m in ('"우리 고객을 몇 개 유형으로 나눠 주세요"', "아무리 기다려도 생기지 않는 정답"):
        if _m not in _t01:
            fails.append(f"[상류 인용] {_src01}에 없다 — 6절이 없는 것을 가리킨다 :: {_m}")
    for _g in ("연습 세 번째 문항", "### 연습"):
        if _g in _t01:
            fails.append(f"[상류 인용] {_src01}에 `{_g}`가 되살아났다 — 지시어를 되돌릴지 판단하라")
    if "1절 연습" in main or "세 번째 문항" in main:
        fails.append("[상류 인용] 1절에 없는 `연습`/`세 번째 문항`을 아직 가리킨다")

    # 불변(id·title·binds_cells)
    if sec["id"] != "learning-without-labels":
        fails.append("[구조] 섹션 id 변경")
    if sec["title"] != "레이블이 없을 때 — 군집·차원축소·이상탐지":
        fails.append("[구조] 섹션 title 변경")
    if sorted(sec.get("binds_cells", [])) != sorted(CELLS):
        fails.append("[구조] binds_cells 변경")

    # 보고서에 적는 `max_height_px` 는 index.json 에서 되읽는다(BRIEF §5-4 규율 5)
    idx = {i["id"]: i for i in json.load(open(INDEX))["items"]}
    from collections import Counter
    types = dict(Counter(i["type"] for i in idx.values()))
    if types != {"interactive": 35} or len(idx) != 35:
        fails.append(f"[공유파일] index.json 불변식 깨짐: {types} / {len(idx)}건")
    for v in VIZ_BOUND:
        if idx.get(v, {}).get("bound_section") != "learning-without-labels":
            fails.append(f"[공유파일] {v} bound_section 이탈")

    if verbose:
        for f in fails:
            print("FAIL", f)
    return fails


def _sentences(text):
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}", text)
    return [p for p in parts if len(p.strip()) >= 12]


def mutate(path):
    raw = json.load(open(path))
    base = check(raw, verbose=False)
    print(f"원본: {'통과' if not base else str(len(base)) + '건 실패'}")

    # ① 블록 삭제 돌연변이 (접기 블록 통째 삭제 포함)
    blind_b, tot_b = [], 0
    flow = raw["body"]["flow"]
    for i, b in enumerate(flow):
        if b.get("type") == "text" and b.get("body_md", "").strip().startswith("<br>"):
            continue
        tot_b += 1
        m = json.loads(json.dumps(raw))
        del m["body"]["flow"][i]
        if len(check(m, verbose=False)) <= len(base):
            blind_b.append((i, b.get("type"),
                            (b.get("body_md") or b.get("title") or "")[:46].replace("\n", " ")))
    print(f"블록 삭제 돌연변이 {tot_b}건 → 사각 {len(blind_b)}건")
    for i, t, s in blind_b:
        print(f"   사각 blk{i} [{t}] {s}")

    # ② 문장 삭제 돌연변이 — 5절 실측: 블록 29건 중 사각 6 vs 문장 187건 중 사각 120
    blind_s, tot_s = [], 0

    def targets(blocks, path_):
        for i, b in enumerate(blocks):
            if b.get("type") == "collapse":
                yield from targets(b.get("blocks", []), path_ + [i])
                continue
            yield (path_ + [i], b)

    for p_, b in targets(flow, []):
        txt = b.get("body_md")
        if not isinstance(txt, str) or txt.strip().startswith("<br>"):
            continue
        for s in _sentences(txt):
            tot_s += 1
            m = json.loads(json.dumps(raw))
            node = m["body"]["flow"]
            for k in p_[:-1]:
                node = node[k]["blocks"]
            node[p_[-1]]["body_md"] = txt.replace(s, "", 1)
            if len(check(m, verbose=False)) <= len(base):
                blind_s.append((p_, s[:56].replace("\n", " ")))
    print(f"문장 삭제 돌연변이 {tot_s}건 → 사각 {len(blind_s)}건")
    for p_, s in blind_s:
        print(f"   사각 blk{p_} :: {s}")

    # ③ [R2 신설] **줄 단위 삭제** — 검증자가 독립으로 돌려 18건 중 9건 사각을 냈다.
    #    문장 분리기(`(?<=[.!?])\s+`)는 한국어 종결(`…입니다.`) 뒤 개행을 못 잘라
    #    표의 한 행 · 목록의 한 항목 · blockquote 한 줄이 대상에 들어오지 않았다.
    blind_l, tot_l = [], 0
    for p_, b in targets(flow, []):
        txt = b.get("body_md")
        if not isinstance(txt, str) or txt.strip().startswith("<br>"):
            continue
        lines = txt.split("\n")
        for li, ln in enumerate(lines):
            if len(ln.strip()) < 8:
                continue
            tot_l += 1
            m = json.loads(json.dumps(raw))
            node = m["body"]["flow"]
            for k in p_[:-1]:
                node = node[k]["blocks"]
            node[p_[-1]]["body_md"] = "\n".join(lines[:li] + lines[li + 1:])
            if len(check(m, verbose=False)) <= len(base):
                blind_l.append((p_, ln[:60].replace("\n", " ")))
    print(f"줄 삭제 돌연변이 {tot_l}건 → 사각 {len(blind_l)}건")
    for p_, s in blind_l:
        print(f"   사각 blk{p_} :: {s}")

    # ④ [R2 신설] **캡션 돌연변이** — 이번 FAIL 을 재현한다.
    #    (a) caption 키 삭제 (b) 임의 문자열로 치환. 둘 다 반드시 실패해야 한다.
    blind_c, tot_c = [], 0
    for i, b in enumerate(flow):
        if b.get("type") != "visual":
            continue
        for kind, mut in (("삭제", None), ("임의 문자열", "그림 1. 군집 결과")):
            tot_c += 1
            m = json.loads(json.dumps(raw))
            if mut is None:
                m["body"]["flow"][i].pop("caption", None)
            else:
                m["body"]["flow"][i]["caption"] = mut
            if len(check(m, verbose=False)) <= len(base):
                blind_c.append((i, b.get("viz"), kind))
    print(f"캡션 돌연변이 {tot_c}건 → 사각 {len(blind_c)}건")
    for i, v, k in blind_c:
        print(f"   사각 blk{i} {v} :: {k}")

    # ⑤ [R2 신설] **접기 통째 삭제** 돌연변이(접기 안 앵커 소실 탐지)
    blind_col, tot_col = [], 0
    for i, b in enumerate(flow):
        if b.get("type") != "collapse":
            continue
        tot_col += 1
        m = json.loads(json.dumps(raw))
        del m["body"]["flow"][i]
        if len(check(m, verbose=False)) <= len(base):
            blind_col.append((i, b.get("title")))
    print(f"접기 삭제 돌연변이 {tot_col}건 → 사각 {len(blind_col)}건")
    for i, t in blind_col:
        print(f"   사각 blk{i} :: {t}")

    tot = tot_b + tot_s + tot_l + tot_c + tot_col
    bl = len(blind_b) + len(blind_s) + len(blind_l) + len(blind_c) + len(blind_col)
    print(f"\n합계 {tot}건 → 사각 {bl}건")
    return blind_b, blind_s, blind_l, blind_c, blind_col


_VIS = re.compile(r"<[^>]+>|[*`|#>\[\]()_~-]|\s")


def measure(sec):
    """[R2] 리더 정본 자에 맞춰 **보이는 글자**로 센다(공백·마크다운 기호 제외).
    R1 은 raw len 을 써서 보고 수치가 리더 계량과 어긋났다."""
    flow = sec["body"]["flow"]

    def vis(s):
        return len(_VIS.sub("", s or ""))

    body = coll = nv = 0
    for b in flow:
        if b.get("type") == "collapse":
            coll += sum(vis(x.get("body_md")) for x in b.get("blocks", []))
            continue
        if b.get("type") == "visual":
            nv += 1
        # caption 은 **세지 않는다**. 분량 지표에 넣으면 지울 유인이 생긴다
        # (그것이 R1 FAIL 의 배경이었다). 캡션은 REQUIRED_CAPTIONS 가 따로 지킨다.
        body += vis(b.get("body_md"))
    return body, coll, nv


if __name__ == "__main__":
    p = sys.argv[1]
    sec = json.load(open(p))
    if "--mutate" in sys.argv:
        mutate(p)
        sys.exit(0)
    f = check(sec)
    n, coll, nv = measure(sec)
    print(f"\n주 흐름 {n}자 · 접기 {coll}자 · visual {nv} · 셀 2 → "
          f"{n/600 + nv*1.0 + 2*2.5:.1f}분")
    print("PASS" if not f else f"FAIL {len(f)}건")
    sys.exit(1 if f else 0)
