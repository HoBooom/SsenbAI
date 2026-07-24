# pandas-features (7장 pandas II — 정제와 피처 테이블) 저작 노트

## 2026-07-19 7장 개념 본문 저작

프로그래밍·데이터 트랙 표준(programming-data-track.md) + math-track §2·§2b 상속으로 6절
개념 본문(`concept.json`)과 시각자료 7종을 저작했다. 실습 노트북(`notebook.json`)은 이번
범위 밖(스키마 블로커 — `implementations[]` 렌더 미지원).

### 장 전체 설계

- **공통 예제 데이터**: 주문 로그 10행(`order_id`·`user_id`·`amount`·`coupon`, 3절부터
  `order_date`·`channel` 추가)을 6절 내내 이어서 쓴다. 절 사이가 데이터로 연결되도록
  구성했다 — 1절이 남긴 결측 2건이 2절의 8건 분석 대상을 정하고, 2절이 고친 자릿수 오타
  (990000 → 9900)가 4절 집계 데이터에 반영돼 있으며, 4절 집계 결과(`feat`, 4행)가 5절
  merge의 왼쪽 표가 되고, 5절의 결합 결과가 6절 학습 데이터의 재료가 된다.
- **이 장의 축 = 엣지케이스 감각**(트랙 표준 §1). 여섯 절 모두 "에러 없이 조용히 틀리는
  코드"를 실측 출력으로 보여 주는 구성을 공유한다: 평균 대체의 분포 왜곡(1절), IQR이
  집어내지 못하는 판단(2절), 문자열 `sum()`의 이어붙이기(3절), 결측을 건너뛰는 집계(4절),
  키 중복에 의한 행 증가(5절), 상관 0.996짜리 누수 피처(6절).
- **누수 나선의 출발점**: 6절 마무리에서 8장(SQL 시점 조건)·9장(분리 설계) 재등장을 명시
  예고했다(트랙 표준 §2 나선 규칙).

### 섹션별 콘텐츠 축 적용 (①개념 ②AI 연결 ③표기 차이 ④코드 ⑤실무)

| 절 | 적용/생략 |
|---|---|
| missing-values | ①~⑤ 모두. ③은 "같은 `NaN` 기호가 두 가지 사실을 뜻한다"는 표기-의미 불일치로 다룸. ⑤는 결측 처리 규칙이 곧 파이프라인 계약이라는 서술. |
| outliers | ①②⑤ 중심. ③ 생략(표기 차이 없음). ④는 describe·IQR·clip 3블록으로 최소 적용 — 판단이 주제라 코드 비중을 의도적으로 낮춤. |
| type-conversion | ①③④ 중심(③이 이 절의 본체 — 사람이 읽는 표기와 pandas가 읽는 dtype의 불일치). ②는 "모델 입력은 숫자 행렬" 연결, ⑤는 변환 후 결측 재점검 절차. |
| groupby | ①④⑤. ②는 집계 피처가 표 형태 문제의 주력 신호라는 연결. ③ 생략(표기 차이 없음). |
| merge-and-concat | ①④⑤ 중심. ②는 "피처 테이블은 여러 원천의 결합 결과"로. ③ 생략. AI 협업은 대화 예시 없이 산문 1문단(검증 최소 단위)으로만 — 대화 예시는 6절에 몰았다. |
| label-leakage | ①②⑤ + ④(시점 필터·분리 결합). ③ 생략. 트랙 정체성(AI 의존 + 사람 검증)을 담은 요청 비교 짝을 이 절에 배치. |

### code 블록 검증

- 실행 환경: `tools/viz/.venv/bin/python` — **Python 3.13.3 / pandas 3.0.3 / numpy**.
  pandas가 이 venv에 없어 `tools/viz/.venv/bin/pip install pandas`로 설치했다(venv는
  gitignore 대상이므로 커밋 산출물에는 영향 없음). 6장·9장 저작자도 같은 venv를 쓰면
  버전이 자동으로 일치한다.
- 25개 code 블록 전부를 **개별 `.py` 파일로 저장해 실행**하고 stdout+stderr를 합쳐
  `static_output`에 그대로 넣었다. 빌더 스크립트가 실행 결과 JSON에서 `code`와
  `static_output`을 함께 읽어 `concept.json`을 생성하므로, 손으로 옮겨 적은 출력은 없다.
  - 블록 소스: `scratchpad/src_blocks.json` · 실행기: `scratchpad/gen.py` ·
    본문 빌더: `scratchpad/build_ch7_concept.py`
  - 검증 커맨드: `tools/viz/.venv/bin/python gen.py` → `python3 build_ch7_concept.py`
  - 사후 대조: `concept.json`의 모든 code 블록에 대해 `code` 일치 + `static_output`
    문자 단위 일치를 재검사(불일치 0건).
- **경로 일반화**(트랙 표준 §4, 실측 일치의 유일한 예외): `s1e` 블록의
  `ChainedAssignmentError` 경고에 실행 파일의 절대경로가 찍히므로
  `/home/user/project/s1e.py`로 치환했다. 행 번호(`line 4`)·메시지 본문·경고 클래스명은
  실측 그대로다. 그 외 블록에는 경로가 등장하지 않는다.

### 버전 의존 출력 (검수 시 결함 오판 금지)

pandas 3.0의 Copy-on-Write가 기본값이라 2.x와 출력이 다른 지점이 셋 있다. 모두 의도적으로
3.0 실측을 채택했고, 본문도 3.0 동작을 기준으로 서술했다.

1. **`s1d`(필터 결과에 대입)** — 2.x에서는 `SettingWithCopyWarning`이 뜨지만 3.0에서는
   경고 없이 사본만 바뀐다. 본문은 "에러도 경고도 없이 원본이 그대로"라는 3.0 동작으로
   서술했다 — 조용한 실패라는 이 장의 주제에 오히려 더 맞는다.
2. **`s1e`(연쇄 대입)** — 3.0은 `SettingWithCopyWarning` 대신 `ChainedAssignmentError`
   경고를 낸다. 경고 전문(권고 문구·문서 URL 포함)을 실측 그대로 실었다.
3. **`s3a`의 `dtype`** — 3.0은 `str`, 2.x는 `object`로 출력된다. 본문 서술은 "문자열이라는
   뜻"으로 풀어 써서 특정 표기에 묶이지 않게 했다.
4. `s3d`의 `get_dummies` 결과가 `True`/`False`(불리언)로 출력되는 것도 3.0 기준이다.

`s1f`(별칭 대입에 의한 원본 오염)는 CoW와 무관하게 2.x·3.0 모두 동일하게 원본이 바뀐다.

### 시각자료 — 난점 스캔 → 표현 선택 → 상태 구성

섹션당 1개 기계 배치를 피하고, 난점이 있는 소제목 단위로 배치했다(1절 2개, 3절 1개 등).
전 프레임 고정 캔버스 1280×720(`bbox_inches` 미사용), 프레임 내 한글 없음, vizstyle 팔레트
상수 고정. 공용 헬퍼 2개를 이 레슨 `src/`에 두었다 — `textframe.py`(4장에서 복사),
`tableframe.py`(신규 — DataFrame 격자·박스·화살표 헬퍼).

| viz_id | 난점 | 표현 선택 근거 | 상태 |
|---|---|---|---|
| `missing-meaning-states` | `NaN`을 한 덩어리로 보고 일괄 평균 대체를 기본값처럼 씀 | 트랙 §6 "DataFrame 격자". 두 종류의 결측을 **색으로 분리**해야 의미 차이가 보이고, 평균 대체가 표에 무엇을 써 넣는지는 격자 위 숫자로만 실감된다 | raw / mean / meaning (3) |
| `copy-vs-original-states` | "대입했으니 원본도 바뀌었다"는 오해. 값이 어느 객체에 쓰였는지가 코드에 안 보임 | 트랙 §6 "박스-화살표". 이름 → 데이터 참조 구조가 문제의 본질이라 격자가 아니라 참조 다이어그램이 맞다 | chained / loc / alias (3) |
| `outlier-scale-states` | 숫자 목록으로는 990000이 "조금 큰 값"으로 보임. IQR 경계 위치가 안 잡힘 | 1D strip(분포 표현). 축 범위를 상태로 바꾸는 것만으로 "값 하나가 축을 지배한다"가 즉시 전달된다 | raw / fence / fixed (3) |
| `dtype-mismatch-states` | 같은 `sum()`이 두 가지 연산이 된다는 사실 | 열 격자 + 결과 상자 대비. 좌우 비교가 아니라 **동일 레이아웃의 상태 교체**로 두어 "달라진 건 dtype 하나"가 드러나게 함 | text / numeric (2) |
| `groupby-split-apply-states` | 한 줄 안에서 행 단위가 바뀌는 과정이 안 보임. size와 count가 갈리는 이유 | 격자 → 그룹 조각 → 결과 격자의 3단 전환. split-apply-combine이 원래 3단계라 상태와 1:1 대응 | split / apply / combine (3) |
| `merge-rows-states` | `how`와 키 중복이 행 수를 바꾸는데 코드만 보면 "옆으로 붙었다"는 인상만 남음 | 트랙 §6 "JOIN은 두 표 → 결과 표 상태 전환". 입력 두 표를 고정해 두고 결과 표만 바뀌게 해 원인이 how/중복임이 드러나게 함 | tables / inner / left / dup (4) |
| `leakage-timeline-states` | 누수가 열의 문제가 아니라 시점의 문제라는 점. 표만 보면 안 보임 | 가로 시간축 + 기준선 다이어그램. 누수의 정의 자체가 시간 순서라 시간축 외의 표현으로는 성립하지 않음 | leak / cutoff / serving (3) |

