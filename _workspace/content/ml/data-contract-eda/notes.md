# 저작 노트 — ml.data-contract-eda (2장 데이터 계약과 EDA)

정본 자료: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/02_데이터_계약과_EDA/` (읽기 전용).
ML 트랙 v2 단일 구성(`variants.easy` 1개)·훅 `어디에 쓰이나요?`·viz 전량 렌더 정책으로 저작. status=in_review.

**2026-07-30 카드뉴스 전환.** 절당 블록을 25~27 → 62~69로 잘게 쪼개고 설명을 개조식(`- **리드인** — 설명`)으로 바꿨습니다.
- 6개 절 훅에 글자 그대로 반복되던 상투구("현업에서는 이 개념이 … 출발점이 됩니다")를 삭제하고 절마다 다른 장면형 훅으로 교체했습니다. `어디에 쓰이나요?` 훅 자체는 6개 절 전부 유지됩니다.
- `TL;DR` 라벨을 6개 절 전부에서 없앴습니다(1장 정본에 없는 관례이고 3·4·5장도 0건이라 이 챕터만 형식이 달랐습니다). 고유 정보는 버리지 않고 각 절 오프닝 개조식 마무리 카드와 `한 줄 정리`로 흡수했으며, 절별 재정착 위치를 대조 확인했습니다 — `한 행 = 송장 속 상품 한 종류` 리터럴, "실패 건을 센다", 분포 질문의 `빈값` 포함 순서, label의 세 출처, "다운로드 가능·공개·익명화만으로는 상업 배포가 정당해지지 않는다", 취득 시각·label 버전·코드와 환경·기계 판독 manifest는 이 과정에서 접기·요약에만 있던 것이 본문으로 올라왔습니다.
- 이 챕터의 원래 결함이던 "왜 필요한지 없이 나열된 운영 체크리스트"를 해소했습니다 — 키 검증 4문항·schema 7항목·EDA 첫 출력 5항목·목적 제한 6문항·라이선스 7문항·dataset card 9항목·극단값 5문항·guideline 7항목·PII 축소 6항목·snapshot 7항목 전부에 "빠지면 무엇이 무너지는가" 인과 리드인을 붙였습니다.
- `쉽게 풀어보기 — <질문>` 접기 36개 신설(절당 6~7개, `default_open: false`, 깊이 1, 내부 46블록). 비유 → 구체 예 → 원문 용어 3단 구성이며 **접기를 열지 않고 본문만 읽어도 각 절 학습 목표에 도달**합니다(정의·규칙·판정 기준은 전부 펼친 면).
- `visual` 블록 34개는 문면 무변경(`viz`·`caption`·`body_md` 전량 보존). 5·6절 소제목과 '주경로와 심화' 인용 블록도 하류 인용 앵커이므로 문면 그대로 유지했습니다.

## 데이터 카드 (자료 provenance 표 인용 — 문서 확인일 2026-07-23)

자료 README의 provenance 표를 그대로 인용한다. **자료가 명시하듯, 원본 데이터 파일은 이 저작 단계에서 다운로드·재배포하지 않았고, 노트북 코드의 모든 행·점수·비용·식별자는 저작자가 만든 교육용 고정 fixture이며 실제 공개 데이터 행이나 실제 성능으로 주장하지 않는다.** 발행 전 실제 데이터 취득 스크립트·원본 checksum·추출 규칙은 별도 승인된 provenance manifest에서 확정해야 한다(자료 공통 실행 계약).

| 데이터 | 공식 출처 | 사용 절 | 라이선스 | 확인한 사실 |
|---|---|---|---|---|
| Online Retail II | UCI, DOI 10.24432/C5CG6D | 2.1, 2.6 | CC BY 4.0 | 영국 비점포 소매 거래 2009-12-01~2011-12-09, 거래선 단위 필드, 결측 존재 |
| Yellow Taxi Trip Records | NYC TLC 데이터 사전 | 2.2 | 공개(TLC) | 승·하차 시각·구역, 요금·결제 필드 공식 의미 |
| Bike Sharing | UCI, DOI 10.24432/C5W894 | 2.3 | CC BY 4.0 | 2011~2012 Capital Bikeshare 시간·일별 대여량, 날씨·계절 필드 |
| SMS Spam Collection | UCI, DOI 10.24432/C5CC84 | 2.4 | CC BY 4.0 | 여러 공개·연구 출처를 합친 ham/spam 라벨 SMS 5,574건 |
| Adult | UCI, DOI 10.24432/C5XW20 | 2.5 | CC BY 4.0 | 1994 Census 추출본, 소득 이진 타깃, 인구통계 필드·결측 존재 |

concept.json의 `citations`는 내부 전용(검수 근거) — 학습자 화면 미노출. 키(`UCI-online-retail-ii`·`NYC-TLC-yellow-taxi`·`UCI-bike-sharing`·`UCI-sms-spam`·`UCI-adult`·`CC-BY-4.0`)는 전역 서지 레지스트리 확정 시 정합 필요.

## 실측 재현 커맨드

- 실행기: `tools/viz/.venv/bin/python` (py3.13.3 / numpy 2.5.1 / pandas 3.0.3 / scikit-learn 1.9.0 / xgboost 3.3.0).
- 노트북 12셀 static_output: 각 `full_solution`을 위 인터프리터로 실행한 stdout을 **문자 단위 그대로** 채택했다(빌더가 exec→capture→저장). 셀은 자료 설계대로 각자 자기완결(연속 실행 아님).
- 시각자료 프레임(2.3의 5종): `visualizations/src/{viz}.py`를 위 인터프리터로 실행 → `visualizations/frames/{viz}/{state}.webp` (1280×720 고정, bbox 크롭 없음). 예: `python same-mean-distributions.py`.

## 자료 대비 보정 사항 (내용/출력 불변 — 블록 계약 경계 보정)

static_output은 12셀 모두 자료의 참고값과 **문자 단위 일치**(보정 0). 아래는 블록 계약(인라인 blocks==slot answers·앵커 유일·슬롯이 full_solution의 연속 부분문자열) 충족을 위한 **경계만 보정**이며 실행 결과는 불변이다.

1. **ml-02-01-line-to-invoice**: 자료 full_solution의 `invoices = ( … )` 여러 줄 괄호식을 **한 줄**로 정리했다(slot s2가 자료에서 한 줄 형태로 명세돼 연속 부분문자열이 되도록). groupby+agg 결과 동일.
2. **ml-02-01-key-and-join**: `key_duplicates = …` 다음의 빈 줄을 제거해 slot s2(key_duplicates + print 3줄)가 연속 부분문자열이 되게 했다. 출력 동일.
3. **ml-02-06-snapshot-checksum**: 자료의 `manifest = { … }` 여러 줄 dict를 **한 줄**로 정리했다(slot s2 연속화). payload는 `fixture_csv`에서만 나오므로 `bytes=53`·SHA-256 불변.
4. **ml-02-05-slice-report**: for-루프 본문 slot이므로 slot 답 텍스트가 원본 들여쓰기(4칸)를 포함하도록 경계를 whole-line으로 잡았다(첫 줄의 선행 들여쓰기는 템플릿, 다중 줄 블록의 내부 들여쓰기는 블록에 포함). 자료의 dedent 표기를 실제 소스 들여쓰기에 맞춘 것으로 코드 동일.

블록 경계 규칙(전 셀 공통): slot 답 = full_solution의 whole-line 구간(정확한 줄바꿈·들여쓰기 포함), `block_split.blocks == [slot answers]`, 순차 부분문자열 검증 통과. 빌더가 12셀 전부 자동 검증.

## static_output 실측 요지(자료값과 일치)

- 2.1: 송장 3행 집계표 / `many_to_one` 조인 3→3행·매출 보존 True.
- 2.2: `[1, <NA>, 2, <NA>]`·`[12.5, 18.0, nan, 9.75]` (pandas 3.0.3 Int64/float tolist 표기) / 정확중복 1·키충돌 `['E2']`.
- 2.3: `min=0 median=4.5 p90=33.3 max=144`·`mean=20.1 max/median=32.0` / weather value_counts + `rare(<2): ['rain', 'storm']`.
- 2.4: majority/unanimous 표 + `needs adjudication: 3` / `changed ids: ['M2', 'M4']`·`change rate: 0.50`.
- 2.5: restricted/audit_only/candidate_review 분리 / `Group-A … 0.50/0.50`, `Group-B … 0.25/0.50`.
- 2.6: `bytes: 53`·sha256 `a8fe…eab5` / 위상정렬 `raw_v1 -> clean_v1 -> labels_v2 -> features_v1 -> dataset_v3`·영향 4개.

## 시각자료 렌더 대장 (설계안 34 == 렌더 34)

절당 설계 수: 2.1=5, 2.2=5, 2.3=6, 2.4=6, 2.5=6, 2.6=6 → 합 34, 전량 렌더.

- **frames (matplotlib, 5종 — 통계 플롯, 프레임 내 한글 없음, 1280×720)**: `same-mean-distributions`(V2-11, 3상태 mean/median/p90) · `histogram-vs-ecdf`(V2-12, bins 5/10/20) · `category-long-tail`(V2-14, 희귀기준 1/5/10) · `time-circle`(V2-15, linear/circular) · `overall-vs-conditional`(V2-16, overall/by-season/by-workingday). 각 `src/*.py` 커밋.
- **interactive SVG (결정론 HTML, 29종 — 다이어그램/표 중심, 한글 라벨 허용)**: V2-1~5(2.1), V2-6~10(2.2), V2-13(2.3 outlier board), V2-17~22(2.4), V2-23~28(2.5), V2-29~34(2.6). 전부 자체완결(외부 http(s) 참조 0 — SVG 네임스페이스 URI `http://www.w3.org/2000/svg`만 존재, 네트워크 아님), `Math.random`/`Date`/`fetch`/`localStorage` 0, 상태 토글 버튼 + 접근성 표/목록 포함. index.json에 `sandbox`(allow-scripts·CSP) 선언.
- 표현 판단(§ml-track §6): 정적/상태-비교 통계 플롯은 frames, 조작-반응(상태 전환·클릭 펼침)·텍스트 라벨 중심 다이어그램은 결정론 SVG로 배치. 이 장에 연속 슬라이더형은 없다.
- 매핑: 노트북 각 셀 `output_visual_ref`와 concept `visual.viz`는 index.json의 id를 가리킨다(자료의 V2-N 태그 → 명명 id: V2-1=grain-ladder, V2-3=join-cardinality-explosion, V2-7=parsing-conveyor, V2-9=duplicate-fingerprints, V2-11=same-mean-distributions, V2-14=category-long-tail, V2-19=disagreement-matrix, V2-22=label-lineage-dag, V2-23=governance-sorter, V2-27=group-metric-unfold, V2-31=url-to-snapshot-checksum, V2-32=lineage-dag).

## 판단 지점 (사람 검수 인계)

1. **`reveal_on_complete: true` (12셀 전부)** — 태스크 스펙 "material value verbatim"에 따라 자료값(true)을 그대로 채택했다. ML 트랙 v2 헤더의 단일 구성 관례(`reveal_on_complete: false`)와 다르므로, 렌더/졸업바 정책과의 정합을 검수에서 확인 바람(자료 우선 판단).
2. **prerequisites** — curriculum.json은 `ml.problem-design`·`programming.data-validation-eda`를 명시하나, ml 트랙 콘텐츠가 아직 미저작이라 **실재 레슨만**(=`programming.data-validation-eda`)을 넣었다. ml 1장(problem-design) 저작 후 추가 권장.
3. **related_lessons** — `programming.pandas-explore`(실재) 1개. 자료 흐름상 프로그래밍 트랙 EDA와 강하게 연결된다.
4. **stack enum 매핑** — 자료의 결합 표기를 최상위 우선순위(sklearn>xgboost>pandas>numpy>python)로 단일화: `python+pandas`→`pandas`(8셀), `python+numpy`→`numpy`(1셀, tail-summary), `python`→`python`(2셀, checksum·lineage). role 전부 `practice`(자료값). 이 장은 정형 EDA라 sklearn/xgboost 미사용이 정상.
5. **frames 한글 금지 준수** — 5종 프레임의 텍스트 라벨은 ASCII/숫자/수식만(범주명 clear·storm 등 영문, 그룹명 Group-A/Group-B, 시즌 winter/…). 한글 설명은 전부 concept `visual.body_md`·alt로 이동.
6. **SVG 결정성** — 29종 전부 하드코딩 데이터·무작위/시각 의존 0. 다만 SVG 세부(픽셀 정렬·라벨 겹침)는 브라우저 렌더 육안 확인 권장. `outlier-investigation-board`는 CSS `color-mix` 사용(외부 자원 아님).
7. **수식 없음** — 데이터/EDA 장이라 수학 수식이 없어 flow에 `formula` 블록이 없다(수식 6단계 미해당). concept 코드 블록도 없음 — 코드 시연은 노트북 실습이 담당(각 절 실습 2개).
8. **의도적 에러 셀 없음** — 자료가 12셀 전부 `intentional_error: false`로 명세.

## 2026-07-24 v2 표준 개정

DESIGN.md v2(2026-07-24)에 맞춰 전면 개정했다: 인터랙티브 HTML 29종을 v2 스켈레톤(토큰 :root·영문 전용·step 버튼 2~4 상태·readout 카드·결정론 fixture)으로 전부 재작성하고, frames 5종(same-mean-distributions·histogram-vs-ecdf·category-long-tail·time-circle·overall-vs-conditional)을 v2 팔레트(#37352f 잉크·#2a6fdb primary·#e07b16 orange 등)로 재렌더했다. concept.json에는 2장 md의 '주경로와 심화' 콜아웃 2절(민감 속성·PII, dataset card·lineage)을 삽입하고 대응 소제목 7개에 '(심화)' 접두를 붙였다. index.json sandbox(allow-scripts, default-src 'none' CSP)는 기존 값 검증 완료. playwright pageerror 0·외부 요청 0·seed 게이트 통과. content_version 1→2.

## 2026-07-31 「코드로 이해하기」 전면 고도화 (notebook-authoring 7파트)

실습 보유 8개 절의 셀을 **하나의 문제를 걷는 그룹**으로 재구성했다. 코드 셀 12개는 id를 그대로 두고 주석·구조만 갱신했으며, markdown 셀 39개를 신설해 `binds_cells` 순서로 끼워 넣었다(렌더 순서는 `concept.json`의 `binds_cells` 배열이 정한다 — `SectionView.tsx:296`).

**파트 구성.** 상황 → 왜 이 접근 → 구조 → 코드 → (outputs) → 프롬프트·실수 → 하네스화. 각 절의 「왜 이 접근」은 **버린 대안 2개를 명시**해 과제가 아니라 판단으로 읽히게 했다.

**생략한 파트.** `bias-and-group-metrics`의 **구조**만 생략했다. 이 절의 저장소 구조(`feature_store` / `audit_store` 분리)는 바로 앞 절 `sensitive-attributes-pii`의 구조 셀이 이미 그린 것과 동일하고, 되풀이하면 채워 넣은 파트가 된다. 대신 상황 셀 말미에 "집단 열은 `audit_store`에서 읽는다"는 한 줄로 연결했다. 나머지 7개 절은 7파트를 모두 갖는다.

**개념에서 옮겨 온 하네스**(`scratchpad/harness-salvage-ch2.md`).

- `label-agreement-audit` — AI 제안 label 프롬프트 규약(구조화 제안·근거 span·보류)과 실행 기록(프롬프트·모델 버전·decoding·입력 hash)은 **파트 6**, 승인 파이프라인 6단계와 "AI 제안률은 품질 지표가 아니다"는 **파트 7**.
- `snapshot-lineage-versioning` — `proposed`/`verified`/`unknown` 상태 규약과 license 추측 금지·checksum 생성한 척 금지는 **파트 6**, 승인 파이프라인 7단계와 `license == unknown` 차단은 **파트 7**. 개념에서 제거된 접기의 요지(표가 채워졌다는 것이 확인됐다는 뜻은 아니다)는 파트 3 상태 표의 도입 문장으로 살렸다.

**typed `outputs[]` 첫 사용**(계약 `_workspace/contracts/notebook-cell-outputs.md` §2). 전 12셀에 그림을 넣지 않고 판단 기준을 지켰다 — 표로 읽는 결과는 `table`(5셀), 분포·집단 비교처럼 그림이라야 읽히는 결과만 `image`(2셀), 스칼라 몇 개는 `outputs` 없이 `static_output` 폴백(5셀). `static_output`은 12셀 전부 유지했고, 그림이 있는 2셀은 `[matplotlib figure] …` 서술 줄을 덧붙여 평문 폴백이 그림 내용을 대신하게 했다.

이미지는 **셀 코드가 실제로 그리는 그림**이다(계약 §5.2 — 코드가 화면에 같이 있으므로 팔레트 치환은 거짓말이 된다). 두 셀의 `full_solution`에 matplotlib 블록을 추가하고, `outputs/src/{cell_id}.py`가 같은 데이터·같은 호출로 재현한다. Agg 백엔드·난수 0·figsize/dpi 상수·`bbox_inches` 미사용·`facecolor="white"`. 선언 `width`/`height`는 실제 픽셀과 일치(1080×420, 990×510).

한글 라벨은 `plt.rcParams["font.family"]` 후보 목록으로 처리했다 — 셀 코드에도 같은 줄이 있어야 학습자가 자기 주피터에서 같은 그림을 얻는다. 이 폰트 함정 자체를 `distribution-outliers-categories`의 「자주 하는 실수」 표에 항목으로 넣었다.

**코드 셀 3개는 내용을 손봤다**(id·학습목표 유지).

- `ml-02-02-parse-missing` — 기존 코드는 `isna()` 하나로 결측을 세어 **원래 결측과 파싱 실패를 합치고 있었다.** 절 본문이 "둘을 합치면 되돌릴 수 없다"고 말하는데 실습이 그 반대를 하고 있어, 변환 전 기준선을 세고 차집합으로 나누는 형태로 고쳤다. 결과가 표라 `table` 출력이 붙었다.
- `ml-02-05-field-governance` — 세 리스트 출력을 `class`(사실) → `zone`(정책) 매핑 표로 바꿨다. 절의 "같은 열이 한쪽은 금지, 다른 쪽은 필수"가 표 한 장에서 보인다.
- `ml-02-05-slice-report` — 반복문 안 `print`를 report DataFrame으로 모아 **비율과 분모를 같은 행에** 두고, 두 지표를 나란히 그리는 막대 그림을 추가했다. 선택률은 2배 차이인데 TPR은 같다는 사실이 그림에서 바로 읽힌다.

**실습을 만들지 않은 절 3개**(`schema-contract-train-serve`·`label-annotation-quality`·`dataset-card-license-lineage`)는 그대로 두었다. 쓸 계약·정할 정의라서 직접 해 보지 않으면 못 하게 되는 종류가 아니다.

검증: `validate_concept.py` ERROR 0 · `binds_cells` 총집합 == 셀 id 집합(51, 중복 0) · 12셀 `full_solution` 실행 stdout이 `static_output`과 문자 단위 일치 · 이미지 선언 크기 == 실제 픽셀 · `sync-viz-assets.py` 후 `frontend/public/.../outputs/` 2파일 착지 · 프론트 미러 동기화.

### 2026-07-31 (2차) 3장 정본으로 형태 정렬

채점 FAIL 0 통과분을 보존한 채 **markdown 32개의 형태만** 3장에 맞췄다(`notebook-authoring.md` `Fixed form`). 코드 셀의 `full_solution`·`slots`·`block_split`·`static_output`·`outputs`는 정렬 전후 딕셔너리 동일성으로 무변경을 단언했다.

- **상황 셀 8개** — `## 2.N 실습 — <제목>` + `### 상황 — <한 줄>` + `**데이터 상황**` 표 + `**요청**`(실제 업무 요청문). 실습이 둘인 절은 3장 `leakage-catalog`처럼 실습①/② 2열 표를 썼다.
- **실수 표 8개** — 2열 → `실수 | 코드에서의 모습 | 증상` 3열. 가운데 열이 없으면 행이 개념 재진술로 흐른다. 코드 형태를 쓸 수 없어 **뺀 행 3개**: `CustomerID` 열이 있으니 고객 grain으로 읽는다(2.1) · registry에 검토일을 적지 않는다(2.8) · 집계 결과에 뜻을 안 적는다는 행은 `agg(...)` 다음 줄이 `to_csv(...)`라는 코드 형태가 있어 유지.
- **왜 이 접근 8개** — 불릿 + `**버립니다.**` → `후보 | 하는 일 | 판단` 표. 판정 라벨을 표의 `판단` 열로 옮겨 본문 강조를 근거 문장에 돌려주었다.
- **하네스화 7개** — 골격을 절마다 갈랐다. 2.1 표+`assert` 3줄 · 2.3 함수 하나+번호 검사 3 · 2.4 순서도+`검사 | 통과 조건 | 실패 시` 표 · 2.5 기록 템플릿+`assert` 2줄 · 2.7 승인 파이프라인+`검사 | 통과 조건 | 이 실습에서` 표 · 2.8 함수 하나(assert 방향이 요점)+산문 · 2.9 표+함수 시그니처+번호 검사 3.
- **2.1 상황표 정정** — `CustomerID | (별도 표)`는 실습 ②의 `orders` fixture(이미 `CustomerID` 보유)와 어긋났다. 표를 코드 사실에 맞춰 "거래선 표에는 없고, 실습 ②가 쓰는 송장 grain 표에 붙어 있다"로 고쳤다. 코드는 건드리지 않았다.

**자기 정답 오탐 검사(스킬 검사 5).** 하네스 파트가 제시하는 검사 규칙을 같은 화면의 모범 답안에 실제로 실행했고 **초안에서 3건이 오탐**이었다.

| 규칙 초안 | 모범 답안 결과 | 정정 |
|---|---|---|
| 2.4 "정리 전후 보존 합계 동일" | 75 → 65 **FAIL** | "설명되지 않은 감소 0" — `전−후 == 제거된 중복 행 합계`(75−65==10) |
| 2.7 "전이표 한 방향 이동 10% 초과 실패" | `ham→spam` 25% **FAIL** | **순 이동**(방향 상쇄 후) 10% — 0%로 통과 |
| 2.9 "`min_n` 미만 셀 수치 출력 실패" | n=4 두 집단 전부 **FAIL** | 적용 범위를 릴리스 리포트로 명시하고, 실습은 셀의 경고 print가 그 자리를 대신함을 본문에 적음 |
| 2.3 파싱 실패율 임계치 | 고정값(예 1%) 사용 시 25%로 FAIL | 임계치를 계약값으로 두고, fixture가 문제 지점만 남긴 4행임을 명시 |
| 2.3 "na_tokens 밖 문자열 실패" | `"bad"` 1건이 걸림 | **3건 이상 반복**일 때만 새 표식 후보로 판정 |

2.8·2.11은 실습 fixture가 축약본이라 `reviewed_on`·`status`·`license` 칸이 없다. 해당 게이트는 운영 대장·운영 manifest 대상임을 본문에 명시해 오탐을 피했다. 통과가 확인된 것은 본문에 결과를 함께 적었다(2.1 `0 · 3==3 · 71.0==71.0`, 2.3 `valid 2·3`, 2.7 순 이동 0%, 2.11 위상 정렬 5노드).

### 2026-08-01 (3차) 사고 흐름 재구성 — 4장 파일럿 형태로 정렬

51 → **71셀**. 코드 셀 12개의 `full_solution`·`slots`·`block_split`·`static_output`·`outputs`는 무변경(markdown 재구성만). 기존 셀 id는 하나도 바꾸지 않았고, 삭제는 아래 2.5 `-harness` 하나뿐이다.

**새 순서**(실습 있는 8개 절): 상황 → **후보와 판단**(`-why` 재작성) → 구조 → **프롬프트 + 하네스화 판단**(신설) → 코드① → 전환(신설, 코드 둘인 절) → 코드② → **읽는 법**(신설) → 실수 → 하네스(“한다”로 판단한 절만).

**신설 21셀** — `-prompt` 8 · `-reading` 8 · `-bridge` 4(2.1·2.5·2.7·2.11) · `nb-bias-and-group-metrics-structure` 1.

**2.9 구조 셀을 신설한 이유.** 2차 노트(위)에서 “앞 절과 같은 저장소 그림이라 생략”이라 적었으나, 재구성하며 다시 보니 이 절의 중심 artifact는 저장소 분리가 아니라 **`docs/slice_metrics.md`(지표마다 분자·분모를 문장으로)와 열이 고정된 `reports/slice/<release>.csv`**다. 앞 절의 되풀이가 아니라 다른 산출물이라 절마다 다른 중심을 갖는다는 규율에 맞다.

**하네스화 판단**(`-prompt` 파트에서 실제로 따졌다).

| 절 | 판단 | 근거 |
|---|---|---|
| 2.1 · 2.3 · 2.4 · 2.7 · 2.11 | 한다 | 파일·배치가 들어올 때마다 판정 기준이 글자 그대로 같고, 결과가 참·거짓 한 값이라 눈으로 볼 것이 남지 않는다 |
| **2.5 분포·극단값·범주** | **안 한다 — `-harness` 셀 삭제** | 나오는 것이 검사가 아니라 **판단 재료**다. `max/중앙값 = 32`는 통과도 실패도 아니고 꼬리의 정체는 원시 이벤트를 사람이 대조해야 나온다. 임계선을 정할 근거도 없다 — “지난달의 두 배”는 첫 달에 성립하지 않고, 희귀 임계선 2건은 표본 10건에서 나온 값이라 월 파일에서 아무것도 걸러 내지 못한다. 무조건 통과하는 검사는 “분포에 문제 없음”으로 오독되므로 **검사를 안 만든 것보다 나쁘다** |
| **2.8 민감 속성** | **절반만 한다(의도된 부분 적용)** | 분류(`class`)는 관할·업무에 따라 달라져 검사가 하는 일이 “작년 판단을 올해도 통과시키는 것”뿐이다. 구역 게이트(`feature_columns()`, 기본값 금지)만 굳혔다. 나머지 절반(검토일 검사)은 대장에 `reviewed_on`·소유자가 채워지면 회수한다 |
| 2.9 편향·집단 지표 | 한다(단, 기준 선택은 사람) | 굳히는 것이 계산이 아니라 **열 목록과 지표 정의**다. 형식이 달라지면 릴리스 간 추세가 무의미해진다 |

**2.5 삭제분 처리.** 살릴 사실 — `notes/eda_findings.md` 네 줄 기록 형식, 학습 때 없던 범주는 경고가 아니라 실패로 둘 것 — 은 같은 절 `-pitfalls` 말미로 옮겼다. 구조 그림에 `checks/` 경로가 없다는 사실을 `-prompt`에서 명시해 판단과 구조가 어긋나지 않게 했다.

**`-harness` 7개 제목 교체.** *(아래 2026-08-01 기록 라운드에서 7셀 전부 폐기됨 — 현재 원고에 `-harness` 셀은 없다.)* 판단을 `-prompt`가 이미 했으므로 “반복되면 하네스로 굳힙니다” → “하네스 — <모양>”으로 바꾸고 도입 문단만 갈아 끼웠다. 표/함수/순서도로 갈라 둔 골격은 2차 그대로다. 2.8 구조 트리에 `governance/registry.py`를 추가해 하네스가 그리는 경로가 구조에 실재하게 했다.

**`-pitfalls` 8개.** 앞머리에 얹혀 있던 “이 상황에서 쓸 프롬프트”를 잘라 `-prompt`로 옮기고, 3열 실수 표만 남겼다. 표 내용은 무변경.

**읽는 법이 지목한 위험 줄**(전 8절, 실제 줄 인용 + 실제 찍힌 값).

- 2.1 `lines["line_value_gbp"] = ...`가 `groupby` **위**인가 → 판정값 `22.0`(집계 뒤로 내려가면 15.0). `validate=`는 오른쪽 키 중복만 보고 왼쪽 소실은 `rows before/after: 3 3`이 잡는다는 분업까지 적었다.
- 2.3 `original_missing = normalized.isna().sum()`이 `parsed = …` **위**인가 → `passenger_count`의 `original_missing 2` / `parse_failed 0`. `errors="coerce"` 한 줄이었다면 같은 2건이 `parse_failed`로 찍힌다.
- 2.9 `positives["selected"].mean()`의 분모가 `group_rows`가 아닌가 → `tpr` 두 칸이 `0.5`·`0.5`로 `selection_rate` 0.50·0.25와 **다른 답을 가리키는 것** 자체가 성공 신호.
- 2.11 `payload = fixture_csv.encode("utf-8")` → `bytes: 53`(CRLF면 56). 64자리 hash보다 이 숫자가 먼저 알려 준다.

**검증.** `binds_cells` 총집합 == 셀 id 집합(71, 중복 0, 순서 일치) · 실습 8개 절 전부 `-why`·`-structure`·`-prompt`·`-reading`·`-pitfalls` 보유 · **코드 셀 12개 직전 markdown이 전부 `**아래 셀** —`로 끝남**(cold 0) · `-reading`의 인용 코드 줄이 해당 절 `full_solution`에 실재(생략표 `…` 4건은 접두 일치 확인) · 인용 출력값이 `static_output`에 실재(반례로 든 가상값 1건 제외) · `validate_concept.py` 게이트 통과 · `sync-viz-assets.py` 후 `frontend/public/.../outputs/` 유지 · `frontend/src/content` 미러 동기화. 개념 전용 3개 절(`schema-contract-train-serve`·`label-annotation-quality`·`dataset-card-license-lineage`)은 손대지 않았다.


## 3차 — 채점 반려분 수정 (markdown 전용)

**FAIL 1 · 2.11 `-reading` 위상 정렬 판정값 정정.** 기존 문면은 `labels_v2 -> features_v1`을 "같은 단계의 형제"라 부르며 `sorted`의 증거로 삼았다. 실제 batch는 `{clean_v1, labels_v2}` → `{features_v1}`이라 둘은 형제가 아니고, `features_v1`의 자리는 `clean_v1` 의존이 강제한다(알파벳 순이라면 `features_v1`이 오히려 앞). `sorted`를 실제로 빼고 `PYTHONHASHSEED`를 갈아 가며 돌려 확인한 결과 움직이는 쌍은 **`clean_v1`/`labels_v2`**뿐이고 `features_v1`은 고정이다. 판정 자리를 그 쌍으로 바꾸고, `features_v1`이 왜 증거가 못 되는지를 대비로 적었다. 재현: `scripts/check_risk_lines.py`.

**warning 처리.**
- 2.1 `-reading` — `as_index=False` 누락의 실제 증상은 다음 셀 `merge`의 `KeyError`가 아니다(둘째 셀은 `orders`를 리터럴로 새로 만든다). 실행해 확인한 증상은 `to_string(index=False)`에서 **`InvoiceNo` 열이 통째로 사라지는 것**이며, 그렇게 고쳤다.
- 2.4 `-reading` — `dropna=False`는 이 fixture에 결측이 0건이라 **지워도 출력이 같다**(실행 확인). 위험을 지는 줄을 `deduplicated`를 받는 인자 쪽으로 옮기고, `dropna=False`는 "지금이 아니라 월 파일에서 위험을 지는 줄"이라고 그대로 적었다.
- 2.10 `-harness` — 스니펫 시그니처를 `feature_columns(df, registry)`로 고쳐 `df.columns` 참조의 `NameError`를 없앴다(정상·위반 두 경우 실행 확인).
- 2.11 `-bridge` — 앞 셀 출력값(`bytes: 53`·`sha256: a8fe385b…`)을 인용하도록 보완. 5개 bridge 중 유일한 누락이었다.
- 2.6 — "2건 미만은 표본 10건에서 나온 선"의 3중 중복 중 `-why` 말미를 삭제(하네스화 판단의 근거이므로 `-prompt`가 소유).

**형식화 압력.** `-reading` 8개의 동일 제목(`코드에서 볼 줄, 출력에서 볼 값`)과 동일 도입(`**… 위험을 지는 줄은 …입니다**`)을 절마다 다른 제목·다른 문형으로 교체했다.


## 파라미터 조정(`-tuning`) 라운드 (2026-08-01) — 신설 1건 / 8절

브리프: `scratchpad/TUNING-BRIEF.md`. 표준: `notebook-authoring.md` §하이퍼파라미터 조정.
직전 라운드는 이 장을 아예 다루지 않아 **`-tuning` 셀도, 없는 이유 한 줄도 없었다.**
실행 환경은 `tools/viz/.venv/bin/python`(python 3.13.3 · numpy 2.5.1 · pandas 3.0.3).

### 신설 1건

**2.4 `nb-distribution-outliers-categories-tuning`** — 조정 대상은 `counts < 2`의 `2`.
`-reading`이 이미 학습자에게 그 줄을 확인하라고 시키면서 값의 근거는 주지 않던 자리다.

| 임계선 | `rare(...)` 목록 | 남는 범주 | 남는 관측 |
|---|---|---|---|
| `< 1` | `[]` | 4개 | 10/10 |
| `< 2`(현재) | `['rain', 'storm']` | 2개 | 8/10 |
| `< 3` | `['mist', 'rain', 'storm']` | 1개 | 6/10 |

교환이 진짜다 — 올리면 1~2건짜리 결론을 코드가 먼저 막지만 관측 2건인 `mist`를 버린다.
`mist`가 `< 2`를 한 건 차이로 통과한다는 것이 "임계선은 창 크기와 함께 다시 본다"의 근거다.
곁가지로 첫 셀의 `np.quantile(..., 0.90)` **`method=`**를 같은 자리로 붙였다 — linear 33.3(관측되지 않은
보간값) / lower·nearest 21.0(관측값) / higher 144.0. `-reading`이 이미 "33.3은 보간 산물"이라고
논증하는데 그것을 보여 줄 자리가 바로 옆에 있었다. 재현 `outputs/tuning/distribution-outliers-categories.py`.

### 탈락 7절 — `-reading` 말미에 실측 근거 한 문단씩(문면은 절마다 다르게)

| 절 | 후보 | 실측 | 왜 조정할 값이 아닌가 |
|---|---|---|---|
| 2.1 | `merge`의 `how`·`validate` | inner·left·right·outer 넷 다 3행·합계 71.0 · `one_to_one`은 `MergeError` | 값을 고르는 눈금이 아니라 표들의 관계를 선언하는 자리 |
| 2.2 | `errors`·정수 dtype | `"raise"`는 `ValueError`로 정지 · `Float64`로 바꿔도 표 여섯 칸 동일(2·0·2 / 0·1·3) | 계약이 정한 표식·dtype을 옮겨 적는 자리 |
| 2.3 | `drop_duplicates(subset=)` | `["event_id"]` → 행 4→3, 충돌 목록 `['E2']`→`[]` | 출력은 움직이지만 그 방향을 바로 위 문단이 이미 "근거 없이 지운 것"으로 판정 |
| 2.5 | 합의 기준 | 행별 서로 다른 label 수 1 또는 2, 최다 득표 3·2·3·2·3·2 → 2/3 기준이면 보류 3건→0건 | 재심 큐를 비우는 방법이지 기준을 고르는 방법이 아님. 나빠지는 것(label 신뢰도)에 칸이 없다 |
| 2.6 | `zone_of` 값 | `restricted`로 내려도 `candidate_review` 목록 불변, `candidate_review`로 올리면 `race`·`sex`가 붙음 | 크고 작음이 아니라 세 갈래 중 하나를 고르는 정책 |
| 2.7 | `round` 자릿수 · `set_ylim` | 자릿수 2→4에도 네 숫자 0.5·0.5·0.25·0.5 불변(분모 4·2) · ylim은 표를 안 건드림 | 돌려 고르는 자리가 아니라 고정해 지키는 자리 |
| 2.8 | hash 알고리즘 · 인코딩 | sha256/sha1/md5 자릿수 64·40·32 · `utf-16`이면 53바이트가 108바이트 | 앞은 보안 정책, 뒤는 원천 파일이 정함 |

재현 `outputs/tuning/_excluded-sections.py`(일곱 절 전부 한 파일).

### 검증

`check_tuning_tables.py` — 이 장 tuning cells 1 · 값 12개 실측 대조 · 실패 0 ·
`check_prose_citations.py` 0 · `check_risk_lines.py`·`check_deferral_ledger.py` 일관 ·
`validate_concept.py` 게이트 통과 · `binds_cells` 총집합 == 셀 id 집합(72, 중복 0) ·
코드 셀 12개 백업 대비 **완전 동일** · 리드인 12/12 · 프론트 미러 동기화.


## 작업 기록(`.md`) 재정의 + `-tuning` 개명 라운드 (2026-08-01) — 72 → 65셀

브리프: `scratchpad/RECORD-TUNING-BRIEF.md`. 형태 정본: 8장 `decision-trees`
(`nb-interpretability-importance-bias-prompt`의 기록 `.md`, `nb-gini-entropy-splits-prompt`의
"만들지 않습니다" 판단). 코드 셀 12개는 `full_solution`·`slots`·`block_split`·`static_output`·
`outputs` 전부 무변경(markdown 전용 라운드). 삭제는 `-harness` 7개뿐이며 `binds_cells`에서도 뺐다.

### 1. `-tuning` 개명·재작성 (2.4, 1건)

제목 `### 손잡이 돌리기 —` → `### 파라미터 조정 — '드물다'의 기준선을 세 칸에 놓고 재 봅니다`.
임계선과 `np.quantile(method=)`는 교과서적 하이퍼파라미터가 아니라 **파라미터 조정**으로 적었다.
여는 문장을 "첫 실행으로 나온 요약은 보고서 초안이지 결론이 아닙니다"로 바꿔 8장의
"한 번 학습해서 나온 값은 다음 실험의 입력"과 겹치지 않게 했다. 본문의 "돌릴 자리" → "조정할 자리",
"돌려서 좋아지는 자리" → "조정해서 좋아지는 자리". 마무리를 **결정**으로 닫았다 —
"설정에 넣는 값은 `2`"에 이 절의 업무 요청("배치 대수를 정할 수 있게 수요를 요약")을 근거로 붙이고,
치르는 값(`mist`의 안전 여유)을 남겼다. **표·수치·재현 스크립트는 그대로**이며
`check_tuning_tables.py`가 12개 값을 다시 실측 대조해 통과했다.
재현 스크립트 docstring의 "손잡이 돌리기 재현"도 함께 고쳤다(원본·프론트 미러 양쪽).

`-reading` 7개 말미의 "손잡이 돌리기 파트를 두지 않았습니다" 문면도 "파라미터 조정 파트"로
교체했다. 실측 근거 문단(2.1 합계 71.0, 2.7 0.5·0.5·0.25·0.5, 2.11 53→108바이트 등)은 무변경.

### 2. 하네스 → 작업 기록 `.md` (전면 재정의)

폐기: `-prompt` 8개의 "이 단계는 하네스로 굳힐까요" 판단 문단 + `-harness` 7셀의 CI 검사 서술.
`notebook.json` 기준 `grep -c "손잡이"` 0 · `grep -c "하네스로 굳"` 0 · "하네스" 0회.

**기록 `.md`를 만든 절 6개** — 무게가 실리는 항목을 절마다 다르게 두었다.

| 절 | 문서 | 무게 | 이 문서가 실제로 막는 행동 |
|---|---|---|---|
| 2.3 dtype·결측 | `docs/decisions/parse-vs-missing.md` | **실험 과정** | 기준선을 캐스팅 뒤로 미루는 것 · 결측 표식 하드코딩 · 실패 원본 전량 로깅(PII) |
| 2.4 중복·drift | `docs/decisions/dedup-policy.md` | **고르지 않은 것** | `keep="first"/"last"` · 키 충돌 자동 삭제 · `review/`가 빈 것을 좋은 신호로 읽기 |
| 2.5 분포·범주 | `docs/decisions/eda-thresholds.md` | **상황**(창 크기가 곧 근거) | 근거 없는 임계선의 CI 승격 · 10건에 정규성 검정 · `p90=33.3`을 관측값으로 인용 |
| 2.7 라벨 합의 | `docs/decisions/label-aggregation.md` | **후보에 있던 것** | 원본 annotation 덮어쓰기 · AI 제안의 판정 승격 · 실행 기록 없는 승인 |
| 2.9 편향·집단 | `docs/decisions/slice-metrics-choice.md` | **고른 것과 이유**(고르지 않기로 고름) | `group`을 모델 입력에 넣기 · 분모 없는 비율 보고 · y축 0 이탈 |
| 2.11 스냅샷·계보 | `docs/decisions/snapshot-intake.md` | **하지 말아야 할 것** | license 추측 · checksum 대필 · `unknown` 공란화 · snapshot 덮어쓰기 |

여섯 절 모두 `-structure` 폴더 트리에 해당 `docs/` 경로를 실재시켜 파트 3과 파트 4를 맞췄다.

**만들지 않은 절 2개** — 갈림은 "이 결정이 이미 계약 파일에 실려 있는가" 하나이고, 두 절의
이유가 서로 다르다.

- **2.1 grain·키·조인** — 결정이 `contracts/grain.md`("한 행 = …" 문장과 키)와
  `join_cardinality.yaml`(조인마다 기대 관계)에 **이미 문장으로 있다.** 같은 말을 `docs/`에 또
  적으면 단계가 늘어난 날 두 곳이 갈린다. 구조 트리에 `docs/` 경로 없음.
- **2.8 민감 속성·PII** — 결정이 열마다 하나씩이고 그 자리는 `column_registry.csv` 한 행 +
  `zones.yaml` 한 줄이다. 대장은 열과 함께 자라는 **살아 있는 문서**라 `.md` 사본만 낡고,
  낡은 사본이 현재 정책으로 읽히는 것이 바로 이 절이 막으려는 사고다. 구조 트리에 `docs/` 경로 없음.

직전 라운드에서 "하네스 안 만든다"로 끝났던 2.5는 **뒤집었다.** 판단 축이 CI 검사에서
의사결정 기록으로 바뀌었기 때문이다 — 검사로 굳힐 것이 없다는 결론은 그대로 유지하되,
그래서 오히려 두 임계선의 근거가 코드에 없고 창 크기에만 있다는 사실을 문서가 들어야 한다.
2.8은 반대로 "절반만 굳힌다"에서 "기록을 만들지 않는다"로 갔다 — 굳히던 절반(구역 게이트)은
검사이지 결정 기록이 아니므로 `-pitfalls`로 내렸다.

**삭제한 `-harness` 7셀에서 살린 사실의 행선지.**

| 절 | 살린 사실 | 간 곳 |
|---|---|---|
| 2.1 | `assert` 3줄(키 유일성 · 행 수 보존 · 합계 보존)과 `0`·`3 == 3`·`71.0 == 71.0` 통과, ③이 필터 사고를 잡는다는 분업 | `-pitfalls` 말미 |
| 2.3 | 변환·리포트 한 함수 · `valid==0` 즉시 실패 · 반복 파싱 실패 3건은 새 표식 신호(`"bad"`는 1건) · 25%를 월 임계치와 비교 금지 | 기록 `.md`(고른 것 / 하지 말아야 할 것) |
| 2.4 | `75 − 65 == 10` 형태의 합계 검사 · 정확 중복 급증은 재수집 · drift는 열 삭제·dtype 변경 0 | 기록 `.md`(실험 과정 / 하지 말아야 할 것) |
| 2.7 | 버릴 것을 반환값으로 내놓는 `aggregate_labels` · 순 이동 대 한 방향(25% vs 0%) · 변경 기록 6필드 | 기록 `.md`(고른 것 / 하지 말아야 할 것) |
| 2.8 | `feature_columns(df, registry)`의 `assert` 방향(기본값 금지) · `reviewed_on` | `-pitfalls` 말미 + `-prompt`의 "만들지 않는다" 문단 |
| 2.9 | `min_n` 인자와 `insufficient_evidence` · 고정 열 목록 · 릴리스 간 차이는 배포 보류 · 실습에 `min_n`을 걸면 n=4 둘 다 사라짐 | 기록 `.md` + 그 뒤 범위 문단 |
| 2.11 | 발행 게이트 5개 · checksum이 verified 되는 지점 한 곳 · 실습 manifest가 축약본이라는 범위 | 기록 `.md`(고른 것 / 하지 말아야 할 것) |

개념 전용 3개 절(`schema-contract-train-serve` · `label-annotation-quality` ·
`dataset-card-license-lineage`)은 손대지 않았다.

### 검증

`notebook.json`: `grep -c "손잡이"` **0** · `grep -c "하네스로 굳"` **0** · `grep -o "하네스"` **0** ·
`check_tuning_tables.py data-contract-eda` 1셀 12값 실측 대조 실패 0 ·
`check_prose_citations.py` unresolved 0 · `check_risk_lines.py` consistent ·
`check_deferral_ledger.py` consistent(이 장은 장부 대상 없음) ·
`validate_concept.py` 게이트 통과 · `binds_cells` 총집합 == 셀 id 집합(**65**, 중복 0, 고아 0) ·
코드 셀 12개 `static_output`·`slots`·`block_split`·`outputs` 무변경 확인 ·
코드 셀 직전 markdown이 `**아래 셀** —`로 끝남 12/12 ·
`sync-viz-assets.py` 실행 · `frontend/src/content/ml/data-contract-eda/` 미러 동기화.


## 라운드 — 기록 `.md` 사실성 감사 (2·3·4·5장)

`scripts/check_record_facts.py`(기록이 인용한 backtick 토큰·수치가 그 절 코드·`static_output`·
다른 markdown에 실재하는지 대조) 결과와 본 채점 지적을 함께 처리했다. **markdown 셀만 수정했고
code cell은 한 셀도 열지 않았다**(백업 대비 전수 비교로 확인). 원칙은 셋 — 실측으로 고치거나,
근거를 만들 수 없으면 지우거나, 아직 없는 산출물은 "제안"임이 문면에서 분명하게.

### 고친 것 (2장)

- **2.3 `## 실험 과정` 1** — `pd.to_numeric(errors="coerce")`는 존재하지 않는 호출 형태였다.
  주장 자체(그 한 줄이면 결측 3건, 원인 구분 불가)는 참이라 값은 두고 표기만
  `pd.to_numeric` + `errors="coerce"`로 갈랐다. 실측 재확인: coerce 단독 결측 총 3건.
- **2.3 `## 고른 것과 그 이유`** — "변환 함수가 표와 리포트를 **함께 반환**"이 같은 절
  `-structure` 트리(`03_cast.py`와 `04_quality_report.py`가 따로)를 반박하고 있었다. 트리에서
  `data/interim/trips.parquet`와 `reports/quality/YYYY-MM.json`을 함께 내는 것은 **04 단계**이므로,
  "같은 단계에서 함께 내보낸다"로 고쳐 트리와 방향을 맞췄다.
- **2.1 "만들지 않는다" 닫는 문장** — 12절 중 9건에서 반복되던 두 문장을 이 절의 사유로 바꿨다.
  `join_cardinality.yaml`은 어긋나면 실행이 멈추고 `.md` 사본은 신호 없이 낡는다는 대비.

### 참으로 판정해 그대로 둔 것 (검사기 잔여 항목)

- `25`(2.3) — `fare_amount` 실패율 1/4. `static_output`의 `parse_failed=1`·`rows: 4`에서 나온다.
- `65`·`75`·`75 − 65 == 10`(2.4) — fixture 5행 amount 합 75, 정확 중복 E1(10)을 뺀 65. 셀이
  합계를 찍지는 않지만 화면의 행에서 그대로 나오는 값이다.
- `clear 6`·`mist 2`(2.5) — `static_output`의 `value_counts` 표와 같은 값, 표기만 한 줄.
- `p = 0.03`(2.5) — 표본 10건에 정규성 검정을 붙이면 따라붙는 **가상의 숫자**를 금지 예시로 든
  것. "같은 숫자가 붙는 순간"이라는 문면이 가정임을 드러낸다.
- `proposed_label`·`evidence_span`·`abstain_reason`(2.7) — 같은 셀 위쪽 AI 프롬프트 명세가
  요구하는 출력 필드. 측정값이 아니라 요청 형식이다.
- `aggregate_labels(annotations) -> (labels, adjudication_queue)`(2.7) — `-structure` 트리의
  `aggregate.py`가 `labels/`와 `review/adjudication_queue.csv` 둘을 내는 것과 같은 형태의
  **인터페이스 결정**. "쟀다"가 아니라 "이렇게 둔다"로 적혀 있다.
- `10`·`25`(2.7) — 4건 중 `ham->spam` 1건 = 한 방향 25%, 순 이동 0%. `10`은 그 자리에서 시험한
  기준 후보값. `change rate: 0.50`·전이표와 정합.
- `group, n, n_positive, selection_rate, tpr, verdict`·`min_n`·`slice_report(..., *, min_n)`·
  `insufficient_evidence`(2.9) — 운영 리포트 형식 **제안**. 기록 바로 아래 문단이 "실습은 적용하지
  않고 셀이 경고를 print 한다"고 범위를 명시한다.
- `CC BY 4.0`(2.11) — 추측으로 채워진 license 칸의 예시. 이 데이터의 license가 아니다.
- `status == proposed`(2.11) — 운영 manifest 규칙. 기록이 "실습 ①의 네 칸 축약본에는 `status`도
  `license`도 없다"고 스스로 범위를 잘라 두었다.

### 눈으로 본 것 중 손대지 않은 것

- **`열 배`(2.9)** — y축을 `(0.2, 0.6)`으로 두면 0.50과 0.25의 막대 길이 비는 0.30 : 0.05 = **6배**로,
  "열 배"는 과장이다. 다만 이 표현은 기록·`-reading`·**코드 셀 주석**·실수 표 네 곳에 함께 있어
  기록만 고치면 화면과 어긋난다. 코드 셀은 이번 범위 밖이라 **보고만 하고 두었다.**

### 검증

- `check_record_facts.py` 2·3·4·5장 — 남은 항목은 위에 한 줄씩 참/제안 사유를 적은 것뿐.
  0으로 만들려고 참인 문장을 지우지 않았다.
- `check_tuning_tables.py`(17셀 unmeasured 0) · `check_prose_citations.py`(0) ·
  `check_deferral_ledger.py`(consistent) · `check_risk_lines.py`(all consistent) 전부 통과.
- `validate_concept.py` 4챕터 전부 게이트 통과 · `binds_cells` 총집합 == 셀 id 집합 · 중복 0.
- 백업 대비 전수 비교 — **code cell 변경 0**, 리드인(`**아래 셀**`) 수 불변,
  5항목 기록 수 불변(2장 6 · 3장 5 · 4장 6 · 5장 7).
- 직렬화는 파일별 원형 유지(indent 2, 4·5장은 끝 개행 없음) · 프론트 미러 동기화.

## 2026-08-01 프롬프트→하네스·읽는 법 재구성 (markdown 전용)

공통 브리프 `_workspace/refine/ml-code-understanding/BRIEF.md`와 갱신된 `notebook-authoring.md`를 적용했습니다. 변경 대상은 `-prompt` 8개, `-reading` 8개, `-tuning` 1개로 **총 17개 markdown 셀**입니다.

- 프롬프트는 상황과 핵심 행동을 담은 실제 요청체 1~4문장으로 줄였습니다. 각 셀에 인용부호 없이 `<span data-color="primary">**prompt &gt;**</span>` 표식을 한 번만 두었고, 표식 밖 문면에는 색 span을 쓰지 않았습니다.
- 기존 계약·요구·금지는 바로 아래 복사 가능한 작업 하네스 `.md`의 `상황/계약/요구/금지`로 옮겼습니다. 회고성 `작업 기록`·실험 과정·후보·결정·날짜 문단은 모두 삭제했습니다. 하네스 이름은 실제 저장소 경로로 주장하지 않는 일반 작업명입니다.
- `-reading` 8개는 실제 코드 줄의 `python` fence와 실측 출력의 `text` fence, 서술형 `위험/판정/한계` 2~5개 bullet로 재구성했습니다. grain 22.0·조인 3→3/71.0, 결측 2·0/0·1, 정확 중복 1·E2, p90 33.3·희귀 기준 2, 재심 3·변경률 0.50, governance 후보 2열, 집단 지표 0.50/0.25와 TPR 0.5/0.5, snapshot 53바이트·5노드 순서를 보존했습니다.
- `-tuning` 1개는 실제 `rare_categories` 줄 → 기존 3설정 표 → `변화/대가/결정` 순으로 정리했습니다. `<1/<2/<3`, 남는 관측 10/10·8/10·6/10과 최종 `<2` 선택은 무변경입니다.
- 모든 코드 셀 객체(`full_solution`·variants·slots·`block_split`·`static_output`·`outputs` 포함)는 라운드 전 백업과 완전 동일하고, 전체 cell id·순서도 동일합니다. 12개 코드 직전 `**아래 셀** —` 리드인은 유지했습니다.

자가검사: JSON parse 통과 · prompt마다 표식 1/하네스 1/회고 기록 0 · reading마다 python/text fence · tuning의 fence/3설정 표/변화·대가·결정 · fence 안 모든 코드 줄과 출력 줄이 실제 코드·`static_output`에 존재합니다. 남은 열린 항목은 새 하네스 문서명이 실제 파일 경로가 아니라 복사용 작업명이라는 점이며, 구조 문서와 물리 파일의 1:1 생성은 이번 markdown 라운드 범위가 아닙니다.

추가 실행 검증: backend `validate_notebook`·`validate_concept` 위반 0 · 외부 검증 venv로 tuning 재현 스크립트 재실행 후 표 12값 전량 대조 · `check_prose_citations.py` unresolved 0 · `check_risk_lines.py` all consistent · `check_deferral_ledger.py` consistent.

## 2026-08-01 크리틱 1차 반영 — 레거시 기록 참조·출처 보존

크리틱이 지적한 직접 참조와 출처 보존 회귀만 국소 수정했습니다. 변경 대상은 `-structure` 6개, `-prompt` 2개, `-pitfalls` 1개로 **총 9개 markdown 셀**입니다.

- 여섯 구조 셀에서 `docs/decisions/*.md` 행을 제거해, 물리 파일을 만든 것처럼 보이는 레거시 작업 기록 경로를 없앴습니다.
- 분포 절의 자동 검사 승격 조건과 첫 후보를 실제 하네스의 계약·요구에 넣고, `-pitfalls`의 두 문단은 `위 기록 .md`가 아니라 **위 하네스**를 가리키도록 고쳤습니다.
- snapshot 프롬프트와 하네스에 사용한 AI 모델 버전과 입력 프롬프트 원문 보존을 복원했습니다. `tool_version`은 반입 도구 metadata일 뿐 AI 모델 버전을 대신하지 않는다고 분리했습니다.
- 직전 기록의 잘못된 `+##` 헤더를 정상 Markdown 헤더로 바로잡았습니다.

코드 셀 객체·출력·cell id·순서·`binds_cells`는 수정하지 않았습니다. 이 기록은 실제 적용 범위만 설명하며, 새 `docs/decisions/` 파일은 만들지 않았습니다.

## 2026-08-02 선재 정합성 부채 재검증

2.9의 `열 배` 표기는 실제 축 길이 비가 0.30 : 0.05인 점에 맞춰 **6배**로 정정했습니다.
같은 주장을 담은 코드 셀 주석·읽는 법·실수 표를 함께 고쳤고, 코드의 계산·출력·셀 식별자는
변경하지 않았습니다. 학습 콘텐츠와 프런트 미러에서 `열 배` 잔존 0건을 확인했습니다.
