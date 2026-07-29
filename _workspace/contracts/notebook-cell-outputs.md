# 노트북 셀 typed output 계약 (F-CONTENT-001 additive 슬라이스)

> **상태: 확정 (리더 승인 2026-07-29).** 정본 반영 완료 — `docs/content-schema.md` §4.5 신설 +
> §8 단언 8-1 신설, 의존 스킬 3종 동기화, 하네스 `--check` PASS(§10.1).
> 구현은 backend·engine·frontend가 **병렬 진행**하며, 각자의 작업 목록은 §7이다.
>
> **소유**: tech-lead. **의존**: `docs/content-schema.md` §4·§4.5·§8 · `_workspace/contracts/shared-types.md` · `_workspace/contracts/api-spec.md` §3.
> **범위**: 저작 시점에 확정된 정적 셀 출력을 **주피터처럼** 렌더하기 위한 타입 계약.
> **MVP 실행 0 불변** — 이 계약은 셀을 실행하지 않는다. 실행 경로를 만들지 않는다(CLAUDE.md).
> **스키마 변경은 additive만** — 기존 필드 의미 변경·삭제 없음.

---

## 0. 문제 정의와 계약 범위

현재 셀 출력은 `static_output`(문자열) 하나를 `<pre>` 하나로 그린다. `classifyOutput()`이
`stream|table|chart|error`로 라벨만 바꿀 뿐 렌더는 동일하다. 결과:

- **표가 표가 아니다** — pandas `head()` 출력이 평문으로 흐른다.
- **그래프가 없다** — `chart` 판정 기준이 문자열 `[matplotlib figure]` 포함 여부라, "차트"로
  분류된 셀은 그 placeholder 문장이 그대로 화면에 찍힌다.

측정치 **[정정 2026-07-29 — 엔진 담당 실측 교차검증]**. `_workspace/content/*/*/notebook.json` 전량,
`implementations[]` 기준 1037 변형(`archived_implementations[]` 포함 시 1061):

| 현재 분류 | 1037 | 1061 | 실태 |
|---|---:|---:|---|
| `stream` | 913 | 931 | 정상 |
| `error` | 113 | 116 | **38개가 오탐**(아래) |
| `chart` | 6 | 9 | `cv/image-classifier-cnn` `cell-sample-plot` — placeholder 문장이 렌더됨 |
| `table` | 5 | 5 | 표로 안 보임(평문 `<pre>`) |

§6.3 교정 후: **stream 962 · error 75**(1037 기준) / **stream 983 · error 78**(1061 기준).
이동 49변형 = `error→stream` 38 + `chart→stream` 6 + `table→stream` 5(1061 기준 52 = 38+9+5).

> **부수 발견(오탐 38)**: `classifyOutput`은 소문자 텍스트에 `"error"` 부분문자열만 있어도
> `error`로 판정한다. `intentional_error=false`인 정상 출력 38개가 **붉은 에러 프레임 + "출력 (에러
> 트레이스백)" 라벨**로 렌더 중이다 — 예: `relation max error: 0.000000`,
> `Diagnostic Run torch.onnx.export ...`, `credential=<API_KEY> error=timeout`.
> 이 계약이 §6.3에서 함께 교정한다(같은 계열 버그이며, 고치지 않으면 typed output 도입 후에도
> 레거시 문자열 경로에 그대로 남는다).

> **정정 이력 — "오탐 47"은 잘못 센 수치였다.** 초기 실측은 `113 − intentional_error(63) −
> 실제 traceback(3)`로 세어 §6.3 셋째 절(예외행 매칭)을 빼놓았다. 셋째 절에 **정당하게** 걸리는
> 9변형이 있어 실제 이동은 38이다(47 = 38 이동 + 9 잔존). 규칙(§6.3)이 정본이고 수치를 정정한다.
>
> **잔존 9변형은 오탐이 아니라 정탐이다** — `intentional_error=false`인데 `static_output` 첫 줄이
> **진짜 예외 메시지**인 3개 셀 × 3난이도다:
> - `programming/dev-env-and-git#nb-http-4` — `KeyError: 'data'`
> - `programming/numpy-tensor-sense#nb-s4-error` — `ValueError: operands could not be broadcast …`
> - `programming/numpy-tensor-sense#nb-s4-msefn` — `AssertionError: elementwise mse requires …`
>
> 이들을 `stream`으로 보내려면 **규칙이 아니라 콘텐츠의 `intentional_error` 플래그를 정정**해야
> 한다(출력이 예외인데 플래그가 false인 것이 실제 불일치다). 그것은 다른 트랙 **콘텐츠 저작
> 범위**라 이번 슬라이스에서 하지 않는다 → §11 후속 항목. 다음 검수자가 이 9건을 오탐으로 다시
> 세지 않도록 여기 남긴다.

**계약이 정하는 것**: (1) typed output 스키마, (2) 이미지 자산 소재·재현성, (3) 검증 단언,
(4) FE/BE/Engine 경계면 직렬화 shape.

---

## 1. 핵심 결정 요약 (D1~D10)

| # | 결정 | 근거 1줄 |
|---|---|---|
| **D1** | `static_output`(string, 필수)은 **불변**. typed output은 **형제 필드 `outputs[]`(선택)**로 추가 | 기존 1037 변형을 한 글자도 고치지 않는 유일한 형태. 다형 필드(`string \| object[]`)는 DB `Text` 컬럼·`isinstance(str)` 단언·1037개 값을 전부 깬다 |
| **D2** | `outputs[]` 원소 타입 = `stream \| table \| image \| error` (4종) | 요구 최소 3종 + 기존 `error` 보존. 저작 가능 enum에서 `chart` **제외**(§6.2) |
| **D3** | `table`은 **구조화**(`columns`/`rows`) | 진짜 `<table>`을 그리려면 문자열 파싱이 아니라 데이터가 필요 |
| **D4** | `image`는 **파일 참조**(`outputs/…webp\|png`), data URI 아님 | §4에 근거 5개 |
| **D5** | 이미지마다 **재현 소스 `.py` 커밋 필수**(`outputs/src/*.py`) | §6.1 frames 선례(`frames.source` + 게이트 단언 14)와 동일 규율 |
| **D6** | 셀 출력 이미지는 **matplotlib 실제 렌더의 래스터**(webp/png). 토큰화 SVG(경로 C) 금지 | §5 — 코드가 화면에 같이 있으므로 팔레트 치환은 거짓말이 된다 |
| **D7** | `reveal_on_complete` 시맨틱 불변. "출력 있음" 판정만 `outputs \|\| static_output`로 확장 | 공개 전에는 `<img>`를 DOM에 내보내지 않는다(렌더 게이트) |
| **D8** | `cell_variants.outputs JSONB NULL` 1컬럼 추가. `variant_to_dict`는 **값이 있을 때만 키 방출** | `distractors`/`hints`와 동일 패턴 — 시드 왕복 deep-diff==0 보존 |
| **D9** | 검증은 **2계층**: API 구조 단언 / 발행 게이트 자산 실재 단언 | API가 개발자 워킹트리의 바이너리 유무로 422를 내면 안 된다 |
| **D10** | 자산 base URL은 **문서 필드가 아니라 `lessonId`에서 파생** | `Notebook` 문서에 필드를 넣으면 시드 왕복 deep-diff가 깨진다 |