- 21개 프레임 전부를 Read로 열어 자가 검수했다. 수정한 것: (a) `copy-vs-original/chained`의
  사본 상자가 `NaN`으로 남아 해설과 어긋나 `0.0`으로 교체, (b) `copy-vs-original/loc`의
  갱신된 칸을 파란 강조로 변경, (c) `outlier-scale/fence`의 "off chart" 라벨이 축 눈금
  `50k`와 겹쳐 아래로 이동, (d) `dtype-mismatch`의 dtype 라벨이 헤더 셀과 겹쳐 위로 이동.
- 모든 프레임의 수치는 본문 code 블록 `static_output`에서 가져왔다(각 `.py` 상단 주석에
  출처 블록명 기재). 그림에만 있는 숫자는 없다.

### 판단이 필요했던 지점

1. **pandas 버전 선택** — 과제가 요구한 `SettingWithCopy`는 pandas 3.0에서 사라진 현상이다.
   2.x를 설치해 옛 경고를 재현할 수도 있었으나, (a) 지어낸 출력이 아니라 실행 환경의 실측을
   쓰는 것이 트랙 원칙이고, (b) 3.0의 동작(경고 없이 사본만 바뀜 / `ChainedAssignmentError`)이
   오히려 "조용히 틀리는 코드"라는 이 장의 주제에 더 정확히 부합하며, (c) 앞으로의 학습자
   환경이 3.x로 옮겨 갈 것이므로 3.0.3 실측을 채택했다. 대신 1절 `### 흔한 오해`에
   "최신 pandas가 알아서 고쳐 주는 것이 아니라 알려 주는 것"이라는 항목을 넣어, 검색으로
   옛 경고를 만나는 학습자가 혼란스럽지 않게 했다.
2. **`s5c`의 `MergeError` 메시지 절단** — pandas가 중복 키 목록을 출력할 때 자체적으로
   `...`로 줄여 여러 줄을 낸다. 본문 가독성을 위해 `str(e).splitlines()[0]`로 첫 줄만
   출력하도록 **코드 쪽을** 바꿨다(출력을 편집한 것이 아니라 코드가 그렇게 출력하도록 한
   것이므로 실측 일치 원칙에 저촉되지 않는다).
3. **AI 협업 대화 예시의 배치** — 트랙 표준 §5는 1·2·4·6·9·10장을 대화 소재 장으로 지정하고
   7장은 포함하지 않는다. 다만 트랙 정체성(§1)을 유지하기 위해 누수 절(6절)에 요청 비교
   짝 1세트만 두었다. AI가 열 이름은 보지만 열이 채워지는 시점은 모른다는, 이 장에서만
   말할 수 있는 검증 포인트가 있기 때문이다. 5절은 대화 없이 산문 1문단으로 처리해
   대화 예시가 장 전체에 흩어지지 않게 했다.
4. **2절의 코드 비중** — 이상치는 도구가 아니라 판단이 주제라 code 3블록으로 낮추고
   "이상치가 정답인 문제도 있습니다" 소제목은 코드 0개로 구성했다(트랙 표준 §3 억지
   코드화 금지).
5. **한 줄 정리 개수** — 소제목 4개 이상인 1·5·6절만 3개(트랙 표준 §3 예외), 3개짜리
   4절은 2개로 맞췄다.

### 미해결 / 후속

- 실습 노트북(`notebook.json`)은 스키마 블로커 해소 후 저작. 흐름형(트랙 표준 §7) 구성이
  적용되는 장이며, 본문에서 쓴 주문 로그 10행을 그대로 이어 쓰면 좌우 데이터가 일치한다.
  단 **좌측 개념의 code 블록과 우측 노트북 셀의 코드 중복 금지**(§3) 규칙에 따라, 노트북은
  본문에 없는 연속 파이프라인(원천 → 정제 → 집계 → 결합 → 피처 테이블 완성)으로 구성해야
  한다.
- `prerequisites`는 비어 있다. 6장(pandas I)과 3절의 시간 타입 이해가 사실상 선행이므로,
  커리큘럼 차원에서 권장 선행을 채울지 리더 판단이 필요하다.
- `scripts/sync-viz-assets.py`(프론트 public 복사)는 담당 디렉토리 밖 작업이라 실행하지
  않았다 — 리더 일괄 수행 대상.

## 2026-07-19 7장 실습 노트북(notebook.json) 저작 — 흐름형

### 구성

13셀 = markdown 7 + code 6. 전 코드 셀 `stack: "pandas"` / `role: "practice"` / 3변형
(easy·medium·hard). 탭 병기 없음, 의도적 에러 셀 없음. 6장 파일럿 선례(code 6±1)를 따랐다.

| # | 셀 | 학습 목표 |
|---|---|---|
| 1 | `nb-load-raw` | 원천 로그 → DataFrame, `to_datetime`으로 시간 확정, 결측·센티널(-1) 신호 계수 |
| 2 | `nb-clean-rows` | `.mask()`로 센티널을 결측 복원 → 결측 플래그 열 → 도메인 규칙(`fillna(0.0)`) |
| 3 | `nb-time-split` | 기준일로 past/future 분할 + **상한 통계를 과거 구간에서만** 계산해 `clip` |
| 4 | `nb-aggregate` | `groupby().agg(named)`로 회원 단위 피처 + 경과일 파생 후 원본 시각 열 제거 |
| 5 | `nb-device-merge` | `groupby(2키).size().unstack(fill_value=0)` 교차 집계 → `merge(validate="1:1")` |
| 6 | `nb-label-check` | future에서 라벨 생성 → 결합 → 시점·상관 누수 점검 + 전체 구간 집계와의 대비 |

markdown 접착 셀 = 도입(데이터·목표) + 장면 전환 5(정제·분할·집계·결합·라벨) + 마무리
(8·9장 누수 나선 연결). 좌측 개념 재설명 없이 "지금 무엇을 할 차례이고 왜인지"만 담았다.

**서사 착지점**: 마지막 셀이 `train`(5행 9열 = member_id + 피처 7 + returned)을 내고,
같은 셀에서 ① 피처가 참조한 마지막 시각(2026-05-15) < 기준일(2026-06-01), ② 라벨과의
상관표를 출력해 누수 없이 만들었음을 확인한다. 닫는 한 줄은 같은 개념을 전체 구간으로 셌을
때 상관이 0.87 → 0.92로 **올라간다**는 대비다 — "성능이 좋아 보이는 쪽이 새는 쪽"이라는
6절 논지를 실측으로 착지시킨다.

### 데이터 — 좌우 중복 회피

좌측 개념은 **주문 로그 10행**(`order_id`·`user_id`·`amount`·`coupon`)에 결함 3종(결측
amount·자릿수 오타 990000·쿠폰 결측)을 심고 **결함을 하나씩 시연**한다. 노트북은 완전히
다른 **학습 앱 세션 로그 14행 5열**(`session_id`·`member_id`·`started_at`·`device`·
`minutes`)을 새로 만들고, 결함도 다른 종류(**기기 오류 센티널 `-1` 2건**, 결측 1건, 극단값
210분)를 심어 **끊기지 않는 파이프라인 1개**를 세운다. 과제도 좌측에 없는 것으로 골랐다.

