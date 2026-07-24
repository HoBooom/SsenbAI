# pandas-explore — 저작 노트

## 2026-07-19 6장(pandas I) 개념 본문 저작

### 장 전체 설계

- **단일 예제 데이터셋**: 행 10 × 열 5(`user_id`·`plan`·`sessions`·`minutes`·`signup`)를 1절 첫 code 블록에서 만들고 6절까지 그대로 이어 쓴다. 표 안에 학습용 결함 3종을 미리 심었다 — 결측 1개(`minutes` 6번 행), 극단값 1개(`980.0`), 대소문자 오타 범주 1개(`"Free"`). 3절(첫인상)에서 결측·극단값이, 5절(빈도)에서 오타 범주가 드러나고, 6절(AI 요약 검증)에서 셋이 한꺼번에 회수된다.
- **좌측 본문 code 리듬**: spec §3에 따라 이번 범위는 개념 전용 저작이므로 [코드→출력→해설]을 좌측에서 온전히 사용했다(트랙 표준 §3의 좌우 역할 분리는 notebook.json 저작 시점에 재검토 필요 — 아래 "미해결" 참조).
- **자기완결성**: 2절 파일 로딩은 `tempfile.mkdtemp()`로 임시 폴더를 만들고 `to_csv`/`to_parquet`/`to_json`으로 파일을 **먼저 만든 뒤** 읽는다. 외부 파일·네트워크 의존 없음.

### 섹션별 콘텐츠 축(①개념 ②AI 연결 ③표기 차이 ④코드 ⑤실무)

| 절 | 축 적용/생략 |
|---|---|
| 1 series-and-dataframe | ① Series/DataFrame 정의 ② `X = df[[...]]` / `y = df["label"]` 자리 ④ code 4개 ⑤ 특성/정답 분리. ③은 "수학 표기 vs 코드"가 아니라 **대괄호 1개 vs 2개**라는 이 트랙식 표기 차이로 대체(visual + 전용 소제목). |
| 2 loading-files | ① 형식별 보존 정보 ② 학습 데이터 첫 관문 ④ code 5개 ⑤ `parse_dates`·`dtype`·`na_values`. ③ 표기 차이 없음 — 대신 "파일 표기 vs 메모리 타입"의 간극을 다룸. |
| 3 first-impression | ① head/info/describe 역할 ② AI에 건넬 맥락이 이 세 줄 출력 ④ code 4개 ⑤ 확인 목록 만들기. ③ 없음. |
| 4 filtering-and-sorting | ① 불리언 마스크 2단계 ② 세그먼트 절단 코드 검토 ④ code 5개(에러 재현 2개 포함) ⑤ `.loc` 수정 vs `.copy()` 분리. ③ 파이썬 `and`/`or` ↔ pandas `&`/`|`/`~` — 이 절의 표기 차이 축으로 명시. |
| 5 distribution-and-frequency | ① 분위수·빈도 ② 라벨 쏠림과 정확도 착시 ④ code 4개 ⑤ 7장 정제·9장 EDA로의 연결. ③ 없음. |
| 6 ai-link-verify-summary | ① 요약=주장 ② 재확인 나선의 출발점 ④ code 2개(요약 재현 + 검산) ⑤ 요청에 검증 기준 넣기. ③ 없음(서사·검증 절이라 코드 최소화 — 트랙 표준 §2 "코드 0~2개 허용" 취지). |

### 시각자료 — 난점 스캔 → 표현 선택 → 상태 구성

viz는 4개(섹션 3·5는 0개). pandas 출력 자체가 표 형태라 3·5절은 [코드→출력→해설]로 충분하다고 판단했고, 대신 **구조가 바뀌는** 지점(그릇 전환·왕복 손실·행 선택·주장 대조)에만 배치했다.

1. `series-vs-dataframe-states` (1절, 3상태 `frame`/`series`/`subframe`)
   - 난점: `df["a"]`와 `df[["a"]]`가 화면상 비슷해 보여 1차원/2차원 구분이 안 잡힌다.
   - 표현: DataFrame 격자(트랙 표준 §6) + 꺼낸 결과를 오른쪽에 나란히. shape 라벨로 착지.
   - 표시는 4개 열 발췌(`signup` 제외) — 본문 visual.body_md에 명시.
2. `file-roundtrip-states` (2절, 3상태 `csv`/`parquet`/`csv-parsed`)
   - 난점: "저장했다 읽으면 그대로"라는 가정. dtype 유실은 에러가 아니라 조용한 변화라 코드 출력만으로는 인상이 약하다.
   - 표현: 박스-화살표 파이프라인 + 저장 전/후 dtype 목록을 같은 자리에 대비. 유실은 ORANGE, 보존은 PRIMARY.
   - 수치 출처: 본문 code 블록 `typed.dtypes` / `from_csv["signup"].dtype` / `fixed.dtypes` 실행 출력.
3. `filter-sort-states` (4절, 4상태 `table`/`mask`/`filtered`/`sorted`)
   - 난점: `df[df["x"] > 100]`의 중간 산물(불리언 마스크)이 코드에 안 보인다. 필터·정렬 후 인덱스가 0부터 다시 매겨지지 않는다는 사실도 놓치기 쉽다.
   - 표현: 같은 격자를 유지한 채 마스크 열이 생기고 → 행이 걸러지고 → 순서가 바뀌는 3단 전개. 왼쪽 인덱스 열을 모든 상태에서 노출해 `1,4,7` / 정렬 후 `4,1,7,3…`이 눈으로 확인되게 했다.
   - `table` 상태만 마스크 열이 없어 그래픽이 약간 왼쪽에 치우친다 — 상태 간 격자 위치 고정(크기 흔들림 방지)을 우선한 의도적 선택.
4. `verify-summary-states` (6절, 3상태 `claim`/`recount`/`mismatch`)
   - 난점: AI 요약은 깔끔한 표로 와서 "확인할 것이 있다"는 감각 자체가 생기지 않는다. 주장↔검산 코드의 1:1 대응을 보여 줘야 한다.
   - 표현: 좌(주장)–우(검산) 2열 대조. `claim`에서 우측은 `?`로 비워 두어 "아직 아무것도 확인되지 않음"을 시각화.
   - 판정 라벨은 OK / WRONG / MISLEADING 3종 — 평균 161.6은 값이 맞지만 해석이 틀린 경우라 WRONG과 구분했다.

디자인: 전 프레임 `textframe.py`(4장에서 복사) + 신규 `tableframe.py`(격자·박스·화살표) 사용, 고정 캔버스 1280×720, `bbox_inches` 미사용, 프레임 내 한글 0. 전 13프레임 Read 자가 검수 완료(한글 유입·잘림·본문 수치 결속 확인).

### static_output 검증