---

## 2. 스키마 (docs/content-schema.md §4.5 실체화)

`docs/content-schema.md`는 §4.5를 **두 곳에서 참조만 하고 본문이 없다**(3차 개정 각주의
"⑦ 출력 규격 확장: `image` 타입·`is_illustrative` 플래그·출력 재현성 규칙(§4.5)"과 §1 디렉토리
레이아웃의 `outputs/  # static_output image 에셋(.webp/.png) + 재현 소스 (§4.5)`).
**댕글링 참조를 해소하는 것이 이 계약의 스키마 파트다** — 새로 발명하지 않고 예약된 자리를 채운다.

### 2.1 변형(variant) 필드 — additive

| 필드 | 저장 시점 | 설명 |
|---|---|---|
| `static_output` | **항상**(불변) | 정답 구성 시 표시할 정적 기대출력의 **평문 표현**. |
| `outputs` | **선택**(신규) | 구조화 출력 목록. **존재하면 렌더 정본**이며 `static_output`은 평문 폴백·대체텍스트로 남는다. |

**`static_output`의 의미는 바뀌지 않는다.** `outputs`가 없으면 지금까지와 100% 동일하게 동작한다.
`outputs`가 있을 때 `static_output`은 (a) 미지원 렌더러 폴백, (b) 검색·복사·스크린리더 텍스트,
(c) P-Gate 골든 비교 기준으로 계속 필수다. 게이트 단언 8("모든 변형에 `static_output` 존재")은
**그대로 유지**한다.

### 2.2 `outputs[]` 원소

```jsonc
// stream — stdout/stderr 평문
{ "type": "stream", "text": "epoch 0 loss=2.31\nepoch 1 loss=0.98\n" }

// table — 구조화 표(pandas DataFrame/Series, SQL 결과)
{
  "type": "table",
  "columns": ["passenger_count", "trip_distance", "total_amount"],
  "rows": [[1, 2.4, 12.5], [2, 0.9, 7.8], [1, 11.2, 41.0]],
  "index": ["0", "1", "2"],                 // 선택 — pandas 인덱스 라벨(없으면 인덱스 열 미렌더)
  "dtypes": ["int64", "float64", "float64"],// 선택 — 표 하단 dtype 줄
  "caption": "3 rows × 3 columns",          // 선택 — 표 아래 회색 메타 줄
  "truncated": { "rows_total": 995 }        // 선택 — "… 995 rows" 생략 표시
}

// image — 저작 시점에 확정된 정적 그림(matplotlib 실제 렌더)
{
  "type": "image",
  "src": "cell-sample-plot/pytorch-1.webp", // outputs/ 기준 상대 경로(D4)
  "alt": "CIFAR-10 샘플 2×5 격자. 각 이미지 위에 클래스 이름(plane, car, bird …).",
  "width": 1000,                            // 내재 픽셀(레이아웃 박스 예약)
  "height": 400,
  "source": "src/cell-sample-plot.py",      // outputs/ 기준 — 재현 소스(D5, 필수)
  "caption": "학습 데이터 앞 10장"           // 선택 — 그림 아래 캡션
}

// error — 트레이스백(의도적 에러 셀)
{
  "type": "error",
  "text": "Traceback (most recent call last):\n  File \"<stdin>\", line 1\nValueError: shapes (3,4) and (5,6) not aligned",
  "ename": "ValueError",                    // 선택
  "evalue": "shapes (3,4) and (5,6) not aligned"  // 선택
}
```

**필수/선택 요약**

| type | 필수 | 선택 |
|---|---|---|
| `stream` | `text`(string, 빈 문자열 허용 X) | — |
| `table` | `columns`(string[], 1+), `rows`((string\|number\|boolean\|null)[][], 각 행 길이 == columns 길이) | `index`, `dtypes`, `caption`, `truncated` |
| `image` | `src`, `alt`(빈 문자열 X), `width`(양의 정수), `height`(양의 정수), `source` | `caption` |
| `error` | `text` | `ename`, `evalue` |

`outputs`가 존재하면 **길이 1 이상**이어야 한다(빈 배열은 "출력 없음"이 아니라 저작 실수로 본다 —
출력이 없는 셀은 `outputs`를 아예 두지 않고 `static_output: ""`로 남긴다).

한 변형이 **여러 출력을 순서대로** 가질 수 있다 — 주피터의 실제 동작(`print` 후 `plt.show()` 후
DataFrame repr). 배열 순서 = 렌더 순서.

### 2.3 파기한 예약 필드 — `is_illustrative`

3차 개정 각주는 `is_illustrative` 플래그도 §4.5에 예약했다. **이번 슬라이스에서는 채택하지 않는다.**
근거: 그 플래그의 의도(이 출력은 실제 실행 결과가 아니라 예시 삽화)는 MVP에서 **전 출력에 일률
적용**된다 — 실행 계층이 전면 STATIC이므로 모든 출력이 저작 산출물이다. 셀별로 참/거짓이 갈리지
않는 플래그는 정보가 0이다. P-Gate에서 REAL 실행 셀과 저작 셀이 공존하게 되면 그때 되살린다.
(§17 열린 결정 처리 규칙에 따라 채택 근거를 남긴다.)

### 2.4 디렉토리 레이아웃 (§1 예약 확정)

```
_workspace/content/{track}/{slug}/
  notebook.json
  outputs/                                  # §4.5
    {cell_id}/{stack}-{n}.webp              # 이미지 자산(권장 규약 — 경로는 src로 명시 선언)
    src/{cell_id}.py                        # 재현 소스(커밋 필수)
```

- 이미지 경로는 **파생하지 않고 선언한다**(`src` 필드). 같은 그림을 easy/medium/hard 3변형이
  **공유**해야 하기 때문이다 — 정답 동작은 난이도 불변이므로(§4.4 "난이도-불변 골든" 원칙) 같은
  파일을 3번 복사하면 안 된다. 규약 경로는 warning 수준 권고이고, 게이트가 단언하는 것은
  "선언된 경로에 파일이 실재하는가"다.
- `src/`는 런타임에 불필요하므로 `frontend/public/`으로 복사하지 않는다(`sync-viz-assets.py`가
  `visualizations/src/*.py`를 제외하는 것과 동일 규약).

---

## 3. 하위호환 보장 (하드 요구)

**기존 콘텐츠 파일은 한 글자도 바뀌지 않는다.** 보장 지점 4곳:

