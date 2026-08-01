# 챕터 10 개선 저자 보고 — Round 1

## 결과

기준선 FAIL 네 가지를 staging에서 해소하고, 실제 노출 frames 14건을 자체완결 HTML로 이관했습니다. canonical concept.json과 frontend mirror는 수정하지 않았습니다.

## 실제 diff

| 대상 | 실제 변경 |
|---|---|
| §10.1 | staging 복제만, 본문 diff 0 |
| §10.2 | 본문 1행 교체(+1/-1): 전진 0.8·정지 0.2·목표 보상 1·γ=0.9 fixture와 두 번째 갱신 0.72를 명시 |
| §10.3 | staging 복제만, 본문 diff 0 |
| §10.4 | +12/-1행: ratio→advantage→곱→clip→min 순서 설명, 음수 advantage 계산 collapse 1개 추가 |
| §10.5 | +3/-3행: reward model/RLHF/DPO의 모델·파이프라인·직접 손실 경계 분리 |
| §10.6 | +9/-9행: 단일 엔진 서술을 공통 목표+분기 구조로 교정, AlphaGo 정책망·가치망·MCTS와 LLM RLHF·DPO 경계 분리 |
| 시각자료 | HTML 신규 14, 재현 생성기 1, index의 해당 14항목만 frames→interactive 참조 전환 |
| 보존 | 기존 frame source 14/14, WebP 37장, index id 17개·항목 순서, 자산 상태 id·수·순서 |

staging flow 블록 수는 §10.4만 31→32로 바뀌었고, 나머지 섹션 id/title/citations와 모든 visual/code 바인딩은 유지했습니다.

## 읽기시간

추정식: 주 흐름 글자수/600 + visual 수×1.0 + code 수×2.5. collapse 글자수는 주 흐름에서 제외했습니다.

| 섹션 | 주 흐름 글자 before→after | collapse | visual/code | 분 before→after |
|---|---:|---:|---:|---:|
| 10.1 | 4,992→4,992 | 0 | 2/1 | 12.8→12.8 |
| 10.2 | 4,363→4,765 | 0 | 2/1 | 11.8→12.4 |
| 10.3 | 4,924→4,924 | 0 | 2/1 | 12.7→12.7 |
| 10.4 | 4,750→5,123 | 336 | 2/1 | 12.4→13.0 |
| 10.5 | 5,213→5,537 | 0 | 3/1 | 14.2→14.7 |
| 10.6 | 5,604→6,014 | 0 | 3/0 | 12.3→13.0 |

6개 평균은 약 13.1분이며 목표 10~15분 범위입니다. §10.4의 두 번째 부호 계산만 선택 열람으로 접었고, 접힘 통독 경로만으로 ratio·advantage·clip·min의 핵심 판단이 완결됩니다.

## 코드 실행과 출력 보호

canonical과 staging의 code 블록 객체를 대조해 코드·주석·설명·static_output 5/5가 동일함을 확인한 뒤 프로젝트 Python 환경에서 실제 실행했습니다.

| 섹션 | 실제 출력 | 결과 |
|---|---|---|
| 10.1 | 0.9 | PASS |
| 10.2 | [0. 1.] … [3.095 4.095] | PASS |
| 10.3 | 0 [0.5 0.5] … 3 [0.643 0.357] | PASS |
| 10.4 | 0.7 0.7 … 1.5 1.2 | PASS |
| 10.5 | 0.731 0.313 | PASS |

## 시각자료 14/14 검증

- 경로: mplsvg 플롯 6건, 직접 반응형 HTML 도식 8건.
- index: 전체 17항목 유지, interactive 14 + 숨김 frames 3.
- 상태: 14자산의 state id·수·순서를 원본과 대조해 모두 일치. 상태 수는 4,1,3,4,3,1,3,2,1,3,4,1,3,4 순입니다.
- 수학: backend/.venv/bin/python tools/viz/mathcheck.py visualizations/*.html → 14/14 PASS.
- 재현성: build_v3.py 재실행 전후 HTML 14개+index SHA-256 diff 0.
- 360px: 실제 headless Chromium에서 14/14 가로 overflow 0, 모든 다상태 자산 높이 점프 0. 주요 자산을 스크린샷으로 육안 확인했습니다.
- 계약: 전 HTML에 MathML, ARIA, data-en 또는 생성 소스 L(ko,en), 토큰 색, 결정론 fixture, body 무스크롤을 확인했습니다.
- 보존: 레거시 source 14/14와 frame WebP 37장은 그대로 남겼습니다.

## 자가신고

1. §10.2의 0.8/0.2 fixture는 본문과 화면 양쪽에 보이며, mathcheck가 전이확률 합 1·두 번째 갱신 0.72·iteration 8/80 대표값을 독립 계산합니다.
2. §10.4는 수식의 기호를 나열하는 데서 끝내지 않고 연산 순서와 AI 의미를 주 흐름에 풀었습니다. 음수 advantage의 두 번째 계산은 collapse로만 이동했습니다.
3. §10.5는 reward model이 정책을 직접 바꾸지 않는 채점 모델임을 명시했고, RLHF와 DPO의 학습 입출력을 분리했습니다.
4. §10.6은 정책망/가치망과 actor/critic의 역할 유사성을 알고리즘 동일성으로 확대하지 않습니다. AlphaGo류의 MCTS와 DPO의 직접 선호 손실을 화면과 본문에 모두 남겼습니다.
5. §10.1·§10.3 및 코드 5개는 기준선의 잘된 점을 되돌리지 않았습니다.
6. canonical concept.json·notebook·frontend mirror·다른 챕터·공용 도구는 수정하지 않았습니다.

## 검증 명령

    python3 -m py_compile _workspace/content/math/rl-preference-optimization/visualizations/src/build_v3.py
    backend/.venv/bin/python _workspace/content/math/rl-preference-optimization/visualizations/src/build_v3.py
    backend/.venv/bin/python tools/viz/mathcheck.py _workspace/content/math/rl-preference-optimization/visualizations/*.html

JSON은 staging 6/6과 index 모두 json.load PASS입니다.
