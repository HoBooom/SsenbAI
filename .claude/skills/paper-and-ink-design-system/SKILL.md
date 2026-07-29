---
name: paper-and-ink-design-system
description: "SsenbAI UI의 Paper & Ink 디자인 시스템 표준. warm ink·화이트/크림 표면·헤어라인·3~8px 각진 라운드·coral 마케팅 CTA·app blue 제품 액션·Inter/Pretendard 타이포를 적용한다. 모든 화면·컴포넌트·스타일·색상·타이포·레이아웃 작업 시 반드시 사용하고 design.md를 정본으로 따른다. frontend-engineer 전용."
---

# Paper & Ink Design System

모든 SsenbAI UI 작업에서 루트 `design.md`를 시각 정본으로 사용한다. 이 스킬은 구현 시 놓치기 쉬운 핵심 제약만 요약한다.

## 적용 범위

- 웹 화면, 컴포넌트, 내비게이션, 폼, 카드, 마케팅 섹션, 관리 콘솔에 적용한다.
- 학습 시각자료(2D 자체완결 HTML·3D plotly)는 `tools/viz/DESIGN.md` **v3 통합 표준**(2026-07-27)을 따른다. **v3부터 2D는 정적/조작 구분 없이 자체완결 HTML 하나이고, matplotlib webp `frames`는 동결 레거시다. [v3.1] 다만 수치 플롯은 matplotlib으로 그리되 `tools/viz/mplsvg.py`가 SVG로 뽑아 팔레트를 `--viz-*` 토큰으로 치환해 HTML에 심는다 — 출력 포맷은 여전히 HTML 하나다.** 시각자료 팔레트는 P&I 계열(ink #37352f·coral #EB5757)로 정렬되어 있으나, UI 컴포넌트 토큰과 시각자료 토큰(`tools/viz/tokens.css`의 `--viz-*`)은 여전히 별개 체계다.
- `assets/design_v2/ref_html/`과 `frontend/design-ref/`는 시안 대조 자료이며, 현재 기능·계약을 삭제하는 근거로 사용하지 않는다.

## 필수 토큰

| 역할 | 토큰 | 값 |
|---|---|---|
| 기본 글자 | `--ink` | `#37352F` |
| 보조 글자 | `--ink-secondary` | `#787774` |
| 약한 글자 | `--ink-muted` | `#9B9A97` |
| 캔버스 | `--canvas` | `#FFFFFF` |
| 앱 표면 | `--canvas-soft` | `#F7F6F3` |
| 경계선 | `--hairline` | `#E9E9E7` |
| 마케팅 액션 | `--primary` | `#EB5757` |
| 제품 내 액션 | `--app-accent` | `#2EAADC` |

새 컴포넌트에서 원시 hex를 직접 쓰지 말고 기존 CSS 변수·Tailwind 테마 토큰을 사용한다. 토큰 정의 파일에서의 값 선언은 허용한다.

## 구현 규칙

1. 마케팅 CTA는 coral, 제품 내부의 저장·다음·생성 같은 액션은 app blue를 사용한다. 두 색을 같은 의미의 경쟁 CTA로 사용하지 않는다.
2. 기본 표면은 흰색, 보드·사이드바·강조 영역은 warm cream을 사용한다. 구조는 1px hairline으로 드러낸다.
3. 일반 칩·버튼·카드는 3~8px의 각진 radius를 사용한다. `9999px` pill은 아바타·신호등 점처럼 원형이어야 하는 요소에만 허용한다.
4. 카드에 큰 확산 그림자나 글로우를 넣지 않는다. `design.md`의 compact shadow만 사용한다.
5. 타이포는 Inter + Pretendard + Noto Sans KR 순서다. 헤딩은 굵고 음수 자간을 사용하며, 한글 제목에는 `word-break: keep-all`을 유지한다.
6. 태그 색은 분류·상태에만 사용한다. 액션 의미를 태그 팔레트로 표현하지 않는다.
7. 로딩·빈 상태·오류 상태까지 같은 토큰과 위계를 유지한다.

## 검증

- `design.md`의 토큰과 실제 CSS 변수 값이 일치하는지 확인한다.
- UI 소스의 신규 원시 hex, 과도한 pill, 8px 초과 일반 카드 radius, 임의 그림자를 검색한다.
- 마케팅/제품 액션 색 역할이 뒤섞이지 않았는지 확인한다.
- 참조 시안과 대조하되 기존 인증·권한·API·편집 기능이 보존됐는지 함께 검증한다.