- 실행 환경: `tools/viz/.venv/bin/python` — **Python 3.13.3 / pandas 3.0.3 / pyarrow 25.0.0**. 이 venv에 pandas·pyarrow·openpyxl을 이번 작업에서 설치했다(기존에는 manim·matplotlib만 있었음).
- 검증 방식: `concept.json`의 code 블록을 **문서 순서대로 하나의 네임스페이스에서 이어 실행**하고 stdout을 저장된 `static_output`과 문자 단위 비교. 결과 **PASS 22 / FAIL 0 / SKIP 2**(SKIP은 아래 에러 데모 2개로, 별도 스크립트 실행으로 검증). 검증 스크립트는 스크래치패드에 두었고 재실행 절차는 "code 블록을 순서대로 exec 후 diff"로 동일하게 재현 가능하다.
- **pandas 3.x 표기 주의(중요)**: 이 버전은 문자열 열 dtype을 `str`로 표시하고(2.x는 `object`), 클래스 이름을 `<class 'pandas.Series'>`로 찍는다(2.x는 `pandas.core.series.Series`). 두 차이 모두 본문 해설에서 "버전에 따라 다르게 보인다"고 밝혀 두었다 — 학습자 환경이 2.x여도 오해가 없게 하기 위함.
- **에러 재현 2건(4절)** — 실측 후 트랙 표준 §4 경로 일반화 규칙 적용:
  - `ValueError: The truth value of a Series is ambiguous …` — `and`로 두 마스크를 묶은 코드. 실행 파일 경로를 `/home/user/project/example.py`로, pandas 내부 프레임 경로를 `/home/user/project/.venv/lib/python3.13/site-packages/pandas/core/generic.py`로 치환했다(행 번호 1513·앵커·메시지 본문은 실측 그대로). 서드파티 라이브러리 프레임은 stdlib(`/usr/lib/...`)가 아니므로 프로젝트 가상환경 경로 형태로 일반화했다.
  - `ChainedAssignmentError` 경고(에러 아님, 프로그램은 계속 진행) — `df[조건]["열"] = 값`. 경고 헤더의 파일 경로만 `/home/user/project/example.py:4`로 치환. 출력 마지막 줄 `980.0`이 "수정이 사라졌다"는 증거이므로 그대로 보존.
  - 두 데모는 chapter df와 혼동되지 않도록 변수명을 `small`로 두고 3행짜리 축소판을 썼다(explanation_md에 축소판임을 명시). 연속 실행 검증에서는 이 두 블록을 제외해 chapter `df` 상태가 오염되지 않게 했다.

### 판단이 필요했던 지점

1. **parquet 왕복 대비를 만들기 위해 `signup`을 먼저 `to_datetime`으로 변환**했다. 원본 그대로(문자열)면 csv와 parquet의 왕복 결과가 똑같이 `str`로 나와 "형식 차이"가 드러나지 않는다. 그래서 2절 첫 code 블록에서 타입을 확정한 `typed`를 만들고, 그 표를 저장·재로딩한다.
2. **excel은 code 블록으로 만들지 않았다.** `pd.read_excel`은 `openpyxl` 설치 여부에 따라 동작이 갈리는 환경 의존 경로라 트랙 표준 §4의 "환경 의존 출력은 code 블록 금지"에 해당한다 — text 블록의 fenced code(`$ pip install openpyxl`)와 산문으로 다뤘다.
3. **3·5절 viz 0개.** 두 절은 pandas 출력(표·요약 통계·빈도표) 자체가 시각 자료 역할을 하고, 난점 스캔에서 "그림이어야만 풀리는 지점"이 잡히지 않았다. 5절 히스토그램도 검토했으나 행 10개로는 분포 그림이 오히려 오해를 준다고 판단해 제외(분포 시각화는 9장 EDA 소관).
4. **6절 한 줄 정리 1개**(종합·연결 절 기준 0~1개). 4절은 소제목 5개라 트랙 표준 §3 예외에 따라 3개까지 허용 범위 안에서 3개를 배치했다.
5. **AI 응답 예시의 의도적 오류 해소**: 6절 AI 요약 표에 오류 2개(요금제 4종·결측 없음)와 오해 1개(평균 161.6)를 심었고, 곧바로 이어지는 code 블록과 해설에서 "왜 그 숫자가 나왔는지(`nunique()`는 정직하게 4를 답한다)"까지 밝혀 학습자가 틀린 값을 정답으로 기억한 채 떠나지 않게 했다(트랙 표준 §5).
6. **나선 회수**: 6.6은 4장(에러→검증)의 "작은 테스트로 확인하기"를 1문장으로 회수하고, 9장(해석 검증)·10장(설계 판단)으로 이어지는 세 단계 구조를 명시했다.

### 미해결 / 후속

- **notebook.json 미저작**(spec §6 — `implementations[]` 스키마 블로커). 6장은 트랙 표준 §7의 **흐름형**이므로, 마이그레이션 후 저작 시 이 문서의 데이터셋(10행 5열, 결함 3종)을 그대로 이어 쓰면 준비→탐색→요약 단일 서사가 성립한다.
- 위 저작 시 트랙 표준 §3의 **좌우 코드 중복 금지**를 적용하려면 좌측 본문 code 블록 일부(특히 3절 head/info/describe 연속)를 축약할지 검토가 필요하다. 현재는 개념 전용 기준으로 저작돼 있다.
- pandas 3.x 표기(`str` dtype)는 플랫폼 검수자·학습자 환경 버전 정책이 정해지면 재확인 대상이다.

## 2026-07-19 6장 실습 노트북(notebook.json) 저작 — 트랙 첫 노트북·표준 파일럿

### 구성

13셀 = markdown 7 + code 6. 전 코드 셀 `stack: "pandas"` / `role: "practice"` / 3변형(easy·medium·hard). 탭 병기 없음, 의도적 에러 셀 없음.

| # | 셀 | 학습 목표 |
|---|---|---|
| 1 | `nb-build-frame` | 딕셔너리 → DataFrame, `shape`·`head(3)`로 형태 확인 |
| 2 | `nb-csv-roundtrip` | CSV 왕복에서 `dtype={"store_id":"str"}`·`parse_dates`로 문자열 ID·날짜 보존 |
| 3 | `nb-quality-check` | `duplicated(subset=...)`·`isna().mean()` 점검 후 `drop_duplicates` |
| 4 | `nb-filter-sort` | `.loc[행조건, 열목록]` 두 조건 결합 + 내림차순 정렬 |
| 5 | `nb-tail-share` | `quantile(0.9)` 경계 → 상위 구간 필터 → 매출 몫 계산 |
| 6 | `nb-summary-series` | 점검 결과를 `pd.Series` 요약 한 덩어리로 정리 |

markdown 접착 셀은 도입(다루는 데이터·목표) + 장면 전환 5개(왕복·점검·조회·상위구간·요약) + 마무리(7장 연결). 좌측 개념 재설명 없이 "지금 무엇을 할 차례이고 왜인지"만 담았다.

### 데이터 — 좌우 중복 회피

좌측 개념은 **요금제·통화시간 10행 5열**(결함 3종: 결측 minutes / 극단값 980 / 대소문자 `Free`)을 쓴다. 노트북은 완전히 다른 **매장 주문 로그 12행 6열**(`order_id`·`store_id`·`city`·`channel`·`amount`·`ordered_at`)을 새로 만들고, 결함도 다른 3종을 심었다 — **중복 `order_id`(1005 2회)**, **결측 `amount` 1건**, **앞자리 0 문자열 ID(`"007"`)**. 과제도 좌측에 없는 것으로 골랐다:

- `duplicated`/`drop_duplicates`(좌측 없음), `isna().mean()`(좌측은 `isna().sum()`)
- `read_csv(dtype={...})`로 앞자리 0 유실 대비(좌측은 csv↔parquet datetime 유실 대비)
- `.loc[행조건, 열목록]` 동시 선택(좌측은 `df[mask]`)
- 스칼라 `quantile(0.9)` 임계 → 상위 구간 매출 몫(좌측은 `quantile([0.5,0.9])` 출력까지)
- `pd.Series` 요약 카드(좌측 없음)

겹치는 표면은 `read_csv(parse_dates=)`·`sort_values`·`head`뿐이며, 데이터·목적·조합이 모두 달라 같은 코드의 반복이 아니다. **notes 앞 절의 "동일 데이터셋을 이어 쓰라"는 후속 메모는 리더 spec §4(다른 데이터·다른 과제)가 우선하므로 폐기한다.**

### 연속 실행 검증

- 환경: `tools/viz/.venv/bin/python`(Python 3.13.3 / pandas 3.0.3).
- 방식: 코드 셀 6개의 `full_solution`을 순서대로 **하나의 네임스페이스에서 이어 실행**(`exec`)하고 각 셀 stdout을 3변형의 `static_output`과 문자 단위 비교. `orders`(1) → `loaded`(2) → `clean`(3) → `big`/`top`/`summary`로 상태가 이어진다. import·데이터 생성은 1셀에 몰았다.
- 검증 스크립트: 스크래치패드 `validate_nb.py`(JSON·블록 정합·distractor 규칙·2축 난이도·`ast.parse`·연속 실행 대조를 한 번에). 재현 커맨드:
  `tools/viz/.venv/bin/python <scratch>/validate_nb.py` → `cells: 13 code: 6 md: 7 / FAILURES: 0`.
