"""F-LEARN-001: 진도·학습상태 (api-spec.md §4).

PUT /me/progress 시맨틱:
  user_cell_state upsert(멱등 — attempts 증가, correct_at 갱신)
  + retention_metrics (user, 오늘) upsert(visited=true, max_difficulty_depth는 더 깊은 쪽으로만)
  + 레슨의 모든 code 셀이 correct면 progress.status='completed', 아니면 'started'.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import distinct, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.curriculum.models import Cell, Lesson, Notebook
from app.domains.curriculum.service import get_visible_lesson
from app.domains.progress.models import Progress, RetentionMetric, UserCellState
from app.domains.progress.schemas import ProgressUpdate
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
            "framework": state.framework,
            "difficulty": state.difficulty,
            "correct_at": state.correct_at.isoformat(),
        }
    return {"completed_lessons": list(completed), "cell_states": cell_states}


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
        framework=upd.framework,
        difficulty=upd.difficulty,
        status="correct",
        attempts=1,
        correct_at=now,
        last_run_at=now,
    )
    stmt = stmt.on_conflict_do_update(
        index_elements=["user_id", "cell_id", "framework", "difficulty"],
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
                max_difficulty_depth=upd.difficulty,
            )
        )
    else:
        metric.visited = True
        if _DEPTH_RANK[upd.difficulty] > _DEPTH_RANK.get(metric.max_difficulty_depth or "", 0):
            metric.max_difficulty_depth = upd.difficulty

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
