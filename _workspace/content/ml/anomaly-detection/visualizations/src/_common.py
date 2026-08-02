"""14장 legacy matplotlib 장면을 DESIGN v3.1 자체완결 HTML로 묶는 공용 도구.

기존 수치·seed·상태를 바꾸지 않고 SVG로 내보내며, 화면 문구만 한국어로 바꿉니다.
`VIZ_LANG=en`으로 실행하면 보존된 영문 원문을 다시 렌더할 수 있습니다.
"""
from __future__ import annotations

from html import escape
import io
import json
import os
from pathlib import Path
import re
import sys

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"
matplotlib.rcParams["svg.hashsalt"] = "ssenbai-ml14"
matplotlib.rcParams["axes.unicode_minus"] = False
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools" / "viz"))
from fonts import use_korean_font  # noqa: E402
from mplsvg import _clean  # noqa: E402
from svgkit import _tokens_root  # noqa: E402
from math_specs import VIZMATH_JS, build_math_specs  # noqa: E402

use_korean_font()

CANVAS = "#ffffff"; INK = "#37352f"
PRIMARY = "#2a6fdb"; PRIMARY_FILL = "#e3ecfb"
ORANGE = "#e07b16"; ORANGE_FILL = "#f8e8d4"
GREEN = "#128a3a"; GREEN_FILL = "#d6f0de"
RED = "#c0392b"; RED_FILL = "#f7dedb"
MUTED = "#787774"; FAINT = "#D3D1CB"

W, H = 12.8, 7.2
STATE_SVGS: dict[tuple[str, str], str] = {}
MATH_SPECS = build_math_specs()