- 데이터는 셀 안에서 생성, 파일은 `tempfile.mkdtemp()` — 외부 파일·네트워크·난수 없음(시드 불요).

### 난이도 설계

세 변형은 같은 `full_solution`을 공유하고 **블록 분할 입도와 빈칸 수만** 다르다.

- **easy**: 슬롯 1~2개(나머지 코드는 고정 문맥으로 렌더), 오답 없음, 빈칸별 힌트, `reveal_on_complete:false`.
- **medium**: 코드 전체를 잘게 쪼갠 블록이 모두 슬롯, 오답 = 정답 블록 수와 동수, 힌트 1개로 축소.
- **hard**: 가장 잘게 쪼갠 블록이 모두 슬롯(예: 2셀 8블록, 1셀은 데이터 리터럴을 헤더/본문으로 분리), 오답·힌트 없음.

셀별 슬롯 수(easy/medium/hard): 2/3/4 · 1/6/8 · 2/4/4 · 1/4/5 · 2/5/5 · 2/7/7 — 전 셀에서 easy ≤ medium ≤ hard 성립.

### 블록 정합 — 렌더러 실제 계약 (2026-07-19 리더 확정, 초판 오류 정정)

초판은 리더 spec §8 문언(`"".join(blocks) == full_solution`)을 따라 easy의 `blocks`가 코드 전체를 타일링하게 저작했으나, 리더가 `frontend/src/lib/cell.ts`·`CodeSkeleton.tsx`를 직접 확인한 결과 **레퍼런스(cv 픽스처) 방식이 옳고 §8이 틀린 것**으로 판명돼 스펙이 정정됐다. 확정 계약은 다음과 같다.

- **모드 판별**: `slots.length === 1 && slots[0].answer.trim() === full_solution.trim()` → 전체 재구성 모드, 아니면 인라인 모드.
- **인라인 모드**: 렌더러가 각 `slot.answer`를 `full_solution`에서 찾아 그 자리만 빈칸으로 만들고 나머지는 고정 문맥으로 그린다. 팔레트 = `block_split.blocks`(+ medium은 `distractors`). 따라서 **`blocks == [s.answer for s in slots]`**여야 하며, 타일링하면 갈 곳 없는 블록이 팔레트에 뜬다.
- **전체 재구성 모드**: 각 블록이 `full_solution`에 순서대로·비중첩으로 등장하면 된다(단순 결합 일치가 아니며 블록 사이 공백·빈 줄은 고정 문맥).

정정 작업: **easy 6변형의 `blocks`만** 슬롯 정답들과 동일하게 축소했다(각각 3→2, 4→1, 4→2, 4→1, 4→2, 5→2). `full_solution`·`slots`·`static_output`·`hints`는 손대지 않았다. medium·hard 12변형은 이미 `slots == blocks`라 계약을 충족했다.

이 노트북의 hard는 슬롯이 여러 개이므로 판별식상 **인라인 모드로 렌더된다** — 다만 슬롯이 코드 전체를 덮으므로 화면상 전체 재구성과 동등하며, 인라인·전체 재구성 두 계약을 모두 만족하도록 검증했다.

**슬롯 앵커 유일성**: 인라인 모드는 `slot.answer`를 문자열 검색으로 앵커하므로 같은 문자열이 `full_solution`에 두 번 나오면 잘못된 자리에 빈칸이 뚫린다. 전 18변형의 모든 슬롯 정답에 대해 `full_solution.count(answer) == 1`을 검증했다(위반 0). **이 불변식은 스펙에 없으니 명문화를 제안한다.**

### 검증 재실행 (정정 후)

`tools/viz/.venv/bin/python <scratch>/validate_nb.py` → 인라인 계약(easy·medium `blocks == [s.answer]`) · 전체 재구성 계약(hard 순서·비중첩 등장) · medium 전용 distractors 동수 · easy≤medium≤hard 빈칸 축 · `ast.parse` · reveal 플래그 · 스택 enum · **연속 실행 6셀 stdout ↔ 18변형 `static_output` 문자 단위 일치** 전항목 **FAILURES 0**.

**medium distractor 소재**(subjects/01 §5 준수 — 전부 "그럴듯하지만 조용히 틀린" 것):
- 1셀 `orders.size`(원소 수 ≠ 크기), `head()`(행 수 다름)
- 2셀 `dtype={"store_id":"int"}`(앞자리 0 유실), `to_csv(...)` index 미지정, `Path("./data")`(존재하지 않는 고정 경로)
- 3셀 **`drop_duplicates(..., inplace=True)`**(`clean`이 `None`이 됨 — inplace 혼동), `duplicated()` subset 누락, `isna().sum()` 대 `mean()`
- 4셀 **`and`로 마스크 결합**(ValueError), `clean[...]` 2차원 인덱싱, `ascending` 누락(정렬 방향 반대)
- 5셀 `quantile(90)`(0~1 스케일 오해), 집계 전 무의미 정렬(`sort_values().head(1)`), 몫을 건수로 나누기
- 6셀 `len(loaded)`(중복 제거 전 표 참조 — 얕은 참조 오염 계보), `mean` 대 `median`, `notna` 대 `isna`, `nunique` 대 `count`

### 판단이 필요했던 지점 (리더 보정 요청)

1. ~~**블록 정합 규칙이 레퍼런스와 모순된다.**~~ **[해소됨 2026-07-19]** 리더가 렌더러 코드를 확인해 **레퍼런스가 옳고 spec §8이 틀렸음**을 확정했고 스펙이 정정됐다. easy 6변형을 정정 계약에 맞춰 수정 완료 — 상세는 위 "블록 정합 — 렌더러 실제 계약" 절. 게이트 단언 6(`join == full_solution`)도 같은 이유로 폐기·재작성 대상이다.
2. **셀 개수 기준이 없다.** 흐름형 1장에 code 6 + markdown 7로 잡았다(변형 18개 저작). 준비 2 · 탐색 2 · 요약 2의 3막 구성이 서사가 끊기지 않는 하한이라고 판단했다. 7·9장도 6±1을 기준으로 삼기를 제안한다.
3. **hard 블록 입도의 하한이 불명확하다.** 데이터 리터럴(20줄)을 어디까지 쪼갤지가 판단 지점이었다 — 딕셔너리 항목까지 쪼개면 "타이핑 재현" 수준이 되어 학습 가치가 없다고 보고 **헤더 / 딕셔너리 본문**의 2블록까지만 쪼갰다. "블록은 의미 단위 1개, 최소 1행"을 스펙에 명문화하기를 제안한다.
4. **`drop_duplicates`가 6장 범위인지.** 정제는 7장 소관이나, 중복 점검 없이는 "쓸 수 있는 표인가" 서사가 닫히지 않아 **점검의 일부로만**(파생·결측 처리 없이) 포함했다. 7장에서 결측·이상치 처리를 다룰 때 중복 제거를 다시 설명하지 않도록 분담 확인 필요.
5. **`q90: 80399.99999999999`**를 실측 그대로 뒀다. 값을 예쁘게 만들려 데이터를 조작하는 것은 트랙 표준 §4 위반이므로, 대신 직전 markdown 셀에서 "분위수는 보간이라 딱 떨어지지 않을 수 있다"고 한 줄로 회수했다.
6. **easy hints 개수**: 슬롯 수와 동수(1~2개)로 맞췄다. medium은 가장 헷갈리는 지점 1개만 남겼다. 스펙에 명시가 없어 관례로 굳힐지 판단 필요.


