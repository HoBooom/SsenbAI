"""F-LEARN-001: 진도·학습상태 (api-spec.md §4).

PUT /me/progress 시맨틱:
  user_cell_state upsert(멱등 — attempts 증가, correct_at 갱신)
  + retention_metrics (user, 오늘) upsert(visited=true, max_difficulty_depth는 더 깊은 쪽으로만)
  + 레슨의 모든 code 셀이 correct면 progress.status='completed', 아니면 'started'.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import case, distinct, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.curriculum.models import Cell, Lesson, Notebook
from app.domains.curriculum.service import get_visible_lesson
from app.domains.progress.models import (
    Progress,
    RetentionMetric,
    UserCellState,
    UserSectionQuiz,
    UserSectionState,
)
from app.domains.progress.schemas import (
    ProgressUpdate,
    SectionProgressUpdate,
    SectionQuizUpdate,
)
from app.domains.users.models import User
from app.shared.errors import ApiError

_DEPTH_RANK = {"easy": 1, "medium": 2, "hard": 3}


async def get_progress_doc(db: AsyncSession, user: User) -> dict[str, Any]:
    completed = (
        await db.scalars(
            select(Lesson.lesson_id)
            .join(Progress, Progress.lesson_id == Lesson.id)
            .where(Progress.user_id == user.id, Progress.status == "completed")
            .order_by(Lesson.lesson_id)
        )
    ).all()

    rows = (
        await db.execute(
            select(Lesson.lesson_id, Cell.cell_key, UserCellState)
            .join(Cell, UserCellState.cell_id == Cell.id)
            .join(Notebook, Cell.notebook_id == Notebook.id)
            .join(Lesson, Notebook.lesson_id == Lesson.id)
            .where(UserCellState.user_id == user.id, UserCellState.status == "correct")
            .order_by(UserCellState.correct_at)
        )
    ).all()
    cell_states: dict[str, dict[str, str]] = {}
    for lesson_key, cell_key, state in rows:  # 같은 셀 복수 행이면 최신 correct_at 승자
        cell_states[f"{lesson_key}::{cell_key}"] = {
            "stack": state.stack,
            "difficulty": state.difficulty,
            "correct_at": state.correct_at.isoformat(),
        }
    section_rows = (
        await db.execute(
            select(Lesson.lesson_id, UserSectionState)
            .join(Lesson, UserSectionState.lesson_id == Lesson.id)
            .where(UserSectionState.user_id == user.id)
            .order_by(UserSectionState.updated_at)
        )
    ).all()
    section_states: dict[str, dict[str, str]] = {
        f"{lesson_key}::{state.section_id}": {
            "status": state.status,
            "updated_at": state.updated_at.isoformat(),
        }
        for lesson_key, state in section_rows  # studying·completed 모두 노출
    }
    quiz_rows = (
        await db.execute(
            select(Lesson.lesson_id, UserSectionQuiz)
            .join(Lesson, UserSectionQuiz.lesson_id == Lesson.id)
            .where(UserSectionQuiz.user_id == user.id)
            .order_by(UserSectionQuiz.updated_at)
        )
    ).all()
    section_quiz = {
        f"{lesson_key}::{row.section_id}": {
            "total": row.total,
            "correct": row.correct,
            "updated_at": row.updated_at.isoformat(),
        }
        for lesson_key, row in quiz_rows
    }
    return {
        "completed_lessons": list(completed),
        "cell_states": cell_states,
        "section_states": section_states,
        "section_quiz": section_quiz,
    }


async def _upsert_retention_visit(
    db: AsyncSession, user: User, now: datetime, difficulty: str | None = None
) -> None:
    """retention_metrics (user, 오늘) 방문 upsert — difficulty가 있으면 더 깊은 쪽으로만 갱신."""
    today = now.date()
    metric = await db.scalar(
        select(RetentionMetric).where(
            RetentionMetric.user_id == user.id, RetentionMetric.metric_date == today
        )
    )
    if metric is None:
        db.add(
            RetentionMetric(
                user_id=user.id, metric_date=today, visited=True,
                max_difficulty_depth=difficulty,
            )
        )
        return
    metric.visited = True
    if difficulty is not None and _DEPTH_RANK[difficulty] > _DEPTH_RANK.get(
        metric.max_difficulty_depth or "", 0
    ):
        metric.max_difficulty_depth = difficulty


async def record_progress(db: AsyncSession, user: User, upd: ProgressUpdate) -> None:
    lesson = await get_visible_lesson(db, upd.lesson_id, user)
    notebook = await db.scalar(select(Notebook).where(Notebook.lesson_id == lesson.id))
    cell = None
    if notebook is not None:
        cell = await db.scalar(
            select(Cell).where(
                Cell.notebook_id == notebook.id,
                Cell.cell_key == upd.cell_id,
                Cell.deleted_at.is_(None),
            )
        )
    if cell is None:
        raise ApiError(404, "CELL_NOT_FOUND", f"셀을 찾을 수 없습니다: {upd.cell_id}")

    now = datetime.now(timezone.utc)

    # 1) user_cell_state upsert (멱등 — 재수신 시 attempts+1, correct_at 갱신)
    stmt = pg_insert(UserCellState).values(
        user_id=user.id,
        cell_id=cell.id,
        stack=upd.stack,
        difficulty=upd.difficulty,
        status="correct",
        attempts=1,
        correct_at=now,
        last_run_at=now,
    )
    stmt = stmt.on_conflict_do_update(
        index_elements=["user_id", "cell_id", "stack", "difficulty"],
        set_={
            "status": "correct",
            "attempts": UserCellState.__table__.c.attempts + 1,
            "correct_at": now,
            "last_run_at": now,
            "updated_at": now,
        },
    )
    await db.execute(stmt)

    # 2) retention_metrics (user, 오늘) upsert — 더 깊은 난이도로만 갱신
    await _upsert_retention_visit(db, user, now, difficulty=upd.difficulty)

    # 3) progress upsert — 레슨 전 code 셀 correct면 completed, 아니면 started
    code_cell_ids = set(
        (
            await db.scalars(
                select(Cell.id).where(
                    Cell.notebook_id == notebook.id,
                    Cell.type == "code",
                    Cell.deleted_at.is_(None),
                )
            )
        ).all()
    )
    correct_ids = set(
        (
            await db.scalars(
                select(distinct(UserCellState.cell_id)).where(
                    UserCellState.user_id == user.id,
                    UserCellState.cell_id.in_(code_cell_ids),
                    UserCellState.status == "correct",
                )
            )
        ).all()
    )
    status = "completed" if code_cell_ids and code_cell_ids <= correct_ids else "started"
    prog = await db.scalar(
        select(Progress).where(Progress.user_id == user.id, Progress.lesson_id == lesson.id)
    )
    if prog is None:
        db.add(Progress(user_id=user.id, lesson_id=lesson.id, status=status, last_run_at=now))
    else:
        prog.status = status
        prog.last_run_at = now

    await db.commit()


async def record_section_progress(
    db: AsyncSession, user: User, upd: SectionProgressUpdate
) -> None:
    """섹션 단위 진도(api-spec §4, 2026-07-05) — 세부 목차 페이지 분할용.

    user_section_state upsert(studying은 completed를 강등하지 않음 — 업그레이드 전용)
    + retention_metrics 방문 upsert(depth 갱신 없음)
    + 개념 전용 레슨(notebook 없음)은 concept.sections 전부 completed 시 progress.status='completed'.
    """
    lesson = await get_visible_lesson(db, upd.lesson_id, user)  # learner 미발행 → 404 동일

    # concept.sections에 존재하는 section_id만 허용 (섹션 정본은 concept JSONB)
    section_ids = [
        s.get("id") for s in ((lesson.concept or {}).get("sections") or [])
    ]
    if upd.section_id not in section_ids:
        raise ApiError(404, "SECTION_NOT_FOUND", f"섹션을 찾을 수 없습니다: {upd.section_id}")

    now = datetime.now(timezone.utc)

    # 1) user_section_state upsert — completed→studying 강등은 무시(기존 행 유지)
    stmt = pg_insert(UserSectionState).values(
        user_id=user.id, lesson_id=lesson.id, section_id=upd.section_id, status=upd.state
    )
    if upd.state == "completed":
        stmt = stmt.on_conflict_do_update(
            index_elements=["user_id", "lesson_id", "section_id"],
            set_={"status": "completed", "updated_at": now},
        )
    else:  # studying — 기존 행이 completed면 no-op(where 불일치 시 갱신 자체를 생략)
        stmt = stmt.on_conflict_do_update(
            index_elements=["user_id", "lesson_id", "section_id"],
            set_={"status": "studying", "updated_at": now},
            where=UserSectionState.__table__.c.status != "completed",
        )
    await db.execute(stmt)

    # 2) retention_metrics (user, 오늘) 방문 upsert — 섹션 열람은 depth 갱신 없음
    await _upsert_retention_visit(db, user, now)

    # 3) progress upsert — 개념 전용 레슨만 섹션 기준 완료 판정(노트북 레슨은 셀 기준 유지)
    completed_ids = set(
        (
            await db.scalars(
                select(UserSectionState.section_id).where(
                    UserSectionState.user_id == user.id,
                    UserSectionState.lesson_id == lesson.id,
                    UserSectionState.status == "completed",
                )
            )
        ).all()
    )
    concept_only = lesson.notebook is None
    status = (
        "completed"
        if concept_only and section_ids and set(section_ids) <= completed_ids
        else "started"
    )
    prog = await db.scalar(
        select(Progress).where(Progress.user_id == user.id, Progress.lesson_id == lesson.id)
    )
    if prog is None:
        db.add(Progress(user_id=user.id, lesson_id=lesson.id, status=status, last_run_at=now))
    elif not (prog.status == "completed" and status == "started"):  # 섹션 열람은 완료를 강등하지 않음
        prog.status = status
        prog.last_run_at = now

    await db.commit()


async def record_section_quiz(db: AsyncSession, user: User, upd: SectionQuizUpdate) -> None:
    """절별 점검 문제 성적 기록(0025) — 절 점검·장 점검 공통 경로.

    같은 절을 다시 풀면 **더 잘한 쪽**을 남긴다. 도트는 "지금 얼마나 하느냐"가 아니라
    "이 절을 소화했음을 보인 적이 있느냐"를 말하기 때문이다 — 복습 삼아 대충 다시
    푼 한 판이 이미 초록이 된 절을 노랑으로 되돌리면 도트를 믿을 수 없게 된다.
    시도 횟수와 갱신 시각은 성적과 무관하게 매번 올린다(분석용).
    """
    lesson = await get_visible_lesson(db, upd.lesson_id, user)  # learner 미발행 → 404

    known = {s.get("id") for s in ((lesson.concept or {}).get("sections") or [])}
    unknown = [r.section_id for r in upd.sections if r.section_id not in known]
    if unknown:
        raise ApiError(404, "SECTION_NOT_FOUND", f"섹션을 찾을 수 없습니다: {unknown[0]}")

    now = datetime.now(timezone.utc)
    table = UserSectionQuiz.__table__

    for result in upd.sections:
        stmt = pg_insert(UserSectionQuiz).values(
            user_id=user.id,
            lesson_id=lesson.id,
            section_id=result.section_id,
            total=result.total,
            correct=result.correct,
            attempts=1,
        )
        # 정답률 비교는 나눗셈 대신 교차곱으로 — 정수 나눗셈의 절삭과 0 나눗셈을 피한다.
        better = (
            stmt.excluded.correct * table.c.total >= table.c.correct * stmt.excluded.total
        )
        stmt = stmt.on_conflict_do_update(
            index_elements=["user_id", "lesson_id", "section_id"],
            set_={
                "total": case((better, stmt.excluded.total), else_=table.c.total),
                "correct": case((better, stmt.excluded.correct), else_=table.c.correct),
                "attempts": table.c.attempts + 1,
                "updated_at": now,
            },
        )
        await db.execute(stmt)

    # 문제를 푼 날도 방문일이다 — 열람만 한 날과 같은 규칙으로 기록한다(depth 갱신 없음).
    await _upsert_retention_visit(db, user, now)
    await db.commit()
