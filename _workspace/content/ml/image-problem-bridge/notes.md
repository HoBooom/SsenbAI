# 16장 이미지 문제 브리지 — 저작 notes (검수자용)

레슨 slug: `image-problem-bridge` · track ml · level L5 · status `in_review`.
자료 정본: `/Users/hobongs/Desktop/ssenbai_학습자료/기계학습/chapters/16_이미지_문제_브리지/` (읽기 전용).

## 1. 데이터 카드 (자료 라이선스 결정 인용)

- **Open Images V7** — annotation은 Google LLC **CC BY 4.0**, 이미지 목록은 **CC BY 2.0으로 listed**되지만 asset별 재검증 필수(라이선스 매트릭스 16장 행).
- 이 레슨은 **실제 Open Images 이미지·annotation 행을 다운로드·임베드하지 않는다.** 모든 box·mask 수치는 **명시된 고정 합성 fixture**이며 Open Images pixel로 제시하지 않는다(자료 README 권리·데이터 경계).
- 실제 asset 번들 게이트: exact `ImageID`·landing URL·author·개별 이미지 license·privacy를 사람이 행 단위로 확인해야 하며, 하나라도 미확인이면 thumbnail·crop도 번들하지 않는다. 얼굴·미성년자·번호판·상표·민감 장소 회피.
- **HOG+SVM 기준선** — sklearn 내장 `load_digits`(8×8) + **scikit-image 0.25.2** `hog`/`resize`/`measure.label` 오프라인 기준선. Open Images나 실제 서비스 성능이 아니다([scikit-image HOG 공식 예시] current API).

## 2. static_output 실측 (하드 규칙 준수)

- 실행기: `tools/viz/.venv/bin/python` (py3.13 / numpy 2.5.1 / sklearn 1.9.0).
- **scikit-image 0.25.2를 이 venv에 설치**해 4개 skimage 의존 셀(`ml-16-04-components`, `ml-16-04-mask-resize`, `ml-16-06-hog-feature`, `ml-16-06-hog-svm`)을 실측했다. 설치 커맨드: `tools/viz/.venv/bin/pip install "scikit-image==0.25.2"`.
- 전 12셀 `full_solution`을 독립 실행해 문자 단위로 채택. **자료 static_output과 전 셀 일치**(보정 0건).
- 재현: 각 셀의 `full_solution`을 위 venv로 `python -c "<code>"` 실행. HOG 셀은 `first_sum 8.413` / `first_head [0.5, 0.5, 0.5, 0.5, 0.0, 0.0]` / `accuracy 0.818` / `first10 [1, 0, 9, 1, 5, 6, 7, 9, 1, 5]`를 재현.
- **판단 지점(사람 검수 인계):** HOG 출력값(`first_sum`, `first_head`, `accuracy 0.818`, `first10`)은 **scikit-image 버전에 민감**하다. 발행 CI venv의 skimage 버전이 0.25.2와 다르면 이 네 셀의 static_output을 그 버전에서 재확인해야 한다.

## 3. 블록 계약 보정 (내용 불변·경계만)

자료 실습은 인라인 부분빈칸형(slots s1~s3, blocks==slot answers). 계약 검증 결과:

- **line-continuation 정합 보정(4셀):** 자료 `full_solution`이 일부 문장을 두 줄로 접었으나 대응 slot answer는 한 줄이라 앵커(substring count==1)가 성립하지 않았다. `full_solution = header + "\n".join(slots)`로 재구성해 각 slot answer가 full에 **정확히 1회** 등장하도록 경계를 맞췄다(공백만 변경, 실행 출력 불변 — 실측으로 확인). 대상 문장:
  - `ml-16-01-mask-box` s3 — `box = [...]` (자료 2줄 → 1줄)
  - `ml-16-03-nms` s3 — `order = np.array([...])` (자료 2줄 → 1줄)
  - `ml-16-05-average-precision` s2 — `precision = np.cumsum(...) / (...)` (자료 2줄 → 1줄)
  - `ml-16-06-hog-svm` s2 — `features = np.array([...])` (자료 4줄 → 1줄)
- 나머지 8셀은 자료 blocks가 그대로 계약을 만족(멀티라인 slot이 full의 멀티라인과 동일).
- `block_split.blocks == slots[].answer`(집합·순서), 슬롯 문서 등장 순서, 앵커 유일 — F-verify ④ 전 셀 통과.

## 4. stack enum 매핑 (§5 하드 규칙)

자료는 12셀 stack을 모두 `python`으로 표기했으나, §5 하드 규칙("그 셀이 배우는 최상위 라이브러리 단일 enum")에 따라 실제 import 기준으로 매핑:

