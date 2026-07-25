# 13장 차원축소와 표현 공간 — 저작 notes (검수 인계)

정본 자료: `chapters/13_차원축소와_표현_공간/` (README + 6절 md). 단일 구성(variants.easy) · 훅 `어디에 쓰이나요?` · viz 전량 렌더(절당 5개 = 30개). status `in_review`.

## 데이터 카드 (자료 라이선스 결정 인용)

- **UCI Optical Recognition of Handwritten Digits** (CC BY 4.0 맥락). 64개 특성 = 32×32 이진 숫자 이미지를 겹치지 않는 4×4 블록으로 나눠 각 블록의 켜진 픽셀 수를 센 **8×8 block-count 표현**(원시 사진 아님). 코드 실행은 네트워크 없이 **sklearn 내장 `load_digits`**(같은 8×8 숫자 표현 계열)로 재현. 본문·alt에서 원시 사진 오인을 반복 차단(자료 provenance 규칙 준수).
- **Palmer Penguins** (CC0 맥락) — PCA·시각적 군집 해석 사례의 모티프. 코드 실행에는 쓰지 않고 합성 좌표로만 도식화.
- **umap-learn 미설치**: 13.4는 UMAP 공식 계약을 설명하고 sklearn kNN·감소 가중치로 이웃 그래프 직관만 모사. UMAP 좌표·성능을 실행했다고 주장하지 않음(자료 실행 경계 준수). concept 훅에 `실행 경계` emphasis 콜아웃으로 명시.

## 실측 재현 (static_output — tools/viz/.venv, py3.13.3/numpy2.5.1/pandas3.0.3/sklearn1.9.0/xgboost3.3.0)

전 12셀 실측 실행. 재현: `tools/viz/.venv/bin/python <cell>.py` (셀별 독립 실행 — 각 실습 자기완결).

**자료값과 동일(결정론 PCA/kNN):** ml-13-01-pca-fit, ml-13-01-pca-transform, ml-13-02-reconstruction, ml-13-02-component-table, ml-13-04-fuzzy-concept, ml-13-04-neighbor-count, ml-13-05-pretty-trap, ml-13-06-pca-retrieval, ml-13-06-drift-monitor.

**자료값과 다름 → 실측 채택(sklearn 버전 차이로 t-SNE 좌표/trust 이동). 관련 본문 수치 보정함:**
- `ml-13-03-tsne-map`: 자료 `[[7.173,-6.33],[-11.125,0.51]] trust 0.994` → 실측 `[[11.41,-13.638],[2.014,-3.074]] trust 0.994`. (trust 동일, 좌표만 이동 — 본문은 좌표를 "재현 확인용, 축 의미 아님"으로만 서술하므로 산문 수치 보정 불필요.)
- `ml-13-03-perplexity`: 자료 `10 [0.133,-33.214] trust=0.994 / 30 [7.173,-6.33] trust=0.994` → 실측 `10 [6.285,-30.658] trust=0.995 / 30 [11.41,-13.638] trust=0.994`. **관찰 해설 보정**: 자료의 "반올림한 trust는 같습니다"는 실측에서 0.995 vs 0.994로 미세히 다름 → concept 본문은 "좌표의 절대 위치보다 이웃/표본 수준 차이를 본다"는 취지만 유지(구체 동일값 주장 삭제). 셀 hint/관찰은 실측 반영.
- `ml-13-05-seed-stability`: 자료 `overlap 0.935 / trust 0.994 0.994` → 실측 `overlap 0.925 / trust 0.995 0.994`. **보정**: concept 13.5-v3 visual body_md·viz 프레임 라벨을 `overlap 약 0.925`로, trust `0.995, 0.994`로 반영.

## 자료 대비 보정 사항 (내용 불변, 경계·표기만)