| 좌측(개념) | 우측(노트북) |
|---|---|
| `fillna(mean)` 분포 왜곡 시연 | `.mask()` 센티널 복원 → 플래그 열 → 도메인 규칙 0.0 대체 |
| IQR 경계 계산·`replace`로 오타 교정 | `quantile(0.95)` 상한을 **과거 구간에서만** 구해 `clip` |
| `to_numeric`·`category`·`get_dummies` | 교차 집계 `unstack(fill_value=0)` + `add_prefix` |
| `groupby.agg` 3종 + `transform` 비율 | `size`/`nunique`/`sum`/`max` 4종 + `.dt.days` 파생·열 제거 |
| merge how 비교·`validate="m:1"` 실패 시연 | 실제 결합 2회(`left` 1:1, `inner` 1:1) + 행 수 불변 검증 |
| `has_cancel_date` 라벨 파생 누수 | **집계 구간 누수**(전체 구간 vs 과거 구간 상관 대비) |

검증 스크립트가 좌측 code 블록의 모든 행과 노트북 전 셀의 행을 대조(24자 초과 행 기준)해
**중복 0건**을 확인했다. 겹치는 표면은 `import pandas as pd`·`pd.to_datetime` 정도다.

### 연속 실행 검증

- 환경: `tools/viz/.venv/bin/python`(Python 3.13.3 / pandas 3.0.3) — 개념 본문과 동일 venv.
- 방식: 코드 셀 6개의 `full_solution`을 **하나의 네임스페이스에서 순서대로 `exec`**하고 각
  셀 stdout을 3변형의 `static_output`과 문자 단위 비교.
  `sessions`(1) → `clean`(2) → `past`/`future`/`cap`(3) → `feat`(4) → `features`(5) →
  `train`(6)으로 상태가 이어진다. import·데이터 생성은 1셀에 몰았다.
- 저작 방식상 지어낸 출력이 원천적으로 불가능하다: 실행기(`ch7/run.py`)가 낸
  `outputs.json`을 빌더가 그대로 `static_output`에 넣고, 빌더가
  `"".join(hard_blocks) == 실행한 코드`를 assert한다.
- 재현 커맨드:
  - `tools/viz/.venv/bin/python <scratch>/ch7/run.py` (실측 출력 생성)
  - `tools/viz/.venv/bin/python <scratch>/ch7/build.py` (notebook.json 생성)
  - `tools/viz/.venv/bin/python <scratch>/ch7/validate.py`
    → `cells: 13 code: 6 md: 7 / FAILURES: 0`
- 데이터는 셀 안에서 생성 — 외부 파일·네트워크·난수 없음(시드 불요).

### 난이도 설계 · 블록 정합

세 변형은 같은 `full_solution`을 공유하고 블록 입도와 빈칸 수만 다르다. 빌더가 hard 블록
목록 하나에서 medium(연속 구간 묶음)·easy(medium 블록의 부분집합)를 파생시키므로 순서·
비중첩·커버리지가 구조적으로 보장된다.

- **easy**: 슬롯 1~2개(개념의 핵심만), 오답 없음, 슬롯 수와 동수 힌트, `reveal:false`.
- **medium**: 코드 전체를 의미 단위로 묶은 블록 전부가 슬롯, 오답 = 정답 블록과 동수, 힌트 1개.
- **hard**: 가장 잘게 쪼갠 블록 전부가 슬롯, 오답·힌트 없음.

셀별 슬롯 수(easy/medium/hard): 2/6/7 · 2/6/7 · 2/6/7 · 1/3/4 · 1/4/7 · 2/6/9 —
전 셀에서 easy ≤ medium ≤ hard 성립.

**블록 정합(spec §2 정정본 기준)**: 전 18변형이 슬롯이 2개 이상이거나 answer가 full 전체가
아니므로 **모두 인라인 모드**로 렌더된다(`cell.ts:36` 판별식 확인). 따라서
`blocks == [s.answer for s in slots]`를 전 변형에서 만족시켰고, 동시에 hard는 전체 재구성
계약(`"".join(blocks) == full_solution`)도 만족한다. **슬롯 앵커 불변식**: 전 변형의 모든
슬롯 정답에 대해 순차 검색 성공 + `full_solution.count(answer) == 1`을 검증했다(위반 0) —
`print(...)`가 반복되는 장이라 블록 경계를 줄 단위로 잡고 각 print의 인자를 포함시켜
유일성을 확보했다.

**hard 블록 입도**: "의미 단위 1개, 최소 1행"(spec §11-3) 준수. 14행 데이터 리터럴은
쪼개지 않고 한 블록, `groupby().agg(named=...)` 6줄도 인자 단위로 쪼개지 않고 한 블록으로
뒀다. 5셀의 메서드 체인만 `unstack`/`add_prefix`/`reset_index` 각 1행으로 나눴다 —
각각이 표 모양을 바꾸는 독립 변형이라 인자 분해가 아니라 단계 분해다.

**medium distractor 소재**(subjects/01 §5 — 전부 "그럴듯하지만 조용히 틀린" 것, 문법 오류 0):
- 1셀: `sessions.size`(원소 수), `astype(str)`(시간 타입 미확정), `CUTOFF`를 데이터 최댓값에서
  도출(기준일이 데이터에 따라 흔들림), 센티널을 문자열 `"-1"`과 비교(항상 0건)
- 2셀: **`clean = sessions`(얕은 참조 원본 오염)**, `replace(-1, 0)`(결측 사실 소실),
  **`clean[...]["minutes_missing"] = 1`(SettingWithCopy — 조용히 무효)**,
  **`fillna(0.0, inplace=True)`(inplace 혼동)**
- 3셀: `.copy()` 누락 슬라이스, `>` 경계 오프바이원, **`cap`을 `clean` 전체에서 계산(통계 누수)**,
  `clip(..., inplace=True)`(반환값 `None` 대입)
- 4셀: **집계 전 무의미 정렬 + `size`→`count`(결측 있는 열에서 값이 달라짐)**,
  `reset_index()` 누락, `.dt.days`를 `.days`로(Series에 없음), `inplace=True` drop
- 5셀: `unstack()` 채움값 누락(결측 잔존), `how="inner"`+`validate` 누락(행 수 조용히 감소),
  `features.size` 혼동, `head()`로 일부만 출력
- 6셀: **라벨을 `clean` 전체에서 생성(전원 1 — 라벨 붕괴)**, `how="left"`+검증 누락,
  `feature_cols`에 `member_id` 포함, 시점 점검을 `clean` 기준으로(점검 무력화),
  누수 대비를 `past`로(대비 자체가 사라짐)

### 판단이 필요했던 지점

1. **상한 계산 위치**. 초안은 2셀(정제)에서 `quantile(0.95)`로 상한을 구했으나, 그러면
   **미래 구간이 섞인 분위수**가 되어 이 장의 주제와 정면 충돌한다. 행 단위 규칙(센티널·
   결측)은 2셀에, **통계에서 파생되는 처리(clip)는 시점 분할 이후인 3셀**로 옮겼다.
   결과적으로 "통계값 하나에도 미래가 샌다"는 판단이 서사에 내장됐다.
2. **라벨 구간 구성**. 초안 데이터는 5월 이후 전원이 재등장해 `returned`가 전부 1이 되어
   상관 점검이 성립하지 않았다. 데이터를 조작해 대비를 만든 것이 아니라 **6월 세션을
   3명(m01·m02·m03)에게만 부여**해 라벨이 0/1로 갈리도록 시나리오를 다시 설계했다.
3. **`days_idle` 상관 0.50(양수)**. 표본 5명이라 방향이 직관과 어긋나지만 트랙 표준 §4에
   따라 실측 그대로 뒀고, 마무리 markdown에서 "상관표는 증거가 아니라 **1.00 근처 적신호를
   찾는 점검**"이라는 용도로만 회수했다.
4. **출력 폭**. 8~9열 표는 기본 출력에서 `...`로 접혀 병합 결과가 안 보였다. 표시 옵션을
   전역으로 바꾸는 대신 해당 셀만 `to_string(index=False)`로 출력하도록 **코드 쪽**을
   정했다(출력 편집이 아님).
5. **`clip` 후 `142.79999999999995`**. 부동소수 꼬리를 데이터로 숨기지 않고 출력 시점에서만
   `round(..., 1)`로 처리했다. 집계 결과 `total_minutes`의 `167.8`에는 클리핑 효과가
   그대로 남아 있어 3셀 → 4셀 인과가 숫자로 이어진다.
