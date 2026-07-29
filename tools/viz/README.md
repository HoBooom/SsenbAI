# 시각자료 도구 (tools/viz)

## 신규 저작은 여기서 시작한다 — DESIGN v3.1 (2026-07-27)

**2D 시각자료는 트랙·정적/조작 구분 없이 자체완결 HTML 한 파일**이다
(`visualizations/{viz_id}.html` — inline SVG + CSS + vanilla JS).
규범 정의는 `docs/content-schema.md` §6.2, 저작 워크플로는 math-track §4~§5, 디자인은 `DESIGN.md`.

**출력은 항상 HTML 하나. 고르는 것은 "무엇으로 그리는가"뿐이다**(DESIGN §4.5).

| 그리는 대상 | 경로 | 도구 |
|---|---|---|
| 박스&화살표·영수증·행렬 격자·상태 비교·조작형 | **A. 직접 저작** | `template2d.html` 복사 |
| 좌표만 계산하면 되는 단순 도형 | **B. 계산형 생성** | `svgkit.py` |
| **막대·축·곡선·산점·등고선·분포·회귀선** | **C. 플롯 생성** | **`mplsvg.py`** |

| 파일 | 역할 |
|---|---|
| `DESIGN.md` | v3.1 통합 디자인 표준(정본) |
| `template2d.html` | 경로 A 출발점 — 토큰 `:root` · 상태 버튼 골격 · `viz-math` 자리 |
| `tokens.css` | 공용 `--viz-*` 토큰 |
| `mathcheck.py` | **수학 교차검증 게이트** — 자산 JS(node 단독 실행) vs sympy 독립 재계산 |
| `svgkit.py` | 경로 B — 계산 좌표 → SVG → `.html` |
| `mplsvg.py` | 경로 C — **matplotlib → 토큰화 SVG → `.html`**(webp 아님) |
| `plotly3d.py` | 3D(WebGL) 자체완결 HTML — 결정론 자동 회전 |

```bash
# 경로 A — 직접 저작
cp tools/viz/template2d.html _workspace/content/{track}/{slug}/visualizations/{viz_id}.html

# 경로 C — 플롯 생성(소스 .py를 함께 커밋)
tools/viz/.venv/bin/python _workspace/content/{track}/{slug}/visualizations/src/{viz_id}.py

# 공통 — 검증 후 프론트 동기화
python3 tools/viz/mathcheck.py _workspace/content/{track}/{slug}/visualizations   # exit 0 필수
python3 scripts/sync-viz-assets.py
```

경로 C는 색을 `mplsvg.P.*` 상수로만 쓴다 — 토큰 매핑에 없는 색이 남으면 **생성이 실패**한다.

---

## 레거시 렌더 환경 (`type:"frames"` webp — 동결)

아래는 **2026-07-27 이전에 저작된 `type:"frames"` 자산을 재렌더할 때만** 쓴다.
**webp 산출로는 신규 저작 금지.** matplotlib으로 *그리는* 것은 경로 C(`mplsvg.py`)로 계속 하며,
금지 대상은 렌더러가 아니라 **webp `frames` 산출**이다(DESIGN v3.1 §1).
v2 스펙은 `DESIGN.v2.matplotlib-frames.md.bak`.

## 설치돼 있는 것
- `manim` (Community 0.20.x) — 기하학적 내용 표준 렌더러
- `matplotlib` · `numpy` · `pillow` — 단순 플롯 + webp 변환
- 시스템 의존성(brew): `ffmpeg` · `cairo` · `pango` · `pkg-config`

## 렌더 방법
```bash
# 이 venv의 파이썬으로 소스를 실행 → frames/{viz_id}/{state}.webp 생성
tools/viz/.venv/bin/python _workspace/content/math/<slug>/visualizations/src/<viz_id>.py

# Manim Scene은 마지막 프레임만 저장(-s) 후 pillow로 webp 변환
tools/viz/.venv/bin/manim -s -qh --format png <viz_id>.py <SceneName>
```
렌더 후 `python3 scripts/sync-viz-assets.py`로 `frontend/public/`에 복사한다.

## LaTeX (MathTex 수식 라벨용 — 선택)
Manim의 `MathTex`/`Tex`(LaTeX 수식 조판)는 별도 LaTeX 배포판이 필요하다.
경량 BasicTeX 설치(관리자 암호 필요):
```bash
brew install --cask basictex
eval "$(/usr/libexec/path_helper)"
sudo tlmgr update --self
sudo tlmgr install standalone preview doublestroke relsize   # Manim이 흔히 쓰는 패키지
```
LaTeX 없이도 `Text`(유니코드 라벨)와 모든 기하 객체는 정상 렌더된다 —
프레임 텍스트는 ASCII/기호 최소화가 표준이라 대부분 LaTeX 불요.

## 주의
- `.venv/`는 gitignore 대상(용량). 소스(`.py`)와 산출 프레임(`.webp`)만 커밋한다.
- 팔레트는 `vizstyle.py` 상수를 import해 사용(v2 Paper&Ink: INK `#37352f` · PRIMARY `#2a6fdb` · ACCENT `#EB5757` — DESIGN.md §2). 소스에 hex 하드코딩 금지.
- **3D는 이 환경(matplotlib/Manim)으로 만들지 않는다** — `tools/viz/plotly3d.py`(Plotly WebGL·자동 회전, DESIGN.md §5)를 사용. `pip install plotly` 필요.