| cell | 실제 라이브러리 | 매핑 stack |
|---|---|---|
| ml-16-01-box-coordinates | numpy | `numpy` |
| ml-16-01-mask-box | numpy | `numpy` |
| ml-16-02-softmax | numpy | `numpy` |
| ml-16-02-confusion | numpy+sklearn | `sklearn` |
| ml-16-03-iou | (stdlib only) | `python` |
| ml-16-03-nms | numpy | `numpy` |
| ml-16-04-components | numpy+skimage(미등록) | `numpy` |
| ml-16-04-mask-resize | numpy+skimage(미등록) | `numpy` |
| ml-16-05-mask-metrics | numpy | `numpy` |
| ml-16-05-average-precision | numpy | `numpy` |
| ml-16-06-hog-feature | numpy+sklearn+skimage | `sklearn` |
| ml-16-06-hog-svm | numpy+sklearn+skimage | `sklearn` |

- role은 자료값 `practice`(전 셀). intentional_error 전 셀 `false`.
- `reveal_on_complete`는 **자료값 그대로 `true`**(ml-authoring-spec-v2 "자료의 값 그대로"가 ml-track v2 헤더의 `false`보다 우선). hints는 자료 `hint` 단일 배열.
- 구성: 단일 `variants: {"easy": {...}}` (v2 정책). distractor·medium·hard 미저작.

## 5. viz 렌더 대장 (자료 Vn ↔ viz_id ↔ 상태 수)

전부 `type:"frames"` matplotlib 사전 렌더(1280×720, webp, 프레임 내 한글 0, 단일 블루/오렌지 팔레트). src는 `visualizations/src/{viz_id}.py`(공용 헬퍼 `_viz_common.py` import). **42 설계안 = 42 렌더(전량)**, 총 113 프레임.

| 절 | 자료 V | viz_id | 상태 수 | 상태 |
|---|---|---|---|---|
| 16.1 | V1 | image-annotation-class-box-mask-v1 | 2 | linked, broken |
| 16.1 | V2 | image-annotation-class-box-mask-v2 | 3 | positive, negative, unverified |
| 16.1 | V3 | image-annotation-class-box-mask-v3 | 2 | normalized, pixel |
| 16.1 | V4 | image-annotation-class-box-mask-v4 | 3 | box, mask, both |
| 16.1 | V5 | image-annotation-class-box-mask-v5 | 4 | original, resize, crop, pad |
| 16.1 | V6 | image-annotation-class-box-mask-v6 | 3 | verified, unverified, occluded |
| 16.1 | V7 | image-annotation-class-box-mask-v7 | 2 | annotation-only, full-gate |
| 16.2 | V1 | image-classification-v1 | 2 | model-a, model-b |
| 16.2 | V2 | image-classification-v2 | 2 | single-label, multi-label |
| 16.2 | V3 | image-classification-v3 | 4 | raw, shift, exp, normalize |
| 16.2 | V4 | image-classification-v4 | 3 | original, train-crop, serving-crop |
| 16.2 | V5 | image-classification-v5 | 3 | k1, k3, k5 |
| 16.2 | V6 | image-classification-v6 | 2 | cell-1to2, cell-2to1 |
| 16.2 | V7 | image-classification-v7 | 3 | t03, t05, t07 |
| 16.3 | V1 | object-detection-v1 | 2 | all, select |
| 16.3 | V2 | object-detection-v2 | 3 | original, letterboxed, recovered |
| 16.3 | V3 | object-detection-v3 | 3 | iou-0532, iou-0059, iou-0 |
| 16.3 | V4 | object-detection-v4 | 4 | start, rank1, rank2, rank3 |
| 16.3 | V5 | object-detection-v5 | 3 | t03, t05, t08 |
| 16.3 | V6 | object-detection-v6 | 2 | cellA, cellB |
| 16.3 | V7 | object-detection-v7 | 3 | model-error, missing-annotation, ambiguous |
| 16.4 | V1 | segmentation-masks-v1 | 3 | original, mask, overlay |
| 16.4 | V2 | segmentation-masks-v2 | 2 | semantic, instance |
| 16.4 | V3 | segmentation-masks-v3 | 2 | palette, raw |
| 16.4 | V4 | segmentation-masks-v4 | 2 | nearest, linear |
| 16.4 | V5 | segmentation-masks-v5 | 2 | conn4, conn8 |
| 16.4 | V6 | segmentation-masks-v6 | 2 | full, inset |
| 16.4 | V7 | segmentation-masks-v7 | 2 | visible, amodal |
| 16.5 | V1 | metrics-error-gallery-v1 | 4 | rank1, rank2, rank3, rank4 |
| 16.5 | V2 | metrics-error-gallery-v2 | 2 | class-avg, iou-avg |
| 16.5 | V3 | metrics-error-gallery-v3 | 2 | t05, t075 |
| 16.5 | V4 | metrics-error-gallery-v4 | 3 | class0, class1, class2 |
| 16.5 | V5 | metrics-error-gallery-v5 | 2 | pixel-acc, miou |
| 16.5 | V6 | metrics-error-gallery-v6 | 2 | iou, dice |
| 16.5 | V7 | metrics-error-gallery-v7 | 6 | localization, class-swap, duplicate, miss, boundary, hole |
| 16.6 | V1 | hog-svm-bridge-v1 | 3 | raw, gradient, histogram |
| 16.6 | V2 | hog-svm-bridge-v2 | 3 | c2, c4, c8 |
| 16.6 | V3 | hog-svm-bridge-v3 | 2 | raw, normalized |
| 16.6 | V4 | hog-svm-bridge-v4 | 2 | margin, support |
| 16.6 | V5 | hog-svm-bridge-v5 | 2 | hog-svm, cnn-candidate |
| 16.6 | V6 | hog-svm-bridge-v6 | 4 | original, rotate, scale, occlusion |
| 16.6 | V7 | hog-svm-bridge-v7 | 3 | classification, detection, segmentation |

