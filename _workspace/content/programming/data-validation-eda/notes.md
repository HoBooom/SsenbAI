# notes — programming/data-validation-eda (9장 데이터 검증과 EDA 리포트)

## 2026-07-19 9장 개념 본문 저작

산출물: `concept.json` 6절 + frames viz 6종(17프레임) + 소스 8개.
`notebook.json`은 스펙 §6에 따라 저작하지 않았다(스키마 블로커).
`lesson.json`의 `metadata.status`만 `draft` → `in_review`로 변경.

### 장 전체를 관통하는 예제 데이터

한 데이터셋(`orders`, 주문 200건 × 8컬럼)을 §1에서 만들어 §6까지 그대로 이어 쓴다.
시드 `np.random.default_rng(42)` 고정, 외부 파일·네트워크 없음.

- 컬럼: `order_id` `user_id` `order_ts`(2025-01-01~03-31) `region` `channel` `age` `amount` `is_refunded`
- 일부러 넣은 흠집: `age` 결측 12건 + 센티널 `999` 2건, `region` 결측 5건, 완전 중복 3행(203행 → 200행)
- 설계 의도: `amount`를 `age`에 연동(상관 0.39), 환불 확률을 `amount`에 연동 → §4 산점도와 §6 "상관을 인과로" 장면이 **같은 데이터에서 자연히 나온다**(억지 시나리오 없음)
- 절 사이 상태 연속: `df`(§1) → `dedup`(§2) → `clean`(§2 이후 전 절). 검증은 code 블록을 순서대로 이어붙여 한 번에 실행.

### 섹션별 콘텐츠 축 적용/생략

| 절 | ①개념 | ②AI 연결 | ③표기 차이 | ④코드 | ⑤실무 |
|---|---|---|---|---|---|
| 1 schema-validation | 스키마=컬럼·타입·범위 계약 | 검증 코드 위임 시 판정 기준은 사람이 쥔다(요청 짝) | 생략(수식 없음) | 6개 | 배치마다 도는 학습 전 품질 게이트 |
| 2 duplicates-and-missing-rate | 중복 3종·결측률·센티널 | 훅에서만(데이터셋 수령 첫 동작) | 생략 | 4개 | 5%/10~30%/50% 판단 눈금, 결측 편향 |
| 3 train-valid-test-split | train/valid/test 역할·분리 기준 3종 | 훅에서(AI는 기본이 무작위 분할) | 생략 | 3개 | 시간+대상 병행 분할, 분할 후 정제 |
| 4 visualizing-distributions | 히스토그램·산점도·최소 문법 | 훅 + 흔한 오해(라벨 상관=누수 신호) | 생략 | 3개 | 점검 그림 확인 목록 5가지 |
| 5 eda-report | 사실/의심/다음 행동 3칸 | 흔한 오해(문서를 AI에 그대로 넘길 때) | 생략 | 1개 | 리포트 한 장 전문 예시 |
| 6 ai-link-weak-claims | 근거 강도 판정(표본·인과) | **절 전체가 AI 축** | 생략 | 2개 | 되묻는 요청 설계 |

축 ③(수학 표기 vs 코드 표기)은 6절 모두 생략 — 이 장에 수식이 없다. `body.katex`는 전 절 `false`, `formula` 블록 0개(트랙 표준 §3 기본값).

### 나선 회수(트랙 표준 §2)

- **누수 나선 7.6→8.6→9.3**: §3에서 7장 라벨 누수·8장 시간 윈도우를 각 1문장으로 회수한 뒤, 이번 절의 누수는 "코드 한 줄이 아니라 어디에 선을 긋는가"라는 설계 문제로 재정의했다. 마무리에서 세 장을 "모델이 예측 시점에 알 수 없는 것을 알게 되는가"라는 한 질문으로 묶는다.
- **AI 재확인 나선 6.6→9.6→10.6**: §6 훅과 마무리에서 6장(숫자 검산) → 9장(해석 검증) → 10장(설계 판단)의 위치를 명시.
- 그 밖의 앞 장 연결: §1 게이트에 4장 `assert`, §2 흔한 오해에 7장 결측 처리, §4 꼬리 판단에 7장 이상치, §4 흔한 오해에 7장 누수.

### 시각자료 — 난점 → 표현 → 상태

난점 스캔에서 6절을 훑어 "그림이 있어야 명확해지는 지점"만 골랐다. 4개 절에 배치(§4는 2개), §5는 0개.

1. **`schema-contract-states`** (§1, 3상태) — 난점: 세 검사가 각각 무엇을 잡는지가 코드 세 덩어리로는 안 겹쳐 보인다. 표현: 계약 표 ↔ 실제 배치 표를 나란히 놓은 격자(트랙 표준 §6 "DataFrame 격자"). `columns`(컬럼 열 강조) → `types`(amount 행 = text) → `ranges`(age 행 = 999.0). 표의 값은 본문 code 블록의 `EXPECTED`·`RANGES`와 1:1.
2. **`duplicate-kinds-states`** (§2, 3상태) — 난점: "중복=지운다"로 굳어 키 충돌과 정상 반복을 구분 못 한다. 표현: 행 격자 + 판정 박스. `full`(완전 중복 → drop) → `key`(키 충돌 → 물어본다) → `repeat`(정상 반복 → 둔다). `full`·`repeat`는 실제 데이터 값(order_id 6·7, user_id 19), `key`는 예제 데이터에 없어 **프레임 부제와 본문 해설 양쪽에 구성 예시임을 명시**(constructed example).
3. **`split-design-states`** (§3, 3상태) — 난점: 분할 기준의 차이가 코드 출력의 True/False로는 실감되지 않는다. 표현: 타임라인 산점 + 판정 박스(트랙 표준 §6 "분리 설계 = 박스-화살표/구조 다이어그램"). `random` → `time`(cut 점선) → `group`. **본문 code 블록과 동일한 분할 마스크**를 `chapter_data.build()`로 재계산해 그린다. 판정 박스의 "users appearing on both sides" 27/26/0도 본문 출력과 동일 숫자.
4. **`amount-distribution-states`** (§4, 3상태) — 난점: bins 선택이 해석을 바꾼다는 사실, 그리고 "꼬리 6건"의 크기 감각. 표현: 실제 matplotlib 히스토그램(§6 "분포·품질 신호"). `bins6`(본문 ASCII 히스토그램과 같은 구간·같은 개수 52/83/41/18/5/1) → `bins30`(본문 code 블록이 저장하는 그림) → `tail`(80 이상 6건 3.0% 강조).
5. **`age-amount-relation-states`** (§4, 2상태) — 난점: 상관 0.39가 어떻게 생겼는지, 환불이 어느 축에 붙는지. 표현: 실제 산점도. `plain`(corr 0.39) → `by-label`(환불 주황 = 위쪽에 몰림). **§6의 인과 과장 반박을 시각적으로 미리 깔아 두는 역할**을 겸한다.
6. **`claim-evidence-states`** (§6, 3상태) — 난점: "근거가 약하다"가 감각적 표현으로 남는다. 표현: CLAIM / EVIDENCE / VERDICT 3층 텍스트 프레임. `supported` → `thin`(4.9%p·n=70·결측 5행) → `overreach`(상관 0.39 + 금액 구간). 모든 숫자는 본문 code 블록 출력 그대로.

**viz 0개 절과 사유**
- §5 eda-report — 내용이 "문장을 세 칸으로 나눠 쓰는 규율"이라 도식화하면 라벨 3개짜리 빈 상자가 된다. 본문의 리포트 전문 예시(마크다운 fenced block)가 정보량에서 앞선다(트랙 표준 §3).

디자인: 전 프레임 vizstyle 팔레트 상수(DESIGN.md), **프레임 내 한글 0**, 각진 Rectangle, 다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용 — 상태 간 크기 흔들림 방지). 고정폭은 DejaVu Sans Mono, 라벨은 DejaVu Sans. 텍스트 프레임 공용 헬퍼 `src/textframe.py`는 4장(error-to-verification)에서 복사해 왔다(레슨 디렉토리 밖을 수정하지 않기 위한 복사본).

`scripts/sync-viz-assets.py`는 담당 디렉토리 밖 산출물을 건드리므로 실행하지 않았다(스펙 §6 — 리더 일괄).

### code 블록 static_output 검증

`concept.json`에서 code 블록 19개를 **순서대로 추출해 하나의 네임스페이스에서 이어 실행**하고 출력을 대조했다. 결과 **19/19 PASS**(FAIL 0). 실행 환경은 `tools/viz/.venv/bin/python` — Python 3.13.3 / pandas 3.0.3 / numpy 2.5.1 / matplotlib 3.11.0.

절별 code 블록 수: §1 6개 · §2 4개 · §3 3개 · §4 3개 · §5 1개 · §6 2개.

특기 사항:
- **출력 없는 code 블록 1개**(§4 히스토그램 저장 블록. 같은 절의 산점도 블록은 `corr` 출력이 붙어 대조 대상이다). `fig.savefig`로 끝나는 블록은 stdout이 비므로 `static_output` 필드를 아예 두지 않고, 결과 그림은 바로 뒤 visual 블록(frames)이 받는다. 검증 스크립트도 "출력 없음 + 예외 없음"을 PASS 조건으로 확인했다.
- **traceback 1개**(§1 게이트 `assert`). 지어내지 않고 해당 6줄을 파일로 저장해 `runpy`로 실행해 받아 왔다. 경로만 `/home/user/project/validate.py`로 일반화(파일럿 학습 사항 1 — 실측 일치의 유일한 예외), 행 번호 5·소스 줄·앵커 `^^^^^^^^^^^^`·메시지는 실측 그대로.