1. **stack enum 매핑(하드 규칙)**: 자료의 `stack: python`은 셀이 실제 학습하는 최상위 라이브러리로 재매핑 — 12셀 전부 sklearn(PCA/TSNE/NearestNeighbors/silhouette/trustworthiness) 중심이므로 **stack = `sklearn`**(우선순위 sklearn>…>python). role = 자료값 `practice` 그대로.
2. **블록 계약 경계 보정(2셀)**: 자료 slot 문면이 `full_solution`의 실제 줄바꿈과 달라(print문 2줄→1줄로 축약) 앵커 count=0이 된 곳을 `full_solution` 문면에 맞춰 slot 경계만 보정(내용 불변):
   - `ml-13-05-seed-stability` s3: `...:.3f}"` 뒤 줄바꿈+`                 for Z in maps])` 복원.
   - `ml-13-06-pca-retrieval` s3: `int(y[query_id]),` 뒤 줄바꿈+`          "neighbors", ...` 복원.
   보정 후 전 12셀 계약 통과: 인라인 blocks==slot answers·앵커 count==1·문서 순서·template 재조립==full_solution.
3. **reveal_on_complete**: 자료값 그대로 `true` 채택(agent-E 스펙 "자료가 true면 true"). ⚠ **검수 판단 지점**: ml-track v2 헤더/스키마 §4.1은 단일 구성 관례로 easy=`false`(항상 표시) 권장 — 자료값(true)과 관례가 충돌. 스펙이 "자료 값 그대로"를 명시하므로 true로 두되, 사람 검수에서 단일 구성 UX(관찰 중심 항상 표시)로 false 통일이 필요하면 일괄 변경 가능.

## viz 렌더 대장 (설계안 id ↔ 렌더 산출)

표현 판단: 6절 30개 설계안 전부 **정적/상태 비교**여서 `type:"frames"`(matplotlib, 1280×720 고정, 프레임 내 한글 금지 — 영문·수식·숫자만, Korean 해설은 concept `visual.body_md`+alt). 결정론(하드코딩/시드 고정). GIF 0 · 외부 참조 0.

- 소스: `visualizations/src/render_all.py`(V1~V5 × 13.1~13.3 = 15개) · `render_all_b.py`(13.4~13.6 = 15개) · 공용 `_common.py`. 재렌더: 두 스크립트 순차 실행.
- index.json 30 items · 프레임 73개(상태 2~4개) 전부 실재 · bound_section = 6개 절 id 정합.
- 설계안 ↔ viz id: `V{n}` → `{section-id}-v{n}` (예: 13.1 V1 → `pca-axis-v1`). 6절 × 5 = 30 완전 매핑(누락 0).
- 실데이터 프레임(digits PCA scree/heatmap/pareto/monitor)은 셀과 동일 데이터로 계산해 수치 일치. 나머지(점구름·DAG·카드·metric 표)는 결정론 합성 도식(교육용 스키마) — 프레임 내 수치는 illustrative이며 셀 실측 대체 아님(예: traps-v1 프레임의 silhouette/trust는 도식값, 교육 포인트=높은 2D 분리+낮은 원공간 보존만 보존).
- 셀 ↔ viz 연결: 각 셀 `output_visual_ref`에 자료의 `output_visual_ref`(V1~V5) → viz id 매핑 보존.

## 판단 지점 (사람 검수 인계)

- reveal_on_complete true/false 정책(위 보정 3).
- 13.5-v1 등 합성 도식 프레임 수치가 교육 포인트만 보존(정확 셀값과 별개)임을 검수 확인.
- assessment 미저작(F-QUIZ-001 미구축, 자료 정책). manifest에 assessment 미선언.
- prerequisites 빈 배열(자유 접근) · related_lessons = math.advanced-linalg-dimreduction(실재 레슨).

## v2 표준 개선 기록 (2026-07-24)

DESIGN.md v2 기준으로 레슨을 재정비했다: 13장 정본의 `주경로와 심화` 콜아웃 2개(13.3 t-SNE·13.4 UMAP)를 concept.json 대응 섹션 상단에 이식하고 Flow 번호 참조를 소제목 이름 참조로 바꿨으며, 심화 소제목 3개(heavy tail·지역 거리 척도·fuzzy union)에 `(심화)` 접두를 달았고, 13.6의 `코드 실습 · recall@k와 중복 문서의 함정`을 embedding-projection-search 섹션 flow 끝에 code 블록(python·sklearn, static_output은 정본 출력 그대로·재실행 일치 확인)으로 이식했으며, frames 30종 73장을 v2 팔레트(ink #37352f·primary #2a6fdb·orange #e07b16 계열)로 전량 재렌더했다. 이 레슨은 인터랙티브 HTML 없이 frames 전용이며 외부 참조 0건·영문 전용 프레임·결정론 렌더를 확인했다(content_version 2).
