# math.transformer-math 개선 브리프

## 대상 학습자

- 중학생 수준의 수학 배경에서 출발해 인공지능 엔지니어를 희망하는 대학생입니다.
- 수식을 외우기보다 행렬의 모양과 값의 이동을 눈으로 확인해야 개념을 받아들이는 학습자입니다.

## 이번 개선 목표

1. 독립 검수 PASS를 받은 8.1·8.2는 보호하고, 8.3~8.6을 절 단위 개선↔검증 루프로 완성합니다.
2. 8.3은 padding mask와 causal mask를 구분하고, $-\infty\to\operatorname{softmax}\to0$의 숫자 행렬과 자기회귀 입력·정답 한 칸 이동을 눈으로 연결합니다.
3. 8.4는 residual의 정보·gradient 지름길과 layer norm의 토큰별 정규화를 별도 인과로 설명합니다. 둘을 함께 쓴 결과를 residual 단독 증거처럼 말하지 않습니다.
4. 8.5는 pre-LN decoder block의 attention→residual→FFN→residual 전체 경로와 shape 보존을 조립하고, encoder-only·decoder-only·encoder-decoder의 차이를 구분합니다.
5. 8.6은 LLM·ViT·순차 추천·그래프에서 토큰 단위, 주목 대상, 위치/마스크, 출력 목표가 어떻게 대응하는지 시각 비교로 종합합니다.
6. 남은 구형 `frames` 자산은 DESIGN v3.1 자체완결 HTML로 이관하고, 실제 본문 flow에 배치합니다.

## 분량 예산

추정식: `주 흐름 본문자수 / 600 + visual 수 × 1.0 + 실습 셀 수 × 2.5`

| 절 | 현재 | 목표 |
|---|---:|---:|
| 8.1 | 독립 검수 PASS | 변경 없음 |
| 8.2 | 독립 검수 PASS | 변경 없음 |
| 8.3 | 안내문 184자 ≈ 0.3분 | visual 3~4·code 1, 약 10~15분 |
| 8.4 | 본문 3,530자·visual 1·code 1 ≈ 9.4분 | visual 3·code 1, 약 11~15분 |
| 8.5 | 안내문 196자 ≈ 0.3분 | visual 3~4·code 1, 약 10~15분 |
| 8.6 | 본문 2,713자·visual 0 ≈ 4.5분 | visual 3~4, 약 10~15분 |

접기 안 글자수는 현재 0자입니다. 핵심인 head 분할·병렬 attention·concat은 접지 않습니다.

## 절 목록과 앞뒤 연결

- 8.1은 attention 한 번의 Q·K·V·softmax·가중합을 세우고 “다음 절에서 여러 head로 확장”을 넘깁니다.
- 8.2는 같은 attention을 여러 표현 부분공간에서 병렬 계산하고 concat+$W^O$로 합치는 구조를 세웁니다.
- 8.3은 padding/causal mask와 자기회귀를 세우고, 8.4에 “깊게 쌓을 때 필요한 안정화 장치”를 넘깁니다.
- 8.4는 residual과 layer norm을 분리해 세우고, 8.5에 pre-LN 블록 조립 규칙을 넘깁니다.
- 8.5는 전체 블록과 세 아키텍처 계열을 조립하고, 8.6에 도메인별 입력 단위 변환을 넘깁니다.
- 8.6은 앞 절의 수식을 다시 가르치지 않고 LLM·ViT·추천·그래프의 대응 관계를 종합합니다.

## 확정 규약