1. **스키마**: `outputs`는 optional. 1037개 변형 전부가 `outputs` 없이 유효하다. 기존 필수 단언
   (`static_output` 문자열 필수, `reveal_on_complete` 불리언 필수)은 변경 없이 유지.
2. **DB/직렬화**: `cell_variants.outputs`는 **nullable** 컬럼. `variant_to_dict`는 `None`이면 키를
   방출하지 않는다(`distractors`/`hints`와 동일). ⇒ 시드 왕복 `deep_diff == 0`이 그대로 성립하며,
   git dual-write가 기존 파일을 재작성해도 바이트가 변하지 않는다.
3. **렌더**: 프론트·엔진 모두 **단일 정규화 함수**를 통과한다.

   ```
   resolveOutputs(variant, intentional_error):
     if variant.outputs && variant.outputs.length > 0 → variant.outputs      # 신규 경로
     if variant.static_output.trim() ≠ ""              → [legacyOutput(...)]  # 기존 경로
     else                                              → []                  # 공백뿐 → 빈 배열
   ```
   `legacyOutput`은 오늘의 `classifyOutput` 결과를 `{type, text}`로 감싼 것과 **동형**이다.
   따라서 `outputs` 없는 셀의 렌더 결과는 §6.3의 오탐 교정을 제외하면 오늘과 동일하다.

   > **[확인 2026-07-29] 공백뿐인 `static_output` → `[]`는 계약대로다.** 엔진이 39변형(13셀)에서
   > `[{"type":"stream","text":""}]` → `[]`로 바꾼 것은 위 셋째 분기의 정확한 이행이며 §3·§8
   > 의사코드와 어긋나지 않는다 — **계약 정정 불필요**. 구 엔진(`matcher.py`)에는 빈 문자열 분기가
   > 아예 없어 `correct`이기만 하면 빈 원소를 실어 보냈고, 그 빈 원소가 FE에서
   > `!output.trim() → return null`로 뒤늦게 걸러지고 있었다(`CellOutput.tsx`). 판정을 응답
   > 경계로 끌어올린 것이라 §7.4.5의 `items.length > 0` 판정과도 정합한다.
   >
   > 부수 효과: `OutputPanel`의 "정답 블록을 모두 배치하면 기대 출력이 공개됩니다" 안내가
   > **출력 없는 셀에는 뜨지 않는다**(공개할 것이 없으므로 — 오늘 동작과 동일). `items.length > 0`
   > 하나로 판정하면 이 동작이 자동으로 보존된다.
4. **검증 응답**: `BlockVerifyResponse.outputs`의 원소 타입이 `{type,text}`에서 판별 유니온으로
   **확대**된다. `stream`/`error` 원소는 `{type,text}` 그대로라 기존 소비자가 깨지지 않는다.
   (⚠ 단 `engine/tests/test_fixture_variants.py:77`의 `outputs[0]["text"] == static_output` 단언은
   typed 변형이 등장하면 성립하지 않는다 — §7 작업 목록에 포함.)

**마이그레이션은 콘텐츠 저작 작업이며 이 계약의 범위가 아니다.** 계약 착지 후 `cell-sample-plot`
6변형(chart) + 표 5변형이 첫 전환 대상이다. 나머지 913 stream 변형은 **전환하지 않는다**(평문이
정답인 출력).

---

## 4. 이미지 자산 소재 결정 — 파일 참조 (D4)

**결정: `outputs/` 하위 파일 참조. data URI 금지.**

1. **페이로드**: base64는 33% 인플레이션. `notebook.json`은 통째로 로드된다(mock=JS 청크에 번들,
   api=JSONB 행 + HTTP 본문). 40KB webp 한 장이 55KB 문자열이 되고, 난이도 3변형이 같은 그림을
   참조하면 파일 참조는 경로 3줄이지만 data URI는 165KB다.
2. **캐시·지연로드**: 파일은 HTTP 캐시 + `loading="lazy"`가 공짜로 붙는다. JSON 내부 base64는
   문서와 함께 매번 재전송되며 지연로드가 불가능하다.
3. **git diff**: `notebook.json`은 git dual-write 대상이고 시드 왕복 diff가 회귀 감지기다. base64
   블롭이 들어가면 diff가 읽을 수 없게 되고, 그림을 재렌더할 때마다 저장소 히스토리가 부풀어
   오른다.
4. **선례가 이미 있다**: `type:"frames"` viz가 `visualizations/frames/{viz_id}/{state_id}.webp`
   파일로 저장되고 `sync-viz-assets.py`가 `frontend/public/`으로 복사한다(§6.1). 같은 기계장치를
   `outputs/`에 그대로 재사용한다 — 새 인프라 0.
5. **"외부 요청 0" 규율과 충돌하지 않는다**(과제가 제기한 논점). 그 규율은 **샌드박스 iframe에
   들어가는 viz 자산**이 대상이다 — `allow-same-origin` 없이 실행되는 신뢰 경계 밖 문서가 네트워크를
   건드리면 안 된다는 뜻이지, 우리 오리진의 정적 자산을 금지하는 것이 아니다. 셀 출력 이미지는
   부모 DOM의 `<img>`이며 **동일 오리진 1st-party 요청**이다. 덧붙여 frames viz 이미지도 이미
   부모 React(`<img>`)가 그리고 있어, 이 계약은 새 예외를 만드는 것이 아니라 **기존과 같은 범주**다.

**해석 규칙(D10)**: `src`/`source`는 레슨의 `outputs/`를 기준으로 한 상대 경로다. base URL은
문서에 싣지 않고 `lessonId`에서 파생한다.

```
outputsBase(lessonId="ml.problem-design") = "/content/ml/problem-design/outputs"
```

MVP는 **mock/api 모드 모두** 이 Next.js `public/` 경로를 쓴다. 근거: 이미지는 git 커밋된 저작
산출물이고 `outputs`는 인라인 편집기에서 **잠금 필드**(§7.2)라, DB를 거쳐 서빙할 이유가 없다.
백엔드 `GET /lessons/{key}/outputs/{path}` 라우트는 **P-Gate로 유예**한다(편집기에서 이미지를
업로드하게 되는 시점에 필요해진다).

**경로 안전**: `src`/`source`는 `^[A-Za-z0-9][A-Za-z0-9._/-]*$` + `..` 미포함 + 확장자
`.webp|.png`(`src`) / `.py`(`source`). 게이트가 단언한다(§6.1 D-2).

---

## 5. 재현성 계약 (D5·D6)

### 5.1 규율

- 모든 `image` 출력은 그것을 만든 **재현 소스 `.py`를 함께 커밋**한다(`source` 필수).
- 하나의 소스가 한 셀의 이미지 전부를 쓴다(`outputs/src/{cell_id}.py`). 스크립트는 자신이 쓸
  경로를 `outputs/` 기준으로 명시해 기록한다.