_EXACT = {
    "Definition chain: same score, context decides the alert": "정의 사슬 — 같은 점수도 맥락에 따라 알림이 달라집니다",
    "Three anomaly types on a 60-min sensor axis (dashed = point threshold 70)": "60분 센서축의 세 이상 유형 — 파선은 단일점 임계선입니다",
    "Raw hits -> episode aggregation": "원시 초과점 → 에피소드 집계",
    "AI4I 2020 provenance card (synthetic)": "AI4I 2020 출처 카드 — 합성 데이터",
    "Normal-training-window contamination map (30-day timeline)": "정상 학습창 오염 지도 — 30일 시간축",
    "Random cuts isolate a point": "무작위 절단으로 한 점을 고립합니다",
    "Path ledger: 3 probes x 5 trees, then mean": "경로 대장 — 세 탐사점 × 다섯 트리와 평균",
    "score_samples -> (minus offset) -> decision_function": "원시 점수에서 offset을 빼 결정 점수로 바꿉니다",
    "Noise dimensions consume random split chances": "잡음 차원이 유효한 무작위 분할 기회를 소비합니다",
    "LOF compares local density, not global distance": "LOF는 전역 거리보다 지역 밀도를 비교합니다",
    "LOF outlier mode vs novelty mode": "LOF 학습 내부 탐색과 신규 관측 판정을 구분합니다",
    "Raw units vs StandardScaler before RBF distance": "원 단위와 표준화 뒤 RBF 거리를 비교합니다",
    "Immediate signals vs label-delayed performance": "즉시 신호와 라벨 지연 성능을 나눠 봅니다",
    "Alert -> review -> work order -> failure -> adjudication lineage": "알림 → 검토 → 작업 지시 → 고장 → 최종 판정 계보",
    "same score is or is not an investigation target depending on context and policy": "같은 점수도 맥락과 정책에 따라 조사 대상이 되거나 제외됩니다",
    "public license does not equal fitness for real asset decisions": "공개 라이선스가 실제 설비 판단에 적합함을 뜻하지는 않습니다",
    "outlier probe 3.0 has the shortest path in every tree": "외곽 탐사점 3.0은 모든 트리에서 경로가 가장 짧습니다",
    "default mode has no new-data predict path; do not mix the two modes": "기본 모드는 신규 데이터 예측 경로가 없습니다 — 두 모드를 섞지 않습니다",
    "same score ranking; only the tail cut moves -> -1 count and offset change": "점수 순위는 같고 꼬리 절단선만 움직여 -1 개수와 offset이 바뀝니다",
    "fixed threshold -> alert COUNT drifts;  fixed top-k -> CUTOFF score drifts": "고정 임계선은 알림 수가, 고정 top-k는 cutoff 점수가 이동합니다",
    "future labels open only AFTER detector and threshold are locked": "미래 라벨은 detector와 임계선을 잠근 뒤에만 엽니다",
    "each source observes different events with a different bias; none is complete truth": "출처마다 관찰하는 사건과 편향이 달라 어느 하나도 완전한 정답은 아닙니다",
    "reviewer sees context and sensor quality, not just the raw score": "검토자는 원시 점수뿐 아니라 맥락과 센서 품질을 함께 봅니다",
    "all evidence in -> mature label enters retraining set": "모든 근거가 모인 성숙 라벨만 재학습 집합에 들어갑니다",
    "pending is NOT a negative label -> excluded from retraining": "미성숙 상태는 음성 라벨이 아니므로 재학습에서 제외합니다",
    "recent window: labels immature -> alert performance not yet confirmable": "최근 기간창은 라벨이 미성숙해 알림 성능을 아직 확정할 수 없습니다",
    "older window: labels matured -> performance metrics finalized": "과거 기간창은 라벨이 성숙해 성능 지표를 확정할 수 있습니다",
    "invalid sensor payload is quarantined, never silently filled with 0": "유효하지 않은 센서 입력은 격리하며 0으로 조용히 채우지 않습니다",
    "incident inside train window -> boundary may absorb it as normal": "학습창 안 incident는 경계가 이상 패턴을 정상으로 흡수하게 만들 수 있습니다",
    "train window avoids known incident": "학습창이 알려진 incident를 피합니다",
    "correct: most anomalous r0 (lowest raw) leads the queue": "정방향 — 원시 점수가 가장 낮은 r0가 조사 큐 선두입니다",
    "wrong: most normal r4 (highest raw) leads -> real anomaly buried": "역방향 — 가장 정상적인 r4가 선두가 되어 실제 이상이 묻힙니다",
    "Rank stability plateaus, cost keeps rising (focus: top-20 Jaccard)": "순위 안정성은 포화되지만 비용은 계속 늘어납니다 — top-20 Jaccard",
    "Rank stability plateaus, cost keeps rising (focus: latency)": "순위 안정성은 포화되지만 비용은 계속 늘어납니다 — 지연 시간",
    "Local density vs global distance": "지역 밀도와 전역 거리를 비교합니다",
    "LOF two modes: allowed vs forbidden calls": "LOF 두 모드의 허용·금지 호출",
    "Raw units vs StandardScaler before RBF distance": "RBF 거리 계산 전 원 단위와 표준화를 비교합니다",
    "OCSVM distance before scaling": "표준화 전 OCSVM 거리",
    "OCSVM distance after scaling": "표준화 뒤 OCSVM 거리",
    "Past fit -> future scoring -> labels mature -> retrospective metric": "과거 fit → 미래 scoring → 라벨 성숙 → 회고 지표",
    "Queue only: low-score region never reviewed": "조사 큐만 사용 — 낮은 점수 영역은 검토되지 않습니다",
    "Queue + stratified random audit: missed faults become observable": "조사 큐 + 층화 무작위 감사 — 놓친 고장을 관찰할 수 있습니다",
    "Same 0.75 precision, very different evidence strength": "같은 정밀도 0.75라도 증거 강도는 크게 다릅니다",
    "Reviewer evidence panel (same time window across all panels)": "검토 근거 패널 — 모든 패널은 같은 시간창을 봅니다",
    "sensor ingestion schema gate before scoring": "점수 계산 전 센서 입력 스키마 게이트",
    "detector x policy: same score ledger, independent versions": "detector × 정책 — 같은 점수 대장과 독립 버전",
    "same replayed score ledger; alert count depends on the policy version too": "같은 재생 점수에서도 정책 버전에 따라 알림 수가 달라집니다",
    "point estimate = 0.75 (fixed)": "점추정값 0.75는 고정입니다",
    "rare에서 action까지의 정의 사슬": "희귀 사건에서 조치까지의 정의 사슬",
    "세 종류 anomaly의 센서 타임라인": "세 종류 이상 현상의 센서 타임라인",
    "원시 센서에서 alert episode까지": "원시 센서값에서 알림 에피소드까지",
    "AI4I 합성 생성 맥락 카드": "AI4I 합성 데이터 생성 맥락 카드",
    "2D 점을 고립시키는 무작위 cut": "2차원 점을 고립시키는 무작위 절단",
    "tree 다섯 개의 path ledger": "다섯 트리의 경로 대장",
    "raw score에서 alert까지의 축 변환": "원시 점수에서 알림까지의 축 변환",
    "max_samples·tree 수와 rank 안정성": "표본·트리 수와 순위 안정성",
    "무관 특징이 path를 소비하는 과정": "무관 특징이 경로를 소비하는 과정",
    "두 밀도 cluster와 local outlier": "두 밀도 군집과 지역 이상점",
    "k에 따른 neighborhood 팽창": "k에 따른 이웃 범위 팽창",
    "scaling 전후 OCSVM 거리": "표준화 전후 OCSVM 거리",
    "raw score에서 alert 정책까지": "원시 점수에서 알림 정책까지",
    "contamination별 잘리는 score 꼬리": "오염률 가정별 점수 꼬리 절단",
    "score 방향 뒤집기 오류": "점수 방향 뒤집기 오류",
    "threshold 정책과 top-k budget 비교": "임계선 정책과 상위 k건 예산 비교",
    "alert 비용과 capacity frontier": "알림 비용과 검토 용량 경계",
    "score와 세 label 출처의 합류": "점수와 세 라벨 출처의 합류",
    "top-k queue와 포착 밀도": "상위 k건 큐와 포착 밀도",
    "top-k review와 random audit 이중 표본": "상위 k건 검토와 무작위 감사 이중 표본",
    "과거 fit과 미래 회고 평가": "과거 학습과 미래 회고 평가",
    "같은 precision, 다른 검토 표본": "같은 정밀도, 다른 검토 표본",
    "raw hit에서 episode ticket까지": "원시 초과점에서 에피소드 티켓까지",
    "sensor ingestion schema gate": "센서 입력 스키마 게이트",
    "detector x policy 조합 matrix": "탐지기 × 정책 조합 행렬",
    "reviewer evidence panel": "검토자 근거 패널",
    "alert-review-maintenance-label 계보": "알림-검토-정비-라벨 계보",
    "조기 신호와 지연 성능 monitor": "조기 신호와 지연 성능 모니터",
    "anomaly": "이상",
    "torque": "토크",
    "incident": "사고 구간",
    "evidence": "근거",
    "ledger": "대장",
    "larger k:": "k가 커질수록:",
    "top-20 queue": "상위 20건 큐",
    "random audit": "무작위 감사",
    "gap": "공백",
    "future": "미래",
    "scoring": "점수 계산",
    "2 faults": "고장 2건",
    "3 faults": "고장 3건",
    "5 faults": "고장 5건",
    "month 0": "기준 월",
    "cutoff": "절단선",
    "now": "현재",
    "center 0.0": "중앙 0.0",
    "edge 0.18": "가장자리 0.18",
    "tree1": "트리1", "tree2": "트리2", "tree3": "트리3", "tree4": "트리4", "tree5": "트리5",
    "plateau": "포화 구간",
    "top-k overlap": "상위 k건 겹침",
    "dense": "조밀 영역", "sparse": "희소 영역", "probe": "탐사점",
    "LOF ~ 1: like": "LOF ≈ 1: 이웃과 비슷함",
    "LOF >> 1: sparser": "LOF ≫ 1: 이웃보다 희소함",
    "episodes": "에피소드",
    "(unit / range /": "(단위 / 범위 /",
    "order / null)": "순서 / 누락)",
    "alerts": "알림",
    "adjudication": "최종 판정",
    "queue age": "큐 대기 시간",
}

