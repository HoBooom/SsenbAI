"""user onboarding profile and globally unique OAuth subjects

Revision ID: 0024
Revises: 0023
Create Date: 2026-08-03 (복원 2026-08-05 — 원본 0022가 다른 마이그레이션과
번호 충돌해 0024로 재부여. SMS 인증·약관 동의(원본 0023)는 MVP 범위 밖이라 제외)

Existing users intentionally remain incomplete (NULL profile fields).  The
application lets them authenticate and finish the profile through
PUT /me/onboarding instead of guessing analytics data during migration.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0024"
down_revision: str | None = "0023"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("is_worker", sa.Boolean(), nullable=True))
    op.add_column(
        "users", sa.Column("is_university_student", sa.Boolean(), nullable=True)
    )
    op.add_column("users", sa.Column("university", sa.String(160), nullable=True))
    op.add_column("users", sa.Column("major", sa.String(160), nullable=True))
    op.add_column("users", sa.Column("academic_year", sa.SmallInteger(), nullable=True))
    op.add_column(
        "users",
        sa.Column(
            "onboarding_completed_at", sa.TIMESTAMP(timezone=True), nullable=True
        ),
    )
    op.create_check_constraint(
        "ck_users_academic_year",
        "users",
        "academic_year BETWEEN 1 AND 6",
    )
    op.create_check_constraint(
        "ck_users_student_profile",
        "users",
        """
        (is_university_student IS TRUE
          AND university IS NOT NULL AND length(btrim(university)) > 0
          AND major IS NOT NULL AND length(btrim(major)) > 0
          AND academic_year IS NOT NULL)
        OR
        (is_university_student IS NOT TRUE
          AND university IS NULL AND major IS NULL AND academic_year IS NULL)
        """,
    )
    op.create_check_constraint(
        "ck_users_onboarding_complete",
        "users",
        """
        onboarding_completed_at IS NULL
        OR (is_worker IS NOT NULL AND is_university_student IS NOT NULL)
        """,
    )
    op.create_unique_constraint(
        "uq_auth_identities_provider_subject",
        "auth_identities",
        ["provider", "provider_subject"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_auth_identities_provider_subject", "auth_identities", type_="unique"
    )
    op.drop_constraint("ck_users_onboarding_complete", "users", type_="check")
    op.drop_constraint("ck_users_student_profile", "users", type_="check")
    op.drop_constraint("ck_users_academic_year", "users", type_="check")
    op.drop_column("users", "onboarding_completed_at")
    op.drop_column("users", "academic_year")
    op.drop_column("users", "major")
    op.drop_column("users", "university")
    op.drop_column("users", "is_university_student")
    op.drop_column("users", "is_worker")
