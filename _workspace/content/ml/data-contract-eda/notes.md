# 저작 노트 — ml.data-contract-eda (2장 데이터 계약과 EDA)

정본 자료: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/02_데이터_계약과_EDA/` (읽기 전용).
ML 트랙 v2 단일 구성(`variants.easy` 1개)·훅 `어디에 쓰이나요?`·viz 전량 렌더 정책으로 저작. status=in_review.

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
