"""진단 과목 레지스트리 (F-DIAG-002 — api-spec §8.7.1).

과목은 트랙 접두사와 1:1이다. `detail_enabled`는 "그 과목만 따로 진단할 수 있는가"이고,
이는 곧 **MVP에서 학습 가능한 교과목**(레슨 본문이 저작된 트랙)과 같은 집합이다 —
진단만 되고 학습할 곳이 없으면 결과의 로드맵이 갈 데가 없기 때문이다.
"""

from __future__ import annotations

from typing import NamedTuple


class Subject(NamedTuple):
    key: str
    label: str
    detail_enabled: bool


# 순서 = 결과 페이지 subjects[] 표기 순서(커리큘럼 진행 순서와 같게 둔다).
SUBJECTS: tuple[Subject, ...] = (
    Subject("math", "수학 for 인공지능", True),
    Subject("ml", "기계학습", True),
    Subject("dl", "딥러닝", False),
    Subject("llm", "LLM 에이전트", False),
    Subject("mlops", "배포·운영", False),
)

SUBJECT_KEYS: tuple[str, ...] = tuple(s.key for s in SUBJECTS)
BY_KEY: dict[str, Subject] = {s.key: s for s in SUBJECTS}

FULL_SCOPE = "full"
FULL_LABEL = "전체 진단"
ALLOWED_LENGTHS: tuple[int, ...] = (15, 30)

# 진단 출제 가능한 답안 형식(§8.7.2). 블록 배치는 진단 화면도 실습과 같은
# 캔버스(CodeSkeleton+BlockPalette)로 렌더한다 — 이걸 빼면 ml "코드 읽기" 문항이
# 189개 중 188개가 블록 배치라 유형 하나가 통째로 사라진다(2026-08-05 사용자 지적).
POOL_FORMATS: tuple[str, ...] = ("single_choice", "true_false", "block_placement")


def label_for(key: str) -> str:
    subject = BY_KEY.get(key)
    return subject.label if subject else key


def scope_label(scope: str) -> str:
    """결과 헤더·이력 목록에 그대로 쓰이는 사람이 읽는 모드 이름."""
    if scope == FULL_SCOPE:
        return FULL_LABEL
    return f"{label_for(scope)} 상세 진단"


def detail_subjects() -> tuple[Subject, ...]:
    return tuple(s for s in SUBJECTS if s.detail_enabled)


def subject_of(binds_lesson: str | None, concept_tags: list[str] | None) -> str | None:
    """문항의 과목 산출 — binds_lesson 트랙 접두사 우선, 없으면 concept_tags[0].

    시드 시각에 한 번 계산해 `diagnostic_items.subject`에 적재한다(§8.7.1).
    등록되지 않은 접두사는 None — 출제 풀에 들어가지 않는다.
    """
    for source in (binds_lesson, (concept_tags or [None])[0]):
        if not isinstance(source, str) or "." not in source:
            continue
        prefix = source.split(".", 1)[0]
        if prefix in BY_KEY:
            return prefix
    return None
