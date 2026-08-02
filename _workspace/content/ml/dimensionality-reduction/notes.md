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

## viz 렌더 대장 (v2 이력 — v3.1 이관 전 상태)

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

## v3.1 개선 기록 (2026-08-02)

### 분량과 접기

계산식은 `main chars/600 + visuals×1.0 + cells×2.5`입니다. 절마다 시각자료 5개와 코드 셀 2개가 고정비 10분이므로 main prose를 3,000자 이하로 맞췄습니다.

| 절 | 개선 전 main | 개선 후 main | collapse 내부 | 예상 시간 |
|---|---:|---:|---:|---:|
| 13.1 PCA 축 | 3,632자 | 2,906자 | 0자 | 14.8분 |
| 13.2 분산·복원 | 3,199자 | 2,521자 | 0자 | 14.2분 |
| 13.3 t-SNE | 3,133자 | 2,468자 | 204자 | 14.1분 |
| 13.4 UMAP | 3,577자 | 2,746자 | 398자 | 14.6분 |
| 13.5 시각 함정 | 3,117자 | 2,521자 | 0자 | 14.2분 |
| 13.6 검색·drift | 3,475자 | 2,309자 | 1,619자 | 13.8분 |

- 삭제를 먼저 적용했습니다. 반복되는 훅 안내·TL;DR·같은 판단의 즉시 반복·개념부의 회고형 `2026 prompt와 하네스`를 제거했습니다.
- 보충으로 남길 가치가 있는 13.3 heavy tail, 13.4 지역 거리 척도·fuzzy union, 13.6 RAG 중복 문서 반례만 깊이 1 collapse로 옮겼습니다.
- **접힘 통독**: collapse를 하나도 열지 않아도 PCA 보존 대상 → 분산·복원 → t-SNE 이웃 → UMAP 실행 경계 → 왜곡 검증 → 검색·drift artifact 판단이 이어집니다. 바깥 본문이 접힌 공식이나 코드에 의존하지 않습니다.

### 코드로 이해하기

- 6절 모두 `상황 → 후보와 판단 → 구조 → 프롬프트+하네스 → 코드 1 → fixture bridge → 코드 2 → 읽는 법 → 실수` 흐름으로 재구성했습니다. 13.4에는 코드가 이미 측정한 k=2·3·4 비교만 파라미터 조정으로 추가했습니다.
- 프롬프트는 실제 요청 어체로 쓰고, 계약·요구·금지는 바로 아래 복사 가능한 `.md` 하네스로 분리했습니다. 회고형 작업 기록은 0개입니다.
- code cell 12개의 `id`·`learning_objective`·`intentional_error`·`implementations` 전체 canonical JSON SHA-256은 개선 전후 모두 `a9b3697f4b1590bd3db7852614e4dec2c95aab1dd647061dbfc7a13be32c80ee`입니다.
- notebook은 55셀(코드 12, markdown 43)이며 staging `binds_cells` 집합과 정확히 같습니다. prompt 6개·harness 6개·reading 6개, `작업 기록` 0개입니다.

### DESIGN v3.1 시각자료 이관

