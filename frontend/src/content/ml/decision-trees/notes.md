# decision-trees — notes (검수자용)

6장 결정트리 (자료: `ssenbai_학습자료/기계학습/chapters/06_결정트리/`, 읽기 전용). L3 · slug `decision-trees` · prerequisites `ml.logistic-regression`.

## 데이터 카드 (자료 라이선스 결정 인용)
- 맥락: **UCI Bank Marketing** 사전 접촉 성공 예측. 코드 행은 모두 **출처를 분리한 고정 교육용 fixture**(자료 README 계약) — 실제 UCI 행을 재배포하지 않는다.
- 계약: 통화 지속 시간 `duration`은 통화 후에만 확정되므로 **사전 예측 feature에서 명시적으로 제외**(자료 데이터·배포 계약). 개념 본문(6.1·6.2·6.5·6.6)과 gate 시각자료에서 이 규칙을 반복 강조.
- 합성 데이터: 6.3(`make_classification` seed 42, n=240)·6.5(`np.random.default_rng(42)`, n=500)는 자료 그대로의 결정론 시드. 6.3 mosaic 시각자료는 개념 예시용 2D `make_classification(seed=7)` — 코드 셀과 별개의 시각 전용 fixture임을 프레임 캡션·본문에 한정.
- 스택: scikit-learn 1.6.1·NumPy·pandas만 사용(자료). 실측은 아래 환경(sklearn 1.9.0)에서 재현.

## 실측 재현 커맨드
- 환경: `tools/viz/.venv` (py3.13.3 / numpy2.5.1 / pandas3.0.3 / **sklearn1.9.0** / xgboost3.3.0).
- 각 셀 `full_solution`을 독립 파일로 저장 후 `tools/viz/.venv/bin/python <cell>.py` 실행, stdout을 `static_output`과 문자 단위 비교.
- 전 12셀 셀별 **독립 실행**(자료가 각 실습 자기완결로 설계 — 연속 실행 아님). 12/12 PASS.

## 자료 대비 보정 사항
- **static_output 실측 = 자료값 (전 12셀 일치)**. 자료는 sklearn 1.6.1로 검증했으나 실행 환경 sklearn 1.9.0에서도 12셀 모두 stdout이 자료와 **문자 단위 동일** — 본문 수치 보정 불필요. (재측정 결과를 채택 값으로 확정.)
- **stack enum 매핑(하드 규칙 적용, 판단 지점)**: 자료는 12셀 모두 `stack: python`으로 coarse 선언. 브리프 §3 "그 셀이 배우는 최상위 라이브러리" 우선순위(sklearn>xgboost>pandas>numpy>python)를 적용해 실제 import 기준으로 매핑:
  - `numpy`: `ml-06-02-impurity`(순수 numpy 불순도 계산).
  - `pandas`: `ml-06-06-monitor`(pandas 로그 집계, sklearn 미사용).
  - `sklearn`: 나머지 10셀(DecisionTree/pipeline/permutation 등).
  - `role`은 자료값 그대로 전 셀 `practice`(자료가 scratch로 선언한 셀 없음 — numpy impurity 셀도 practice).
- **블록 계약**: 12셀 모두 인라인 3슬롯(s1·s2·s3). 자료의 s1/s2/s3 의미 단위를 full_solution 내 **verbatim 연속 substring**으로 확정 — blocks==slot answers, 각 answer count==1(앵커 유일), 문서 순서. 자료 계약 위반 없음(경계 보정 불필요).
- **트리 스크래치 금지 준수**: 원리는 6.2 impurity 셀(numpy 불순도 공식)까지만 노출하고 트리 성장 자체는 sklearn API로 관찰(ml-track §7). sklearn을 numpy로 재현하는 셀 없음.
- 훅: 6개 절 모두 자료의 `어디에 쓰이나요?` 문면을 글자 그대로 첫 flow 블록으로 이관. 자료에 훅 라벨 없는 창작 없음.
- formula 블록: 자료가 수식을 준 6.2(Gini `G=1-Σp²`·entropy `H=-Σp log₂p`·gain), 6.3(cost-complexity `R_α(T)=R(T)+α|T̃|`)에만 추가. 나머지 절은 수식 미제공 → formula 0(억지 생성 안 함).

