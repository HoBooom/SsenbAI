# 수학 for 인공지능 챕터 6~8 최종 개선 보고서

## 완료 판정

- 범위: 챕터 6~8, 18개 섹션
- 노출 시각자료: 45개 전부 interactive HTML 전환
- 숨김 자산: 2개 frames 유지, 참조 정합성 확인
- 최종 게이트: 콘텐츠 PASS 18/18, 시각자료 PASS 45/45
- 커밋: 생성하지 않음

| 챕터 | 기준선 | 최종 | 개선 라운드 | 노출 시각자료 |
|---|---:|---:|---:|---:|
| 6. 정보이론과 손실함수 | 85.0/100, FAIL | 99/100, PASS | 4 | 13 |
| 7. 고급 선형대수와 차원축소 | 76.0/100, FAIL | 95.2/100, PASS | 2 | 13 |
| 8. Transformer 수학 | 78.0/100, FAIL | 93.8/100, PASS | 2 | 19 |

## 핵심 개선

- 6장: weighted ECE와 aggregate 범위를 통일하고, KL 방향·손실 가족 경계·RLHF fixture 한계를 분리했다. 모바일 라벨 충돌과 CE 합계 대비를 실제 렌더 반복 검증으로 해소했다.
- 7장: 기저/whitening, 음의 고유값, 직사각 SVD, PCA EVR 해석, 저랭크 저장량, 관측 재구성/holdout 경계를 교정했다. PCA에는 x/y/z축, 깊이 격자, z=0 투영면, 수직 손실선을 포함한 3D 공간 도식을 적용했다.
- 8장: Q/K/V를 `X @ W` 행벡터 관례로 통일하고 self/cross-attention shape, projection 뒤 head split, scaling 목적, residual·LayerNorm 인과, 실제 Transformer block의 MHA/FFN 두 sublayer를 교정했다.

## 검증 증거

- `validate_concept`: 3개 concept 모두 위반 0
- `mathcheck.py`: 13/13 + 13/13 + 19/19 = 45/45 PASS
- 생성 결정론: 세 장의 생성 HTML 재실행 SHA-256 일치
- 보호 계약: section id/title/binds 및 하류 인용 앵커 보존; 변경이 필요했던 7장 저랭크 code/static은 exact 저장식 10/20으로 함께 교정
- frontend source mirror: 세 concept byte equality 확인
- 통합 계약 QA: visual ref/index/bound_section 불일치 0, source HTML↔`assets.ts` 45/45 exact, hidden frame 5개 source↔public byte equality
- CSP: 45 HTML에서 `eval`·동적 import·외부 script/link/fetch/XHR/WebSocket 등 금지 패턴 0
- frontend build: Next.js production build PASS
- backend seed: `roundtrip deep-diff=0`
- API: 세 lesson concept 응답이 각 6 sections
- frontend 소비 API(`localhost:8001`): concept/index/45 HTML 응답과 CSP 정합 PASS
- 라우트: `http://localhost:3001/lessons/{lesson}/s/{n}` 18/18 HTTP 200
- 실제 제품 렌더 대표 점검:
  - 7장 PCA: 3D 축·격자·투영면 iframe 2개, 데스크톱/360px overflow 0, console error 0
  - 6장 KL: iframe 2개, 본문·상태 로드, overflow 0, console error 0
  - 8장 최종 파이프라인: MHA/FFN 포함, iframe 4개, 데스크톱/360px overflow 0, console error 0

## 비차단 관찰

- 6장 일부 축 tick과 축 제목의 미세 교차는 직접 값이나 결론을 가리지 않아 최종 critic이 비차단으로 판정했다.
- 6장 4절과 8장 1절은 기준선에서 콘텐츠 PASS였고 code 고정비로 각각 약 16분이지만, 분량 맞추기 목적의 불필요한 재작성은 하지 않았다.

## 상세 보고서

- 챕터 6: `math-information-theory-loss/reports/critic-round4.md`
- 챕터 7: `math-advanced-linalg-dimreduction/reports/critic-round2.md`
- 챕터 8: `math-transformer-math/reports/critic-round2.md`
