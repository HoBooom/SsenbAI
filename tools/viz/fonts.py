"""시각자료 텍스트 언어·폰트 (2026-07-28 — 한국어 기본 전환).

**정책.** 자산 안 텍스트는 **한국어가 기본**이다. 본문 해설과 같은 언어로 읽히는 편이
학습에 유리하다는 사용자 결정(2026-07-28). 전문 용어는 한국어 라벨 옆에 영문을 병기할
수 있다(`정밀도(precision)`). 영어를 버리는 것이 아니라 **지금은 숨긴다** — 글로벌 버전을
위해 원문을 소스에 남겨 두고, 렌더된 자산에는 선택된 언어만 남긴다.

    from fonts import L, use_korean_font
    use_korean_font()                       # matplotlib 계열(프레임·경로 C) 첫 줄에서
    ax.set_ylabel(L("손실", "loss"))        # 기본 ko · VIZ_LANG=en 이면 en

경로 A(손저작 HTML/SVG)는 파이썬을 거치지 않으므로 같은 뜻의 규약을 마크업으로 쓴다 —
보이는 텍스트는 한국어, 영어 원문은 `data-en` 속성에 남긴다(렌더 안 됨).

    <text data-en="w small">기울기 작음</text>

**폰트.** 브라우저 렌더(경로 A·C)는 `--viz-font`(Inter → Pretendard)가 한글을 그린다.
matplotlib은 (1) webp 프레임을 실제로 굽고 (2) 경로 C에서도 글자 폭을 재서 배치를
정하므로, 한글 글리프가 있는 폰트를 등록해 둬야 한다. 기본 DejaVu Sans는 한글이 없어
두부(□)가 되거나 폭 계산이 어긋난다.
"""
from __future__ import annotations

import glob
import os
import warnings

# 우선순위: 제품 폰트(Pretendard) → macOS 기본 한글 → 흔한 오픈 한글 폰트
_FONT_GLOBS = (
    os.path.expanduser("~/Library/Fonts/Pretendard-*.otf"),
    os.path.expanduser("~/Library/Fonts/Pretendard*.ttf"),
    "/Library/Fonts/Pretendard-*.otf",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "/System/Library/Fonts/Supplemental/AppleGothic.ttf",
    "/usr/share/fonts/**/NotoSansKR*.otf",
    "/usr/share/fonts/**/NanumGothic*.ttf",
)

_resolved: str | None = None


def korean_font_family() -> str:
    """한글 글리프가 있는 폰트 계열명을 등록하고 반환. 못 찾으면 경고 후 DejaVu Sans."""
    global _resolved
    if _resolved:
        return _resolved
    from matplotlib import font_manager as fm

    for pattern in _FONT_GLOBS:
        for path in sorted(glob.glob(pattern, recursive=True)):
            try:
                fm.fontManager.addfont(path)
                _resolved = fm.FontProperties(fname=path).get_name()
                return _resolved
            except Exception:  # 손상·미지원 폰트는 다음 후보로
                continue
    warnings.warn(
        "한글 폰트를 찾지 못했습니다(Pretendard·AppleSDGothicNeo·NanumGothic 등). "
        "자산의 한글이 □로 렌더될 수 있습니다 — Pretendard를 설치하세요.",
        stacklevel=2,
    )
    _resolved = "DejaVu Sans"
    return _resolved


def use_korean_font() -> str:
    """matplotlib 기본 폰트를 한글 가능 폰트로 지정(수식 mathtext는 그대로 dejavusans)."""
    import matplotlib

    family = korean_font_family()
    matplotlib.rcParams["font.family"] = family
    return family


def lang() -> str:
    """현재 자산 언어 — 기본 `ko`. 글로벌 버전 재생성은 `VIZ_LANG=en`."""
    return (os.environ.get("VIZ_LANG") or "ko").lower()


def L(ko: str, en: str | None = None) -> str:
    """언어 선택 라벨. 영어 원문을 인자로 남겨 두는 것이 '숨김 보존'의 실체다.

    `L("기울기 작음", "w small")` → 기본 "기울기 작음", `VIZ_LANG=en`이면 "w small".
    en을 생략하면 두 언어 모두 같은 문자열(숫자·기호 라벨)로 본다.
    """
    return (en or ko) if lang() == "en" else ko