---

## `binds_cells` 절↔셀 바인딩 (2026-07-20, B안 계약)

`concept.json` 각 절에 `binds_cells`를 저작해 섹션 페이지(`/lessons/{id}/s/{no}`)에서 그 절의 실습을 만나게 했다.
매핑 근거는 **셀 `learning_objective` ↔ 절 제목·본문의 학습 목표 일치**이며, markdown 셀은 계약 §3에 따라 **바로 뒤 코드 셀과 같은 절**(마무리 markdown은 직전 코드 셀의 절)에 붙였다.

### 절 → 셀 매핑

| # | 절 | 바인딩된 셀 |
|---|---|---|
| 1 | Series와 DataFrame — 한 열과 한 표의 차이 (`series-and-dataframe`) | `nb-intro` · `nb-build-frame` |
| 2 | 파일 로딩 — csv, excel, json, parquet (`loading-files`) | `nb-md-load` · `nb-csv-roundtrip` |
| 3 | head, info, describe — 데이터의 첫인상 읽기 (`first-impression`) | `nb-md-check` · `nb-quality-check` |
| 4 | 행과 열 고르기 — 필터링과 정렬 (`filtering-and-sorting`) | `nb-md-filter` · `nb-filter-sort` |
| 5 | 값의 분포와 빈도 확인하기 (`distribution-and-frequency`) | `nb-md-tail` · `nb-tail-share` |
| 6 | AI 연결: AI가 만든 데이터 요약 결과를 사람이 다시 확인하기 (`ai-link-verify-summary`) | `nb-md-summary` · `nb-summary-series` · `nb-outro` |

### 판단이 필요했던 지점

- 3절 `first-impression`(head·info·describe)에 `nb-quality-check`(중복·결측 세기)를 붙였다. 문법 이름은 다르지만 절의 학습 목표가 "표를 처음 받았을 때 신뢰도를 읽는다"이고 셀 목표가 그 판단의 실행이라 일치한다.
- 6절(AI 요약 재확인)에 `nb-summary-series`와 마무리 markdown `nb-outro`를 붙였다. `nb-outro`는 뒤따르는 코드 셀이 없으므로 계약 §3에 따라 직전 코드 셀의 절에 귀속했다.

---

# v2 전면 재저작 (2026-07-20) — 개선본 학습자료 6.1~6.6 이관

소스: `ssenbai_학습자료/프로그래밍.데이터 for 인공지능/06_pandas_I_학습_가능한_표_만들기/6.1.md ~ 6.6.md`
표준: `prog-v2-spec.md`(리더 배포) + programming-data-track.md + subjects/01-programming-data.md + content-schema §3.2·§4.0·§4.1·§6.1·§8.

이 커밋은 부분 보완이 아니라 **교체**다. 기존 concept.json(주문 로그 `orders` 데이터)·notebook.json(13셀)은
새 자료의 Online Retail II / Palmer Penguins 데이터로 완전히 대체됐다. 위 v1 메모(`binds_cells` 매핑 표 포함)는
이력으로 남기되 **현행 아님** — 절↔셀 매핑은 아래 표가 정본이다.

## 1. 절별 이관 결과

| 절 | concept 블록(소제목) | 노트북 셀(code/md) | 변형 |
|---|---|---|---|
| 6.1 `series-and-dataframe` | 19 (4) | 14 (6/8) | 6×3 |
| 6.2 `loading-files` | 25 (5) | 13 (5/8) | 5×3 |
| 6.3 `first-impression` | 22 (5) | 16 (7/9) | 7×3 |
| 6.4 `filtering-and-sorting` | 24 (5) | 14 (6/8) | 6×3 |
| 6.5 `distribution-and-frequency` | 21 (5) | 18 (8/10) | 8×3 |
| 6.6 `ai-link-verify-summary` | 18 (4) | 16 (6/10) | 6×3 |
| **합계** | **129 (28)** | **91 (38/53)** | **114 변형** |

전 절 `implementations` 1개(탭 없음), `role: "practice"`, easy·medium·hard 3변형.
`stack`은 `pandas` 37셀 + `python` 1셀(`nb-s2-write-csv` — 표준 라이브러리 `tempfile`/파일 쓰기가 학습 대상,
트랙 표준 §4 framework 규칙에 따라 배관 셀은 `python`).

## 2. static_output 실측 검증

전 38셀을 **절 순서대로 이어붙여 한 번에 실행**해 셀별 stdout을 캡처하고 문자 단위로 대조했다(누적 상태 연속).

```bash
tools/viz/.venv/bin/python <scratchpad>/run_cells.py     # python 3.13.3 / pandas 3.0.3 / numpy 2.5.1
python3 <scratchpad>/pandas_v2_verify.py                 # §7 전항목
```

의도적 에러 셀 5개(`nb-s1-contract-error`·`nb-s3-mean-error`·`nb-s4-and-error`·`nb-s5-quantile-error`·
`nb-s6-assert-fail`)는 모두 예외를 **잡아서 메시지만 출력**하므로 스크립트가 중단되지 않는다 —
트랙 표준 §7의 분할 실행이 필요 없었다. 다섯 셀 모두 `intentional_error: true`(출력이 에러 문구로 끝남).
traceback 전문이 나오는 셀이 없어 **경로 일반화 치환은 이번 장에서 발생하지 않았다.**

### md의 ```text 값과 실측이 달랐던 곳 (실측을 채택)

| 셀 | md 표기 | pandas 3.0.3 실측 | 조치 |
|---|---|---|---|
| `nb-s2-naive` | `Invoice object` 등 5개 열 `object` | `str` | 실측 채택 + 뒤 markdown 셀에 버전 차이 1줄 |
| `nb-s2-typed` | `InvoiceDate datetime64[ns]`, `Description object` | `datetime64[us]`, `str` | 실측 채택 |
| `nb-s2-signals` | `invoice date type: datetime64[ns]` | `datetime64[us]` | 실측 채택 |
| `nb-s3-info` | `<class 'pandas.core.frame.DataFrame'>`, `object`, `dtypes: float64(4), object(3)` | `<class 'pandas.DataFrame'>`, `str`, `float64(4), str(3)` | 실측 채택 |
| `nb-s3-mean-error` | `TypeError: can only concatenate str (not "int") to str` | `TypeError: Cannot perform reduction 'mean' with string dtype` | 실측 채택 + markdown 셀에 버전 주 1줄 |

