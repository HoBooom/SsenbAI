# 챕터 8 토큰·행렬·벡터공간 고도화 — 최종 QA

- 대상: `math.transformer-math` 6개 섹션
- 최종 판정: PASS
- 검증일: 2026-08-01

## 개선·검증 이력

- 기준선: 86/100, FAIL
- R1: 91/100, FAIL
- R2: PASS
- 실제 360px 화면 후속 점검: 8.1 의미공간 주석 잘림과 `dog` 라벨 겹침을 발견해 R3 FAIL
- R4: 주석·토큰 라벨 교차 0, 완전 노출, 최소 글자 높이 19px, 내·외부 overflow 0, 상태 높이 동일로 PASS

## 최종 산출물

- 노출 HTML: 22개
- 노출 상태: 64개
- 숨김 frames 자산: 1개
- 신규 연결 시각자료:
  - `embedding-position-vector-states`: 토큰 의미공간 → 위치 벡터 덧셈 → 문장 행렬 `X`
  - `attention-token-vector-matrix-states`: 텍스트 토큰 → Q/K 방향 → `QK^T` 점수 행
- 6개 섹션 시각자료 수: 4, 3, 4, 3, 3, 5

## 정합성·렌더 검증

- `validate_concept`: schema violations 0
- `mathcheck.py`: 22/22 PASS
- 마지막 matplotlib 자산 재실행 SHA: 저장 HTML과 동일
- 프론트 `concept.json`·시각자료 `index.json`: 정본과 byte-identical
- backend seed: `roundtrip deep-diff=0`
- Next.js production build: PASS
- 실제 `localhost:3001` 6개 경로: 오류 0
- 360px 실제 렌더: 6개 섹션 가로 overflow 0
- 8.1 신규 벡터공간 자료: 주석 완전 노출, 라벨 교차 0, iframe 4개 반영 확인

## 남은 비차단 관찰

- 평균 예상 학습 시간은 15.84분으로 목표 상한을 0.84분 초과한다. 토큰→벡터→행렬의 연결을 처음 배우는 학습자를 위한 핵심 시각 설명 때문에 유지했으며, 학습 차단 결함으로 판정하지 않았다.
