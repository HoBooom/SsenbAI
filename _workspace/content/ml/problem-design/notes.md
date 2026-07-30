# notes.md — ml.problem-design (기계학습 1장: 문제 설계)

> **2026-07-30 초기화.** 이전 기록이 6,132줄로 불어 다음 저작자가 읽을 수 없는 상태였다.
> 규율은 `.claude/skills/content-refinement/`에, 절별 변경 이력은 git 커밋 메시지에 있으므로 비웠다.
> 전문은 `git show 4588da8:_workspace/content/ml/problem-design/notes.md`.
>
> **이 파일은 "현재 원고에 대해 참인 것"만 담는다.** 폐기된 판본의 기록을 쌓지 않는다.

저작 표준: `ml-track.md` v2(단일 구성 `variants.easy`·훅 `어디에 쓰이나요?`·viz 전량 렌더·assessment 제외).
정본 자료: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/01_기계학습_문제_설계/`(읽기 전용).

---

## 1. 데이터 카드 (라이선스 — 되살릴 수 없는 정보라 보존)

| 데이터 | 이 장의 사용 | 권리·주의 | 이 레슨에서의 취급 |
|---|---|---|---|
| UCI Bike Sharing | 예측 계약 맥락 | 공식 저장소 라이선스·인용 조건 최종 재확인 필요 | 필드 구조·시간 맥락만 참고. 화면 대여소 단위·시간은 교육용 가정으로 표시 |
| NYC TLC Yellow Taxi | 승·하차 시점·필드 가용성 | 공식 데이터 사전 필드 구조 사용, 값은 교육용 fixture | `ml-01-02-field-availability`의 레코드는 교육용 고정값(실제 운행 아님) |
| UCI Online Retail II | 출력 유형·재구매 기준선 | CC BY 4.0, DOI `10.24432/C5CG6D` | 라벨·12행은 맥락 참고 **합성 fixture**(실제 관측값 아님, 화면·본문에 명시) |
| Palmer Penguins | 라벨 없는 탐색·스케일 | 데이터 CC0. 공식 삽화는 별도 자산이라 재배포하지 않음 | 실습 2개는 **실제 9행 스냅샷**(`data/ch01/palmer_penguins_rows_1_10_complete.csv`, 원행 1·2·3·5·6·7·8·9·10). canonical 333행 CSV SHA-256 `030331f9…723c8`은 자료에 기록됐으나 이 레슨에는 미포함 |
| Open Images V7 | class·box·mask 설계 | annotation CC BY 4.0(Google LLC), 이미지 개별 CC BY 2.0 상태 landing page 재검증 필요 | 실제 이미지 자산 `pending` — 시각자료는 **교육용 도식**으로 대체 |

**실사 이미지는 Wikimedia CC0/PD만 쓴다**(2026-07-29 사용자 확정 — Oxford-IIIT Pet의 CC BY-SA 카피레프트는 반려).

## 2. 실측 재현 (하드 규칙)

- 실행기: `tools/viz/.venv/bin/python` (py3.13.3 / numpy2.5.1 / pandas3.0.3 / sklearn1.9.0 / matplotlib3.11.0)
- 각 실습은 자기완결. `static_output`은 실행 stdout을 **문자 단위 그대로** 채택한다.
- 블록 계약 자동 검증: slot answer가 `full_solution`에 정확히 1회 · 문서 순서·비겹침 ·
  `block_split.blocks == slot answers` · 슬롯 재삽입 == `full_solution`.
- 시각자료는 결정론(하드코딩·시드 고정). `python3 tools/viz/mathcheck.py <viz 디렉터리>` **exit 0 필수**.

---

## 3. 현재 상태 (2026-07-30)

| 절 | id | 분 | viz(접기 안) | caption | 접기 | 실습 셀 |
|---|---|---:|---|---:|---:|---:|
| 1 | `what-is-machine-learning` | 11.0 | 2 | 2 | 1 | 0 |
| 2 | `when-ml-is-needed` | 15.9 | 5 (2) | 5 | 2 | 2 |
| 3 | `prediction-unit-target-cost` | 21.4 | 5 (2) | 5 | 3 | 3 |
| 4 | `regression-classification-ranking` | 22.4 | 7 | 7 | 2 | 2 |
| 5 | `same-data-different-outputs` | 22.1 | 2 | 2 | 0 | 3 |
| 6 | `learning-without-labels` | 24.9 | 5 | 5 | 4 | 2 |
| 7 | `baselines-and-success-criteria` | 22.8 | 7 | 7 | 3 | 2 |

- 장 **140분** · `index.json` 35항목 전부 `interactive`(배치 33 / 미배치 2)
- `notebook.json` 14셀(code 12 · markdown 2) — 전건 `binds_cells` 결속, 고아 0
- `content_version: 2` · 상태 `in_review`(학습자 화면은 `instructor` 이상 로그인 필요)
- 분량 계량 = **보이는 글자**(`<태그>`·`*`·백틱·`|`·`#`·`>`·괄호·공백 제외).
  **`caption`은 세지 않는다** — 분량 지표에 넣으면 지울 유인이 생긴다(두 절이 실제로 전량 삭제해 반려됐다).

## 4. 규율 정본 (이 파일에 복사하지 않는다)

| 무엇 | 어디 |
|---|---|
| 개선↔검증 루프 | `.claude/skills/content-refinement/SKILL.md` |
| 검증자 진술 방식 | `.../references/critique-protocol.md` |
| 결함 유형 | `.../references/defect-taxonomy.md` |
| 블록·flow 계약 | `docs/content-schema.md` §3.2 · §8 |
| 시각자료 표준 | `.claude/skills/curriculum-authoring/references/visualization-standard.md` |
| 색 문법·기하 | `tools/viz/DESIGN.md` |

