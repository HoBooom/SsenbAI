# 8.2 개선 저자 보고서

## 결과

- 대상: `multi-head-attention` 1개 섹션. `id`·`title`·citations를 보존했습니다.
- 주 흐름: visual 1→3개, code 1개 유지, 16→19블록입니다.
- 분량: 주 흐름 3,774→약 4,681자, 접기 0→0자입니다.
- 추정 시간: `본문/600 + visual×1 + code×2.5` 기준 9.79→약 13.30분으로 목표 10~15분 안입니다.
- 주 배치: `head-split-concat-states` → `multi-head-pattern-states` → `head-loop-vs-parallel-states`입니다. 중복 성격의 `multi-head-roles-states`는 index 후보로만 남겼습니다.

## 삭제·변경·추가

- 삭제: “attention 하나=관계 하나”, head 역할 자동 분화, 모델별 head 수의 포괄 범위, “head가 많을수록 모델도 크다” 식 단정을 제거했습니다.
- 변경: 설명의 중심을 “여러 표현 부분공간에서 관계를 병렬 탐색할 기회”로 교정했습니다. 코드의 Python head 목록 반복을 `(heads, seq, d_head)` 배치 행렬곱으로 바꿨습니다.
- 추가: 입력→head 분할→head별 Q·K·V/attention→Concat+$W^O$, 같은 입력의 두 attention 패턴, 수학 나열↔코드 병렬 텐서의 시각→설명 교차를 추가했습니다.
- 이관: 4개 frames 자산을 DESIGN v3.1 HTML로 만들고, 옛 `.py`와 WebP는 유지하며 `.v2-frames.py.bak` 4개를 추가했습니다.

## 시각자료 설계 판단

- 난점: head 분할과 합치기 사이의 Q·K·V/attention 출력이 생략되기 쉽고, 관찰된 패턴을 고정 역할로 오해하며, 수학의 나열을 실제 Python 반복으로 오해하기 쉽습니다.
- 비교: 동일 shape fixture에서 분할 단계, 동일 문장의 두 가중치 표, 나열 표기와 heads 축 텐서를 비교합니다.
- 관찰: `(3,4)→2×(3,2)→(3,4)`, query별 가중치 패턴 변화, `(1,2,3,2)` 배치 행렬곱을 확인합니다.
- 판단: multi-head는 역할을 하나씩 배정하는 장치가 아니라 여러 투영에서 패턴을 탐색할 기회를 늘리고, 구현은 head 루프가 아니라 텐서 축 병렬화로 표현된다고 판단할 수 있습니다.
- 경로: heatmap 2종은 Route C(`mplsvg`), shape·행렬·파이프라인 2종은 Route A입니다.

## 되돌리지 않은 것

- `MultiHead=Concat(head_i)W^O`, `d_model=h×d_head`, `(3,2)+(3,2)→(3,4)`, 기존 `static_output`, head 수 증가가 무조건 개선이 아니라는 주의를 보존했습니다.
- `concept.json`, 공유 `visualizations/index.json`, frontend, `notes.md`, 다른 절은 수정하지 않았습니다.

## 검증과 자가신고

- 리더 재검증: HTML 4종 `mathcheck` 4/4 PASS.
- 생성 소스 재실행 전후 SHA-256 동일, JSON 2종 파싱 PASS, 코드 실출력=`static_output` 바이트 일치, visual 3종의 모든 `**상태 라벨**` 일치 PASS.
- 자가신고: `head-split-concat-states`는 기존 0~11 숫자판 대신 섹션 코드의 X fixture를 사용해 화면↔코드 연결을 우선했습니다. shape·상태 수·학습 의도는 보존했습니다.
- 자가신고: `multi-head-roles-states`는 주 흐름의 pattern 자산과 중복되어 억지 배치하지 않았습니다.

## FAIL 해소 2차

| 지적 | 해소 내용 | 검증 근거 |
|---|---|---|
| 학습 투영과 단순 reshape가 혼동됨 | 본문·코드·`head-split-concat-states`에서 먼저 $XW_i^Q$, $XW_i^K$, $XW_i^V$를 계산하고 그 뒤 heads 축으로 묶는 순서를 분리했습니다. 숫자 관찰용 fixture만 열 선택 고정 행렬과 $Q=K=V=XW_i$를 쓰며, 실제 모델은 서로 다른 학습 가능한 dense $W_i^Q,W_i^K,W_i^V$를 쓴다고 명시했습니다. | 투영 결과와 head별 attention 출력을 독립 계산하는 mathcheck claim을 추가했고, 섹션 코드는 `einsum` 투영 뒤 배치 행렬곱을 수행합니다. |
| 동일한 두 head 번호가 0/1과 1/2로 혼재함 | 본문, pattern 시각자료, split/concat 시각자료, 수학 나열 시각자료를 모두 0 기반 `head 0`·`head 1`로 통일했습니다. | 주 흐름과 네 HTML에서 `head 2`·`head₂` 잔존 여부를 검사해 0건임을 확인했습니다. |
| 자산 ID와 같은 이름의 생성 소스가 신규 HTML을 재생성하지 못함 | 네 `src/{asset-id}.py`를 각각 Route A 또는 Route C 결정론적 생성기를 호출하고 대상 HTML 존재까지 확인하는 진입점으로 교체했습니다. 옛 소스는 `.v2-frames.py.bak`으로 보존했습니다. | 네 진입점 재실행 전후 HTML SHA-256 일치, HTML 4종 mathcheck 4/4 PASS입니다. fixture 복사 비교는 제거하고 원시 입력·수식에서 JS와 SymPy가 각각 결과를 계산하도록 수정했습니다. |

- 부모 작업의 `.is-active` 상태 전환 방식은 유지했습니다.
- 이번 해소에서도 `concept.json`, 공유 `visualizations/index.json`, frontend, `notes.md`, 다른 절은 수정하지 않았습니다.

## FAIL 해소 3차

- 대표 공식을 `head_0, …, head_{h-1}`로 바꾸어 고정 예시·코드·세 시각자료와 같은 0-기반 표기를 사용했습니다.
- 인접 산문에도 이 절이 0-기반 번호를 사용한다고 먼저 밝히고, 수학의 나열을 `head_0, head_1, …, head_{h-1}`로 통일했습니다.
- 따라서 `h=2`일 때 공식의 두 항은 화면과 코드의 head 0·head 1에 그대로 대응하며 새로운 head 2가 등장하지 않습니다.