### 판단이 필요했던 지점

1. **dtype 문자열 비교를 본문에서 배제했다.** pandas 3.0에서는 문자열 컬럼 dtype이 `str`, 시간 컬럼이 `datetime64[us]`로 찍혀 `"object"`·`"datetime64[ns]"`와 비교하는 흔한 검증 코드가 통째로 실패한다. 실측 출력이 pandas 2 사용자에게 오해를 줄 수 있어 **본문 검사 코드를 `pd.api.types` 판별 함수 방식으로 설계**했다(버전 무관 + 실무적으로도 더 나은 방식). 다만 §1의 `next-batch` 블록 출력에는 `dtype: str`이 그대로 남으므로, explanation_md에 "pandas 3 계열 표기이며 2 계열에서는 `object`"라고 한 줄 밝혔다. **pandas 버전 의존 출력은 이 한 곳뿐이다.**
2. **§1의 code 블록이 6개로 많다.** 데이터 생성 2개(생성·흠집 주입)가 장 전체의 셋업을 겸하기 때문이다. 각 블록은 15줄 이내이고 한 블록 한 개념(생성 / 주입 / 컬럼·타입 / 타입 위반 재현 / 범위 / 게이트)이라 리듬은 유지된다고 판단했다. 이후 절은 4·3·3·1·2개로 정상 범위다.
3. **시간 분할이 유저 누수를 못 막는다는 사실을 숨기지 않았다.** 처음에는 "시간 분할 = 좋음"의 깔끔한 대비를 만들려 했으나, 실제 데이터에서 시간 분할 27명 / 무작위 26명으로 차이가 거의 없었다. 숫자를 맞추려 데이터를 손대는 대신 **"두 누수는 서로 다르고 하나를 막아도 다른 하나는 남는다"를 절의 핵심 논지로 올렸다.** viz 판정 박스에서도 시간 분할은 파란 판정(NO FUTURE IN TRAIN) 옆에 주황 숫자(27)가 함께 뜬다 — 의도된 긴장이다.
4. **§6의 의도적 오류 처리(트랙 표준 §5).** AI 초안 4문장 중 2·3·4번이 근거가 약한 주장이다. ① 초안 직후 해설 블록에서 "검증 연습을 위해 일부러 넣은 근거가 약한 주장"이라고 선언하고, ② 소제목 단위로 2번(표본 부족)·3번(인과 과장)·4번(형용사 판단)의 정체를 각각 밝히고, ③ `claim-evidence-states` 프레임이 NOT SUPPORTED / ASSOCIATION NOT CAUSE 판정을 다시 보여 준다 — 세 번 회수했다. 3번은 "축소하라"는 실행 제안까지 붙어 가장 위험하므로 실행했을 때의 결과(매출 감소, 진짜 원인은 방치)까지 적었다.
5. **§4 matplotlib 범위 절제(목차 정본 지시).** 문법을 다섯 가지로 못 박고 색·스타일·서브플롯·seaborn을 일절 언급하지 않았다. 본문 code 블록에도 `color=` 인자를 쓰지 않았다(frames 쪽 렌더 소스에서만 팔레트를 지정). 학습자가 본문 코드를 그대로 실행하면 matplotlib 기본 색으로 나오는데, 이는 "점검용 그림은 꾸미지 않는다"는 절의 주장과 일치한다.
6. **§4 그림을 image static_output이 아니라 frames로 뺐다.** 지시대로 `bins6`/`bins30`/`tail`, `plain`/`by-label`을 상태로 만들어 **본문 코드와 동일한 데이터**(`src/chapter_data.py`가 §1~§2의 생성·주입·중복제거·센티널 처리를 그대로 재현)로 렌더했다. `chapter_data.build()`가 본문과 어긋나면 프레임 숫자도 어긋나므로, 재저작 시 두 곳을 함께 고쳐야 한다.
7. **`framework` 값**: `python`(표준 라이브러리·assert) / `pandas` / `numpy` / `matplotlib`을 실제 사용 라이브러리에 맞춰 지정했다(파일럿 학습 사항 4).
8. **한 줄 정리 개수**: §1 3개, §2 3개, §3 3개(모두 소제목 5~6개 절 — 트랙 표준 §3의 3개 허용 범위), §4 2개, §5 2개, §6 0개(종합·AI 연결 절).
9. **`### 흔한 오해`는 §1~§5에만** 두었다. §6은 절 전체가 오해 교정의 성격이라 따로 두면 중복이다.
10. **수학 트랙과의 중복 없음.** 상관계수를 다루지만 정의·계산식이 아니라 "그림과 함께 읽는 법"만 다뤘다(수학 트랙 통계 파트와 충돌하지 않음).

### 재현 커맨드

```bash
# static_output 검증 (concept.json에서 code 추출 → 이어붙여 실행 → 대조)
tools/viz/.venv/bin/python <scratchpad>/ch9/verify_ch9.py

# 시각자료 렌더 (src 디렉토리에서 실행 — textframe·chapter_data import 때문)
cd _workspace/content/programming/data-validation-eda/visualizations/src
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python schema-contract-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python duplicate-kinds-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python split-design-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python amount-distribution-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python age-amount-relation-states.py
/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python claim-evidence-states.py
```

---

## 2026-07-19 9장 실습 노트북 저작 (notebook.json)

산출물: `notebook.json` — code 셀 6개 + markdown 접착 셀 6개(총 12셀). 흐름형(트랙 표준 §7 연속성 규칙 적용).
`lesson.json`의 `manifest`에 `"notebook": "notebook.json"` 한 줄만 추가했다(다른 필드 불변).

> 상단 "9장 개념 본문 저작" 절의 *"`notebook.json`은 스펙 §6에 따라 저작하지 않았다(스키마 블로커)"* 기록은 **폐기**한다. `implementations[]` 스키마 이관이 완료돼(alembic 0011) 스택을 자유 선택할 수 있게 됐고, 2026-07-19 리더 배포 스펙이 이 노트북 저작을 지시했다(파일럿 학습 사항 6 — 스펙 우선).

### 노트북이 다루는 데이터 — 좌우 중복 회피

좌측 개념은 **주문 로그**(`orders`/`df`/`clean`, 200건 × 8컬럼, seed 42)를 §1~§6에 걸쳐 쓰고 `src/chapter_data.py`가 §4 frames를 이 데이터에 결속해 둔다. 노트북이 같은 표를 쓰면 좌우가 겹치고 frames 숫자와도 충돌하므로 **완전히 다른 데이터·다른 과제**로 구성했다.

- 데이터: **고객 지원 티켓 로그** `tickets`/`raw`/`work` — 180건 × 8컬럼, `np.random.default_rng(7)`
- 컬럼: `ticket_id` `customer_id` `created_at`(2025-04-01~06-29) `priority` `channel` `first_response_min` `resolved_hours` `is_escalated`
- 과제: 주문 데이터의 "환불률 해석"이 아니라 **"이 배치를 에스컬레이션 예측 모델 학습에 써도 되는가"의 판정**
- 일부러 넣은 흠집: 완전 중복 3행(183→180), `resolved_hours` 결측 6건, `first_response_min` 센티널 `-1` 2건, `channel` 결측 3건
- 라벨 설계: `is_escalated`를 `first_response_min`(예측 시점에 알 수 있는 값)에 연동하고, `resolved_hours`는 **예측 시점에 알 수 없는 결과 컬럼**으로 남겨 최종 판정 셀의 누수 체크 항목이 되게 했다

**기법도 겹치지 않게 갈랐다.** 좌측 §1은 `EXPECTED` dtype 판별 딕셔너리 + `RANGES` 루프 + `assert` 게이트, §2는 `duplicated().sum()`·`isna().mean()` Series 출력, §4는 `np.histogram` ASCII + `ax.hist`다. 노트북은 같은 목적을 **다른 관용구**로 쓴다 — 불리언 규칙 표(`checks` DataFrame → 규칙별 위반 건수·비율), 결측 요약 프레임(`pd.DataFrame({"missing":…, "pct":…})`), `pd.cut` 구간 + `groupby` 비율 표. 기계 대조 결과 좌우가 일치하는 줄은 **11줄뿐이며 전부 불가피한 보일러플레이트**(`import numpy as np`, `import pandas as pd`, `import matplotlib`, `matplotlib.use("Agg")`, `import matplotlib.pyplot as plt`, `fig, ax = plt.subplots(figsize=(6, 4))`, `}`, `})`)다. 실질 코드 중복 0.

### 셀 구성 — 준비 2 · 정제/분리 2 · 요약 2

| # | 셀 id | 스택 | role | 변형 | 역할 |
|---|---|---|---|---|---|
| 1 | `cell-load-tickets` | pandas | practice | 3 | 준비 — 원본 배치 생성 + 흠집 주입 |
| 2 | `cell-rule-check` | pandas | practice | 3 | 준비 — 타입 단언 + 값 규칙 위반 표 |
| 3 | `cell-dedup-missing` | pandas | practice | 3 | 정제 — 중복 제거 + 센티널→결측 + 결측률 |
| 4 | `cell-time-split` | pandas | practice | 3 | 분리 — 시점 기준 train/valid/test + 누수 점검 |
| 5 | `cell-response-bands` | matplotlib | practice | 3 | 탐색 — 구간별 건수·에스컬레이션 비율 |
| 6 | `cell-verdict` | pandas | practice | 3 | 요약 — 학습 사용 가능 판정표 |