_WORDS = [
    (r"\b(\d+) min\b", r"\1분"),
    (r"\bdetector\b", "탐지기"),
    (r"\blarger k\b", "k가 커질수록"),
    (r"\bqueue age\b", "큐 대기 시간"),
    (r"\bsq dist\b", "제곱거리"),
    (r"\bRBF sim\b", "RBF 유사도"),
    (r"\btop-(\d+)\b", r"상위 \1건"),
    (r"\b(\d+) alerts\b", r"알림 \1건"),
    (r"\b(\d+) faults\b", r"고장 \1건"),
    (r"\bmissed faults\b", "놓친 고장"),
    (r"\bfaults caught\b", "포착한 고장"),
    (r"\bover capacity\b", "용량 초과"),
    (r"\bmaturity horizon\b", "라벨 성숙 시점"),
    (r"\bselection ratio\b", "선택 비율"),
    (r"\breviewer evidence panel\b", "검토 근거 패널"),
    (r"\boperational alerts\b", "운영 알림"),
    (r"\bsensor ingestion schema gate\b", "센서 입력 스키마 게이트"),
    (r"\bts < previous ts\b", "ts < 이전 ts"),
    (r"\banomaly\b", "이상"),
    (r"\btorque\b", "토크"),
    (r"\bcutoff\b", "절단선"),
    (r"\balerts\b", "알림"),
    (r"\bevidence\b", "근거"),
    (r"\bledger\b", "대장"),
    (r"\bfaults\b", "고장"),
    (r"\bfuture\b", "미래"),
    (r"\bscoring\b", "점수 계산"),
    (r"\bunit\b", "단위"),
    (r"\brange\b", "범위"),
    (r"\border\b", "순서"),
    (r"\bnull\b", "누락"),
    (r"\badjudication\b", "최종 판정"),
    (r"\blike\b", "이웃과 비슷함"),
    (r"\bsparser\b", "이웃보다 희소함"),
    (r"\bmodel features\b", "모델 입력 특징"),
    (r"\bneighborhood radius\b", "이웃 반경"),
    (r"\bWilson interval width\b", "Wilson 구간 폭"),
    (r"\beffective n\b", "유효 n"), (r"\breviewed\b", "검토"),
    (r"\blast service\b", "최근 정비"), (r"\bd ago\b", "일 전"),
    (r"\bout of range\b", "범위 초과"), (r"\breversed\b", "역전"),
    (r"\bnull field\b", "필드 누락"),
    (r"\bhigh-load\b", "고부하(high-load)"), (r"\blow-load\b", "저부하(low-load)"),
    (r"\bpoint anomaly\b", "단일점 이상(point anomaly)"),
    (r"\bcontextual anomaly\b", "맥락 이상(contextual anomaly)"),
    (r"\bcollective anomaly\b", "집단 이상(collective anomaly)"),
    (r"\boutlier\b", "이상점(outlier)"), (r"\binlier\b", "정상점(inlier)"),
    (r"\bnormal variation\b", "정상 변동"), (r"\bsensor error\b", "센서 오류"),
    (r"\binsufficient\b", "정보 부족"), (r"\bfault\b", "고장(fault)"),
    (r"\bmachine\b", "설비"), (r"\bsensor\b", "센서"),
    (r"\banomaly score\b", "이상 점수"), (r"\bscore\b", "점수(score)"),
    (r"\bthreshold\b", "임계선(threshold)"), (r"\boffset\b", "기준 이동값(offset)"),
    (r"\balert\b", "알림(alert)"), (r"\breview\b", "검토"),
    (r"\bcontext\b", "맥락(context)"), (r"\brule\b", "규칙"),
    (r"\blabel\b", "라벨(label)"), (r"\bepisode\b", "에피소드(episode)"),
    (r"\bwindow\b", "기간창(window)"), (r"\btrain\b", "학습(train)"),
    (r"\bpath\b", "경로(path)"), (r"\bmean\b", "평균"),
    (r"\bdepth\b", "깊이"), (r"\bcuts?\b", "절단"),
    (r"\bfeature\b", "특징(feature)"), (r"\bnoise\b", "잡음"),
    (r"\bscaled\b", "표준화"), (r"\braw\b", "원시"),
    (r"\bvalid\b", "정상"), (r"\bmissing\b", "누락"),
    (r"\bpending\b", "미성숙(pending)"), (r"\bmatured?\b", "성숙"),
    (r"\bmaintenance\b", "정비"), (r"\boperator\b", "운영자"),
    (r"\bdownstream\b", "후속 고장"), (r"\bpolicy\b", "정책"),
    (r"\bcost\b", "비용"), (r"\bstability\b", "안정성"),
    (r"\blatency\b", "지연 시간"), (r"\bprecision\b", "정밀도(precision)"),
    (r"\brecall\b", "재현율(recall)"), (r"\blead time\b", "선행 시간"),
    (r"\brecent\b", "최근"), (r"\bnormal\b", "정상"),
    (r"\bevent\b", "이벤트"), (r"\bhuman\b", "사람"),
    (r"\bunconfirmed\b", "미확정"), (r"\blimit\b", "상한"),
    (r"\bminute\b", "분"), (r"\bday\b", "일"),
    (r"\bvalue\b", "값"), (r"\bcount\b", "개수"),
    (r"\bneighbors?\b", "이웃"), (r"\bchosen\b", "선택"),
    (r"\bhead\b", "선두"), (r"\brequest\b", "요청"),
    (r"\bschema\b", "스키마"), (r"\bvalidator\b", "검증기"),
    (r"\bquarantine\b", "격리"), (r"\bcoverage\b", "포괄 범위"),
    (r"\bdelay\b", "지연"), (r"\bbias\b", "편향"),
    (r"\brows\b", "행"), (r"\borigin\b", "출처"),
    (r"\blicense\b", "라이선스"), (r"\bavailability\b", "가용 시점"),
    (r"\bserving use\b", "서빙 사용"), (r"\bexclude\b", "제외"),
    (r"\bwork order\b", "작업 지시"), (r"\bfeedback\b", "피드백"),
    (r"\brequired\b", "필수"), (r"\bquality\b", "품질"),
    (r"\bafter\b", "이후"), (r"\bbefore\b", "이전"),
    (r"\bwrong\b", "오류"), (r"\bcorrect\b", "정방향"),
    (r"\blower\b", "낮을수록"), (r"\bhigher\b", "높을수록"),
    (r"\bmore anomalous\b", "더 비정상"), (r"\bmost anomalous\b", "가장 비정상"),
]


