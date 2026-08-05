"""per-section quiz outcome (chapter diagnostic + progress dot color)

Revision ID: 0025
Revises: 0024
Create Date: 2026-08-06

Reading a section and *understanding* it are different facts, and the curriculum
dot has to tell them apart: grey (untouched) / yellow (engaged but not clean) /
green (cleared).  `user_section_states` only records whether the page was opened,
so a learner who read everything and missed half the questions looked identical
to one who aced them.

The score is kept per (user, lesson, section) rather than per attempt — the dot
answers "have you demonstrated this yet", not "how many times did you try".
Retakes keep the better ratio (see progress.service.record_section_quiz) so a
worse second run never takes a cleared section back to yellow.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0025"
down_revision: str | None = "0024"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "user_section_quiz",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("section_id", sa.String(80), nullable=False),
        sa.Column("total", sa.Integer(), nullable=False),
        sa.Column("correct", sa.Integer(), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint("total > 0", name="ck_user_section_quiz_total"),
        sa.CheckConstraint(
            "correct >= 0 AND correct <= total", name="ck_user_section_quiz_correct"
        ),
        sa.UniqueConstraint(
            "user_id",
            "lesson_id",
            "section_id",
            name="uq_user_section_quiz_user_id_lesson_id_section_id",
        ),
    )


def downgrade() -> None:
    op.drop_table("user_section_quiz")