- 재렌더: `cd visualizations/src && for f in *-v*.py; do ../../../../../../tools/viz/.venv/bin/python "$f"; done`(각 파일은 sys.path로 `_viz_common` 로드).
- output_visual_ref 연결(자료 명세): box-coordinates→v3,v5 / mask-box→v4,v6 / softmax→v2,v3 / confusion→v5,v6 / iou→v3,v4 / nms→v5,v6 / components→v2,v5 / mask-resize→v3,v4 / mask-metrics→v4,v6 / average-precision→v1,v2 / hog-feature→v1,v2 / hog-svm→v4,v5.

## 6. 판단 지점 (사람 검수 인계)

1. **합성 fixture 고지**: 모든 box·mask 수치와 시각자료는 합성 fixture로, 실제 Open Images pixel이 아니다. 실제 이미지 overlay는 사람 asset·privacy 게이트 통과 후에만 추가.
2. **skimage 버전 민감성**: §2 참조 — HOG 4셀 static_output은 CI venv skimage 버전에서 재확인 필요.
3. **시각자료 예시값 구분**: 셀 실측에서 유도된 값(IoU 0.532/0.059/0, NMS keep [0,2], confusion `[[2,0,0],[0,2,1],[1,1,1]]`, per-class IoU 0.750/0.500/0.667·mIoU 0.639, AP 0.833, HOG+SVM accuracy 0.818)은 노트북 출력과 정합한다. 반면 일부 프레임의 보조 수치(예: seg-v6 `area IoU 0.94`·boundary off 42, metrics-v2 mAP matrix, metrics-v5 pixel-acc 0.94/mIoU 0.677, cls-v7 coverage/queue 곡선, hog-v3 정규화 막대, hog-v5 CNN 열, hog-v6 HOG distance, hog-v2 feature length 144/9)는 **개념 설명용 illustrative fixture**다 — 실제 데이터가 아니며 검수자가 "예시값"으로 확인.
4. **탭 병기 없음**: 전 셀 구현 1개(순차 배치). 탭 병기 미사용.

## 7. 자료 대비 누락 계수 (0이어야 정상)

- 절: 자료 6 = 렌더 6 (누락 0).
- Flow: 자료 각 절 10 = concept flow 반영 10 (누락 0). 절당 flow_blocks 42(훅+학습목표+사용흐름+사용흐름note + Flow 10×[소제목+본문2 + (일부 visual/tldr)]).
- 실습: 자료 12 = notebook cells 12 (누락 0).
- 시각 설계안: 자료 42 = 렌더 42 (누락 0).
- 학습자 비노출(형식/이미지 정책 meta 불릿·`## 저작자 자체 점검`)은 flow에서 제외(정상).

## 8. 자기 검증 결과 (F-verify.py --run)

`F-verify.py image-problem-bridge <chapter16> --run` → **PASS**.
① JSON 유효 · ② 섹션 6 id/순서 정합 · ③ 훅 6/6 · ④ 블록 계약 12셀 · ⑤ 실측 일치 fails=0 · ⑥ binds 완전 · ⑦ viz 42 전량·규격 · ⑧ stack enum · ⑨ 누락 0.