- **재실행 시 동일 산출**이 나와야 한다. 강제 조건:
  - `matplotlib.use("Agg")` — 백엔드 고정.
  - 난수는 명시 시드(`np.random.seed(0)` / `torch.manual_seed(0)`). `time`/`datetime.now`/무시드
    `random` 사용 금지.
  - `figsize`·`dpi`를 상수로 고정한다(`savefig(..., dpi=200)`). ⇒ 픽셀 크기가 결정론이 되고
    선언한 `width`/`height`와 단언 가능해진다.
  - `bbox_inches="tight"`는 폰트 메트릭에 따라 크기가 흔들리므로 **쓰지 않는다**. 여백은
    `subplots_adjust`/`tight_layout()`으로 고정한다.
  - `facecolor="white"` 명시(§5.2).
- 게이트가 단언하는 것은 **"소스가 실재한다 + 선언 크기가 실제 파일과 일치한다"**이다.
  바이트 동일성은 matplotlib 버전에 종속돼 CI에서 단언할 수 없으므로 **규율이지 게이트가 아니다**
  — 이 한계를 명시적으로 기록한다.

### 5.2 판단: 왜 토큰화 SVG(경로 C)가 아니라 matplotlib 실제 래스터인가

과제가 "이 판단이 맞는지 직접 검토하라"고 요구한 지점이다. **결론: 래스터가 맞다.** 다만 무조건이
아니라 아래 근거와 보정 조건이 붙는다.

**래스터를 택하는 근거**

1. **약속의 충실성.** 셀의 `full_solution`에 `plt.show()`가 **화면에 그대로 보인다**. 학습자의
   기대는 "이 코드를 주피터에서 돌리면 이게 나온다"이다. 사이트 테마에 따라 색이 바뀌는 SVG는
   그 학습자의 주피터가 만들 그림이 **아니다**.
2. **토큰 치환이 여기서는 거짓말이 된다.** `mplsvg.py`는 matplotlib 기본 팔레트를 브랜드 토큰으로
   재작성한다. viz는 코드를 보여주지 않으므로 무해하지만, 셀 출력은 **코드가 바로 옆에 있다** —
   `color='tab:orange'`라 쓰인 코드 옆에 coral 막대가 있으면 콘텐츠가 학습자를 속인 것이다.
   이것이 viz(교육적 삽화)와 셀 출력(실행 결과의 재현)의 **직무 차이**다.
3. **SVG화가 원리적으로 무의미한 출력이 있다.** 실제 첫 전환 대상인 `cell-sample-plot`은
   `imshow`로 CIFAR 이미지를 그린다 — 픽셀 데이터다. 토큰 SVG로 감싸도 내부는 래스터이고,
   벡터·텍스트 접근성·diff 가능성이라는 경로 C의 이득이 하나도 발생하지 않는다.
4. **비용/이득**: 경로 C는 `viz-math` 선언·`mathcheck.py` sympy 교차검증·상태 버튼 `aria-pressed`·
   CSP 규격을 함께 요구한다. 셀 출력은 상태도 상호작용도 수학 주장도 없다. 그 장치를 끌어오면
   비용만 남는다.

**래스터가 잃는 것과 보정(계약 요구사항으로 승격)**

| 잃는 것 | 보정 |
|---|---|
| 텍스트 접근성 | `alt` **필수**(빈 문자열 반려). `static_output`의 기존 서술 문장이 그대로 `alt`가 된다 — 그래서 cv 픽스처의 `"[matplotlib figure] 2×5 격자: …"` 문장이 **버려지지 않고 재사용**된다 |
| 테마 반응 | **반전하지 않는다.** `facecolor="white"` 고정으로 굽고, 다크 테마에서는 그림을 반전하는 대신 Paper & Ink 프레임(헤어라인 + 흰 매트)을 두른다. 실제 주피터 다크 테마의 동작과 같고, 무엇보다 "학습자의 주피터가 만들 그림"이라는 약속을 지킨다 |
| 해상도 | `dpi=200`(2×)으로 굽고 CSS로 논리 크기 표시 |
| 용량 | `.webp` 1순위(`.png`은 투명·무손실이 필요할 때만) |

**남는 반론(기록)**: 다크 모드에서 흰 그림은 눈부심이 있다. 대안은 다크 변형을 한 장 더 굽는
것(`src_dark`)인데, 저작 비용 2배 + 재현 소스 분기 + 게이트 단언 2배에 비해 이득이 작다고 판단해
**이번 슬라이스에서 채택하지 않는다**. 필요가 실측되면 `image`에 optional `src_dark`를 additive로
더하면 되고, 그때도 이 계약을 깨지 않는다.

---

## 6. 검증 계약 (D9)

### 6.1 계층 A — `validate_notebook`(API, 구조 단언만)

`backend/app/domains/curriculum/service.py::_validate_variant`에 추가. **파일시스템을 만지지 않는다.**

| # | 단언 | 위반 메시지 예 |
|---|---|---|
| V17 | `outputs`가 있으면 **비어있지 않은 배열** | `…outputs: 비어있지 않은 배열이어야 함(출력 없는 셀은 필드 자체를 생략)` |
| V18 | 각 원소는 객체이고 `type ∈ {stream, table, image, error}` | `…outputs[0].type: stream\|table\|image\|error 중 하나여야 함` |
| V19 | `stream`/`error`: `text`가 비어있지 않은 문자열. `error`의 `ename`/`evalue`는 있으면 문자열 | `…outputs[1].text: 비어있지 않은 문자열 필수` |
| V20 | `table`: `columns`가 1개 이상의 문자열 배열 · `rows`가 배열 · **모든 행 길이 == columns 길이**(직사각) · 셀 값은 `string\|number\|boolean\|null` | `…outputs[0].rows[3]: 열 수 불일치(4 != 3)` |
| V21 | `table` 선택 필드: `index`(있으면 길이 == rows 길이) · `dtypes`(있으면 길이 == columns 길이) · `caption` 문자열 · `truncated.rows_total` 음이 아닌 정수 | `…outputs[0].index: rows와 길이가 같아야 함` |
| V22 | `image`: `src`·`source`가 경로 형식(`^[A-Za-z0-9][A-Za-z0-9._/-]*$`, `..` 미포함) · `src` 확장자 `.webp\|.png` · `source` 확장자 `.py` | `…outputs[0].src: 상대 경로 형식 위반(상위 경로 참조 금지)` |
| V23 | `image`: `alt`가 비어있지 않은 문자열 · `width`·`height`가 양의 정수 | `…outputs[0].alt: 비어있지 않은 문자열 필수(접근성)` |
| V24 | `outputs`가 있어도 `static_output`은 여전히 문자열 필수(기존 단언 유지, **완화 금지**) | 기존 메시지 |