나머지 33셀은 md의 ```text와 문자 단위로 일치했다.

이에 맞춰 **개념 본문도 두 곳 보정**했다(트랙 표준 §4 pandas 버전 의존 표기):
- 6.3 `info` dtype 목록: `object 또는 string` → `str(pandas 2.x 이하에서는 object)`, `datetime64[ns]` → `datetime64[us]`처럼 `datetime64`로 시작하는 표기.
- 6.2 계약 검증 해설: `dtype.kind`로 비교하면 표기 변화에 견딘다는 문장 추가(md의 assert 예제가 이미 `dtype.kind`를 쓰고 있어 논지 보강만).

## 3. 시각자료 — 6개 전부 신규

기존 4개(`series-vs-dataframe-states`·`file-roundtrip-states`·`filter-sort-states`·`verify-summary-states`)의
실물 프레임을 Read로 열어 확인한 결과 **전부 폐기 데이터(`orders`/`user_id`/`plan`/`sessions`/`minutes`)** 기반이라
새 메모(Online Retail II·Palmer Penguins)와 상태·내용이 일치하지 않는다 → **재사용 불가, 6개 신규 렌더.**
스펙 §4에 따라 기존 4개 엔트리는 `index.json`에서 **삭제하지 않았다**(어느 flow도 참조하지 않으므로 미노출).

| viz id | 절 | 상태 | 난점 → 표현 |
|---|---|---|---|
| `series-vs-dataframe-split` | 6.1 | frame / series / subframe | 대괄호 하나가 축 수를 바꾸는 것이 코드로는 안 보임 → 같은 표에서 열을 꺼낸 결과를 오른쪽에 나란히 대비 |
| `file-format-roundtrip` | 6.2 | csv / json / excel / parquet | "열렸다 ≠ 보존됐다" → 3단 흐름 박스 + 추적 열 3개의 dtype 전후 격자(KEPT/LOST) |
| `first-impression-panels` | 6.3 | head / info / describe | 세 함수를 한 덩어리로 외움 → 같은 표가 통과하는 세 창, 창마다 그 창만 답하는 줄을 강조 |
| `mask-select-sort` | 6.4 | table / mask / selected / sorted | 필터와 정렬을 같은 일로 뭉뚱그림 → 행 수 8→8→4→4를 상태마다 명시 |
| `mass-distribution-groups` | 6.5 | overall / by-species | 5700g이 이상치인지 다른 집단인지 → 한 축의 점 분포를 종별 세 줄로 분해 |
| `claim-evidence-verdict` | 6.6 | claims / evidence / verdict | 요약을 통째로 믿거나 버림 → 문장·검산·판정 3열 연결도, 판정이 3종임을 대비 |

- 렌더: `tools/viz/.venv/bin/python <src>.py`, 공용 헬퍼 `textframe.py`/`tableframe.py` 재사용.
- 규칙 준수: 프레임 내 한글 0, 각진 형태, 고대비, 다중 상태 고정 캔버스 1280×720(`bbox_inches` 미사용), 상태 2~4개, GIF 0.
- 19개 프레임 전부 Read로 자가 검수. 초판에서 발견해 수정한 것: `file-format-roundtrip` 캡션↔헤더 겹침·KEPT/LOST 잘림,
  `first-impression-panels` 질문 박스와 각주 충돌, `mass-distribution-groups` 동일값 점 겹침(5700 2개가 1개로 보임)·축 라벨 충돌.
- `file-format-roundtrip`의 dtype 값은 상상이 아니라 pandas 3.0.3에서 4형식 왕복을 **실측**해 넣었다
  (csv/json/excel은 `Int64`→`float64`, json은 날짜가 epoch `int64`, parquet만 3열 전부 보존).

## 4. 판단이 필요했던 지점 (스펙 보정 후보)

1. **코드 뒤 해설 산문의 셀 귀속** — 스펙 §3은 `### 소제목`+산문 → markdown 셀만 규정하고, 코드 블록 **뒤**에
   오는 해설 산문의 자리를 말하지 않는다. 해설마다 셀을 새로 만들면 셀 수가 두 배가 되므로,
   **[직전 코드 해설] + [다음 `### 소제목`] + [산문]을 한 markdown 셀로 묶었다**(주피터 관례). 절의 마지막 해설은
   `이 절의 결론`·`데이터 출처`와 함께 마무리 markdown 셀에 넣었다.
2. **출력 없는 python 블록** — 6.4/6.5/6.6의 데이터 생성 블록은 md에 ```text가 없다. 스펙 §3은 "python + text → code 셀"만
   규정한다. 실행 흐름에 필수이므로 **code 셀로 두고 `static_output: ""`** 으로 저작했다(3셀). 렌더러 확인:
   StudyView는 `{out && ...}`로 출력 행 자체를 생략하지만, ProblemView(문제 풀기)의 `OutputPanel`은 빈 프레임에
   "출력 (stdout)" 라벨만 그린다 → **UI 보정 후보**(빈 static_output이면 패널 생략).
3. **md에 없는 파일을 읽는 코드** — 6.2는 `pd.read_csv("online_retail_sample.csv")`로 시작하는데 그 파일을 만드는
   코드가 md에 없다. §3-2(외부 파일 금지, tempfile 사용)를 지키기 위해 **셀 1개를 신설**(`nb-s2-write-csv`)해
   `tempfile.mkdtemp()` + `os.chdir()`로 임시 폴더를 만들고 CSV를 썼다 — `os.chdir` 덕에 md의 코드는 파일명 그대로
   유지된다. CSV에는 md의 dtypes 출력에만 등장하는 `Description`·`Country` 열이 필요해, Online Retail II 원본의
   실제 상품 설명을 채웠다(출력에는 `Description str` 한 줄로만 나타남). **§8 창작 금지와 §3-2 자기완결 요구가
   충돌하는 지점** — 다른 장에서도 나올 수 있으므로 스펙에 "소스 파일 생성 셀 신설 허용"을 명문화할 것을 제안한다.
4. **출력 없는 AI 제안 코드** — 6.1의 "AI가 제안했다고 가정" 파이썬 블록은 실행 대상이 아니라 **비평 대상**이다.
   트랙 표준 §5(AI 응답 예시는 markdown)를 따라 **markdown 셀 안의 fenced code**로 옮겼다. 결과적으로
   md의 python 블록 38개 = code 셀 38개이지만 구성이 다르다(−1 AI 제안, +1 CSV 생성).
5. **좌측 개념의 코드 블록** — 스펙 §2는 좌측 code 최소화를 요구한다. 6.1(`retail["Quantity"]` 2줄), 6.2(`read_csv` 블록),
   6.4(`&` 한 줄, `.loc` 한 줄)는 우측 노트북에 동일 코드가 있어 **인라인 코드로 산문에 흡수**했다.
   6.2의 계약 검증 assert 4줄만은 절의 핵심 관용구이고 노트북 셀(`nb-s2-verify`)과 내용이 달라
   **text 블록 안 fenced ```python**으로 남겼다(실행 불가 조각이라 `code` flow 블록은 쓰지 않음 — static_output 실측 의무 회피).
6. **`한 줄 정리` 콜아웃** — math-track §2b는 섹션당 2개 내외를 요구하지만 이 장 md에는 6.2의 `> **핵심 감각**` 하나뿐이다.
   §8 창작 금지를 우선해 **없는 곳에 만들지 않았다**(md 표현 그대로 `핵심 감각` 유지). 스펙에서 우선순위를 명시해 줄 것.
7. **폐기된 기존 viz 엔트리** — §4의 "삭제하지 않는다"를 지켜 4개를 남겼지만, 이 장은 6개 절 전부에 새 viz가 생겨
   `index.json`이 10개(참조 6 / 미참조 4)가 됐다. 나머지 9개 장도 같은 형태가 되므로, 리더가 **일괄 정리 시점**을
   정해 주는 편이 낫다.
8. **한 줄짜리 셀의 hard 변형** — `nb-s3-info`(`penguins.info(memory_usage=False)`)는 논리 덩어리가 하나뿐이라
   hard의 `block_split.blocks`가 1개다. 인자 단위 분해는 §3-1이 금지하므로 그대로 뒀다(38셀 중 1건).

## 5. 검증 (§7 전항목 — 스크립트)

`<scratchpad>/pandas_v2_verify.py` → **ALL PASS**

| # | 항목 | 결과 |
|---|---|---|
| 1 | JSON 유효성(concept/notebook/visualizations/lesson) | PASS |
| 2 | 섹션 id·순서·개수·title == curriculum.json programming 트랙 | PASS (6/6) |
| 3 | 훅 3라벨 전 절 존재 + emphasis 스팬 / 학습목표·스스로 확인하기 0 / 스팬 enum / flow-레거시 배타 | PASS |
| 4 | 블록 정합(easy·medium 인라인 `blocks == slot answers`, hard `"".join(blocks) == full_solution`) | PASS (38셀×3) |
| 4 | 슬롯 앵커 유일성(`full.count(answer) == 1`) + 등장 순서 | PASS (전 슬롯) |
| 4 | distractors medium 전용·정답 수와 동수·정답과 미중복 / hints easy=슬롯 수·medium=1·hard 없음 / reveal easy=false | PASS |
| 4 | 스택 enum 내(`tensorflow` 0) · 구현 1개 · role practice | PASS |
| 5 | 연속 실행 static_output 문자 단위 대조 + intentional_error 관례 | PASS (38/38) |
| 6 | binds_cells 합집합 == 전 셀 id(누락 0·중복 0), 절별 순서 부분수열 | PASS (91셀) |
| 7 | viz 참조 실재·bound_section 정합·프레임 파일 실재·alt/label·GIF 0·한 viz 1블록 | PASS |
| 8 | lesson.json manifest 4키 유지·status `in_review` | PASS (무변경) |