6. **앞 절 후속 메모와의 관계**. 이 파일 앞 절은 "본문의 주문 로그 10행을 그대로 이어
   쓰면 좌우 데이터가 일치한다"고 적었으나, spec §4(다른 데이터·다른 과제)가 우선하므로
   **폐기**하고 별도 데이터셋(세션 로그 14행)으로 저작했다. 같은 메모의 후반부(좌우 코드
   중복 금지·연속 파이프라인 구성)는 그대로 지켰다.


---

## `binds_cells` 절↔셀 바인딩 (2026-07-20, B안 계약)

`concept.json` 각 절에 `binds_cells`를 저작해 섹션 페이지(`/lessons/{id}/s/{no}`)에서 그 절의 실습을 만나게 했다.
매핑 근거는 **셀 `learning_objective` ↔ 절 제목·본문의 학습 목표 일치**이며, markdown 셀은 계약 §3에 따라 **바로 뒤 코드 셀과 같은 절**(마무리 markdown은 직전 코드 셀의 절)에 붙였다.

### 절 → 셀 매핑

| # | 절 | 바인딩된 셀 |
|---|---|---|
| 1 | 결측치 — 비어 있음의 의미 판단하기 (`missing-values`) | `nb-intro` · `nb-load-raw` · `nb-md-clean` · `nb-clean-rows` |
| 2 | 이상치 — 버릴 값과 남길 값 구분하기 (`outliers`) | `nb-md-split` · `nb-time-split` |
| 3 | 타입 변환 — 숫자, 범주, 시간 제대로 읽기 (`type-conversion`) | — (실습 없음) |
| 4 | groupby — 집단별 패턴 보기 (`groupby`) | `nb-md-agg` · `nb-aggregate` |
| 5 | merge와 concat — 흩어진 테이블 합치기 (`merge-and-concat`) | `nb-md-merge` · `nb-device-merge` |
| 6 | 라벨 누수 — 모델이 미래를 훔쳐보는 실수 막기 (`label-leakage`) | `nb-md-label` · `nb-label-check` · `nb-outro` |

### 판단이 필요했던 지점

- **2절 `outliers`에 `nb-md-split`+`nb-time-split`을 붙인 것이 이 레슨에서 가장 판단이 필요했던 지점이다.** 셀 이름과 markdown 문구는 시점 분할(누수)을 말하지만, 이 셀이 실제로 손을 쓰는 처리는 **`past["minutes"].quantile(0.95)`로 상한을 구해 `clip`하는 이상치 처리**다. 이 파일 위쪽 "판단이 필요했던 지점" 1번에 적힌 대로, 상한 계산을 일부러 시점 분할 이후로 옮겨 둔 셀이기도 하다. 6절 `label-leakage`에 붙이면 절 순서대로 이어붙인 결과가 노트북 순서의 부분수열이 아니게 되어(5·6번 셀이 9·10번 뒤로 감) 계약 §4를 위반한다. 두 근거가 같은 방향을 가리켜 2절로 확정했고, 누수 판단 자체는 6절의 `nb-label-check`(피처가 기준일을 넘지 않았는지 확인)에서 마무리된다.
- **3절 `type-conversion`은 `binds_cells` 없음(정상).** `pd.to_datetime`은 `nb-load-raw` 안에 있지만 그 셀의 학습 목표는 결측·센티널 세기이고, 1절에 붙은 상태에서 3절로 옮기면 순서 제약도 깨진다.
- 1절 `missing-values`에 코드 셀 2개(`nb-load-raw`, `nb-clean-rows`)가 붙는다. 원천 적재 셀은 "결측·센티널 신호를 센다"가 목표라 결측 절의 도입 실습으로 읽힌다.

---

# v2 전면 재저작 — 7장 pandas II (2026-07-20, prog-v2-spec 기준)

새 학습자료 `07_pandas_II_정제와_피처_테이블/7.1~7.6.md`로 concept.json·notebook.json을 **전면 교체**했다.
기존 저작분(옛 합성 예제 기반)은 폐기하고, 6절 전부가 개념 + 노트북 셀을 갖는 구조로 다시 만들었다.

## 절별 이관 결과

| 절 | section_id | concept 블록(소제목/visual) | 노트북 셀(code/markdown) |
|---|---|---|---|
| 7.1 결측치 | `missing-values` | 16 (3 / 1) | 11 (4 / 7) |
| 7.2 이상치 | `outliers` | 16 (3 / 2) | 11 (4 / 7) |
| 7.3 타입 변환 | `type-conversion` | 14 (3 / 1) | 13 (5 / 8) |
| 7.4 groupby | `groupby` | 18 (4 / 1) | 11 (4 / 7) |
| 7.5 merge·concat | `merge-and-concat` | 16 (3 / 2) | 13 (5 / 8) |
| 7.6 라벨 누수 | `label-leakage` | 16 (3 / 2) | 11 (4 / 7) |

- 합계: concept 96블록 / 노트북 70셀(code 26 · markdown 44) / 변형 78개(26셀 × easy·medium·hard).
- 전 code 셀 `stack: "pandas"`, `role: "practice"`, 3변형. 탭 병기 없음. `intentional_error` 셀 없음
  (7.5의 `MergeError`는 `try/except`로 잡아 정상 출력으로 끝나므로 `false`가 맞다).
- 좌측 개념에는 `code` 블록을 하나도 두지 않았다(트랙 표준 §3 좌우 역할 분리 — 흐름 코드는 전부 우측 노트북 소유).

## 노트북 연속성

- 26개 code 셀의 `full_solution`을 절 순서대로 이어붙이면 그대로 실행되는 하나의 스크립트다.
  `import pandas as pd`는 첫 셀(`nb-mv-build`)에만 있고, 이후 절은 각자의 표(`lines`·`raw`·`tx`·
  `batch_a`/`batch_b`·`events`)를 자기 셀에서 만든다 — 절 간 변수 의존은 없고 import만 공유한다.
- `audited`는 7.1과 7.2가 각각 다시 정의한다(순차 실행이므로 뒤가 앞을 덮는 것이 의도). `features`도
  7.4와 7.6에서 각각 정의되며, 7.4의 검증 셀이 먼저 끝난 뒤 7.6이 덮는다.
- 검증 커맨드(연속 실행 + 셀별 출력 대조):
  `tools/viz/.venv/bin/python <scratchpad>/validate.py` — 26셀 전부 `static_output` 문자 단위 일치.
  실행 환경: Python 3.13.3 / pandas 3.0.3 / numpy 2.5.1 / matplotlib 3.11.0.
- 경고를 에러로 승격(`warnings.simplefilter("error")`)해 실행했고 `FutureWarning` 등 0건이다.

## md와 달라진 점 (실측 우선 — 스펙 §3-2·§10-6)

1. **7.3 `nb-tc-build`**: md의 ```text는 7열 dtype을 모두 `object`로 적었으나 pandas 3.0.3 실측은
   전부 `str`이다. `static_output`을 실측으로 바꾸고, **본문도 함께 보정**했다 —
   `nb-tc-md-cast` markdown 셀에 "pandas 3.x는 문자열 열의 dtype을 `str`로 표기합니다 — 예전 자료에서
   자주 보이는 `object` 표기와 같은 뜻입니다" 한 줄을 추가.
2. **7.3 `nb-tc-cast`**: md는 `InvoiceDate  datetime64[ns]`, 실측은 `datetime64[us]`.
   `static_output`을 실측으로 바꾸고, `nb-tc-md-audit` markdown 셀에 "pandas 3.x의 기본 시간 해상도가
   마이크로초라는 뜻이며 값 자체는 그대로입니다" 한 줄을 추가.
3. 그 외 24개 셀은 md의 ```text와 실측이 문자 단위로 동일했다. traceback 치환 대상 셀은 없다
   (이 장에는 traceback으로 끝나는 셀이 없다).
4. md의 검증 코드가 이미 `dtype.kind` 판별을 쓰고 있어(`typed["Quantity"].dtype.kind in "iu"`)
   트랙 표준 §4의 "dtype 문자열 직접 비교 금지"와 충돌하지 않는다. 단 `str(...) == "Int64"` 한 줄은
   nullable 확장 타입 확인이라 그대로 두고, medium 오답 블록에서 `datetime64[ns]` 문자열 비교를
   **오답 소재**로 써서 버전 의존 비교의 위험을 학습 포인트로 회수했다(`nb-tc-verify`).

## 판단 지점

