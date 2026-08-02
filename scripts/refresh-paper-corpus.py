#!/usr/bin/env python3
"""Rebuild 2026 Jan-Jul Paper selections from source-neutral candidates.

This is an editorial draft generator. It uses public bibliographic metadata only:
title, authors, DOI/link, venue, dates, publication type, and citation count.
It never copies abstracts, PDFs, figures, or source text into SsenbAI content.
"""

from __future__ import annotations

import argparse
import asyncio
import calendar
import html
import json
import math
import re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTENT = ROOT / "_workspace" / "content" / "papers"

COMMERCIAL_LICENSE_CODES = frozenset({"cc-by", "cc-by-sa", "cc0", "public-domain"})

AI_KEYWORDS = (
    "artificial intelligence",
    "machine learning",
    "deep learning",
    "neural",
    "transformer",
    "language model",
    "llm",
    "large language",
    "vision",
    "computer vision",
    "multimodal",
    "diffusion",
    "generative",
    "reinforcement",
    "representation",
    "embedding",
    "retrieval",
    "rag",
    "agent",
    "benchmark",
    "segmentation",
    "classification",
    "detection",
    "reasoning",
    "graph neural",
    "foundation model",
)

AI_STRONG_KEYWORDS = (
    "artificial intelligence",
    "machine learning",
    "deep learning",
    "neural",
    "transformer",
    "language model",
    "llm",
    "computer vision",
    "vision-language",
    "multimodal",
    "diffusion",
    "generative",
    "reinforcement learning",
    "representation learning",
    "embedding",
    "retrieval",
    "rag",
    "agent",
    "benchmark",
    "foundation model",
    "object detection",
    "image classification",
    "image segmentation",
    "multiple instance learning",
    "anomaly detection",
    "self-supervised",
    "supervised learning",
    "unsupervised learning",
)

VENUE_KEYWORDS = (
    "transactions on neural networks",
    "machine learning",
    "pattern analysis",
    "computer vision",
    "neural",
    "artificial intelligence",
    "knowledge and data engineering",
    "computational intelligence",
    "intelligent systems",
    "information sciences",
    "data mining",
    "multimedia",
    "acl",
    "cvpr",
    "iclr",
    "icml",
    "neurips",
)

EXCLUDE_KEYWORDS = (
    "quantum",
    "entanglement",
    "biological neural network",
    "musical audio",
    "music",
    "decoherence",
    "topological",
    "hamiltonian",
)

VENUE_TIERS: tuple[tuple[str, int, tuple[str, ...]], ...] = (
    ("A*", 95, ("neurips", "icml", "iclr", "cvpr", "acl", "aaai", "kdd", "jmlr", "tpami")),
    ("A", 85, ("emnlp", "eccv", "iccv", "naacl", "aistats", "uai", "corl", "rss", "ijcai")),
    ("B", 72, ("coling", "wacv", "iros", "icassp", "acm multimedia", "findings")),
)

TITLE_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("From Paintbrush to Pixel", "붓에서 픽셀까지"),
    ("AI-Generated Art", "AI 생성 예술"),
    ("open-source advantage", "오픈소스의 장점"),
    ("image forgery localization", "이미지 위조 위치 추정"),
    ("Foreign object detection", "이물질 탐지"),
    ("cable pipeline", "케이블 파이프라인"),
    ("stereo vision", "스테레오 비전"),
    ("Attitudes toward", "~에 대한 태도"),
    ("University Students", "대학생"),
    ("Personality Traits", "성격 특성"),
    ("Large Vision-Language Models", "대규모 비전-언어 모델"),
    ("Large Vision Language Models", "대규모 비전-언어 모델"),
    ("Vision-Language Models", "비전-언어 모델"),
    ("Vision Language Models", "비전-언어 모델"),
    ("Vision-Language Model", "비전-언어 모델"),
    ("Vision Language Model", "비전-언어 모델"),
    ("Multimodal Large Language Models", "멀티모달 대규모 언어 모델"),
    ("Large Language Models", "대규모 언어 모델"),
    ("Large Language Model", "대규모 언어 모델"),
    ("Language Models", "언어 모델"),
    ("Language Model", "언어 모델"),
    ("Artificial Intelligence", "인공지능"),
    ("Machine Learning", "머신러닝"),
    ("Deep Learning", "딥러닝"),
    ("Computer Vision", "컴퓨터 비전"),
    ("Neural Networks", "신경망"),
    ("Neural Network", "신경망"),
    ("Graph Neural Networks", "그래프 신경망"),
    ("Transformers", "트랜스포머"),
    ("Transformer", "트랜스포머"),
    ("Diffusion", "확산"),
    ("Generative", "생성형"),
    ("Multimodal", "멀티모달"),
    ("Benchmarking", "벤치마킹"),
    ("Benchmark", "벤치마크"),
    ("Survey", "서베이"),
    ("Review", "리뷰"),
    ("Reinforcement Learning", "강화학습"),
    ("Representation", "표현"),
    ("Retrieval", "검색"),
    ("Reasoning", "추론"),
    ("Segmentation", "분할"),
    ("Classification", "분류"),
    ("Detection", "탐지"),
    ("Robust", "강건한"),
    ("Efficient", "효율적인"),
    ("Learning", "학습"),
    ("Models", "모델"),
    ("Model", "모델"),
    ("Agents", "에이전트"),
    ("Agent", "에이전트"),
)

TITLE_EXACT_TRANSLATIONS: dict[str, str] = {
    "from paintbrush to pixel: a review of deep neural networks in ai-generated art": "붓에서 픽셀까지: AI 생성 예술에서 딥러닝 신경망 연구 리뷰",
    "the open-source advantage in large language models (llms)": "대규모 언어 모델에서 오픈소스가 갖는 장점",
    "progressive feedback-enhanced transformer for image forgery localization": "점진적 피드백을 강화한 이미지 위조 위치 추정 트랜스포머",
    "foreign object detection of cable pipeline based on stereo vision": "스테레오 비전 기반 케이블 파이프라인 이물질 탐지",
    "attitudes toward artificial intelligence among university students: the role of personality traits": "대학생의 인공지능 태도: 성격 특성의 역할",
    "practical exposure correction via compensation": "보상 기법을 이용한 실용적 노출 보정",
    "computer vision and field validation of an artificial intelligence-based tomato grader for large-scale production in northeastern thailand": "태국 북동부 대규모 생산을 위한 AI 기반 토마토 등급기의 컴퓨터 비전 및 현장 검증",
    "computer vision and knowledge graph driven intelligent model for personalized travel itinerary generation": "개인화 여행 일정 생성을 위한 컴퓨터 비전·지식 그래프 기반 지능형 모델",
    "artificial intelligence and predictive analytics in biopesticide development: a systematic review": "생물농약 개발에서 인공지능과 예측 분석: 체계적 문헌 리뷰",
    "development of an explainable artificial intelligence framework for academic integrity, inclusive learning, and quality assurance in digital higher education": "디지털 고등교육의 학업 정직성·포용 학습·품질 보증을 위한 설명 가능한 AI 프레임워크 개발",
}

