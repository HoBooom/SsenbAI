# 수학 2.4 숨김·2/3장 3D 제어 후속 최종 QA

일자: 2026-07-31

## 최종 판정

PASS. §2.4 시각자료 숨김, §2 rank 3D 제어, §3 true-3D 네 자산의 개선↔독립 검증 루프가 모두 통과했습니다.

## 반영 내용

- §2.4 `precision-loss-states`: 본문 flow 참조 0개. index·자산은 숨김 후보로 보존.
- §2 `rank-collapse-states`: 동일 SVG 장면, 단일 `▶/Ⅱ` 토글, `↻` 리셋, 20초 유한 회전.
- §3 `tangent-plane-3d`, `derivative-zero-minimum`, `partial-slice-3d`, `hessian-surfaces-states`: 동일 `#rotation-stage` 장면과 동일 축·viewBox·노드 집합을 회전 전후 유지.

## 독립 검증 루프

- 챕터 2 R6 FAIL: ties-to-even에서 저장 가수 LSB 선택 인과 누락, 숨긴 그림 인용 잔재. R7 교정 후 PASS.
- 챕터 3 R8 FAIL: 실제 `772×640`에서 네 문서가 `scrollHeight=701`이라 story/note가 최초 화면 밖으로 밀림.
- 챕터 3 R9 PASS: 772×640·360×640 전 9상태에서 정지·회전·reset 모두 overflow 0, story/note 완전 노출. 동일 SVG/node/viewBox, pause/resume/reset/state change, 실제 20.5초 종료, 공간 기준, console·mathcheck·결정론 통과.

## 자동 검증

- Python source compile: PASS.
- `mathcheck.py`: rank + 챕터 3 true-3D 4개, 5/5 PASS.
- concept schema: 챕터 2·3 위반 0건.
- canonical↔frontend concept mirror: 두 챕터 byte-identical.
- visual ref↔index↔`bound_section`↔asset: 챕터 2의 노출 8개, 챕터 3의 노출 21개 모두 정합.
- Next.js production build: PASS.
- backend seed: PASS, `roundtrip deep-diff=0`.

## localhost 제품 화면 확인

- `/lessons/math.linear-algebra-numerics/s/4`: iframe 0개, `큰 수 옆의 작은 수는 사라진다` 설명 노출 확인.
- `/lessons/math.linear-algebra-numerics/s/2`: `▶→Ⅱ`, pause 고정, resume 진행, `↻` 후 `▶`; viewBox와 노드 수 불변 확인.
- `/lessons/math.functions-and-differentiation/s/4`: 제품 iframe 772px 폭과 360px 화면에서 `▶/Ⅱ + ↻`, pause/resume/reset, 동일 viewBox·노드 수, 가로·세로 overflow 0 확인.
- 브라우저 자동화가 iframe에 주입한 `data-codex-playwright-frame-match` 속성 때문에 개발 모드 hydration 경고가 기록됐지만, 자산 자체의 console error/warning은 0건입니다.

## 범위 진행 상태

- 챕터 1~8은 모두 본 개선 계획의 저작·검증 라운드를 수행했습니다. 이번 후속 작업으로 다시 열린 챕터 2·3도 PASS로 닫혔습니다.
- 챕터 1은 최신 `embedding-analogy` 후속판의 제품 iframe 클릭 smoke 기록만 보고서상 미완료이며, 본문·자산 개선 자체는 완료 상태입니다.