def tr(value):
    """문구 원문은 코드에 남기고 화면 언어만 바꿉니다."""
    if not isinstance(value, str) or os.environ.get("VIZ_LANG") == "en":
        return value
    if value in _EXACT:
        return _EXACT[value]
    out = value
    for pattern, replacement in _WORDS:
        out = re.sub(pattern, replacement, out, flags=re.IGNORECASE)
    return out


# 기존 31개 장면의 모든 matplotlib 텍스트에 번역기를 적용합니다.
from matplotlib.text import Text  # noqa: E402
_SET_TEXT = Text.set_text


def _set_text(self, value):
    return _SET_TEXT(self, tr(value))


Text.set_text = _set_text

# ``Axes.text``와 ``Figure.text``는 문자열을 생성자에 바로 넘겨
# ``Text.set_text``를 거치지 않는 경우가 있으므로 같은 번역 경계를 둡니다.
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
_AXES_TEXT = Axes.text
_FIGURE_TEXT = Figure.text


def _axes_text(self, x, y, s, *args, **kwargs):
    return _AXES_TEXT(self, x, y, tr(s), *args, **kwargs)


def _figure_text(self, x, y, s, *args, **kwargs):
    return _FIGURE_TEXT(self, x, y, tr(s), *args, **kwargs)


