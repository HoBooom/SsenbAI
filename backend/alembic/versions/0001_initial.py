# Source of truth: _workspace/contracts/db-schema.sql
"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-07-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects import postgresql

from app.shared.ltree import LtreeType

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _pk() -> sa.Column:
    return sa.Column(
        "id",
        postgresql.UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        nullable=False,
    )


def _created_at() -> sa.Column:
    return sa.Column(
        "created_at",
        sa.TIMESTAMP(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def _updated_at() -> sa.Column:
    return sa.Column(
        "updated_at",
        sa.TIMESTAMP(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("CREATE EXTENSION IF NOT EXISTS ltree")
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")

    # ============ 사용자·인증 ============

    op.create_table(
        "users",
        _pk(),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("name", sa.String(120), nullable=False, server_default=sa.text("''")),
        sa.Column("role", sa.String(20), nullable=False, server_default=sa.text("'learner'")),
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'active'")),
        _created_at(),
        _updated_at(),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.CheckConstraint(
            "role IN ('learner','instructor','org_admin','super_admin')",
            name="ck_users_role",
        ),
        sa.CheckConstraint("status IN ('active','suspended')", name="ck_users_status"),
    )

    op.create_table(
        "auth_identities",
        _pk(),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("provider", sa.String(30), nullable=False, server_default=sa.text("'password'")),
        sa.Column("provider_subject", sa.String(255), nullable=True),
        sa.Column("password_hash", sa.String(255), nullable=True),
        sa.Column("refresh_token_hash", sa.String(255), nullable=True),
        sa.Column("refresh_expires_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        _updated_at(),
        sa.UniqueConstraint("user_id", "provider", name="uq_auth_identities_user_id_provider"),
    )

    op.create_table(
        "sessions",
        _pk(),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("refresh_jti", sa.String(64), nullable=False, unique=True),
        sa.Column("expires_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        _updated_at(),
    )
    op.create_index("ix_sessions_user", "sessions", ["user_id"])

    # ============ 구독·결제 ============

    op.create_table(
        "plans",
        _pk(),
        sa.Column("code", sa.String(40), nullable=False, unique=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("price_krw", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("period", sa.String(10), nullable=False, server_default=sa.text("'month'")),
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'active'")),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint("period IN ('month','year')", name="ck_plans_period"),
        sa.CheckConstraint("status IN ('active','retired')", name="ck_plans_status"),
    )

    op.create_table(
        "subscriptions",
        _pk(),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "plan_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("plans.id"),
            nullable=False,
        ),
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'active'")),
        sa.Column("current_period_start", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("current_period_end", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("pg_ref", sa.String(255), nullable=True),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "status IN ('active','past_due','canceled','expired')",
            name="ck_subscriptions_status",
        ),
    )
    op.create_index("ix_subscriptions_user", "subscriptions", ["user_id"])

    op.create_table(
        "payments",
        _pk(),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column(
            "subscription_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("subscriptions.id"),
            nullable=True,
        ),
        sa.Column("amount", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False, server_default=sa.text("'KRW'")),
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'pending'")),
        sa.Column("pg_ref", sa.String(255), nullable=True),
        sa.Column("paid_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "status IN ('pending','paid','failed','refunded')", name="ck_payments_status"
        ),
    )

    op.create_table(
        "webhook_events",
        _pk(),
        sa.Column("provider", sa.String(30), nullable=False),
        sa.Column("event_id", sa.String(255), nullable=False),
        sa.Column(
            "payload", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column("processed_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        sa.UniqueConstraint("provider", "event_id", name="uq_webhook_events_provider_event_id"),
    )

    # ============ 커리큘럼·콘텐츠 ============

    op.create_table(
        "tracks",
        _pk(),
        sa.Column("track_key", sa.String(20), nullable=False, unique=True),
        sa.Column("title", sa.String(120), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False, server_default=sa.text("0")),
        _created_at(),
        _updated_at(),
    )

    op.create_table(
        "courses",
        _pk(),
        sa.Column(
            "track_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("tracks.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("level", sa.String(10), nullable=False),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False, server_default=sa.text("0")),
        _created_at(),
        _updated_at(),
        sa.UniqueConstraint("track_id", "level", name="uq_courses_track_id_level"),
    )

    op.create_table(
        "lessons",
        _pk(),
        sa.Column(
            "course_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("courses.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "track_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("tracks.id"),
            nullable=False,
        ),
        sa.Column("lesson_id", sa.String(120), nullable=False, unique=True),
        sa.Column("slug", sa.String(100), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=sa.text("''")),
        sa.Column("level", sa.String(10), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column(
            "is_model_lesson", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
        sa.Column(
            "prerequisites",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "tags", postgresql.JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")
        ),
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'draft'")),
        sa.Column("content_version", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column("concept", postgresql.JSONB(), nullable=True),
        sa.Column("applied", postgresql.JSONB(), nullable=True),
        sa.Column("viz_index", postgresql.JSONB(), nullable=True),
        _created_at(),
        _updated_at(),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status IN ('draft','in_review','approved','published')", name="ck_lessons_status"
        ),
    )
    op.create_index("ix_lessons_course", "lessons", ["course_id"])
    op.create_index("ix_lessons_status", "lessons", ["status"])

    op.create_table(
        "notebooks",
        _pk(),
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "schema_version",
            sa.String(20),
            nullable=False,
            server_default=sa.text("'notebook.v1'"),
        ),
        _created_at(),
        _updated_at(),
    )

    op.create_table(
        "cells",
        _pk(),
        sa.Column(
            "notebook_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("notebooks.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("cell_key", sa.String(80), nullable=False),
        sa.Column("type", sa.String(10), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("source", sa.Text(), nullable=True),
        sa.Column(
            "intentional_error", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
        sa.Column("learning_objective", sa.Text(), nullable=True),
        sa.Column("path", LtreeType(), nullable=False),
        _created_at(),
        _updated_at(),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.CheckConstraint("type IN ('code','markdown')", name="ck_cells_type"),
        sa.UniqueConstraint("notebook_id", "cell_key", name="uq_cells_notebook_id_cell_key"),
    )
    op.create_index("ix_cells_path", "cells", ["path"], postgresql_using="gist")

    op.create_table(
        "cell_variants",
        _pk(),
        sa.Column(
            "cell_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cells.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("framework", sa.String(20), nullable=False),
        sa.Column("difficulty", sa.String(10), nullable=False),
        sa.Column("full_solution", sa.Text(), nullable=False),
        sa.Column("slots", postgresql.JSONB(), nullable=False),
        sa.Column("block_split", postgresql.JSONB(), nullable=False),
        sa.Column("distractors", postgresql.JSONB(), nullable=True),
        sa.Column("static_output", sa.Text(), nullable=False),
        sa.Column("reveal_on_complete", sa.Boolean(), nullable=False),
        sa.Column("hints", postgresql.JSONB(), nullable=True),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "framework IN ('numpy','pytorch','tensorflow')", name="ck_cell_variants_framework"
        ),
        sa.CheckConstraint(
            "difficulty IN ('easy','medium','hard')", name="ck_cell_variants_difficulty"
        ),
        sa.UniqueConstraint(
            "cell_id",
            "framework",
            "difficulty",
            name="uq_cell_variants_cell_id_framework_difficulty",
        ),
    )

    op.create_table(
        "golden_outputs",
        _pk(),
        sa.Column(
            "cell_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cells.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("cache_key", sa.String(128), nullable=False, unique=True),
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'draft'")),
        sa.Column("content_version", sa.Integer(), nullable=False),
        sa.Column("difficulty", sa.String(10), nullable=False),
        sa.Column("framework", sa.String(20), nullable=False),
        sa.Column("seed", sa.Integer(), nullable=False, server_default=sa.text("42")),
        sa.Column("source", sa.String(10), nullable=False, server_default=sa.text("'fixed'")),
        sa.Column(
            "content", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column("reviewed_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column(
            "reviewer_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "status IN ('draft','generated','verified','stale')",
            name="ck_golden_outputs_status",
        ),
        sa.CheckConstraint(
            "difficulty IN ('easy','medium','hard')", name="ck_golden_outputs_difficulty"
        ),
        sa.CheckConstraint(
            "framework IN ('numpy','pytorch','tensorflow')", name="ck_golden_outputs_framework"
        ),
        sa.CheckConstraint("source IN ('llm','rule','fixed')", name="ck_golden_outputs_source"),
    )

    op.create_table(
        "content_versions",
        _pk(),
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("changelog", sa.Text(), nullable=False, server_default=sa.text("''")),
        sa.Column("published_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column(
            "created_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        _created_at(),
        sa.CheckConstraint(
            "status IN ('draft','in_review','approved','published')",
            name="ck_content_versions_status",
        ),
        sa.UniqueConstraint("lesson_id", "version", name="uq_content_versions_lesson_id_version"),
    )

    op.create_table(
        "review_tasks",
        _pk(),
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("content_version", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default=sa.text("'pending'")),
        sa.Column(
            "reviewer_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        sa.Column("notes", sa.Text(), nullable=False, server_default=sa.text("''")),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "status IN ('pending','approved','changes_requested')", name="ck_review_tasks_status"
        ),
    )

    # ============ 학습 상태 ============

    op.create_table(
        "enrollments",
        _pk(),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "course_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("courses.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'active'")),
        sa.Column(
            "enrolled_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "status IN ('active','completed','dropped')", name="ck_enrollments_status"
        ),
        sa.UniqueConstraint("user_id", "course_id", name="uq_enrollments_user_id_course_id"),
    )

    op.create_table(
        "progress",
        _pk(),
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
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'started'")),
        sa.Column("score", sa.Numeric(5, 2), nullable=True),
        sa.Column("last_run_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint("status IN ('started','completed')", name="ck_progress_status"),
        sa.UniqueConstraint("user_id", "lesson_id", name="uq_progress_user_id_lesson_id"),
    )

    op.create_table(
        "user_cell_state",
        _pk(),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "cell_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cells.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("framework", sa.String(20), nullable=False),
        sa.Column("difficulty", sa.String(10), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'correct'")),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column("correct_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column(
            "last_run_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "framework IN ('numpy','pytorch','tensorflow')", name="ck_user_cell_state_framework"
        ),
        sa.CheckConstraint(
            "difficulty IN ('easy','medium','hard')", name="ck_user_cell_state_difficulty"
        ),
        sa.CheckConstraint(
            "status IN ('attempted','correct')", name="ck_user_cell_state_status"
        ),
        sa.UniqueConstraint(
            "user_id",
            "cell_id",
            "framework",
            "difficulty",
            name="uq_user_cell_state_user_id_cell_id_framework_difficulty",
        ),
    )

    op.create_table(
        "retention_metrics",
        _pk(),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("metric_date", sa.Date(), nullable=False),
        sa.Column("visited", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("max_difficulty_depth", sa.String(10), nullable=True),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "max_difficulty_depth IN ('easy','medium','hard')",
            name="ck_retention_metrics_max_difficulty_depth",
        ),
        sa.UniqueConstraint(
            "user_id", "metric_date", name="uq_retention_metrics_user_id_metric_date"
        ),
    )

    # ============ 반·과제 ============

    op.create_table(
        "classes",
        _pk(),
        sa.Column(
            "instructor_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("join_code", sa.String(20), nullable=True, unique=True),
        _created_at(),
        _updated_at(),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
    )

    op.create_table(
        "class_members",
        _pk(),
        sa.Column(
            "class_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("classes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        _created_at(),
        sa.UniqueConstraint("class_id", "user_id", name="uq_class_members_class_id_user_id"),
    )

    op.create_table(
        "assignments",
        _pk(),
        sa.Column(
            "class_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("classes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id"),
            nullable=False,
        ),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("due_at", sa.TIMESTAMP(timezone=True), nullable=True),
        _created_at(),
        _updated_at(),
    )

    op.create_table(
        "submissions",
        _pk(),
        sa.Column(
            "assignment_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("assignments.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "payload", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column(
            "submitted_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        _created_at(),
        _updated_at(),
        sa.UniqueConstraint(
            "assignment_id", "user_id", name="uq_submissions_assignment_id_user_id"
        ),
    )

    op.create_table(
        "grades",
        _pk(),
        sa.Column(
            "submission_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("submissions.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "grader_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        sa.Column("score", sa.Numeric(5, 2), nullable=False),
        sa.Column("feedback", sa.Text(), nullable=False, server_default=sa.text("''")),
        sa.Column(
            "graded_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        _created_at(),
        _updated_at(),
    )

    # ============ 빌더·RAG·뉴스·운영 ============

    op.create_table(
        "architectures",
        _pk(),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column(
            "graph_json",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        _created_at(),
        _updated_at(),
    )

    op.create_table(
        "predictions",
        _pk(),
        sa.Column(
            "architecture_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("architectures.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "predicted_metrics",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        _created_at(),
    )

    op.create_table(
        "papers",
        _pk(),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column(
            "authors", postgresql.JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")
        ),
        sa.Column("abstract", sa.Text(), nullable=False, server_default=sa.text("''")),
        sa.Column("url", sa.String(500), nullable=True),
        sa.Column("published_at", sa.Date(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=False, server_default=sa.text("''")),
        _created_at(),
        _updated_at(),
    )

    op.create_table(
        "paper_embeddings",
        _pk(),
        sa.Column(
            "paper_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("papers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("chunk_idx", sa.Integer(), nullable=False),
        sa.Column("chunk_text", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(1536), nullable=True),
        _created_at(),
        sa.UniqueConstraint("paper_id", "chunk_idx", name="uq_paper_embeddings_paper_id_chunk_idx"),
    )

    op.create_table(
        "analysis_reports",
        _pk(),
        sa.Column(
            "paper_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("papers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "content", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        _created_at(),
        _updated_at(),
    )

    op.create_table(
        "news_items",
        _pk(),
        sa.Column("news_key", sa.String(80), nullable=False, unique=True),
        sa.Column("category", sa.String(20), nullable=False),
        sa.Column("level", sa.String(20), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False, server_default=sa.text("''")),
        sa.Column("source", sa.String(200), nullable=False, server_default=sa.text("''")),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("related_lesson", sa.String(120), nullable=True),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint(
            "category IN ('research','industry','policy','oss')", name="ck_news_items_category"
        ),
    )

    op.create_table(
        "llm_usage_logs",
        _pk(),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        sa.Column(
            "cell_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("cells.id"),
            nullable=True,
        ),
        sa.Column(
            "course_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("courses.id"),
            nullable=True,
        ),
        sa.Column("model", sa.String(80), nullable=False),
        sa.Column("tokens_in", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("tokens_out", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("cost_usd", sa.Numeric(10, 6), nullable=False, server_default=sa.text("0")),
        sa.Column("cache_hit", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        _created_at(),
    )

    op.create_table(
        "audit_logs",
        _pk(),
        sa.Column(
            "actor_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        sa.Column("action", sa.String(80), nullable=False),
        sa.Column("resource", sa.String(160), nullable=False),
        sa.Column(
            "detail", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        _created_at(),
    )

    op.create_table(
        "experiments",
        _pk(),
        sa.Column("key", sa.String(80), nullable=False, unique=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column(
            "config", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column("status", sa.String(20), nullable=False, server_default=sa.text("'draft'")),
        _created_at(),
        _updated_at(),
        sa.CheckConstraint("status IN ('draft','running','done')", name="ck_experiments_status"),
    )


def downgrade() -> None:
    op.drop_table("experiments")
    op.drop_table("audit_logs")
    op.drop_table("llm_usage_logs")
    op.drop_table("news_items")
    op.drop_table("analysis_reports")
    op.drop_table("paper_embeddings")
    op.drop_table("papers")
    op.drop_table("predictions")
    op.drop_table("architectures")
    op.drop_table("grades")
    op.drop_table("submissions")
    op.drop_table("assignments")
    op.drop_table("class_members")
    op.drop_table("classes")
    op.drop_table("retention_metrics")
    op.drop_table("user_cell_state")
    op.drop_table("progress")
    op.drop_table("enrollments")
    op.drop_table("review_tasks")
    op.drop_table("content_versions")
    op.drop_table("golden_outputs")
    op.drop_table("cell_variants")
    op.drop_index("ix_cells_path", table_name="cells")
    op.drop_table("cells")
    op.drop_table("notebooks")
    op.drop_index("ix_lessons_status", table_name="lessons")
    op.drop_index("ix_lessons_course", table_name="lessons")
    op.drop_table("lessons")
    op.drop_table("courses")
    op.drop_table("tracks")
    op.drop_table("webhook_events")
    op.drop_table("payments")
    op.drop_index("ix_subscriptions_user", table_name="subscriptions")
    op.drop_table("subscriptions")
    op.drop_table("plans")
    op.drop_index("ix_sessions_user", table_name="sessions")
    op.drop_table("sessions")
    op.drop_table("auth_identities")
    op.drop_table("users")
    # 익스텐션(vector/ltree/pgcrypto)은 공유 자원이므로 drop하지 않는다.