---

## 델타 이관 — 6.6 (2026-07-21, 담당 C)

소스: `ssenbai_학습자료/…/06_pandas_I_…/6.6.md` (판정 "정리": 하네스 구조 제거, 프로파일 수치·주장 대조만 유지).

**concept (`ai-link-verify-summary`)**: flow 18블록 무변경(새 md 개념 파트와 일치, 훅 3라벨·표·구분선 리듬·`claim-evidence-verdict` visual 그대로). `binds_cells`에 신규 `nb-s6-md-profile` 1개만 추가(순서: `nb-s6-md-prompt` 다음).

**notebook (`nb-s6-*`)**: 셀 16→17(markdown 10→11, code 6 무변경).
- `nb-s6-md-prompt`: 말미 "최종 결과는 다음 조건을 모두 통과해야 합니다." 문장 제거(프로파일 셀로 이동) — AI 요청 인용만 남긴 §5 독립 블록.
- `nb-s6-md-profile` **신설**: 새 md `### 요약 검산 기준을 작은 프로파일로 정리합니다` 소제목 + 프로파일 산문 + "최종 결과는 …" 이음문장. AI 요청 인용과 최종 verify assert 사이에 배치.
- code 6셀·`static_output` 무변경(원 md와 일치).

**출력 실측(⑤)**: 노트북 전 셀(s1~s6) 순차 이어붙여 실행(`tools/viz/.venv/bin/python`, py3.13.3/pandas3.0.3/numpy2.5.1). nb-s6 code 6셀 전부 문자 단위 일치(ALL_MATCH). md ```text와도 일치 — 보정 없음. `nb-s6-assert-fail`은 try/except로 AssertionError를 잡아 출력하므로 스크립트 중단 없음(`intentional_error:true` 유지 = 에러 스타일 렌더).

**viz**: `claim-evidence-verdict`(claims/evidence/verdict) 프레임 Read 확인 — 새 md "2D 주장-근거-판정" 메모(5주장·1줄 검산·3판정·MATCH/MISMATCH/NEEDS CONTEXT, 수치 8/4/2/2/3.0)와 상태·내용 일치 → **재사용**. ASCII 전용·한글 유입 없음.

**검증 ①~⑥**: 전부 PASS(validate.py). ①JSON 4파일 ②훅 3라벨·학습목표/스스로 0 ③변형 3종 블록 정합·앵커 유일·distractor(medium만·동수)·hints(easy=슬롯수/medium=1/hard=0)·reveal 관례 ④binds 합집합==전 92셀(중복·누락 0)·순서 부분수열 ⑤연속 실행 대조 ⑥visual 참조·프레임 실재·bound 정합.

**판단 지점**: (a) `nb-s6-md-split`의 "일부러 틀린 항목이 들어 있으므로…" 문장은 §5(의도적 오류 해설 의무) 충족분이라 유지(새 md 미기재이나 bullets가 오류를 명시적으로 공개해 상충 없음). (b) `nb-s6-intro` 제목 `## 6.6 …`은 노트북 제목 관례로 유지(새 md는 `### …`). (c) 프로파일 셀 신설은 전면 스펙 §10-1(코드 뒤 해설 산문의 셀 귀속)에 따라 인용/verify 사이 독립 markdown으로.


## v3 전면 재이관 (2026-07-21 저녁, 담당 C) — 6개 절 전부

`06_pandas_I_학습_가능한_표_만들기/6.1~6.6.md`(2026-07-21 재작성) 기준으로 concept.json·notebook.json 전면 재저작. 섹션 id·순서 6개 고정. **6.2 title만 갱신**: `파일 로딩 — csv, excel, json, parquet` → `CSV 로딩 계약 — 식별자·날짜·업무 신호 보존하기`(새 md `# 6.2`). 노트북 셀 74개(code 34 / markdown 40).

**절별 요약 (concept flow / 노트북 code+md / viz 판단 / 실측 차이):**

- `series-and-dataframe`(6.1): flow 16블록 / 13셀(code 6: build·containers·align·contract-error·xy·verify). viz **재사용** `series-vs-dataframe-split`(frame/series/subframe) — `series.webp` Read: retail 8×6·Quantity `[12,12,12,48,-12,-6,-96,-240]`·`<NA>` 2행 일치. 개념 파트 관용구(`retail["Quantity"]`)는 좌우 중복 방지 위해 인라인 코드로만(fenced python 블록 미사용).
- `loading-files`(6.2): flow 10블록 / 7셀(code 3: write-csv·naive·typed). viz **신규** `csv-loading-contract`(naive/typed) 렌더 — 기존 참조 `file-format-roundtrip`은 절 주제(4형식 왕복)가 폐기돼 새 "옵션없음 vs 선언" 주제와 불일치 → 신규. 프레임 naive/typed Read 자가검수(ASCII·dtype 결속 OK). **pandas 3.x 실측 차이 2건 반영**: (1) naive InvoiceDate dtype `object`→`str`, (2) typed InvoiceDate `datetime64[ns]`→`datetime64[us]`. 이 두 값은 static_output뿐 아니라 **concept 본문도 보정**(전면 스펙 §10-6): dtype 계약표 `datetime64[us]`, 산문 "InvoiceDate가 문자열(`str`)로 남고". 기존 `file-format-roundtrip`·`file-roundtrip-states` 엔트리 보존(미참조).
- `first-impression`(6.3): flow 12블록 / 11셀(code 5: head·info·missing·describe·verify — 6.2의 `loaded`를 수정 없이 관찰). viz **신규** `first-impression-retail`(head/info/describe) — 기존 `first-impression-panels`는 **Palmer Penguins 데이터**(bill_length 7 non-null) 기반이라 새 md의 retail `loaded`(Customer ID 6/8, 수량 -240~48)와 불일치 → 폐기 데이터 재사용 불가(파일럿 규칙 5), 신규 렌더. **pandas 3.x 실측 차이**: `info()` 출력에서 `<class 'pandas.core.frame.DataFrame'>`→`<class 'pandas.DataFrame'>`, `datetime64[ns]`→`datetime64[us]`, 마지막 dtypes 줄 뒤 개행 없음(실측 그대로). 기존 `first-impression-panels` 엔트리 보존.
- `filtering-and-sorting`(6.4): flow 18블록 / 13셀(code 6: build·mask·and-error·rank·review·verify — `retail=loaded.copy()` 이어받음). viz **재사용** `mask-select-sort`(table/mask/selected/sorted) — `sorted.webp` Read: ranked `22041/48/2.10/100.80`·합계 346.20·index `3,0,1,2` 일치. 개념 관용구는 인라인 코드.
- `distribution-and-frequency`(6.5): flow 17블록 / 17셀(code 8: build·describe·quantile-error·quantile·counts·groups·iqr·verify — 독립 penguins 스냅샷). viz **재사용** `mass-distribution-groups`(overall/by-species) — `by-species.webp` Read: Adelie 3700·Chinstrap 3587.5·Gentoo 5100·전체 3775·5700g 위치 일치. `s5-build`는 stdout 없어 `static_output:""`(억지 print 금지).
- `ai-link-verify-summary`(6.6): flow 14블록 / 13셀(code 6: build·recount·claims·assert-fail·per-invoice·verify — `retail=loaded.copy()`). viz **재사용** `claim-evidence-verdict`(claims/evidence/verdict) — `verdict.webp` Read: 8건 MATCH·송장 4 MISMATCH·결측 2 MISMATCH·평균 -33.75 NEEDS CONTEXT 일치.