Axes.text = _axes_text
Figure.text = _figure_text


def blank_ax(title=None):
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(CANVAS)
    ax.axis("off")
    ax.set_xlim(0, 12.8); ax.set_ylim(0, 7.2)
    if title:
        ax.text(6.4, 6.85, title, ha="center", va="center", fontsize=20,
                color=INK, fontweight="bold")
    return fig, ax


def chart_fig():
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_facecolor(CANVAS)
    return fig


_EXTRA_COLORS = {
    GREEN: "var(--viz-green)", GREEN_FILL: "var(--viz-green-soft)",
    RED: "var(--viz-accent)", RED_FILL: "var(--viz-accent-soft)",
    "#cccccc": "var(--viz-faint)",
}


def _capture(fig, viz_id: str, state_id: str):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, metadata={"Date": None})
    plt.close(fig)
    svg = buf.getvalue()
    for color, token in _EXTRA_COLORS.items():
        svg = re.sub(re.escape(color), token, svg, flags=re.IGNORECASE)
    svg = _clean(svg, f"{viz_id}-{state_id}")
    STATE_SVGS[(viz_id, state_id)] = svg


def save(fig, viz_id, state_id):
    _capture(fig, viz_id, state_id)


def box(ax, x, y, w, h, text, face=CANVAS, edge=INK, tcol=INK, lw=2.4, fs=15, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=face, edgecolor=edge, linewidth=lw, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tcol, fontweight="bold" if bold else "normal", zorder=3)