- **시각자료 메모의 위치 이동(3건)**: 7.2b(3D 원인 탐색 좌표)·7.5b(3D 키 관계 층)·7.6b(3D 피처-라벨
  분리 상자)는 md에서 `## 코드로 이해하기` 안에 있다. 노트북 셀에는 `visual` 블록이 없으므로
  (스키마상 visual은 concept flow 전용) 각 메모를 **주제가 같은 개념 소제목 아래**로 옮겼다 —
  7.2b → "IQR은 판정기가 아니라 탐색기입니다" 끝, 7.5b → "키 관계가 결과 행 수를 정합니다" 끝,
  7.6b → "피처와 라벨을 다른 표에서 만듭니다"의 4단계 목록 아래. 나머지 6건은 개념 파트 원위치 그대로.
- **3D 메모의 2D 렌더**: 7.2b·7.4·7.5b·7.6b 메모는 "3D"를 명시하지만, 트랙 표준 §6은 기하 은유를
  이 트랙 소재에서 배제하고 격자·박스-화살표·산점도로 매핑한다. 네 건 모두 메모가 말하려는 **분리·접힘·
  층 구조**를 2D로 옮겼다(축 추가 산점도 / 격자 3단계 / 층 다이어그램). 3D 투영 없이 같은 학습
  포인트가 더 또렷하게 읽힌다고 판단.
- **기존 viz 7종 재사용 불가**: `missing-meaning-states`·`merge-rows-states` 등의 실물 프레임을
  Read로 열어 확인한 결과 옛 합성 예제(`order_id`/`amount`/`coupon` 10행, `u1~u5` 사용자) 기반이라
  새 자료의 Online Retail II 8행과 데이터가 전혀 다르다. 스펙 §10-5에 따라 전량 신규 렌더했고,
  옛 엔트리 7종은 index.json에 **남겨 두었다**(미참조 → 자동 미노출).
- **`한 줄 정리` 콜아웃 미생성**: 스펙 §10-4에 따라 md에 없는 정리 콜아웃은 만들지 않았다.
  7.1의 `> **핵심 감각**`만 md 라벨을 살려 emphasis 스팬 형식으로 옮겼다.
- **소스 파일 생성 셀 불요**: 스펙 §10-2를 대비했으나 이 장의 md 코드는 전부 표를 코드 안에서
  직접 만든다(`pd.read_csv` 등 외부 파일 의존 0건). 신설 셀 없음.
- **markdown 셀 병합**: §10-1대로 `[직전 코드 해설] + [다음 ### 소제목] + [그 아래 산문]`을 한 셀로
  묶었다. 절마다 AI 요청 인용은 독립 셀(`nb-*-request`)로 분리해 요청문만 읽히게 했다.
- **각 절 도입 markdown 셀**: md에 없는 1~2문장 진행 안내를 절 첫 셀 머리에 붙였다(트랙 표준 §7
  "markdown 셀이 흐름의 접착제" 요구). 개념 재설명이 아니라 "지금 무엇을 할 차례인지"만 담았다.

## 난이도 설계

- easy = 슬롯 2개(그 셀의 핵심 관찰 코드), 오답 없음, 슬롯 수만큼 힌트, `reveal_on_complete: false`.
- medium = 슬롯 3개(관찰 코드 + 조용히 틀리기 쉬운 한 줄), 오답 3개, 힌트 1개, reveal true.
- hard = 셀 전체 1슬롯, 논리 덩어리 2~4블록(데이터 생성 / 계산 / 출력 경계에서 절단), 힌트·오답 없음.
- medium 오답 소재는 과목 가이드 §5를 따랐다: 얕은 복사로 원본 오염(`audited = retail`),
  LEFT/INNER 뒤바꿈(`how="inner"`), `validate="1:1"` 오지정, `agg`↔`transform` 혼동,
  `size`↔`nunique` 혼동, `dropna()` 남용, `|`↔`&` 뒤바꿈, dtype 문자열 직접 비교.

## 시각자료 — 난점 → 표현 → 상태

| viz id | 난점 | 표현 | 상태 | 신규/재사용 |
|---|---|---|---|---|
| `missing-meaning-branches` | 같은 `<NA>`가 네 사정을 감춘다 | 분기 박스-화살표 | not-collected / not-applicable / not-identifiable / not-yet | 신규 |
| `quantity-axis-cards` | 수량 축만 보면 원인이 안 보인다 | 수량 축 + 8행 문맥 표 | axis / cancellation / inventory | 신규 |
| `outlier-context-axes` | 한 축의 극단값이 세 사건으로 갈린다 | 축 추가 산점도 | quantity-only / plus-price / plus-identity | 신규 |
| `type-conversion-pipe` | str 일곱 열의 역할이 안 보인다 | 변환 파이프 | as-read / converted / coerce-audit | 신규 |
| `groupby-fold` | groupby가 행의 뜻을 바꾼다 | 격자 3단계 | split / apply / combine | 신규 |
| `concat-vs-merge` | 방향이 아니라 관계가 기준이다 | 표 대비 | concat / merge | 신규 |
| `merge-key-links` | 키에 걸린 줄 수가 행 수를 정한다 | 층 + 키 선 | links / result / duplicate | 신규 |
| `leakage-timeline` | 값이 확정되는 시점이 안 보인다 | 시간선 + 역류 화살표 | windows / leak | 신규 |
| `feature-label-split` | 한 표에서 고르면 시점이 섞인다 | 두 층 + 키 결합 | past / future / join | 신규 |

- 전 프레임 `tools/viz/.venv/bin/python`으로 로컬 렌더, 소스는 `visualizations/src/*.py`에 커밋.
  기존 헬퍼 `tableframe.py`(자기완결형)를 그대로 재사용했다.
- 다중 상태이므로 `bbox_inches` 없이 고정 캔버스 1280×720. 프레임 내 한글 0건(ASCII·숫자만),
  각진 형태·고대비, 팔레트는 `tools/viz/DESIGN.md` 상수.
- 렌더 후 26개 프레임을 모두 Read로 열어 자가 검수했고, 초판에서 잡아 고친 것:
  축 라벨 잘림(`type-conversion-pipe` 역할 라벨 우측 클리핑), 표 하단 잘림·푸터 겹침
  (`quantity-axis-cards`), 범례↔눈금 충돌(`outlier-context-axes`), 행 라벨↔Country 행 겹침
  (`merge-key-links`), 역류 X 표식↔라벨 표 겹침(`feature-label-split`),
  비활성 층 텍스트가 진하게 남던 문제(`feature-label-split`).
- 수치는 전부 본문 실측과 결속: IQR 경계 `-100.5 ~ 79.5`, 후보 1건(`-240`),
  event_type 4/2/2, 고객 13085 `4줄·1송장·346.2`, 16321 `2줄·1송장·-45.3`,
  merge `8 -> 8` / both 6 / left_only 2, 누수 상관 `1.000` / `0.577`.

## 검증 (스펙 §7 전항목 — 1179 assert 전부 통과)

- JSON 유효성 3종(+ lesson.json) 통과.
- 섹션 id·순서·개수 == `curriculum.json` programming 트랙(`missing-values`, `outliers`,
  `type-conversion`, `groupby`, `merge-and-concat`, `label-leakage`).
- 훅 3라벨 6/6 절 존재, 학습목표·스스로 확인하기 0건, `katex: false`, `citations` 없음.
- 블록 정합 78변형 전수: 인라인 모드 `blocks == [s.answer]`, hard 모드 단일 슬롯 == 전체 +
  `"".join(blocks) == full_solution`, 슬롯 앵커 `count == 1` 및 등장 순서, distractor는 medium만·정답과 동수·정답과 불일치,
  hints easy=슬롯수 / medium=1 / hard=없음, reveal easy=false / medium·hard=true,
  세 변형의 `full_solution`·`static_output` 동일, easy 슬롯 수 < medium 슬롯 수.
- 연속 실행 `static_output` 대조 26/26 문자 단위 일치.
- `binds_cells` 합집합 == 노트북 전 70셀(누락·중복 0), 절별 순서 부분수열 성립.
- viz 9종 참조 실재 · 프레임 파일 26개 실재 · `bound_section` 정합 · 상태 2~4개 ·
  `default_state` 유효 · `source` 실재 · 상태별 label/alt 존재 · 한 viz = visual 블록 1개.
- 스택 enum 내(`pandas` 단일, `tensorflow` 0건).
- 레슨 디렉토리 밖 파일은 수정하지 않았다(`frontend/`·`curriculum.json`·다른 레슨 무변경).
  `scripts/sync-viz-assets.py` 미러링은 스펙 §8에 따라 실행하지 않았다 — 리더 일괄 대상.

---

## 델타 이관 — 7.6 (2026-07-21, 담당 C)

