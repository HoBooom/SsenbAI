# 1장 `data-representation` 개선 저자 보고 — round 2

## 실제 수정

### iframe 높이 계약

visible 9개를 일괄 `520px`로 등록했던 값을 자산별 기하에 맞게 다시 설정했습니다.

| 자산 | R1 | R2 |
|---|---:|---:|
| `data-as-sets` | 520 | 660 |
| `tensor-dimension-ladder` | 520 | 700 |
| `tensor-block` | 520 | 660 |
| `shape-label` | 520 | 620 |
| `reshape-preserves-count` | 520 | 620 |
| `l1-l2-distance` | 520 | 1040 |
| `cosine-angle-states` | 520 | 760 |
| `cosine-length-invariance` | 520 | 680 |
| `embedding-analogy` | 520 | 900 |

`data-as-sets`는 이전에 확정된 660px 보호값을 복원했습니다. 나머지는 critic의 600/772px 기하 추정에서 stage와 제목·버튼을 모두 담도록 여유를 두었습니다.

### 한국어 접근성

- matplotlib→SVG 경로 C 5개 HTML의 문서 언어를 `lang="ko"`로 수정했습니다.
- 재생성해도 되돌아가지 않도록 5개 생성 소스가 출력 직후 문서 언어를 결정론적으로 교정하게 했습니다.
- `tensor-dimension-ladder`의 이미지 대체 이름에 `shape ()/(3,)/(4,3)/(2,4,3)`, 축 0/1/2/3, 원소 1/3/12/24의 전체 대응을 넣었습니다.
- `tensor-block`의 대체 이름에 시험 2회·학생 4명·과목 3개, `shape=(2,4,3)`, `ndim=3`, 원소 24개를 넣었습니다.

### reshape 상태 안정성

- stage의 중앙 정렬을 상단 기준 정렬로 바꿨습니다.
- grid에 3행 높이와 같은 `min-height:137px`를 주어 `(2,6)`, `(12,)`, `(3,4)` 상태에서 첫 셀과 아래 readout 기준이 흔들리지 않게 했습니다.
- 셀 폭을 `min(48px, (100vw - 92px)/12)`로 정하고 12열에도 같은 CSS 변수를 사용했습니다. 360px에서도 한 줄 12칸이 stage 안에 들어오므로 `min-width:max-content`와 가로 스크롤을 제거했습니다.
- 값 0~11, 상태 수·순서, shape, total 12 fixture는 바꾸지 않았습니다.

## 보호 계약

- §1의 120점·96/24·조건 34, §5 코사인 fixture, §6 `[0.98,0.97] / 0.022 / 0.975 / queen`은 그대로입니다.
- §2·§3·§4 staging SHA-256은 R1과 동일합니다.
  - §2 `881cd07485b3ee80c3f2bb5efb40709b49efe60dc109c8b9b3ea02719a7dcf46`
  - §3 `fd8b53830bfb36fdcfc9f3d47c81fb50a97bdcdc60cde0b54fa54492d436a133`
  - §4 `d7b5b102f0270f136069b70663ab9c777b88badfae67c2e3b4682ae259c10ffc`
- concept.json, frontend, 레거시 WebP, `.v2-frames.py.bak`는 수정·삭제하지 않았습니다.

## 독립 재검산

- `mathcheck.py`: 9/9 통과, exit 0.
- 경로 C 5개를 연속 두 번 재생성한 SHA-256 diff 없음.
- 재생성 뒤에도 5개 문서 모두 `<html lang="ko">` 확인.
- index JSON 파싱, 자산별 높이 값, 13개 id 불변 확인.
- reshape에서 `overflow:hidden`, 상단 정렬, 반응형 `--cell`, `min-width:max-content` 제거를 확인했습니다.
- 본문 상태 라벨과 수학 claims는 R1에서 검증된 값에서 바뀌지 않았습니다.
- `git diff --check` 통과.