def arrow(ax, x0, y0, x1, y1, color=MUTED, lw=2.4, style="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style,
                                 mutation_scale=18, color=color, linewidth=lw,
                                 linestyle=ls, zorder=1))


_ASSET_SOURCE_NOTE = {
    "isolation-forest-v1": "수동 cut 위치와 path 길이를 사용한 교육용 도식이며 scikit-learn 측정값이 아닙니다.",
    "isolation-forest-v2": "고정 seed로 학습한 scikit-learn IsolationForest의 tree path를 측정했습니다.",
    "isolation-forest-v3": "고정 seed로 학습한 scikit-learn IsolationForest의 raw score·offset·decision을 측정했습니다.",
    "isolation-forest-v4": "Jaccard와 지연 시간은 trade-off를 설명하는 고정 illustrative 배열이며 benchmark 결과가 아닙니다.",
    "isolation-forest-v5": "잡음 차원별 세 지표는 경향을 설명하는 고정 illustrative 배열이며 실험 benchmark가 아닙니다.",
    "lof-ocsvm-density-v1": "고정 seed로 만든 점 fixture에 scikit-learn LOF를 적용해 측정했습니다.",
    "lof-ocsvm-density-v2": "고정 seed NumPy 점 fixture에서 probe의 유클리드 이웃 거리를 계산했으며 LOF 성능 측정값이 아닙니다.",
    "lof-ocsvm-density-v3": "scikit-learn LOF의 두 API 모드를 설명하는 계약 도식이며 측정 benchmark가 아닙니다.",
    "lof-ocsvm-density-v4": "고정 seed 점 fixture에 scikit-learn OneClassSVM을 적용해 경계를 계산했습니다.",
    "lof-ocsvm-density-v5": "세 행의 고정 NumPy fixture에서 원 단위·표준화 거리와 RBF 유사도를 계산했으며 benchmark가 아닙니다.",
    "contamination-alert-threshold-v1": "고정 seed로 학습한 scikit-learn IsolationForest의 offset과 운영 threshold를 분리해 계산했습니다.",
    "contamination-alert-threshold-v2": "고정 seed로 학습한 scikit-learn IsolationForest의 score_samples 분포에서 percentile cutoff와 꼬리 행 수를 측정했습니다.",
}