**출력 실측(v3 §6)**: 노트북 34개 code 셀 full_solution을 셀 순서로 이어붙여 `tools/viz/.venv/bin/python`(py3.13.3/pandas3.0.3/numpy2.5.1) 연속 실행(6.1 retail→6.2 loaded→6.3 관찰→6.4 retail=loaded.copy()→6.5 penguins→6.6 retail=loaded.copy()), 34/34 문자 단위 일치. md ```text 대비 차이는 위 pandas 3.x 3건(object→str, ns→us, pandas.core.frame→pandas)뿐이며 전부 실측 채택. intentional_error(true): `nb-s1-contract-error`·`nb-s4-and-error`·`nb-s5-quantile-error`·`nb-s6-assert-fail`(출력이 순수 에러 메시지로 끝나는 셀) — 기존 pandas 관례 일치. 모두 try/except로 잡혀 연속 실행 중단 없음.

**수정내용.md '검증 기록' 재검산**: 8행 CSV 스캐폴딩 8행 ✓, naive `InvoiceDate=object`→실측 `str`·`Customer ID=float64` ✓, typed `Invoice/StockCode=string`·`InvoiceDate=datetime64[ns]`→실측 `[us]`·`Customer ID=Int64`·취소 2·결측 2 ✓, `loaded` 8×8·Customer ID 6 non-null·수량 count 8·평균 -33.75·중앙값 3.00·최솟값 -240 ✓, 6.4 결과 4행·판매액 합계 346.20 ✓, 6.6 고유 송장 4·per_invoice 489434 4줄 346.20·claims MISMATCH(송장 8→4, 결측 0→2) ✓. 전부 재실행 일치(dtype 표기만 pandas 3.x로 갱신).

**검증(v3 §7 전 항목, verify_c.py)**: PASS 601 / FAIL 0. ①JSON 유효 ②섹션 id·순서 6개 고정(6.2 title만 갱신) ③훅 3라벨·학습목표/스스로 0 ④전 code 셀 3변형 블록 정합·앵커 유일·distractor(medium 동수)·hints·reveal ⑤연속 실행 34/34 일치 ⑥binds 합집합==74셀(누락·중복 0, 부분수열) ⑦visual 참조·프레임 실재·bound 정합 ⑧스택 enum(pandas만).

**판단 지점**: (a) 6.2/6.3은 절 주제 변경·폐기 데이터로 viz 신규 렌더 판단, 6.2 dtype 값은 concept 본문까지 pandas 3.x로 보정(§10-6). (b) pandas 3.0의 str dtype·datetime64[us]·`<class 'pandas.DataFrame'>` repr 변화는 실측 채택이 정본(§6). (c) `s5-build`처럼 stdout 없는 데이터 생성 셀은 `static_output:""`(파일럿 규칙 3). (d) 개념 파트의 pandas 관용구는 좌우 코드 중복 반려 방지를 위해 fenced 블록 대신 인라인 코드로 담음(트랙 §3).

### 2026-07-21 리더 검증 보정
- hard 변형 block_split.blocks가 블록 사이 빈 줄을 누락해 concat==full_solution 계약이 깨진 것을 전 code 셀에서 발견 — 갭 텍스트를 앞 블록 꼬리에 흡수하는 기계 보정 적용(내용 무변경, 경계만).

## 2026-07-22 v4 정합화 재이관 (notebook 충실 재이관 + concept 증분)

**진행 모드**: notebook은 v4 md `## 코드로 이해하기` 기준 충실 재이관(누락 셀 채움 + 하네스 markdown 추가 + 각 절 자기완결), concept은 md와 대조해 어긋난 문면만 동기화. 셀 총 **93개(code 42 / md 51)**. 섹션 id·순서·title 무변경, lesson.json status=in_review 유지.

**중대 구조 교정 — 절 자기완결(각 절 단독 실행 가능)**: v3 노트북은 6.3·6.4·6.6이 6.2의 `loaded`/`retail`를 절 경계 너머로 재사용해 `run_notebook.py`(절 단위 독립 네임스페이스)에서 `NameError`로 전멸했다. v4 md는 6.1·6.2·6.4·6.6이 **각자 `data/06_02_online_retail_loading.csv`를 직접 읽고**, 6.3·6.5는 penguins를 인라인 구성해 절마다 자기완결이다. 이 md 설계대로 재이관해 문제를 해소. CSV를 읽는 네 절은 **첫 code 셀 `nb-s{1,2,4,6}-write-csv`(stack=python)**가 정본 8열 CSV(line_id 없음)를 작업 폴더 `data/`에 기록하고(파일럿 §10-2), md 원 `pd.read_csv("data/...")` 코드는 그대로 유지. write-csv는 stdout 없어 `static_output:""`.

**6.3 데이터 모델 교정 — retail→penguins**: v3 concept/notebook의 first-impression 절은 retail `loaded` 기반이었으나 **v4 md 6.3은 Palmer Penguins**(결측 1행 포함 8행)다. md가 정본이므로 notebook s3 전면 재이관(penguins 구성·info·missing_by_row·describe·`sex.mean()` TypeError·`value_counts` 복구·first_impression Series·verify assert = code 8), concept first-impression flow도 penguins로 동기화. **viz는 이미 존재하던 `first-impression-panels`(penguins, info `str` dtype·describe count7/max4675 — 프레임 Read로 md 6.3 수치 일치 확인) 재사용**으로 전환(기존 참조 `first-impression-retail`는 미참조 상태로 index.json 보존). 재렌더 없음.

**절별 (concept flow / 노트북 code+md / viz):**
- `series-and-dataframe`(6.1): flow 16 / code 7·md 8. build를 인라인 `pd.DataFrame`→**md read_csv 코드로 교체**(+write-csv 신설), containers·align·contract-error·xy·verify는 md와 일치해 **재사용**(출력 동일 실측 확인). 관찰 카드(X.ndim/y.ndim 표)+`다음 요청` markdown 신설. viz **재사용** `series-vs-dataframe-split`.
- `loading-files`(6.2): flow 11(+`> **핵심 감각**` 인용 1블록 신설) / code 5·md 7. StringIO(line_id 포함) → **정본 8열 CSV 파일 읽기로 재이관**. naive(head3·8열)·typed(dtype/parse_dates)·signals·verify로 확장(v3는 3셀). schema.yaml/docs/tests/PASS 로그 = markdown fenced 정적 발췌 신설. viz **재사용** `csv-loading-contract`.
- `first-impression`(6.3): flow 18 / code 8·md 10 — **retail→penguins 전면 재이관**(위 참조). docs/datasets·artifacts 정적 발췌 + `다음 요청` markdown 신설. viz **재사용 전환** `first-impression-panels`.
- `filtering-and-sorting`(6.4): flow 18 / code 7·md 8. build를 `loaded.copy()`→**md read_csv로 교체**(+write-csv 신설, md대로 build는 print 없음 `static_output:""`), mask·and-error·rank·review·verify **재사용**. docs/active-purchase-filter·tests·PASS 로그 markdown 신설. viz **재사용** `mask-select-sort`.
- `distribution-and-frequency`(6.5): flow 17 / code 8·md 10. code 8셀 전부 **재사용**(md와 일치). 관찰 메모 표 + `다음 요청` markdown 신설. viz **재사용** `mass-distribution-groups`.
- `ai-link-verify-summary`(6.6): flow 14 / code 7·md 8. build를 `loaded.copy()`→**md read_csv로 교체**(+write-csv, line_total 파생, print 없음 `static_output:""`), recount·claims·assert-fail·per-invoice·verify **재사용**. project tree·data-dictionary·retail-profile.json·SKILL.md·tests·PASS 로그 markdown 신설. viz **재사용** `claim-evidence-verdict`.

