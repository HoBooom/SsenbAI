# 5장 확률과 통계 개선 저자 보고 — round 3

## 실제 diff

### Bayes 네 항 모바일 높이

- `bayes-four-boxes.sandbox.max_height_px`를 520px에서 700px로 높였습니다.
- critic이 실측한 360px 문서 높이 669px과 활성 frame 하단 635.6px을 모두 수용하므로 네 상자 아래 계산식과 evidence 재정규화 해설이 기본 경로에서 잘리지 않습니다.
- 같은 절의 자연빈도 자산도 좁은 화면의 상태별 텍스트 줄바꿈 여유를 위해 520px에서 600px로 조정했습니다.

### posterior 83:17 기하

기존 `width:68%`와 `width:22%`는 두 폭의 비가 68:22, 즉 약 75.6:24.4여서 표시 수치와 달랐습니다. 이를 한 flex 막대 안의 정확한 `5:1` 비로 바꿨습니다.

- 스팸 300: `flex: 5 1 0`
- 정상 60: `flex: 1 1 0`
- 부모: `flex-wrap:nowrap; gap:0; width:100%`
- 두 칸: `min-width:0`

따라서 막대 기하는 `5/6=83.333…%`와 `1/6=16.666…%`이고, `300:60`, 화면 라벨 `83%:17%`, 수식 `300/360=0.833`이 같은 시각 문법으로 일치합니다.

## 보호 항목

- R1의 §2·§3·§6 본문 개선과 PASS §1·§4·§5는 수정하지 않았습니다.
- R2에서 복원한 PMF·variance·Bayes 네 항·MAP·temperature·cross-entropy 판단 장면, 플롯 9개의 920px와 단일 viewBox를 유지했습니다.
- 모든 fixture, state 수, index 15개 id·순서, legacy frames와 백업 소스를 유지했습니다.
- concept/frontend/타 장은 수정하지 않았습니다.

## 독립 검산

- CSS flex 비율 독립 계산: `5/(5+1)=0.833333…`, `1/(5+1)=0.166666…`.
- Bayes 등록 높이 확인: 네 항 700px, 자연빈도 600px.
- builder 연속 2회 실행: 13개 HTML SHA-256 diff 없음.
- `mathcheck.py`: 13/13 통과, exit 0.
- `git diff --check` 통과.