- 실제 작업 브랜치: `design-v2`.
- 시각자료: DESIGN v3.1 자체완결 HTML, `type:"interactive"`, Paper & Ink 토큰, 한국어 라벨+영문 보존, 외부 요청 0, `mathcheck` 필수.
- 수학 행렬곱은 숫자 격자·shape·행/열 계산 구조로 표현합니다. 3D는 벡터 방향이 학습 포인트인 8.1에만 사용합니다.
- 8.2 공유 fixture: `seq=3`, `d_model=4`, `heads=2`, `d_head=2`. head 0=primary, head 1=orange, concat/result=accent.
- 상태는 2~4개 이산 버튼이며, `visual.body_md`는 `**[버튼 라벨]**`로 상태당 한 문단을 둡니다.
- 8.1 3D는 실제 브라우저에서 보이지 않는 WebGL 구현을 유지하지 않습니다. 고정 투영 SVG 3D 벡터 도식으로 바꾸어 모든 환경에서 보여야 합니다.
- 8.3의 causal mask 행렬은 행=query 위치, 열=key 위치를 화면과 본문에 명시하고 대각선 위 $j>i$만 가립니다. padding mask와 같은 목적이라고 섞지 않습니다.
- 8.4의 안정성 그래프는 `residual + layer norm` 결합 결과로만 명명합니다. residual 단독 인과는 skip path와 $\partial y/\partial x=I+\partial F/\partial x$로 설명합니다.
- 8.5의 대표 블록은 pre-LN decoder-only 경로로 명시하며, 원조 Transformer의 post-LN을 유일한 구조처럼 지우지 않습니다.
- 8.6의 그래프 attention은 전체 노드가 아니라 연결된 이웃 집합에 주목하는 차이를 반드시 드러냅니다.

## 되돌리지 말 것 / REVIEW_FIXES

- 8.1의 RNN→attention→벡터 유사도→토큰 가중치→QKV→PE 인과와 6개 collapse는 유지합니다.
- 8.2의 `MultiHead(Q,K,V)=Concat(head_1,…,head_h)W^O` 공식과 `d_model = h × d_head` shape 관계를 유지합니다.
- 코드 `static_output`과 `(3,2)+(3,2)→(3,4)` 검증을 유지합니다.
- head는 “역할 하나를 반드시 맡는 장치”가 아니라 여러 표현 부분공간에서 관계를 병렬 탐색할 기회를 늘리는 장치라고 설명합니다.
- 관찰된 head 패턴은 가능한 사례일 뿐, 모든 head가 사람이 해석 가능한 역할로 분화한다고 단정하지 않습니다.
- head 수를 늘릴수록 `d_head`가 줄며 무조건 좋아지지 않는다는 실무 주의를 유지합니다.

## 하류 인용 앵커

- 8.1 마지막의 “다음 절에서는 이 attention을 여러 묶음(head)으로 나누어 서로 다른 관계를 동시에 찾는다”와 모순되지 않아야 합니다.
- 8.2 주 흐름에는 `여러 표현 부분공간`, `Concat`, `W^O`, `d_model`, `d_head`가 남아야 합니다.
- 현재 8.6의 옛 절 번호 인용은 보호 대상이 아니라 별도 수정 부채입니다.
- 8.3 주 흐름에는 `padding mask`, `causal mask`, `-\infty`, `softmax`, `teacher forcing`, `shift`가 남아야 합니다.
- 8.4 주 흐름에는 `residual`, `gradient`, `layer norm`, `\gamma`, `\beta`, `pre-LN`, `post-LN`이 남아야 합니다.
- 8.5 주 흐름에는 `attention`, `FFN`, `residual`, `layer norm`, `(batch, seq, d_model)`, `encoder-only`, `decoder-only`, `encoder-decoder`가 남아야 합니다.
- 8.6 주 흐름에는 `LLM`, `ViT`, `순차 추천`, `그래프`, 각 도메인의 토큰/이웃/출력 목표 비교가 남아야 합니다.

## 결함 유형 자가 점검

- 거짓·과장: one-head=one-relation, 역할 자동 분화, head 수 범위 일반화.
- 논증 단절: 분할과 concat 사이에 head별 QKV/attention 출력이 빠지는 문제.
- 화면 미노출: WebGL/Plotly 공백, 숨김 frames만 index에 있고 flow에는 없는 문제.
- 화면↔본문 불일치: 버튼 라벨·상태 수·shape·수치가 본문과 다른 문제.
- 표현 경로 오류: 행렬/텐서 구조를 불필요한 3D나 플롯으로 그리는 문제.
- 분량 팽창: 시각자료 추가와 함께 같은 설명을 산문으로 반복하는 문제.
- 접근성/결정론: aria·MathML·고정 fixture·외부 요청·인라인 hex.
- 공유 파일 사고: index의 8.1·8.2 외 항목 수와 타입을 보존합니다.

## 절 사이 미해결 항목

- 각 절은 저작자 제출 → 독립 검수자 PASS → 리더 병합 순서로만 완료합니다.
- 8.3~8.6이 모두 PASS한 뒤 한 번만 프론트 동기화·전체 게이트·실브라우저 확인을 수행합니다.