markdown 접착 셀 6개(`cell-md-intro` 외 5개)를 각 code 셀 앞에 배치했다. 도입 셀에 다루는 데이터·목표·진행 순서를 밝히고, 나머지는 장면 전환 지점에서 "지금 무엇을 할 차례이고 왜인지"만 1~2문장으로 적었다(좌측 개념 재설명 없음).

**탭 병기 0건** — 전 셀 구현 1개(순차 배치). 벡터화 셀이 없으므로 `scratch` 구현도 0건이다. 전 구현 `role:"practice"`이므로 3변형 필수를 전 셀 충족했다(hard 생략 없음).

**5번 셀 스택이 `matplotlib`인 이유**: 셀의 학습 대상이 "그림을 그려 확인하는 절차"이고 `plt.subplots`/`ax.hist`/`fig.savefig`가 블록 배치의 대상이다(트랙 표준 §4 `framework` 규칙 — 그 블록의 학습 대상을 가리킨다).

### 차트 셀의 static_output — 수치 출력으로 대체

5번 셀은 `fig.savefig("response_dist.png", dpi=120)`로 그림을 저장하지만 **`static_output`은 image가 아니라 `pd.cut` 구간 표**다(스펙 §5). 저장된 그림 파일은 커밋하지 않는다 — 이 셀에서 판정에 실제로 쓰이는 정보는 구간별 건수와 에스컬레이션 비율이고, 그것이 문자 단위로 대조 가능한 실측 출력이기 때문이다. 결과적으로 `(120, 300]` 구간이 2건뿐이라는 사실(꼬리 표본이 얇다)이 표에 그대로 드러나 markdown 접착 셀의 안내와 맞물린다.

### 서사 착지점 — 누수 나선(7.6→8.6→9.3)의 노트북 쪽 회수

4번 셀에서 시점 기준 분리를 하고 나면 시점 누수는 사라지지만(`train 최대 시점 < test 최소 시점: True`) **`train·test 공통 고객 수: 21`**이 남는다. 이는 좌측 §3에서 실측으로 확인한 "시간 분할로도 유저 누수는 남는다"와 같은 논지가 **다른 데이터에서 독립적으로 재현된 것**이다(좌측 판단 지점 3 참조).

6번 셀 판정표는 이를 숨기지 않고 마지막 항목 `train·test 고객 겹침 없음`을 `CHECK`로 떨어뜨려 최종 출력이 `판정: 조건부 — train·test 고객 겹침 없음`으로 닫힌다. 전부 PASS로 끝내는 깔끔한 착지보다, **"통과 여부만이 아니라 남은 위험을 이름으로 남긴다"**가 9장이 가르치려는 규율에 맞다고 판단했다. `resolved_hours`(예측 시점 미지 컬럼)를 `FEATURES`에서 제외하는 항목도 같은 셀에 넣어 누수의 두 얼굴(시점·컬럼·대상)이 한 표에서 함께 보이게 했다.

### 난이도 설계 (2축 — 스펙 §2)

전 셀 공통으로 easy 슬롯 2개 → medium 슬롯 4개 → hard 전체 재구성. 세 변형은 **같은 `full_solution`을 공유**하고 비우는 정도만 다르다.

- **easy**(인라인): 슬롯 2개, 오답 없음, 힌트 = 슬롯 수(2개), `reveal_on_complete: false`
- **medium**(인라인): 슬롯 4개, 오답 4개(정답 N당 오답 N), 힌트 1개, `reveal: true`
- **hard**(전체 재구성): `slots` 1개이고 `answer == full_solution`(렌더러 모드 판별 조건), 블록 4~7개, 오답·힌트 없음, `reveal: true`

**hard 블록 입도**(파일럿 학습 사항 3): 블록을 의미 단위로만 끊었고 딕셔너리 항목·인자 단위로 쪼개지 않았다. 예로 1번 셀은 `import 2줄` / `rng·n` / `pd.DataFrame({…}) 전체` / `라벨 생성` / `concat` / `흠집 주입 3줄` / `print 2줄` 7블록이며, 가장 작은 블록도 1행 이상이고 각각 하나의 동작을 완결한다. 5번 셀은 `matplotlib 셋업 3줄` / `bands` / `dist 프레임` / `print` / `그림 5줄` 5블록이다.

**medium 오답 블록 소재**(subjects/01 §5 — 그럴듯하지만 틀린 것만, 문법 오류 0):

| 셀 | 오답 소재 |
|---|---|
| 1 | 시드 없는 `default_rng()`(재현 불가) · `rng.integers(1, 45)`(크기 인자 누락) · **`is_escalated`를 `resolved_hours`에서 생성**(라벨 누수) · `ignore_index` 누락 concat |
| 2 | 결측 검사에 `== None`(NaN을 못 잡음) · 부등호 뒤집힘 · `~` 누락(정상 행을 위반으로) · 비율 자리에 `sum()` |
| 3 | **`drop_duplicates()`에 `.copy()` 누락**(SettingWithCopy) · **`inplace=True`**(슬라이스에 반영 안 됨) · 건수/비율 자리 뒤바꿈 2종 |
| 4 | 경계 분위수 뒤바뀜 · **`sample(frac=0.7)` 무작위 분할**(시점 누수) · `&`→`|`(valid가 전체를 삼킴) · `>=`→`>`(경계 행 누락) |
| 5 | `pd.cut(…, 5)`(경계를 데이터에 맡겨 배치 간 비교 불가) · `sort_index()` 누락 · 비율 자리에 `sum()` · `dropna()` 누락 |
| 6 | `max()`→`min()`(가장 나쁜 컬럼을 놓침) · 부등호 뒤집힘 · 조건 반전 `all(c in FEATURES …)` · 교집합→합집합 |

3·4번 셀 오답은 subjects/01 §5의 지정 소재(SettingWithCopy, `inplace=True` 혼동, 얕은 복사 원본 오염)를 그대로 썼고, 1·4번의 누수형 오답은 이 장의 주제와 직결되도록 골랐다.

### 검증

`build.py`가 `full_solution`에서 줄 인덱스로 슬롯 정답과 hard 블록을 **잘라내 생성**하므로 부분 문자열 일치가 구조적으로 보장된다. 그 위에 `verify.py`로 스펙 §8 전항목을 기계 검사했다 — **PASS(FAIL 0)**.

검사 항목:
- JSON 유효성 · `schema_version` · 셀 id 중복 없음 · code 6개(6±1) · markdown 접착 셀 존재
- 스택 enum 18종 내 · `tensorflow` 미사용 · `role` 유효 · 전 셀 3변형
- **모드별 블록 정합**: easy/medium은 `blocks == [s.answer for s in slots]`; hard는 `len(slots)==1 and slots[0].answer == full_solution`(`cell.ts:isWholeCellMode` 조건)이고 각 블록이 `full_solution`에 **순서대로·비중첩** 등장 + 블록 사이 간격이 전부 공백문자
- **모드 판별 대조**: easy/medium이 whole 모드로 오판되지 않고 hard만 whole로 판별되는지 양방향 확인
- **슬롯 앵커 불변식**(파일럿 발견): 전 인라인 슬롯에 대해 `full_solution.count(answer) == 1` + `full.indexOf(answer, cursor)` 순차 검색이 코드 등장 순서대로 성공. `print(...)`가 반복되는 셀이 있어 실제로 필요한 검사였고, 슬롯 정답을 전부 고유한 줄로 고르는 것으로 충족했다
- `distractors`는 medium만 존재 · 개수 == 정답 블록 수 · 정답과 겹치는 오답 없음
- `hints`: easy == 슬롯 수, medium == 1개, hard 없음(파일럿 학습 사항 4)
- `static_output`·`reveal_on_complete` 전 변형 존재, `reveal`은 easy=false·medium/hard=true
- 난이도 축 (a): `len(easy.slots) < len(medium.slots)` · 세 변형 `full_solution` 동일
- **연속 실행 대조**: code 셀 6개의 `full_solution`을 순서대로 **하나의 네임스페이스에서 이어 실행**하고 각 셀 stdout을 `static_output`과 문자 단위 비교 → 6/6 일치

실행 환경은 `tools/viz/.venv/bin/python`(Python 3.13.3 / pandas 3.0.3 / numpy 2.5.1 / matplotlib 3.11.0)으로 좌측 개념 검증과 동일하다.

```bash
# 노트북 생성 (full_solution → 슬롯·블록 기계 분해 + 연속 실행 static_output 주입)
tools/viz/.venv/bin/python <scratchpad>/ch9nb/build.py
# 스펙 §8 전항목 검증 (블록 정합 + 슬롯 앵커 + 연속 실행 대조)
tools/viz/.venv/bin/python <scratchpad>/ch9nb/verify.py   # -> PASS
```

### 판단이 필요했던 지점