소스: `ssenbai_학습자료/…/07_pandas_II_…/7.6.md` (판정 "정리": 하네스 구조 + 중복 인덱스 검사 제거, 시간 경계·누수 열 판단만 유지).

**concept (`label-leakage`)**: flow 16블록 개념 텍스트 무변경(새 md 개념 파트와 일치). visual `feature-label-split` body_md만 **§4.4 문단 분리 보정** — 기존 `**[past]** … **[future]** …`가 한 문단에 두 라벨을 담아 위반 → past/future/join 3문단으로 분리(라벨을 각 문단 첫머리). 내용 동일, 재렌더 불필요.

**notebook (`nb-ll-*`)**: 셀 11개 무변경 수(markdown 7·code 4). code 셀·`static_output` 전부 무변경.
- `nb-ll-md-verify`: 본문 교체. 기존 §5식 한 문장("이 요청은 단순히 …") → 새 md `### 시간 경계와 누수 열로 검토합니다` 검토 산문(as_of·feature_max_ts·label_min_ts·기대 시각 07:45/10:33) + `### 시점·행 수·키 유일성을 실행 검증합니다` 소제목. 새 md가 유지한 "시간 경계·누수 열 판단" 블록.
- **중복 인덱스 검사**: 기존 `nb-ll-verify` assert에 이미 부재(중복 인덱스 검사 없음) — 새 md와 동일하게 시간 경계·키 유일성·누수 열 부재만 검증. 추가 제거분 없음.
- `nb-ll-intro`의 도입 이음 문단("앞 절들에서 만든 정제·집계·결합을 …")은 §7 도입 markdown(누수 나선 회수)으로 유지(새 md 미기재이나 흐름 접착 목적, 상충 없음).

**출력 실측(⑤)**: 노트북 전 셀(mv~ll) 순차 이어붙여 실행. nb-ll code 4셀 문자 단위 일치(ALL_MATCH). pandas 3.x dtype 표기 노출 셀 없음(`to_string()`·정수/실수 print). md ```text와 일치 — 보정 없음.

**viz**: `leakage-timeline`(windows/leak)·`feature-label-split`(past/future/join) 프레임 Read 확인 — 각각 새 md "2D 시간선"·"3D 피처-라벨 분리 상자" 메모(cutoff 10:00, 07:45/10:33/10:52, C prefix·negative Quantity 역류, corr 1.000/0.577 / events 8행→피처·라벨 층, Customer ID 결합, no time backflow, train 2×3피처1라벨)와 상태·수치 일치 → **둘 다 재사용**. 3D 메모는 새 md 노트북 파트에 있으나 우리 아키텍처상 visual은 concept flow 소유 → `### 피처와 라벨을 다른 표에서 만듭니다` 아래 배치 유지.

**검증 ①~⑥**: 전부 PASS(validate.py). §4.4 visual 문단 분리 2종(leakage-timeline·feature-label-split) 포함.

**판단 지점**: feature-label-split body_md의 §4.4 위반은 델타 스펙 지시(visual body_md에 §4.4 적용)에 따라 담당 섹션 내에서 보정. `nb-ll-md-verify` 교체는 새 md 검토 산문을 정본으로 채택.

---

## v3 전면 재이관 (2026-07-21, 담당 D)

사용자가 재작성한 `07_pandas_II_.../7.1~7.6.md`를 정본으로 concept.json·notebook.json을 **전면 재저작**. 섹션 id·순서는 curriculum(missing-values/outliers/type-conversion/groupby/merge-and-concat/label-leakage) 고정.

**절별 (concept flow 블록 / 노트북 셀 code+md / viz)**
- 7.1 missing-values: flow 15 / 셀 7(code 3·md 4) / viz `missing-meaning-branches` **재사용**(프레임 Read: 하나의 `<NA>`→4갈래→4처리·Customer ID guest sale, 새 md 메모와 일치).
- 7.2 outliers: flow 10 / 셀 7(code 3·md 4) / viz `quantity-axis-cards` **재사용**(8점 Quantity축·IQR −100.5~79.5·-240 flag, 새 md "증거 대기" 프레이밍 QAC body_md에 반영).
- 7.3 type-conversion: flow 12 / 셀 9(code 4·md 5) / viz `type-conversion-pipe` **재사용**(coerce-audit 프레임이 "2 blank Customer ID → 2 <NA>, unexpected 0" 표기·`datetime64[us]`까지 일치).
- 7.4 groupby: flow 11 / 셀 9(code 4·md 5) / viz `groupby-fold` **재사용**(split/apply/combine, rows 8→6→2·13085·16321·net_amount 346.2/-45.3).
- 7.5 merge-and-concat: flow 10 / 셀 9(code 4·md 5) / viz `merge-key-links` **재사용**(m:1, 13085→4·16321→2·<NA>→0). 새 md는 viz 1개(옛 concat-vs-merge는 미참조).
- 7.6 label-leakage: flow 11 / 셀 7(code 3·md 4) / viz `leakage-timeline` **재사용**(cutoff 10:00, 07:45 피처·10:33/10:52 라벨). 새 md는 viz 1개(옛 feature-label-split 미참조).

**static_output 실측(연속 실행)**: 21개 code 셀 `full_solution`을 노트북 순서대로 단일 네임스페이스에서 실행(`tools/viz/.venv/bin/python`, py3.13.3/numpy2.5.1/pandas3.0.3)해 각 셀 stdout을 static_output으로 확정 → 전 셀 문자 단위 일치.
- **md와 다른 부분**: 7.1 첫 셀 dtype 출력이 md ```text의 `'InvoiceDate': 'datetime64[ns]'` → 실측 `datetime64[us]`(pandas 3.x). 실측값 채택. type-conversion-pipe 프레임도 이미 `datetime64[us]`라 결속 유지. 그 외 6장 전체 md ```text와 실측 동일.
- 수정내용.md 검증 기록 재검산: 8행·유일 line_id 8·고객 식별 6·고객 피처 2·총수량 −270·총금액 300.90, event match 75%, leaked 0 — 전부 실측 일치.

**변형/블록**: 21 code 셀 × 3변형. 인라인(easy/medium) blocks==slot answers·앵커 count==1·코드 순서, hard 1슬롯(answer==full)·blocks 연결==full·≥2블록, distractor medium만 동수, hints easy=슬롯수/medium=1/hard=none, reveal easy=F.

**검증(verifyD.py)**: JSON 유효·섹션 id/순서·훅 3라벨·금지블록 0·전 변형 블록 정합·연속 실행 대조·binds 완전·viz 실재 — 전부 PASS(0 fail).

**판단 지점**: (a) 새 md는 v2 concept보다 tighter(결측률 몰림·copy-vs-original 섹션 없음) → 새 md 충실 재저작, 미참조된 옛 viz 엔트리(copy-vs-original-states, outlier-context-axes, concat-vs-merge, feature-label-split, missing-meaning-states 등)는 index.json에 보존(자동 미노출). (b) 훅 왜/AI 라벨은 md에 TL;DR만 있어 섹션 내용에서 도출(형식 요건). (c) visual body_md는 프레임과 일치하는 기존 서술 유지, QAC만 "증거 대기" 문구 보강.


---

## v4 증분 반영 (2026-07-22, 담당 D)

**모드 판정(리더 정정 반영, 절별 동일)**: 6개 절 모두 **증분(enrichment) 유지**. 전면 재이관으로 승격하지 않음.
- 근거: v4 md와 기존 산출물은 **학습목표·데이터(8행)·모든 수치(8→6→2·300.90·−270·IQR −100.5~79.5·75%·상관 1.000/0.577·cutoff 10:00)·섹션 id/순서·훅·viz가 전부 동일**. 기존은 v3 md를 **연속 파이프라인(ledger/record())** 으로 충실 재이관한 검증 완료본이다(연속 실행 0 mismatch).
- 전면 재이관을 **의도적으로 보류한 이유**: v4 md는 절마다 `pd.read_csv("../06_.../06_02_online_retail_loading.csv")`로 **외부 파일을 절별 재로딩**한다. 이를 그대로 옮기면 (a) parent v4 스펙 §5(외부 파일 금지·기존 자기완결 방식 보존)와 (b) 트랙 표준 §7(pandas=흐름형 연속·데이터 생성 첫 셀 1회)을 **동시에 위반**한다. 기존의 인라인 batch_a/batch_b 생성 + 연속 파이프라인이 이 두 제약의 플랫폼-정합 실현이다. 따라서 검증된 코드 셀·연속 파이프라인을 보존하고, **v4가 새로 더한 하네스 고도화 산출물만 증분**했다.
- 충실 대상은 md. 코드·수치가 일치하는 부분은 재사용해 diff를 최소화했다.