- 난점: (13.1) 분산 최대 축과 scale 계약, (13.2) k의 다중 기준, (13.3) 좌표 모양과 이웃 보존 분리, (13.4) UMAP 미설치 실행 경계, (13.5) 예쁜 군집 반례, (13.6) query/index 원자 버전입니다.
- 표현 선택: 30개 모두 상태 전환과 감사 가능한 fixture 보존이 핵심이어서 Path A self-contained HTML로 이관했습니다. 초기 v3.1은 v2 WebP를 내장했지만, 아래 v3.3 보완에서 같은 fixture·상태 순서를 유지한 한국어 내부 플롯 73개로 교체했습니다.
- storyboard: 각 asset은 한 fixture에서 2~4개 기존 상태를 원래 순서로 전환합니다. 다음 상태의 답을 미리 표시하지 않으며, concept `visual.body_md`도 intro 뒤 상태 라벨과 정확히 같은 문단을 하나씩 둡니다.
- 관찰 뒤 판단: 13.1은 불일치 시 배포 차단, 13.2는 k 후보 보류/선택, 13.3은 절대 좌표 해석 금지, 13.4는 미실행 단계 주장 금지, 13.5는 그림만으로 승인 금지, 13.6은 query/corpus bundle 원자 전환입니다.
- `index.json`: item 30개·section별 5개 유지, type은 `frames` 30 → `interactive` 30으로 교체했습니다. 원 상태와 frame SHA-256은 `visualizations/legacy_frames_manifest.v2.json`에 보존했습니다. v2 생성기는 `src/*.v2-frames.py.bak`, WebP 73개는 `frames/`에 남겼습니다.
- 재생성: `python3 _workspace/content/ml/dimensionality-reduction/visualizations/src/migrate_frames_to_v31.py`. `/opt/homebrew/anaconda3/bin/python3 tools/viz/mathcheck.py .../visualizations` 결과 30/30 통과입니다(기본 `python3`에는 sympy가 없어 검증기 의존성을 충족하지 않음).

### refinement-critic 재검증 대응

- **13.1 실행·운영 계약 분리**: 두 고정 셀 모두 digits 전체에 `StandardScaler.fit_transform`과 `PCA.fit`을 각각 독립 실행합니다. 둘째 셀은 첫 5개 **학습행**만 `transform`하며 첫째 셀의 객체를 불러오지 않습니다. 프롬프트·하네스·bridge·lead-in에 이 사실을 명시하고, 저장 Pipeline 재사용과 새 표본 transform은 운영 목표이지만 현재 코드가 증명하지 않는다고 분리했습니다. 코드 셀 payload는 바꾸지 않았습니다.
- **상태별 수치 근거**: 30 HTML 모두 `kind:"numeric"`, 의미가 드러나는 fixture key, 순수 JS 계산, Python/SymPy ref, 현재 상태에 보이는 검증값을 갖습니다. 빈 `claims`는 0개이고 73개 상태에 73개 claim이 있습니다. 두 번 재생성한 30 HTML 합성 SHA-256은 모두 `7ca5c436755cc3a4689dee555e7aabba5c4246c27217606a74fce3baae3e8189`로 동일합니다.
- **PCA 부호**: `pca-axis-v4`는 data `[1.7,-0.6]`, axis `[0.8,0.55]`의 정규화 내적으로 `+1.061/-1.061`을 검증값 레이어와 본문 상태 설명에 표시합니다. v3.3 한국어 재렌더에서는 내부 readout도 각각 `+1.06/-1.06`으로 일치시켰습니다.
- **UMAP 두 상태**: `umap-neighborhoods-v1`은 동일 WebP 비교를 폐기하고 전용 DOM을 렌더합니다. `모사 범위`는 1단계만 실행·후반 2단계 미실행, `전체 계약`은 공식 3단계를 펼치되 후반 2단계를 `이 환경 미실행`으로 표시합니다. concept 본문에도 동일한 차이를 반영했습니다.
- **13.4 접기 없는 핵심**: kNN 다음에 지역 거리 척도→방향성 membership→fuzzy union→저차원 최적화가 이어진다는 한 문단을 주경로에 추가했습니다. 공식 계산의 세부 설명만 collapse 안에 남습니다.
- **round2 결정값 재도출**: `umap-neighborhoods-v4`는 query·세 후보 벡터에서 Euclidean/cosine 거리를 다시 계산해 argmin 후보를 1(A)/3(C)으로 판정합니다. `embedding-projection-search-v5`는 query·corpus route가 같고 선택 bundle의 encoder·PCA·index version이 모두 같을 때만 활성 version 1/2를 반환하며, 아니면 -1로 차단합니다. 두 claim에는 화면 결정값과 연결된 `value`도 봉인했습니다. 후보 A를 `[9,9]`로 변조하면 `value 1 ≠ ref 2`, switched corpus route를 OLD로 변조하면 `value 2 ≠ ref -1`로 실패하는 음성검사를 확인했습니다.