> **주의**: `outputs`는 `_LOCKED_VARIANT_FIELDS`에 **반드시** 추가해야 한다(§7.2). 빠뜨리면
> 인라인 편집기가 이미지 경로·표 데이터를 조용히 덮어쓸 수 있는 무가드 경로가 생긴다 —
> 잠금 가드가 존재하는 이유가 정확히 이 부류다.

### 6.2 계층 B — 발행 게이트(`docs/content-schema.md` §8 확장)

기존 단언 8을 대체하지 않고 **8-1로 additive 추가**한다.

> **8-1. `outputs` 자산·재현 정합(존재 시)**: 각 `image` 원소에 대해 —
> `outputs/{src}` 파일이 실재하고 확장자가 `.webp|.png` · 선언 `width`/`height`가 **실제 이미지
> 픽셀 크기와 일치** · `outputs/{source}` 재현 소스 파일이 실재하고 확장자가 `.py` ·
> 재현 소스가 `matplotlib.use("Agg")`를 선언하고 무시드 난수(`random.`/`np.random.` 시드 없이)·
> `datetime.now`/`time.time`을 쓰지 않음. 각 `table` 원소는 계층 A 단언을 그대로 재실행.
> **`outputs/` 트리 전체에 `.gif` 존재 시 반려**(단언 15의 GIF 금지를 `outputs/`로 확장).
> `outputs` 부재는 통과(선택 필드).

계층을 나누는 이유: 편집 API가 개발자 워킹트리의 바이너리 유무 때문에 422를 뱉으면 안 되고,
반대로 발행이 깨진 `<img>`를 학습자에게 내보내면 안 된다. 두 요구는 같은 지점에서 만족될 수 없다.

### 6.3 레거시 문자열 휴리스틱 교정 (같은 슬라이스에서 함께)

`classifyOutput`(TS) / `classify_output`(Py)은 **`outputs` 부재 경로에만** 남는다. 두 가지를 고친다.

1. **`chart` 분기 삭제.** 저작 가능 enum에서 빠졌고, 그 분기의 유일한 효과는 placeholder 문장에
   "출력 (차트)" 라벨을 잘못 붙이는 것이다. 삭제하면 해당 6변형은 `stream`으로 떨어져 **정직한**
   평문 렌더가 되고, 이미지 전환의 대상으로 남는다.
2. **`error` 오탐 차단.** 부분문자열 `"error"` 매칭을 폐기하고 다음으로 좁힌다.
   ```
   error ⟸ intentional_error == true
         ∨ "Traceback (most recent call last)" 포함
         ∨ 어떤 줄이 ^\s*[A-Za-z_][A-Za-z0-9_]*(Error|Exception|Warning): 에 매칭
   ```
   ⇒ 오탐 **38건**(§0)이 정상 `stream`으로 복귀한다. `intentional_error=true` 셀은 영향 없고,
   셋째 절에 정당하게 걸리는 **9건은 `error`로 남는다**(정탐 — §0의 정정 이력).

`OutputType`은 `"stream" | "table" | "image" | "error"`가 된다(`chart` 제거). 이는 **FE/Engine 내부
타입**이며 콘텐츠 스키마 필드가 아니므로 콘텐츠 파일에 영향이 없다.

---

## 7. 경계면 — 누가 무엇을 하는가

### 7.1 직렬화 shape (실제 문자열)

**A. `GET /lessons/{key}/notebook` — 변형 1개 (typed output 있는 셀)**

```jsonc
{
  "full_solution": "import matplotlib.pyplot as plt\n…plt.show()",
  "slots": [{ "id": "s1", "answer": "plt.show()" }],
  "block_split": { "blocks": ["plt.show()"] },
  "static_output": "[matplotlib figure] 2×5 격자: CIFAR-10 샘플 10장…",
  "outputs": [
    { "type": "image",
      "src": "cell-sample-plot/pytorch-1.webp",
      "alt": "CIFAR-10 샘플 2×5 격자. 각 이미지 위에 클래스 이름.",
      "width": 2000, "height": 800,
      "source": "src/cell-sample-plot.py" }
  ],
  "reveal_on_complete": false
}
```

**키 순서(git dual-write 정준)**: `full_solution → slots → block_split → distractors? →
static_output → outputs? → reveal_on_complete → hints?`.
`outputs`는 `static_output` **직후**(의미상 형제), `reveal_on_complete` **직전**.

**B. 레거시 변형(1037개 전부)** — 바이트 불변, `outputs` 키 없음:

```jsonc
{
  "full_solution": "…", "slots": [...], "block_split": {...},
  "static_output": "49999 3000\n50000 0\n72000 0\n",
  "reveal_on_complete": false
}
```

**C. `POST /notebooks/{id}/cells/{cid}/validate` 200 (api-spec §3 확장)**

```jsonc
{
  "cell_id": "cell-sample-plot",
  "difficulty": "medium",
  "stack": "pytorch",
  "correct": true,
  "slot_results": [{ "slot_id": "s1", "placed": "plt.show()", "correct": true }],
  "outputs": [
    { "type": "image", "src": "cell-sample-plot/pytorch-1.webp",
      "alt": "CIFAR-10 샘플 2×5 격자…", "width": 2000, "height": 800,
      "source": "src/cell-sample-plot.py" }
  ],
  "reveal_on_complete": true,
  "meta": { "deterministic": true, "llm_cost_usd": 0 }
}
```

레거시 변형이면 `outputs`는 지금과 동일하게 `[{"type":"stream","text":"…"}]`.
**`outputs`는 `correct == true`일 때만 비어있지 않다**(기존 규칙 불변).

### 7.2 backend (`backend-engineer`)

1. **alembic 마이그레이션(신규 리비전)**: `cell_variants` + `outputs JSONB NULL`. 기본값 없음,
   백필 없음. 다운그레이드는 컬럼 드롭.
2. **`models.py`**: `outputs: Mapped[Any | None] = mapped_column(JSONB)`.
3. **`writer.py::_upsert_impl`**: `v_values`에 `outputs=var.get("outputs")` 추가
   (`distractors`와 동일 — `.get()`이라 레거시는 `None`).
4. **`service.py::variant_to_dict`**: `static_output` 다음에
   `if variant.outputs is not None: d["outputs"] = variant.outputs` — **값 있을 때만 키 방출**
   (시드 왕복 deep-diff==0 보존의 핵심).
5. **`service.py::_LOCKED_VARIANT_FIELDS`**: `"outputs"` 추가. ⚠ 이걸 빠뜨리면 인라인 편집기가
   이미지·표 데이터를 무가드로 수정할 수 있다.
6. **`service.py::_validate_variant`**: §6.1 V17~V24 구현.
7. **회귀 증거**: `python3 backend/scripts/seed.py` 왕복 `deep_diff == 0`(1037 변형 무변화) +
   backend pytest 전량 통과 + 라이브 `GET /lessons/cv.image-classifier-cnn/notebook` 응답에
   `outputs` 키가 **없음** 확인(레거시 무영향).