_STATE_LABELS = {
    "high-load": "고부하 모드", "low-load": "저부하 모드",
    "point": "단일점", "contextual": "맥락", "collective": "집단",
    "cooldown2": "2분 묶기", "cooldown4": "4분 묶기",
    "torque": "torque", "tool_wear": "공구 마모", "machine_failure": "결과 target",
    "window-clean": "오염 없음", "window-overlap-incident": "incident 겹침",
    "outlier": "외곽점", "inlier": "중심점", "probe-center": "중심 probe",
    "probe-edge": "경계 probe", "probe-outlier": "외곽 probe",
    "row-normal": "정상 행", "row-outlier": "외곽 행",
    "stability": "순위 안정성", "cost": "비용",
    "noise0": "잡음 없음", "noise10": "잡음 10개", "noise100": "잡음 100개",
    "probe-local-outlier": "지역 이상점", "probe-far-normal": "먼 정상점",
    "k3": "이웃 3개", "k10": "이웃 10개", "k30": "이웃 30개",
    "outlier-mode": "학습 내부 탐색", "novelty-mode": "신규 요청",
    "gamma-low": "낮은 gamma", "gamma-mid": "중간 gamma", "gamma-high": "높은 gamma",
    "raw": "원 단위", "scaled": "표준화",
    "strict": "엄격한 정책", "loose": "느슨한 정책",
    "pct1": "1% 가정", "pct5": "5% 가정", "pct10": "10% 가정",
    "lower-anomalous": "낮을수록 이상", "higher-anomalous": "높을수록 이상",
    "baseline": "기준 분포", "shifted": "이동한 분포",
    "cost-low": "놓침 비용 낮음", "cost-high": "놓침 비용 높음",
    "maintenance": "정비 기록", "operator": "운영자 검토", "downstream": "후속 고장",
    "k5": "상위 5건", "k20": "상위 20건",
    "queue-only": "조사 큐만", "queue-plus-audit": "조사 큐 + 무작위 감사",
    "month1": "첫째 달", "month2": "둘째 달", "month3": "셋째 달",
    "n4": "검토 4건", "n400": "검토 400건", "n400-clustered": "에피소드 묶음 400건",
    "cooldown-short": "짧은 cooldown", "cooldown-long": "긴 cooldown",
    "valid": "정상 입력", "unit-error": "단위 오류", "timestamp-reversal": "시간 역전",
    "missing-sensor": "센서 누락", "hold-detector": "detector 고정", "hold-policy": "정책 고정",
    "episode-A": "에피소드 A", "episode-B": "에피소드 B",
    "mature": "성숙 완료", "pending": "미성숙", "recent": "최근 기간",
    "evaluation-scarce-labels-v2:k5": "상위 5건",
    "evaluation-scarce-labels-v2:k10": "상위 10건",
    "evaluation-scarce-labels-v2:k20": "상위 20건",
}