### 되돌리지 않은 경계와 남은 검수점

- digits를 원시 사진이 아닌 32×32 이진 이미지의 4×4 블록별 count로 만든 8×8 표현이라고 반복 명시했습니다.
- 13.4는 `umap-learn` 미설치이며 sklearn kNN·교육용 `exp(-d)`만 실행합니다. UMAP 좌표·성능·공식 membership strength를 실행했다고 쓰지 않습니다.
- t-SNE 실측은 좌표 `[[11.41, -13.638], [2.014, -3.074]]`, perplexity 10/30 trust `0.995/0.994`, seed overlap `0.925`, seed trust `0.995/0.994`를 유지했습니다. 이전 자료값 `0.935`, `0.994/0.994`는 현재 staging·notebook·v3.1 asset에 없습니다.
- v3.1 HTML은 정확한 chart fixture를 보존하기 위해 bitmap plot을 내장합니다. v3.3에서 plot 내부 제목·축·범례·오류 유형을 한국어로 다시 렌더했고, `PCA`·`trustworthiness`·`query` 같은 기술 용어만 원어 또는 병기로 남겼습니다.
- 이 worktree의 headless Chromium은 macOS sandbox 권한으로 실행되지 않아 wide/narrow screenshot 검수는 리더의 staging merge·asset sync 뒤 실제 레슨 화면에서 남아 있습니다. HTML 고정 높이는 wide 330px·narrow 300px stage와 540px iframe 계약으로 정적 검사했습니다.

## v3.2 장 내러티브·코드 출력 고도화 (2026-08-02)

### 여섯 절을 하나의 판단 흐름으로 연결

장 전체를 `실제로 차원을 줄이는 이유 → 보존 목표 선택 → PCA 축 → 보존량과 k → t-SNE/UMAP 이웃 관점 → 시각적 함정 → 검색 거리·drift` 순서로 다시 썼습니다. 각 절 마지막 문단은 다음 절에서 해결할 질문을 건넵니다. 13.1에는 깊이 1 접기 `장 길잡이 — 여섯 절을 이 순서로 읽는 이유`를 추가해 장 목적·여섯 절 순서·순서의 이유를 설명했습니다. 모든 절은 주경로 소제목 5개이며, 기존 visual 30개와 formula/collapse의 보호 내용을 재사용했습니다. `concept.json`과 visualizations의 index/HTML/WebP는 수정하지 않았습니다.

| 절 | main chars | collapse chars | 예상 시간 |
|---|---:|---:|---:|
| 13.1 PCA 축 | 2,478 | 221 | 14.1분 |
| 13.2 분산·복원 | 2,078 | 0 | 13.5분 |
| 13.3 t-SNE | 1,999 | 204 | 13.3분 |
| 13.4 UMAP 경계 | 1,882 | 398 | 13.1분 |
| 13.5 시각 함정 | 1,834 | 0 | 13.1분 |
| 13.6 검색·drift | 2,016 | 188 | 13.4분 |

시간식은 기존과 같은 `main chars/600 + visual 5분 + code cell 5분`입니다. 접기를 열지 않아도 여섯 절의 판단 흐름이 끊기지 않습니다.

### 12개 코드 셀과 typed outputs

