# notes.md — ml.problem-design (기계학습 1장: 문제 설계)

저작 표준: ml-track.md v2(단일 구성 `variants.easy`·훅 `어디에 쓰이나요?`·viz 전량 렌더·assessment 제외).
정본 자료: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/01_기계학습_문제_설계/`(읽기 전용).
상태: `in_review`. 커버리지: 6절 / Flow 72 / 실습 12 / 시각 설계 36 = 전량 반영.

## 1. 데이터 카드 (자료 README·data 메모의 라이선스 결정 준수)

| 데이터 | 이 장의 사용 | 권리·주의 | 이 레슨에서의 취급 |
|---|---|---|---|
| UCI Bike Sharing | 1.2 시간별 예측 계약 맥락 | 공식 저장소 라이선스·인용 조건 최종 재확인 필요 | 필드 구조·시간 맥락만 참고. 화면 대여소 단위·시간은 교육용 가정으로 표시. |
| NYC TLC Yellow Taxi | 1.2 승·하차 시점·필드 가용성 | 공식 데이터 사전 필드 구조 사용, 값은 교육용 fixture | 실습 `ml-01-02-field-availability`의 레코드는 교육용 고정값(실제 운행 아님). |
| UCI Online Retail II | 1.3·1.6 출력 유형·재구매 기준선 | CC BY 4.0, DOI `10.24432/C5CG6D` | 1.3 라벨·1.6 12행은 맥락 참고 **합성 fixture**(실제 관측값 아님, 화면·본문에 명시). |
| Palmer Penguins | 1.5 레이블 없는 탐색·스케일 | 데이터 CC0; 공식 삽화는 별도 자산이라 재배포하지 않음 | 실습 2개는 **실제 9행 스냅샷**(`data/ch01/palmer_penguins_rows_1_10_complete.csv`, 원행 1·2·3·5·6·7·8·9·10) 사용. canonical 333행 CSV SHA-256 `030331f9…723c8`은 자료에 기록되어 있으나 이 레슨에는 미포함. |
| Open Images V7 | 1.4 class·box·mask 설계 | annotation CC BY 4.0(Google LLC), 이미지 개별 CC BY 2.0 상태 landing page 재검증 필요 | 실제 이미지 자산 `pending` — 1.4 시각자료는 **교육용 도식**으로 대체(아래 §5 판단 지점). |

## 2. 실측 재현 (하드 규칙 — 전 셀 실행)

- 실행기: `/Users/hobongs/Desktop/SsenbAI/tools/viz/.venv/bin/python` (py3.13.3 / numpy2.5.1 / pandas3.0.3 / sklearn1.9.0 / xgboost3.3.0 / matplotlib3.11.0).
- 각 실습은 자기완결(셀별 독립 실행). 12/12 셀 실행 → `static_output` **문자 단위 일치**. 자료의 참고 static_output과 모두 동일 → 실측으로 인한 본문 수치 보정 없음.
- 재현 커맨드(예): `.venv/bin/python <셀 full_solution>.py`. 12개 셀의 full_solution을 파일로 저장해 각각 실행, stdout을 그대로 `static_output`에 채택.
- 시각자료 frames 재렌더: `src/{viz_id}.py`를 위 venv python으로 실행(§5 대장). 결정론(하드코딩·시드 고정).

## 3. 자료 대비 보정 (내용 불변, 경계/메타만 — 블록 계약 준수)

### 3a. 슬롯 경계 보정 (블록 계약: slot answer = full_solution의 유일 부분문자열)
자료의 `단일 블록 구성` 슬롯 일부가 full_solution의 **여러 줄 표현을 한 줄로 접거나 들여쓰기를 생략**해,
슬롯 문자열이 full_solution의 부분문자열이 아니었습니다. 내용은 그대로 두고 경계(줄바꿈·들여쓰기)만
full_solution과 일치하도록 보정했습니다. 보정 셀:

- `ml-01-02-field-availability` s1: `available = [...]` 한 줄 → full_solution의 4줄 컴프리헨션으로 복원.
- `ml-01-03-three-targets` s1·s2: dict/list 컴프리헨션을 자료의 한 줄 표기 → full_solution 여러 줄로 복원.
- `ml-01-04-box-to-pixels` s1: `return [...]` 한 줄 + 들여쓰기 생략 → 함수 본문의 4/8칸 들여쓰기·여러 줄 복원.
- `ml-01-04-instance-to-semantic` s1: `semantic = [...]` 한 줄 → 3줄 컴프리헨션 복원.
- `ml-01-05-scale-neighbor` s1·s2: `scale` return과 `scaled_nearest = min(...)` 한 줄 → 여러 줄 복원.
- `ml-01-05-anomaly-candidate` s1: `deviations = {...}` 한 줄 → 3줄 복원.
- `ml-01-02-error-cost` s2 / `ml-01-06-error-cost` s1: 함수 본문 슬롯의 4칸 들여쓰기 복원.

검증(자동): 12/12 셀에서 (a) 각 slot answer가 full_solution에 정확히 1회 등장, (b) 슬롯이 문서 순서(비겹침),
(c) block_split.blocks == slot answers, (d) 슬롯 자리 표시 후 재삽입 == full_solution. 스크립트 `nb_build.py`가 강제.

> 참고: 이 셀들은 **부분 빈칸(일부 줄만 슬롯)** 단일 구성이므로 `''.join(blocks)==full_solution`(전체 재구성형)
> 은 성립하지 않습니다(정상). 계약은 "template + blocks == full_solution"이며 위 (a)~(d)로 검증했습니다.

### 3b. 셀 메타 보완 (자료가 명시하지 않은 항목)
자료 1.4의 두 실습에는 `cell id`/`stack`/`role`이 명시되지 않았습니다(다른 절은 명시). 절 명명 규칙
`ml-01-0N-<slug>`을 따라 `ml-01-04-box-to-pixels`·`ml-01-04-instance-to-semantic`로 부여, 나머지 실습과
동일하게 `stack: python` / `role: practice` / `intentional_error: false`로 채웠습니다. 검수 확인 요망.

### 3c. 훅 라벨 형식
자료 1.6은 `> **어디에 쓰이나요?** 신규 모델의…`(대시 없음)입니다. 전 절 일관성을 위해 표준 스팬 형식
`> <span data-color="emphasis">**어디에 쓰이나요?**</span> — …`로 통일했습니다(문면 텍스트는 자료 그대로).

### 3d. 자료 밖 내용
창작 없음. 본문은 자료 Flow 시퀀스 전사입니다. 자료가 URL·DOI를 본문에 노출한 부분은 concept 산문에서
citations(내부 전용, 학습자 미표시) 규칙에 따라 과도한 링크 노출을 줄이고 데이터 카드로 이관했습니다.

## 4. 단일 구성 정책 (ml-track v2)

- 전 12셀 = `implementations:[{stack:"python", role:"practice", variants:{"easy":{...}}}]`. medium/hard·distractor 없음.
- `reveal_on_complete`는 자료 값 그대로 `true`(자료 전 셀 true). `hints`는 자료 `hint` 1개 → 단일 원소 배열.
- stack 매핑: 자료 전 셀 `stack: python`(결합 표기 없음) → enum `python` 그대로. sklearn/xgboost/pandas/numpy 미사용
  (1장은 문제 설계 개념 장 — 표준 라이브러리만으로 원리 노출; ml-track §7의 "억지 실무 스택" 회피).

## 5. 시각자료 렌더 대장 (설계안 36 ↔ 렌더 산출 36 — 전량)

| 절(bound_section) | 설계 | viz id | 유형 | 상태/파일 |
|---|---|---|---|---|
| when-ml-is-needed | V1 | rule-vs-model-policy-change | frames | policy-v1/v2/v3 |
| when-ml-is-needed | V2 | question-shapes-evidence | frames | summarize/effect-estimate/predict |
| when-ml-is-needed | V3 | adoption-value-map | interactive SVG | .html |
| when-ml-is-needed | V4 | ml-readiness-gate | interactive SVG | .html |
| when-ml-is-needed | V5 | problem-routing-evidence-matrix | interactive SVG | .html |
| prediction-unit-target-cost | V1 | vague-request-to-contract | interactive SVG | .html |
| prediction-unit-target-cost | V2 | events-to-one-row | frames | training-row/serving-row |
| prediction-unit-target-cost | V3 | observation-prediction-timeline | interactive SVG | .html |
| prediction-unit-target-cost | V4 | label-maturity-board | interactive SVG | .html |
| prediction-unit-target-cost | V5 | train-serving-twin-schema | frames | aligned/time-violation |
| prediction-unit-target-cost | V6 | misjudgment-cost-decision-map | interactive SVG | .html |
| regression-classification-ranking | V1 | one-request-three-outputs | frames | number/class-prob/ranking |
| regression-classification-ranking | V2 | ledger-to-three-targets | frames | regression/classification/ranking |
| regression-classification-ranking | V3 | regression-error-numberline | frames | absolute/squared |
| regression-classification-ranking | V4 | probability-to-action-rail | interactive SVG | .html |
| regression-classification-ranking | V5 | grouped-ranking-board | interactive SVG | .html |
| regression-classification-ranking | V6 | exposure-vs-purchase-log | frames | transaction-ledger/exposure-log |
| regression-classification-ranking | V7 | output-conversion-info-loss | frames | amount/class/rank |
| one-image-four-problems | V1 | four-outputs-one-image | frames(도식) | classification/box/detection/segmentation |
| one-image-four-problems | V2 | label-loses-location | frames(도식) | label-only/location-unknown |
| one-image-four-problems | V3 | box-coordinate-system | frames | normalized/pixel |
| one-image-four-problems | V4 | detection-iou | frames | candidate-a/b/c |
| one-image-four-problems | V5 | semantic-vs-instance-mask | frames(도식) | original/semantic/instance/outline |
| one-image-four-problems | V6 | annotation-cost-vs-action | frames | label/box/mask |
| learning-without-labels | V1 | labels-hidden-scatter | frames(도식) | labeled/hidden |
| learning-without-labels | V2 | clustering-assumptions | frames(도식) | distance-kmeans/density-dbscan/k-compare |
| learning-without-labels | V3 | scaling-changes-neighbor | frames(실데이터 9행) | raw-units/scaled |
| learning-without-labels | V4 | projection-preserves-what | frames(도식) | pca/tsne/tsne-seeds |
| learning-without-labels | V5 | anomaly-to-review | frames | case-error/case-rare-normal/case-group-diff |
| baselines-and-success-criteria | V1 | baseline-ladder | interactive SVG | .html |
| baselines-and-success-criteria | V2 | twelve-customer-strip | frames(실 fixture) | majority/rule-30 |
| baselines-and-success-criteria | V3 | confusion-to-cost | interactive SVG | .html |
| baselines-and-success-criteria | V4 | threshold-capacity-cost | interactive SVG | .html |
| baselines-and-success-criteria | V6 | time-split-embargo | frames | gap-none/gap-30 |
| baselines-and-success-criteria | V5 | release-gate-pipeline | interactive SVG | .html |
| baselines-and-success-criteria | V7 | overall-vs-subgroup | frames | overall/subgroups |

- frames 23종 · interactive SVG 13종. frames는 프레임 내 한글 없음(ASCII·mathtext), 다중 상태 1280×720 고정, `.webp`.
  SVG는 자체완결·결정론(Math.random·Date·네트워크·외부 참조 0), Paper&Ink 토큰 인라인, sandbox는 index.json 선언.
- 표현 판단(정적/상태 비교 → frames, 조작-반응 → SVG)은 자료의 `제작 후보`를 존중하되 학습 포인트 기준으로 정했습니다.

## 6. 사람 검수 인계 — 판단 지점

1. **1.4 Open Images 자산 pending → 교육용 도식 대체(중요).** 자료가 실제 `ImageID`를 확정하지 않았고
   이미지 개별 라이선스 재검증을 요구합니다(README 데이터·권리 메모). 실제 사진을 지어내지 않기 위해
   1.4의 이미지 기반 시각(four-outputs-one-image·label-loses-location·semantic-vs-instance-mask 등)은
   **추상 도식**으로 렌더했고 본문 body_md/alt에 "교육용 도식, 최종본은 검수된 Open Images 자산으로 교체"를
   명시했습니다. 자산 gate 통과 후 실제 이미지로 교체 필요. box-coordinate-system·detection-iou는 자료의
   교육용 fixture 좌표라 값 자체는 확정적입니다.
2. **1.5 Palmer Penguins 333행 스냅샷 미확보 → 산점도 도식 대체.** scaling-changes-neighbor는 자료가 제공한
   실제 9행으로 정확히 렌더했으나, labels-hidden-scatter·clustering-assumptions·projection-preserves-what는
   333행/종 라벨/sklearn 결과가 필요합니다. 데이터 미확보로 **개념 도식**(하드코딩 합성 점군)으로 대체하고
   body_md/alt에 명시했습니다. 검수된 333행 스냅샷 확보 시 실제 PCA/t-SNE/KMeans/DBSCAN 결과로 교체 권장.
3. **합성 fixture 명시.** 1.3 라벨·1.6 12행·비용 가정(FN=10/FP=2)·1.6 하위 집단 건수는 자료가 합성으로 규정한
   교육용 값입니다. 실제 UCI 관측값·성능으로 오인되지 않도록 본문에 표시했습니다.
4. **셀 id/메타 보완(§3b) 승인 요청.** 1.4 두 실습 id·stack·role은 저작자가 규칙에 따라 부여했습니다.
5. **assessment 미포함(정책).** ml-track v2·자료 정책에 따라 문항·퀴즈는 이 단계에서 제작하지 않았습니다.
   lesson.json manifest에 assessment 선언 없음. 개념 태그(자료의 `ml.problem-definition` 등)는 assessment
   저작 단계에서 커리큘럼 개념 사전과 대조해 확정 필요.
6. **prerequisites/related_lessons 비움.** 1장은 트랙 첫 레슨이며 자료 흐름이 가리키는 후속 장(3·11·12~14·17장,
   CV 과목)은 아직 실재 레슨이 아니므로 `related_lessons` 키를 생략했습니다(스텁 금지 규칙).
7. **육안 검수 필요.** frames의 디자인 정합(화이트 캔버스·잉크·단일 블루)·한글 부재, SVG의 결정론·조작 UX는
   게이트가 파일 실재/규격만 검사하므로 사람 검수가 최종 확인합니다.

    ## 2026-07-24 · 에듀테크 2차 개선 차분 적용 (ssenbai_학습자료 개선본 → 파일럿)
    
    - 1.1(when-ml-is-needed): '기계학습은 여러 도구 중 하나 — 안 쓰기(a)/홀로(b)/조합(c)' 블록을 한 줄 정리 앞에 신설. (c)는 고객문의·문서QA·제조검사 3사례로 규칙→ML→LLM/CV→사람 조합 감각을 조기 배양(15장 통합 장 예고).
    - 1.2(prediction-unit-target-cost): 상단에 '주경로와 심화' 안내 콜아웃 삽입, '문제 계약은 파이프라인까지'를 (심화) 표기 — 첫 학습 인지 부하 완화(feature store·as-of·재처리는 심화).
    - 1.4 교체: one-image-four-problems(이미지 4문제)는 CV 과목 이관 판정에 따라 제거하고 same-data-different-outputs(같은 표 데이터의 회귀·분류·순위·이상 점수 출력 계약)로 대체. 구 섹션/셀 2개/viz 6개는 cv-transfer-*.bak.json에 보존(frames 자산 파일은 폴더에 유지, CV 레슨 저작 시 이관).
    - 신규 셀 2개(ml-01-04-score-to-class-rank practice / ml-01-04-threshold-loses-distance scratch): ML 트랙 단일 변형(easy) 규칙(4차 개정) 적용, static_output 실행 대조 PASS. 새 1.4는 대응 viz 없음(리부트 슬롯 — DESIGN v2 게이트에 따라 신규 시각자료는 후속 제작).
    - 후속(사람 검수·별도 라운드): what-is-machine-learning 5분 오리엔테이션 축소, 18→15장 커리큘럼 재편(레슨 순서·prerequisites), 시각자료 리부트 제작.
    

## 2026-07-24 · 1장 시각자료 v2 전면 개선 (DESIGN v2 적용)

- frames 19종 46장: v2 Paper&Ink 팔레트로 전량 재렌더(클라우드 matplotlib, src의 구팔레트 hex는 v2로 치환 후 실행). 스크린샷 검수 표본 PASS.
- 인터랙티브 신규/재작성 5종(영문 전용·tokens 준수·각진 기하): ml-readiness-gate(조건 토글+VETO 판정), output-contract-explorer(1.4 신규 — 같은 표 4출력 계약), problem-routing-evidence-matrix(사례×증거→경로), threshold-capacity-cost(임곗값·비용·조사용량 초과 경고), ml-role-router(1.1 (c)조합 감각 — 규칙 거부권→ML 점수→정책→FAQ/LLM/사람).
- 나머지 인터랙티브 8종: v2 팔레트·라디우스 리스킨(잔존 구팔레트 0). 내부 한글 라벨의 영문 전용 재작성은 후속 라운드(재작성 시 신규 5종 문법으로 통일).
- index.json +2(output-contract-explorer, ml-role-router), concept.json에 대응 visual 블록 2개 바인딩(1.4 code 앞 / 1.1 도구감각 블록 뒤). 참조 무결성·자산 실재 검증 PASS.