### 7.3 engine (`ai-compiler-engineer`)

1. **`schemas.py`**: `OutputType = Literal["stream","table","image","error"]`(`chart` 제거).
   `VerifyOutput`을 판별 유니온으로 확대(`StreamOutput|TableOutput|ImageOutput|ErrorOutput`).
   `CellVariant`에 `outputs: list[CellOutputItem] | None = None`.
2. **`matcher.py`**: `resolve_outputs(variant, intentional_error)` 도입 — §3의 3-분기 그대로.
   `classify_output`은 §6.3대로 교정(chart 삭제 + error 좁히기).
3. **`tests/test_fixture_variants.py:77`**: `outputs[0]["text"] == variant["static_output"]` 단언은
   typed 변형에서 성립하지 않는다 → `variant.get("outputs")`가 없을 때만 단언하도록 분기.
4. **회귀 증거**: engine pytest + 픽스처 전량 교차 검증에서 —
   `chart`·`table` 소멸 · `error` **113 → 75**(오탐 38 해소, 정탐 9 잔존) · `stream` 913 → 962
   (`implementations[]` 1037 기준). `archived_implementations[]` 포함 1061 기준은
   `stream` 931 → 983 · `error` 116 → 78. **[정정 2026-07-29 — 엔진 실측 교차검증]**

### 7.4 frontend (`frontend-engineer`)

1. **`lib/types.ts`**: §8 타입 추가. `CellVariant.outputs?: CellOutputItem[]`.
   `OutputType`에서 `chart` 제거, `image` 추가.
2. **`lib/verify.ts`**: `classifyOutput` 교정(§6.3) + `resolveOutputs(variant, intentionalError)`
   **신규 export** — 이것이 하위호환 seam의 단일 지점이다.
3. **`lib/outputs.ts`(신규, 또는 `lib/paths.ts`)**: `outputsBase(lessonId)` — `"ml.problem-design"`
   → `"/content/ml/problem-design/outputs"`.
4. **`components/notebook/CellOutput.tsx`**: 시그니처를 `output: string` → `items:
   CellOutputItem[]`로 확대. 타입별 렌더:
   - `stream` — 현재 `<pre>` 그대로(변화 없음).
   - `error` — 현재 err 프레임 그대로.
   - `table` — 진짜 `<table>`. 헤어라인 구분선, 숫자 열 우측 정렬(값 타입으로 판정), 모노스페이스
     숫자, `index` 있으면 좌측 인덱스 열(회색), `dtypes`/`caption`은 표 아래 12px 회색 줄,
     `truncated`는 마지막 행에 생략 표시. **가로 스크롤은 표 자신의 `overflow-x:auto` 안에서**
     (본문이 가로로 밀리면 안 된다).
   - `image` — `<img src={outputsBase(lessonId)+"/"+src} alt={alt} width height loading="lazy">`.
     `width`/`height` 속성으로 레이아웃 박스 예약(CLS 0). 흰 매트 + 헤어라인 프레임(§5.2).
   - 세 variant(`attached`/`standalone`/`jupyter`)의 시각 언어는 유지.
5. **`components/notebook/OutputPanel.tsx`**: "출력 있음" 판정을 `items.length > 0`으로 교체.
   **공개 전에는 `items`를 자식에 넘기지 않는다** — `<img>`가 DOM에 나가면 안 된다(D7).
   (주: 기밀 경계가 아니다. `full_solution`이 이미 클라이언트에 있다. 렌더 게이트일 뿐이다.)
6. **`StudyView.tsx` / `CodeIllustration.tsx`**: `resolveOutputs` 경유로 전환.
   `CodeIllustration`은 `ConceptCodeIllustration.static_output`(문자열)만 가지므로
   `resolveOutputs`의 레거시 분기를 그대로 탄다 — **개념 본문 스키마는 건드리지 않는다**.
7. **`BlockCell.tsx`**: `OutputPanel`에 `variant`와 `lessonId`를 넘기도록 prop 조정.
8. **회귀 증거**: `tsc` 통과 · 레슨 3종(ml.problem-design / cv.image-classifier-cnn /
   programming.data-validation-eda) 렌더 스냅샷에서 레거시 출력 시각 변화 0(§6.3 교정분 49변형 제외).

### 7.5 자산 동기화 (`scripts/`)

`scripts/sync-viz-assets.py`에 **`outputs/` 복사 분기 추가**(별도 스크립트를 만들지 않는다 —
frames 복사와 동일 로직·동일 멱등 규약).

```
_workspace/content/{track}/{slug}/outputs/**  (src/ 제외)
  → frontend/public/content/{track}/{slug}/outputs/**
```
- 대상 디렉토리는 복사 전 선삭제(stale 정리, frames와 동일).
- `src/*.py`는 런타임 불필요 → 제외.
- 현재 `outputs/`를 가진 레슨이 0개이므로 이 변경의 즉시 영향은 없다(멱등 no-op).

---

## 8. 공유 타입 (`frontend/src/lib/types.ts`가 가져갈 형태)

```ts
/* ---------- 셀 출력(typed) — content-schema §4.5 / contracts/notebook-cell-outputs.md ---------- */

export type OutputType = "stream" | "table" | "image" | "error";

/** 표 셀 값 — JSON 원시형만(중첩 객체 금지) */
export type TableCellValue = string | number | boolean | null;

export interface StreamOutput {
  type: "stream";
  text: string;
}

export interface ErrorOutput {
  type: "error";
  text: string;
  /** 예: "ValueError" */
  ename?: string;
  evalue?: string;
}

export interface TableOutput {
  type: "table";
  columns: string[];
  /** 각 행의 길이 == columns.length (게이트 V20) */
  rows: TableCellValue[][];
  /** pandas 인덱스 라벨 — 있으면 좌측 인덱스 열 렌더. 길이 == rows.length */
  index?: string[];
  /** 열별 dtype — 표 하단 메타 줄. 길이 == columns.length */
  dtypes?: string[];
  /** 표 아래 회색 메타 줄(예: "3 rows × 3 columns") */
  caption?: string;
  /** 생략된 행 표시(예: "… 995 rows") */
  truncated?: { rows_total: number; cols_total?: number };
}

/**
 * 저작 시점에 확정된 정적 그림(matplotlib 실제 렌더의 래스터).
 * `src`·`source`는 레슨 `outputs/` 기준 상대 경로 — base는 lessonId에서 파생한다
 * (`outputsBase(lessonId)`). 문서에 base URL을 싣지 않는다(시드 왕복 보존).
 */
export interface ImageOutput {
  type: "image";
  /** 예: "cell-sample-plot/pytorch-1.webp" (.webp | .png) */
  src: string;
  /** 접근성 필수 — 빈 문자열 반려. 레거시 static_output 서술문이 여기로 승계된다. */
  alt: string;
  /** 내재 픽셀 — <img width height>로 레이아웃 박스 예약(CLS 0) */
  width: number;
  height: number;
  /** 재현 소스 — 예: "src/cell-sample-plot.py" (커밋 필수) */
  source: string;
  caption?: string;
}

export type CellOutputItem = StreamOutput | TableOutput | ImageOutput | ErrorOutput;
```