- 12셀 모두 쉬운 변형 하나를 유지했고, `full_solution`마다 한국어 why/judgment 주석을 정확히 3개 넣었습니다. 함수 `neighbor_sets`와 `reconstruction_mse`에는 타입 표기를 추가했습니다.
- 모든 셀에 typed output을 추가했습니다: table 12, stream 12, image 8입니다. 표는 분산/loading, PCA score, 누적 분산·복원 MSE, t-SNE 보호 측정, kNN ID·거리·가중치, seed 안정성, 검색 후보·거리, drift 평균을 담습니다.
- 판단 차트 8개는 PCA 투영, 누적 분산·복원 오차, t-SNE 좌표 지문, perplexity 비교, kNN 반경, seed 안정성, 검색 거리, 복원 오차 drift입니다. 모두 960×560 WebP이며 alt·caption·실제 width/height·재현 source가 있습니다.
- `outputs/src/ml-13-*.py` 12개를 저장했습니다. 12개 모두 exit 0·stdout==typed stream을 확인했습니다. 그림 source 8개는 한국어 제목·축·범례를 재현하도록 렌더 레이어를 보완했으며, t-SNE 관련 3개 source는 아래 보호 경계에 따른 fixture 렌더 전용입니다.
- image source 8개를 두 번 실행했을 때 WebP SHA-256이 동일했습니다. 모든 이미지 경로와 source 경로, 선언 크기와 실제 크기가 일치합니다.
- block/slot 검증 결과 12셀 모두 `blocks == slot answers`, 각 answer가 full_solution에 정확히 한 번 존재, 문서 순서 일치입니다. staging 여섯 절의 `binds_cells` 55개는 notebook의 55셀(코드 12·markdown 43)과 순서·집합이 같습니다.

### t-SNE 측정 보호와 실행 경계

세 static_output은 round2와 byte-exact로 유지했습니다: 좌표 `[[11.41, -13.638], [2.014, -3.074]]`·trust `0.994`, perplexity 10/30의 trust `0.995/0.994`, seed overlap `0.925`·trust `0.995/0.994`입니다. 이는 sklearn 1.9에서 이미 측정·검수한 값입니다.

t-SNE 세 값은 이미 검수된 sklearn 1.9 측정 fixture로 유지합니다. 새 table·alt·caption·source에는 **“sklearn 1.9에서 측정·동결된 출력의 시각화이며 현재 재학습 결과가 아님”** 경계를 적었습니다. fixture source는 보호 수치를 그대로 출력하고 결정론적으로 렌더하며 exit 0·stdout 일치를 확인했습니다. notebook의 실제 t-SNE `full_solution` 세 개는 compile만 확인했고 이번 라운드에서 재학습 수치 PASS로 보고하지 않습니다.

### 프롬프트·하네스·읽는 법

여섯 프롬프트를 실제 요청처럼 `~해줘` 어체로 다시 썼고, 각 프롬프트 아래에 실행 계약·요구·금지를 담은 `.md` 하네스를 분리했습니다. `prompt &gt;` 6개, 하네스 6개, 작업 기록 0개입니다. bridge·reading·pitfalls는 새 typed table과 차트, PCA 독립 fit, t-SNE fixture 경계, UMAP 미실행, 검색 거리·drift 분포를 정확히 가리킵니다. 13.4 하이퍼파라미터 표의 k=2·3·4 및 반경 1.000·2.000·3.000은 `outputs/tuning/umap-neighborhoods.py`로 재계산했습니다.

### 이번 라운드에서 닫은 결함 10개

1. 여섯 절이 독립 요약처럼 끝나 장 전체 질문이 이어지지 않던 문제를 다음 질문 인계 문장으로 연결했습니다.
2. 13.1에 장 목적·여섯 절 순서·순서의 이유를 설명하는 깊이 1 접기가 없던 문제를 보완했습니다.
3. 초보자가 ‘왜 줄이는가’보다 알고리즘 용어를 먼저 만나던 순서를 실제 비용·가독성 문제에서 시작하도록 바꿨습니다.
4. PCA 분산, t-SNE 이웃, 검색 순위처럼 서로 다른 보존 목표가 한 덩어리로 읽히던 문제를 명시적으로 분리했습니다.
5. 12셀 모두 static 문자열만 있고 구조화된 측정표가 없던 문제를 table+stream으로 보완했습니다.
6. 실무 판단에 필요한 scree/복원/투영/이웃/검색 거리/drift 셀 출력 차트가 없던 문제를 8개 재현 이미지로 보완했습니다.
7. 코드 주석이 판단 이유를 설명하지 못하던 문제를 셀당 한국어 why/judgment 주석 3개로 보완했습니다.
8. 프롬프트·하네스가 새 출력 계약을 가리키지 못하던 문제를 6개 prompt/harness와 bridge/reading/pitfalls 전면 정렬로 보완했습니다.
9. UMAP 미설치인데 kNN 모사와 UMAP 실행 결과가 섞여 읽힐 위험을 본문·셀·표·하네스에서 반복 차단했습니다.
10. sklearn 1.9 보호 측정과 별도 실행 환경의 재학습값을 혼합할 위험을 fixture source·caption·notes의 버전 경계로 차단했습니다.