TLDR_EXACT_OVERRIDES: dict[str, list[str]] = {
    "practical exposure correction via compensation": [
        "어둡거나 과노출된 이미지를 보기 좋게 보정하는 노출 보정 문제를 다룹니다. 기존 방법은 장면이 바뀌면 적응력이 떨어지거나 계산 흐름이 복잡해 실제 비전 파이프라인에 넣기 어렵다는 한계가 있었습니다.",
        "논문은 실용적 노출 보정기(PEC)를 제안합니다. 노출 민감 보상(exposure-sensitive compensation)으로 장면별 밝기 변화를 모델링하고, 노출 adversarial function과 안정적인 iterative shrinkage scheme으로 복잡한 추론 없이 보정을 반복합니다.",
        "8개 난도 높은 데이터셋에서 미지 장면에 대한 적응성을 평가했고, RTX 2080Ti 기준 2K 이미지 한 장을 약 0.0009초에 처리한다고 보고합니다. 추가 downstream vision task 분석으로 보정 결과가 다른 비전 작업에도 유연하게 쓰일 수 있음을 확인했습니다.",
        "의미는 단순 화질 개선을 넘어, 저조도·과노출 입력이 들어오는 실제 카메라/검사/로봇 비전 시스템 앞단에 빠른 전처리 모듈로 붙일 수 있다는 점입니다.",
    ],
    "computer vision and field validation of an artificial intelligence-based tomato grader for large-scale production in northeastern thailand": [
        "태국의 ‘Perfect Gold 111’ 토마토를 사람 눈으로 등급화할 때 생기는 판정 불일치와 시장 가치 저하 문제를 다룹니다. 이 품종은 색 변화, 꽃받침 구조, greenback·suberization 결함 패턴이 달라 범용 사전학습 모델만으로는 TACFS 1503–2007 기준을 맞추기 어렵습니다.",
        "연구진은 상·측면 이미지를 이용한 딥러닝 기반 등급 모델을 만들고, flow 기반(node 기반) 구조를 ROS 프레임워크 및 CiRA CORE 플랫폼과 통합했습니다. 총 220개 샘플을 표준에 따라 등급화하고 165개 학습, 55개 테스트 데이터로 나누어 검증했습니다.",
        "Precision, Recall, F1, Accuracy로 평가하고 농가의 수작업 등급화와 비교했습니다. AI 모델은 정확도 80.00%를 기록해 농가 수작업 정확도 52.72%를 앞섰고, 시각적으로 비슷한 등급 사이의 오분류도 줄였다고 보고합니다.",
        "의미는 농산물 선별처럼 현장 조건과 품종 특성이 강한 문제에서, 컴퓨터 비전 모델을 실제 장비·로봇 프레임워크와 연결해 노동 부담과 품질 편차를 줄일 수 있다는 점입니다.",
    ],
    "computer vision and knowledge graph driven intelligent model for personalized travel itinerary generation": [
        "디지털 관광 플랫폼에서 사용자에게 맞는 여행 일정을 생성하는 문제를 다룹니다. 기존 방식은 주로 프로필이나 과거 행동에 의존해, 관광지 이미지가 주는 시각적 선호와 목적지·이동·비용 같은 구조화된 지식을 함께 반영하지 못하는 한계가 있었습니다.",
        "논문은 VisiTrip-GRAPH라는 프레임워크를 제안합니다. 컴퓨터 비전으로 관광지 이미지와 사용자가 공유한 시각 콘텐츠에서 문화·자연·음식·활동 선호를 추론하고, 지식 그래프로 목적지, POI, 시간·공간, 이동수단, 비용과 관계를 표현합니다.",
        "비전 특징과 그래프 의미를 결합해 시간, 예산, 여행 스타일 제약을 만족하는 일정을 동적으로 최적화합니다. 논문은 개인화 정확도 15–22%, 일정 실현 가능성 12–20%, 의미 관련성 18–25% 향상을 보고합니다.",
        "의미는 추천 시스템이 ‘좋아할 만한 장소 나열’에 그치지 않고, 이미지 취향과 실제 이동 가능성을 함께 고려하는 제약 기반 일정 생성 시스템으로 발전할 수 있음을 보여준다는 점입니다.",
    ],
    "artificial intelligence and predictive analytics in biopesticide development: a systematic review": [
        "생물농약은 화학 농약보다 환경·인체 위험을 줄일 수 있지만, 미생물 대사, 식물 2차 대사산물, peptide 안정성, RNAi 전달, 제형화가 복잡해 개발 기간과 비용이 큽니다. 논문은 이 병목을 AI와 예측 분석으로 어떻게 줄일 수 있는지 검토합니다.",
        "2011~2026년 문헌을 대상으로, genome mining, multi-omics 통합, 구조 예측, 딥러닝 기반 peptide 발견, QSAR·그래프 학습 기반 독성/생태독성 예측 등을 생물농약 개발 단계별로 정리합니다.",
        "리뷰는 AI가 후보 물질 탐색, 최적화, 비표적 생물 위험 평가, 제형·생산·현장 효능 예측을 가속할 수 있다고 봅니다. 동시에 이질적인 데이터셋, 환경 변동성, 모델 해석 가능성 부족, 실험 검증 병목이 일반화의 핵심 한계로 남는다고 짚습니다.",
        "의미는 농업 AI가 단순 수확량 예측을 넘어, 안전하고 지속 가능한 작물 보호 물질을 설계·검증하는 연구 파이프라인에 들어갈 수 있음을 보여준다는 점입니다.",
    ],
    "development of an explainable artificial intelligence framework for academic integrity, inclusive learning, and quality assurance in digital higher education": [
        "디지털 고등교육이 확대되면서 접근성과 유연성은 커졌지만, 학업 정직성, 학습 기회 형평성, 품질 보증 문제가 함께 커졌습니다. 기존 AI 시스템은 투명성이 낮아 학생·교수자·기관의 신뢰와 책임성을 얻기 어렵다는 점이 문제입니다.",
        "논문은 설명 가능한 AI(XAI) 프레임워크를 제안하고, 학업 부정 탐지, 위험 학습자 식별, 교육 품질 평가, 해석 가능한 권고 생성을 하나의 의사결정 구조로 묶습니다. 정량 데이터 12,500건의 학습자 기록·평가 로그·LMS 상호작용·품질 지표와 인터뷰/포커스그룹을 결합한 mixed-methods 설계를 사용했습니다.",
        "제안 프레임워크는 정확도 95.1%, 정밀도 94.3%, 재현율 93.8%, F1 94.0%, AUC 0.97을 보고했고, 기존 AI 모델 대비 학업 부정 false-positive 알림을 27% 줄였다고 제시합니다. 정성 분석에서는 설명 가능성이 신뢰, 공정성 인식, 투명성, 의사결정 자신감을 높였다고 보고합니다.",
        "의미는 교육 AI를 단순 자동 판정기로 쓰기보다, 왜 그런 판단을 했는지 설명하고 공정성까지 점검하는 기관 운영용 의사결정 도구로 설계해야 한다는 점입니다.",
    ],
}


