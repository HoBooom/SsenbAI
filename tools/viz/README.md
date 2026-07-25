# 시각자료 렌더 환경 (tools/viz)

수학 트랙 2D 정적 `type:"frames"` 시각자료(content-schema §6.1, math-track §4·§5)를 렌더하는
**전용 파이썬 환경**. Manim(기하 애니메이션)과 matplotlib(단순 2D 플롯)를 한 곳에 담아,
모든 viz 소스(`_workspace/content/*/visualizations/src/*.py`)를 이 인터프리터로 렌더한다.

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