`CellVariant` **additive 확장**(기존 필드 전부 불변):

```ts
export interface CellVariant {
  full_solution: string;
  slots: Slot[];
  block_split: BlockSplit;
  distractors?: string[];        // medium only
  static_output: string;         // 불변 — 항상 필수(평문 표현·폴백·alt 소스)
  /** [additive 2026-07-29] 구조화 출력. 존재하면 렌더 정본, 부재면 static_output 폴백. */
  outputs?: CellOutputItem[];
  reveal_on_complete: boolean;
  hints?: string[];
}
```

검증 응답:

```ts
export interface BlockVerifyResponse {
  cell_id: string;
  difficulty: Difficulty;
  stack: Stack;
  correct: boolean;
  slot_results: SlotResult[];
  /** correct일 때만 비어있지 않음. 레거시 변형이면 [{type:"stream"|"table"|"error", text}] */
  outputs: CellOutputItem[];
  reveal_on_complete: boolean;
  meta: { deterministic: true; llm_cost_usd: 0 };
}
```

> `VerifyOutput{type,text}`는 **`StreamOutput`/`ErrorOutput`으로 흡수**된다(구조 동형).
> 기존 소비자는 `type==="stream"` 원소에서 `.text`를 그대로 읽을 수 있다.

정규화 함수(FE 정본, engine이 포팅):

```ts
export function resolveOutputs(
  variant: CellVariant,
  intentionalError: boolean
): CellOutputItem[] {
  if (variant.outputs && variant.outputs.length > 0) return variant.outputs;
  const t = variant.static_output;
  if (!t.trim()) return [];
  const type = classifyOutput(t, intentionalError); // "stream" | "table" | "error"
  return [{ type, text: t } as StreamOutput | ErrorOutput];
}
```

> ⚠ 레거시 분기가 `table`로 판정되는 5변형은 `{type:"table", text}` — **구조화 `TableOutput`이
> 아니다**. 렌더러는 `columns`가 없는 `table` 원소를 `<pre>` 폴백으로 그린다(오늘과 동일).
> 진짜 표로 만들려면 그 5변형을 `outputs`로 전환해야 하며, 이는 콘텐츠 저작 작업이다.
> **타입 안전을 위해** 레거시 분기의 반환 타입은 `stream|error`로 좁히고, 파이프 표 휴리스틱은
> `stream`으로 흡수하는 편이 낫다 — 아래를 채택한다:
> `classifyOutput` 반환을 `"stream" | "error"`로 축소하고 `table` 판정은 폐기한다. 오늘 `table`로
> 라벨되던 5변형은 `stream`(= `<pre>`, "출력 (stdout)")이 되며 **시각적 결과는 동일**하다
> (오늘도 `<pre>`였다). 라벨만 정직해진다.

---

## 9. 갈렸던 판단과 채택 근거

| 쟁점 | 대안 | 채택 | 근거 |
|---|---|---|---|
| `static_output` 다형화 | `string \| CellOutputItem[]` | **거부** | DB `Text` 컬럼·`isinstance(str)` 단언·1037개 값·P-Gate 골든 비교 기준을 전부 깬다. "한 글자도 안 고친다"와 양립 불가 |
| `outputs` 필수화 | 전 변형에 `outputs` 강제 | **거부** | 1032개 변형을 기계 변환해야 하고, 평문이 정답인 stream 출력에 구조를 씌우는 것은 순이득 0 |
| 이미지 소재 | data URI | **거부** | §4의 근거 5개(페이로드·캐시·git diff·선례·오리진 해석) |
| 이미지 형식 | 토큰화 SVG(경로 C) | **거부** | §5.2 — 코드가 옆에 있어 팔레트 치환이 거짓말이 되고, `imshow` 계열은 SVG화 이득이 0 |
| 다크 변형 이미지 | `src_dark` 병행 | **유예** | 저작 2배 비용 대비 이득 미검증. additive로 나중에 붙일 수 있어 계약이 막지 않는다 |
| `is_illustrative` | 3차 개정 예약대로 도입 | **유예** | MVP는 전 출력이 저작 산출물이라 셀별로 값이 갈리지 않는다(정보량 0). P-Gate에서 부활 |
| `chart` 타입 | enum에 존치 | **제거** | 저작 불가 타입이고, 유일한 효과가 placeholder 문장에 잘못된 라벨을 붙이는 것 |
| 표 판정 휴리스틱 | 파이프 표 파싱 유지 | **폐기** | 렌더가 어차피 `<pre>`라 라벨만 틀렸다. 진짜 표는 구조화 `outputs`로만 |
| 이미지 서빙 | 백엔드 `GET /lessons/{key}/outputs/{path}` | **P-Gate 유예** | 이미지는 git 커밋 자산이고 `outputs`는 편집기 잠금 필드라 DB 경유 이유가 없다. 편집기 업로드가 생기는 시점에 필요 |
| base URL 전달 | `Notebook.outputsBaseUrl` 필드 | **거부** | 문서에 필드를 더하면 시드 왕복 deep-diff가 깨진다. `lessonId`에서 파생 |
| 오탐 38 교정 | 별도 슬라이스로 분리 | **동반 처리** | 같은 함수·같은 계열 버그. 분리하면 typed output 도입 후에도 레거시 경로에 그대로 남는다 |
| 정탐 9건(예외 출력 + `intentional_error:false`) | 규칙을 더 좁혀 `stream`으로 보냄 | **규칙 유지·콘텐츠 후속** | 출력이 진짜 예외인데 플래그가 false인 것이 실제 불일치다. 규칙을 데이터에 맞추면 진짜 에러 셀을 놓친다 → §11 |

---

## 10. docs/content-schema.md §4.5 — **반영 완료 (리더 승인 2026-07-29)**

> **상태: 반영됨.** 리더가 §4.5 본문 삽입과 §8 단언 8-1 신설을 승인해 정본에 착지했다.
> 유예 3건(`is_illustrative` · `src_dark` · 백엔드 이미지 서빙 라우트)과 부수 발견 2건 교정
> (`error` 오탐 38 · `chart`/`table` 분기 폐기)도 함께 승인됐다.

### 10.1 반영 결과