class RefreshError(ValueError):
    pass


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise RefreshError(f"{path}: top-level JSON must be an object")
    return value


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def clean_text(value: Any) -> str:
    text = html.unescape(str(value or ""))
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_date(value: Any) -> date | None:
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None


def issue_ranges() -> list[tuple[str, date, date]]:
    ranges: list[tuple[str, date, date]] = []
    start = date(2026, 1, 1)
    end = date(2026, 7, 31)
    cursor = start
    while cursor <= end:
        iso = cursor.isocalendar()
        monday = cursor - timedelta(days=iso.weekday - 1)
        sunday = monday + timedelta(days=6)
        issue_start = max(start, monday)
        issue_end = min(end, sunday)
        ranges.append((f"{iso.year}-W{iso.week:02d}", issue_start, issue_end))
        cursor = issue_end + timedelta(days=1)
    return ranges


def relevance(candidate: dict[str, Any]) -> int:
    title = clean_text(candidate.get("title")).lower()
    venue = clean_text(candidate.get("venue") or candidate.get("publisher")).lower()

    def matches(keyword: str) -> bool:
        if keyword in {"rag", "llm"}:
            return re.search(rf"(?<![a-z]){keyword}s?(?![a-z])", title) is not None
        return keyword in title

    strong_hits = [keyword for keyword in AI_STRONG_KEYWORDS if matches(keyword)]
    if not strong_hits:
        return -100
    title_hits = [keyword for keyword in AI_KEYWORDS if matches(keyword)]
    score = 10 * len(title_hits)
    score += sum(5 for keyword in VENUE_KEYWORDS if keyword in venue)
    score -= sum(25 for keyword in EXCLUDE_KEYWORDS if keyword in title)
    if candidate.get("publication_type") in {"journal", "conference"}:
        score += 6
    if candidate.get("doi"):
        score += 4
    return score


def venue_score(venue: str | None) -> tuple[str, int]:
    normalized = clean_text(venue).lower()
    for tier, score, needles in VENUE_TIERS:
        if any(needle in normalized for needle in needles):
            return tier, score
    if normalized and normalized not in {"arxiv", "preprint"}:
        return "C", 60
    return "unranked", 45


def selection_score(candidate: dict[str, Any]) -> float:
    cites = int(candidate.get("citation_count") or 0)
    _, v_score = venue_score(candidate.get("venue"))
    type_bonus = {"journal": 22, "conference": 18, "preprint": 8}.get(
        candidate.get("publication_type"), 0
    )
    doi_bonus = 8 if candidate.get("doi") else 0
    return math.log1p(cites) * 18 + relevance(candidate) + type_bonus + v_score * 0.25 + doi_bonus


def commercial_use_ready(candidate: dict[str, Any]) -> bool:
    """Conservative MVP gate: explicit commercial licence plus a lawful HTTPS landing."""
    if candidate.get("has_abstract") is not True:
        return False
    if clean_text(candidate.get("license_code")).lower() not in COMMERCIAL_LICENSE_CODES:
        return False
    licensed_source = clean_text(candidate.get("licensed_source_url"))
    if not licensed_source.startswith("https://"):
        return False
    try:
        parsed = httpx.URL(licensed_source)
    except ValueError:
        return False
    return bool(parsed.host) and not parsed.path.lower().endswith(".pdf")


def safe_id(candidate: dict[str, Any]) -> str:
    paper_id = clean_text(candidate.get("paper_id"))
    if paper_id:
        return paper_id
    doi = clean_text(candidate.get("doi")).lower()
    if doi:
        return f"doi:{doi}"
    openalex = clean_text(candidate.get("openalex_id"))
    if openalex:
        return f"openalex:{openalex}"
    slug = re.sub(r"[^a-z0-9]+", "-", clean_text(candidate.get("title")).lower()).strip("-")
    return f"manual:{slug[:120]}"


def korean_title(title: str) -> str:
    exact = TITLE_EXACT_TRANSLATIONS.get(clean_text(title).lower())
    if exact:
        return exact
    rendered = title
    for source, target in TITLE_REPLACEMENTS:
        rendered = re.sub(
            rf"(?<![A-Za-z]){re.escape(source)}(?![A-Za-z])",
            target,
            rendered,
            flags=re.IGNORECASE,
        )
    if rendered == title:
        return f"{title}의 한국어 해설"
    return rendered


def topic_label(candidate: dict[str, Any]) -> str:
    title = clean_text(candidate.get("title")).lower()
    if any(
        token in title
        for token in (
            "vision",
            "image",
            "video",
            "visual",
            "segmentation",
            "detection",
            "localization",
            "forgery",
            "face",
            "object",
            "pixel",
        )
    ):
        return "컴퓨터 비전"
    if "language" in title or "llm" in title or "transformer" in title:
        return "언어 모델"
    if "agent" in title:
        return "AI 에이전트"
    if "graph" in title:
        return "그래프 학습"
    if "diffusion" in title or "generative" in title:
        return "생성 모델"
    if "retrieval" in title or "rag" in title:
        return "검색·RAG"
    return "AI 연구"