**신설 code 셀(8)**: nb-s1-write-csv, nb-s2-write-csv·nb-s2-naive·nb-s2-typed·nb-s2-signals·nb-s2-verify(재구성), nb-s3-(build·info·missing·describe·typeerror·valuecounts·firstimpression·verify 전면 신규 penguins), nb-s4-write-csv, nb-s6-write-csv. **교체 code 셀**: nb-s1-build·nb-s4-build·nb-s6-build(read_csv화). **재사용 code 셀(원 static_output 실측 재확인)**: s1 5·s4 5·s5 8·s6 5.

**출력 실측 (pandas 3.x, `tools/viz/.venv/bin/python` py3.13.3/pandas3.0.3)**: 절 단위 연속 실행으로 42/42 static_output 문자 단위 재캡처. md ```text(pandas 2.3.2 기준) 대비 **pandas 2.x→3.x 차이 및 본문 보정**:
- object→`str`: 6.2 naive dtypes(InvoiceDate/Invoice/… `str`), 6.3 info `dtypes: float64(4), str(3)` — concept/노트북 본문은 이미 `str` 표기(추가 보정 불필요), 6.2 schema PASS 로그·docs는 `datetime64[us]` 표기로 작성.
- `datetime64[ns]`→`datetime64[us]`: 6.2 typed·signals·verify, 6.4/6.6 build — 본문·정적 예시 모두 `[us]`로 기재.
- **TypeError 메시지 변경(6.3)**: md는 `can only concatenate str (not "int") to str`(2.x)이나 3.x 실측은 **`TypeError: Cannot perform reduction 'mean' with string dtype`** — static_output에 실측 채택. md·본문은 메시지 문자열을 인용하지 않아 본문 보정 불필요.
- `<class 'pandas.core.frame.DataFrame'>`→`<class 'pandas.DataFrame'>`: 6.3 info 실측 채택.
traceback 경로 일반화 불필요(전 오류 셀이 try/except in-cell 처리 → static_output이 순수 메시지, 연속 실행 중단 없음).

**intentional_error(true) 5셀**: nb-s1-contract-error(ValueError)·nb-s3-typeerror(TypeError, 신설)·nb-s4-and-error(ValueError)·nb-s5-quantile-error(ValueError)·nb-s6-assert-fail(AssertionError). 전부 static_output이 에러 라인으로 끝남. 복구 셀(nb-s3-valuecounts 등)은 false.

**cross-section 전환 문면 보정**: md 6.2 outro가 "다음 절은 로드된 표에서 head/info/describe"라 하나 6.3이 penguins인 md 내부 불일치가 있어, 노트북 nb-s2-outro는 "다음 6.3은 새로 받은 표의 첫인상을…"로, concept loading-files 전환문은 6.3 참조 제거(6.4만)로 일반화.

**검증(스크립트 2종)**: `validate_blocks.py` → **PASS**(cells=93/code=42, 블록 정합·앵커 유일·hard concat==full·distractor medium 동수·hints·reveal·binds 합집합==93 부분수열). `run_notebook.py`(절 단위 연속 실행, 작업폴더 CSV 자기생성) → **ALL MATCH**(42/42). 훅 3라벨 전 6절·학습목표/스스로 확인하기 0·스택 enum(python/pandas)·viz 6참조 실재·bound_section 정합 모두 확인.

**v4 누락 검사(md ###·코드펜스·표 대조)**: md 실행 python 블록은 절별 전수 반영(6.1:6, 6.2:4, 6.3:8, 6.4:6, 6.5:8, 6.6:7). 정적 발췌(yaml/tests/docs/json/SKILL/PASS 로그)는 전부 markdown fenced. 미반영으로 잡힌 md ### 소제목은 (a) 문구만 다르고 내용은 반영된 재구성 소제목(예 6.6 "가리킵니다/가립니다"), (b) **6.2 개념의 4파일형식 비교(CSV/JSON/Excel/Parquet)** — 기존 concept이 "이 절 범위를 CSV 하나로 좁힘, 형식 선택은 3.4"로 의도적으로 스코프 축소한 v3 편집 결정이라 v4에서도 유지(노트북 6.2가 CSV 로딩만 다루는 것과 정합). 의도적 미반영.

**판단 지점**: (1) **6.3 retail→penguins 전환**: 태스크 판정문("concept 대체로 일치")과 달리 v4 md 6.3은 penguins이고 태스크가 명시한 신설 셀(penguins 구성·sex.mean TypeError·value_counts·first_impression)이 전부 penguins라 md 정본 원칙으로 concept·notebook을 penguins로 동기화(viz도 기존 penguins 프레임으로 전환). 검수자 확인 요망. (2) **6.1/6.2/6.4/6.6 인라인/StringIO→CSV 파일 읽기**: md 원 코드·"공통 8행 CSV" 서사에 맞춰 read_csv로 재이관, 자기완결 위해 write-csv 셀 신설(작업폴더 `data/`에 기록). (3) **6.2 4형식 비교 미확장**: 기존 concept의 CSV-스코프 축소 유지(위). (4) pandas 3.x 실측(str/us/TypeError 메시지/repr)을 정본으로 채택.

---

## 흐름 주석·타입 어노테이션 패스 (2026-07-23, 담당 C — 트랙 표준 §4)

**대상**: notebook.json code 셀 42개 전량. concept.json의 python 펜스 1건(`/sections[1]/body/flow[10]` — required 열 assert 4줄)은 **직후 산문이 세 assert를 줄별로 이미 해설**하고 있어 흐름이 투명 → 인라인 주석은 산문과 중복이라 미추가(트랙 표준 §4 "불투명하면" 조건 미충족). 판단으로 기록.

**주석 추가**: 42/42 code 셀에 흐름 주석 부여(셀당 2~4개, 미니·단일 statement 셀은 1개). 분포 = 2개 26셀·3개 5셀·1개 11셀(1개인 셀은 `info()` 1행·단일 `describe`·단일 `groupby`·error 셀 try·대형 데이터 리터럴 `nb-s5-build` 등 단일 논리 단위). ⑤ 주석 없는 3행 이상 code 셀 **0개**. CSV 자기생성 셀(`nb-sX-write-csv` 4개)은 데이터 행 리터럴은 그대로 두고 makedirs/open 두 줄에만 "왜" 주석.

**타입 어노테이션**: 서명 있는 def는 `require_feature_matrix` 1개뿐 → `matrix: pd.DataFrame -> None`로 계약(2차원 특징 행렬 기대)을 명시. 이 def 라인은 슬롯 answer가 아니라 슬롯 갱신 0건. 나머지 셀은 인라인 파이프라인이라 시그니처 대상 없음(과용 금지 원칙 준수).

**에러 셀 traceback 행번호**: pandas 에러 셀(`nb-s1-contract-error`·`nb-s3-typeerror`·`nb-s4-and-error`·`nb-s5-quantile-error`·`nb-s6-assert-fail`)도 전부 try/except로 에러 메시지 문자열만 print → raw 파일/행번호 traceback 없음. 주석이 행번호를 바꿀 소지 없음(재실측 불필요).

**검증 ①~⑤(스크립트, tools/viz/.venv Python 3.13.3·pandas 3.0.3, 작업폴더 CSV 자기생성)**: ① JSON 유효 PASS. ② 블록 정합 ERRORS 0(hard 블록은 원 경계 보존 재생성 — 문장 단위 분할 유지). ③ 42 code 셀 절 순서 연속 실행 → static_output 문자 단위 ALL MATCH(0 mismatch). ④ binds 합집합 93개 전부 해소, `static_output`·`distractors`·`hints`·`reveal_on_complete` 백업 대비 **바이트 동일**. ⑤ 위 0개. 변경 필드 `full_solution`/`slots`/`block_split`(hard)뿐, markdown 셀·셀 수·id·순서 불변. 포맷 round-trip 동일.
