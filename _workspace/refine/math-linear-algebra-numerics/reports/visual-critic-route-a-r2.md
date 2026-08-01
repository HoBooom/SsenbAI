# 챕터 2 Route-A 시각자료 개선 독립 검증 — Round 2

- 대조군: `visual-critic-route-a-r1.md`
- 저자 자기 보고: `visual-author-route-a-r2.md`
- 개선본: 현재 route-A 5 HTML·생성기, staging 01·02·03·04·06
- 직접 확인: Round 1 프레임 바이트 대조, 2.4 블록 diff, 5 HTML `mathcheck`, float64 비트 재계산, precision 304px·212px 렌더

## Round 1 FAIL 해소표

| Round 1 결함 | 직접 확인 결과 | 판정 |
|---|---|---|
| ties-to-even의 판정 변수가 화면에 없음 | 본문·HTML note·SVG가 십진수 마지막 숫자와 float64 저장 가수 LSB를 구분한다. 독립 비트 검산에서 `10¹⁶−2`, `10¹⁶`, `10¹⁶+2`의 LSB는 각각 1, 0, 1이다. | 수치·문면 해소, 렌더는 아래 결함으로 부분 미해소 |
| 작은 가수 흡수와 파국적 상쇄를 한 사례로 연결 | code 해설이 `(1e16+1)-1e16`을 덧셈 시점의 absorption으로, 가까운 두 근삿값의 뻔셈을 catastrophic cancellation으로 별도 구분한다. code·`static_output`은 baseline과 exact다. | 해소 |
| loss scaling의 보호 대상을 작은 loss scalar로 한정 | 역전파의 작은 gradient underflow가 갱신을 멈추게 하고, scale과 unscale이 gradient에 미치는 인과가 노출된다. | 해소 |
| 212px에서 필수 한정 문면이 5~6px로 축소 | 행렬곱·broadcasting·precision·CPU/GPU의 필수 한정을 SVG 밖 HTML note 14px로 보존했고, rank readout/story도 모바일 14px이다. 이 문면들은 SVG 크기와 함께 축소되지 않는다. | 해소 |

## 판정: FAIL

Round 1의 네 지적 중 absorption/상쇄, gradient, 모바일 필수 한정은 해소됐고 LSB 수치도 올바르다. 그러나 LSB를 추가한 precision 큰 수 프레임에서 핵심 설명 두 줄이 서로 겹친다. 304px에서도 `LSB 0 선택`과 `간격(ULP)=2 · … LSB가 0인 쪽`이 중첩되고, 212px에서는 세 눈금의 LSB 라벨과 규칙 문장이 하나의 문자 덩어리로 읽힌다. HTML note가 올바른 결론을 보완하지만, 학습자가 눈금 위의 판정 변수를 직접 대응시키지 못하므로 시각자료 독립 게이트를 통과할 수 없다.

## 직전 확정본 대비 diff 요약 (직접 확인한 것)

- staging 04의 변경은 visual `body_md`, 첫 code의 `explanation_md`, mixed-precision text `body_md` 세 블록이다.
- 두 code의 `code`·`static_output`은 baseline과 exact다.
- Round 1 프레임과 바이트 대조:
  - matmul SVG 3/3 exact
  - broadcasting SVG 3/3 exact
  - CPU/GPU SVG 2/2 exact
  - rank PNG 3/3 exact
  - precision 작은 수 SVG exact, 큰 수 SVG만 LSB 문면 추가로 변경
- 현재 5 HTML SHA-256은 저자 보고와 일치한다.
- 5 HTML `mathcheck.py`: 5/5 PASS. 자산 내 상태 viewBox는 각각 하나로 고정됐고, 외부 URL·무작위 상태는 0건이다.

## 접힘 통독 검사

- 대상 section은 collapse 0개로 접힘 통독과 전체 통독이 같다.
- absorption→cancellation 구분과 gradient underflow 설명은 주 흐름에 남아 접기 없이 2.4의 진단 목표에 도달한다.
- ties-to-even의 본문·note는 읽히지만, 눈금 위 대응을 읽는 순간에 라벨 중첩이 발생한다.

## 하류 인용 보존 확인

- 2.2 rank→역행렬, 2.1 행렬곱→2.6 타일, 2.3 broadcasting→2.6 편향 연결은 Round 1 통과 프레임과 본문이 모두 보존됐다.
- 2.4의 이산 눈금·반올림 오차→2.5 condition number 연결은 유지됐다.
- 삭제된 하류 인용 앵커는 발견하지 못했다.

## 결함 10유형 재검사

