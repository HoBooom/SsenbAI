"""diagnostics — 진단·퍼널 (F-DIAG-001, 계약 db-schema.sql 0010 섹션 그대로)

Revision ID: 0010
Revises: 0009
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0010"
down_revision: Union[str, None] = "0009"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "diagnostic_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("item_key", sa.String(length=120), nullable=False, unique=True),
        sa.Column("usage", postgresql.JSONB(), nullable=False, server_default=sa.text("'[\"diagnostic\"]'")),
        sa.Column("item_type", sa.String(length=40), nullable=False),
        sa.Column("difficulty", sa.String(length=10), nullable=False),
        sa.Column("concept_tags", postgresql.JSONB(), nullable=False),
        sa.Column("gap_tag", sa.String(length=80), nullable=True),  # 뱅크 gap_tag 문안(결과 review 노출)
        sa.Column("binds_lesson", sa.String(length=120), nullable=True),
        sa.Column("stem_md", sa.Text(), nullable=False),
        sa.Column("stimulus", postgresql.JSONB(), nullable=True),
        sa.Column("answer_format", sa.String(length=20), nullable=False),
        sa.Column("options", postgresql.JSONB(), nullable=True),
        sa.Column("block_placement", postgresql.JSONB(), nullable=True),
        sa.Column("explanation_md", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default=sa.text("'draft'")),
        sa.Column("content_version", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(
            "item_type IN ('math_model_link','code_reading','data_eval_judgment',"
            "'ai_code_verification','next_prompt_choice','pipeline_judgment')",
            name="ck_diagnostic_items_item_type",
        ),
        sa.CheckConstraint("difficulty IN ('easy','medium','hard')", name="ck_diagnostic_items_difficulty"),
        sa.CheckConstraint(
            "answer_format IN ('single_choice','multi_choice','block_placement')",
            name="ck_diagnostic_items_answer_format",
        ),
        sa.CheckConstraint(
            "status IN ('draft','in_review','approved','published')",
            name="ck_diagnostic_items_status",
        ),
    )
    op.create_index("ix_diagnostic_items_status_type", "diagnostic_items", ["status", "item_type"])

    op.create_table(
        "diagnostic_sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("anon_token_hash", sa.String(length=64), nullable=True, unique=True),
        sa.Column("bank_slug", sa.String(length=80), nullable=False, server_default=sa.text("'diag-core-v1'")),
        sa.Column("item_ids", postgresql.JSONB(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default=sa.text("'active'")),
        sa.Column("result", postgresql.JSONB(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("claimed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("status IN ('active','completed')", name="ck_diagnostic_sessions_status"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_diagnostic_sessions_user", "diagnostic_sessions", ["user_id", "status"])

    op.create_table(
        "diagnostic_responses",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("item_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("chosen_option_id", sa.String(length=20), nullable=False),
        sa.Column("is_correct", sa.Boolean(), nullable=False),
        sa.Column("answered_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["session_id"], ["diagnostic_sessions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["item_id"], ["diagnostic_items.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("session_id", "item_id", name="uq_diagnostic_responses_session_item"),
    )

    op.create_table(
        "funnel_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("event_type", sa.String(length=40), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("anon_id", sa.String(length=64), nullable=True),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), nullable=True),  # FK 아님 — 세션 삭제와 독립 보존
        sa.Column("properties", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(
            "event_type IN ('diag_start','diag_complete','signup','recommended_chapter_start',"
            "'roadmap_visit','chapter_complete','pro_cta_click','payment')",
            name="ck_funnel_events_event_type",
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_funnel_events_type_time", "funnel_events", ["event_type", "created_at"])
    op.create_index("ix_funnel_events_user", "funnel_events", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_funnel_events_user", table_name="funnel_events")
    op.drop_index("ix_funnel_events_type_time", table_name="funnel_events")
    op.drop_table("funnel_events")
    op.drop_table("diagnostic_responses")
    op.drop_index("ix_diagnostic_sessions_user", table_name="diagnostic_sessions")
    op.drop_table("diagnostic_sessions")
    op.drop_index("ix_diagnostic_items_status_type", table_name="diagnostic_items")
    op.drop_table("diagnostic_items")