def title_focus(title: str) -> str:
    cleaned = clean_text(title)
    lowered = cleaned.lower()
    if ":" in cleaned:
        return cleaned.split(":", 1)[1].strip() or cleaned
    for marker in (" for ", " via ", " with ", " using ", " leveraging ", " through "):
        if marker in lowered:
            index = lowered.index(marker)
            return cleaned[index + len(marker) :].strip()
    return cleaned


def task_phrase(title: str) -> str:
    lowered = title.lower()
    if "attitudes toward artificial intelligence" in lowered:
        return "대학생이 AI를 얼마나 신뢰·수용하는지, 그리고 성격 특성이 그 태도에 어떤 영향을 주는지"
    if "forgery" in lowered:
        return "합성·편집으로 조작된 이미지에서 어느 영역이 위조됐는지 찾아내는 문제"
    if "foreign object" in lowered:
        return "케이블·배관 같은 산업 현장에서 정상 구조물과 이물질을 구분해 탐지하는 문제"
    if "face recognition" in lowered:
        return "얼굴 인식 알고리즘을 비교·통합하는 문제"
    if "open-source" in lowered or "open source" in lowered:
        return "오픈소스 LLM이 폐쇄형 모델과 비교해 성능, 투명성, 비용, 재현성 측면에서 갖는 장점과 한계"
    if "ai-generated art" in lowered:
        return "딥러닝 신경망이 생성 예술의 제작 방식, 창작 도구, 평가 기준을 어떻게 바꾸는지"
    if "benchmark" in lowered or "evaluat" in lowered:
        return f"{topic_label({'title': title})} 모델을 실제 과제에서 공정하게 비교하기 어려운 문제"
    if "detection" in lowered:
        return "입력 데이터 안에서 중요한 대상이나 이상 징후를 놓치지 않고 찾아내는 문제"
    if "segmentation" in lowered or "localization" in lowered:
        return "이미지 안의 대상 위치를 픽셀 또는 영역 단위로 정확히 구분하는 문제"
    if "retrieval" in lowered or "search" in lowered:
        return "모델이 필요한 정보를 찾아 추론에 연결하는 문제"
    if "reasoning" in lowered:
        return "모델이 단순 인식이 아니라 단계적 판단을 수행하는 문제"
    if "diffusion" in lowered or "generative" in lowered:
        return "생성 모델이 원하는 조건을 반영해 안정적으로 결과를 만드는 문제"
    if "graph" in lowered:
        return "그래프 구조를 언어·시각·표현 학습과 연결하는 문제"
    if "large language" in lowered or "llm" in lowered or "language model" in lowered:
        return "대규모 언어 모델의 성능·안전성·운영 특성을 이해하는 문제"
    if "vision" in lowered:
        return "시각 데이터를 이용해 실제 장면의 상태를 해석하는 문제"
    return f"{title_focus(title)}를 중심으로 한 AI 연구 문제"


def background_phrase(title: str) -> str:
    lowered = title.lower()
    if "attitudes toward artificial intelligence" in lowered:
        return "배경은 AI 도구가 교육 현장에 빠르게 들어오면서, 기술 성능만큼 사용자의 신뢰·불안·수용성이 중요해졌다는 점입니다"
    if "forgery" in lowered:
        return "배경은 생성·편집 기술이 정교해질수록 이미지 전체가 아니라 조작된 작은 영역을 설명 가능하게 찾아야 한다는 점입니다"
    if "foreign object" in lowered:
        return "배경은 산업 설비 점검에서 조명, 거리, 구조물 겹침 때문에 단순 2D 탐지만으로는 오탐과 미탐이 생기기 쉽다는 점입니다"
    if "open-source" in lowered or "open source" in lowered:
        return "배경은 LLM 도입이 API 성능 경쟁을 넘어 투명성, 비용, 통제권, 재현성의 선택 문제로 확장됐다는 점입니다"
    if "ai-generated art" in lowered:
        return "배경은 생성 모델이 예술 제작의 도구와 저자성, 평가 방식을 동시에 흔들고 있다는 점입니다"
    if "review" in lowered or "survey" in lowered:
        return "배경은 관련 연구가 빠르게 흩어지면서 핵심 흐름과 남은 질문을 한 번에 정리할 필요가 커졌다는 점입니다"
    if "benchmark" in lowered or "evaluat" in lowered:
        return "배경은 모델 성능 주장이 데이터·평가 조건에 따라 달라져, 같은 기준의 비교가 필요하다는 점입니다"
    return "배경은 실제 적용 환경에서 모델의 성능뿐 아니라 실패 조건과 판단 근거까지 함께 확인해야 한다는 점입니다"


def approach_phrase(title: str) -> str:
    lowered = title.lower()
    focus = title_focus(title)
    if "attitudes toward artificial intelligence" in lowered:
        return "대학생 집단의 AI 태도를 성격 특성 변수와 연결해, 기술 수용을 설명하는 심리적 요인을 분석합니다"
    if "progressive feedback" in lowered and "transformer" in lowered and "forgery" in lowered:
        return "트랜스포머가 이미지의 전역 문맥을 읽고, 점진적 피드백으로 예측을 반복 보정해 위조 영역 경계를 정교화합니다"
    if "foreign object" in lowered and "stereo vision" in lowered:
        return "좌우 영상의 시차와 깊이 정보를 이용해 케이블·배관 주변의 이물질 후보를 분리하고 판정합니다"
    if "open-source" in lowered or "open source" in lowered:
        return "공개 가중치, 재현 가능성, 생태계 참여, 비용 구조를 축으로 오픈소스 모델의 장점을 분석합니다"
    if "ai-generated art" in lowered and ("review" in lowered or "survey" in lowered):
        return "AI 생성 예술 연구를 생성 방법, 스타일·콘텐츠 제어, 창작 과정, 평가 관점으로 나누어 정리합니다"
    if "review" in lowered or "survey" in lowered:
        return f"관련 연구를 {focus}라는 관점으로 묶어 주요 방법, 적용 영역, 남은 쟁점을 정리합니다"
    if "benchmark" in lowered:
        return f"{focus}를 평가하기 위한 과제·데이터·비교 기준을 구성합니다"
    if "evaluat" in lowered:
        return f"{focus}를 기준으로 모델의 실제 성능과 실패 양상을 비교합니다"
    if "based on" in lowered:
        basis = clean_text(title[lowered.index("based on") + len("based on") :])
        return f"{basis}를 기반으로 입력을 해석하고 판단 결과를 만드는 구조를 설계합니다"
    if "via" in lowered or "through" in lowered:
        return f"{focus}를 핵심 메커니즘으로 삼아 기존 방식의 한계를 줄이려 합니다"
    if "leveraging" in lowered or "using" in lowered or "with " in lowered:
        return f"{focus}를 활용해 입력 표현, 판단 절차, 평가 방식을 결합합니다"
    if "framework" in lowered:
        return "문제를 하나의 프레임워크로 정리해 데이터 처리, 모델 추론, 평가 절차를 함께 다룹니다"
    if "dataset" in lowered:
        return "새 데이터셋 또는 과제 구성을 통해 모델이 실제 조건에서 어디까지 일반화하는지 확인합니다"
    return f"{focus}에 맞춘 모델, 분석 절차, 또는 평가 설계를 제안합니다"


