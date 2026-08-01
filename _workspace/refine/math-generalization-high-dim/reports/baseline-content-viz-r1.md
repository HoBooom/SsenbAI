# 챕터 11 기준선 독립 검증 — Round 1

## 판정: FAIL (진단 58/100)

독립 `refinement-critic`이 6개 섹션, 코드 6개, 노출 frames 16개와 숨김 자산·유일 HTML을 대조했다. 코드와 `static_output` 6/6, HTML `mathcheck`는 통과했지만 수학적 거짓 진술·체크리스트 판본 충돌·모바일 판독성 결함이 남았다.

## 섹션별 판정
- §11.1 76 FAIL — train/validation과 참 추세/암기의 대비는 보호한다. 래스터 텍스트 축소를 해소해야 한다.
- §11.2 79 FAIL — bias/variance 직관과 U자형 관계는 보존 가치가 높으나 모바일 라벨이 작다.
- §11.3 67 FAIL — regularization과 normalization의 목적 구분은 좋지만 `reg-vs-norm-purpose`가 잉크 bbox 73%×61%라 여백 속에서 비교가 약해진다.
- §11.4 38 FAIL — `[0,1]^d` 부피가 급격히 커진다는 본문은 실제 부피 1과 충돌한다. 최근접/최원점 거리의 절대 차이가 줄어든다는 설명은 상대 대비라는 전제가 빠져 오개념을 만든다.
- §11.5 61 FAIL — scaling-law frame들의 intrinsic 크기·비율이 달라 상태 전환 때 내부 점프가 발생한다.
- §11.6 31 FAIL — 본문의 다섯 질문/다섯 칸과 최종 6단계 체크리스트가 충돌한다. embedding search를 모든 모델의 순차 필수 관문처럼 제시한다. RAG 자료가 recall@k를 정답 하나의 top-k 존재, precision을 최종 1위 정답으로 정의해 일반 지표와 충돌한다.

## 시각자료 우선순위
- 치명/중대: `rag-eval-pipeline`(잉크 약 71%×41%), `sparsity-1d-2d-3d-states`, `scaling-law-loglog-states`, `deploy-checklist-board`.
- 높은 공백·축소: `reg-vs-norm-purpose`(73%×61%), `loss-pattern-diagnosis-states`.
- 목적은 보존하되 HTML로 이관: `train-val-epoch-states`, `true-trend-vs-memorize`, `bias-variance-dartboard-states`, `bias-variance-ushape-states`, `weight-decay-fit-states`, `layer-norm-activation-states`, `cosine-histogram-dims-states`, `close-scores-ranking`, `loglog-slope-triangle`, `compute-budget-balance-states`.

16개 visible frame의 내부 글자가 360px에서 약 2.8~7.4px, 772px에서도 약 6.0~15.9px로 축소된다. `FrameViewer`의 고정 aspect와 `object-contain`은 원본 이미지 안의 공백을 제거하지 못한다.

## 잘 된 점 (되돌리지 말 것)
- 코드 6개의 결정론·주석·`static_output` 정합과 기존 HTML의 `mathcheck` 통과.
- 학습/검증 곡선, bias-variance 분해, weight decay, cosine concentration, scaling law라는 장의 큰 흐름.
- section id/title, fixture, 상태 순서, 평가→배포 판단이라는 결말의 방향.
