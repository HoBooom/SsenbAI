# 2.4 +1 직관·챕터 2~3 true-3D 후속 최종 QA

## 판정

**PASS** — 이번 후속 요청 범위에서 학습을 방해하는 결함은 남지 않았습니다.

## 반영 결과

- 2.4 `precision-loss-states`: `3 + 1 → 4`와 `10^16 + 1 → 10^16`을 같은 처리 흐름으로 먼저 비교합니다. ULP=2와 가수 LSB 기반 ties-to-even은 두 번째 상태의 보조 원인입니다.
- 2.1 `rank-collapse-states`: 같은 `(x,y)`·다른 `z`인 A/B와 xy 투영 겹침의 세 상태를 보존하고, 우상단 재생·정지 및 8초 유한 360° 회전을 추가했습니다.
- 챕터 3 true-3D 4종: 접평면, 미분 0인 손실 바닥, 편미분 절단면, Hessian 세 곡면에 같은 회전 계약을 적용했습니다.
- 모든 3D 자료는 자동재생하지 않습니다. 사용자가 재생을 선택하면 `prefers-reduced-motion` 환경에서도 회전하며, 정지는 현재 각도를 즉시 고정합니다.

## 독립 게이트

- 2.4 시각자료: `visual-critic-precision-plus1-r2.md` — PASS
- 2.1 rank 회전: `visual-critic-rank-rotation-r1.md` — PASS
- 챕터 3 네 자산 회전: `critic-round7.md` — PASS

## 자동·제품 검증

- `mathcheck.py`: 최종 변경 6개 HTML **6/6 PASS**
- 생성기 `py_compile`, JSON 파싱, canonical↔frontend concept byte mirror: PASS
- backend `validate_concept`: 챕터 2·3 각각 위반 0
- 본문 visual ref↔index↔`bound_section`↔asset: 챕터 2의 9개 ref, 챕터 3의 21개 ref 모두 오류 0
- frontend `npm run build`: PASS
- backend seed: `roundtrip deep-diff=0`
- 관리자 API: 챕터 2·3 concept와 visualization index 모두 HTTP 200, 2.4 제목 반영 확인

## 실제 localhost 렌더

- 2.4: 두 상태 전환, 저장 결과 문면, 360px page/iframe overflow 0 확인
- rank: reduced-motion 환경에서 Play 프레임 진행, Stop 고정, 재생 시작 각도로 8초 후 자동 종료, 360px overflow 0 확인
- 챕터 3 네 자산: 360px에서 동적 SVG 프레임 진행·Stop 고정·overflow 0, 1024px에서 overflow 0 확인
- Hessian 정지·회전 화면을 육안 점검해 축·격자·곡면 굴곡·두 단면·우상단 controls가 식별됨을 확인
- 새 탭 clean load의 앱 오류는 0건입니다. Next.js 개발 모드의 기존 로고 LCP `priority` 경고만 남으며 시각자료 동작과 무관합니다.