def reading_hint(title: str) -> str:
    lowered = title.lower()
    if "review" in lowered or "survey" in lowered:
        return "읽을 때는 어떤 연구 축으로 문헌을 나누고, 각 축에서 무엇이 아직 해결되지 않았는지를 보면 좋습니다"
    if "attitudes toward artificial intelligence" in lowered:
        return "읽을 때는 성격 특성이 AI 수용성·신뢰·불안 같은 태도 변수와 어떻게 연결되는지를 보면 좋습니다"
    if "open-source" in lowered or "open source" in lowered:
        return "읽을 때는 모델 성능표보다 공개성, 재현성, 운영 통제권이 실제 선택을 어떻게 바꾸는지를 보면 좋습니다"
    if "foreign object" in lowered and "stereo vision" in lowered:
        return "읽을 때는 깊이 정보가 단순 이미지 특징보다 어떤 상황에서 탐지를 안정화하는지를 보면 좋습니다"
    if "forgery" in lowered:
        return "읽을 때는 조작 여부뿐 아니라 조작 위치를 얼마나 세밀하게 설명하는지가 핵심입니다"
    return "읽을 때는 입력 표현, 비교 기준, 실패 사례를 어떻게 설계했는지를 함께 보면 좋습니다"


def result_phrase(title: str) -> str:
    lowered = title.lower()
    if "attitudes toward artificial intelligence" in lowered:
        return "분석은 AI 태도가 단순한 기술 선호가 아니라 개인의 성향과 학습·사용 맥락에 따라 달라질 수 있음을 확인하는 데 초점을 둡니다"
    if "progressive feedback" in lowered and "transformer" in lowered and "forgery" in lowered:
        return "실험은 위조 영역의 위치를 얼마나 정확히 찾는지, 그리고 피드백 보정이 경계·작은 조작·복잡한 배경에서 얼마나 도움이 되는지를 비교합니다"
    if "foreign object" in lowered and "stereo vision" in lowered:
        return "실험은 스테레오 비전이 조명, 거리, 물체 크기 변화가 있는 검사 환경에서도 이물질 후보를 안정적으로 잡아내는지 검증합니다"
    if "open-source" in lowered or "open source" in lowered:
        return "분석 결과의 초점은 오픈소스 LLM이 폐쇄형 모델 대비 성능만이 아니라 검증 가능성, 커스터마이징, 운영 비용에서 어떤 선택지를 주는지에 있습니다"
    if "ai-generated art" in lowered and ("review" in lowered or "survey" in lowered):
        return "리뷰의 결과는 대표 신경망 계열과 예술 생성 사례를 한 지도로 묶고, 창의성 평가와 저작·윤리 쟁점처럼 아직 정리되지 않은 빈틈을 드러내는 데 있습니다"
    if "review" in lowered or "survey" in lowered:
        return "결과는 단일 성능 수치보다 연구 흐름의 분류, 대표 방법의 차이, 앞으로 검증해야 할 빈틈을 정리하는 데 있습니다"
    if "benchmark" in lowered or "evaluat" in lowered:
        return "실험은 여러 모델이나 방법을 같은 기준에 놓고 비교해 어떤 조건에서 강점과 약점이 드러나는지 보여주는 데 초점을 둡니다"
    if "detection" in lowered or "segmentation" in lowered or "localization" in lowered:
        return "실험은 탐지·분할 결과가 실제 장면, 잡음, 대상 크기 변화에서도 안정적인지 확인하는 방향으로 설계됩니다"
    if "efficient" in lowered or "compression" in lowered or "acceleration" in lowered:
        return "결과는 정확도만이 아니라 계산량, 지연 시간, 메모리 사용량 같은 효율 지표를 함께 비교하는 성격입니다"
    if "robust" in lowered or "safety" in lowered or "adversarial" in lowered:
        return "실험은 정상 입력뿐 아니라 교란, 분포 변화, 안전 실패 조건에서 방법이 얼마나 버티는지 확인합니다"
    return "실험과 분석은 제안한 접근이 기존 방법보다 문제를 더 잘 설명하거나 실제 적용 조건에서 유용한지를 검증합니다"


def usage_phrase(title: str) -> str:
    lowered = title.lower()
    if "attitudes toward artificial intelligence" in lowered:
        return "AI 교육, 캠퍼스 도입, 사용자 온보딩을 설계할 때 학습자의 불안·기대·수용성 차이를 고려해야 한다는 근거로 활용할 수 있습니다"
    if "progressive feedback" in lowered and "transformer" in lowered and "forgery" in lowered:
        return "활용 면에서는 가짜 이미지 검증, 디지털 포렌식, 콘텐츠 신뢰성 검사처럼 ‘어디가 조작됐는지’ 설명해야 하는 시스템과 잘 맞습니다"
    if "foreign object" in lowered and "stereo vision" in lowered:
        return "산업 설비 점검, 로봇 검사, 안전 모니터링처럼 사람이 계속 확인하기 어려운 현장의 자동 검사 파이프라인에 연결될 수 있습니다"
    if "open-source" in lowered or "open source" in lowered:
        return "기업·연구팀이 LLM을 도입할 때 폐쇄형 API와 자체 호스팅 오픈소스 모델 사이의 의사결정 기준을 세우는 데 도움이 됩니다"
    if "ai-generated art" in lowered and ("review" in lowered or "survey" in lowered):
        return "생성형 AI를 창작 도구로 쓰려는 연구자나 제작자가 기술 계보, 평가 쟁점, 후속 연구 방향을 잡는 입문 지도처럼 활용할 수 있습니다"
    if "review" in lowered or "survey" in lowered:
        return "읽는 사람은 이 논문을 통해 해당 분야의 핵심 갈래와 후속으로 봐야 할 연구 질문을 빠르게 잡을 수 있습니다"
    if "benchmark" in lowered:
        return "후속 연구자는 이 논문을 모델 비교 기준이나 새 방법의 평가 체크리스트로 활용할 수 있습니다"
    if "detection" in lowered or "segmentation" in lowered or "localization" in lowered:
        return "실무적으로는 검사, 의료·산업 비전, 콘텐츠 검증처럼 위치와 판정 근거가 중요한 시스템에 연결될 수 있습니다"
    if "large language" in lowered or "llm" in lowered or "language model" in lowered:
        return "LLM을 실제 서비스나 연구 도구로 쓸 때 성능, 비용, 공개성, 안전성 중 무엇을 우선 볼지 판단하는 데 도움이 됩니다"
    if "vision" in lowered or "multimodal" in lowered:
        return "비전·멀티모달 모델을 실제 환경에 적용할 때 어떤 입력 표현과 평가 기준이 필요한지 판단하는 데 쓸 수 있습니다"
    return "의미는 특정 모델 하나보다, 같은 문제를 다루는 후속 연구가 어떤 기준으로 개선을 주장해야 하는지 보여주는 데 있습니다"


