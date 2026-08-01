# 수학 for 인공지능 4장 수식·시각자료 개선 — 저자 R1

## 결과

기준선 FAIL이던 §4.3~§4.6만 수정했습니다. §4.1~§4.2, canonical `concept.json`, clipping·Momentum·ridge 출력 fixture는 건드리지 않았습니다. 기준선의 학습 방해 결함 8건은 저자 자체 점검에서 모두 해소됐으며, 최종 PASS는 독립 검증자가 판정해야 합니다.

| 절 | 기준선 | 핵심 diff |
|---|---:|---|
| §4.3 | 69 FAIL | Adam 5개 식을 방향/크기 EMA→편향 보정→갱신으로 분리하고 전 기호·읽는 법을 추가. 8번째 보폭 계산은 구체적 제목의 접기에 배치 |
| §4.4 | 55 FAIL | 0부터 세는 `t`로 식·코드·그림을 통일. 긴 cases를 모바일 친화적인 3개 짧은 식으로 분리. 자산에 학습률과 `L(w)=w²` 경로 두 패널 추가 |
| §4.5 | 77 FAIL | `||Xw-y||²+λ||w||²`의 gradient에서 `(XᵀX+λI)w=Xᵀy`로 가는 연결과 `X,y,w,I` 의미 추가. 자산 제목을 L2 penalty로 교정 |
| §4.6 | 85 FAIL | 설정→연산 위치와 내부 iteration을 짧은 항목/3단계로 분절해 긴 무공백 화살표 문면 제거 |

본문 문자 수는 §4.3 `5867→6273`, §4.4 `5269→5320`, §4.5 `5246→5634`, §4.6 `6065→6088`입니다. Adam의 선택적 손계산만 collapse 1개이며 핵심 판단과 최종 수치는 모두 주 흐름에 남겼습니다.

## 시각자료 diff

- `adam-adaptive-step-states`: 같은 8개 gradient, `β₁=0.9`, `β₂=0.999`, `η=0.001`, `ε=1e-8`을 사용합니다. 최종 `|Δw₈|`은 A `0.0000386`, B `0.0009985`, C `0.0004682`이며 본문·자산·math 선언이 같습니다.
- `lr-schedule-shape-states`: 왼쪽은 step별 학습률, 오른쪽은 그 보폭으로 이동한 `L(w)=w²` 경로입니다. 일정 보폭 끝점 `w=1.322`, warmup/cosine은 step 0 `0.096`, step 4 `0.48` fixture를 보존합니다.
- `regularization-smoothness-states`: HTML 본체의 ridge/L2 구분은 보존하고 index 접근 이름만 `L2 penalty 유무`로 바로잡았습니다. AdamW 갱신으로 부르지 않습니다.
- index는 17개·unique 17개, 누락 asset 0으로 유지했습니다. 노출 current 자산은 13개입니다.

## 검증 증거

- staging JSON 6/6 parse PASS; canonical에 메모리 병합한 backend `validate_concept` 위반 0.
- 노출 current HTML `mathcheck.py` **13/13 PASS**.
- Adam·schedule 생성 소스 재실행 전후 SHA-1 동일.
  - Adam `6395ef74d0d853251b14f821385c682b73d27690`
  - schedule `ac34b02dfc30053f734a99800adb1a34ebdac6f1`
- 브라우저 좁은 폭 실측에서 Adam 최종 상태 body `client/scroll=276/276`, schedule 두 상태 `288/288`; 가로 넘침 0. 상태 버튼의 `aria-pressed` 전환과 실제 보폭/두 패널 렌더를 확인했습니다.
- §4.4의 최대 폭이던 cases 수식은 제거했고, §4.6의 `예측→…→scheduler` 무공백 연결도 제거했습니다.

## 남은 비차단 관찰

- 로컬 학습 페이지는 canonical을 보여 주므로 staging 병합 전에는 본문 개선을 직접 확인할 수 없습니다. 이번 저자 단계에서는 변경 HTML을 별도 로컬 렌더로 검사했습니다.
- 숨김 legacy HTML 3개는 신규 math 선언이 없는 기존 자산이며 노출 current 13개 검증 수치에 포함하지 않았습니다.
