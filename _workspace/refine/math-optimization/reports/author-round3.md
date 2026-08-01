# 4장 개선 저자 보고 — Round 3

## 실제 수정

- critic Round 2의 유일 결함 위치인 §3 `momentum-and-adam` flow 3의 JSON 문자열 한 곳만 수정했습니다.
- 원시 JSON의 `$\beta=0.9$`를 `$\\beta=0.9$`로 이스케이프해, JSON 파싱 뒤 학습자 문자열이 정상 LaTeX `$\beta=0.9$`가 되게 했습니다.
- staging의 다른 블록, 시각자료, index, 생성 소스는 R3에서 수정하지 않았습니다.

## 회귀 검증

- 6개 staging의 `body_md`·`explanation_md`·`note`·`plain`을 파싱한 뒤 U+0000~U+001F를 전수 검사했습니다. 허용한 줄바꿈·탭·캐리지리턴 외 제어문자는 **0건**입니다.
- 현재 §3 파싱 문자열에 정확한 `$\beta=0.9$`가 존재합니다.
- 반려 판본과 같은 단일 역슬래시 JSON mutation은 U+0008 BACKSPACE를 재현했고, 현재 이중 역슬래시 판본은 `$\beta=0.9$`로 왕복됨을 확인했습니다.
- §1·§4는 `concept.json`의 section 객체와 계속 완전 동일합니다.
- 시각자료는 변경하지 않았지만 전체 회귀로 `mathcheck` 13/13을 다시 통과했습니다.

## 보호 확인

- Momentum fixture `lr=0.009`, `beta=0.9`, 15스텝과 끝점 `(-0.025,-0.095)`, 손실 `0.226`을 유지했습니다.
- R1·R2에서 해소한 표본 처리량/벽시계 구분, Adam 실제 EMA, L2/AdamW 구분, optimizer/scheduler/epoch 위치, diffusion 격자 라벨을 변경하지 않았습니다.
- visible 상태 수, index 17항목, 기존 frames/webp/백업은 그대로입니다.