| 대상 | 변경 |
|---|---|
| `docs/content-schema.md` §4.5 | **신설** — `outputs[]` 4종 규격·필수/선택 표·`outputs/` 레이아웃·이미지 파일 참조(data URI 금지)·재현성 규율·viz(§6)와의 구분·유예 2건 |
| `docs/content-schema.md` §8 단언 8 | 문구 보강 — "**`outputs`가 있어도 완화되지 않는다**" |
| `docs/content-schema.md` §8 단언 **8-1** | **신설** — 구조/자산·재현 2계층 단언 + `outputs/` GIF 금지 확장 |
| `docs/content-schema.md` 3차 개정 각주 ⑦ | §4.5 확정 표기 + `is_illustrative` 유예 사유 병기(각주와 본문의 불일치 해소) |
| `curriculum-authoring/SKILL.md` | §2a 셀 모델·§3 STATIC 규칙·**§5.1 신설**(typed output 저작 규약)·§7 파일 레이아웃(`outputs/`) |
| `content-pipeline/references/quality-gates.md` | 단계 2 단언에 8-1 전문 + 2계층 검증 사유 |
| `learner-web-frontend/SKILL.md` | 출력 표시 규약 전면 개정(`resolveOutputs` seam·타입별 실제 렌더·경로 파생·reveal 게이트·`chart` 폐기·`error` 판정 축소) |

`python3 scripts/sync-agent-harness.py --sync` → `--check` **PASS**
(Codex agents 7 · shared skills 26 files · AGENTS.md 4421B · CLAUDE.md 4251B, exit 0).
`.claude/skills/` ↔ `.agents/skills/` 3파일 `diff -q` 동일 확인.

### 10.2 삽입 원문 (반영본 아카이브 — 정본은 `docs/content-schema.md` §4.5)

```markdown
### 4.5 출력 규격 — typed output `outputs[]` [신설 2026-07-29, additive]

`static_output`(문자열, **항상 필수**)은 출력의 **평문 표현**이다. 표·그림처럼 평문으로 표현할 수
없는 출력은 형제 필드 `outputs[]`(선택)에 구조화해 저작한다. **`outputs`가 있으면 렌더 정본**이고
`static_output`은 폴백·대체텍스트·검색 텍스트로 남는다. `outputs`가 없으면 기존 동작과 완전히
동일하다(하위호환 하드 요구 — 기존 저작분은 수정 대상이 아니다).

원소 타입은 `stream | table | image | error` 4종이며 배열 순서 = 렌더 순서(주피터와 동일하게 한
셀이 출력 여러 개를 낼 수 있다). 필드 규격·필수 여부는
`_workspace/contracts/notebook-cell-outputs.md` §2.2가 정본이다.

**이미지 자산**은 레슨 `outputs/` 하위 **파일**이다(data URI 금지 — 페이로드·캐시·git diff).
`src`·`source`는 `outputs/` 기준 상대 경로이며 base URL은 문서에 싣지 않는다.

    {lesson}/outputs/{cell_id}/{stack}-{n}.webp    # 이미지(.webp 1순위, .png 허용)
    {lesson}/outputs/src/{cell_id}.py              # 재현 소스 — 커밋 필수

**재현성**: 모든 `image` 출력은 그것을 만든 `.py`를 함께 커밋하고 `source`로 선언한다. 재실행 시
동일 산출이 나오도록 `matplotlib.use("Agg")` · 명시 시드 · `figsize`/`dpi` 상수 고정 ·
`bbox_inches="tight"` 금지 · `facecolor="white"` 고정을 지킨다. 게이트는 "소스 실재 + 선언 크기와
실제 파일 일치"까지 단언한다(바이트 동일성은 matplotlib 버전 종속이라 단언하지 않는다).

**시각자료(§6)와의 구분**: viz는 교육적 삽화이므로 토큰화 SVG(경로 C)로 테마에 반응한다. 셀 출력은
**학습자가 주피터에서 볼 그림의 재현**이므로 matplotlib이 실제로 그린 래스터를 그대로 쓴다 —
코드가 화면에 같이 있어 팔레트를 브랜드 토큰으로 치환하면 콘텐츠가 학습자를 속이게 된다.
다크 테마에서도 반전하지 않고 흰 그림에 프레임을 두른다(실제 주피터 다크 테마와 동일).

`reveal_on_complete` 시맨틱은 불변이다. "출력 있음" 판정만 `outputs[] 비어있지 않음 ∨
static_output 비어있지 않음`으로 확장되며, 공개 전에는 이미지를 DOM에 렌더하지 않는다.

> **[유예] `is_illustrative`**: 3차 개정이 예약했으나 이번 슬라이스에서는 도입하지 않는다.
> MVP는 실행 계층이 전면 STATIC이라 전 출력이 저작 산출물이므로 셀별로 값이 갈리지 않는다.
> REAL 실행 셀과 저작 셀이 공존하는 P-Gate에서 부활시킨다.
```

그리고 §8에 단언 **8-1**을 추가한다(§6.2 원문 그대로).

---

## 11. 후속 항목 (이번 슬라이스 범위 밖 — 별도 착수)

| # | 항목 | 범위 | 근거 |
|---|---|---|---|
| F-1 | **`intentional_error` 플래그 정정 3셀** — `programming/dev-env-and-git#nb-http-4`, `programming/numpy-tensor-sense#nb-s4-error`, `programming/numpy-tensor-sense#nb-s4-msefn`. `static_output` 첫 줄이 진짜 예외 메시지(`KeyError:` / `ValueError:` / `AssertionError:`)인데 `intentional_error=false`다 | **콘텐츠 저작**(programming 트랙) | 규칙(§6.3)이 아니라 데이터가 어긋난 사례다. 규칙을 데이터에 맞춰 더 좁히면 진짜 에러 셀을 놓친다. 렌더 결과는 지금도 `error`로 **정확**하므로 사용자 영향 0 — 플래그와 출력의 의미 정합만 남은 문제다 |
| F-2 | **표·그림 typed output 전환** — `cell-sample-plot`(6변형, image) + 표 5변형(table) | **콘텐츠 저작** | 계약이 그릇을 만들 뿐, 실제 전환은 저작 작업이다(§3 "마이그레이션은 이 계약의 범위가 아니다"). 나머지 913 stream 변형은 전환하지 않는다 |
| F-3 | **백엔드 이미지 서빙 라우트** `GET /lessons/{key}/outputs/{path}` | P-Gate | 편집기에서 이미지를 업로드하게 되는 시점에 필요해진다(§4) |
| F-4 | **`is_illustrative` 부활** | P-Gate | REAL 실행 셀과 저작 셀이 공존할 때 비로소 셀별로 값이 갈린다(§2.3) |
| F-5 | **다크 변형 `src_dark`** | 미정(필요 실측 시) | 저작 2배 비용 대비 이득 미검증. additive라 계약이 막지 않는다(§5.2) |

> F-1·F-2는 `curriculum-author`/`content-reviewer` 큐, F-3~F-5는 P-Gate 백로그.