## viz 렌더 대장 (설계안 id ↔ 렌더 산출) — 30/30 전량 렌더
| 절 | 설계안(자료) | viz_id | type | states | 렌더 |
|---|---|---|---|---|---|
| 6.1 | V1 노드 해부도 | node-anatomy | frames | 1 | frames/node-anatomy/*.webp |
| 6.1 | V2 2D 직각 분할 | axis-parallel-split | frames | 2 | frames/axis-parallel-split/*.webp |
| 6.1 | V3 한 고객의 경로 | customer-path-highlight | frames | 2 | frames/customer-path-highlight/*.webp |
| 6.1 | V4 계산 경로와 인과 | path-vs-causal-arrow | frames | 2 | frames/path-vs-causal-arrow/*.webp |
| 6.1 | V5 사전 feature 문 | pre-feature-gate | frames | 1 | frames/pre-feature-gate/*.webp |
| 6.2 | V1 Gini 파라볼라 | gini-parabola | frames | 1 | frames/gini-parabola/*.webp |
| 6.2 | V2 Gini·entropy 중첩 | gini-entropy-overlay | frames | 1 | frames/gini-entropy-overlay/*.webp |
| 6.2 | V3 저울 위의 두 자식 | weighted-children-scale | frames | 2 | frames/weighted-children-scale/*.webp |
| 6.2 | V4 임계값 스캔 | threshold-scan-impurity | **interactive** | — | threshold-scan-impurity.html |
| 6.2 | V5 동률 분기 부채꼴 | tie-split-fan | frames | 2 | frames/tie-split-fan/*.webp |
| 6.3 | V1 깊이별 영역 모자이크 | depth-region-mosaic | frames | 3 | frames/depth-region-mosaic/*.webp |
| 6.3 | V2 성장 제어 레버 | growth-control-levers | frames | 3 | frames/growth-control-levers/*.webp |
| 6.3 | V3 alpha 가지치기 | alpha-pruning-steps | frames | 3 | frames/alpha-pruning-steps/*.webp |
| 6.3 | V4 성능-복잡도 파레토 | performance-complexity-pareto | frames | 1 | frames/performance-complexity-pareto/*.webp |
| 6.3 | V5 라벨 하나로 바뀐 트리 | one-label-changed-tree | frames | 2 | frames/one-label-changed-tree/*.webp |
| 6.4 | V1 결측 사유 네 가지 | four-missing-reasons | frames | 1 | frames/four-missing-reasons/*.webp |
| 6.4 | V2 범주 선택판 | category-encoding-board | frames | 2 | frames/category-encoding-board/*.webp |
| 6.4 | V3 하나의 파이프 | one-pipeline-train-serve | frames | 1 | frames/one-pipeline-train-serve/*.webp |
| 6.4 | V4 한 행 전후 트리 diff | one-row-tree-diff | frames | 1 | frames/one-row-tree-diff/*.webp |
| 6.4 | V5 데이터 품질 계기판 | data-quality-dashboard | frames | 1 | frames/data-quality-dashboard/*.webp |
| 6.5 | V1 MDI 누적 영수증 | mdi-cumulative-receipt | frames | 1 | frames/mdi-cumulative-receipt/*.webp |
| 6.5 | V2 signal·noise 경주 | signal-vs-noise-race | frames | 2 | frames/signal-vs-noise-race/*.webp |
| 6.5 | V3 중요도→인과 차단 | importance-causal-block | frames | 2 | frames/importance-causal-block/*.webp |
| 6.5 | V4 global/local 두 창 | global-local-windows | frames | 1 | frames/global-local-windows/*.webp |
| 6.5 | V5 중요도 심의 체크리스트 | importance-review-checklist | frames | 1 | frames/importance-review-checklist/*.webp |
| 6.6 | V1 model→policy gate | model-to-policy-gate | frames | 1 | frames/model-to-policy-gate/*.webp |
| 6.6 | V2 다중 서명 심의표 | multi-sign-review-matrix | frames | 1 | frames/multi-sign-review-matrix/*.webp |
| 6.6 | V3 가독성 예산 계기판 | readability-budget-gauges | frames | 1 | frames/readability-budget-gauges/*.webp |
| 6.6 | V4 사람 승인과 복구 로프 | human-approval-rollback-rope | frames | 1 | frames/human-approval-rollback-rope/*.webp |
| 6.6 | V5 정책 운영 계기판 | policy-ops-dashboard | frames | 1 | frames/policy-ops-dashboard/*.webp |

- 표현 판단: 29개는 정적/상태 비교(frames, 1280×720, 프레임 내 한글 0 — 라벨/alt는 index.json·본문). 1개(6.2 V4 임계값 스캔)만 결정론 SVG interactive — cutoff 슬라이더↔가중 Gini·entropy 동기 변화가 학습 포인트 그 자체(브리프 §4). Math.random·Date·네트워크·외부참조 0, 초기 상태 cutoff=3(가중 불순도 0) 정적 스냅샷 성립.
- 실측이 들어간 프레임(수치 정본): depth-region-mosaic(실 fit)·performance-complexity-pareto(셀5·6 값)·alpha-pruning-steps(nodes 47/27/9)·one-label-changed-tree·one-row-tree-diff(root 3.5→2.5)·mdi-cumulative-receipt(실 트리 감소량→MDI 0.971/0.029)·signal-vs-noise-race(0.501/0.499, 0.236/0.041)·global-local-windows(246/443 path)·policy-ops-dashboard(override 0.333 invalid 0.167 age 42.5).

## 판단 지점 (사람 검수 인계)
1. **stack enum 매핑**: 자료의 균일 `python` 선언 대신 top-library 우선순위를 적용했다(위). 검수자가 "자료 문자 그대로 python 유지" 정책을 원하면 10셀을 python으로 되돌려야 하나, 그 경우 sklearn 학습 셀이 python으로 표기되어 오해 소지 — 현 매핑 권장.
2. **6.1 axis-parallel-split·6.3 depth-region-mosaic는 개념 예시용 시각 fixture**(코드 셀의 실 트리와 별개 데이터). "코드 출력 임계값 고정" 원칙을 축 정렬 개념 전달로 대체했다(대각선 불가·영역 분할 개념 우선). 프레임/본문에 illustrative임을 한정했으나 검수 확인 필요.
3. **인과 경계**: 6.1·6.5 본문·시각자료에서 경로/중요도를 인과로 과장하지 않도록 "차단" 표현을 반복. 자연어 설명 발행 시 인과 금지 표현 검사 유지 권고(자료 하네스 계약).
4. **6.4/6.6 운영·심의 절은 코드 0 flow 다수**(워크플로 절 — 코드-출력 리듬이 아니라 판단 서사). visual 5·formula 0이 정당(ml-track §9b-1 워크플로 절 면제).
5. assessment/골든/applied 미저작(v2 정책·F-QUIZ 미구축). manifest 4개만.

## 자료 대비 누락 계수
- 절: 6/6 · Flow: 60/60(절당 10) · 실습: 12/12 · 설계안: 30/30 (전량 렌더).

## v2 표준 개선 (2026-07-24)

tools/viz DESIGN.md v2 기준으로 레슨을 재정비했다. frames 29종 44장을 vizstyle.py v2 팔레트(Paper & Ink)로 클라우드 재렌더해 전량 교체했고, 인터랙티브 threshold-scan-impurity.html을 v2 완전판(영문 전용, --viz-* 토큰 :root, cut 1–5 스텝 버튼, Gini/entropy readout 카드, 고정 fixture 0 0 0 1 1 1 결정론)으로 전면 재작성했다(파일명·id 유지, chromium pageerror 0 확인). index.json 인터랙티브 항목의 sandbox를 표준 키(allow-scripts, default-src 'none' CSP, max_height_px 520)로 보강했고 외부 참조 0건·allow-same-origin 금지 게이트를 통과했다. 본문 차분 결과 08장 md에는 '주경로와 심화' 콜아웃·(심화) 소제목이 없어 concept.json 이식 대상이 0절이었다. 프론트(src/content·public frames·assets.ts) 동기화 및 content_version 2 반영.