### 검증과 남은 약점

- `scripts/check_prose_citations.py`: unresolved citations 0.
- JSON·block anchors·binding·typed output 경로·WebP 크기·12 source stdout 검증: PASS(단, t-SNE 3개는 동결 fixture 렌더 PASS이며 재학습 수치 PASS가 아님).
- 13.4 tuning source는 정본 시각자료 환경에서 exit 0이며 k=2·3·4, 반경 1.000·2.000·3.000과 일치합니다.
- 남은 약점은 t-SNE full_solution 세 개를 이번 라운드에서 재학습 수치 검증하지 않은 점입니다. 기존 보호 측정과 UMAP 미설치 경계는 그대로 유지해야 합니다.
- 되돌리지 말 것: digits provenance, t-SNE 보호 static_output, UMAP 미설치·미실행 선언, PCA 두 셀의 독립 fit 사실, reveal_on_complete=true, round2 baseline, concept.json, visualizations 정본.

## v3.3 한국어 내부 플롯·실습 계약 보완 (2026-08-02)

### 시각자료 30개·73상태

- `render_all.py`·`render_all_b.py`·`_common.py`를 한국어 가시 문구 기준으로 보완했습니다. 제목·축·범례·오류 유형은 한국어이고 `PCA`·`t-SNE`·`trustworthiness`·`query` 같은 기술 용어만 원어 또는 병기로 남깁니다.
- Apple SD Gothic Neo를 명시적으로 등록해 `UserWarning`을 오류로 승격한 재렌더에서도 한글 glyph 누락 0건을 확인했습니다. 73개 프레임은 모두 1280×720입니다.
- 같은 fixture 값·상태 ID·순서·caption·index binding을 유지했습니다. 현재 73개 프레임은 Git HEAD의 v2 legacy WebP 73개와 SHA-256이 전부 다르고(`changed=73`, `same=0`), 30 HTML의 data URL·상태 SHA·현재 frame bytes는 73/73 일치합니다.
- `migrate_frames_to_v31.py`는 baseline 파일을 건드리지 않고 현재 staging 6절만 갱신하며, `같습니다입니다`·`잠급니다입니다` 같은 중복 종결을 만들지 않습니다.
- `tools/viz/mathcheck.py visualizations`는 30/30 통과했습니다. 대표 6개 자산을 원본 크기로 열어 한글 글꼴·제목·축·범례·오류 문구와 상하좌우 crop을 육안 확인했습니다.

### 실습 이미지 8개와 코드 이해 문서

- 8개 WebP의 내부 제목·축·범례를 한국어로 다시 렌더했습니다. 모두 960×560이고 이번 라운드 이전에 기록한 SHA-256과 8/8 다릅니다. 대표 8개를 직접 열어 glyph 깨짐·잘림이 없음을 확인했습니다.
- image source 8개와 concept frame source 73개를 재실행한 뒤 합성 SHA-256이 두 번 모두 `d4be82fa20d3f17efa9a371afe86e613ec3da95491b81bdd7d4c4389f2f385b4`로 같았습니다.
- 여섯 그룹은 `## 13.x 실습 → ### 상황 → 데이터 상황 표 → 요청` 구조입니다. 접근 표는 매 절 3개 선택지의 장점·현지 비용과 이번 선택 이유를 담습니다.
- 하네스 제목 6개를 목적이 드러나는 canonical 제목으로 바꾸고, bridge 6개에 첫 결과→둘째 fixture 전환과 **아래 셀** lead-in을 넣었습니다. reading 6개는 Python fence·정확한 text 출력 fence·명시적 판단을 갖고, pitfalls 6개는 `실수/코드·출력 모습/대신 확인할 것` 3열 표입니다.
- 13.4 tuning은 exact Python 매개변수 fence와 `변화/현지 비용/이번 판단`을 포함합니다. `umap-learn`·fuzzy graph·저차원 최적화 미실행 경계는 유지했습니다.

