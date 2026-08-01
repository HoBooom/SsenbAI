# 4장 §4 코드 해설 반응형 개선 R4

## 판정

PASS — `clip_grad` 코드 해설의 긴 인라인 KaTeX가 prose 컨테이너의 최소 폭을 425px까지 밀던 원인을 staging에서 제거했습니다.

## 변경

- 한 문장 안에 있던 clipping 공식을 독립 display 수식 블록으로 분리했습니다.
- 긴 PyTorch 호출 문자열은 API 이름 `clip_grad_norm_`과 설정값 `max_norm=1.0`로 나누어 설명했습니다.
- 다음 수학 의미는 그대로 보존했습니다.
  - norm이 임계값보다 작으면 gradient를 통과시킵니다.
  - 임계값보다 크면 같은 비율을 곱해 방향은 보존하고 길이만 줄입니다.
  - NumPy 구현과 PyTorch API의 대응 관계는 유지됩니다.

## 보호 항목

- `clip_grad` 코드 본문은 수정하지 않았습니다.
- `static_output`의 calm/cliff 결과를 그대로 유지했습니다.
- 앞선 warmup 설명과 시각자료 참조는 수정하지 않았습니다.
- canonical 병합·sync는 수행하지 않았습니다.

## 검증 증거

- staging JSON `jq empty`: PASS.
- canonical의 §4를 staging으로 메모리상 치환한 backend `validate_concept`: 위반 `[]`.
- 문제의 긴 인라인 수식과 전체 PyTorch 호출은 prose 행에서 사라졌으며, clipping 식은 폭 안에서 독립적으로 렌더되는 display 블록이 되었습니다. 리더 병합 후 실제 `/lessons/math.optimization/s/4` 360px route에서 문서 overflow 0을 최종 확인해야 합니다.
