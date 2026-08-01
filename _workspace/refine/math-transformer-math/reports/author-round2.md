# 수학 8장 `transformer-math` 개선 저자 보고 — Round 2

## 결과

독립 critic이 지적한 §5 `residual-stability-states`의 단일 결함만 수정했습니다. 기존 비교는 기준 상태에서 $h_{\ell+1}=W_\ell h_\ell$, residual 상태에서 $h_{\ell+1}=h_\ell+0.1W_\ell h_\ell$를 사용해 항등 경로뿐 아니라 sublayer 계수도 $1\to0.1$로 바뀌었습니다. 따라서 기존 곡선 차이를 residual에만 귀속할 수 없었습니다.

Round 2의 두 조건은 같은 seed 7, 같은 $h_0$, 같은 층별 $W_\ell$, 같은 40개 층, 같은 5개 경로와 같은 sublayer 함수

$$F_\ell(h)=0.1W_\ell h$$

를 사용합니다.

- **[without residual]**: $h_{\ell+1}=F_\ell(h_\ell)$
- **[residual only]**: $h_{\ell+1}=h_\ell+F_\ell(h_\ell)$

두 조건에서 달라지는 것은 항등 경로 $+h_\ell$ 하나뿐입니다. 생성 소스, HTML 제목·readout·note·상태 접근성 라벨, §5 `visual.body_md`가 이 동일한 실험을 설명하도록 맞췄습니다. 이 작은 fixture가 실제 학습의 gradient 안정성이나 모든 깊이에서의 norm 보존을 보장하지 않는다는 한계 문장은 유지했습니다.

## 변경 범위

- `_workspace/refine/math-transformer-math/sections/05-residual-and-layer-norm.json`
  - `residual-stability-states`의 상태별 해설만 수정했습니다.
- `_workspace/content/math/transformer-math/visualizations/src/residual-stability-states.py`
  - 공통 $F_\ell$을 먼저 계산하고 residual 분기에서는 오직 $+h$만 추가하도록 수정했습니다.
  - 기준 경로의 신호 소실을 숨기지 않도록 공통 로그축을 $10^{-40}$~$10^1$로 맞췄습니다.
  - 360px에서 SVG 고유 폭이 부모를 밀지 않도록 이 자산에만 반응형 최소 폭·한 열 readout 규칙을 추가했습니다.
- `_workspace/content/math/transformer-math/visualizations/residual-stability-states.html`
  - 위 소스로 재생성했습니다.
- 이 보고서만 새로 작성했습니다.

§1·§2·§3·§4·§6, 다른 visual, `concept.json`, notebook, frontend, 다른 장은 Round 2에서 수정하지 않았습니다.

## 보호 계약

- staging 6절의 `id`와 `title`: 원본과 전부 일치.
- code/static output: **5/5 원본과 문자 단위 일치**.
- aggregate concept 메모리 병합 `validate_concept`: 위반 **0**.
- index: **20개** 유지 (`interactive` 19 + hidden `frames` 1).
- visible visual: **19개**, visible state: **53개** 유지.
- v2 backup source **19개**, 기존 frame 디렉터리 **20개** 유지.
- 수정 자산의 두 상태는 같은 `viewBox` 한 종류를 사용합니다.

## 검증 증거

- `backend/.venv/bin/python tools/viz/mathcheck.py .../visualizations` → **19/19 PASS**.
- 수정 source 연속 2회 재생성 SHA-256 → 두 번 모두 `45aee98556279fb547a8ac38555957c8b7221eeb39828845761fb91fdfa47366`로 결정론 일치.
- 수정 HTML에서 `Math.random`·`Date.now`·`eval(` 및 외부 네트워크 참조 0.
- Playwright 실제 viewport QA:
  - 360px, **[without residual]**: `clientWidth=360`, `scrollWidth=360`.
  - 360px, **[residual only]**: `clientWidth=360`, `scrollWidth=360`.
  - 768px, **[without residual]**: `clientWidth=768`, `scrollWidth=768`.
  - 768px, **[residual only]**: `clientWidth=768`, `scrollWidth=768`.
  - 네 경우 모두 제목·두 상태 버튼·축 끝값 40·readout·note가 잘림 없이 보이고 상태 전환 뒤 레이아웃 점프가 없습니다.

## 저자 자가판정

critic의 인과 결함은 해소했습니다. 화면의 곡선 차이는 이제 동일한 $F_\ell$에 항등 경로를 더했는지 여부로만 생깁니다. Round 1에서 PASS였던 §1·§2·§3·§4·§6과 보호 계약에는 새 변경을 가하지 않았습니다.