### 검증

- backend `validate_notebook`: 위반 0. block/slot·typed output 계약과 12 code cell ID·수치 출력은 유지했습니다.
- `check_prose_citations.py`: unresolved 0. 12개 `outputs/src`는 exit 0, typed stream과 stdout 12/12 byte-exact입니다.
- 현재 staging 6절의 `binds_cells` 55개는 notebook 55셀(코드 12·markdown 43)과 순서·집합이 정확히 같습니다.
- t-SNE 좌표·trust·seed overlap은 sklearn 1.9 보호 fixture를 그대로 렌더했으며 재학습 PASS라고 주장하지 않습니다. UMAP은 sklearn kNN·교육용 `exp(-d)`만 실행합니다.

## v3.4 읽기 코드·튜닝 결정·실수 표 보완 (2026-08-02)

- `읽는 법`의 Python fence 6개를 해당 절의 실제 `full_solution` 안에 한 번만 존재하는 연속 코드로 교체했습니다. 출력 fence는 기존 typed stream의 보호 수치를 유지했습니다.
- UMAP 경계의 tuning은 local·balanced·broad 세 설정을 같은 점·query·Euclidean metric에서 실측합니다. 이웃 ID, query 반경, 비자기 edge 수를 나란히 기록하고 **변화·대가·결정**에 따라 `NearestNeighbors(n_neighbors=3, metric="euclidean")`을 선택했습니다. 이는 sklearn kNN 모사 결정이며 UMAP 좌표·성능 측정이 아닙니다.
- 실수 표 6개의 헤더를 `실수 | 코드에서의 모습 | 증상`으로 통일하고, 세 번째 열을 확인 항목이 아닌 관찰 가능한 실패 증상으로 다시 썼습니다.
- 이미지가 있는 5개 셀의 `full_solution`을 재현 source와 byte 단위로 맞췄습니다. 한국어 제목·축·범례와 Apple SD Gothic Neo 설정만 동기화했고 slot 답·block split·static output·typed output 수치는 유지했습니다.
- `migrate_frames_to_v31.py`의 설명은 현재 73개 frame이 legacy 원본 byte가 아니라 v2 fixture provenance를 유지한 결정론적 한국어 재렌더라는 사실로 바로잡았습니다. 개념 frame·HTML 자체는 이번 보완에서 재생성하지 않았습니다.

## v3.5 파일 로딩·상위 5행 계약 보완 (2026-08-02)

### 데이터 source와 fixture 경계