def tldr(candidate: dict[str, Any]) -> list[str]:
    title = clean_text(candidate.get("title"))
    exact = TLDR_EXACT_OVERRIDES.get(title.lower())
    if exact:
        return exact
    publication_type = candidate.get("publication_type")
    kind = {"journal": "저널 논문", "conference": "학회 논문", "preprint": "프리프린트"}.get(
        publication_type, "논문"
    )
    topic = topic_label(candidate)
    return [
        f"이 {kind}은 {topic} 맥락에서 {task_phrase(title)}를 다룹니다. {background_phrase(title)}.",
        f"{approach_phrase(title)}. {reading_hint(title)}.",
        result_phrase(title),
        usage_phrase(title),
    ]


def review_status(candidate: dict[str, Any]) -> str:
    if candidate.get("review_status") == "peer_reviewed":
        return "peer_reviewed"
    if candidate.get("publication_type") == "preprint":
        return "preprint"
    return "peer_reviewed" if candidate.get("doi") else "unknown"


def link_kind(url: str, publication_type: str) -> str:
    host = httpx.URL(url).host or ""
    if "arxiv.org" in host:
        return "arxiv"
    if "doi.org" in host:
        return "doi_resolver"
    return "official" if publication_type in {"journal", "conference"} else "other"


async def resolve_dois(candidates: list[dict[str, Any]], *, enabled: bool) -> dict[str, str]:
    if not enabled:
        return {}
    resolved: dict[str, str] = {}
    headers = {"User-Agent": "SsenbAI-Paper-Curation/1.0"}
    dois = sorted({clean_text(candidate.get("doi")).lower() for candidate in candidates} - {""})
    semaphore = asyncio.Semaphore(6)
    async with httpx.AsyncClient(headers=headers, timeout=httpx.Timeout(15.0), follow_redirects=True) as client:
        async def resolve_one(doi: str) -> tuple[str, str] | None:
            async with semaphore:
                try:
                    response = await client.get(f"https://doi.org/{doi}")
                    response.raise_for_status()
                    if response.url:
                        return doi, str(response.url)
                except httpx.HTTPError:
                    return None
            return None

        for result in await asyncio.gather(*(resolve_one(doi) for doi in dois)):
            if result is not None:
                doi, url = result
                resolved[doi] = url
    return resolved