**절별 증분(추가 셀·블록)**: 각 절에 v4 하네스 산출물을 담은 **markdown 셀 1개씩(총 6개)** 신설. 정적 로그·문서 발췌는 실행 검증 대상이 아니라 markdown 셀 fenced(```yaml/```markdown/```text)로 담음(parent §2). concept flow는 무변경(아키텍처 정합 유지), binds_cells만 신설 셀 반영.

- 7.1 missing-values: `nb-mv-policy` 신설(after `nb-mv-flag`) — `docs/missing-value-policy.md` yaml 발췌 + `missing-policy-check` 정적 로그(raw_rows=8;feature_rows=6;audit_rows=8;approval=TBD-사람 승인) + 다음 요청. code 셀 변경 없음.
- 7.2 outliers: `nb-out-review` 신설(after `nb-out-events`) — `docs/outlier-review.md` 판정 표 + `outlier-review snapshot` 로그(candidate 1;84/-18/-336;source/classified −270;PASS;approval=PENDING) + 다음 요청. code 셀 변경 없음.
- 7.3 type-conversion: `nb-tc-schema` 신설(after `nb-tc-model`) — `schemas/feature-input.yaml` 계약 + `schema-test summary` 로그(new_missing=0;quantity_sum=−270;line_amount_sum=300.90;PASS) + 다음 요청. code 셀 변경 없음.
- 7.4 groupby: `nb-gb-contract` 신설(after `nb-gb-transform`) — `docs/customer-feature-contract.md` 발췌 + 단계별 그레인 표 + `test_customer_feature_grain.py` PASS 로그(8→6→2·key unique·300.90·max<as_of) + 다음 요청. code 셀 변경 없음.
- 7.5 merge-and-concat: `nb-mc-ci` 신설(after `nb-mc-feature`) — `.github/workflows/data-contracts.yml` 발췌 + `data-contracts` 차단 로그(batch_schema BLOCKED [UnitPrice]/[Price]·right_key_cardinality BLOCKED 13085×2·8→12·approved 75% PASS) + 다음 요청. code 셀 변경 없음.
- 7.6 label-leakage: `nb-ll-harness` 신설(after `nb-ll-diff`) — `project/` 파일 트리(docs/feature-time-policy.md·.agents/skills/leakage-review/SKILL.md·tests) + `docs/feature-time-policy.md` yaml 발췌 + `leakage-review` 로그(3 PASS·approval=READY_FOR_HUMAN_REVIEW) + 다음 요청. code 셀 변경 없음.

노트북 셀 48 → 54(code 21 유지, md 27 → 33). 신설 6개 전부 markdown.

**code 셀 변경 여부**: **0건**(21개 code 셀 모두 무변경). v4 md의 "input setup CSV 로딩" 전환은 §5에 따라 기존 인라인 자기완결 생성으로 보존(외부 파일 미도입 — 새 소스 파일 생성 셀 불필요). 정적 로그의 `source=` 값은 파일명(`06_02_online_retail_loading.csv`)만 표기해 우리 노트북이 읽지 않는 상대경로를 함의하지 않게 했다.

**7.5 두 의도적 실패 셀 판정(중요)**: v4 md는 concat drift 셀과 중복키 셀에 `<!-- intentional_error: true -->`를 표기한다. 그러나 우리 스키마는 `intentional_error`만 지원하며(=렌더러가 출력 패널을 **트레이스백 스타일**로 그림), `intentional_wrong_result` 같은 필드는 없다. 기존 두 셀의 출력은 **트레이스백으로 끝나지 않는다**: `nb-mc-schema`는 스키마 diff(성공 출력), `nb-mc-verify`는 `try/except pd.errors.MergeError`로 잡아 `blocked: MergeError` 한 줄 뒤 `checks passed`로 끝난다. 따라서 두 셀 모두 `intentional_error: false` 유지(true면 성공 출력이 붉은 에러로 오표시됨). "의도적 오답/실패였다가 즉시 정상 계약으로 복구"라는 성격은 신설 `nb-mc-ci` 및 기존 markdown 셀 산문에서 명시(parent 스키마 폴백 지시 준수).

**연속 실행 실측 검증**: 21개 code 셀 `full_solution`을 노트북 순서로 단일 네임스페이스에서 재실행(`tools/viz/.venv/bin/python`, py3.13.3/pandas3.0.3) → **전 셀 static_output 문자 단위 일치(0 mismatch)**. 코드 미변경이므로 v3 실측과 동일. 7.1 첫 셀 dtype은 여전히 `datetime64[us]`(pandas 3.x). 신설 셀의 정적 로그 수치는 이 실측 파이프라인과 정합(raw 8·feature 6·audit 8·−270·300.90·75%·8→12 등)하되 실행 대상은 아님(정적 예시).

**viz 판단(6절 전부 재사용·무변경)**: v4 md 시각자료 메모가 기존 프레임과 상태·수치까지 일치 → 손대지 않음. 절별 참조: missing-meaning-branches / quantity-axis-cards / type-conversion-pipe / groupby-fold / merge-key-links / leakage-timeline. 프레임·src 전부 실재 확인. 미참조 옛 엔트리(concat-vs-merge, feature-label-split, outlier-context-axes 등)는 index.json에 보존(자동 미노출).

**정적 발췌 dtype 표기**: `schemas/feature-input.yaml`의 `InvoiceDate` dtype은 md대로 `datetime64[ns]` 유지 — 이는 실행 출력이 아니라 **스키마 계약(논리 dtype)** 의 정적 예시다. 실제 pandas 3.x 물리 표기 `datetime64[us]`는 type-conversion-pipe 프레임·본문에 이미 반영돼 있어 충돌 없음.

**새 md 누락 검사(계수 대조)**: 6절 ### 헤딩 총 63개(각 절 개념 3~4·노트북 6~7·데이터 출처 1).
- 반영: 개념 헤딩 대부분(리네이밍 포함)·노트북 콘텐츠 코드 헤딩 전부(기존 code 셀)·각 절 하네스 헤딩(신설 6셀)·검증 헤딩(기존 verify)·데이터 출처(기존 outro).
- **의도적 미반영(사유 명기)**: (1) 각 절 "### 이 상황에서 AI에게 …를 요청합니다"(6개) — AI 요청 프롬프트 산문. v3 author가 연속 파이프라인으로 tightening하며 접은 base 요소로 v4 하네스 증분 대상이 아님(신설 하네스 셀이 "다음 요청" 축약 라벨로 요청 축을 회수). (2) 개념부 일부 헤딩 — 7.1 "결측률보다 결측이 몰린 곳을 봅니다", 7.2 "IQR은 판정기가 아니라 탐색기입니다"·"처리 방법은 원인과 모델 목적에 따라 갈립니다", 7.4 "그룹 키의 결측은 기본값에서 빠집니다" 등 — 기존 v3 concept가 훅·visual 캡션·파이프라인 계약으로 흡수한 편집 결정이며(연속 파이프라인 아키텍처와 정합), v4 하네스 증분과 무관. concept 재구성은 검증된 v3 서사를 깨뜨릴 위험이 있어 보류. **사람 검수 플래그**: 개념 enrichment(특히 7.1 결측 집중 beat)를 원하면 별도 요청으로 concept flow에 추가 가능.
- 코드 펜스: py 26개=기존 21 code 셀에 대응(개념부 재현 표는 셀에 흡수). yaml/markdown 발췌 6개·신규 정적 text 로그 6개 → 신설 6 markdown 셀에 담김. 표: 개념 판정 표·데이터 표는 concept/기존 셀, 하네스 판정 표(7.2·7.4)는 신설 셀.

**검증 결과(ch7v4_verify_all.py, 전부 PASS)**: JSON 유효 / 섹션 id·순서·개수(6, 불변) / 훅 3라벨 6절 / 금지 블록 0 / 블록 정합(21 code×3변형: 인라인 blocks==answers·앵커 count==1·등장순서, hard 1슬롯 answer==full·''.join(blocks)==full, distractor medium만 동수, hints easy=슬롯수/medium=1/hard=0, reveal easy=F) / 연속 실행 static_output 일치(0 mismatch) / binds 합집합==전 54셀(누락·중복 0)·순서 부분수열 / viz 참조·프레임 실재·bound_section 정합 / stack enum(pandas). lesson.json status=in_review 유지, 미러·시드 미실행.


---

## v4 적응형 보강 패스 (2026-07-22, 담당 D — 리더 승인)

증분 1차(하네스 markdown 셀 6개) 위에, 리더 승인으로 v4 md의 **두 표현 층을 개념 flow + 노트북 markdown 셀에서만** 반영. **코드 파이프라인(21 code 셀·자기완결 record()/ledger·연속 실행 실측)은 불변** — md의 절 단위 외부 CSV 재도입은 트랙 §7(흐름형 자기완결) + parent §5(외부 파일 금지) 우선으로 계속 배제(위 v4 증분 기록의 근거 유지·재확인).

**(1) AI 협업 대화 프로즈 — 노트북 markdown 셀 6개 신설**
각 절 "이 상황에서 AI에게 …를 요청합니다"를 §10-1 귀속(직전 코드 해설 + `### 소제목` + 산문 한 셀)으로, 해당 절 콘텐츠 코드 셀과 하네스 셀 **사이**에 배치. §5 규약대로 `**[요청]**` 인용 콜아웃(독립) + 해설 분리.
- `nb-mv-ai`(before `nb-mv-policy`), `nb-out-ai`(before `nb-out-review`), `nb-tc-ai`(before `nb-tc-schema`), `nb-gb-ai`(before `nb-gb-contract`), `nb-mc-ai`(before `nb-mc-ci`), `nb-ll-ai`(before `nb-ll-harness`).
- **판단(중요) — AI 응답 예시 미생성**: v4 md의 AI 요청 절은 `> 요청` 프롬프트 + 해설만 있고 **AI 응답 예시가 없다**. §8(md에 없는 내용 창작 금지)·§5(AI 응답은 요약·발췌만, 통째 재현 금지)에 따라 `**[AI 응답(예시)]**` 블록을 **날조하지 않음**(가짜 LLM 출력·미해소 의도적 오류 위험 회피). 요청 콜아웃 + 검증 기준 해설을 md 문면에 충실히 담되, 프롬프트의 변수명만 우리 파이프라인에 맞게 정합화(md `retail/lines/raw/tx/events` → `raw_events/audited_events/customer_dim/as_of`). 상용 제품명 없음("AI 코딩 도구"로 일반화).
- 나쁜→좋은 요청 짝: md에 비교 짝이 없어(단일 좋은 요청만 제시) §5 "비교는 짝으로"는 비적용. 각 해설은 "무엇을 명시했는가(보존 정보·검증 수치·업무 규칙)"로 좋은 요청의 요건을 짚음.

**(2) 개념 ### 소제목 정교화 — concept flow text 블록 추가(코드 중복 없음)**
md 개념부 19개 소제목을 전부 반영(기존 14 → **md-reflected 19**). 좌측은 "왜"만(§3), 흐름 코드는 우측 소유 — 새 블록은 원리·판단 기준 산문(짧은 관용구 인라인만: `dropna=False`·`errors="coerce"`·`validate` 등). 구분선 리듬 `<br>---<br>` + 소제목 독립 블록 유지.
- 7.1 +1: "결측률보다 결측이 몰린 곳을 봅니다"(집중·표시열 신호).
- 7.2 +2: "IQR은 판정기가 아니라 탐색기입니다", "처리 방법은 원인과 모델 목적에 따라 갈립니다"(수정/제외/자르기/변환/유지).
- 7.3 +2: "errors="coerce"는 실패를 숨길 수 있습니다"(5단계 절차), "범주를 정수로 바꾸면 순서가 생깁니다"(원-핫 vs 순서형).
- 7.4 +3: "그룹 키의 결측은 기본값에서 빠집니다"(dropna), "size, count, nunique는 서로 다릅니다"(기존 리스트를 소제목화·중복 없음), "시간 집계는 기준 시점과 함께 씁니다"(last→경과시간·필터 선행).
- 7.5 +0: md 3개(concat/merge/결측)가 기존 concept에 이미 반영됨.
- 7.6 +2: "누수는 열보다 계산 범위를 따라 들어옵니다"(window·피처 정의 5요소), "피처와 라벨을 다른 표에서 만듭니다"(past/future 분리).
- 유지된 기존(v3 아키텍처) 소제목 5개는 md에 없지만 연속 파이프라인과 정합해 보존: 7.1 "7장 공통 파이프라인 계약", 7.2 "결정 장부가 삭제보다 먼저입니다", 7.3 "승인 기준은 새 결측의 이유입니다", 7.4 "집계는 행 수·키·합계를 함께 바꿉니다", 7.6 "최소 diff로 교정합니다". → concept ### 총 24(= md-reflected 19 + 아키텍처 5).

**계수 대조 재보고**
- 개념 ### 반영: **19/19**(md 목표 달성) + 아키텍처 5 = 총 24. 좌우 코드 중복 없음(새 블록은 코드 블록 미포함).
- AI 요청 절 귀속: 6개(7.1~7.6 각 1). *리더 메모의 "7개 절"은 7장(6절)의 오기로 판단 — 존재하는 6개 모두 반영.* 귀속 위치: nb-mv-ai/nb-out-ai/nb-tc-ai/nb-gb-ai/nb-mc-ai/nb-ll-ai, 각 절 콘텐츠 코드 셀과 하네스 셀 사이(md 문서 순서).
- 노트북 셀 48 → 54(하네스 6) → **60**(AI 6). code 21 불변, md 27 → 39. binds 60 완전·순서 부분수열.

**재검증(ch7v4_verify_all.py + 구조 점검, 전부 PASS)**: JSON 유효·섹션 id/순서(6)·훅 3라벨·금지블록 0·블록 정합(21×3변형)·연속 실행 static_output 0 mismatch(코드 불변)·binds 합집합==60·순서 부분수열·viz 6참조 실재·stack(pandas)·구분선 리듬(이중 구분선 0·소제목 독립 블록)·AI 셀 순서. lesson.json status=in_review 유지, 시드/미러 미실행, 담당 레슨 밖 미접촉.

---

## 흐름 주석·타입 어노테이션 패스 (2026-07-23, 담당 D)

트랙 표준 §4 "흐름 주석·타입 어노테이션"(2026-07-23 확정) + prog-comments-spec 적용. **notebook.json code 셀만** 수정, 로직·데이터·static_output·셀 구성 불변.

- **대상**: code 셀 21개(전부, 이전엔 주석 0개). concept.json은 text/visual 블록만이라 code 없음 → 미대상. 노트북 markdown 셀에 fenced python 없음 → 미대상.
- **방식**: `full_solution`에 **전줄(own-line) 주석만** 삽입(인라인 주석 없음) — 원본 코드 라인이 바이트 불변이라 easy/medium 슬롯 answer·block_split이 자동 정합 유지. 주석은 "왜/어떤 판단인가"에 초점(계보 추적·타입 확정 이유·비파괴 탐색·검증 불변식 등).
- **셀당 주석 수 분포**(comments→cells): {1:2, 2:3, 3:6, 4:6, 5:4}. 1개는 짧은 데모/변환 셀(nb-gb-grain, nb-gb-transform).
- **타입 어노테이션**: `nb-mv-load`의 `def record(...)` 1건 → `def record(section: str, input_state: str, output_state: str, frame: pd.DataFrame, added_columns: str, decision: str) -> None:`. 7장은 진도상 def 계약이 자연스러워 부여. 이 def 라인은 어느 변형에서도 슬롯 answer가 아니어서 easy/medium slots 무변경(hard 블록만 재조립).
- **hard 블록 재조립**: 원 블록 경계 보존 방식 — 각 주석을 그것이 설명하는 다음 코드 라인의 블록에 귀속, `''.join(blocks)==full_solution`·비중첩·연속 보장.
- **세 변형 동기화**: full_solution은 easy/medium/hard가 공유(적용 전 3변형 바이트 일치 확인) — 셋 다 동일 주석본으로 갱신. easy/medium 슬롯 answer 갱신 0건(def 미슬롯). distractors/hints/reveal 불변.

**검증 ①~⑤ (전부 PASS)**: ① JSON 유효(60셀). ② 블록 정합 21×3변형(inline blocks==answers·hard concat==full·앵커 유일 count==1·distractor≠answer·동수). ③ 연속 실행 static_output 문자 일치 — easy/medium/hard 각각 21/21 match, 0 mismatch(tools/viz/.venv/bin/python). ④ static_output·hints·reveal 스냅샷 대비 무변경(패스가 출력 필드 미터치). ⑤ 주석 없는 3행+ code 셀 0개. (binds 필드는 이 노트북에 없음 → 불변 자명.)