1. **본문 주장과 그림 관계 — 수치는 해소, 렌더 결함 재발.** LSB 1·0·1 재계산은 올바르지만 그 문면이 중첩된다.
2. **목록 판본 어긋남 — 없음.** 상태 라벨·순서·fixture가 본문과 일치한다.
3. **인용 문자열 화면 미노출 — 없음.** LSB·ULP·gradient·absorption 문면은 실제 파일에 존재한다.
4. **판정 변수 미노출 — 부분 재발.** LSB가 DOM에는 있지만 실제 렌더에서 규칙 문장과 중첩돼 시각 판별성을 잃는다.
5. **좁은 폭 — 필수 HTML 한정은 해소, SVG 중첩 남음.** note/readout/story는 14px로 보존되지만 precision LSB 대응은 212px에서 읽히지 않는다. 하단 잘림은 확인하지 못했다.
6. **색 충돌 — 없음.** Round 1 통과 색 규약이 exact 보존됐다.
7. **무출처 빈도·최상급 — 새 결함 없음.** 기존 빈도 문면은 이번 diff가 아니다.
8. **순서 주장 — 없음.** 기존 인과 상태 순서가 보존됐다.
9. **자산 간 상호작용 — 10쌍, 새 충돌 없음.** precision 문면 외 네 자산의 프레임은 Round 1과 exact며 하류 규약은 보존됐다.
10. **반영 주장 — 부분 불일치.** 저자가 신고한 문자열·CSS·hash는 실제 파일과 일치하지만, `LSB 라벨을 보여 준다`는 강한 의미의 렌더 판독성은 성립하지 않는다.

## 아쉬운 점

### [심각도: 중대] precision의 LSB 판정 라벨이 규칙 문장과 겹쳐 읽히지 않습니다

- **위치**: `precision-loss-states` `[ 큰 수 — 성긴 눈금 ]` 프레임의 y=267~280 구간
- **무엇이 아쉬운가**: `LSB 1 / LSB 0 선택 / LSB 1` 라벨의 baseline은 y=267, `간격(ULP)=2 · 정확히 중간이면 저장 비트 LSB가 0인 쪽`은 y=280이다. 14px과 17px 글자가 13px 간격으로 배치돼 304px 렌더에서도 중앙 LSB 라벨과 규칙이 서로 겹치고, 212px에서는 세 눈금 아래가 문자 덩어리로 보인다.
- **왜 문제인가**: Round 1의 핵심 결함은 학습자가 두 후보 중 어느 눈금이 선택되는지 판별할 변수가 없다는 것이었다. 변수를 추가했어도 그 대응을 읽을 수 없으면 학습자는 눈금 기하에서 결론을 검산하지 못하고 아래 note의 결론을 다시 받아적게 된다.

## 남은 관찰 (PASS 사유 아님)

- precision HTML note는 212px에서도 14px로 유지되며 LSB 규칙의 사실 관계를 올바르게 전달한다. 따라서 결함은 지식 접근 불가가 아니라, 시각 대응을 관찰하고 판단하는 자산의 핵심 역할 손상이다.
- rank의 초기 readout `투영 거리=0`은 Round 1과 같이 발견성을 줄이지만 복원 불가 결론은 선노출하지 않아 비차단 관찰로 유지한다.
- 현재 학습 URL은 최종 장 통합 전이므로 Round 2 HTML의 제품 iframe 콘솔·API 반영은 이 판정에 포함하지 않았다.

## 자가신고 6건에 대한 판단

1. **LSB 판정 변수** — 수치·본문·note는 타당하지만 SVG 렌더 판독성 신고가 빠져 있어 부분 타당이다.
2. **absorption/상쇄 분리** — 타당하고 실제 staging에 반영됐다.
3. **gradient 보호 대상** — 타당하고 실제 staging에 반영됐다.
4. **212px HTML 한정 보호** — CSS·note 문면은 타당하다. 다만 SVG 내부 LSB 중첩은 별도 결함이다.
5. **5 HTML hash·mathcheck** — 현재 파일 hash가 보고와 일치하고 5/5 PASS를 독립 재확인했다.
6. **Round 1 PASS 자산 미변경** — 프레임 바이트 대조로 matmul·rank·broadcasting·CPU/GPU 전 상태가 exact임을 확인했다.

## 잘 된 점 (되돌리지 말 것)

- rank의 동일 `(x,y)`·다른 `z`, 바닥 격자, 투영선, 공통 그림자 3상태
- 행렬곱의 파란 행·주황 열·C 결과 칸 교차와 점진 공개
- broadcasting의 끝 축 판단→가상 확장→여섯 칸 산식 흐름
- precision의 촬촬/성긴 눈금, `+1` 중간 후보, 복귀 경로, ULP=2, LSB 1·0·1의 재계산 값
- absorption과 catastrophic cancellation의 별도 원인·위험 연산 구분
- loss scaling이 gradient underflow를 막아 가중치 갱신을 보호한다는 인과
- CPU/GPU의 같은 시간 조각·같은 픽셀 그림·서로 다른 병렬 폭과 정확성 한정
- 420px 이하에서 SVG와 함께 축소되지 않는 14px HTML note/readout/story 보호