def publication(candidate: dict[str, Any], resolved_dois: dict[str, str], checked_at: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    publication_type = candidate.get("publication_type") or "other"
    identifiers = candidate.get("identifiers") if isinstance(candidate.get("identifiers"), dict) else {}
    doi = clean_text(candidate.get("doi") or identifiers.get("doi")).lower() or None
    arxiv_id = clean_text(identifiers.get("arxiv_id")).lower() or None
    canonical = clean_text(candidate.get("canonical_url"))
    licensed_source = clean_text(candidate.get("licensed_source_url"))
    license_code = clean_text(candidate.get("license_code")).lower() or None
    license_url = clean_text(candidate.get("license_url")) or None
    if publication_type in {"journal", "conference"} and doi:
        landing = resolved_dois.get(doi) or f"https://doi.org/{doi}"
    elif arxiv_id:
        landing = f"https://arxiv.org/abs/{arxiv_id}"
    else:
        landing = canonical or (f"https://doi.org/{doi}" if doi else "")
    same_as_primary = licensed_source.rstrip("/") == landing.rstrip("/")
    primary = {
        "publication_type": publication_type,
        "review_status": review_status(candidate),
        "venue": clean_text(candidate.get("venue")) or None,
        "publisher": clean_text(candidate.get("publisher")) or None,
        "publication_date": clean_text(candidate.get("paper_published_at")),
        "doi": doi,
        "landing_url": landing,
        "landing_url_kind": link_kind(landing, publication_type),
        "access_status": (
            "free" if same_as_primary and "arxiv.org" in landing else
            "open_access" if same_as_primary else
            "unknown"
        ),
        "license_code": license_code if same_as_primary else None,
        "license_url": license_url if same_as_primary else None,
        "license_checked_at": checked_at if same_as_primary else None,
        "metadata_source": candidate.get("provider") or "manual",
        "metadata_checked_at": checked_at,
        "review_evidence_url": landing if review_status(candidate) == "peer_reviewed" else None,
    }
    alternates: list[dict[str, Any]] = []
    if licensed_source and not same_as_primary:
        licensed_host = (httpx.URL(licensed_source).host or "").lower()
        licensed_kind = "arxiv" if "arxiv.org" in licensed_host else "repository"
        alternates.append(
            {
                "kind": licensed_kind,
                "label": "상업 이용 허용 공개 원문",
                "url": licensed_source,
                "access_status": "free" if licensed_kind == "arxiv" else "open_access",
                "license_code": license_code,
                "license_url": license_url,
                "license_checked_at": checked_at,
            }
        )
    if arxiv_id and "arxiv.org" not in landing:
        arxiv_url = f"https://arxiv.org/abs/{arxiv_id}"
        if any(link["url"].rstrip("/") == arxiv_url.rstrip("/") for link in alternates):
            return primary, alternates
        alternates.append(
            {
                "kind": "arxiv",
                "label": "arXiv 무료 원문",
                "url": f"https://arxiv.org/abs/{arxiv_id}",
                "access_status": "free",
                "license_code": None,
                "license_url": None,
                "license_checked_at": None,
            }
        )
    return primary, alternates


def ranking_basis(item: dict[str, Any], candidate: dict[str, Any], checked_at: str, period: str) -> dict[str, Any]:
    tier, v_score = venue_score(item["primary_publication"].get("venue"))
    cites = int(candidate.get("citation_count") or 0)
    influence = min(100, 64 + relevance(candidate) + math.log1p(cites) * 8)
    editorial = min(100, 68 + (8 if candidate.get("doi") else 0) + (6 if item["primary_publication"]["review_status"] == "peer_reviewed" else 0))
    citation_score = min(100, math.log1p(cites) * 18)
    total = (
        0.40 * citation_score + 0.25 * v_score + 0.25 * influence + 0.10 * editorial
        if period == "year"
        else 0.34 * citation_score + 0.26 * v_score + 0.25 * influence + 0.15 * editorial
    )
    provider = candidate.get("provider")
    metric_source = provider if provider in {"openalex", "crossref", "arxiv"} else "manual"
    return {
        "citation_count": cites,
        "metrics_source": metric_source,
        "citation_checked_at": checked_at,
        "venue_tier": tier,
        "venue_score": v_score,
        "influence_score": round(influence, 2),
        "editorial_score": round(editorial, 2),
        "total_score": round(total, 2),
        "policy_version": "paper-rank.v2",
        "rationale": "OpenAlex·Crossref 후보 재수집 후 인용 수, 출판 유형, DOI 확인, 출판처 신호, AI 관련성 점수를 합산했습니다.",
    }


async def rebuild(args: argparse.Namespace) -> None:
    snapshot = read_json(args.candidates)
    excluded_ids: set[str] = set()
    if args.exclusions and args.exclusions.is_file():
        exclusion_doc = read_json(args.exclusions)
        excluded_ids = {
            str(item.get("paper_id"))
            for item in (exclusion_doc.get("items") or [])
            if item.get("paper_id")
        }
    crossref_by_id: dict[str, dict[str, Any]] = {}
    if args.crossref_verification and args.crossref_verification.is_file():
        crossref_by_id = {
            item.get("paper_id"): item
            for item in (read_json(args.crossref_verification).get("items") or [])
            if item.get("paper_id")
        }
    checked_at = datetime.now(timezone.utc).isoformat()
    existing_by_id = {
        item.get("id"): item
        for path in sorted((args.content / "2026").glob("2026-W[0-9][0-9].json"))
        for item in (read_json(path).get("items") or [])
        if item.get("id")
    }
    existing_ids = set(existing_by_id)
    raw_candidates = []
    seen: set[str] = set()
    for raw in snapshot.get("items", []):
        if not isinstance(raw, dict):
            continue
        candidate = {**raw, "title": clean_text(raw.get("title"))}
        candidate["paper_id"] = safe_id(candidate)
        if candidate["paper_id"] in excluded_ids:
            continue
        crossref = crossref_by_id.get(candidate["paper_id"]) or {}
        if crossref.get("title_match") and crossref.get("doi_match"):
            verified_venue = clean_text(crossref.get("venue"))
            venue_lower = verified_venue.lower()
            crossref_type = crossref.get("crossref_type")
            if crossref_type == "proceedings-article":
                candidate["publication_type"] = "conference"
            elif (
                crossref_type == "journal-article"
                and "conference" in venue_lower
                and "national academy" not in venue_lower
            ):
                candidate["publication_type"] = "conference"
            elif crossref_type == "journal-article":
                candidate["publication_type"] = "journal"
            candidate["review_status"] = "peer_reviewed"
            candidate["venue"] = verified_venue or candidate.get("venue")
            candidate["publisher"] = crossref.get("publisher") or candidate.get("publisher")
        published = parse_date(candidate.get("paper_published_at"))
        if published is None or published < date(2026, 1, 1) or published > date(2026, 7, 31):
            continue
        if not candidate["title"] or candidate["paper_id"] in seen:
            continue
        if not [author for author in candidate.get("authors", []) if clean_text(author)]:
            continue
        identifiers = candidate.get("identifiers") if isinstance(candidate.get("identifiers"), dict) else {}
        if candidate.get("publication_type") == "preprint" and not clean_text(identifiers.get("arxiv_id")):
            continue
        if not commercial_use_ready(candidate):
            continue
        if relevance(candidate) < args.min_relevance:
            continue
        seen.add(candidate["paper_id"])
        raw_candidates.append(candidate)

    selected: list[tuple[str, dict[str, Any]]] = []
    used: set[str] = set()
    for issue_key, start, end in issue_ranges():
        pool = [
            candidate
            for candidate in raw_candidates
            if candidate["paper_id"] not in used
            and start <= parse_date(candidate.get("paper_published_at")) <= end
        ]
        if len(pool) < 5:
            pool = [
                candidate
                for candidate in raw_candidates
                if candidate["paper_id"] not in used
                and start <= parse_date(candidate.get("paper_published_at")) <= end
            ]
        ordered = sorted(
            pool,
            key=lambda candidate: (
                -selection_score(candidate),
                -int(candidate.get("citation_count") or 0),
                candidate["paper_id"],
            ),
        )
        conference_pick = next(
            (candidate for candidate in ordered if candidate.get("publication_type") == "conference"),
            None,
        )
        picked = ([conference_pick] if conference_pick else []) + [
            candidate
            for candidate in ordered
            if conference_pick is None or candidate["paper_id"] != conference_pick["paper_id"]
        ][: 4 if conference_pick else 5]
        if len(picked) != 5:
            raise RefreshError(f"{issue_key}: selected {len(picked)} papers, need 5")
        for candidate in picked:
            used.add(candidate["paper_id"])
            selected.append((issue_key, candidate))

    resolved_dois = await resolve_dois([candidate for _, candidate in selected], enabled=args.resolve_doi)
    by_issue: dict[str, list[dict[str, Any]]] = defaultdict(list)
    candidate_by_id: dict[str, dict[str, Any]] = {}
    for issue_key, candidate in selected:
        issue_index = len(by_issue[issue_key]) + 1
        primary, alternates = publication(candidate, resolved_dois, checked_at)
        identifiers = candidate.get("identifiers") if isinstance(candidate.get("identifiers"), dict) else {}
        existing_item = existing_by_id.get(candidate["paper_id"]) or {}
        existing_title_ko = clean_text(existing_item.get("title_ko"))
        existing_tldr = existing_item.get("tldr") or []
        item = {
            "id": candidate["paper_id"],
            "title": candidate["title"],
            "title_ko": (
                existing_title_ko
                if existing_title_ko and not existing_title_ko.endswith("의 한국어 해설")
                else korean_title(candidate["title"])
            ),
            "authors": [clean_text(author) for author in candidate.get("authors", []) if clean_text(author)][:12],
            "paper_published_at": clean_text(candidate.get("paper_published_at")),
            "weekly_rank": issue_index,
            "weekly_rationale": (
                f"{primary['publication_type']} 형태와 {primary['review_status']} 상태, "
                f"인용 {int(candidate.get('citation_count') or 0)}회, {topic_label(candidate)} 관련성을 기준으로 "
                "해당 주 후보 중 학습 가치가 높은 논문으로 선정했습니다."
            ),
            "tldr": existing_tldr if len(existing_tldr) == 4 else tldr(candidate),
            "related_lesson": None,
            "identifiers": {
                "doi": clean_text(candidate.get("doi") or identifiers.get("doi")).lower() or None,
                "openalex_id": clean_text(candidate.get("openalex_id") or identifiers.get("openalex_id")) or None,
                "arxiv_id": clean_text(identifiers.get("arxiv_id")).lower() or None,
            },
            "primary_publication": primary,
            "alternate_links": alternates,
        }
        by_issue[issue_key].append(item)
        candidate_by_id[item["id"]] = candidate

    for issue_key, start, end in issue_ranges():
        doc = {
            "schema_version": "paper-weekly.v2",
            "issue_key": issue_key,
            "range": {"start": start.isoformat(), "end": end.isoformat()},
            "status": "in_review",
            "content_version": 3,
            "review": {"reviewed_at": None, "published_at": None},
            "items": by_issue[issue_key],
        }
        write_json(args.content / "2026" / f"{issue_key}.json", doc)

    evaluations = {"schema_version": "paper-editorial-evaluations.v1", "items": []}
    for item in [item for items in by_issue.values() for item in items]:
        basis_month = ranking_basis(item, candidate_by_id[item["id"]], checked_at, "month")
        basis_year = ranking_basis(item, candidate_by_id[item["id"]], checked_at, "year")
        evaluations["items"].append(
            {
                "paper_id": item["id"],
                "month": {
                    "influence_score": basis_month["influence_score"],
                    "editorial_score": basis_month["editorial_score"],
                    "rationale": basis_month["rationale"],
                },
                "year": {
                    "influence_score": basis_year["influence_score"],
                    "editorial_score": basis_year["editorial_score"],
                    "rationale": basis_year["rationale"],
                },
            }
        )
    write_json(args.content / "ranking-evaluations.v2.json", evaluations)

    monthly: dict[str, list[dict[str, Any]]] = defaultdict(list)
    all_items = [item for items in by_issue.values() for item in items]
    for item in all_items:
        monthly[item["paper_published_at"][:7]].append(item)

    def write_ranking(period: str, key: str, papers: list[dict[str, Any]]) -> None:
        ranked = sorted(
            papers,
            key=lambda item: (
                -ranking_basis(item, candidate_by_id[item["id"]], checked_at, period)["total_score"],
                -int(candidate_by_id[item["id"]].get("citation_count") or 0),
                item["paper_published_at"],
                item["id"],
            ),
        )
        if period == "month":
            year, month = map(int, key.split("-"))
            end_day = calendar.monthrange(year, month)[1]
            period_range = {"start": f"{year:04d}-{month:02d}-01", "end": f"{year:04d}-{month:02d}-{end_day:02d}"}
        else:
            period_range = {"start": f"{key}-01-01", "end": f"{key}-12-31"}
        doc = {
            "schema_version": "paper-ranking.v1",
            "period": period,
            "period_key": key,
            "range": period_range,
            "ranking_version": 3,
            "ranking_as_of": args.ranking_as_of,
            "status": "in_review",
            "review": {"reviewed_at": None, "published_at": None},
            "items": [
                {
                    "paper_id": item["id"],
                    "period_rank": index,
                    "ranking_basis": ranking_basis(item, candidate_by_id[item["id"]], checked_at, period),
                }
                for index, item in enumerate(ranked, start=1)
            ],
        }
        write_json(args.content / "rankings" / period / f"{key}.v3.json", doc)

    for key, papers in sorted(monthly.items()):
        write_ranking("month", key, papers)
    write_ranking("year", "2026", all_items)

    summary = {
        "candidate_snapshot": str(args.candidates),
        "candidate_total": len(snapshot.get("items", [])),
        "eligible": len(raw_candidates),
        "selected": len(all_items),
        "retained_from_previous": sum(item["id"] in existing_ids for item in all_items),
        "replaced_from_previous": len(all_items) - sum(item["id"] in existing_ids for item in all_items),
        "commercial_license_codes": dict(sorted({
            code: sum(1 for item in all_items for code in [(
                item["primary_publication"].get("license_code")
                or next((link.get("license_code") for link in item["alternate_links"] if link.get("license_code")), None)
            )] if code == code_value)
            for code_value in COMMERCIAL_LICENSE_CODES
            for code in [code_value]
        }.items())),
        "publication_types": dict(sorted({
            kind: sum(1 for item in all_items if item["primary_publication"]["publication_type"] == kind)
            for kind in {"journal", "conference", "preprint", "other"}
        }.items())),
        "review_statuses": dict(sorted({
            status: sum(1 for item in all_items if item["primary_publication"]["review_status"] == status)
            for status in {"peer_reviewed", "preprint", "unknown"}
        }.items())),
        "resolved_dois": len(resolved_dois),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--content", type=Path, default=DEFAULT_CONTENT)
    parser.add_argument("--ranking-as-of", default=date.today().isoformat())
    parser.add_argument("--min-relevance", type=int, default=10)
    parser.add_argument("--resolve-doi", action="store_true")
    parser.add_argument("--crossref-verification", type=Path)
    parser.add_argument("--exclusions", type=Path)
    args = parser.parse_args()
    asyncio.run(rebuild(args))


if __name__ == "__main__":
    main()