def write_interactive(viz_id: str, title: str, section: str, states: list[tuple[str, str, str]]):
    """기존 상태 순서와 SVG를 한 DESIGN v3.1 HTML에 묶습니다."""
    frames = []
    buttons = []
    stories = []
    for index, (state_id, label_en, alt_ko) in enumerate(states):
        svg = STATE_SVGS[(viz_id, state_id)]
        svg = svg.replace(
            "<svg ",
            f'<svg role="img" aria-label="{escape(alt_ko)}" ',
            1,
        )
        on = " on" if index == 0 else ""
        pressed = "true" if index == 0 else "false"
        frames.append(f'<div class="frame{on}" data-state="{escape(state_id)}">{svg}</div>')
        buttons.append(
            f'<button type="button" data-state="{escape(state_id)}" aria-pressed="{pressed}" '
            f'data-en="{escape(label_en)}">{escape(_STATE_LABELS.get(f"{viz_id}:{state_id}", _STATE_LABELS.get(state_id, tr(label_en))))}</button>'
        )
        stories.append(
            f'<p class="story{on}" data-state="{escape(state_id)}"><strong>관찰</strong> — {escape(alt_ko)}</p>'
        )

    source_note = _ASSET_SOURCE_NOTE.get(
        viz_id, "교육용 결정론 fixture의 수치와 정책 가정을 사용했습니다."
    )

    css = _tokens_root() + """
*{box-sizing:border-box}body{margin:0;padding:14px;background:var(--viz-paper);color:var(--viz-ink);font-family:var(--viz-font);-webkit-font-smoothing:antialiased}
.kicker{margin:0 0 4px;color:var(--viz-accent);font-size:11px;font-weight:800;letter-spacing:.08em}h1{margin:0 0 7px;font-size:18px;line-height:1.3}.purpose{margin:0 0 10px;color:var(--viz-ink-70);font-size:12.5px;line-height:1.5}
.steps{display:flex;gap:7px;flex-wrap:wrap;margin:0 0 10px}.steps button{border:1px solid var(--viz-ink);border-radius:var(--viz-radius-btn);background:var(--viz-paper);color:var(--viz-ink);padding:6px 11px;font:700 12px var(--viz-font);cursor:pointer}.steps button[aria-pressed="true"]{background:var(--viz-ink);color:var(--viz-paper)}
.stage{border:1px solid var(--viz-hairline);border-radius:var(--viz-radius-panel);background:var(--viz-paper);overflow:hidden}.frame{display:none}.frame.on{display:block}.frame svg{display:block;width:100%;height:auto}.story{display:none;min-height:42px;margin:8px 0 0;padding:8px 10px;border-left:3px solid var(--viz-primary);background:var(--viz-primary-soft);font-size:12.5px;line-height:1.55}.story.on{display:block}.boundary{margin:8px 0 0;color:var(--viz-muted);font-size:11.5px;line-height:1.5}.boundary strong{color:var(--viz-accent)}
@media(max-width:480px){body{padding:10px}h1{font-size:16px}.purpose,.story{font-size:11.5px}.steps button{font-size:11px;padding:5px 8px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""
    math = MATH_SPECS.get(
        viz_id,
        {"kind": "diagram", "fixture": {"state_ids": [s[0] for s in states]}, "claims": []},
    )
    math_js = f'<script id="viz-math-js">{VIZMATH_JS}</script>' if math["kind"] == "numeric" else ""
    doc = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/><title>{escape(title)}</title>
<!-- DESIGN v3.1 migration. Fixture, seed, state count/order and learning intent are preserved from render_all.v2-frames.py.bak. -->
<style>{css}</style></head><body>
<p class="kicker" data-en="chapter 14 · anomaly detection">14장 · 이상탐지와 희귀 사건</p>
<h1 data-en="{escape(viz_id)}">{escape(title)}</h1>
<p class="purpose">상태를 바꾸며 무엇이 고정되고 어떤 운영 판단이 달라지는지 확인합니다.</p>
<div class="steps" role="group" aria-label="시각자료 상태">{''.join(buttons)}</div>
<div class="stage">{''.join(frames)}</div>{''.join(stories)}
<p class="boundary"><strong>해석 경계</strong> — 표시된 이상 점수는 고장 확률이 아니라 조사 순위를 위한 신호입니다. {escape(source_note)} AI4I가 언급되면 실제 공장 이력이 아닌 CC BY 4.0 합성 데이터로 읽습니다.</p>
<script type="application/json" id="viz-math">{json.dumps(math, ensure_ascii=False)}</script>
{math_js}
<script>(function(){{var bs=document.querySelectorAll('.steps button'),fs=document.querySelectorAll('.frame'),ss=document.querySelectorAll('.story');bs.forEach(function(b){{b.addEventListener('click',function(){{var id=b.dataset.state;bs.forEach(function(x){{x.setAttribute('aria-pressed',x===b?'true':'false')}});fs.forEach(function(x){{x.classList.toggle('on',x.dataset.state===id)}});ss.forEach(function(x){{x.classList.toggle('on',x.dataset.state===id)}})}})}})}})();</script>
</body></html>
'''
    out = Path(__file__).resolve().parent.parent / f"{viz_id}.html"
    # Matplotlib SVG path lines may carry insignificant trailing spaces. Keep
    # generated HTML byte-stable and friendly to `git diff --check`.
    clean_doc = "\n".join(line.rstrip() for line in doc.splitlines()) + "\n"
    out.write_text(clean_doc, encoding="utf-8")