1. **pandas 3.x dtype 표기를 코드에서 완전히 배제했다.** 트랙 표준 §4대로 `pd.api.types.is_datetime64_any_dtype` / `is_numeric_dtype`을 `assert`로 썼고, dtype을 문자열과 비교하는 코드는 한 줄도 두지 않았다. 좌측 §1에는 `dtype: str` 표기가 출력에 한 번 남지만 **노트북 `static_output`에는 dtype 표기가 아예 등장하지 않는다** — pandas 2/3 어느 쪽에서도 출력이 동일하다.
2. **1번 셀에 생성과 흠집 주입을 함께 넣었다.** 연속성 규칙상 import·데이터 생성은 첫 셀에 몰아야 하는데, 좌측처럼 둘을 쪼개면 셀이 7개가 되고 markdown 접착 셀까지 더해 도입부가 늘어진다. 21줄로 다소 길지만 hard 블록 7개가 각각 명확한 의미 단위(생성 / 라벨 / 중복 / 흠집 / 확인)라 재구성 훈련으로는 오히려 이 셀이 가장 값지다고 판단했다.
3. **판정표를 전부 PASS로 만들지 않았다.** 초안에서는 6항목 전부 PASS로 `학습에 사용 가능: True`로 닫혔는데, 이러면 학습자가 "체크리스트를 돌리면 통과한다"로 기억한다. 실측에서 이미 드러난 고객 겹침 21명을 판정 항목으로 승격해 **조건부 판정으로 닫았다**(좌측 판단 지점 3과 같은 원칙 — 대비를 만들려 데이터를 손대지 않고 실측이 말하는 바를 논지로 올린다).
4. **2번 셀의 `assert` 2줄은 좌측 §1 게이트와 역할이 다르다.** 좌측은 `problems` 리스트를 모아 한 번에 끊는 게이트(traceback이 학습 소재)이고, 여기서는 "값 규칙을 세기 전에 타입이 전제로 성립하는지"를 즉시 끊는 2줄이다. 노트북은 traceback을 내지 않는다(`intentional_error`는 전 셀 `false`).
5. **`valid` 세트를 만들되 이후 셀에서 쓰지 않는다.** 5·6번 셀은 `train`만 본다 — valid/test를 들여다보는 순간 그것이 곧 누수이기 때문이다. 이 절제가 4번 셀 markdown과 6번 판정표에 암묵적으로 드러나 있다.
6. **`response_dist.png`는 커밋하지 않는다.** 학습자가 셀을 실행하면 생기는 부산물이며, 판정에 쓰이는 정보는 같은 셀의 구간 표가 전부 담고 있다(스펙 §5 — 이미지가 본질일 때만 image 규격).


---

## `binds_cells` 절↔셀 바인딩 (2026-07-20, B안 계약)

`concept.json` 각 절에 `binds_cells`를 저작해 섹션 페이지(`/lessons/{id}/s/{no}`)에서 그 절의 실습을 만나게 했다.
매핑 근거는 **셀 `learning_objective` ↔ 절 제목·본문의 학습 목표 일치**이며, markdown 셀은 계약 §3에 따라 **바로 뒤 코드 셀과 같은 절**(마무리 markdown은 직전 코드 셀의 절)에 붙였다.

### 절 → 셀 매핑

| # | 절 | 바인딩된 셀 |
|---|---|---|
| 1 | schema 검증 — 컬럼, 타입, 범위 확인 (`schema-validation`) | `cell-md-intro` · `cell-load-tickets` · `cell-md-rules` · `cell-rule-check` |
| 2 | 중복과 결측률 — 학습 전에 보는 품질 신호 (`duplicates-and-missing-rate`) | `cell-md-clean` · `cell-dedup-missing` |
| 3 | train, valid, test 분리 — 평가를 망치지 않는 순서 (`train-valid-test-split`) | `cell-md-split` · `cell-time-split` |
| 4 | 분포와 관계 시각화 — matplotlib 최소 문법으로 (`visualizing-distributions`) | `cell-md-dist` · `cell-response-bands` |
| 5 | EDA 리포트 — 발견, 의심, 다음 행동 기록하기 (`eda-report`) | `cell-md-verdict` · `cell-verdict` |
| 6 | AI 연결: EDA 초안에서 근거가 약한 판단 찾기 (`ai-link-weak-claims`) | — (실습 없음) |

### 판단이 필요했던 지점

- **6절 `ai-link-weak-claims`는 `binds_cells` 없음.** 노트북에 AI 초안 판단을 검증하는 셀이 따로 없고, 마지막 `cell-verdict`는 항목별 체크로 학습 사용 가능 여부를 판정·기록하므로 5절 `eda-report`가 정확한 자리다.
- 4절 `visualizing-distributions`에 `cell-response-bands`를 붙였다. 이 셀은 `pd.cut` 구간 표 + `matplotlib` 히스토그램 저장을 함께 하므로 "matplotlib 최소 문법으로 분포 보기"라는 절 목표와 맞는다.
- 1절 `schema-validation`에 코드 셀 2개(`cell-load-tickets`, `cell-rule-check`)가 붙는다. 원본 적재 셀은 컬럼·타입 계약을 확인하기 위한 전제이므로 규칙 검증 셀과 같은 절에 두었다.

---

## 2026-07-20 9장 전면 재저작 (개선본 v2 이관 — prog-v2-spec)

사용자 신규 학습자료 `09_데이터_검증과_EDA_리포트/9.1~9.6.md`로 **concept.json·notebook.json을 전면 교체**했다.
기존(2026-07-19) 저작분의 `orders` 예제 데이터·viz 6종은 폐기 데이터가 되었고, 새 자료는 전 절이
**Palmer Penguins 344행 8열** 하나로 통일된다. `lesson.json`은 무변경(`status: in_review` 유지).

산출물: concept.json 6섹션 / notebook.json 67셀(code 27 + markdown 40, 변형 81) /
frames viz 6종 18프레임 + 소스 6개 + 공용 데이터 모듈 1개.

### 데이터 — 소스 파일 생성 셀 신설 (스펙 §10-2)

md 전 절의 코드가 `pd.read_csv("penguins.csv", na_values=["NA"])`로 시작하는데 자료에 그 파일이 없다.
스펙 §10-2에 따라 **`nb-s1-setup` 셀을 신설**했다.

- 원본 공개 데이터셋: `palmerpenguins` 단순화 표 `inst/extdata/penguins.csv`
  (Horst, Hill & Gorman, CC0 1.0, 344행 8열) — 344행 전량을 셀 안 `PENGUINS_CSV` 문자열 리터럴로 embed.
- `tempfile.mkdtemp()` + `os.chdir()`로 임시 폴더를 작업 위치로 잡은 뒤 `penguins.csv`를 쓴다.
  → **md 코드의 `pd.read_csv("penguins.csv")`를 한 글자도 고치지 않고** 그대로 유지할 수 있다(§10-2 조건 ②).
- 외부 다운로드·네트워크 없음. 자기완결·재현 가능.
- 같은 CSV를 viz 소스 `visualizations/src/penguins_data.py`에도 담아, **프레임 수치와 노트북 출력이
  같은 데이터에서 나오도록** 결속했다(문자 단위 동일 CSV).

### static_output 실측 검증 (스펙 §3-2 / §7-5)

- 환경: `tools/viz/.venv/bin/python` (3.13.3 / pandas 3.0.3 / numpy 2.5.1 / matplotlib 3.11.0).
- 방식: 27개 code 셀의 `full_solution`을 **노트북 순서대로 한 네임스페이스에서 연속 실행**하고
  셀별 stdout을 캡처해 `static_output`으로 확정. 검증 스크립트가 같은 방식으로 재실행해 대조한다.