- digits를 쓰는 9개 코드 셀은 모두 `load_digits(as_frame=True)`의 `frame`을 읽습니다. loader가 실제로 제공한 1,797행 × 65열을 기준으로 `pixel_0_0`~`pixel_7_7` 64열과 `target` 순서, feature `float64`, target `int64`, 결측 0건을 검사한 뒤 NumPy 배열로 넘깁니다.
- 여섯 `-situation`의 데이터 상황 표 바로 뒤에 코드 입력의 상위 5행을 추가했습니다. digits 표는 행 index·`target`·대표 pixel 5열을 보여 주며 나머지 pixel 59열을 생략했다고 명시했습니다.
- `data/umap-neighborhood-points.csv`는 UMAP 이웃 직관용 교육 fixture 5행입니다. `point_id`, `x`, `y`를 가지며 두 13.4 셀과 승인된 tuning source가 같은 파일을 읽습니다.
- `data/visual-cluster-trap.csv`는 seed 42로 생성해 물질화한 시각 함정 교육 fixture 100행입니다. 8차원 원공간·label·인위적 2D 배치를 같은 행에 두며, `outputs/src/generate-visual-cluster-trap-fixture.py`가 생성 경계를 재현합니다. 관측된 실제 데이터가 아닙니다.
- `data/tsne-map-sklearn-1.9.csv` 2행, `data/tsne-perplexity-sklearn-1.9.csv` 2행, `data/tsne-seed-stability-sklearn-1.9.csv` 1행은 이미 검수한 sklearn 1.9 출력 fixture입니다. 새 학습 표본이나 현재 환경 재학습값이 아니며, 세 raster source가 보호 수치를 코드 리터럴 대신 여기서 읽습니다.
- 모든 CSV 소비 코드는 `Path`로 경로를 고정하고 필수 열 순서·dtype·결측을 사용 전에 검사합니다. PCA 성분 수, perplexity, seed, k, `+0.05` 같은 모델·알고리즘 설정은 데이터 행이 아니므로 코드 상수로 유지했습니다.

### 동기화와 보호 계약

- 6개 그룹의 구조·프롬프트·하네스·bridge·읽는 법을 loader/CSV 계약에 맞췄습니다. 13.5 bridge는 CSV 반례 100행에서 digits loader 첫 150행으로 바뀌는 입력 경계를 명시합니다.
- 12개 셀 ID·학습목표·`intentional_error`·`reveal_on_complete=true`·typed `outputs[]`·`static_output`은 이전본과 byte-exact로 유지했습니다. 세 t-SNE 보호 출력은 좌표 `[[11.41, -13.638], [2.014, -3.074]]`, trust `0.994`, perplexity trust `0.995/0.994`, seed overlap `0.925`, seed trust `0.995/0.994` 그대로입니다.
- 12셀 모두 slot answer가 `full_solution`에 정확히 한 번 존재하고 `block_split.blocks == slot answers`, 문서 순서를 만족합니다. 여섯 reading의 Python fence도 해당 절 두 셀 전체에서 정확히 한 번 등장하는 연속 코드입니다.
- 리더의 좁은 범위 승인을 받아 `outputs/tuning/umap-neighborhoods.py` 한 파일만 같은 UMAP CSV loader로 바꿨습니다. local/balanced/broad의 ID·반경·비자기 edge와 선택 `n_neighbors=3`은 불변이며, `umap-learn`·fuzzy graph·저차원 최적화는 여전히 미설치·미실행입니다.

### 실행 검증

- sklearn 1.9.0·pandas 3.0.3·NumPy 2.5.1 환경에서 notebook 12개 `full_solution`을 실제 실행했고 stdout이 typed stream 12/12와 byte-exact였습니다. t-SNE 셀도 같은 정본 환경에서 보호 수치를 다시 냈습니다.
- `outputs/src/ml-13-*.py` 12개도 모두 exit 0·stdout byte-exact였습니다. 출력 WebP 8개는 이전본과 8/8 byte-identical해 이미지 의미·크기·fixture를 보존했습니다.
- backend `validate_notebook`은 위반 0건입니다. CSV 생성기를 두 번 실행해 100행 fixture의 bytes가 재현되는지 확인하고, tuning source는 k=2·3·4 반경 1.000·2.000·3.000 및 최종 k=3을 다시 출력했습니다.

### 되돌리지 말 것

- digits의 8×8 block-count provenance와 64 feature + target DataFrame 계약, 여섯 상위 5행 표와 59열 생략 고지.
- 다섯 CSV의 행·열·fixture 성격, CSV path·필수 열·dtype·결측 검사, 13.5의 CSV→digits bridge.
- t-SNE 보호 수치와 output fixture 경계, UMAP 미설치·미실행 경계, 모델·알고리즘 상수의 코드 유지.
- 셀 ID·학습목표·typed outputs·static output·이미지 의미·slot/block 동작·`reveal_on_complete=true`.
