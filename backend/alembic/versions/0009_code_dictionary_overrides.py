"""code_dictionary_overrides — 코드 미니 사전 관리자 편집 오버라이드(2026-07-09)

Revision ID: 0009
Revises: 0008
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0009"
down_revision: Union[str, None] = "0008"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "code_dictionary_overrides",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("dict_key", sa.String(length=200), nullable=False),
        sa.Column("doc", postgresql.JSONB(), nullable=False),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["updated_by"], ["users.id"]),
    )
    op.create_index(
        "ix_code_dictionary_overrides_dict_key",
        "code_dictionary_overrides",
        ["dict_key"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_code_dictionary_overrides_dict_key", table_name="code_dictionary_overrides")
    op.drop_table("code_dictionary_overrides")