- 결과: **md의 ```text 블록과 27셀 전부 문자 단위 일치**. 실측이 md와 다른 곳은 하나도 없었다.
  (md가 이미 pandas 3.x 실측 기반으로 작성돼 있었다.)
- traceback 경로 치환 대상 없음 — 이 장에는 에러로 끝나는 셀이 없다(`intentional_error` 전 셀 false).
- 난수 없음(시드 불요). 파일은 `tempfile`로만 생성.

**pandas 3.x 관련 (스펙 §10-6 재발 점검)**
- md의 타입 검사 코드는 이미 `pd.api.types.is_numeric_dtype()`를 쓰고 있어 **dtype 문자열 비교 보정이
  불필요**했다(6장 파일럿과 달리 이 장은 본문 보정 0곳).
- `dtype` 표기가 출력에 남는 셀도 없다(`info()`·`dtypes` 미사용). 다만 개념 본문 9.1의
  "숫자 열에 결측이 있으면 `float64`로 읽힌다" 문단에 **문자열 비교 대신 판별 함수를 쓰는 이유**를
  한 문장 덧붙였다(트랙 표준 §4 pandas 버전 의존 표기 규칙 반영, md 논지 유지).
- `island_mass.items()` / `within` dict 출력이 numpy 스칼라 repr(`np.float64(...)`)로 새지 않는지
  실측 확인 — pandas 3.0.3에서 `Series.items()`가 파이썬 float를 돌려주고, 9.6 md는 `float(...)`
  캐스팅까지 해 두어 md 출력 그대로 나온다.

### 노트북 연속성을 위한 md 대비 조정 (3곳)

전 절이 `import pandas as pd` + `read_csv`로 시작하는 md 구조를 **하나의 스크립트**로 이으면서:

1. **import·데이터 생성은 첫 셀(`nb-s1-setup`)에만** 두고 2~6절의 반복 `import pandas as pd` /
   `penguins = pd.read_csv(...)`는 제거했다(트랙 표준 §7 노트북 연속성 하드 규칙).
   9.4의 `import numpy as np`, `import matplotlib.pyplot as plt`는 첫 사용 지점이므로 유지.
2. **9.2의 `missing` → `missing_report`로 개명.** 9.1이 만든 `missing`(누락 컬럼 리스트)과
   9.2의 `missing`(결측 DataFrame)이 연속 실행에서 충돌한다. 뒤따르는 `nb-s2-assert`의
   `missing.loc[...]`도 함께 바꿨고, 안내 markdown 셀에 개명 사실을 한 줄로 적었다.
3. **9.6의 `species_by_year` 재계산 삭제** — 9.3이 만든 것과 동일 식이라 `year_mass`만 새로 계산한다.
   반면 9.6의 `pair`·`overall`·`within` 재정의는 **일부러 남겼다**: 9.6판은 `float(...)` 캐스팅이
   붙어 있어 출력 표기가 달라지므로 md 그대로 두는 편이 실측과 맞는다.

### 셀 구성 — §10-1 적용

`[직전 코드 해설] + [다음 ### 소제목] + [그 아래 산문]`을 한 markdown 셀로 묶었다(§10-1).
AI 요청 인용은 해설·소제목과 같은 셀에 두되 `**[요청]**` 라벨 + 인용 콜아웃으로 표기(트랙 표준 §5).
9.5의 ```markdown 리포트 전문은 코드가 아니므로 markdown 셀(`nb-s5-md-report`)로 옮겼다.

- 절별 셀 수: 9.1 12(code 5) / 9.2 12(5) / 9.3 12(5) / 9.4 12(5) / 9.5 9(3) / 9.6 10(4).
- `stack`: matplotlib을 실제로 쓰는 `nb-s4-figure` 1셀만 `matplotlib`,
  파일 생성만 하는 `nb-s1-setup`은 `python`, 나머지 25셀은 `pandas`.
- **차트 셀의 출력은 이미지가 아니라 수치**(스펙 §3-2 마지막 항). `nb-s4-figure`는 md 코드 그대로
  `figure panels: 2` / `scatter rows: 342`를 찍는다 — 그림 옆에 사용 행 수를 남기는 것이
  이 절의 학습 포인트라 수치 대체가 오히려 본문 논지와 맞는다.
- `static_output`이 빈 셀은 없다(§10-3 해당 없음).

### 난이도 설계 (2축)

- 블록 분해: 코드를 **빈 줄 경계에서 끊은 의미 단위**로 나눴다(각 블록은 빈 줄을 자기 끝에 포함).
  hard의 `blocks`는 코드 전체를 순서대로·비중첩으로 덮고, 셀당 2~9블록.
- easy: 그 셀의 **판단이 걸린 한두 블록만** 빈칸(대개 1~2). 힌트는 슬롯 수만큼.
- medium: 빈칸 2~4 + 정답과 동수의 오답 블록. 오답 소재는 이 장의 실제 오개념으로 골랐다 —
  관측 최솟값·최댓값을 허용 범위로 복사, `dtype == "int64"` 문자열 비교, 결측을 범위 위반으로 셈,
  부분 키 `drop_duplicates`로 정상 관측 삭제, `isna().sum()`을 비율로 착각,
  **각 분할이 자기 중앙값·자기 평균으로 스케일링(누수)**, 무작위 분할로 연도 섞기,
  `value_counts()` 미정렬, `corr().iloc[0, 0]`(자기 상관 1.0), 종을 고정하지 않은 섬 평균.
- hard: 전체 재구성 1슬롯, 오답·힌트 없음.
- 전 셀 `role: "practice"` 3변형. scratch 셀 없음(이 과목의 원리 셀은 벡터화 1건뿐이며 5장 소관).

### 시각자료 — 난점 → 표현 → 상태

기존 6종(`schema-contract-states` 등)은 **폐기된 `orders` 데이터 기반**이라 §10-5에 따라 재사용 불가로
판정했다(실물 프레임 확인: 컬럼이 `order_id`·`amount`·`is_refunded`이고 수치가 새 md와 무관).
index.json에는 그대로 남겨 뒀다(미참조 → 자동 미노출).

md의 `> [시각자료 예정]` 메모 6개를 신규 렌더했다.

1. **`schema-contract-vs-batch`** (9.1, 3상태) — 난점: 세 층이 각각 무엇을 잡는지가 코드 한 덩어리로는
   안 겹쳐 보인다. 표현: `EXPECTED SCHEMA` ↔ `INCOMING DATA` 격자 + 검사 열 강조 띠.
   `type-check`(body_mass_g가 `"3750"`) → `allowed-check`(`Gentooo`) → `range-check`(year 2019).
   계약 숫자는 `nb-s1-checks`의 `ranges`와 1:1.
2. **`duplicate-decision-branch`** (9.2, 3상태) — 난점: "중복=지운다"로 굳어 세 경우를 구분 못 한다.
   `delivery-copy`(전 열 일치, 삭제 화살표만 점선 — 적재 로그 확인 전 미확정) →
   `repeated-measure`(개체 ID 동일·측정일 상이) → `different-penguins`(그룹 키만 동일).
   가운데 상태는 **penguins.csv에 개체 ID 열이 없어 코드로 판정 불가**임을 프레임 하단에 명시했다
   (구성 예시임을 본문 해설에서도 밝힘). 하단 수치 0 / 2 / 329는 `nb-s2-duplicates` 출력 그대로.
3. **`year-boundary-timeline`** (9.3, 2상태) — 난점: 누수가 코드의 True/False로는 실감되지 않는다.
   `split`(2007/2008/2009 = 110/114/120행, 연도 비중첩, 개체 중첩은 NOT VERIFIABLE) →
   `train-stats`(fill median 3900.0 / mean 4122.5 / std 789.2가 단방향 적용, 역방향엔 NOT ALLOWED).
   통계 3값은 `nb-s3-train-stats`의 실제 계산값(std/mean은 셀이 출력하진 않으나 같은 코드로 산출).
4. **`mass-distribution-panels`** (9.4, 3상태) — md 메모는 "두 패널"이지만, 한 프레임에 두 패널을
   욱여넣으면 축 라벨이 뭉개져 **상태로 분리**했다. `distribution`(n=342, missing=2) →
   `relation`(종별 산점 + r=0.871, 추세선 없음) → `within-groups`(종 내부 0.468/0.642/0.703 병기).
   실제 matplotlib 렌더이며 데이터는 `penguins_data.load()` = 노트북과 동일 CSV.
5. **`evidence-claim-action-flow`** (9.5, 3상태) — 난점: "발견/의심/행동"이 문체 규칙으로만 읽힌다.
   `finding`(출력 → 발견, 다음 칸은 물음표) → `blocked`(발견 → 원인 직행에 NOT YET) →
   `action`(의심 카드를 거쳐 행동 2개). 카드 숫자는 `nb-s5-evidence` 출력 그대로.
6. **`claim-verdict-board`** (9.6, 4상태) — 난점: "근거가 약하다"가 한 덩어리 느낌으로 남는다.
   초안 4문장 × 근거 × 판정을 한 행씩 밝히는 보드. `association` → `confounded` →
   `unconfirmed` → `needs-impact-test`. 네 판정이 서로 다른 종류의 결함임을 드러내는 것이 목적.

렌더 규칙: `tools/viz/.venv/bin/python`, vizstyle 팔레트, 프레임 내 한글 0, 각진 고대비,
**고정 캔버스 1280×720(bbox_inches 미사용)**. 렌더 후 전 프레임을 Read로 열어 자가 검수했고
1차 렌더의 카드 넘침·문장 잘림·상단 여백 3건을 좌표 보정 후 재렌더했다.

### 검증 (스펙 §7 전항목, 스크립트)

`scratchpad/ch9/verify.py`로 일괄 실행 — **ALL CHECKS PASSED**.

| 항목 | 결과 |
|---|---|
| JSON 유효성 3종 + lesson.json | OK |
| 섹션 id·순서·개수 == curriculum.json | OK (6/6 일치) |
| 훅 3라벨 전 절 / 학습목표·스스로 확인하기 0 | OK |
| 블록 정합(인라인/전체 재구성) · 슬롯 앵커 유일성 · distractor 동수 · hints/reveal | OK (변형 81) |
| 연속 실행 static_output 대조 | OK (27셀, 불일치 0) |
| binds_cells 합집합 == 전 셀, 중복 0, 순서 동일 | OK (67셀) |
| viz 참조 실재 · 프레임 파일 실재 · bound_section 정합 · 상태 2~4 | OK (6종 18프레임) |
| 스택 enum (tensorflow 0) | OK |

### 판단 지점 (검수자 확인 요청)

1. **344행 CSV 리터럴을 셀 안에 embed** — `nb-s1-setup`의 `full_solution`이 15KB로 이 레슨에서
   가장 긴 셀이다. 블록 분해 시 CSV 리터럴 전체를 **한 블록**으로 묶어 배치 난도가 오르지 않게 했고,
   easy/medium은 리터럴을 아예 빈칸으로 만들지 않는다(빈칸은 mkdtemp·write_text·print만).
   대안(소형 표본으로 축소)은 md의 344·152/68/124·0.871 같은 실제 수치를 전부 깨뜨리므로 배제했다.
2. **9.2 `missing` → `missing_report` 개명**(위 조정 2). md 코드 변경이지만 연속 실행 필수 조건이다.
3. **9.4 viz를 md 메모의 "두 패널 한 그림"이 아니라 3상태로 분리**(위 viz 4).
4. **`> **핵심 감각**` 인용 라벨을 md 표현 그대로 유지**했다(§10-4 — `한 줄 정리`로 바꾸지 않음).
   9.1·9.2·9.3에 각 1개, 9.4~9.6에는 md에 없어 만들지 않았다.

---

## 9.6 ai-link-weak-claims — v2 정리 델타 이관 (담당 D, 2026-07-21)

델타 스펙(정리 판정): 하네스 구조 제거 후 주장별 근거·342행 표본·한계 검산만 남긴 현재 md에 맞춰 재대조.

- **concept.json**: ai-link-weak-claims `body.flow`(29블록)는 현재 md 개념 파트와 블록 단위로 일치. 훅·초안 해체·형용사→숫자·전체vs그룹·시간vs구성·결측률·세 종류 재작성 표까지 동일. `[2]` 블록의 "6장에서 시작한 재확인 습관이 여기서 한 단계 올라갑니다…" 한 문장은 md에 없는 기존 저작분이나, 트랙 표준 §2가 지정한 6.6→9.6→10.6 재확인 나선의 "앞 등장 1문장 회수"에 해당해 **유지**(판단 지점). flow 무변경, `binds_cells`만 갱신.
- **notebook.json 셀 수: 10 → 11**(markdown 6→7, code 4→4, 변형 무변경). 현재 md에 있으나 기존 노트북에 **누락됐던** `### 주장 유형별 근거와 범위를 검산합니다`(관찰·비교·인과, `evidence/sample_scope/limitations`, 342행 표본) 산문을 markdown 셀 `nb-s6-md-scope`로 신설해 `nb-s6-md-ai`와 `nb-s6-md-claims` 사이에 배치(grep 0건 → 통째 누락 확인).
- `nb-s6-md-claims` 재작성: md에 없던 접착 문단("이 요청은 '틀린 부분을…'") 제거, `### 수정된 문장이 숫자를 넘어서지 않는지 확인합니다` 헤딩 + 진행 안내 1문장으로 정리.
- **viz 판단(재사용)**: `claim-verdict-board`(states association/confounded/unconfirmed/needs-impact-test) — 현재 md `> [시각자료 예정 | 2D 주장-근거 판정 보드]` 메모의 네 판정·근거 카드(r=0.871, Biscoe 4716.0, Adelie 3688.4~3709.7, sex 7/1/3)와 일치. confounded.webp Read 자가검수: 근거·판정 결속, 한글 없음, 잘림 없음 → 재사용. visual body_md는 §4.4 상태별 문단 분리 준수(기존값 유지). bound_section=ai-link-weak-claims.
- **static_output 실측(연속 실행)**: 9.1~9.6 전 code 셀 연속 실행(0 mismatch/27셀). `penguins`는 9.1 `nb-s1-head`의 read_csv(9.1 setup 셀이 penguins.csv 생성), `species_by_year`는 9.3 `nb-s3-crosstab`가 정의 — 9.6은 이를 이어받음(흐름형 연속성). 9.6 코드 셀 3개(`nb-s6-evidence/year-mix/assert/claims`) 모두 실측 일치, md ```text와 차이 없음. pandas 3.x dtype 표기가 드러나는 자리 없음.
- **검증 ①~⑥**: 전부 PASS(위 sql-for-ai와 동일 기준).
- **판단 지점**: (a) §2 재확인 나선 문장 유지 vs 삭제 — 트랙 표준 우선으로 유지. (b) 접착 문단 삭제는 md 충실성 우선.

---

## v3 전면 재이관 (2026-07-21, 프로그래밍 트랙 v3 스펙)

새 `09_데이터_검증과_EDA_리포트/9.1~9.6.md`(전면 재작성본)를 정본으로 concept.json·notebook.json을 **전면 재저작**했다. 기존 v2 산출물(위 기록)은 md 재작성 이전 버전이라 폐기·교체. 섹션 id·순서·개수는 curriculum.json과 동일 유지(변경 없음).

### 전체 구조
- 노트북 52셀(code 22 / markdown 30). 개념 6섹션 단일 body.flow. 셀 = `nb-s{N}-...` 유일 id.
- 저작 방식: 블록 불변 빌더(`nbbuild.make_code_cell`)로 correct-by-construction. full_solution은 블록 리스트를 join해 파생(concat 불변식 자동 보장). static_output은 **전 code 셀을 노트북 순서로 한 네임스페이스에서 연속 실행해 stdout을 셀별 캡처**한 실측값(하드코딩 아님). 검증 스크립트가 재실행으로 char-exact 재확인.
- 실행 환경: `tools/viz/.venv/bin/python`(py3.13.3 / numpy2.5.1 / pandas3.0.3), `MPLBACKEND=Agg`. 연속 실행 0 mismatch/22셀, 코드 내장 assert 전부 통과(= 옮긴 코드가 md 의도 코드와 동치임을 보증).

### 절별 셀 구성 변화
- **9.1 schema-validation** (code 4 / md 5): `nb-s1-setup`은 md의 "플랫폼 preloaded penguins" 전제를 정적 환경에서 재현하기 위해 **데이터 생성+메타 확인을 한 셀로 통합**(파일럿 규칙 2 소스 생성 셀 신설). PENGUINS_CSV 344행 리터럴은 기존 notebook.json `nb-s1-setup` hard variant에서 **verbatim 추출**(io.StringIO로 read_csv → shape (344,8), species 152/68/124 재현; 디스크 penguins.csv와 1바이트 차 = 말미 개행뿐, 동일 DataFrame). 이후 checks/broken/assert 셀은 md 코드 그대로. 좌측 개념은 새 md의 3소제목(5계약표/허용범위/데이터-로직 분리)로 재작성.
- **9.2 duplicates-and-missing-rate** (code 4 / md 5): duplicates/missing-rate/missing-groups/assert. md 코드 충실.
- **9.3 train-valid-test-split** (code 3 / md 5): splits/train-stats/overlap. **9.3엔 별도 assert 셀 없음** — md가 overlap 셀 안에 assert 2개를 포함(그대로 유지). 계보표 출력만 stdout.
- **9.4 visualizing-distributions** (code 4 / md 5): histogram-counts/correlation/figure(matplotlib)/assert. figure 셀 static_output은 **이미지가 아니라 수치**("figure panels: 2" 등, v2 §3-2). 이미지 자산 없음.
- **9.5 eda-report** (code 3 / md 5): profile/evidence/assert. md의 ```diff·```markdown 리포트 초안은 **실행 대상이 아닌 예시**이므로 markdown 셀(`nb-s5-md-diff`, `nb-s5-md-report`)로 배치.
- **9.6 ai-link-weak-claims** (code 4 / md 5): missing-audit/year-mix/claims/assert. 좌측 개념에 "건수 vs 비율" 구분 강조.
- 각 절 첫 셀 = 장면전환 markdown(다음에 무엇·왜). `> 이 절의 결론` + `### 데이터 출처와 라이선스`는 각 절 **마지막 markdown 셀**로. md의 AI 초안 diff/판정 장부/평가 선택 기록 등 ```text 예시는 markdown 셀 본문에 fenced로.

### 훅 3라벨 판단 지점 (중요)
새 md 9.1~9.6은 상단 인용에 **`> **TL;DR**:` 한 줄만** 있고 `왜 배우나요?`/`AI 어디에 쓰이나요?` 라벨이 없다. 그러나 우리 표준·v3 체크리스트는 3라벨 필수. → TL;DR은 md 문장 verbatim, **왜/AI 두 라벨 문장은 각 절 개념 산문에서 그대로 발췌·요약**해 우리 형식(emphasis 스팬+em대시)으로 이관(창작이 아니라 md 내용의 재라벨링). notes: 9.2/9.4는 md에 AI 언급이 옅어 각 md의 "삭제는 사람이 결정/근거표로 검산" 취지를 AI 라벨로 착지시킴.

### static_output 실측 차이
- **9.5 profile**: pandas 3.x에서 dict repr이 `'max_missing_pct': np.float64(3.2)`로 찍힘(numpy 스칼라 repr). md ```text는 `3.2`. **실측(np.float64(3.2)) 채택** — v3 스펙 명시 지시대로. 그 외 전 셀은 md ```text와 문자 일치.

### viz 판단 — 전부 재사용(신규 렌더 0)
6개 penguins 기반 frames를 실물 Read로 열어 새 md 수치와 대조 후 재사용:
- 9.1 `schema-contract-vs-batch`(type-check/allowed-check/range-check): **range-check 프레임은 리더가 이미 재렌더**(year=2019 → bill_length_mm=390.0, md broken 표본과 결속). 세 프레임 Read 확인: body_mass_g "3750" 문자열, Gentooo, bill_length 390 — md broken(문자열 체중/Gentooo/390.0)과 일치. → **index.json의 range-check state `alt`만 갱신**(구 year=2019 서술 → bill_length_mm 390.0 서술; 담당 레슨 viz 메타 내 stale alt 교정). label/frame 경로 무변경.
- 9.2 `duplicate-decision-branch`(delivery-copy/repeated-measure/different-penguins): 원자료 0/전달 2/집단 반복 329 일치. (different-penguins 프레임의 파란 박스 텍스트가 우측으로 살짝 넘침 = 경미한 렌더 결함이나 스펙상 "재렌더는 range-check만" 지시라 그대로 재사용.)
- 9.3 `year-boundary-timeline`(split/train-stats): 110/114/120, overlap 0, individual NOT VERIFIABLE, fill 3900.0/mean 4122.5/std 789.2/NOT ALLOWED 일치.
- 9.4 `mass-distribution-panels`(distribution/relation/within-groups): n=342 missing=2, r=0.871, within 0.468/0.642/0.703 일치. 단 distribution 패널은 body_mass 분포(노트북 히스토그램은 bill_length) — 둘 다 342/2로 사용 행·결측이 같고 패널은 "한 변수 분포" 개념 illustration이라 리더 검증대로 재사용. body_md는 프레임 실제 내용(체중 분포)대로 서술.
- 9.5 `evidence-claim-action-flow`(finding/blocked/action): sex 11/344, 7/1/3 일치.
- 9.6 `claim-verdict-board`(association/confounded/unconfirmed/needs-impact-test): 0.871, Biscoe 4716.0, Adelie 3688.4~3709.7, Gentoo 34/46/44, 7/1/3 일치.
- visual `body_md`는 전 절 math-track §4.4 상태별 문단 분리(상태 라벨 문단 첫머리) 재작성. 미참조가 된 구 비-penguins 엔트리(schema-contract-states 등)는 index.json에 보존(자동 미노출).

### distractor 설계(medium 전용)
subjects/01 §5 + 이 레슨 고유 오개념으로: read_csv에 io.StringIO 누락, dtype=="int64" 문자열 비교(개념이 경고하는 실수), 범위검사 notna 누락(NaN 오탐), `.copy()` 누락(SettingWithCopy), **valid/test 각자 통계로 표준화(9.3 누수)**, 전체 penguins 통계로 채움/표준화, 연도 비율을 전체 344로 나눔(9.6이 교정하는 실수), 판정 라벨 오분류(지원↔과장↔미확정), groupby 축 오선택 등.

### 검증 결과(스크립트 `verify_ch9.py`, 전 항목 PASS)
JSON 유효성 / 섹션 id·순서·개수 = curriculum / 훅 3라벨 전 절·학습목표·스스로확인하기 0 / 블록 정합(전 code 셀 전 변형: inline blocks==answers·앵커 count==1·hard 1슬롯 전체·distractor medium 동수·hints easy=슬롯수 medium=1 hard 없음·reveal easy=false else true·intentional_error=false) / 연속 실행 static_output char-exact(22/22) / binds 합집합=전 셀·중복0·순서=노트북 순서 / viz 참조·프레임·소스 실재·bound_section 정합·절당 visual 1 / stack enum(pandas·matplotlib만) / 수정내용 검증 기록 수치(344·346·dup 0/2·complete 333·sex 11·split 110+114+120=344·hist 100+185+57=342·corr 0.871·rates 6.4/0.9/2.5) 전부 재검산 통과.

### 판단 지점 요약
1. 데이터 생성+메타 확인 1셀 통합(preloaded penguins 정적 재현). 2. 훅 왜/AI 라벨을 md 산문에서 발췌 이관(3라벨 필수 충족). 3. 9.5 np.float64(3.2) 실측 채택. 4. index.json range-check alt만 갱신(재렌더 프레임과 정합). 5. 9.3 assert 셀 미신설(md가 overlap 셀 내 포함). 6. matplotlib 셀 출력=수치.

---

## v4 증분 반영 (2026-07-22)

### 라운드 성격·모드 판정
새 v4 md(9.1~9.6 + 수정내용.md)와 기존 v3 산출물을 절마다 문면 대조. 리더 정정(md=정본, 절별 증분/전면재이관 판정)에 따라 판정한 결과 **6개 절 모두 "증분(incremental)" 모드**로 진행. 근거: 6개 절 전부 서사 아크·데이터·핵심 수치(344·0/2·329·7/1/3·Adelie6/Gentoo5·333·3900.0·0.871·0.468/0.642/0.703·섬 평균 4716.0/3712.9/3706.4·Adelie 섬 3709.7/3688.4/3706.4·6.4/0.9/2.5%)·학습목표·섹션 순서가 v4 md와 일치. 기존 코드가 md의 절차형 코드를 evidence-table 스타일(schema_violations 함수·판정 컬럼 표)로 승격한 것은 v3 저작 스타일 선택이며 트랙표준 §7 evidence-table 관례에 부합, v4 baseline 서사 이동이 아님. → "크게 어긋남" 기준(서사·코드·소제목 대폭 상이) 미달, 전면 재이관 불필요.

### 절별 증분 반영 (전부 markdown 셀 신설 — code 셀 0건 변경)
v4 증분은 수정내용.md대로 전부 코드 파트의 정적 텍스트(schema YAML·CI 로그·정렬 JSON·SHA-256·검수 큐·manifest CI·캡션 계약·EDA 템플릿·독립 검토 판정표·`#### 다음 요청` 표제). 각 절 outro 직전에 markdown 셀 1개씩 신설(정적 로그는 실행 검증 대상 아님 → md fenced로 담음). code 셀·3변형·static_output·id 무변경(diff 최소화). 개념 flow 무변경(v4 개념 파트는 base 보존, 신규 산문·표 없음).

| 절 | 신설 markdown 셀 | 담은 v4 증분 |
|---|---|---|
| 9.1 | `nb-s1-md-registry` | `### 반복 계약은 schema/검증기로` + `schemas/penguins.yaml`(yaml) + tests 설명 + CI 차단 로그(text: test_valid_snapshot PASS…BLOCK_ON_SCHEMA_VIOLATION) + `#### 다음 요청` |
| 9.2 | `nb-s2-md-snapshot` | `### 읽기전용 snapshot` + 정렬 JSON(source/delivered/sex_missing_by_year·species/action=REVIEW_ONLY) + text(artifact·input_sha256 f204db2c…·source_mutated=false·queued_decisions) + `#### 다음 요청` |
| 9.3 | `nb-s3-md-manifest` | `### manifest+CI` + dataset-split CI 네 조건 로그(row_conservation/year_disjoint/train_only_preprocessing median=3900.0/manifest_hash + individual_leakage UNVERIFIABLE) + `#### 다음 요청` |
| 9.4 | `nb-s4-md-caption` | 코드파트 `[시각자료 예정: 2D…]` 텍스트 표식(이미지 미생성 유지) + 캡션 계약 로그(used_rows=342·excluded_missing=2·units·association scope·causal FORBIDDEN) + `#### 다음 요청` |
| 9.5 | `nb-s5-md-template` | `### 숫자/사람 해석 분리` + `docs/templates/eda-report.md`(markdown, {{근거ID}} 자리) + 검증 로그(report numbers VERIFIED·evidence links PRESENT·READY_FOR_HUMAN_REVIEW) + `#### 다음 요청` |
| 9.6 | `nb-s6-md-review` | `### 두 관점 독립 검토` + 역할표(evidence-auditor/causal-language-reviewer/사람 검수자) + `artifacts/eda-review.md` 판정표(HUMAN_REVIEW·final_approval PENDING_HUMAN) + `#### 다음 요청` |

binds_cells 6개 절 전부 outro 직전에 신설 셀 id 삽입(합집합 58==전 셀, 순서 부분수열, 누락·중복 0).

### 실측·viz 판단
- **code 셀 변경 0건** → 3변형 재저작·재설계 없음. 그럼에도 연속 실행 실측 재수행(tools/viz/.venv py3.13.3/pandas3.x): code 셀 22개 이어붙여 실행, static_output 문자단위 대조 **0 mismatch**. 신설 정적 로그의 수치도 실측 데이터와 전부 정합(SHA-256은 md의 데이터 자산 정적 예시로 그대로 인용 — 노트북은 self-contained 인라인 CSV 유지, 외부 파일 미참조).
- **viz 무변경**: 신규 viz 메모 없음. 9.4는 md가 실제 이미지 미생성 + `[시각자료 예정]` 텍스트 표식 유지 명시 → 기존 mass-distribution-panels 프레임 그대로(재렌더 없음). 개념 visual 6개 참조 전부 index.json items에 실재(bound_section 정합), 프레임 파일 실재. 미참조 legacy 엔트리(schema-contract-states 등 6개)는 보존(자동 미노출).

### 새 md 누락 검사 (v4 필수)
6개 md의 모든 `###`(76개)·`#### 다음 요청`(6개)·코드 펜스·표·viz 메모(7개)를 concept/notebook 반영 계수 대조. 신규 코드파트 `###`+`#### 다음 요청`(절당 1쌍, 9.4는 헤딩 없는 캡션 계약)은 위 6개 신설 셀에 전부 반영. 나머지 `###`(개념·기존 코드파트)는 기존 concept flow·notebook 셀이 커버(v3 저작이 일부 소제목을 통합·재서술 — 증분 라운드라 재서술분은 손대지 않음). **의도적 미반영**: 없음(모든 v4 신규 요소 반영). 

### 판단 지점 (사람 검수 요망)
1. **9.4 히스토그램 변수 차이(핵심)**: v4 md 9.4는 히스토그램을 `body_mass_g`(체중 구간 2500~6500 → 71/153/85/33)로 잡고 `### 종별 실제 요약`(species mass) 셀을 코드파트 앞에 둠. 반면 기존 v3 노트북 `nb-s4-histogram-counts`는 `bill_length_mm`(30~60 → 100/185/57)로 잡고, 기존 concept s4도 "부리 길이 히스토그램"으로 자기완결. 두 변수 모두 동일 학습목표(분포 + 구간합 342+결측2=344 검산)를 self-consistent하게 가르치고, md의 종별 mass 요약 수치는 기존 `nb-s5-profile`의 species_stats(Adelie 152/3700.7/190.0…)에 이미 존재(내용 손실 없음). "크게 어긋남" 기준 미달로 전면 재이관하지 않고 기존 bill_length 유지(validated·diff 최소화). **사람이 md-정본 정렬(body_mass 재이관 + mass-distribution-panels 프레임 재렌더) 여부를 결정할 지점.**
2. 신설 정적 로그는 전부 markdown fenced(실행 검증 대상 아님). SHA-256·CI 게이트명·artifact 경로는 md 정적 예시 그대로 인용(외부 실행 없음).
3. `#### 다음 요청` 프롬프트는 §5 AI 대화 관례(인용 콜아웃)로 배치, 신설 셀 내 registry/manifest/template 블록과 한 셀로 묶음(§10-1 셀 귀속 — 리듬 유지).

## v4 후속 — 9.4 히스토그램 body_mass 정렬 (리더 결정 2026-07-22)

리더 결정으로 9.4의 히스토그램 변수 불일치를 **md 정렬로 승격**(사용자 자료 정본). v4 md 9.4가 `body_mass_g`(구간 [2500,3500,4500,5500,6500], 건수 71/153/85/33, used 342 missing 2)를 쓰므로 관련 code 셀·프로즈를 md에 맞춰 재저작.

- **재저작 code 셀 3개(3변형·블록 계약)**: `nb-s4-histogram-counts`(bill_length[30,40,50,60]→100/185/57 → body_mass 4구간→71/153/85/33), `nb-s4-figure`(`axes[0].hist(mass)` + xlabel "body mass (g)"; 산점도·출력 3행 유지), `nb-s4-assert`(`counts==[71,153,85,33]`, `penguins["body_mass_g"].isna()`). 세 셀 모두 easy(슬롯2)·medium(슬롯3+distractor3)·hard(hard blocks concat==full) 계약 준수. distractor는 결측 미제거·auto bins·잘못된 열·오프바이원·within값 오용 등 흔한 실수로 구성. figure medium distractor에 구 변수 `bill_length`(미정의 이름 실수) 포함 — 정답 블록 아님.
- **프로즈 정렬**: concept `visualizing-distributions` 블록8 "부리 길이 히스토그램"→"체중 히스토그램", notebook `nb-s4-md-intro`(소제목 "체중 분포의 구간 합"·"체중을 네 구간으로"), `nb-s4-md-figure`("왼쪽에는 체중 히스토그램"). correlation 셀·상관 수치(0.871 / 0.468·0.642·0.703)는 md와 동일해 무변경.
- **viz**: 리더 지시대로 프레임 재렌더 불요(md가 `[시각자료 예정]` 텍스트 표식 유지). 기존 visual id `mass-distribution-panels`는 이미 body_mass 명명이라 그대로 유지.
- **실측 재검증**: 임베드 CSV로 counts [71,153,85,33]·sum 342·used 342·missing 2·overall 0.871 재계산 확인. 레슨 전 code 셀 22개 연속 실행 static_output 22/22 일치(0 mismatch). §7 전 항목 PASS.
- 셀 추가/삭제 없음(58셀 유지), binds 무변경, id 무변경.

## 흐름 주석·타입 어노테이션 패스 (2026-07-23, 담당 E — 트랙 표준 §4 / prog-comments-spec)

전 22개 code 셀에 흐름 주석(왜·어떤 판단인가) 추가. code 로직·데이터·출력·셀 배열 무변경.

- **주석 추가 셀**: 22/22. 셀당 분포 [4,4,3,1,2,2,2,1,2,3,3,2,2,3,1,3,2,1,2,3,2,1] — assert/verify 미니 셀은 1개, 다단계 표·함수 셀은 2~4개. 줄 번역이 아니라 "원자료 보존/train만 계산/구성 효과 점검/게이트 고정" 같은 판단을 서술. 3행 이상 무주석 셀 0개.
- **타입 어노테이션 부여 def 2개**: `nb-s1-checks` `schema_violations(data: pd.DataFrame) -> list[str]`, `nb-s5-profile` `profile(data: pd.DataFrame) -> dict`. 두 def 모두 easy/medium에서 슬롯이 아닌 문맥 라인이라 슬롯 answer 갱신 없음(full_solution·hard 블록에만 반영). 슬롯 answer 갱신 건수 0.
- **블록 정합 재보장**: full_solution은 3변형 공유 → 세 변형 모두 새 문자열로 갱신. hard는 slot0.answer==새 full, block_split은 원본 hard 블록에 같은 편집을 적용해 재분할(''.join==full, 주석은 뒤따르는 code 블록에 흡수 — 단독 주석 블록 0). easy/medium 슬롯 answer/블록/distractor/hints/reveal 무변경. 앵커 유일성(full.count(answer)==1) 전 슬롯 재확인.
- **재검증(①~⑤)**: ① JSON 유효(round-trip 바이트 동일) ② 블록 정합 22셀 66변형 PASS ③ 전 code 셀 절 순서 연속 실행 static_output 22/22 문자 단위 일치(주석·어노테이션이 출력 불변임을 실측 확인) ④ binds 미사용(변경 없음) ⑤ 3행+ 무주석 셀 0. concept.json은 text/visual만(code 블록 0), notebook markdown fenced python 0 → 주석 대상 없음.

## 시각화 3절 확장 — 9.5 matplotlib / 9.6 seaborn / 9.7 AI 시각화 (2026-07-24)

`visualizing-distributions`(9.4) 뒤에 3개 절을 삽입. 기존 9.1~9.4·eda-report·ai-link 섹션·셀·id 무변경(58셀 유지), 그 사이에 신규 31셀(code 12·markdown 19) 삽입 → 총 89셀. concept 6→9 섹션. viz 12→15개. curriculum.json·프론트 미러·시드는 리더 소관.

- **절 구성(흐름형 연속 규칙 §7)**: 신규 code 셀은 장 공유 스캐폴딩 `penguins`(nb-s1-setup)와 9.4가 만든 `mass`를 이어받아 순서대로 실행되는 단일 스크립트. 각 절: md-intro→code→md→code→…→md-ai→assert→md-recap→outro. 9.5(10셀)·9.6(12셀, seaborn 4그래프)·9.7(9셀, AI 대화 2md).
- **stack**: matplotlib 셀 6(anatomy·subplots·polish·aiviz-fix + 9.4 figure 계열), seaborn 셀 4(histplot·boxplot·heatmap·pairplot), pandas 셀 2 + verify/assert. seaborn은 enum 추가분(2026-07-24). 전 셀 role=practice, 원리 셀 0(도구 절 — subjects/01 §3 억지 스크래치 금지 준수).
- **차트 셀 출력 관례**: 차트 code 셀은 그림을 그리되 static_output은 **수치 print**(패널 수·격자 크기·종별 표본 수·사분위·상관·사용 행). 실제 그림은 frames viz 3종으로 우리가 렌더. wide DataFrame(heatmap corr·boxplot summary)은 터미널 폭 절단을 피하려 `.to_string()`으로 출력(pandas 3.x·환경 무관 결정성). AI 초안(잘린 축)은 실행하지 않는 예시라 markdown fenced code로 표기(§4 환경/AI 출력 규칙).
- **블록 계약**: 12 code 셀 × 3변형. easy 슬롯2·오답0·힌트=슬롯수, medium 슬롯3·distractor3(동수)·힌트1, hard 전체슬롯·blocks concat==full·힌트0. distractor는 흔한 실수 재현: `plt.figure`↔`subplots`, `plot`↔`scatter`, `ax`↔`fig` legend, `axes.ravel()` 누락, `dropna` 누락(344 vs 342), `unstack` 누락, `iloc[0,1]`↔`[0,0]`, `mean`↔`median`, 열 라벨 순서 뒤바꿈, `barh`·잘린 축 `set_ylim(3500,…)`(9.7 정답이 고치는 바로 그 실수), 비율 역수. 앵커 유일성 전 슬롯 확인.
- **frames viz 3종(renderer matplotlib, 소스 커밋)**: `figure-axes-anatomy`(parts/grid/polish — Axes 구성요소 주석·2×2 격자·탐색용 vs 공유용), `seaborn-statistical-views`(histplot/boxplot/heatmap — 실제 seaborn 렌더), `axis-honesty-states`(truncated/honest — 잘린 축 착시 7.85배 vs 실제 1.37배). DESIGN.md 팔레트(화이트 캔버스·INK·단일 블루+오렌지+잉크 종색), 프레임 내 한글 없음. 종색은 mass-distribution-panels와 동일(Adelie 블루·Chinstrap 오렌지·Gentoo 잉크).
- **실측 재현**: 데이터=penguins_data.load()(nb-s1-setup CSV와 문자 동일, CC0). seaborn 0.13.2 / matplotlib 3.11.0 / pandas 3.0.3 / numpy 2.5.1 (`tools/viz/.venv`). 검증 커맨드: `MPLBACKEND=Agg tools/viz/.venv/bin/python`로 (a) frames 렌더 8장, (b) 전 code 셀 full_solution을 노트북 순서로 이어붙여 실행. static_output은 그 연속 실행 실측을 build-time 캡처해 박음(지어낸 수치 0).
- **검증 ①~⑧(자체 게이트 스크립트) 전부 PASS(299 PASS·0 FAIL)**: ① JSON 유효 ② 9섹션·순서·4번째 뒤 3신규 ③ 훅 3라벨 신규 3절 ④ 블록 계약 12셀 36변형(인라인 blocks==answers·앵커 유일·문서순서 / hard join==full / distractor medium 동수 / hints easy=슬롯수·medium=1·hard=0 / reveal easy=false·med·hard=true) ⑤ **전 34 code 셀 이어붙여 실행 → 기존 s5·s6 assert 포함 예외 0, 신규 12셀 static_output 문자 단위 일치** ⑥ binds 합집합==89셀·각 1회·순서 부분수열 ⑦ 신규 viz 3종 참조·소스·프레임 8장 실재·frames 규격·GIF 0 ⑧ stack enum(matplotlib·seaborn·pandas).
- **개념 본문**: 3절 모두 body.flow(text/visual). flow-레거시 배타 준수(body_md 직속·summary·code_illustration 없음). 훅 TL;DR/왜/AI 3라벨, ###소제목 독립 블록, 표, 구분선, visual 1개(상태별 **[라벨]** 문단 분리 해설). 좌(왜·판단 기준)/우(노트북 실행) 분리 — 좌측 code 블록 0, AI 대화(요청/응답/해설)는 각 독립 text 블록(§5).
- intentional_error 셀 0(assert 셀은 모두 통과 설계). 향후 재렌더: `src/{figure-axes-anatomy,seaborn-statistical-views,axis-honesty-states}.py` 실행.