절별 변경 이력: `git log --oneline -- _workspace/content/ml/problem-design/`

---

## 5. 현재 원고가 지키고 있는 것

다음 라운드가 **분량을 이유로 지우면 이전 검수 지적이 되살아나는** 항목이다.
각 절 게이트(`gate0N.py`)가 앵커로 고정하고 있으므로 **게이트를 먼저 읽어라.**

- **극성 규약 `1 = 30일 무구매`** — 장 전체 규약. 7절이 한 번 `1 = 구매`로 뒤집혀 되잡은 이력이 있다.
  `ml-01-06-error-cost`(FN 8 · FP 2)·`ml-01-06-baseline-metrics` 주석까지 일관해야 한다.
- **`visual.caption` 33/33** — `ConceptFlow.tsx`의 `VisualCaption`이 시각자료 **아래·해설 위**에
  렌더하는, 그림에 눌러 볼 상태가 있다는 **유일한 신호**다. 본문의 `**[라벨]**` 문단은 상태의
  *내용*은 말해도 "눌러야 한다"는 사실은 말하지 않는다.
- **`정답 열이 있는가 / 없는가`** — 5→6→7절을 관통하는 척추. 6절의 이웃 유지율 `84.0%`는
  **정답 열 없이** 계산되는 값이고, 7절 起는 이를 무라벨 쪽에 명시한 뒤 `20 GBP`·`여덟 명`에만
  `정답 열이 있는 계약에도`를 걸어야 한다. 7절 게이트가 **문자열 위치 관계**로 검사한다.
- **1절 → 6절 인용** — 6절이 `1절이 **아무리 기다려도 생기지 않는 정답**의 예로 든 그 문장`으로
  부른다. 대상은 1절의 `"우리 고객을 몇 개 유형으로 나눠 주세요"`.
- **접기의 존재 이유** — 참조 데이터 / 곁가지 깊이 / 절 잇기 **셋뿐**. 하한은 raw 300자(**제목 포함**)
  이거나 시각자료·표·코드 포함. 크기는 필요조건이지 충분조건이 아니다 — 하한을 넘겨도
  주 논지·논거·순서 주장이면 접지 않는다.
- **점검문제와 그 답은 개념 본문에 두지 않는다** (사용자 지시 2026-07-30 —
  학습자 점검은 절 학습이 끝난 뒤 별도 문제 풀기로 간다).
- **`all()`은 거부권이 아니라 "전부 필요"** (2절). 준비도 게이트는 **7칸**이다.

---

## 6. 도구를 쓸 때 — 이 레슨에서 실제로 물린 것들

- **자산 `.py`를 함부로 실행하지 마라.** 다시 돌리면 배포된 `.html`과 다른 파일이 나온다
  (`@media` 블록 중복, 바이트 수 변화). `max_height_px` 실측값은 **배포본 기준**이다.
- **`git checkout`으로 되돌리지 마라.** `_workspace/content/**`는 대부분 미커밋이었고 이것으로
  다른 저작자의 작업 19건이 날아간 적이 있다. **편집 직전 자기 백업**에서 복원한다.
- **`git diff --stat` 크기를 무결성 신호로 쓰지 마라.** `json.dumps(indent=2)` 전체 재직렬화는
  1줄 수정도 400줄 diff로 보이게 하고, 반대로 기준선이 무너진 뒤에는 큰 손실이 작은 diff로 보인다.
  **불변식을 직접 세라** — `index.json` 35/`interactive` · viz 수 == 비지 않은 caption 수 · 셀 결속.
- **diff는 필드 단위로.** `body_md`만 보면 필드 하나가 통째로 사라져도 표에 오르지 않는다
  (두 절이 이렇게 캡션을 잃었다). **블록을 처음부터 새로 만드는 빌더 패턴은 모르는 필드를
  조용히 떨어뜨린다** — 확정본을 *읽어서* 고치거나 원본 키 집합과 대조하는 assert를 걸어라.
- **돌연변이 오라클은 게이트 상수를 `import`하지 마라.** 세 절이 앵커 피복률 100%를 보고했고
  셋 다 동어반복이었다. 모집단은 **본문 전 텍스트 필드**에서 뽑고, 보고에 **오라클이 게이트와
  독립인지** 명시하라. 독립으로 재면 이 레슨은 33~47%다.
- **앵커에 짧은 문자열을 걸지 마라.** `|---|---|`는 `|---|---|---|`의 부분문자열이라 다른 표가
  대신 통과시켜 준다. 줄 전체·정의 전체로 걸어라.
- **문자열 존재만 요구하면 N회 중 N−1회까지 지워도 통과한다.** 등장 횟수 하한을 함께 걸어라.
- **한국어 활용형** — `(?:올리|높이)`는 `올립니다`를 잡지 못한다(올+**립**).
- **근거를 적을 때 확인한 방법을 함께 적어라.** 색은 소스의 `var(--viz-*)` 이름이 아니라
  **렌더 계산값**으로 판정한다(런타임에 만들어지는 문자열은 소스에 아예 없다).
  결론이 옳아도 근거가 거짓이면 다음 라운드가 그것을 규칙으로 승격시킨다.
- **게이트는 통독을 대체하지 못한다.** 이 레슨에서 실제로 잡힌 결함의 다수가 통독에서 나왔다.
