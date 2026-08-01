# 챕터 3 수식·접기 재검수 반려분 개선 — 저자 Round 1

## 수정 결과

기준선에서 FAIL한 §3·§5·§6만 수정했습니다. canonical concept, visual index, HTML/source, 다른 섹션, code/static output은 건드리지 않았습니다.

### §3 합성함수와 연쇄법칙

- JSON 원문의 수식 경로에서 탭으로 해석되던 backslash를 JSON용 이중 backslash로 교정했습니다.
- 파싱된 실제 문자열에서 f₁ → f₂ → f₃ → f₄ 경로가 그대로 검출되고 tab 문자는 0개입니다.
- 연쇄법칙 공식, 2×3=6 fixture, 두 visual, code/static output과 gradient·backpropagation 하류 연결은 그대로입니다.

### §5 Jacobian과 Hessian

- 접기를 열지 않는 주 흐름에는 다음 판단만 남겼습니다: Hessian은 정확한 곡률 표이지만 파라미터 수의 제곱만큼 커지므로 대형 모델에서 전체 표를 무작정 만들지 않고 특정 방향이나 더 작은 구조를 사용합니다.
- HVP·Fisher·Kronecker·K-FAC·Shampoo는 ‘보충 — HVP와 대형 모델의 곡률 근사 이름 읽기’ collapse 한 곳으로 옮겼습니다.
- collapse 안에서 HVP를 “Hessian과 벡터의 곱”으로 읽고, 기존 Hessian [[2,2],[2,8]]과 v=[1,0]ᵀ를 사용해 Hv=[2,2]ᵀ가 되는 작은 예를 붙였습니다. 나머지 이름도 한 문장씩 역할을 정의했습니다.
- 접기를 제거한 통독 문자열에는 HVP·K-FAC·Shampoo·Fisher·Kronecker가 0건이며, Jacobian/Hessian 정의·행/열 규칙·행렬곱·고유값 부호·전체 Hessian 크기·§6 연결은 모두 남아 있습니다.

### §6 gradient check

- 조건 없는 “실무에서 흔히 10⁻⁶~10⁻⁴” 주장을 제거했습니다.
- 적절한 h가 dtype, 함수/입력 스케일, 앞쪽 차분과 중앙 차분에 따라 달라진다는 조건을 주 흐름에 명시했습니다.
- U자 visual 바로 아래에서 로그 축 한 칸은 10배 차이, 왼쪽 한 칸은 h가 1/10, 아래 한 칸은 오차가 1/10이라는 읽기 규칙을 설명했습니다.
- 2.4×10⁻⁸ = 0.000000024로 과학적 표기를 실제 소수에 연결했습니다.
- 파란 10⁻⁶~10⁻⁴ 밴드는 현재 float64·앞쪽 차분·f(x)=x² fixture의 참고 구간이며 보편 정답 범위가 아니라고 경계를 고정했습니다. 그림의 최저점 h≈10⁻⁸과도 충돌하지 않습니다.

## 실제 diff 범위

- §3: flow 10의 escape 한 곳.
- §5: flow 26의 주 흐름 압축, collapse 1개 추가, 마무리의 미정의 HVP를 일반 문장으로 교체.
- §6: flow 12의 h 조건 설명과 flow 13 visual 해설만 수정.
- 세 section의 id·title·binds_cells, code/static output, visual 참조는 canonical과 동일합니다.

## 자체 검증

- JSON parse: 3/3 PASS.
- 세 section을 canonical concept에 메모리상 병합한 validate_concept: 위반 [], PASS.
- §3 파싱 후 수식 경로 exact match, tab 문자: 0.
- §5 collapse: title 있음, default_open=false, child text 1개, 중첩 collapse 0.
- §5 접힘 통독: 미정의 고급 이름 0, 핵심 Jacobian/Hessian 앵커와 다음 절 연결 유지.
- §6 무조건적 “흔히/보통 10⁻⁶~10⁻⁴” 문자열: 0.
- code/static output 정규화 SHA: 세 section 모두 canonical과 동일.
- visual id 정규화 SHA: 세 section 모두 canonical과 동일. 이미 PASS한 21개 자산은 수정하지 않았습니다.
